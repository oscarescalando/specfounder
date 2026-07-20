<?php

namespace App\Services\Clients;

use App\Domain\Debt\ExchangeRate;
use App\Exceptions\AppError;
use App\Support\CacheKeys;
use App\Support\Decimal;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Config;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;

/*
|----------------------------------------------------------------------
| Resolución de la tasa del día con cadena fail-safe: cache → BD → API.
|----------------------------------------------------------------------
| Orden (SPEC):
|   1. Caché Redis (`rate:today`): si hay, se devuelve sin tocar fuentes.
|   2. BD `caja_v2.exchange_rate_responses` (origin="db"): fila de hoy
|      (CURDATE), última por id. Si hay, se cachea y se devuelve.
|   3. API `getexchangerate` (origin="api", delega en ExchangeRateClient):
|      fallback si la BD no tiene fila de hoy o falla la conexión.
|
| Si AMBAS fuentes (BD + API) fallan → `AppError::rateUnavailable()` (503).
|
| Origen y trazabilidad: `ExchangeRate::origin` es "db"|"api" y se usa sólo
| para observabilidad (no participa en el cálculo). Para preservar el origen
| real en caché se guarda un valor paralelo en `rate:today:origin` (mismo
| TTL); si faltase (cache frío parcial), se asume "db".
|
| Octane-safe: sin estado en propiedades; facades en cada llamada.
*/

class RateResolver
{
    public function __construct(private ExchangeRateClient $api) {}

    /** Resuelve la tasa del día: caché → BD → API. 503 si ambas fuentes fallan. */
    public function today(): ExchangeRate
    {
        // 1. Caché ----------------------------------------------------------
        $cached = Cache::get(CacheKeys::rateToday());
        if ($cached !== null) {
            $origin = $this->cachedOrigin();
            Log::info('tasa desde caché', ['rate' => Decimal::str((string) $cached), 'origin' => $origin]);

            return new ExchangeRate(Decimal::of((string) $cached), $origin);
        }

        // 2. BD (origin="db") ----------------------------------------------
        $fromDb = $this->fromDb();
        if ($fromDb !== null) {
            $this->persistCache($fromDb);
            Log::info('tasa resuelta vía BD', ['rate' => Decimal::str($fromDb->rate), 'origin' => 'db']);

            return $fromDb;
        }

        // 3. API (origin="api") — último recurso ---------------------------
        try {
            $fromApi = $this->api->getToday();
        } catch (AppError $e) {
            Log::error('BD y API de tasa fallaron', [
                'bd_empty' => true,
                'error' => $e->errorCode,
            ]);
            throw AppError::rateUnavailable('No se pudo obtener la tasa del día (BD y API fallaron)');
        }

        $this->persistCache($fromApi);
        Log::info('tasa resuelta vía API', ['rate' => Decimal::str($fromApi->rate), 'origin' => 'api']);

        return $fromApi;
    }

    /**
     * Lee la tasa de hoy desde la BD, o null si no hay fila / falla la conexión.
     * Un fallo de conexión (no "sin fila") se traga y devuelve null para que el
     * orquestador caiga al fallback de API; se registra como advertencia.
     */
    private function fromDb(): ?ExchangeRate
    {
        $t0 = microtime(true);

        try {
            $row = DB::connection('mysql_rate')
                ->table('exchange_rate_responses')
                ->select('rate')
                ->whereRaw('date = CURDATE()')
                ->orderByDesc('id')
                ->limit(1)
                ->first();
        } catch (\Throwable $e) {
            $latencyMs = (int) ((microtime(true) - $t0) * 1000);
            Log::warning('BD de tasa falló, fallback a API', [
                'error' => $e::class,
                'latency_ms' => $latencyMs,
            ]);

            return null;
        }

        $latencyMs = (int) ((microtime(true) - $t0) * 1000);

        if ($row === null) {
            Log::info('BD de tasa sin fila para hoy, fallback a API', [
                'latency_ms' => $latencyMs,
            ]);

            return null;
        }

        Log::info('fila de tasa leída de BD', [
            'rate' => $row->rate,
            'row_id' => $row->id ?? null,
            'latency_ms' => $latencyMs,
        ]);

        return new ExchangeRate(Decimal::of((string) $row->rate), 'db');
    }

    /** Cachea la tasa (string) y el origen paralelo, mismo TTL. */
    private function persistCache(ExchangeRate $rate): void
    {
        $ttl = (int) Config::get('debt.cache.rate_ttl', 86400);
        Cache::put(CacheKeys::rateToday(), $rate->rate, $ttl);
        Cache::put(CacheKeys::rateOrigin(), $rate->origin, $ttl);
    }

    private function cachedOrigin(): string
    {
        $v = Cache::get(CacheKeys::rateOrigin());

        return ($v === 'db' || $v === 'api') ? $v : 'db';
    }
}
