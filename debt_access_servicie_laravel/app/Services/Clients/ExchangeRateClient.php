<?php

namespace App\Services\Clients;

use App\Domain\Debt\ExchangeRate;
use App\Exceptions\AppError;
use App\Support\Decimal;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Client\Response;
use Illuminate\Support\Facades\Config;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

/*
|----------------------------------------------------------------------
| Cliente de la API externa `getexchangerate` (fuente de respaldo de la tasa).
|----------------------------------------------------------------------
| GET `getexchangerate_url` → {data:{exchange:{rate:"709.6935",...}}}.
|
| Es la fuente ALTERNATIVA del RateResolver (origin="api"). Por eso, cualquier
| fallo (timeout/conn/5xx/4xx/malformado) se traduce en `AppError::rateUnavailable()`
| (503): el orquestador ya intentó la BD antes y ésta es la última opción.
|
| Reintentos transitorios (2) SÓLO para ConnectionException y 5xx con backoff;
| los 4xx no reintentan. `rate` se parsea con Decimal::of (nunca float).
|
| Octane-safe: sin estado en propiedades; config leída en cada llamada.
*/

class ExchangeRateClient
{
    /** GET getexchangerate; origin='api'; lanza AppError::rateUnavailable si falla. */
    public function getToday(): ExchangeRate
    {
        $url = (string) Config::get('debt.external.getexchangerate_url');
        $timeout = (float) Config::get('debt.external.getexchangerate_timeout', 2.0);

        $t0 = microtime(true);

        try {
            $response = $this->requestWithRetry(
                fn () => Http::withHeaders(['Accept' => 'application/json'])
                    ->timeout($timeout)
                    ->get($url),
                $timeout,
                2,
            );
        } catch (ConnectionException $e) {
            $latencyMs = (int) ((microtime(true) - $t0) * 1000);
            Log::error('API de tasa indisponible', [
                'error' => $e::class,
                'latency_ms' => $latencyMs,
            ]);
            throw AppError::rateUnavailable('No se pudo contactar con la API de tasa');
        }

        $latencyMs = (int) ((microtime(true) - $t0) * 1000);

        if ($response->status() >= 400) {
            Log::error('API de tasa respondió con error HTTP', [
                'status' => $response->status(),
                'latency_ms' => $latencyMs,
            ]);
            throw AppError::rateUnavailable('La API de tasa respondió con error');
        }

        $payload = $response->json();
        $rateRaw = $payload['data']['exchange']['rate'] ?? null;

        if ($rateRaw === null) {
            Log::error('respuesta de tasa malformada', [
                'latency_ms' => $latencyMs,
            ]);
            throw AppError::rateUnavailable('Respuesta de tasa malformada');
        }

        $rate = Decimal::of($rateRaw);
        Log::info('tasa obtenida vía API', [
            'rate' => Decimal::str($rate),
            'status' => $response->status(),
            'latency_ms' => $latencyMs,
        ]);

        return new ExchangeRate($rate, 'api');
    }

    /**
     * Reintenta SÓLO fallos transitorios (ConnectionException y 5xx) con backoff.
     * Los 4xx se devuelven sin reintento. Tras agotar reintentos: un 5xx se
     * devuelve y una excepción se relanza.
     */
    private function requestWithRetry(\Closure $send, float $timeout, int $retries): Response
    {
        $maxAttempts = 1 + max(0, $retries);

        for ($attempt = 1; $attempt <= $maxAttempts; $attempt++) {
            try {
                $response = $send();
            } catch (ConnectionException $e) {
                if ($attempt <= $retries) {
                    Log::warning('error transitorio, reintentando', [
                        'attempt' => $attempt,
                        'error' => $e::class,
                    ]);
                    usleep($this->backoffMicros($attempt));

                    continue;
                }
                throw $e;
            }

            if ($response->status() >= 500 && $attempt <= $retries) {
                Log::warning('respuesta 5xx transitoria, reintentando', [
                    'status' => $response->status(),
                    'attempt' => $attempt,
                ]);
                usleep($this->backoffMicros($attempt));

                continue;
            }

            return $response;
        }

        // Inalcanzable: el bucle siempre retorna o relanza en su última iteración.
        throw new \LogicException('requestWithRetry: estado inalcanzable');
    }

    /** Backoff exponencial: base 0.1s * 2^(attempt-1) → 0.1s, 0.2s, ... */
    private function backoffMicros(int $attempt): int
    {
        return (int) (100000 * (2 ** ($attempt - 1)));
    }
}
