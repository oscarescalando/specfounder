<?php

namespace App\Domain\Debt;

class RawConcept
{
    public function __construct(
        public readonly ?string $concept_motive_id,
        public readonly string $amount,
        public readonly array $raw,
    ) {}
}
