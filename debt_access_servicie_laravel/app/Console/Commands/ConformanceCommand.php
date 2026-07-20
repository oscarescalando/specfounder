<?php

namespace App\Console\Commands;

use App\Domain\Debt\Calc;
use App\Domain\Debt\ExchangeRate;
use App\Domain\Debt\FactorResolution;
use App\Domain\Debt\RawConcept;
use App\Domain\Debt\RawNote;
use App\Support\Decimal;
use Illuminate\Console\Command;

/*
| Suite de conformidad (ADR-0001): los MISMOS casos JSON neutrales que Python.
| Garantiza paridad exacta de cálculo entre ambas implementaciones (SC-1).
|
|   php artisan debt:conform           # verifica todos los casos
|   php artisan debt:conform --dump    # imprime además la salida calculada
*/

class ConformanceCommand extends Command
{
    protected $signature = 'debt:conform {--dump : imprime la salida calculada}';

    protected $description = 'Suite de conformidad (paridad con Python)';

    public function handle(): int
    {
        $cases = $this->loadCases();
        $errors = [];
        foreach ($cases as $case) {
            config(['debt.round_mode' => $case['round_mode'] ?? 'truncate']);
            [$computed, $factors] = $this->evaluate($case);
            $errs = $this->checkAssertions($case, $computed, $factors);
            $status = empty($errs) ? '<info>OK </info>' : '<fg=red>FAIL</>';
            $rm = $case['round_mode'] ?? 'truncate';
            $this->line("[$status] {$case['name']}  (round_mode={$rm})");
            $errors = array_merge($errors, $errs);
            if ($this->option('dump')) {
                $this->line(json_encode($computed, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE));
            }
        }

        if ($errors) {
            foreach ($errors as $e) {
                $this->error($e);
            }

            return self::FAILURE;
        }
        $this->info("\nTodos los casos de conformidad pasan.");

        return self::SUCCESS;
    }

    /** @return array<string,mixed> */
    protected function loadCases(): array
    {
        $dir = base_path('conformance/cases');
        $cases = [];
        foreach (glob("$dir/*.json") as $path) {
            $cases[] = json_decode((string) file_get_contents($path), true);
        }
        usort($cases, fn ($a, $b) => strcmp($a['name'], $b['name']));

        return $cases;
    }

    /** @return array{0:array,1:array<string,?string>} */
    protected function evaluate(array $case): array
    {
        $input = $case['input'];
        $rate = new ExchangeRate((string) $input['tasa_del_dia'], $input['rate_origin'] ?? 'db');
        $notes = $this->buildNotes($input['notes']);
        $factors = $this->buildFactors($input['aradial'] ?? [], $rate->rate);

        $assembled = Calc::assemble($notes, $rate, $factors);
        $factorsOut = [];
        foreach ($factors as $motive => $fr) {
            $factorsOut[$motive] = $fr->factor;
        }

        return [$assembled, $factorsOut];
    }

    /** @return RawNote[] */
    protected function buildNotes(array $rawNotes): array
    {
        $notes = [];
        foreach ($rawNotes as $rn) {
            $concepts = [];
            foreach ($rn['concepts'] ?? [] as $c) {
                $mid = $c['concept_motive_id'] ?? null;
                $concepts[] = new RawConcept(
                    $mid !== null ? (string) $mid : null,
                    Decimal::of((string) ($c['amount'] ?? '0')),
                    is_array($c) ? $c : [],
                );
            }
            $notes[] = new RawNote(
                (string) $rn['id'],
                Decimal::of((string) $rn['amount']),
                $rn['start_date'] ?? null,
                $rn['end_date'] ?? null,
                $concepts,
            );
        }

        return $notes;
    }

    /** @return array<string,FactorResolution> */
    protected function buildFactors(array $aradial, string $tasaDelDia): array
    {
        $out = [];
        foreach ($aradial as $motive => $info) {
            if (($info['recurrency'] ?? null) === 'Si' && ! empty($info['rate'])) {
                $tasaAradial = Decimal::of((string) $info['rate']);
                $out[$motive] = new FactorResolution(true, $tasaAradial, Calc::computeFactor($tasaAradial, $tasaDelDia));
            } else {
                $out[$motive] = new FactorResolution(false, null, null);
            }
        }

        return $out;
    }

    /** @return string[] */
    protected function checkAssertions(array $case, array $computed, array $factors): array
    {
        $errors = [];
        foreach ($case['assertions'] ?? [] as $a) {
            $got = $this->resolve($computed, $factors, $a['path']);
            if ($got !== $a['equals']) {
                $errors[] = "{$case['name']} :: {$a['path']}: esperado ".json_encode($a['equals']).', obtenido '.json_encode($got);
            }
        }

        return $errors;
    }

    protected function resolve(array $computed, array $factors, string $path): mixed
    {
        if (str_starts_with($path, 'factor.')) {
            return $factors[substr($path, 7)] ?? null;
        }
        $cur = $computed;
        foreach (explode('.', $path) as $part) {
            if (is_array($cur) && array_is_list($cur)) {
                $cur = $cur[(int) $part] ?? null;
            } else {
                $cur = $cur[$part] ?? null;
            }
        }

        return $cur;
    }
}
