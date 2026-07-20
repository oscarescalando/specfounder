<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Token extends Model
{
    protected $table = 'tokens';

    public $timestamps = false;

    protected $fillable = [
        'consumer_id', 'token_hash', 'expires_at', 'revoked_at', 'is_active',
    ];

    protected $casts = [
        'expires_at' => 'datetime',
        'revoked_at' => 'datetime',
        'is_active' => 'boolean',
    ];

    public function consumer()
    {
        return $this->belongsTo(Consumer::class, 'consumer_id');
    }
}
