# OBSERVABILIDAD — <proyecto o módulo>

<!-- Contrato neutral: sirve para cualquier lenguaje. Una línea por elemento; la evidencia la escribe `observabilidad.py verificar`.
     Nombres fijos, en minúsculas y con puntos (cobro.autorizar). Los ids no se reutilizan. -->

Aprobada: <!-- Nombre, AAAA-MM-DD: la da el usuario en la conversación -->
<!-- Si otro documento ya define el arranque, sustituye las líneas Arranque y Entorno, y CO-1 a CO-3, por esta:
Base: ../<módulo>/OBSERVABILIDAD.md -->

## Arranque
- **Arranque** · interruptor: OBSERVABILIDAD_ACTIVA · envío: lotes · presupuesto: 1% del p95
<!-- Uno por lenguaje que ejecute los flujos, con lo que diga hoy la documentación oficial:
- **Entorno API** · lenguaje: <x> · versión: <x> · estado: trazas estable, métricas estable · consultado: AAAA-MM-DD, <enlace> -->

## Flujos
<!-- Todos los de la sección 4 del SPEC, y los procesos en segundo plano que importen (con `origen: S3.X`).
- **Cobrar una factura** · pasos: cobro.recibir > cobro.autorizar (externo) > cobro.guardar > cobro.avisar (después) · datos: cobro.id, cobro.estado · métrica: cobro.duracion · etiquetas: cobro.estado · controles: CO-5, CO-6
- **Ver ayuda** · sin observar: texto fijo, no cambia nada -->

## Controles
<!-- Cada uno necesita una tarea que lo cite en `prueba`. (después) = más tarde, en otra traza enlazada. Pruebas: apagada, destino, impacto, privacidad, pasos, error, alerta. -->
- **CO-1:** Apagada, la aplicación funciona igual y no envía nada · prueba: apagada · comprueba: las pruebas del flujo pasan sin SDK y no sale ninguna conexión
- **CO-2:** Con el destino caído o lento, la operación termina bien · prueba: destino · comprueba: el flujo acaba correcto y a tiempo con un destino que no responde
- **CO-3:** El impacto queda dentro del presupuesto · prueba: impacto · comprueba: p95 (o duración total, en un trabajo por lotes) con y sin observabilidad, misma carga
- **CO-4:** No sale ningún dato sensible · prueba: privacidad · comprueba: lo enviado solo contiene los datos y etiquetas de este contrato
<!-- Por flujo:
- **CO-5:** La traza trae los pasos definidos, en orden y con sus nombres · prueba: pasos · comprueba: un destino en memoria recibe los pasos de <flujo>
- **CO-6:** Un fallo queda marcado en su paso, con error.type · prueba: error · comprueba: fallo forzado en <paso>
- **CO-7:** Avisa cuando <condición> · prueba: alerta · cubre: CR-n · comprueba: salta en un entorno de prueba -->
