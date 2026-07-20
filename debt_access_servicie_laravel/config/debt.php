<?php

/*
|----------------------------------------------------------------------
| Configuración del microservicio de deuda (debt_access_servicie_laravel)
|----------------------------------------------------------------------
| Paridad con la implementación Python (ADR-0001): mismos valores, mismas
| reglas. ROUND_MODE define la política de decimales (truncate por defecto).
*/

return [

    'round_mode' => env('ROUND_MODE', 'truncate'), // truncate | round

    'external' => [
        'getcontractdebt_url' => env('GETCONTRACTDEBT_URL', 'http://172.30.89.28/api/getcontractdebt'),
        'getcontractdebt_method' => env('GETCONTRACTDEBT_METHOD', 'POST'), // la API real exige POST
        'getcontractdebt_timeout' => (float) env('GETCONTRACTDEBT_TIMEOUT', 3.0),
        'getcontractdebt_retries' => (int) env('GETCONTRACTDEBT_RETRIES', 2),
        'getcontractdebt_auth_header' => env('GETCONTRACTDEBT_AUTH_HEADER', ''),
        'getcontractdebt_auth_value' => env('GETCONTRACTDEBT_AUTH_VALUE', ''),
        'getexchangerate_url' => env('GETEXCHANGERATE_URL', 'http://172.30.89.28/api/getexchangerate'),
        'getexchangerate_timeout' => (float) env('GETEXCHANGERATE_TIMEOUT', 2.0),
    ],

    'token_pepper' => env('TOKEN_PEPPER', 'DEV_LOCAL_PEPPER_CHANGE_ME'),

    'admin' => [
        'user' => env('ADMIN_MASTER_USER', 'admin'),
        'password' => env('ADMIN_MASTER_PASSWORD', 'admin'),
        // CIDRs permitidos para /admin (CSV)
        'internal_cidrs' => env('INTERNAL_CIDRS', '127.0.0.0/8,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16'),
    ],

    'rate_limit' => [
        'per_consumer_per_min' => (int) env('RATE_LIMIT_PER_CONSUMER_PER_MIN', 120),
        'global_per_min' => (int) env('RATE_LIMIT_GLOBAL_PER_MIN', 6000),
    ],

    'cache' => [
        'rate_ttl' => (int) env('CACHE_RATE_TTL', 86400),
        'aradial_ttl' => (int) env('CACHE_ARADIAL_TTL', 600),
        'token_ttl' => (int) env('TOKEN_CACHE_TTL', 30),
        'token_blacklist_ttl' => (int) env('TOKEN_BLACKLIST_TTL', 86400),
    ],
];
