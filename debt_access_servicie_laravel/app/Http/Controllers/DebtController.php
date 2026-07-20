<?php

namespace App\Http\Controllers;

use App\Services\DebtService;
use Illuminate\Http\JsonResponse;

/*
|----------------------------------------------------------------------
| Controller del endpoint `GET /debt/{contract_id}` (SPEC §4).
|----------------------------------------------------------------------
| Delega la orquestación en DebtService y devuelve 200 con el array
| {tiene_deuda, totales, detalles}. Los errores AppError (502/503) ya se
| renderizan a JSON en bootstrap/app.php (renderable), por lo que aquí no se
| envuelven en try/catch: suben al handler de excepciones de Laravel.
|
| El middleware `debt.auth` (token) y `debt.ratelimit` (límites) se aplican en
| la definición de la ruta (routes/api.php).
*/

class DebtController extends Controller
{
    public function __construct(private DebtService $service) {}

    /** 200 con el array de deuda transformada. */
    public function show(int $contractId): JsonResponse
    {
        return response()->json($this->service->getDebt($contractId), 200);
    }
}
