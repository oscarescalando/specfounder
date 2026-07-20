<?php

namespace App\Exceptions;

use RuntimeException;

/*
| Error de aplicación → payload uniforme {error:{code,message}}.
| Una sola clase con fábricas por tipo (code estable + status HTTP).
| El render vive en bootstrap/app.php.
*/

class AppError extends RuntimeException
{
    public function __construct(
        public readonly string $errorCode,
        public readonly int $status,
        string $message = '',
    ) {
        // No redeclarar Exception::$code (no readonly en el padre). Usamos $errorCode.
        parent::__construct($message !== '' ? $message : $errorCode);
    }

    /** @return array<string,mixed> */
    public function toPayload(): array
    {
        return ['error' => ['code' => $this->errorCode, 'message' => $this->message]];
    }

    // --- Autenticación / autorización ---
    public static function tokenInvalid(string $msg = 'Token inválido'): self { return new self('TOKEN_INVALID', 401, $msg); }
    public static function tokenExpired(string $msg = 'El token ha expirado'): self { return new self('TOKEN_EXPIRED', 401, $msg); }
    public static function tokenRevoked(string $msg = 'El token fue revocado'): self { return new self('TOKEN_REVOKED', 401, $msg); }
    public static function originForbidden(string $msg = 'Origen no autorizado'): self { return new self('ORIGIN_FORBIDDEN', 403, $msg); }
    public static function adminUnauthorized(string $msg = 'Credenciales de administración inválidas'): self { return new self('ADMIN_UNAUTHORIZED', 401, $msg); }
    public static function adminNetworkForbidden(string $msg = 'Acceso administrativo permitido solo desde la red interna'): self { return new self('ADMIN_NETWORK_FORBIDDEN', 403, $msg); }

    // --- Abuso ---
    public static function rateLimitExceeded(string $msg = 'Se ha excedido el límite de uso'): self { return new self('RATE_LIMIT_EXCEEDED', 429, $msg); }

    // --- Dependencias (fail-safe ADR-0004) ---
    public static function debtSourceUnavailable(string $msg = 'No se pudo obtener la deuda del contrato'): self { return new self('DEBT_SOURCE_UNAVAILABLE', 502, $msg); }
    public static function rateUnavailable(string $msg = 'No se pudo obtener la tasa del día'): self { return new self('RATE_UNAVAILABLE', 503, $msg); }
    public static function factorSourceUnavailable(string $msg = 'No se pudo resolver el factor del catálogo'): self { return new self('FACTOR_SOURCE_UNAVAILABLE', 503, $msg); }

    // --- Admin local (404/400) ---
    public static function notFound(string $msg = 'No encontrado'): self { return new self('NOT_FOUND', 404, $msg); }
    public static function invalidInput(string $msg = 'Parámetro de entrada inválido'): self { return new self('INVALID_INPUT', 400, $msg); }

    // --- Inesperado ---
    public static function internal(string $msg = 'Error inesperado del servicio'): self { return new self('INTERNAL_ERROR', 500, $msg); }
}
