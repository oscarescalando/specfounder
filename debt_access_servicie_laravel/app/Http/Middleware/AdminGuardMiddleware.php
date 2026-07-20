<?php

namespace App\Http\Middleware;

use App\Exceptions\AppError;
use App\Support\TokenHash;
use Closure;
use Illuminate\Http\Request;

/**
 * Guardia de administración (ADR-0002): doble barrera para /admin/tokens.
 *
 *  1. Red interna: si el IP del cliente NO cae en algún CIDR configurado
 *     (debt.admin.internal_cidrs) → ADMIN_NETWORK_FORBIDDEN (403, fail-closed,
 *     sin revelar nada sobre credenciales).
 *  2. Credencial maestra Basic: decodifica `Authorization: Basic <user:pass>`
 *     y compara AMBOS componentes con hash_equals (anti-timing) contra
 *     debt.admin.user/password. Cualquier desfase → ADMIN_UNAUTHORIZED (401).
 *
 * El consumidor externo NUNCA llega aquí: la red lo bloquea antes.
 *
 * Octane-safe: sólo lectura de config/headers; nada estático mutable.
 */
class AdminGuardMiddleware
{
    public function handle(Request $request, Closure $next): mixed
    {
        $cidrs = $this->parseCidrs((string) config('debt.admin.internal_cidrs', ''));

        // 1. restricción de red (fail-closed sobre la red).
        if (!$this->isInternalIp((string) $request->ip(), $cidrs)) {
            throw AppError::adminNetworkForbidden();
        }

        // 2. credencial maestra Basic.
        $creds = $this->decodeBasic($request->header('Authorization'));
        if ($creds === null) {
            throw AppError::adminUnauthorized();
        }
        [$user, $password] = $creds;

        // Compara AMBOS en tiempo constante ANTES de decidir (anti-timing):
        // evita el corto-circuito que filtraría qué componente falló.
        $expectedUser = (string) config('debt.admin.user', '');
        $expectedPass = (string) config('debt.admin.password', '');
        $userOk = TokenHash::compare($user, $expectedUser);
        $passOk = TokenHash::compare($password, $expectedPass);
        if (!($userOk && $passOk)) {
            throw AppError::adminUnauthorized();
        }

        return $next($request);
    }

    /**
     * True si $host pertenece a alguna de las redes CIDR permitidas.
     *  - host vacío/inválido → false (fail-closed).
     *  - CIDRs inválidos se ignoran (no rompen la comparación).
     *  - sólo se comparan familias coincidentes (IPv4↔IPv4, IPv6↔IPv6).
     */
    public function isInternalIp(string $host, array $cidrs): bool
    {
        if ($host === '') {
            return false;
        }
        if (filter_var($host, FILTER_VALIDATE_IP) === false) {
            return false;
        }
        $hostIsV4 = filter_var($host, FILTER_VALIDATE_IP, FILTER_FLAG_IPV4) !== false;

        foreach ($cidrs as $cidr) {
            $cidr = trim($cidr);
            if ($cidr === '') {
                continue;
            }
            [$net, $maskStr] = $this->splitCidr($cidr);
            if ($net === null || filter_var($net, FILTER_VALIDATE_IP) === false) {
                continue;
            }
            $netIsV4 = filter_var($net, FILTER_VALIDATE_IP, FILTER_FLAG_IPV4) !== false;
            if ($hostIsV4 !== $netIsV4) {
                continue; // familias distintas: no comparables
            }

            $mask = $maskStr !== null ? (int) $maskStr : ($hostIsV4 ? 32 : 128);
            if ($hostIsV4) {
                if ($mask < 0 || $mask > 32) {
                    continue;
                }
                $maskLong = $mask === 0 ? 0 : ((-1 << (32 - $mask)) & 0xFFFFFFFF);
                if ((ip2long($host) & $maskLong) === (ip2long($net) & $maskLong)) {
                    return true;
                }
            } else {
                if ($mask < 0 || $mask > 128) {
                    continue;
                }
                if ($this->ipv6InCidr($host, $net, $mask)) {
                    return true;
                }
            }
        }

        return false;
    }

    /** Divide "ip/mask" o "ip" en [ip, mask|null]. ip inválida → [null, null]. */
    private function splitCidr(string $cidr): array
    {
        if (str_contains($cidr, '/')) {
            [$net, $mask] = explode('/', $cidr, 2);

            return [trim($net), trim($mask)];
        }

        return [trim($cidr), null];
    }

    /** Parsea el CSV de CIDRs en array (trim por elemento). */
    private function parseCidrs(string $csv): array
    {
        return array_map('trim', explode(',', $csv));
    }

    /**
     * Decodifica `Authorization: Basic <base64>` → [user, password] o null.
     * La password puede contener ':' (sólo se parte por la primera).
     */
    private function decodeBasic(?string $authorization): ?array
    {
        if ($authorization === null || $authorization === '') {
            return null;
        }
        $parts = explode(' ', $authorization, 2);
        if (count($parts) !== 2 || strtolower($parts[0]) !== 'basic') {
            return null;
        }
        $raw = base64_decode(trim($parts[1]), true);
        if ($raw === false) {
            return null;
        }
        // Valida UTF-8 estricto (rechaza secuencias malformadas).
        if (!mb_check_encoding($raw, 'UTF-8')) {
            return null;
        }
        $pos = strpos($raw, ':');
        if ($pos === false) {
            return null;
        }

        return [substr($raw, 0, $pos), substr($raw, $pos + 1)];
    }

    /** Comparación IPv6 en CIDR por bloques de 16 bits con inet_pton. */
    private function ipv6InCidr(string $host, string $net, int $mask): bool
    {
        $hostBin = @inet_pton($host);
        $netBin  = @inet_pton($net);
        if ($hostBin === false || $netBin === false) {
            return false;
        }
        $hostWords = unpack('n*', $hostBin); // 8 words de 16 bits (1-indexed)
        $netWords  = unpack('n*', $netBin);
        $remaining = $mask;
        for ($i = 1; $i <= 8; $i++) {
            if ($remaining <= 0) {
                return true; // todos los bits significativos coincidieron
            }
            $cmpBits  = min(16, $remaining);
            $maskWord = $cmpBits === 16 ? 0xFFFF : ((~0 << (16 - $cmpBits)) & 0xFFFF);
            if (($hostWords[$i] & $maskWord) !== ($netWords[$i] & $maskWord)) {
                return false;
            }
            $remaining -= $cmpBits;
        }

        return true;
    }
}
