<?php

namespace App\Services\Clients;

use App\Domain\Debt\Calc;
use App\Domain\Debt\FactorResolution;
use App\Exceptions\AppError;
use App\Support\CacheKeys;
use App\Support\Decimal;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Config;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;

/*
|----------------------------------------------------------------------
| Resolución del factor del catálogo Aradial (BD `mivnet4.aradial_services`, RO).
|----------------------------------------------------------------------
| Cache → BD. NO hay fuente de respaldo: la BD es la única fuente del factor.
|
| Reglas (SPEC + ADR-0004):
|   - Caché por motive (`debt:aradial:{motive_id}`, TTL aradial_ttl):
|     FactorResolution completo (incluido el factor ya cuantizado).
|   - 0 filas / recurrency != "Si" / rate vacío → FactorResolution(false,
|     null, null). NO es error; se usan montos originales.
|   - Aplica: tasa_aradial = rate (catálogo) y
|     factor = compute_factor(tasa_aradial, tasa_del_dia) (6 dec).
|   - Excepción de BD (conn/timeout, distinta de "sin registro") →
|     `AppError::factorSourceUnavailable()` (503).
|
| `motive_id` llega como str ("41"); la columna es BigInteger, por lo que se
| castea a int para la consulta. Un motive no numérico se trata como "no
| aplica" (no puede matchear el catálogo) y se cachea.
|
| Octane-safe: sin estado en propiedades; facades en cada llamada.
*/

class AradialClient
{
    /** Cache → BD; 0 filas/no-"Si"=false (no error); excepción de BD=503. */
    public function resolve(string $motive, string $tasaDelDia): FactorResolution
    {
        // 1. Caché ----------------------------------------------------------
        $cached = Cache::get(CacheKeys::aradial($motive));
        if ($cached instanceof FactorResolution) {
            Log::info('factor aradial desde caché', [
                'motive_id' => $motive,
                'aplica' => $cached->aplica,
            ]);

            return $cached;
        }

        // motive no numérico → no puede matchear el catálogo (BigInteger).
        if (! preg_match('/^-?\d+$/', $motive)) {
            Log::warning('motive_id no numérico, no aplica factor', ['motive_id' => $motive]);
            $fr = new FactorResolution(false, null, null);
            $this->cache($motive, $fr);

            return $fr;
        }

        $motiveInt = (int) $motive;

        // 2. BD -------------------------------------------------------------
        $t0 = microtime(true);
        try {
            $row = DB::connection('mysql_aradial')
                ->table('aradial_services')
                ->select(['recurrency', 'rate'])
                ->where('concept_motive_id', $motiveInt)
                ->first();
        } catch (\Throwable $e) {
            $latencyMs = (int) ((microtime(true) - $t0) * 1000);
            Log::error('BD aradial indisponible', [
                'motive_id' => $motive,
                'error' => $e::class,
                'latency_ms' => $latencyMs,
            ]);
            throw AppError::factorSourceUnavailable('No se pudo consultar el catálogo aradial');
        }

        $latencyMs = (int) ((microtime(true) - $t0) * 1000);

        // 3. Resolución -----------------------------------------------------
        if ($row === null) {
            Log::info('aradial sin registro para el motive', [
                'motive_id' => $motive,
                'latency_ms' => $latencyMs,
            ]);
            $fr = new FactorResolution(false, null, null);
        } else {
            $recurrency = (string) ($row->recurrency ?? '');
            $rateStr = $row->rate !== null ? (string) $row->rate : '';
            if ($recurrency !== 'Si' || $rateStr === '') {
                Log::info('aradial no recurre o sin rate, no aplica factor', [
                    'motive_id' => $motive,
                    'recurrency' => $recurrency,
                    'has_rate' => $rateStr !== '',
                    'latency_ms' => $latencyMs,
                ]);
                $fr = new FactorResolution(false, null, null);
            } else {
                $tasaAradial = Decimal::of($rateStr);
                $factor = Calc::computeFactor($tasaAradial, $tasaDelDia);
                Log::info('factor aradial resuelto', [
                    'motive_id' => $motive,
                    'tasa_aradial' => Decimal::str($tasaAradial),
                    'factor' => Decimal::str($factor),
                    'latency_ms' => $latencyMs,
                ]);
                $fr = new FactorResolution(true, $tasaAradial, $factor);
            }
        }

        $this->cache($motive, $fr);

        return $fr;
    }

    private function cache(string $motive, FactorResolution $fr): void
    {
        $ttl = (int) Config::get('debt.cache.aradial_ttl', 600);
        Cache::put(CacheKeys::aradial($motive), $fr, $ttl);
    }
}
