<?php

namespace App\Services;

use App\Exceptions\AppError;
use App\Models\Consumer;
use App\Models\Token;
use App\Support\CacheKeys;
use App\Support\TokenHash;
use Carbon\Carbon;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;

/**
 * Lógica de tokens/consumers (ADR-0002), compartida por AdminTokenController y
 * los comandos Artisan (token:create / token:renew / token:revoke).
 *
 * Invariante «un token vigente por consumidor»: al crear se revocan los tokens
 * activos previos del consumer (rotación) antes de emitir uno nuevo.
 *
 * El token PLANO se devuelve únicamente en `create` (único lugar donde se expone).
 *
 * Conexión AGNÓSTICA del motor: usa la conexión por defecto (config database.default
 * → mysql | pgsql | sqlite | sqlsrv). Las BD externas RO (mysql_aradial, mysql_rate)
 * quedan fuera de aquí.
 *
 * Fechas en BD son naive UTC; se trabaja en UTC y la salida es ISO-8601 con 'Z'.
 * Octane-safe: sólo facades (DB/Cache) y variables locales.
 */
class TokenService
{
    /** origin_type válidos (enum de la BD). */
    private const VALID_ORIGINS = ['internal', 'external'];

    /**
     * Crea/obtiene consumer + emite token (con rotación). Devuelve atributos
     * incluyendo el token PLANO (único lugar donde se expone).
     *
     * @return array{id:int,consumer_id:int,consumer_name:string,token:string,expires_at:string,created_at:string}
     */
    public function create(string $consumerName, string $originType, float $expiresInDays): array
    {
        if ($consumerName === '' || ! in_array($originType, self::VALID_ORIGINS, true)) {
            throw AppError::invalidInput('consumer_name requerido y origin_type ∈ {internal,external}');
        }
        if ($expiresInDays <= 0) {
            throw AppError::invalidInput('expires_in_days debe ser positivo');
        }

        $plainToken = TokenHash::generate();
        $tokenHash = TokenHash::hash($plainToken);
        $now = Carbon::now('UTC');
        // timedelta(days=N) de Python admite fracción → unifico vía segundos.
        $expiresAt = $now->copy()->addSeconds((int) round($expiresInDays * 86400));

        // Captura para la respuesta / invalidación post-commit.
        $revokedHashes = [];
        $outTokenId = null;
        $outConsumerId = null;
        $outConsumerName = $consumerName;
        $outCreatedAt = null;

        DB::transaction(function () use (
            $consumerName, $originType, $tokenHash, $now, $expiresAt,
            &$revokedHashes, &$outTokenId, &$outConsumerId, &$outConsumerName, &$outCreatedAt
        ) {
            // 1. consumer existente (por name único) o nuevo.
            $consumer = Consumer::query()->where('name', $consumerName)->first();
            if ($consumer === null) {
                $consumer = new Consumer;
                $consumer->name = $consumerName;
                $consumer->origin_type = $originType;
                $consumer->is_active = true;
                $consumer->created_at = $now;
                $consumer->updated_at = $now;
                $consumer->save();
            } else {
                $outConsumerName = $consumer->name;
            }

            // 2. rotación: revoca tokens activos previos (un token vigente/consumer).
            $prevActive = Token::query()
                ->where('consumer_id', $consumer->id)
                ->where('is_active', true)
                ->whereNull('revoked_at')
                ->get();
            foreach ($prevActive as $t) {
                $t->revoked_at = $now;
                $t->is_active = false;
                $t->updated_at = $now;
                $t->save();
                $revokedHashes[] = $t->token_hash;
            }

            // 3. emite el nuevo token.
            $newToken = new Token;
            $newToken->consumer_id = $consumer->id;
            $newToken->token_hash = $tokenHash;
            $newToken->expires_at = $expiresAt;
            $newToken->is_active = true;
            $newToken->created_at = $now;
            $newToken->updated_at = $now;
            $newToken->save();

            $outTokenId = $newToken->id;
            $outConsumerId = $consumer->id;
            $outCreatedAt = $newToken->created_at;
        });

        // 4. tras commit: blacklista en caché los hashes revocados (evita
        //    inconsistencia caché↔BD si la transacción hubiera rolado atrás).
        foreach ($revokedHashes as $h) {
            $this->revokeHash($h);
        }

        return [
            'id' => $outTokenId,
            'consumer_id' => $outConsumerId,
            'consumer_name' => $outConsumerName,
            'token' => $plainToken, // plano: SOLO se devuelve aquí
            'expires_at' => $this->iso($expiresAt),
            'created_at' => $this->iso($outCreatedAt),
        ];
    }

    /**
     * Lista tokens join consumer (sin token plano), ordenados por id desc.
     *
     * @return list<array<string,mixed>>
     */
    public function list(): array
    {
        $rows = DB::table('tokens')
            ->join('consumers', 'consumers.id', '=', 'tokens.consumer_id')
            ->orderBy('tokens.id', 'desc')
            ->get([
                'tokens.id',
                'tokens.consumer_id',
                'consumers.name as consumer_name',
                'tokens.token_hash',
                'tokens.is_active',
                'tokens.expires_at',
                'tokens.revoked_at',
                'tokens.created_at',
            ]);

        return $rows->map(fn ($r) => $this->viewRow($r))->values()->all();
    }

    /**
     * Actualiza expires_at y/o is_active. Si ambos null → INVALID_INPUT.
     * No existe → 404. Devuelve la vista actualizada.
     *
     * @return array<string,mixed>
     */
    public function update(int $id, ?Carbon $expiresAt = null, ?bool $isActive = null): array
    {
        if ($expiresAt === null && $isActive === null) {
            throw AppError::invalidInput('Debe indicar expires_at y/o is_active');
        }

        $now = Carbon::now('UTC');
        $hash = null;
        $view = null;

        DB::transaction(function () use ($id, $expiresAt, $isActive, $now, &$hash, &$view) {
            $tok = Token::query()->find($id);
            if ($tok === null) {
                throw AppError::notFound('Token no encontrado');
            }
            if ($expiresAt !== null) {
                $tok->expires_at = $expiresAt;
            }
            if ($isActive !== null) {
                $tok->is_active = $isActive;
            }
            $tok->updated_at = $now;
            $tok->save();

            $hash = $tok->token_hash;
            $view = $this->viewFromModel($tok);
        });

        // Invalidar la validez cacheada para que el próximo GET /debt re-evalúe
        // contra BD con los nuevos expires_at / is_active.
        if ($hash !== null) {
            Cache::forget(CacheKeys::tokenValid($hash));
        }

        return $view;
    }

    /**
     * Revocación soft (revoked_at=ahora + is_active=false). No existe → 404.
     * Devuelve la vista actualizada.
     *
     * @return array<string,mixed>
     */
    public function revoke(int $id): array
    {
        $now = Carbon::now('UTC');
        $hash = null;
        $view = null;

        DB::transaction(function () use ($id, $now, &$hash, &$view) {
            $tok = Token::query()->find($id);
            if ($tok === null) {
                throw AppError::notFound('Token no encontrado');
            }
            $tok->revoked_at = $now;
            $tok->is_active = false;
            $tok->updated_at = $now;
            $tok->save();

            $hash = $tok->token_hash;
            $view = $this->viewFromModel($tok);
        });

        // Revoca en caché (invalida también la validez cacheada).
        if ($hash !== null) {
            $this->revokeHash($hash);
        }

        return $view;
    }

    /**
     * Elimina la fila físicamente (irreversible). No existe → 404.
     * Blacklista el hash en caché para matar su uso en vuelo.
     */
    public function delete(int $id): void
    {
        $hash = null;

        DB::transaction(function () use ($id, &$hash) {
            $tok = Token::query()->find($id);
            if ($tok === null) {
                throw AppError::notFound('Token no encontrado');
            }
            $hash = $tok->token_hash;
            $tok->delete();
        });

        if ($hash !== null) {
            $this->revokeHash($hash);
        }
    }

    // --- helpers -------------------------------------------------------------

    /**
     * Marca el hash como revocado en caché (blacklist TTL) e invalida la validez
     * cacheada, de modo que el próximo GET /debt re-evalúe contra BD.
     */
    private function revokeHash(string $hash): void
    {
        $blacklistTtl = (int) config('debt.cache.token_blacklist_ttl', 86400);
        Cache::put(CacheKeys::revoked($hash), 1, $blacklistTtl);
        Cache::forget(CacheKeys::tokenValid($hash));
    }

    /** Parsea un ISO-8601 (admite 'Z') → Carbon UTC. Inválido → INVALID_INPUT. */
    public static function parseUtc(mixed $value): Carbon
    {
        if (! is_string($value) || trim($value) === '') {
            throw AppError::invalidInput('expires_at inválido');
        }
        $v = trim($value);
        if (str_ends_with($v, 'Z') || str_ends_with($v, 'z')) {
            $v = substr($v, 0, -1).'+00:00';
        }
        try {
            return Carbon::parse($v)->setTimezone('UTC');
        } catch (\Throwable) {
            throw AppError::invalidInput('expires_at inválido: '.$value);
        }
    }

    /** Convierte entradas típicas (bool/int/string) a bool. Inválido → INVALID_INPUT. */
    public static function toBool(mixed $v): bool
    {
        if (is_bool($v)) {
            return $v;
        }
        if (is_int($v)) {
            return $v !== 0;
        }
        if (is_string($v)) {
            $l = strtolower(trim($v));
            if (in_array($l, ['1', 'true', 'yes', 'on'], true)) {
                return true;
            }
            if (in_array($l, ['0', 'false', 'no', 'off'], true)) {
                return false;
            }
        }
        throw AppError::invalidInput('is_active debe ser booleano');
    }

    /** ISO-8601 en UTC con sufijo 'Z'. null/'' permanece null. */
    private function iso(Carbon|string|null $dt): ?string
    {
        if ($dt === null || $dt === '') {
            return null;
        }
        $c = $dt instanceof Carbon ? $dt->copy()->setTimezone('UTC') : Carbon::parse($dt, 'UTC');

        return $c->format('Y-m-d\TH:i:s\Z');
    }

    /** Vista TokenView desde un modelo Token (carga perezosa del consumer). */
    private function viewFromModel(Token $tok): array
    {
        return [
            'id' => $tok->id,
            'consumer_id' => $tok->consumer_id,
            'consumer_name' => $tok->consumer?->name ?? '',
            'token_hash' => $tok->token_hash,
            'is_active' => (bool) $tok->is_active,
            'expires_at' => $this->iso($tok->expires_at),
            'revoked_at' => $this->iso($tok->revoked_at),
            'created_at' => $this->iso($tok->created_at),
        ];
    }

    /** Vista TokenView desde una fila de query-builder (join tokens↔consumers). */
    private function viewRow(object $r): array
    {
        return [
            'id' => (int) $r->id,
            'consumer_id' => (int) $r->consumer_id,
            'consumer_name' => $r->consumer_name ?? '',
            'token_hash' => $r->token_hash,
            'is_active' => (bool) $r->is_active,
            'expires_at' => $this->iso($r->expires_at),
            'revoked_at' => $this->iso($r->revoked_at),
            'created_at' => $this->iso($r->created_at),
        ];
    }
}
