<?php

use App\Http\Controllers\AdminTokenController;
use App\Http\Controllers\DebtController;
use Illuminate\Support\Facades\Route;

/*
| Rutas del microservicio (servidas en raíz, sin prefijo /api).
| Ver bootstrap/app.php (cargadas vía Route::middleware('api')).
*/

Route::get('/health', fn () => response()->json(['status' => 'ok']));

// Consumo de deuda (token + rate-limit).
Route::get('/debt/{contract_id}', [DebtController::class, 'show'])
    ->middleware(['debt.auth', 'debt.ratelimit'])
    ->where('contract_id', '[0-9]+');

// Administración de tokens (Basic + red interna).
Route::prefix('/admin/tokens')->middleware('debt.admin')->group(function () {
    Route::post('/', [AdminTokenController::class, 'store']);
    Route::get('/', [AdminTokenController::class, 'index']);
    Route::delete('/{id}', [AdminTokenController::class, 'destroy'])->whereNumber('id');
    Route::patch('/{id}', [AdminTokenController::class, 'update'])->whereNumber('id');
});
