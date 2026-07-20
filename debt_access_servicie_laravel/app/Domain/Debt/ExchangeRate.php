<?php

namespace App\Domain\Debt;

class ExchangeRate
{
    public function __construct(
        public readonly string $rate,
        public readonly string $origin, // 'db' | 'api'
    ) {}
}
