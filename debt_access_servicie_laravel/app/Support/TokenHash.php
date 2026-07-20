<?php

namespace App\Support;

use Illuminate\Support\Facades\Config;

/*
| Hashing determinista de tokens (HMAC-SHA256 + pepper) — espejo de Python.
| Permite lookup O(1) por token_hash. Pepper estable por entorno.
*/

class TokenHash
{
    public static function hash(string $token): string
    {
        return hash_hmac('sha256', $token, self::pepper());
    }

    public static function generate(): string
    {
        // ~43 chars url-safe (bin2hex da 64 hex; usamos random_bytes)
        return rtrim(strtr(base64_encode(random_bytes(32)), '+/', '-_'), '=');
    }

    public static function compare(string $a, string $b): bool
    {
        return hash_equals($a, $b);
    }

    public static function pepper(): string
    {
        return (string) Config::get('debt.token_pepper', 'DEV_LOCAL_PEPPER_CHANGE_ME');
    }
}
