<?php

namespace App\Domain\Debt;

use App\Support\Decimal;

/*
|----------------------------------------------------------------------
| Motor de cálculo (SPEC §3). Puro, sin I/O. Paridad exacta con Python.
|----------------------------------------------------------------------
| Orden de truncado CRÍTICO: factor (6 dec) se cuantiza ANTES de multiplicar;
| factorizado (4 dec); monto_en_bs reutiliza el factorizado ya cuantizado.
*/

class Calc
{
    /** Primer concept_motive_id válido (no null/''/'0'). null => no aplica. */
    public static function resolveMotive(RawNote $note): ?string
    {
        foreach ($note->concepts as $c) {
            $mid = trim((string) ($c->concept_motive_id ?? ''));
            if ($mid !== '' && $mid !== '0') {
                return $mid;
            }
        }

        return null;
    }

    /** factor = tasa_aradial / tasa_del_día → 6 dec. */
    public static function computeFactor(string $tasaAradial, string $tasaDelDia): string
    {
        return Decimal::div($tasaAradial, $tasaDelDia, Decimal::DECIMALS_6);
    }

    /** Transforma una nota. Devuelve el array de detalle (salida como strings). */
    public static function computeNote(RawNote $note, ExchangeRate $rate, FactorResolution $fr): array
    {
        $amount = $note->amount;
        $tasaDia = $rate->rate;

        if ($fr->aplica && $fr->tasaAradial !== null && $fr->factor !== null) {
            $factor = $fr->factor; // ya cuantizado a 6 dec
            $montoFactorizado = Decimal::mul($factor, $amount, Decimal::DECIMALS_4);
            $montoEnBs = Decimal::mul($montoFactorizado, $tasaDia, Decimal::DECIMALS_4);
            $montoEnBsBase = Decimal::mul($amount, $fr->tasaAradial, Decimal::DECIMALS_4);
            $tasaFactorOut = Decimal::str($fr->tasaAradial);
            $concepts = array_map(fn ($c) => array_merge($c->raw, [
                'monto_factorizado' => Decimal::str(Decimal::mul($factor, $c->amount, Decimal::DECIMALS_4)),
            ]), $note->concepts);
        } else {
            $montoFactorizado = $amount;
            $montoEnBs = Decimal::mul($amount, $tasaDia, Decimal::DECIMALS_4);
            $montoEnBsBase = $montoEnBs;
            $tasaFactorOut = null;
            $concepts = array_map(fn ($c) => array_merge($c->raw, [
                'monto_factorizado' => null,
            ]), $note->concepts);
        }

        $igtfOriginal = Decimal::mul($amount, Decimal::IGTF, Decimal::DECIMALS_4);
        $igtfFactorizado = Decimal::mul($montoFactorizado, Decimal::IGTF, Decimal::DECIMALS_4);

        return [
            'id' => $note->id,
            'monto_original' => Decimal::str($amount),
            'monto_factorizado' => Decimal::str($montoFactorizado),
            'IGTF_original' => Decimal::str($igtfOriginal),
            'IGTF_factorizado' => Decimal::str($igtfFactorizado),
            'aplica_factor' => $fr->aplica,
            'tasa_del_dia' => Decimal::str($tasaDia),
            'tasa_factor' => $tasaFactorOut,
            'monto_en_bs' => Decimal::str($montoEnBs),
            'monto_en_bs_base' => Decimal::str($montoEnBsBase),
            'start_date' => $note->start_date,
            'end_date' => $note->end_date,
            'concepts' => array_values($concepts),
        ];
    }

    /** Ensambla {tiene_deuda, totales, detalles}. */
    public static function assemble(array $notes, ExchangeRate $rate, array $factorByMotive): array
    {
        // "Debt Not Exist" → 200 con totales en cero, detalles [], tiene_deuda false.
        if (empty($notes)) {
            $zero = Decimal::zero(Decimal::DECIMALS_4);

            return [
                'tiene_deuda' => false,
                'totales' => [
                    'total_monto_original' => $zero,
                    'total_monto_factorizado' => $zero,
                    'total_IGTF_original' => $zero,
                    'total_IGTF_factorizado' => $zero,
                    'tasa_del_dia' => Decimal::str($rate->rate),
                    'tasa_factor' => null,
                    'total_monto_en_bs' => $zero,
                    'total_monto_en_bs_base' => $zero,
                ],
                'detalles' => [],
            ];
        }

        $detalles = [];
        foreach ($notes as $n) {
            $motive = self::resolveMotive($n);
            $fr = $motive !== null ? ($factorByMotive[$motive] ?? null) : null;
            if ($fr === null) {
                $fr = new FactorResolution(false, null, null);
            }
            $detalles[] = self::computeNote($n, $rate, $fr);
        }

        // totales.tasa_factor sólo si TODAS las notas comparten (aplica, tasa_factor) y todas aplican.
        $signatures = array_unique(array_map(fn ($d) => json_encode([$d['aplica_factor'], $d['tasa_factor']]), $detalles));
        $allApply = count(array_filter($detalles, fn ($d) => $d['aplica_factor'])) === count($detalles);
        $tasaFactorTotal = (count($signatures) === 1 && $allApply && $detalles[0]['tasa_factor'])
            ? $detalles[0]['tasa_factor']
            : null;

        return [
            'tiene_deuda' => true,
            'totales' => [
                'total_monto_original' => self::sumField($detalles, 'monto_original'),
                'total_monto_factorizado' => self::sumField($detalles, 'monto_factorizado'),
                'total_IGTF_original' => self::sumField($detalles, 'IGTF_original'),
                'total_IGTF_factorizado' => self::sumField($detalles, 'IGTF_factorizado'),
                'tasa_del_dia' => Decimal::str($rate->rate),
                'tasa_factor' => $tasaFactorTotal,
                'total_monto_en_bs' => self::sumField($detalles, 'monto_en_bs'),
                'total_monto_en_bs_base' => self::sumField($detalles, 'monto_en_bs_base'),
            ],
            'detalles' => $detalles,
        ];
    }

    /** Suma un campo monetario (string, 4 dec) de los detalles → string 4 dec. */
    protected static function sumField(array $detalles, string $field): string
    {
        $acc = '0';
        foreach ($detalles as $d) {
            $acc = bcadd($acc, $d[$field], Decimal::DECIMALS_4);
        }

        return $acc;
    }
}
