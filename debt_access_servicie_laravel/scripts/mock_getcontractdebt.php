<?php
// Mock local de getcontractdebt (la API real 172.30.89.28 puede estar caída).
// Devuelve las 2 notas del caso dorado de conformidad 001 (contract_id 176,
// motive 41). Sirve para probar el pipeline completo (parseo→tasa real→aradial
// real→calc) con salida predecible.
// Uso: php -S 127.0.0.1:9099 scripts/mock_getcontractdebt.php

$notes = [
  ['id' => '4695647', 'amount' => '50.0000', 'type' => 'payment_note',
   'remark' => 'Nota 13063272-4695647', 'start_date' => '2026-07-01', 'end_date' => '2026-07-31',
   'concepts' => [['concept_id' => '1', 'concept_name' => 'VNET 1 GIGA', 'concept_motive_id' => '41', 'amount' => '50.00', 'currency_id' => '840']]],
  ['id' => '4696255', 'amount' => '245.0000', 'type' => 'payment_note',
   'remark' => 'Nota 13063272-4696255', 'start_date' => '2026-08-01', 'end_date' => '2026-12-31',
   'concepts' => [
     ['concept_id' => '1', 'concept_name' => 'VNET 1 GIGA', 'concept_motive_id' => '41', 'amount' => '50.00', 'currency_id' => '840'],
     ['concept_id' => '2', 'concept_name' => 'VNET 1 GIGA', 'concept_motive_id' => '41', 'amount' => '50.00', 'currency_id' => '840'],
     ['concept_id' => '3', 'concept_name' => 'VNET 1 GIGA', 'concept_motive_id' => '41', 'amount' => '50.00', 'currency_id' => '840'],
     ['concept_id' => '4', 'concept_name' => 'VNET 1 GIGA', 'concept_motive_id' => '41', 'amount' => '50.00', 'currency_id' => '840'],
   ]],
];

header('Content-Type: application/json');
echo json_encode($notes, JSON_UNESCAPED_UNICODE);
