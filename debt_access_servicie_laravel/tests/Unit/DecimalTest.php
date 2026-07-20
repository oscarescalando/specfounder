<?php

namespace Tests\Unit;

use App\Support\Decimal;
use Tests\TestCase;

/*
|----------------------------------------------------------------------
| DecimalTest — aritmética de bcmath (paridad exacta con Python).
|----------------------------------------------------------------------
| ROUND_MODE se toma de config('debt.round_mode'): 'truncate' (por defecto,
| coincide con ROUND_DOWN de Python) o 'round' (ROUND_HALF_UP). Los valores
| esperados están verificados a mano.
*/

class DecimalTest extends TestCase
{
    protected function setUp(): void
    {
        parent::setUp();
        // Por defecto truncado hacia cero, igual que Python/Decimal(ROUND_DOWN).
        config(['debt.round_mode' => 'truncate']);
    }

    public function test_mul_trunca_hacia_cero_a_4_decimales(): void
    {
        // 0.893343 × 50.0000 = 44.66715 → truncate(4) = 44.6671
        $this->assertSame('44.6671', Decimal::mul('0.893343', '50.0000', Decimal::DECIMALS_4));
    }

    public function test_mul_redondea_half_up_cuando_round_mode_es_round(): void
    {
        config(['debt.round_mode' => 'round']);
        // 0.905423 × 50.0000 = 45.27115 → round_half_up(4) = 45.2712
        $this->assertSame('45.2712', Decimal::mul('0.905423', '50.0000', Decimal::DECIMALS_4));
    }

    public function test_div_trunca_a_6_decimales(): void
    {
        // 634 / 709.6935 = 0.8933429… → truncate(6) = 0.893343
        $this->assertSame('0.893343', Decimal::div('634', '709.6935', Decimal::DECIMALS_6));
    }

    public function test_mul_igtf_a_4_decimales(): void
    {
        // 50.0000 × 0.03 = 1.5000
        $this->assertSame('1.5000', Decimal::mul('50.0000', Decimal::IGTF, Decimal::DECIMALS_4));
    }

    public function test_of_normaliza_nulos_y_vacios_a_cero_sin_usar_float(): void
    {
        $this->assertSame('0', Decimal::of(null));
        $this->assertSame('0', Decimal::of(''));
    }

    public function test_zero_produce_cero_con_la_escala_indicada(): void
    {
        $this->assertSame('0.0000', Decimal::zero(Decimal::DECIMALS_4));
    }

    public function test_quantize_respeta_modo_truncate_vs_round(): void
    {
        // 45.27115: el 5º decimal cae justo en la frontera.
        $this->assertSame('45.2711', Decimal::quantize('45.27115', Decimal::DECIMALS_4));

        config(['debt.round_mode' => 'round']);
        $this->assertSame('45.2712', Decimal::quantize('45.27115', Decimal::DECIMALS_4));
    }

    public function test_constantes_de_decimales_y_igtf_son_las_canonicas(): void
    {
        $this->assertSame(4, Decimal::DECIMALS_4);
        $this->assertSame(6, Decimal::DECIMALS_6);
        $this->assertSame('0.03', Decimal::IGTF);
    }
}
