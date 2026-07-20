<?php

namespace App\Domain\Debt;

class RawNote
{
    public function __construct(
        public readonly string $id,
        public readonly string $amount,
        public readonly ?string $start_date,
        public readonly ?string $end_date,
        public readonly array $concepts,
    ) {}
}
