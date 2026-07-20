<?php

namespace App\Support;

use Illuminate\Support\Facades\Config;

/*
|----------------------------------------------------------------------
| Aritmética decimal (extensión bcmath). NUNCA float — paridad con Python.
|----------------------------------------------------------------------
| bcmath trunca hacia cero al fijar la escala, lo que coincide con el
| ROUND_DOWN por defecto de Python. Para ROUND_MODE=round se aplica
| ROUND_HALF_UP. Cada operación cuantiza al nº de decimales indicado.
*/

class Decimal
{
    public const DECIMALS_4 = 4;
    public const DECIMALS_6 = 6;
    public const IGTF = '0.03';

    public static function roundMode(): string
    {
        return Config::get('debt.round_mode', 'truncate') === 'round' ? 'round' : 'truncate';
    }

    /** Normaliza a string decimal. Nunca convierte a float. */
    public static function of($value): string
    {
        if ($value === null || $value === '') {
            return '0';
        }

        return is_string($value) ? $value : (string) $value;
    }

    /** Multiplica y cuantiza a $places decimales. */
    public static function mul(string $a, string $b, int $places): string
    {
        $raw = bcmul(self::of($a), self::of($b), $places + 8);

        return self::quantize($raw, $places);
    }

    /** Divide y cuantiza a $places decimales. */
    public static function div(string $a, string $b, int $places): string
    {
        $raw = bcdiv(self::of($a), self::of($b), $places + 8);

        return self::quantize($raw, $places);
    }

    /** Cuantiza a $places: truncado (ROUND_DOWN) o redondeo (ROUND_HALF_UP). */
    public static function quantize(string $value, int $places): string
    {
        if (self::roundMode() === 'round') {
            return self::roundHalfUp(self::of($value), $places);
        }

        return bcadd(self::of($value), '0', $places); // truncado hacia cero
    }

    /** Cero con $places decimales (p. ej. '0.0000'). */
    public static function zero(int $places): string
    {
        return bcadd('0', '0', $places);
    }

    /** Salida canónica (los valores ya son strings con escala). */
    public static function str(string $value): string
    {
        return self::of($value);
    }

    protected static function roundHalfUp(string $value, int $places): string
    {
        $negative = bccomp($value, '0', 12) < 0;
        $abs = $negative ? bcsub('0', $value, 12) : $value;
        $factor = bcpow('10', (string) $places);
        $scaled = bcmul($abs, $factor, $places + 8);
        $rounded = bcadd($scaled, '0.5', 0); // floor(scaled + 0.5)
        $result = bcdiv($rounded, $factor, $places);

        return $negative ? bcsub('0', $result, $places) : $result;
    }
}
