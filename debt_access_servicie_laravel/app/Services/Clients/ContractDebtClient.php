<?php

namespace App\Services\Clients;

use App\Domain\Debt\ContractDebtResult;
use App\Domain\Debt\RawConcept;
use App\Domain\Debt\RawNote;
use App\Exceptions\AppError;
use App\Support\Decimal;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Client\Response;
use Illuminate\Support\Facades\Config;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

/*
|----------------------------------------------------------------------
| Cliente de la fuente externa `getcontractdebt` (ADR-0003: SIN caché).
|----------------------------------------------------------------------
| POST `getcontractdebt_url` con body `{"contract_id": N}`. Cabeceras Accept
| y Content-Type JSON, más auth opcional (auth_header/auth_value de config).
|
| Resiliencia (ADR-0004, fail-safe):
|   - Reintentos transitorios (2 configurables) SÓLO para ConnectionException
|     (conexión/timeout) y status >= 500, con backoff exponencial. Los 4xx se
|     devuelven sin reintento (fallos definitivos).
|   - Tras agotar reintentos: timeout/conn/5xx/4xx/malformado →
|     `AppError::debtSourceUnavailable()` (502). La API real siempre responde
|     200; cualquier no-2xx es una anomalía que el servicio trata como
|     indisponible (fail-safe).
|
| Parsing (realidad verificada de la fuente):
|   - 200 array de notas → ContractDebtResult(tiene_deuda=true, notes).
|   - 200 objeto {message:"Debt Not Exist",status:"failure"} →
|     ContractDebtResult(tiene_deuda=false, notes=[]).
|   - `amount` (nota y concepto) se parsea con Decimal::of (nunca float).
|
| Octane-safe: sin estado en propiedades; config leída en cada llamada.
*/

class ContractDebtClient
{
    /** POST getcontractdebt; 502 si el fallo persiste; parsea notas con Decimal::of. */
    public function get(int $contractId): ContractDebtResult
    {
        $url = (string) Config::get('debt.external.getcontractdebt_url');
        $timeout = (float) Config::get('debt.external.getcontractdebt_timeout', 3.0);
        $retries = (int) Config::get('debt.external.getcontractdebt_retries', 2);
        $authHeader = (string) Config::get('debt.external.getcontractdebt_auth_header', '');
        $authValue = (string) Config::get('debt.external.getcontractdebt_auth_value', '');

        $headers = ['Accept' => 'application/json', 'Content-Type' => 'application/json'];
        if ($authHeader !== '' && $authValue !== '') {
            $headers[$authHeader] = $authValue;
        }

        $t0 = microtime(true);

        try {
            $response = $this->requestWithRetry(
                fn () => Http::withHeaders($headers)
                    ->timeout($timeout)
                    ->post($url, ['contract_id' => $contractId]),
                $timeout,
                $retries,
            );
        } catch (ConnectionException $e) {
            $latencyMs = (int) ((microtime(true) - $t0) * 1000);
            Log::error('fuente de deuda indisponible', [
                'contract_id' => $contractId,
                'error' => $e::class,
                'latency_ms' => $latencyMs,
            ]);
            throw AppError::debtSourceUnavailable('No se pudo contactar con la fuente de deuda');
        }

        $latencyMs = (int) ((microtime(true) - $t0) * 1000);

        // Cualquier no-2xx tras reintentos → indisponible (fail-safe 502).
        if ($response->status() >= 400) {
            Log::error('fuente de deuda respondió con error HTTP', [
                'contract_id' => $contractId,
                'status' => $response->status(),
                'latency_ms' => $latencyMs,
            ]);
            throw AppError::debtSourceUnavailable('La fuente de deuda respondió con error');
        }

        $payload = $response->json();
        if ($payload === null) {
            Log::error('respuesta de deuda no es JSON válido', [
                'contract_id' => $contractId,
                'latency_ms' => $latencyMs,
            ]);
            throw AppError::debtSourceUnavailable('Respuesta de deuda malformada');
        }

        $result = $this->parse($payload, $contractId);
        Log::info('deuda obtenida', [
            'contract_id' => $contractId,
            'tiene_deuda' => $result->tiene_deuda,
            'notas' => count($result->notes),
            'status' => $response->status(),
            'latency_ms' => $latencyMs,
        ]);

        return $result;
    }

    /**
     * Reintenta SÓLO fallos transitorios (ConnectionException y 5xx) con backoff.
     * Los 4xx se devuelven sin reintento (el llamador decide). Tras agotar
     * reintentos: un 5xx se devuelve (última respuesta) y una excepción se
     * relanza (el llamador la envuelve en AppError).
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

    // --- Parsing ----------------------------------------------------------

    private function parse(mixed $payload, int $contractId): ContractDebtResult
    {
        // 200 array de notas → tiene deuda.
        if (is_array($payload) && array_is_list($payload)) {
            $notes = [];
            foreach ($payload as $n) {
                if (is_array($n)) {
                    $notes[] = $this->parseNote($n);
                }
            }

            return new ContractDebtResult(true, $notes);
        }

        // 200 objeto: mensaje "Debt Not Exist" o status "failure" → sin deuda.
        if (is_array($payload)) {
            $msg = trim((string) ($payload['message'] ?? ''));
            $status = trim((string) ($payload['status'] ?? ''));
            if ($msg === 'Debt Not Exist' || $status === 'failure') {
                return new ContractDebtResult(false, []);
            }
        }

        // Forma inesperada: fail-safe sin deuda + advertencia (no romper al usuario).
        Log::warning('respuesta 200 con forma inesperada', [
            'contract_id' => $contractId,
            'payload_type' => gettype($payload),
            'payload_keys' => is_array($payload) ? array_keys($payload) : null,
        ]);

        return new ContractDebtResult(false, []);
    }

    /** @param  array<string,mixed>  $n */
    private function parseNote(array $n): RawNote
    {
        $concepts = [];
        foreach (($n['concepts'] ?? []) as $c) {
            if (is_array($c)) {
                $concepts[] = $this->parseConcept($c);
            }
        }

        return new RawNote(
            id: $this->optStr($n['id'] ?? null) ?? '',
            amount: Decimal::of($n['amount'] ?? null),
            start_date: $this->optStr($n['start_date'] ?? null),
            end_date: $this->optStr($n['end_date'] ?? null),
            concepts: $concepts,
        );
    }

    /** @param  array<string,mixed>  $c */
    private function parseConcept(array $c): RawConcept
    {
        $mid = $c['concept_motive_id'] ?? null;
        $mid = ($mid !== null && $mid !== '') ? (string) $mid : null;

        return new RawConcept(
            concept_motive_id: $mid,
            amount: Decimal::of($c['amount'] ?? null),
            raw: $c,
        );
    }

    private function optStr(mixed $v): ?string
    {
        return $v !== null ? (string) $v : null;
    }
}
