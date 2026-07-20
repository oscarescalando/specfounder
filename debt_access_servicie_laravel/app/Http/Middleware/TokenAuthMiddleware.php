<?php

namespace App\Http\Middleware;

use App\Exceptions\AppError;
use App\Models\Consumer;
use App\Models\Token;
use App\Support\CacheKeys;
use App\Support\TokenHash;
use Carbon\Carbon;
use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;

/**
 * Validación de token de consumidor en cada GET /debt (SPEC §2/§3, ADR-0002).
 *
 * Orden (respetar — paridad con Python app/auth/tokens.py):
 *  1. Extraer `Authorization: Bearer <token>` (malformado → TOKEN_INVALID).
 *  2. hash = HMAC-SHA256(token, pepper).
 *  3. Blacklist Redis (CacheKeys::revoked) → TOKEN_REVOKED.
 *  4. Caché de validez (CacheKeys::tokenValid):
 *       - true  → carga el Consumer por hash; si existe, continúa.
 *                 (si ya no existe en BD: invalida y re-evalúa para código preciso)
 *       - false → re-evalúa contra BD para emitir EXPIRED/REVOKED/INVALID exacto.
 *       - miss  → cae al paso 5.
 *  5. Consulta BD (Token join Consumer, conexión `mysql`) + reglas:
 *       - no existe            → TOKEN_INVALID
 *       - expires_at < now     → TOKEN_EXPIRED
 *       - revoked_at != null   → TOKEN_REVOKED
 *       - Token.is_active=false   → TOKEN_INVALID
 *       - Consumer.is_active=false→ TOKEN_INVALID  (defensa en profundidad)
 *  6. Cachea bool y, en éxito, deja el Consumer en $request->attributes['consumer'].
 *
 * Octane-safe: sólo facades (Cache) y $request->attributes (request-scoped).
 * Nada estático mutable ni singletons de aplicación.
 */
class TokenAuthMiddleware
{
    public function handle(Request $request, Closure $next): mixed
    {
        $token = $this->extractBearer($request->header('Authorization'));
        $hash  = TokenHash::hash($token);

        $ttl = (int) config('debt.cache.token_ttl', 30);

        // 1. blacklist de revocados (Redis).
        if (Cache::has(CacheKeys::revoked($hash))) {
            throw AppError::tokenRevoked();
        }

        // 2. caché de validez (~30 s).
        $cached = Cache::get(CacheKeys::tokenValid($hash));

        if ($cached === true) {
            // Path positivo: carga sólo el Consumer por hash.
            $consumer = $this->loadConsumerByHash($hash);
            if ($consumer !== null) {
                $request->attributes->set('consumer', $consumer);

                return $next($request);
            }
            // Inconsistencia caché↔BD (ej. borrado tras cachear): invalidar y
            // re-evaluar contra BD para responder con código preciso.
            Cache::forget(CacheKeys::tokenValid($hash));
        }
        // cached === false → re-evalúa contra BD (emite código preciso).
        // cached === null  → miss; cae a la consulta BD.

        // 3. consulta BD (Token join Consumer en mysql) + reglas.
        $row = $this->loadTokenWithConsumer($hash);

        if ($row === null) {
            Cache::put(CacheKeys::tokenValid($hash), false, $ttl);
            throw AppError::tokenInvalid();
        }
        /** @var Token $tok */
        /** @var Consumer $consumer */
        [$tok, $consumer] = $row;
        $now = Carbon::now('UTC');

        // expires_at es naive UTC (BD); app timezone = UTC → comparación correcta.
        if ($tok->expires_at !== null && $tok->expires_at < $now) {
            Cache::put(CacheKeys::tokenValid($hash), false, $ttl);
            throw AppError::tokenExpired();
        }
        if ($tok->revoked_at !== null) {
            Cache::put(CacheKeys::tokenValid($hash), false, $ttl);
            throw AppError::tokenRevoked();
        }
        if ($tok->is_active !== true) {
            Cache::put(CacheKeys::tokenValid($hash), false, $ttl);
            throw AppError::tokenInvalid();
        }
        if ($consumer->is_active !== true) {
            // Consumer deshabilitado → su token no autentica (defensa en profundidad).
            Cache::put(CacheKeys::tokenValid($hash), false, $ttl);
            throw AppError::tokenInvalid();
        }

        // 4. cachear positivo y exponer el consumer al rate-limit.
        Cache::put(CacheKeys::tokenValid($hash), true, $ttl);
        $request->attributes->set('consumer', $consumer);

        return $next($request);
    }

    /**
     * Extrae el token plano desde `Authorization: Bearer <token>`.
     * Malformado/ausente → TOKEN_INVALID.
     */
    private function extractBearer(?string $authorization): string
    {
        if ($authorization === null || $authorization === '') {
            throw AppError::tokenInvalid();
        }
        $parts = explode(' ', $authorization, 2);
        if (count($parts) !== 2
            || strtolower($parts[0]) !== 'bearer'
            || trim($parts[1]) === ''
        ) {
            throw AppError::tokenInvalid();
        }

        return trim($parts[1]);
    }

    /** Carga sólo el Consumer asociado a un hash (path de caché positiva). */
    private function loadConsumerByHash(string $hash): ?Consumer
    {
        return Consumer::query()
            ->select('consumers.*')
            ->join('tokens', 'tokens.consumer_id', '=', 'consumers.id')
            ->where('tokens.token_hash', $hash)
            ->first();
    }

    /** Carga el par (Token, Consumer) por hash (path de validación completa). */
    private function loadTokenWithConsumer(string $hash): ?array
    {
        $tok = Token::query()
            ->where('token_hash', $hash)
            ->with('consumer')
            ->first();
        if ($tok === null || $tok->consumer === null) {
            return null;
        }

        return [$tok, $tok->consumer];
    }
}
