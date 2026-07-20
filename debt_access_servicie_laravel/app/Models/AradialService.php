<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

// Tabla externa de SOLO LECTURA (BD mivnet4.aradial_services).
class AradialService extends Model
{
    protected $connection = 'mysql_aradial';

    protected $table = 'aradial_services';

    public $timestamps = false;

    public $incrementing = true;

    protected $keyType = 'int';
}
