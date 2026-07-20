<?php

namespace App\Console\Commands;

use App\Exceptions\AppError;
use App\Services\TokenService;
use Illuminate\Console\Command;

/*
| Revoca (desactiva) o elimina físicamente un token por id.
|
| - Por defecto: revocación soft (revoked_at=ahora + is_active=false), igual que
|   DELETE /admin/tokens.
| - Con --force: DELETE físico de la fila (irreversible).
|
|   php artisan token:revoke 12
|   php artisan token:revoke 12 --force
|   php artisan token:revoke 12 --force --yes   (sin prompt de confirmación)
*/

class TokenRevokeCommand extends Command
{
    protected $signature = 'token:revoke
        {id : ID del token}
        {--force : Elimina la fila físicamente (irreversible)}
        {--yes : Confirma --force sin prompt (no-interacción)}';

    protected $description = 'Revoca (soft) o elimina (--force) un token';

    public function handle(TokenService $tokens): int
    {
        $id = (int) $this->argument('id');
        $force = (bool) $this->option('force');

        // Confirmación sólo en CLI interactivo y sin --yes (en Artisan::call no
        // es interactivo → se omite el prompt y procede).
        if ($force && ! $this->option('yes') && $this->getOutput()->isInteractive()) {
            if (! $this->confirm("¿Eliminar físicamente el token {$id}? Es irreversible.")) {
                $this->line('Abortado.');

                return self::SUCCESS;
            }
        }

        try {
            if ($force) {
                $tokens->delete($id);
                $this->info("Token {$id} eliminado físicamente.");
            } else {
                $view = $tokens->revoke($id);
                $this->info("Token {$id} revocado (soft). hash={$view['token_hash']}");
            }
        } catch (AppError $e) {
            $this->error($e->getMessage());

            return self::FAILURE;
        }

        return self::SUCCESS;
    }
}
