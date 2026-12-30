# Cómo se construye, en cualquier lenguaje

Tres capas. Solo la última cambia de un lenguaje a otro.

| Capa | Qué contiene | Qué no contiene |
|---|---|---|
| Contrato (`OBSERVABILIDAD.md`) | flujos, pasos, datos, métrica, pruebas | nada del lenguaje |
| Negocio | llamadas a la **API** oficial de OpenTelemetry con los nombres del contrato | SDK, destino, ni una librería envolvente propia |
| Arranque, en un único archivo | SDK, lotes, destino OTLP, muestreo, interruptor | lógica de negocio |

La API sin SDK no hace nada: por eso el negocio puede llamarla siempre y apagarla no exige tocar código.

## Arranque
- **Interruptor:** apagado significa que el arranque no registra el SDK. No dependas de `OTEL_SDK_DISABLED`: no todos los lenguajes lo respetan. Apagada por defecto en desarrollo y pruebas.
- **Uno por entorno:** cada lenguaje tiene su archivo de arranque, con el mismo interruptor.
- **Lotes siempre**, con cola limitada: si se llena, se pierde telemetría, nunca operaciones. El envío inmediato hace esperar a la operación lo que tarde el destino.
- **Destino** por las variables estándar `OTEL_EXPORTER_OTLP_*`, con tiempo máximo corto, preferiblemente a un Collector cercano. Cambiar de proveedor es cambiar configuración.
- **Fallos aislados:** un error al arrancar o al enviar se registra una vez y la aplicación sigue.
- **Muestreo** respetando la decisión de quien llama (`parentbased`). Bajarlo reduce coste pero también pierde errores; quedarse solo con los errores exige decidir en el Collector.
- **Cierre:** al apagar el proceso se vacía la cola, con un tiempo máximo.

## Procesos que no se comportan como un servidor
- **Una petición, un proceso** (o funciones sin servidor): el lote se vacía después de responder al usuario, nunca antes.
- **Trabajadores de larga vida con poco tráfico:** un lote puede esperar a la siguiente petición. Vacíalo tras responder o con un temporizador. Alguna guía oficial propone ahí el envío inmediato; aquí no se usa, porque frena la operación.
- **Presupuesto:** en un trabajo por lotes o nocturno se mide sobre su duración total. En una petición, sobre su p95 sin contar a terceros.
- **Trabajos en segundo plano y avisos de terceros:** guarda el identificador de la operación. El trabajo abre su traza y la **enlaza** con la original; no la deja abierta horas.

## Al instrumentar
- El tramo se llama como el paso del contrato. Los valores van en datos, nunca en el nombre.
- Si falla: estado de error y `error.type` en el tramo y en la métrica. El detalle, en un log unido a la traza. Sin mensajes que lleven datos personales. Los eventos dentro del tramo están en retirada.
- Métrica: un histograma de duración en segundos. Cuenta las operaciones, y `error.type` separa las fallidas.
- Logs: los del proyecto, añadiendo `trace_id`.
- La instrumentación automática de HTTP o base de datos es opcional y puede capturar datos sensibles: actívala pieza a pieza.

## Navegador
No se instrumenta por defecto: la traza empieza en el servidor. Si el usuario lo pide, solo en esos flujos, a través de un proxy propio, sin credenciales en el cliente. Lo que llega del navegador no es de fiar y no prueba nada. Si la interfaz se genera en el servidor, esa parte sigue las reglas normales.

## Qué consultar antes de elegir versión
Las guías de inicio suelen usar el envío inmediato para ver resultados pronto: tómalas como ejemplo de la API, no del arranque. La versión publicada está en el repositorio oficial de cada lenguaje; si API y SDK se numeran por separado, anota las dos.

Estado por lenguaje: https://opentelemetry.io/docs/languages/ · Variables: https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/ · Convenciones de nombres: https://opentelemetry.io/docs/specs/semconv/
