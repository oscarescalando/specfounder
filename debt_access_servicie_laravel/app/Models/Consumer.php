<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Consumer extends Model
{
    protected $table = 'consumers';

    public $timestamps = false; // gestionados por la BD (created_at/updated_at)

    protected $fillable = ['name', 'origin_type', 'is_active'];

    protected $casts = [
        'is_active' => 'boolean',
    ];
}
