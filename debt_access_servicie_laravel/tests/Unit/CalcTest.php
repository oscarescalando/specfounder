<?php

namespace Tests\Unit;

use App\Domain\Debt\Calc;
use App\Domain\Debt\ExchangeRate;
use App\Domain\Debt\FactorResolution;
use App\Domain\Debt\RawConcept;
use App\Domain\Debt\RawNote;
use Tests\TestCase;

/*
|----------------------------------------------------------------------
| CalcTest — motor de cálculo puro (SPEC §3). Paridad con Python.
|----------------------------------------------------------------------
| Valores verificados a mano. ROUND_MODE='truncate' salvo donde se indique.
*/

class CalcTest extends TestCase
{
    protected function setUp(): void
    {
        parent::setUp();
        config(['debt.round_mode' => 'truncate']);
    }

    /** Builder: RawNote con conceptos. */
    private function note(string $id, string $amount, array $concepts, ?string $start = '2026-07-01', ?string $end = '2026-07-31'): RawNote
    {
        return new RawNote($id, $amount, $start, $end, $concepts);
    }

    /** Builder: RawConcept con motive y monto; el resto del raw se conserva. */
    private function concept(string $amount, ?string $motiveId, array $extra = []): RawConcept
    {
        $raw = array_merge(
            ['amount' => $amount, 'concept_motive_id' => $motiveId],
            $extra,
        );

        return new RawConcept($motiveId, $amount, $raw);
    }

    public function test_compute_factor_es_la_division_tasa_aradial_sobre_tasa_del_dia_a_6_dec(): void
    {
        // 634 / 709.6935 = 0.893343
        $this->assertSame('0.893343', Calc::computeFactor('634', '709.6935'));
    }

    public function test_compute_note_aplica_factor_y_ensambla_el_detalle_completo(): void
    {
        $note = $this->note('4695647', '50.0000', [
            $this->concept('50.00', '41', ['concept_id' => '1', 'concept_name' => 'VNET 1 GIGA']),
        ]);
        $rate = new ExchangeRate('709.6935', 'db');
        $factor = Calc::computeFactor('634', '709.6935');
        $fr = new FactorResolution(true, '634', $factor);

        $detail = Calc::computeNote($note, $rate, $fr);

        // Factorizado: 0.893343 × 50.0000 = 44.6671
        $this->assertSame('44.6671', $detail['monto_factorizado']);
        // IGTF original: 50.0000 × 0.03 = 1.5000
        $this->assertSame('1.5000', $detail['IGTF_original']);
        // IGTF factorizado: 44.6671 × 0.03 = 1.334013 → truncate(4) = 1.3400
        $this->assertSame('1.3400', $detail['IGTF_factorizado']);
        $this->assertTrue($detail['aplica_factor']);
        $this->assertSame('709.6935', $detail['tasa_del_dia']);
        $this->assertSame('634', $detail['tasa_factor']);
        // monto_en_bs reutiliza el factorizado ya cuantizado: 44.6671 × 709.6935 = 31699.9505
        $this->assertSame('31699.9505', $detail['monto_en_bs']);
        // monto_en_bs_base: 50.0000 × 634 = 31700.0000
        $this->assertSame('31700.0000', $detail['monto_en_bs_base']);
        // Cada concepto lleva su propio monto_factorizado con el monto del concepto.
        $this->assertSame('44.6671', $detail['concepts'][0]['monto_factorizado']);
    }

    public function test_compute_note_sin_factor_devuelve_los_valores_originales(): void
    {
        $note = $this->note('N1', '50.0000', [
            $this->concept('50.00', '41'),
        ]);
        $rate = new ExchangeRate('709.6935', 'db');
        $fr = new FactorResolution(false, null, null);

        $detail = Calc::computeNote($note, $rate, $fr);

        $this->assertFalse($detail['aplica_factor']);
        // Sin factor, monto_factorizado == original y tasa_factor es null.
        $this->assertSame($detail['monto_original'], $detail['monto_factorizado']);
        $this->assertNull($detail['tasa_factor']);
        // monto_en_bs se calcula con la tasa del día y coincide con la base.
        $this->assertSame($detail['monto_en_bs'], $detail['monto_en_bs_base']);
        // Los conceptos no llevan monto_factorizado.
        $this->assertNull($detail['concepts'][0]['monto_factorizado']);
    }

    public function test_resolve_motive_saltara_motives_invalidos_y_devuelve_el_primer_valido(): void
    {
        $note = $this->note('N1', '10.0000', [
            $this->concept('1.00', ''),
            $this->concept('2.00', null),
            $this->concept('3.00', '0'),
            $this->concept('4.00', '41'),
            $this->concept('5.00', '42'),
        ]);

        $this->assertSame('41', Calc::resolveMotive($note));
    }

    public function test_resolve_motive_devuelve_null_si_todos_los_conceptos_son_invalidos(): void
    {
        $note = $this->note('N1', '10.0000', [
            $this->concept('1.00', ''),
            $this->concept('2.00', null),
            $this->concept('3.00', '0'),
        ]);

        $this->assertNull(Calc::resolveMotive($note));
    }

    public function test_assemble_sin_notas_es_debt_not_exist_con_totales_en_cero(): void
    {
        $rate = new ExchangeRate('709.6935', 'db');
        $result = Calc::assemble([], $rate, []);

        $this->assertFalse($result['tiene_deuda']);
        $this->assertSame([], $result['detalles']);
        // Todos los totales monetarios en cero a 4 decimales.
        $this->assertSame('0.0000', $result['totales']['total_monto_original']);
        $this->assertSame('0.0000', $result['totales']['total_monto_factorizado']);
        $this->assertSame('0.0000', $result['totales']['total_IGTF_original']);
        $this->assertSame('0.0000', $result['totales']['total_IGTF_factorizado']);
        $this->assertSame('0.0000', $result['totales']['total_monto_en_bs']);
        $this->assertSame('0.0000', $result['totales']['total_monto_en_bs_base']);
        // Sin notas no hay tasa_factor…
        $this->assertNull($result['totales']['tasa_factor']);
        // …pero la tasa del día siempre se reporta.
        $this->assertSame('709.6935', $result['totales']['tasa_del_dia']);
    }

    public function test_tasa_factor_compartido_cuando_todas_las_notas_comparten_factor(): void
    {
        $rate = new ExchangeRate('709.6935', 'db');
        $factor = Calc::computeFactor('634', '709.6935');
        $factors = ['41' => new FactorResolution(true, '634', $factor)];
        $notes = [
            $this->note('N1', '50.0000', [$this->concept('50.00', '41')]),
            $this->note('N2', '245.0000', [$this->concept('50.00', '41')]),
        ];

        $result = Calc::assemble($notes, $rate, $factors);

        $this->assertSame('634', $result['totales']['tasa_factor']);
    }

    public function test_tasa_factor_es_null_caso_mixto_y_cada_nota_lleva_el_suyo(): void
    {
        $rate = new ExchangeRate('709.6935', 'db');
        $factor = Calc::computeFactor('634', '709.6935');
        $factors = ['41' => new FactorResolution(true, '634', $factor)];
        $notes = [
            $this->note('N1', '50.0000', [$this->concept('50.00', '41')]),
            // Esta nota usa motive 42, que no está en el catálogo → no aplica.
            $this->note('N2', '100.0000', [$this->concept('100.00', '42')]),
        ];

        $result = Calc::assemble($notes, $rate, $factors);

        // Caso mixto: el global es null.
        $this->assertNull($result['totales']['tasa_factor']);
        // Pero cada detalle conserva el suyo.
        $this->assertSame('634', $result['detalles'][0]['tasa_factor']);
        $this->assertNull($result['detalles'][1]['tasa_factor']);
        $this->assertTrue($result['detalles'][0]['aplica_factor']);
        $this->assertFalse($result['detalles'][1]['aplica_factor']);
    }

    public function test_invariante_total_monto_original_es_la_suma_bcmath_de_los_detalles(): void
    {
        $rate = new ExchangeRate('709.6935', 'db');
        $factor = Calc::computeFactor('634', '709.6935');
        $factors = ['41' => new FactorResolution(true, '634', $factor)];
        $notes = [
            $this->note('N1', '50.0000', [$this->concept('50.00', '41')]),
            $this->note('N2', '245.0000', [$this->concept('50.00', '41')]),
        ];

        $result = Calc::assemble($notes, $rate, $factors);

        // Reconstruye la suma con bcadd (4 dec) y compárala con el total reportado.
        $acc = '0';
        foreach ($result['detalles'] as $d) {
            $acc = bcadd($acc, $d['monto_original'], 4);
        }
        $this->assertSame($acc, $result['totales']['total_monto_original']);
        $this->assertSame('295.0000', $result['totales']['total_monto_original']);
    }
}
