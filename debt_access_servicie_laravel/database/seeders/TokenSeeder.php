<?php

namespace Database\Seeders;

use App\Models\Consumer;
use App\Models\Token;
use App\Support\CacheKeys;
use App\Support\TokenHash;
use Illuminate\Database\Seeder;
use Illuminate\Support\Carbon;
use Illuminate\Support\Facades\Cache;

class TokenSeeder extends Seeder
{
    public function run(): void
    {
        $now = Carbon::now('UTC');

        $this->upsert('internal-svc', 'internal', 'dev-token-valid-0001', $now->copy()->addDays(365), null, true);
        $this->upsert('expired-svc', 'external', 'dev-token-expired-0002', $now->copy()->subDay(), null, true);
        $this->upsert('revoked-svc', 'external', 'dev-token-revoked-0003', $now->copy()->addDays(365), $now, false);
    }

    protected function upsert(
        string $name,
        string $origin,
        string $plain,
        Carbon $expires,
        ?Carbon $revoked,
        bool $active,
    ): void {
        $consumer = Consumer::firstOrCreate(
            ['name' => $name],
            ['origin_type' => $origin, 'is_active' => true],
        );

        $hash = TokenHash::hash($plain);
        Token::updateOrCreate(
            ['token_hash' => $hash],
            [
                'consumer_id' => $consumer->id,
                'expires_at' => $expires,
                'revoked_at' => $revoked,
                'is_active' => $active,
            ],
        );

        if ($revoked !== null) {
            Cache::put(CacheKeys::revoked($hash), 1, config('debt.cache.token_blacklist_ttl'));
        }

        $state = $active ? 'valido' : ($revoked !== null ? 'revocado' : 'inactivo');
        $this->command->info("  consumer={$name}  token={$plain}  estado={$state}");
    }
}
