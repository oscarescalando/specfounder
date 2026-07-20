<?php

namespace App\Support;

/*
| Claves de caché Redis centralizadas (las usan clientes, auth y seeder).
*/

final class CacheKeys
{
    public static function rateToday(): string { return 'debt:rate:today'; }
    public static function rateOrigin(): string { return 'debt:rate:today:origin'; }
    public static function aradial(string $motive): string { return "debt:aradial:{$motive}"; }
    public static function tokenValid(string $hash): string { return "debt:tokval:{$hash}"; }
    public static function revoked(string $hash): string { return "debt:revoked:{$hash}"; }
    public static function rlConsumer(int $id): string { return "debt:rl:consumer:{$id}"; }
    public static function rlGlobal(): string { return 'debt:rl:global'; }
}
