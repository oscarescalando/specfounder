<?php

namespace App\Domain\Debt;

/*
|----------------------------------------------------------------------
| Resultado de la fuente `getcontractdebt` (ADR-0003: SIN caché).
|----------------------------------------------------------------------
| `tiene_deuda`: false cuando la API responde {message:"Debt Not Exist",
| status:"failure"} o una forma inesperada. `notes`: array de RawNote.
| Paridad exacta con Python (`app/clients/contracts.py`).
*/

class ContractDebtResult
{
    /**
     * @param  RawNote[]  $notes
     */
    public function __construct(
        public readonly bool $tiene_deuda,
        public readonly array $notes,
    ) {}
}
