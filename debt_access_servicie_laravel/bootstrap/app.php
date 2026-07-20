<?php

use Illuminate\Foundation\Application;
use Illuminate\Foundation\Configuration\Exceptions;
use Illuminate\Foundation\Configuration\Middleware;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

return Application::configure(basePath: dirname(__DIR__))
    ->withRouting(
        web: __DIR__.'/../routes/web.php',
        commands: __DIR__.'/../routes/console.php',
        health: '/up',
        // API sin prefijo /api: rutas en raíz (GET /debt/{id}, /admin/tokens)
        then: function (): void {
            Route::middleware('api')->group(base_path('routes/api.php'));
        },
    )
    ->withMiddleware(function (Middleware $middleware): void {
        $middleware->alias([
            'debt.auth' => \App\Http\Middleware\TokenAuthMiddleware::class,
            'debt.ratelimit' => \App\Http\Middleware\RateLimitMiddleware::class,
            'debt.admin' => \App\Http\Middleware\AdminGuardMiddleware::class,
        ]);
    })
    ->withExceptions(function (Exceptions $exceptions): void {
        // API puro: siempre JSON.
        $exceptions->shouldRenderJsonWhen(fn (Request $r) => true);

        // Errores de aplicación → {error:{code,message}} con su status.
        $exceptions->renderable(function (\App\Exceptions\AppError $e) {
            return response()->json($e->toPayload(), $e->status);
        });
    })->create();
