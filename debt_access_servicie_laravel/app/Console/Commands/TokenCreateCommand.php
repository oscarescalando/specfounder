<?php

namespace App\Console\Commands;

use App\Exceptions\AppError;
use App\Services\TokenService;
use Illuminate\Console\Command;

/*
| Crea un token para un consumer (cuenta de servicio).
| Invariante «un token vigente por consumer»: al crear se revocan los tokens
| activos previos del consumer (rotación), igual que POST /admin/tokens.
|
| El token PLANO se imprime UNA sola vez (guárdalo; no se almacena ni recupera).
|
|   php artisan token:create internal-svc
|   php artisan token:create internal-svc --origin=internal --days=30
*/

class TokenCreateCommand extends Command
{
    protected $signature = 'token:create
        {consumer_name : Nombre del consumer (cuenta de servicio)}
        {--origin=external : Tipo de origen (internal|external)}
        {--days=365 : Vigencia en días}';

    protected $description = 'Crea un token para un consumer (rotando el vigente previo)';

    public function handle(TokenService $tokens): int
    {
        $name = trim((string) $this->argument('consumer_name'));
        $origin = (string) $this->option('origin');
        $days = (float) $this->option('days');

        try {
            $res = $tokens->create($name, $origin, $days);
        } catch (AppError $e) {
            $this->error($e->getMessage());

            return self::FAILURE;
        }

        $this->info('=== Token creado ===');
        $this->line("consumer:    {$res['consumer_name']}");
        $this->line("token id:    {$res['id']}");
        $this->line("origin:      {$origin}");
        $this->line("expires_at:  {$res['expires_at']}");
        $this->newLine();
        $this->warn('TOKEN (plano, guárdalo — no se vuelve a mostrar):');
        $this->line($res['token']);

        return self::SUCCESS;
    }
}
