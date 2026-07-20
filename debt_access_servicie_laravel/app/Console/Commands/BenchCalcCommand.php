<?php

namespace App\Console\Commands;

use App\Domain\Debt\Calc;
use App\Domain\Debt\ExchangeRate;
use App\Domain\Debt\FactorResolution;
use App\Domain\Debt\RawConcept;
use App\Domain\Debt\RawNote;
use Illuminate\Console\Command;

/* Micro-benchmark del motor de cálculo (PHP bcmath). Espejo de scripts/bench_calc.py. */

class BenchCalcCommand extends Command
{
    protected $signature = 'debt:bench {--iter=20000}';

    protected $description = 'Micro-benchmark del cálculo (bcmath vs Python decimal)';

    public function handle(): int
    {
        $rate = new ExchangeRate('709.6935', 'db');

        $mkNote = function (string $id, string $amt, string $motive, int $nconcepts): RawNote {
            $concepts = [];
            for ($i = 0; $i < $nconcepts; $i++) {
                $concepts[] = new RawConcept($motive, $amt, ['concept_name' => 'X', 'concept_motive_id' => $motive, 'amount' => $amt]);
            }

            return new RawNote($id, $amt, '2026-07-01', '2026-07-31', $concepts);
        };

        $notes = [
            $mkNote('1', '50.0000', '41', 1),
            $mkNote('2', '245.0000', '41', 6),
            $mkNote('3', '18.0000', '999', 6),
            $mkNote('4', '86.1290', '41', 6),
        ];
        // motive 41 aplica; 999 ausente → no aplica (igual que Python)
        $factors = ['41' => new FactorResolution(true, '634', '0.893343')];

        $n = (int) $this->option('iter');

        // calentamiento
        for ($i = 0; $i < 500; $i++) {
            Calc::assemble($notes, $rate, $factors);
        }

        $t0 = hrtime(true);
        for ($i = 0; $i < $n; $i++) {
            Calc::assemble($notes, $rate, $factors);
        }
        $dt = (hrtime(true) - $t0) / 1e9;

        $this->info(sprintf('PHP bcmath: %d iter en %.3fs = %.2f us/op, %d op/s', $n, $dt, $dt / $n * 1e6, (int) ($n / $dt)));

        return self::SUCCESS;
    }
}
