<?php

namespace App\Domain\Debt;

class FactorResolution
{
    public function __construct(
        public readonly bool $aplica,
        public readonly ?string $tasaAradial, // rate del catálogo (tasa_factor)
        public readonly ?string $factor,      // ratio interno 6 dec; null si no aplica
    ) {}
}
