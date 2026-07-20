<?php

namespace App\Console\Commands;

use App\Exceptions\AppError;
use App\Services\TokenService;
use Carbon\Carbon;
use Illuminate\Console\Command;

/*
| Actualiza la fecha de vencimiento de un token existente (por id).
| Exactamente uno de: --days (relativo a ahora) | --expires-at (absoluto ISO-8601).
|
|   php artisan token:renew 12 --days=30
|   php artisan token:renew 12 --expires-at=2027-01-01T00:00:00Z
*/

class TokenRenewCommand extends Command
{
    protected $signature = 'token:renew
        {id : ID del token}
        {--days= : Vigencia desde ahora, en días}
        {--expires-at= : Fecha absoluta ISO-8601 (admite Z), p.ej. 2027-01-01T00:00:00Z}';

    protected $description = 'Actualiza el vencimiento de un token';

    public function handle(TokenService $tokens): int
    {
        $id = (int) $this->argument('id');
        // CLI real pasa strings, pero Artisan::call puede pasar enteros:
        // normalizamos a string para no depender del tipo recibido.
        $days = $this->option('days') !== null ? (string) $this->option('days') : '';
        $abs = $this->option('expires-at') !== null ? (string) $this->option('expires-at') : '';

        $hasDays = $days !== '';
        $hasAbs = $abs !== '';

        if (! $hasDays && ! $hasAbs) {
            $this->error('Indica exactamente uno: --days=<N> o --expires-at=<ISO>');

            return self::FAILURE;
        }
        if ($hasDays && $hasAbs) {
            $this->error('--days y --expires-at son mutuamente excluyentes');

            return self::FAILURE;
        }

        try {
            if ($hasDays) {
                $d = (float) $days;
                if ($d <= 0) {
                    throw AppError::invalidInput('--days debe ser positivo');
                }
                $expires = Carbon::now('UTC')->addSeconds((int) round($d * 86400));
            } else {
                $expires = TokenService::parseUtc((string) $abs);
            }
            $view = $tokens->update($id, $expires, null);
        } catch (AppError $e) {
            $this->error($e->getMessage());

            return self::FAILURE;
        }

        $this->info("Token {$id} renovado. Nueva fecha de vencimiento: {$view['expires_at']}");

        return self::SUCCESS;
    }
}
