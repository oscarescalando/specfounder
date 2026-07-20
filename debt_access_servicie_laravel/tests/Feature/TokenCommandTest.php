<?php

namespace Tests\Feature;

use App\Models\Consumer;
use App\Models\Token;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Artisan;
use Tests\TestCase;

/*
| TokenCommandTest — comandos token:create / token:renew / token:revoke sobre
| SQLite in-memory (RefreshDatabase). Cubre las invariantes: rotación «un token
| vigente por consumer», renovación por días y por fecha, revocación soft y
| borrado físico con --force.
*/

class TokenCommandTest extends TestCase
{
    use RefreshDatabase;

    public function test_token_create_crea_consumer_y_token(): void
    {
        $exit = Artisan::call('token:create', [
            'consumer_name' => 'internal-svc',
            '--origin' => 'internal',
            '--days' => 30,
        ]);

        $this->assertSame(0, $exit);
        $this->assertDatabaseHas('consumers', ['name' => 'internal-svc', 'origin_type' => 'internal']);
        $this->assertDatabaseHas('tokens', ['consumer_id' => Consumer::where('name', 'internal-svc')->first()->id]);
        $this->assertStringContainsString('TOKEN (plano', Artisan::output());
    }

    public function test_token_create_rota_token_previo(): void
    {
        Artisan::call('token:create', ['consumer_name' => 'svc', '--days' => 10]);
        $firstId = Token::first()->id;

        $exit = Artisan::call('token:create', ['consumer_name' => 'svc', '--days' => 20]);

        $this->assertSame(0, $exit);
        $this->assertSame(2, Token::count());
        $first = Token::find($firstId);
        $this->assertFalse((bool) $first->is_active);
        $this->assertNotNull($first->revoked_at);
    }

    public function test_token_create_origen_invalido_falla(): void
    {
        $exit = Artisan::call('token:create', ['consumer_name' => 'svc', '--origin' => 'raro']);
        $this->assertNotSame(0, $exit);
    }

    public function test_token_renew_por_dias(): void
    {
        Artisan::call('token:create', ['consumer_name' => 'svc', '--days' => 5]);
        $id = Token::first()->id;

        $exit = Artisan::call('token:renew', ['id' => $id, '--days' => 90]);

        $this->assertSame(0, $exit);
        $this->assertGreaterThan(
            now()->addDays(89)->getTimestamp(),
            Token::find($id)->expires_at->getTimestamp(),
        );
    }

    public function test_token_renew_por_fecha(): void
    {
        Artisan::call('token:create', ['consumer_name' => 'svc', '--days' => 5]);
        $id = Token::first()->id;

        $exit = Artisan::call('token:renew', ['id' => $id, '--expires-at' => '2030-01-01T00:00:00Z']);

        $this->assertSame(0, $exit);
        $this->assertSame(2030, Token::find($id)->expires_at->year);
    }

    public function test_token_renew_inexistente_falla(): void
    {
        $exit = Artisan::call('token:renew', ['id' => 9999, '--days' => 10]);
        $this->assertNotSame(0, $exit);
    }

    public function test_token_revoke_soft(): void
    {
        Artisan::call('token:create', ['consumer_name' => 'svc', '--days' => 5]);
        $id = Token::first()->id;

        $exit = Artisan::call('token:revoke', ['id' => $id]);

        $this->assertSame(0, $exit);
        $t = Token::find($id);
        $this->assertFalse((bool) $t->is_active);
        $this->assertNotNull($t->revoked_at);
    }

    public function test_token_revoke_force_elimina_fisicamente(): void
    {
        Artisan::call('token:create', ['consumer_name' => 'svc', '--days' => 5]);
        $id = Token::first()->id;

        $exit = Artisan::call('token:revoke', ['id' => $id, '--force' => true, '--yes' => true]);

        $this->assertSame(0, $exit);
        $this->assertNull(Token::find($id));
    }

    public function test_token_revoke_inexistente_falla(): void
    {
        $exit = Artisan::call('token:revoke', ['id' => 9999]);
        $this->assertNotSame(0, $exit);
    }
}
