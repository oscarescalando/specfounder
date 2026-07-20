<?php

namespace App\Http\Controllers;

use App\Exceptions\AppError;
use App\Services\TokenService;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

/**
 * CRUD admin de tokens (ADR-0002). Protegido por debt.admin (Basic + red interna).
 *
 * Toda la lógica vive en App\Services\TokenService (compartida con los comandos
 * Artisan token:create / token:renew / token:revoke). El controlador sólo valida
 * la entrada HTTP y conserva el contrato {error:{code,message}} + status.
 *
 * El token PLANO se devuelve únicamente en `store` (201). En index/update/destroy
 * nunca se expone el plano; sólo el hash.
 *
 * Octane-safe: el servicio es stateless (sólo facades DB/Cache).
 */
class AdminTokenController extends Controller
{
    public function __construct(private readonly TokenService $tokens) {}

    /**
     * POST /admin/tokens — crea/obtiene consumer + emite token (con rotación).
     * Devuelve el token plano (único lugar donde se expone). 201.
     */
    public function store(Request $request): JsonResponse
    {
        $consumerName = trim((string) $request->input('consumer_name', ''));
        $originType = (string) $request->input('origin_type', '');
        $expiresInDays = $request->input('expires_in_days');

        // El service valida origin_type y consumer_name, pero expires_in_days se
        // normaliza aquí para dar un 400 claro antes de entrar al servicio.
        if (! is_numeric($expiresInDays) || (float) $expiresInDays <= 0) {
            throw AppError::invalidInput('expires_in_days debe ser positivo');
        }

        $result = $this->tokens->create($consumerName, $originType, (float) $expiresInDays);

        return response()->json($result, 201);
    }

    /**
     * GET /admin/tokens — lista tokens join consumer (sin token plano),
     * ordenados por id desc.
     */
    public function index(): JsonResponse
    {
        return response()->json($this->tokens->list());
    }

    /**
     * DELETE /admin/tokens/{id} — revoca un token (soft).
     * No existe → 404. Devuelve la vista actualizada.
     */
    public function destroy(int $id): JsonResponse
    {
        return response()->json($this->tokens->revoke($id));
    }

    /**
     * PATCH /admin/tokens/{id} — actualiza expires_at y/o is_active.
     * Si ninguno → 400. No existe → 404. Devuelve la vista actualizada.
     */
    public function update(int $id, Request $request): JsonResponse
    {
        $expiresAtInput = $request->input('expires_at');
        $isActiveInput = $request->input('is_active');

        $newExpires = $expiresAtInput !== null ? TokenService::parseUtc($expiresAtInput) : null;
        $isActive = $isActiveInput !== null ? TokenService::toBool($isActiveInput) : null;

        return response()->json($this->tokens->update($id, $newExpires, $isActive));
    }
}
