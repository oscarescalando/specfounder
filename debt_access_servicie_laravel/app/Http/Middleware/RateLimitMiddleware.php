<?php

namespace App\Http\Middleware;

use App\Exceptions\AppError;
use App\Models\Consumer;
use App\Support\CacheKeys;
use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;

/**
 * Rate-limit por consumidor (SPEC §3, SC-4): contador de ventana fija 60 s.
 *
 * Dos techos independientes (ambos deben cumplirse):
 *  - por consumidor:  rl:consumer:{id} ≤ rate_limit.per_consumer_per_min
 *  - global servicio: rl:global         ≤ rate_limit.global_per_min
 *
 * Lee el Consumer resuelto por TokenAuthMiddleware desde $request->attributes
 * (Octane-safe: request-scoped). Si falta → 401 TOKEN_INVALID (no debería
 * contabilizarse sin autenticar).
 *
 * Implementación race-free con la facade Cache (portable entre stores):
 *   Cache::add(key, 0, 60)   → SETNX+EXPIRE: fija valor 0 y TTL 60 sólo si la
 *                              clave no existe (no refresca el TTL de una clave
 *                              existente → ventana fija real de 60 s).
 *   Cache::increment(key)    → INCR.
 * Equivale al INCR+EXPIRE NX de la referencia Python, sin acoplarse a phpredis.
 */
class RateLimitMiddleware
{
    private const WINDOW_SECONDS = 60;

    public function handle(Request $request, Closure $next): mixed
    {
        $consumer = $request->attributes->get('consumer');
        if (!$consumer instanceof Consumer) {
            // Sin consumer autenticado previo: no se contabiliza.
            throw AppError::tokenInvalid();
        }

        $perConsumer = (int) config('debt.rate_limit.per_consumer_per_min', 120);
        $global      = (int) config('debt.rate_limit.global_per_min', 6000);

        // 1. techo por consumidor (más fino; fallo rápido en el caso común).
        $cKey = CacheKeys::rlConsumer((int) $consumer->id);
        Cache::add($cKey, 0, self::WINDOW_SECONDS);
        $cCount = (int) Cache::increment($cKey);
        if ($cCount > $perConsumer) {
            throw AppError::rateLimitExceeded();
        }

        // 2. techo global del servicio (backstop de protección).
        $gKey = CacheKeys::rlGlobal();
        Cache::add($gKey, 0, self::WINDOW_SECONDS);
        $gCount = (int) Cache::increment($gKey);
        if ($gCount > $global) {
            throw AppError::rateLimitExceeded();
        }

        return $next($request);
    }
}
