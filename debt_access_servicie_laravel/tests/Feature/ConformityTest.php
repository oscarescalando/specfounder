<?php

namespace Tests\Feature;

use App\Domain\Debt\Calc;
use App\Domain\Debt\ExchangeRate;
use App\Domain\Debt\FactorResolution;
use App\Domain\Debt\RawConcept;
use App\Domain\Debt\RawNote;
use App\Support\Decimal;
use Illuminate\Support\Facades\Artisan;
use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

/*
|----------------------------------------------------------------------
| ConformityTest — suite de conformidad (paridad con Python, ADR-0001).
|----------------------------------------------------------------------
| Recorre los mismos casos JSON neutrales que `php artisan debt:conform` y
| afirma los `assertions` contra `Calc::assemble`. Además, invoca el comando
| Artisan y exige éxito (devuelve 0 si todos los casos pasan).
*/

class ConformityTest extends TestCase
{
    /**
     * Proveedor de casos: lee conformance/cases/*.json.
     * Usa dirname() para no depender del contenedor (los data providers de
     * PHPUnit 12 se ejecutan antes de arrancar Laravel).
     *
     * @return array<string, array{0: array}>
     */
    public static function casosProvider(): array
    {
        $dir = dirname(__DIR__, 2).'/conformance/cases';
        $cases = [];
        foreach (glob("$dir/*.json") ?: [] as $path) {
            $data = json_decode((string) file_get_contents($path), true);
            if (is_array($data) && isset($data['name'])) {
                $cases[$data['name']] = [$data];
            }
        }

        return $cases;
    }

    #[DataProvider('casosProvider')]
    public function test_caso_de_conformidad_pasa_las_assertions(array $case): void
    {
        config(['debt.round_mode' => $case['round_mode'] ?? 'truncate']);
        [$computed, $factors] = $this->evaluate($case);

        $this->assertNotEmpty(
            $case['assertions'] ?? [],
            "El caso '{$case['name']}' no define assertions.",
        );

        foreach ($case['assertions'] as $a) {
            $got = $this->resolve($computed, $factors, $a['path']);
            $this->assertSame(
                $a['equals'],
                $got,
                sprintf("Caso '%s' :: path '%s': esperado %s, obtenido %s",
                    $case['name'],
                    $a['path'],
                    var_export($a['equals'], true),
                    var_export($got, true),
                ),
            );
        }
    }

    public function test_comando_debt_conform_devuelve_exito(): void
    {
        // El comando devuelve 0 (SUCCESS) sólo si todos los casos pasan.
        $this->assertSame(0, Artisan::call('debt:conform'));
    }

    /**
     * Replica ConformanceCommand::evaluate(): construye entradas y ensambla.
     *
     * @return array{0: array, 1: array<string, ?string>}
     */
    private function evaluate(array $case): array
    {
        $input = $case['input'];
        config(['debt.round_mode' => $case['round_mode'] ?? 'truncate']);

        $rate = new ExchangeRate((string) $input['tasa_del_dia'], $input['rate_origin'] ?? 'db');
        $notes = $this->buildNotes($input['notes'] ?? []);
        $factors = $this->buildFactors($input['aradial'] ?? [], $rate->rate);

        $assembled = Calc::assemble($notes, $rate, $factors);

        $factorsOut = [];
        foreach ($factors as $motive => $fr) {
            $factorsOut[$motive] = $fr->factor;
        }

        return [$assembled, $factorsOut];
    }

    /** @return RawNote[] */
    private function buildNotes(array $rawNotes): array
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

    /** @return array<string, FactorResolution> */
    private function buildFactors(array $aradial, string $tasaDelDia): array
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

    /** Resolución de paths idéntica a ConformanceCommand::resolve(). */
    private function resolve(array $computed, array $factors, string $path): mixed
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
