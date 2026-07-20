<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

// Tabla externa de SOLO LECTURA (BD caja_v2.exchange_rate_responses).
class ExchangeRateResponse extends Model
{
    protected $connection = 'mysql_rate';

    protected $table = 'exchange_rate_responses';

    public $timestamps = false;

    protected $casts = [
        'rate' => 'decimal:4',
        'date' => 'date',
    ];
}
