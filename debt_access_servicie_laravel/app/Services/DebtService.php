<?php

namespace App\Services;

use App\Domain\Debt\Calc;
use App\Services\Clients\AradialClient;
use App\Services\Clients\ContractDebtClient;
use App\Services\Clients\RateResolver;
use Illuminate\Support\Facades\Log;

/*
|----------------------------------------------------------------------
| Orquestación de la consulta de deuda transformada (SPEC §4 happy + error).
|----------------------------------------------------------------------
| Pipeline:
|   1. `getcontractdebt` → deuda cruda (502 si la fuente cae).
|   2. tasa del día: caché → BD → API (503 si ambas fallan). Se resuelve
|      siempre: incluso sin deuda, totales.tasa_del_dia forma parte del contrato.
|   3. "Debt Not Exist" → 200 con totales en cero (tasa_del_día incluida).
|   4. factor por motive: primer `concept_motive_id` válido de cada nota →
|      aradial (sin registro → no aplica; BD caída → 503 fail-safe).
|   5. `Calc::assemble` produce `{tiene_deuda, totales, detalles}`.
|
| Todos los errores de dependencia ya son `AppError` (502/503) y suben hasta
| el handler de bootstrap/app.php, que los traduce a `{error:{code,message}}`.
|
| Octane-safe: sin estado en propiedades besides los clientes inyectados (ellos
| tampoco guardan estado entre llamadas).
*/

class DebtService
{
    public function __construct(
        private ContractDebtClient $debt,
        private RateResolver $rate,
        private AradialClient $aradial,
    ) {}

    /** Devuelve el array {tiene_deuda, totales, detalles} para un contrato. */
    public function getDebt(int $contractId): array
    {
        Log::info('consulta de deuda', ['contract_id' => $contractId]);

        // 1. Fuente de deuda (502 si persiste el fallo).
        $result = $this->debt->get($contractId);

        // 2. Tasa del día (503 si BD y API fallan).
        $rate = $this->rate->today();

        // 3. "Debt Not Exist" → 200 con detalles [] y totales en cero.
        if (! $result->tiene_deuda) {
            Log::info('sin deuda (Debt Not Exist)', ['contract_id' => $contractId]);

            return Calc::assemble([], $rate, []);
        }

        // 4. Resolver factor por motive (uno por nota: el primer motive válido).
        //    Motives None (sin concepto válido) → no aplica factor en assemble.
        $motives = [];
        foreach ($result->notes as $note) {
            $motive = Calc::resolveMotive($note);
            if ($motive !== null) {
                $motives[$motive] = true;
            }
        }

        $factorByMotive = [];
        foreach (array_keys($motives) as $motive) {
            // 503 si la BD aradial cae (≠ sin registro, que es no-aplica).
            $factorByMotive[$motive] = $this->aradial->resolve($motive, $rate->rate);
        }

        // 5. Ensamblar {tiene_deuda, totales, detalles}.
        $response = Calc::assemble($result->notes, $rate, $factorByMotive);
        Log::info('deuda transformada', [
            'contract_id' => $contractId,
            'notas' => count($response['detalles']),
            'tasa_del_dia' => $response['totales']['tasa_del_dia'],
            'tasa_factor' => $response['totales']['tasa_factor'],
        ]);

        return $response;
    }
}
