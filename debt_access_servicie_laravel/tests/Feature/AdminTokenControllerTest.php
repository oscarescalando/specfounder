<?php

namespace Tests\Feature;

use App\Models\Consumer;
use App\Models\Token;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

/*
| AdminTokenControllerTest — pincha el contrato HTTP de /admin/tokens tras el
| refactor a TokenService. Cubre store (201 + token plano), index, destroy
| (soft), update (expires_at / is_active) y la denegación sin credenciales.
| RefreshDatabase sobre SQLite in-memory.
*/

class AdminTokenControllerTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        // Admin determinista (Basic + CIDR interno) para los tests.
        config([
            'debt.admin.user' => 'admin',
            'debt.admin.password' => 'secret',
            'debt.admin.internal_cidrs' => '127.0.0.0/8',
        ]);
    }

    /** @return array<string,string> */
    private function authHeader(): array
    {
        return ['Authorization' => 'Basic '.base64_encode('admin:secret')];
    }

    public function test_store_crea_token_y_devuelve_plano(): void
    {
        $resp = $this->withHeaders($this->authHeader())
            ->postJson('/admin/tokens', [
                'consumer_name' => 'svc',
                'origin_type' => 'internal',
                'expires_in_days' => 30,
            ]);

        $resp->assertStatus(201);
        $resp->assertJsonStructure(['id', 'consumer_id', 'consumer_name', 'token', 'expires_at', 'created_at']);
        $this->assertNotEmpty($resp->json('token'));
        $this->assertDatabaseHas('consumers', ['name' => 'svc']);
        $this->assertDatabaseHas('tokens', ['consumer_id' => Consumer::where('name', 'svc')->first()->id]);
    }

    public function test_store_sin_auth_da_401(): void
    {
        $this->postJson('/admin/tokens', [
            'consumer_name' => 'svc',
            'origin_type' => 'external',
            'expires_in_days' => 30,
        ])->assertStatus(401);
    }

    public function test_index_lista_tokens(): void
    {
        $this->withHeaders($this->authHeader())
            ->postJson('/admin/tokens', [
                'consumer_name' => 'svc',
                'origin_type' => 'external',
                'expires_in_days' => 30,
            ]);

        $resp = $this->withHeaders($this->authHeader())->getJson('/admin/tokens');
        $resp->assertStatus(200);
        $this->assertCount(1, $resp->json());
        $this->assertArrayNotHasKey('token', $resp->json()[0]); // nunca el plano
    }

    public function test_destroy_revoca(): void
    {
        $this->withHeaders($this->authHeader())
            ->postJson('/admin/tokens', [
                'consumer_name' => 'svc',
                'origin_type' => 'external',
                'expires_in_days' => 30,
            ]);
        $id = Token::first()->id;

        $resp = $this->withHeaders($this->authHeader())->deleteJson("/admin/tokens/{$id}");
        $resp->assertStatus(200);
        $this->assertFalse((bool) Token::find($id)->is_active);
    }

    public function test_update_cambia_expires_at(): void
    {
        $this->withHeaders($this->authHeader())
            ->postJson('/admin/tokens', [
                'consumer_name' => 'svc',
                'origin_type' => 'external',
                'expires_in_days' => 30,
            ]);
        $id = Token::first()->id;

        $resp = $this->withHeaders($this->authHeader())
            ->patchJson("/admin/tokens/{$id}", ['expires_at' => '2030-01-01T00:00:00Z']);
        $resp->assertStatus(200);
        $this->assertSame(2030, Token::find($id)->expires_at->year);
    }

    public function test_update_sin_parametros_da_400(): void
    {
        $this->withHeaders($this->authHeader())
            ->postJson('/admin/tokens', [
                'consumer_name' => 'svc',
                'origin_type' => 'external',
                'expires_in_days' => 30,
            ]);
        $id = Token::first()->id;

        $this->withHeaders($this->authHeader())
            ->patchJson("/admin/tokens/{$id}", [])
            ->assertStatus(400);
    }
}
