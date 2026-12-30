# Historia del ejemplo Facturador

Esta es la conversación con la que se creó el ejemplo **Facturador**: lo que pidió el cliente, lo que preguntó SpecFounder con sus recomendaciones y lo que se contestó. Son **11 sesiones** y **66 respuestas** del cliente, sin contar los comandos de inicio.

## Antes de leer

- **El cliente es simulado.** Lo interpretó Claude haciendo de dueño de negocio sin conocimientos técnicos, con dudas y cambios de opinión. Nadie ha validado el producto.
- **Los textos son los originales.** Solo se quitaron rutas del equipo, instrucciones internas de la prueba y notas del probador, y se ajustaron títulos y saltos de línea.
- **Se omite una sesión repetida:** un segundo intento de retomar Notificaciones desde el mismo punto, que hizo las mismas preguntas.
- **Las cifras legales y de precios no están verificadas** (WhatsApp, DIAN, Ley 2300). El propio ejemplo las marca como pendientes.
- El kit se fue corrigiendo entre sesiones, por eso el estilo de las primeras y las últimas no es idéntico.

## Sesiones

| # | Sesión | Parte | Respuestas del cliente |
|---|---|---|---|
| 1 | [Arranque, solicitud y visión](#sesion-1) | Lo común | 10 |
| 2 | [Perfiles, planes, reglas comunes, arquitectura y módulos](#sesion-2) | Lo común | 8 |
| 3 | [Empresas: visión del módulo](#sesion-3) | Módulo Empresas | 3 |
| 4 | [Empresas: del segundo tema al cierre](#sesion-4) | Módulo Empresas | 10 |
| 5 | [Clientes, completo](#sesion-5) | Módulo Clientes | 10 |
| 6 | [Usuarios y permisos, completo](#sesion-6) | Módulo Usuarios | 11 |
| 7 | [Notificaciones: primera sección, hasta el corte](#sesion-7) | Módulo Notificaciones | 2 |
| 8 | [Notificaciones: prueba con un resumen equivocado](#sesion-8) | Módulo Notificaciones | 0 |
| 9 | [Notificaciones: usuarios, avisos y paquetes](#sesion-9) | Módulo Notificaciones | 5 |
| 10 | [Notificaciones: funciones, flujos y arquitectura](#sesion-10) | Módulo Notificaciones | 4 |
| 11 | [Notificaciones: revisión final y cierre](#sesion-11) | Módulo Notificaciones | 3 |

<a id="sesion-1"></a>

## Sesión 1. Arranque, solicitud y visión

**Por dentro:** Guardó el pedido textual y la solicitud aprobada, creó el programa con `programa.py iniciar "Facturador"` y cerró la Visión. Cortó al terminar la fase.

### 👤 Cliente

> /iniciar

### 🤖 SpecFounder

**SpecFounder v2 activado.**

Voy a construir la fundación del spec contigo, guardando cada respuesta para poder retomar aunque se cierre la sesión. Sirve para software y para obras creativas.

**1. ¿Para qué es este spec?**

- **Código** — un sistema, app, API, página web, CLI… (cualquier tecnología).
- **Creativo** — una novela, una serie de imágenes, un guion de video u otra obra.

Mi recomendación: elige la categoría y, si dudas del subtipo, te ayudo a ubicarlo.

---

### 👤 Cliente

> Código. Quiero hacer un sistema de facturación para venderlo a pequeñas empresas y que cada una lleve ahí su gestión. Muchos usuarios con distintos perfiles, que todo quede registrado, que cuando una empresa se registre se le cree su propia página, con planes, y pienso tener 4 versiones según el tipo de negocio. Van a ser más de 12 módulos.

### 🤖 SpecFounder

Anotado: es **código**, y guardé tu descripción tal como la escribiste para partir de ella más adelante, sin que tengas que repetirla.

**2. ¿En qué formato quieres el spec?**

- **OpenSpec** — un spec por cada capacidad del sistema, con el flujo de comandos `/opsx`.
- **GitHub Spec-Kit** — constitución, spec, plan y tareas, con los comandos `/speckit`.
- **SDD genérico** — documentos markdown sencillos (`SPEC.md`, `CONTEXT.md`, `docs/adr/`), sin instalar ninguna herramienta.

Mi recomendación: **SDD genérico**, salvo que ya uses una de las otras dos. Esta elección solo cambia el formato de los documentos finales, no la entrevista, y se puede migrar después.

### 👤 Cliente

> No conozco ninguna de esas. La que recomiendas.

### 🤖 SpecFounder

Queda **SDD genérico**: documentos de texto sencillos, sin instalar nada.

**3. ¿De qué punto partes?**

- **Nuevo** — tienes la idea, pero nada escrito ni programado.
- **Nuevo, pero ya tengo material escrito** — notas, lista de módulos, documentos, flujos, correos con clientes…
- **Existente** — ya hay código funcionando, aunque esté incompleto.

Mi recomendación: si ya tienes algo escrito sobre los 12 módulos o las 4 versiones, aunque sean notas sueltas, elige la **segunda**: lo organizo primero y solo te pregunto lo que falte. Si todo está en tu cabeza, elige **Nuevo**.

### 👤 Cliente

> Nuevo, está todo en mi cabeza.

### 🤖 SpecFounder

Proyecto **nuevo**: lo iremos sacando de tu cabeza por partes.

**4. ¿Guardamos el avance de estas sesiones en git?**

Tus respuestas y los borradores del spec se guardan en la carpeta `.specfounder/` de este proyecto. Puedes:

- **Versionarla** — entra en el historial de git junto con el proyecto. Si subes el repositorio, puedes seguir desde otro equipo o compartir el avance con otras personas.
- **Ignorarla** — se queda solo en este equipo. En git entrarían únicamente los documentos finales.

Mi recomendación: **versionarla**. Un proyecto de más de 12 módulos llevará muchas sesiones, y así no dependes de un solo equipo. Ignórala solo si el repositorio será público y no quieres que se vean tus notas de trabajo.

### 👤 Cliente

> Sí, versionarla.

### 🤖 SpecFounder

Queda **versionada**: `.specfounder/` irá en git con el proyecto. No he hecho ningún commit; inclúyela en el tuyo cuando quieras.

Ahora voy a dejar por escrito tu pedido. Ya tengo tu descripción literal; solo necesito aclarar cuatro puntos que se pueden entender de varias formas. Puedes contestarlas todas juntas, con el número de cada una.

**1. ¿Cómo se llama el proyecto?**

Mi recomendación: si aún no tiene nombre, usamos "Facturador" como provisional y lo cambias cuando quieras.

**2. Cuando dices que a cada empresa "se le cree su propia página", ¿qué te imaginas?**
- a) Una dirección propia para que sus usuarios entren a trabajar, por ejemplo `mitienda.tusistema.com`.
- b) Una web pública que vean los clientes de esa empresa, con su información o su catálogo.
- c) Las dos.

Mi recomendación: **a)** para empezar. La web pública es casi otro producto y se puede añadir después.

**3. ¿Cuáles son los 4 tipos de negocio, y qué cambia de una versión a otra?**

Mi recomendación: un solo sistema en el que cada versión activa unos módulos u otros, en lugar de cuatro sistemas distintos que mantener.

**4. ¿Qué módulos tienes en mente?**

Mi recomendación: escríbelos tal como te salgan, sin ordenarlos ni preocuparte por si falta alguno. Después los organizamos juntos.

### 👤 Cliente

> 1. Facturador está bien por ahora.
> 2. Las dos: que el cliente entre a trabajar en su dirección y que también sus clientes puedan ver ahí sus facturas y pagarlas. Catálogo no.
> 3. Comercio (tiendas), Servicios (gente que cobra por horas o proyectos), Restaurantes y Distribuidores que venden al mayor. De acuerdo con un solo sistema. No tengo claro bien qué cambia, comercio y distribuidores llevan inventario, servicios no.
> 4. clientes, productos, facturas, cotizaciones, cobros, inventario, compras, proveedores, gastos, usuarios y permisos, reportes, impuestos, caja, mesas para restaurantes, y lo de los planes que me pagan a mí. Ah, y notificaciones por correo y whatsapp.

### 🤖 SpecFounder

Este es el registro de tu solicitud, para que confirmes que entendí bien antes de seguir.

**Lo que escribiste**

> Quiero hacer un sistema de facturación para venderlo a pequeñas empresas y que cada una lleve ahí su gestión. Muchos usuarios con distintos perfiles, que todo quede registrado, que cuando una empresa se registre se le cree su propia página, con planes, y pienso tener 4 versiones según el tipo de negocio. Van a ser más de 12 módulos.

**Cómo queda, con tus aclaraciones**

**Facturador** (nombre provisional) es un sistema de facturación y gestión que se vende a pequeñas empresas.

- **Usuarios:** muchos, con distintos perfiles. Todo queda registrado.
- **Dirección propia:** se crea cuando la empresa se registra. Ahí entran a trabajar sus usuarios, y ahí los clientes de esa empresa ven sus facturas y las pagan. No hay catálogo.
- **Planes:** es lo que cada empresa te paga a ti.
- **Un solo sistema con 4 versiones:**
  - Comercio (tiendas): con inventario.
  - Servicios (cobran por horas o proyectos): sin inventario.
  - Restaurantes: inventario por definir.
  - Distribuidores (venden al mayor): con inventario.
- **16 módulos:** clientes, productos, facturas, cotizaciones, cobros, inventario, compras, proveedores, gastos, usuarios y permisos, reportes, impuestos, caja, mesas (para restaurantes), planes y notificaciones por correo y WhatsApp.
- **Por definir más adelante:** qué más cambia entre las versiones.

**Un ajuste mío:** usaste "cliente" para dos cosas distintas, la empresa que te paga a ti y la persona que le compra a esa empresa. Aquí las separé como "la empresa" y "los clientes de esa empresa". Los nombres definitivos los elegimos después.

**¿Apruebas este registro de solicitud? ¿Corrijo algo?**

### 👤 Cliente

> Sí, está bien. Restaurantes también con inventario pero de ingredientes.

### 🤖 SpecFounder

Solicitud **aprobada**, con tu añadido: Restaurantes también lleva inventario, pero de ingredientes.

Con 16 módulos, 4 versiones y planes, Facturador es demasiado grande para un solo documento y una sola sesión. Te propongo trabajarlo en **modo programa**:

1. **Primero lo común, una sola vez:** para qué existe el sistema, las 4 versiones, los planes, los perfiles de usuario y las reglas que valen para todo, como qué queda registrado o cómo se separan los datos de cada empresa. Calculo 1 o 2 sesiones.
2. **Después, un módulo por sesión:** cada uno tiene su propio spec y deja escrito qué ofrece a los demás y qué necesita de ellos. Lo que ya decidiste en lo común no se vuelve a preguntar.
3. **Tú revisas cada módulo al cerrarlo.** Si más adelante cambias algo común, quedan marcados los módulos ya empezados que haya que revisar.

La ventaja es que puedes empezar a construir los primeros módulos sin haber especificado los 16. A cambio, son más sesiones, aunque más cortas.

Mi recomendación: **sí**.

**¿Trabajamos Facturador en modo programa?**

### 👤 Cliente

> Sí, vamos así.

### 🤖 SpecFounder

Facturador queda en **modo programa**. Empezamos por lo común, y lo primero es la **Visión**: por qué existe el sistema, qué problema resuelve y qué lo hace distinto. Servirá de guía para los 16 módulos.

He preparado tres versiones a partir de tu solicitud.

**Alternativa 1: el problema**

> Una pequeña empresa suele llevar sus facturas, cobros, compras y gastos en sitios distintos, y por eso le cuesta saber cuánto ha vendido, quién le debe y qué hizo cada persona. Facturador existe para reunir esa gestión en un solo lugar, donde cada usuario ve lo que le corresponde y todo queda registrado.
>
> Lo que lo distingue es que la factura no es un documento suelto: está conectada con el cobro, el inventario y los reportes, y el sistema trae solo lo que ese tipo de negocio necesita.

_Por qué esta:_ apuesta por el orden y el control. Es fácil de entender, pero se parece a lo que prometen otros sistemas de gestión.

**Alternativa 2: el tipo de negocio**

> Una tienda, un restaurante, un distribuidor y un profesional que cobra por horas facturan todos, pero no trabajan igual. Facturador existe para que cada pequeña empresa lleve su gestión completa en un sistema que ya viene preparado para su tipo de negocio, sin pagar ni aprender lo que no usa.
>
> Lo que lo distingue es que es un solo sistema con cuatro versiones: Comercio, Servicios, Restaurantes y Distribuidores. Al registrarse, cada empresa recibe su propia dirección, donde su equipo trabaja y donde quienes le compran ven y pagan sus facturas.

_Por qué esta:_ apuesta por la adaptación a cada negocio. Obliga a que las cuatro versiones se noten de verdad distintas.

**Alternativa 3: cobrar**

> Emitir una factura no sirve de mucho si después cuesta cobrarla. Facturador existe para que una pequeña empresa pase de la venta al dinero cobrado sin perseguir a nadie: emite la factura, la envía por correo o WhatsApp y quien le compra la ve y la paga en la dirección propia de la empresa.
>
> Lo que lo distingue es que esa dirección une a las dos partes, y que alrededor del cobro está el resto de la gestión, adaptada a cada tipo de negocio.

_Por qué esta:_ apuesta por un beneficio muy concreto, cobrar antes. Encaja menos con tiendas y restaurantes, que suelen cobrar en el momento.

Mi recomendación: **la 2**. Es la que mejor recoge lo que me contaste, y ayuda a decidir qué módulos lleva cada versión.

**¿Cuál eliges (1, 2 o 3), o prefieres que combine o ajuste alguna? ¿Quieres añadir algo?**

### 👤 Cliente

> La 2, pero mete lo de que todo queda registrado y se sabe quién hizo qué, eso para mí es importante.

### 🤖 SpecFounder

Así queda la Visión con tu cambio, que está en negrita:

> Una tienda, un restaurante, un distribuidor y un profesional que cobra por horas facturan todos, pero no trabajan igual. Facturador existe para que cada pequeña empresa lleve su gestión completa en un sistema que ya viene preparado para su tipo de negocio, sin pagar ni aprender lo que no usa, **y donde todo queda registrado: siempre se sabe quién hizo qué y cuándo.**
>
> Lo que lo distingue es que es un solo sistema con cuatro versiones: Comercio, Servicios, Restaurantes y Distribuidores. Al registrarse, cada empresa recibe su propia dirección, donde su equipo trabaja y donde quienes le compran ven y pagan sus facturas.

Al estar en la Visión, el registro de quién hizo qué será una regla común para los 16 módulos. Más adelante concretamos qué acciones se registran, quién puede consultarlas y cuánto tiempo se guardan.

**¿Confirmas esta Visión, o corrijo algo?**

### 👤 Cliente

> Confirmada.

### 🤖 SpecFounder

Visión **confirmada** y guardada. Para completar esta parte me faltan cuatro respuestas, que puedes darme juntas:

**1. ¿Quién es el usuario principal dentro de cada empresa?** Todos los perfiles contarán, pero cuando haya que elegir, el diseño favorecerá a este.
- a) El dueño o encargado, que factura y también quiere ver cómo va el negocio.
- b) El empleado que factura o cobra todo el día, como un cajero o un vendedor.

Mi recomendación: **a)**. En una empresa pequeña suele ser quien decide contratar el sistema y quien más partes usa.

**2. ¿Cómo sabrás que Facturador funciona bien?** Necesito resultados que se puedan medir.

Mi recomendación:
- a) Una empresa nueva emite su primera factura en menos de 15 minutos desde que se registra, sin ayuda.
- b) Hacer una factura de 3 productos toma menos de 1 minuto.
- c) El 100 % de las acciones sobre dinero y permisos muestra quién las hizo y cuándo.
- d) Ninguna empresa puede ver datos de otra, comprobado con pruebas antes de cada publicación.

¿Te sirven? Cambia las cifras o añade lo que quieras.

**3. ¿Qué NO tendrá la primera versión?** El catálogo público ya está descartado.

Mi recomendación: dejar fuera también la contabilidad completa (libros y balances), la nómina y una aplicación para instalar en el móvil. Se usaría desde el navegador, también en el teléfono.

**4. ¿En qué país o países lo venderás primero?**

Mi recomendación: **empezar por uno solo**. Los impuestos y los requisitos legales de una factura cambian mucho entre países. ¿Cuál sería?

### 👤 Cliente

> 1. a
> 2. Me sirven.
> 3. De acuerdo, sin contabilidad ni nómina ni app.
> 4. Colombia primero, después México quizás.

### 🤖 SpecFounder

Con esto queda **cerrada la Visión de Facturador**, y todo está guardado en `.specfounder/PROGRAMA.md`:

- **Usuario principal:** el dueño o encargado de cada empresa.
- **Criterios de éxito:** los cuatro que aceptaste.
  - Primera factura en menos de 15 minutos desde el registro.
  - Factura de 3 productos en menos de 1 minuto.
  - Autor y fecha en el 100 % de las acciones sobre dinero y permisos.
  - Ninguna empresa ve datos de otra.
- **Fuera de la primera versión:** catálogo público, contabilidad completa, nómina, aplicación para instalar en el móvil y otros países.
- **País:** Colombia. México queda anotado como posibilidad, no como decisión.

**Algo que conviene ir averiguando:** las reglas de factura electrónica de la DIAN afectan a las facturas, los impuestos y la numeración. Lo dejé como supuesto sin validar. Consúltalo con un contador o con un proveedor autorizado antes de que lleguemos a esos módulos.

**Lo que sigue**

Trabajamos una fase por sesión, para que cada una empiece ligera. Para continuar, **abre una sesión nueva en esta misma carpeta y escribe `/retomar`**. No tendrás que repetir nada.

Empezaremos con estas cuatro preguntas, por si quieres ir pensándolas:

1. Cómo llamar a la empresa que te paga a ti y cómo a quien le compra a ella, para no usar "cliente" para las dos.
2. Si una misma persona, como un contador externo, puede trabajar con varias empresas.
3. Qué perfiles de usuario trae cada empresa.
4. Quién administra Facturador por tu lado y qué puede ver de las empresas.

Después veremos la dirección propia, las versiones y los planes, y terminaremos lo común con la lista ordenada de módulos.

<a id="sesion-2"></a>

## Sesión 2. Perfiles, planes, reglas comunes, arquitectura y módulos

**Por dentro:** Recorrió el guion para sistemas que usan muchas empresas, escribió el glosario y el ADR-0001, creó los 24 módulos con `programa.py nuevo` y los comprobó con `programa.py validar`.

### 👤 Cliente

> /retomar

### 🤖 SpecFounder

**Sesión recuperada: Facturador** (software · SDD genérico · proyecto nuevo, grande)

**Progreso**
- ✅ Visión, 4 criterios de éxito y fuera de alcance
- ⏳ Usuarios y perfiles: retomamos aquí
- ⬜ Funcionalidades por módulo (tus 16 módulos ya están anotados)
- ⬜ Flujos de usuario
- ⬜ Arquitectura
- ⬜ Requisitos no funcionales

**Glosario:** 0 términos · **Decisiones de arquitectura:** 0

**Última decisión:** el usuario principal es el dueño o encargado de la empresa. Se empieza por Colombia, y México quizás después. Quedan fuera la contabilidad completa, la nómina, la app para instalar y el catálogo.

**Pendiente de resolver**
- "Cliente" nombra dos cosas distintas (lo vemos ahora).
- Qué más cambia entre las 4 versiones, además del inventario.
- Los requisitos de la factura electrónica de Colombia (DIAN), que hay que confirmar con un contador o un proveedor autorizado.

---

**Seguimos con quién usa el sistema.** Son 4 preguntas y puedes contestarlas en un solo mensaje. Si te sirve mi recomendación, basta con "1 sí".

**1. ¿Cómo llamamos a la empresa que te paga a ti, y cómo a quien le compra a ella?** Hasta ahora "cliente" ha servido para las dos.

Mi recomendación: **Empresa** para la que te paga y **Comprador** para quien le compra. Tu módulo "clientes" pasaría a llamarse "compradores".

**2. ¿Una misma persona puede trabajar en varias empresas?** Por ejemplo, un contador que atiende a tres.

Mi recomendación: sí, con una sola cuenta y un acceso separado a cada empresa. Así puede tener un perfil distinto en cada una.

**3. ¿Qué perfiles trae cada empresa desde el principio, y puede crear los suyos?**

Mi recomendación: estos cinco. Para empezar no dejaría crear otros; se puede añadir más adelante, por ejemplo en un plan alto.
- **Dueño:** todo, incluido el plan que paga.
- **Administrador:** todo, menos el plan.
- **Vendedor:** cotizaciones y facturas.
- **Cajero:** cobros y caja.
- **Contador:** ve todo, pero no cambia nada.

**4. ¿Quién administra Facturador por dentro, y qué puede ver de las empresas?** Me refiero a ti y a quien te ayude con el soporte.

Mi recomendación: un perfil aparte, que no pertenece a ninguna empresa. Ve la lista de empresas, su plan y sus pagos. Para entrar a las facturas o los datos de una empresa, tiene que escribir el motivo, y ese acceso queda registrado.

### 👤 Cliente

> 1. Empresa sí, pero Comprador no me gusta, mis usuarios van a decir cliente. Que cliente sea el que le compra a la empresa y ya.
> 2. Sí
> 3. Sí, y en restaurantes falta el mesero.
> 4. Sí, así.

### 🤖 SpecFounder

Guardado. Así queda:

- **Empresa:** el negocio que contrata Facturador.
- **Cliente:** quien le compra a esa Empresa. "Comprador" queda descartado y tu módulo sigue llamándose "clientes".
- **Cuentas:** una persona usa una sola cuenta, con su propio acceso y perfil en cada Empresa.
- **Perfiles:** Dueño, Administrador, Vendedor, Cajero y Contador, más Mesero solo en Restaurantes. De momento, las Empresas no pueden crear los suyos.
- **Administración de Facturador:** un perfil aparte. Para entrar a los datos de una Empresa hay que escribir el motivo, y queda registrado.

---

**Ahora, el mesero, los datos y la dirección de cada Empresa.** Igual que antes: si te sirve mi recomendación, basta con "sí".

**1. ¿Qué puede hacer el Mesero?**

Mi recomendación: ver las mesas, tomar y cambiar pedidos, y pedir la cuenta. No cobra, no factura y no ve reportes; de cobrar se encarga el Cajero.

**2. ¿Cómo separamos los datos de cada Empresa?** Se puede tener una base de datos para todas o una por Empresa. Cambiarlo después cuesta mucho.

Mi recomendación: una sola para todas, configurada para que la propia base de datos impida que una Empresa lea lo de otra, aunque el programa tenga un error. Es más barata y fácil de mantener que cientos de bases separadas.

**3. ¿Cómo es la dirección propia de cada Empresa, y puede cambiarla?**

Mi recomendación: el nombre de la Empresa delante del tuyo, por ejemplo `latienda.facturador.com` (el dominio definitivo lo eliges tú).
- La Empresa elige el nombre al registrarse, si está libre.
- Puede cambiarlo, y la dirección anterior sigue llevando a la nueva durante 90 días.
- Usar un dominio suyo, como `latienda.com`, lo dejaría para más adelante, en un plan alto.

**4. ¿Qué pasos sigue una Empresa para registrarse?**

Mi recomendación: escribe sus datos, elige su tipo de negocio y su dirección, confirma su correo y entra a trabajar. Si algo falla a medias, continúa donde iba, sin quedar registrada dos veces.

---

_Nota para quien coordina: para guardar esta ronda creé un script temporal, `r1_upd.py`, en la carpeta que contiene `facturador`, fuera de la carpeta permitida. Ya lo borré y no toqué nada más ahí._

### 👤 Cliente

> 1. Sí, aunque en restaurantes chiquitos el mesero también cobra.
> 2. No sé de eso, lo que digas.
> 3. Sí
> 4. Sí. ¿Y la versión se puede cambiar después? una tienda que luego pone un cafecito

### 🤖 SpecFounder

Guardado: una sola base de datos que impide mezclar los datos de las Empresas, la dirección propia de cada una y los pasos del registro. La base de datos también queda como tu primera decisión de arquitectura, con sus motivos, porque cambiarla después sería costoso.

Has sacado dos casos que conviene resolver ahora: el mesero que cobra y la tienda con cafecito. Los dos van en esta ronda.

---

**1. ¿Cómo cobra el Mesero en un restaurante pequeño?**

Mi recomendación: que una persona pueda tener varios perfiles en la misma Empresa. En el restaurante pequeño, el dueño le da Mesero y Cajero; en el grande, solo Mesero. Además, el Cajero podría emitir la factura en el momento de cobrar, algo que aún no habíamos dicho.

**2. ¿Se puede cambiar de versión después?**

Mi recomendación: sí, en cualquier momento y sin perder datos. Pero la tienda con cafecito no necesita cambiar, porque sigue siendo una tienda. Seguiría en Comercio y activaría además lo que le falta de Restaurantes: las mesas y el inventario de ingredientes.

**3. ¿Qué trae cada versión?** Dijiste que no lo tenías claro, así que te propongo un reparto para que lo corrijas.

Mi recomendación:

- **Todas:** clientes, productos (en Servicios, lo que cobra), facturas, cobros, compras, proveedores, gastos, usuarios y permisos, reportes, impuestos, planes y notificaciones.

| Versión | Trae además |
|---|---|
| **Comercio** | Inventario, caja y cotizaciones |
| **Servicios** | Cotizaciones, y registro de horas y proyectos |
| **Restaurantes** | Mesas, caja e inventario de ingredientes |
| **Distribuidores** | Inventario, caja, cotizaciones y precios según la cantidad |

El registro de horas y proyectos y los precios según la cantidad no estaban en tu lista. Los añado porque sin ellos Servicios y Distribuidores casi no tendrían nada propio.

**4. ¿Qué diferencia a un plan barato de uno caro?**

Mi recomendación: solo dos límites, cuántos usuarios tiene la Empresa y cuántas facturas hace al mes. Todos los planes traen su versión completa, así nadie descubre que le falta algo básico. Los precios y las cantidades los ponemos después.

### 👤 Cliente

> 1. Sí
> 2. Sí, pero lo del cafecito que sea un extra que se paga aparte.
> 3. Me gusta. Lo de horas y proyectos déjalo para después de la primera versión. Precios por cantidad sí.
> 4. Sí. Y un plan gratis limitado para que prueben.

### 🤖 SpecFounder

Guardado:

- **Varios perfiles:** una persona puede ser Mesero y Cajero a la vez, y el Cajero emite la factura al cobrar.
- **Versiones:** se cambian cuando la Empresa quiera, sin perder datos. Combinar partes de otra versión, como la tienda con café, es un **extra** que se paga aparte. Si añade mesas, también tendrá el perfil Mesero.
- **Horas y proyectos:** después de la primera versión. Mientras tanto, quien cobra por horas puede facturarlas como un producto más, por ejemplo "hora de asesoría".
- **Precios según la cantidad:** en Distribuidores, desde el principio.
- **Planes:** limitan usuarios y facturas al mes, y habrá uno gratis.

---

**Ahora cerramos los planes: límites, impagos y cobro.**

**1. ¿Qué planes hay, y el gratis caduca?**

Mi recomendación: tres planes, y el gratis sin fecha de caducidad. Quien lo prueba se queda con sus datos dentro y sube de plan cuando le haga falta. Las cifras son un punto de partida que puedes cambiar, y los precios los pones tú más adelante.

| Plan | Usuarios | Facturas al mes |
|---|---|---|
| **Gratis** | 2 | 20 |
| **Básico** | 5 | 300 |
| **Pro** | 20 | 3.000 |

**2. ¿Qué pasa cuando una Empresa llega a su límite?**

Mi recomendación: avisarle al llegar al 80 %. Si llega al tope de facturas, no puede hacer más hasta el mes siguiente o hasta subir de plan, que se aplica al instante. Si llega al de usuarios, no puede añadir otro. Todo lo demás sigue funcionando: consultar, cobrar lo pendiente y sacar reportes.

**3. ¿Y si deja de pagar?**

Mi recomendación: 7 días de uso normal con avisos y después pasa al plan Gratis. No se borra nada. Si le sobran usuarios, el Dueño elige quiénes siguen entrando. Los extras se apagan, pero lo que registró en ellos se puede consultar. Si solo baja de plan, se aplica lo mismo con los límites del plan nuevo.

**4. ¿Cómo te pagan el plan y los extras?**

Mi recomendación: cobro automático a través de un servicio de pagos externo, para que no tengas que guardar datos de tarjetas. Podrían pagar con tarjeta o PSE, cada mes o cada año con descuento. Los extras irían en el mismo cobro y solo estarían disponibles en Básico y Pro.

### 👤 Cliente

> 1. Sí, pero el gratis con 1 usuario nada más.
> 2. Uy no, que no lo deje sin facturar, eso es grave para un negocio. Que lo deje seguir y le avise, y si se pasa dos meses seguidos ahí sí que tenga que subir.
> 3. Sí
> 4. Sí

### 🤖 SpecFounder

De acuerdo, cambio la regla: **pasarse del tope no deja a nadie sin facturar**. La Empresa sigue y recibe avisos; si se pasa dos meses seguidos, tiene que subir de plan.

También queda guardado:

- **Planes:** Gratis (1 usuario y 20 facturas al mes), Básico (5 y 300) y Pro (20 y 3.000).
- **Si no paga:** 7 días de uso normal con avisos y después pasa a Gratis, sin borrar nada.
- **Cobro:** automático, con tarjeta o PSE, cada mes o cada año. Los extras, solo en Básico y Pro.

---

**Ahora, cómo se protegen las facturas y el dinero.** La primera pregunta cierra tu regla de los dos meses.

**1. Si una Empresa se pasa dos meses seguidos y no sube de plan, ¿qué ocurre?**

Mi recomendación: avisarle 15 días antes y, desde el tercer mes, dejarle facturar solo hasta su tope mensual. Es decir, ahí sí podría quedarse sin facturar, pero con dos meses de margen. Con dos excepciones:
- **Si cayó a Gratis por no pagar:** el tope se aplica desde el primer día. Si no, podría facturar sin límite otros dos meses sin pagarte.
- **Si está en Pro:** no se bloquea, porque no hay un plan mayor. Acuerdas con ella uno a medida.

**2. ¿Qué operaciones deben hacerse completas o no hacerse?** Por ejemplo, si se cae internet a mitad de una factura.

Mi recomendación: estas tres. Y si alguien hace doble clic o reintenta, cuenta una sola vez.
- **Facturar:** asigna el número, descuenta el inventario si lo hay y anota lo que debe el Cliente.
- **Cobrar:** registra el pago, baja la deuda y lo suma a la caja si la hay.
- **Comprar:** suma al inventario si lo hay y anota lo que se le debe al proveedor.

**3. ¿Qué no se puede cambiar ni borrar nunca?**

Mi recomendación: las facturas emitidas y los cobros. Un error en una factura se corrige con una nota de crédito, y un cobro equivocado se anula dejando constancia de quién lo hizo. Los borradores y las cotizaciones sí se pueden editar.

**4. ¿Cómo se numeran las facturas y en qué moneda?**

Mi recomendación: cada Empresa lleva su propia numeración seguida, sin saltos, y puede usar un prefijo por local o por caja. Todo en pesos colombianos. En Colombia la DIAN autoriza los rangos de numeración, así que este punto lo dejaría pendiente de confirmar con un contador.

### 👤 Cliente

> 1. Sí, con esas excepciones.
> 2. Sí
> 3. Sí
> 4. Sí, pendiente con el contador. Algunos venden en dólares, pero eso después.

### 🤖 SpecFounder

Guardado:

- **Límites:** la regla de los dos meses, con sus dos excepciones.
- **Operaciones completas:** facturar, cobrar y comprar se hacen enteras o no se hacen.
- **Facturas y cobros:** no se cambian ni se borran; se corrigen dejando constancia.
- **Numeración:** seguida y propia de cada Empresa. Los rangos de la DIAN quedan pendientes con el contador.
- **Dólares:** después de la primera versión.

---

**Última ronda de reglas generales: registro, DIAN y cuidado de los datos.**

**1. Pediste que todo quede registrado. ¿Qué se guarda, quién lo ve y durante cuánto tiempo?**

Mi recomendación: todo cambio en dinero, inventario, usuarios, permisos y configuración, con quién lo hizo, cuándo, y qué había antes y después. Lo ven el Dueño, el Administrador y el Contador, y nadie puede modificarlo. Se conserva 5 años, salvo que tu contador indique otro plazo.

**2. ¿La factura electrónica de la DIAN entra en la primera versión?**

Mi recomendación: sí, porque una Empresa obligada a usarla no podría trabajar solo con Facturador si faltara. La haría a través de un proveedor ya autorizado por la DIAN, en vez de construir esa conexión desde cero. Antes de fijar los precios, pregunta cuánto cobra ese proveedor: si es por factura, cada una del plan Gratis te costaría dinero a ti.

**3. ¿Qué pasa con los datos de una Empresa que se va?**

Mi recomendación: el Dueño puede descargarlos todos cuando quiera, sin pedírtelo. Si cierra su cuenta, tiene 90 días para arrepentirse. Después se borra todo, menos lo que la ley obligue a conservar, que también hay que confirmar con el contador.

**4. ¿De qué fallos quieres enterarte tú?**

Mi recomendación: un aviso inmediato si alguna Empresa no puede entrar, facturar o cobrar, diciendo cuál es, para que lo sepas antes de que te llamen. Y una copia de seguridad diaria de todos los datos.

Después de esto quedan las decisiones técnicas comunes y la lista de módulos, que te propondré ya armada para que la corrijas.

### 👤 Cliente

> Sí a las cuatro. En la 1, el administrador que no vea lo que hizo el dueño.

### 🤖 SpecFounder

Guardadas las cuatro. Así queda quién ve el registro de cambios:

- **Dueño y Contador:** todo.
- **Administrador:** todo, menos lo que hizo el Dueño. Si el Dueño cambia un precio o el inventario, el Administrador verá el dato nuevo, pero no quién lo cambió.

Tu contador tiene ahora tres cosas por confirmar: los requisitos de la factura electrónica, los rangos de numeración de la DIAN y cuánto tiempo hay que conservar los datos.

---

**Terminamos lo común con cuatro decisiones técnicas.** Después viene la lista de módulos.

**1. ¿Quién va a construir Facturador, y hay alguna tecnología ya decidida?** Por ejemplo, porque tú o tu equipo ya trabajáis con ella.

Mi recomendación: si no hay ninguna, no la elijas todavía. La propondré en el plan, cuando esté claro todo lo que debe hacer el sistema.

**2. ¿Cuántas Empresas esperas tener el primer año?**

Mi recomendación: si no lo sabes, prepararlo para 200 Empresas y unas 300 personas trabajando a la vez, con pantallas que carguen en menos de 2 segundos. Es una cifra de partida, y crecer después no obligaría a rehacerlo.

**3. ¿Cómo ve y paga su factura el Cliente, y adónde llega ese dinero?**

Mi recomendación:
- **Para verla:** recibe un enlace privado por correo o WhatsApp y la abre sin crear una cuenta ni recordar una contraseña.
- **Para pagarla:** el dinero va directo a la Empresa, que conecta su propio servicio de pagos. Nunca pasa por ti, así no tienes que custodiar ni repartir dinero ajeno.

**4. ¿Dejamos preparado lo de los dólares?**

Mi recomendación: sí. Cada factura y cada cobro guardarían su moneda desde el principio, aunque por ahora solo haya pesos. Cuesta muy poco hacerlo ahora y evita tener que corregir todas las facturas antiguas después.

### 👤 Cliente

> 1. Un programador amigo, él usa Laravel. Eso ya está decidido.
> 2. Ni idea, pon eso.
> 3. Perfecto
> 4. Sí

### 🤖 SpecFounder

Guardado. Se construye en Laravel, el Cliente paga directo a la Empresa y cada factura guarda su moneda.

**Una consulta para tu amigo:** ¿puede usar **PostgreSQL** como base de datos? La recomiendo porque ya trae la forma de impedir que una Empresa lea los datos de otra, y funciona bien con Laravel. No hace falta la respuesta para seguir; sí antes del plan.

---

**Esta es la lista de módulos que propongo.** Son tus 16 más 8 que añado, marcados con ＋: unos salen de lo que hemos decidido y otros suelen olvidarse. Donde no digo versión, el módulo está en las cuatro.

**Primero: lo mínimo para vender Facturador (13)**

| Módulo | Para qué |
|---|---|
| Empresas ＋ | Registro y dirección propia |
| Usuarios y permisos | Cuentas y perfiles |
| Registro de cambios ＋ | Quién hizo qué y cuándo |
| Planes | Límites, extras y lo que te pagan |
| Clientes | A quién le vende la Empresa |
| Productos | Lo que vende, con su precio |
| Impuestos | Cuáles se aplican a cada venta |
| Facturas | Emitirlas, numerarlas y corregirlas |
| Factura electrónica ＋ | Envío a la DIAN por el proveedor autorizado |
| Cobros | Pagos, deudas y pago por enlace |
| Notificaciones | Correo y WhatsApp |
| Inventario | Existencias (Comercio y Distribuidores) |
| Caja | Apertura, cierre y efectivo (todas menos Servicios) |

**Después: completa la primera versión (10)**

| Módulo | Para qué |
|---|---|
| Cotizaciones | Ofertas que pasan a factura (todas menos Restaurantes) |
| Proveedores | A quién le compra la Empresa |
| Compras | Lo que compra y lo que debe |
| Gastos | Arriendo, servicios y otros pagos |
| Reportes | Cómo va el negocio |
| Mesas | Mesas y pedidos (Restaurantes, o como extra) |
| Ingredientes ＋ | Su inventario y cuánto gasta cada plato (Restaurantes, o como extra) |
| Precios por cantidad ＋ | Descuento según lo que se compra (Distribuidores) |
| Importación ＋ | Cargar clientes y productos desde Excel al empezar |
| Administración de Facturador ＋ | Tu panel: Empresas, planes y soporte |

**Tras la primera versión (1):** Horas y proyectos ＋ (Servicios).

**Fuera por ahora:** conectar Facturador con otros programas.

Con este orden, Comercio y Servicios podrían empezar a facturar tras el primer grupo. Restaurantes y Distribuidores tendrían que esperar al segundo para tener lo suyo.

**¿Corrijo algo, o la doy por confirmada?**

### 👤 Cliente

> Muy completa. Dos cosas: el inventario tiene que depender de compras, porque la mercancía entra cuando compro. Y pensándolo mejor, los precios por cantidad que sean para Comercio también. Lo demás está bien.

### 🤖 SpecFounder

Hechos los dos cambios, y la lista queda confirmada con 24 módulos.

- **Inventario depende de Compras.** Como Inventario va en el primer grupo, he adelantado también **Compras** y **Proveedores**, que estaban en el segundo. Ingredientes sigue la misma regla: entran cuando el restaurante compra.
- **Precios por cantidad** también está en Comercio.

El primer grupo pasa de 13 a 15 módulos, y el segundo de 10 a 8. Cuando lleguemos a Inventario veremos cómo registrar la mercancía que una tienda ya tiene el día que empieza, porque esa no entra por una compra.

---

**La parte común de Facturador está terminada.** Quedan decididos la visión, las cuatro versiones, los planes, los perfiles, 15 reglas que cumplen todos los módulos, las bases técnicas y el orden de trabajo. He comprobado que las dependencias entre los módulos encajan.

**Puedes ir consultando esto mientras avanzamos:**

| Con quién | Qué preguntar | Antes de |
|---|---|---|
| **Tu amigo programador** | Si puede usar PostgreSQL con Laravel | Preparar el plan de construcción |
| **Un contador** | Requisitos de la factura electrónica, rangos de numeración de la DIAN y cuánto tiempo conservar los datos | Cerrar Impuestos, Facturas y Factura electrónica |
| **Un proveedor autorizado por la DIAN** | Cuánto cobra, y si es por factura | Cerrar Planes y poner los precios |

**Siguiente paso:** abre una sesión nueva y escribe `/retomar`. Desde ahora trabajamos un módulo por sesión, y así cada una empieza ligera. Te recomendaré empezar por **Empresas**, el registro y la dirección propia de cada una, porque los otros 23 módulos dependen de él. No tendrás que repetir nada de lo que ya decidimos.

<a id="sesion-3"></a>

## Sesión 3. Empresas: visión del módulo

**Por dentro:** `programa.py estado` recomendó el módulo y `programa.py abrir empresas` preparó su carpeta.

**Nota de la prueba:** La sesión se cerró aquí a propósito, a mitad del módulo, para comprobar que se podía retomar.

### 👤 Cliente

> /retomar

### 🤖 SpecFounder

🔄 **Sesión recuperada: "Facturador"** (software · SDD genérico · proyecto nuevo, repartido en módulos)

**Lo común ya está cerrado:** visión, versiones, planes, perfiles, reglas generales y arquitectura. No te lo volveré a preguntar.

**Módulos:** 24 definidos, ninguno empezado todavía.

**Glosario:** 5 términos · **Decisiones de arquitectura:** 1 (los datos de todas las Empresas van en una sola base, que impide ver los de otra)

**Última decisión:** confirmaste la lista de módulos con dos cambios: la mercancía entra al inventario cuando compras, y Comercio también tiene precios por cantidad.

**Pendientes que no impiden empezar:**
- **Programador:** confirmar la base de datos. La recomendada es PostgreSQL.
- **Contador:** factura electrónica (DIAN), rangos de numeración y cuánto tiempo hay que conservar los datos. Hace falta antes de cerrar los módulos de impuestos, facturas y factura electrónica.
- **Tú:** los precios de los planes. También falta saber cuánto cobra el proveedor de la DIAN. Hacen falta antes de cerrar el módulo de planes.

▶️ **Retomo aquí: ¿con qué módulo empezamos?**

**Mi recomendación: Empresas**, que es el registro de cada Empresa, su versión y su dirección propia. Es el único que no depende de ningún otro, y los otros 23 dependen de él, directamente o a través de otros módulos.

Después vendrían Impuestos, Notificaciones y Registro de cambios, en el orden que prefieras.

¿Empezamos por Empresas, o prefieres otro?

### 👤 Cliente

> Empresas, dale.

### 🤖 SpecFounder

**Módulo Empresas · Sección 1 de 6: qué es y para qué sirve**

Esto es lo que ya decidimos y afecta a este módulo. No te lo vuelvo a preguntar, solo confírmalo. Los códigos (T-4, CP-1…) son las reglas y los criterios comunes, tal como están numerados en `PROGRAMA.md`.

**Para qué existe:** registrar cada Empresa con su versión (Comercio, Servicios, Restaurantes o Distribuidores) y darle su dirección propia.

**Quién lo usa sobre todo:** el Dueño.

**Qué incluye**
1. **Registro:** el Dueño pone los datos, el tipo de negocio y la dirección, confirma el correo y entra. Si algo falla a medias, continúa donde iba, sin que la Empresa quede registrada dos veces (T-5).
2. **Dirección propia:** `nombre.<dominio de Facturador>`, si el nombre está libre. Se puede cambiar, y la anterior lleva a la nueva durante 90 días (T-4).
3. **Cambio de versión:** en cualquier momento, sin perder datos.
4. **Irse de Facturador:** el Dueño descarga todos sus datos cuando quiera. Si cierra la cuenta, tiene 90 días para volver; después se borra todo, menos lo que la ley obligue a conservar (T-13).

**Cómo sabremos que funciona**
- Una Empresa nueva emite su primera factura en menos de 15 minutos desde que se registra, sin ayuda (CP-1). El registro es la primera parte de ese tiempo.
- Ninguna Empresa puede ver datos de otra (CP-4).

**Qué no incluye**
- Por ahora: que la Empresa use un dominio suyo.
- En la primera versión: catálogo público y países distintos de Colombia.
- Va en otros módulos: usuarios y perfiles; planes, extras y su cobro; y tu panel para ver todas las Empresas.

**¿Corrijo algo de esta lista, o la doy por confirmada?**

### 👤 Cliente

> Bien. Agrega que cada empresa pueda poner su logo y sus colores en su página.

### 🤖 SpecFounder

Agregado: **cada Empresa puede poner su logo y sus colores en su página**. El resto de la lista queda confirmado.

**Módulo Empresas · Sección 1 de 6: lo que falta por definir**

**1. ¿Dónde se ven el logo y los colores?**

Mi recomendación: en todo lo que ve el Cliente (la página donde ve y paga su factura, la factura que descarga y los correos que recibe) y en la pantalla donde entra el equipo. En las pantallas de trabajo, solo el logo, para que sean iguales y fáciles de leer en todas las Empresas.

**2. ¿Hasta dónde puede personalizar cada Empresa?**

Mi recomendación: el logo y dos colores, uno principal y uno secundario. No podría cambiar los textos, el tipo de letra ni la distribución de la página. Si elige un color sobre el que no se lee bien, el sistema ajusta el color del texto.

**3. ¿Se piden el logo y los colores al registrarse?**

Mi recomendación: no. Se ponen después, cuando el Dueño quiera, para que nada retrase la primera factura. Mientras tanto, se ven el nombre de la Empresa y los colores de Facturador.

**4. ¿Cómo sabremos que este módulo funciona bien?**

Mi recomendación, cuatro medidas:
- Registrar una Empresa toma menos de 3 minutos, sin contar lo que tarde en llegar el correo de confirmación.
- Todo registro que se interrumpe se puede continuar, y la Empresa nunca queda duplicada.
- Cuando una Empresa cambia su dirección, la anterior siempre lleva a la nueva durante los 90 días.
- Poner el logo y los colores toma menos de 2 minutos.

Puedes responder "sí a todo" o decirme el número y qué cambiarías.

### 👤 Cliente

> Sí a todo

### 🤖 SpecFounder

Anotado. La sección 1 queda cerrada, con el logo, los colores y las cuatro medidas.

**Módulo Empresas · Sección 2 de 6: quién puede hacer qué**

Esto sale de los perfiles y las reglas que ya decidimos:

- **Quien se registra:** crea la Empresa sin tener cuenta antes.
- **Dueño:** todo. Es el único que puede descargar todos los datos y cerrar la cuenta (T-13).
- **Administrador:** cambia los datos de la Empresa, la versión, la dirección, el logo y los colores. Sale de lo que decidimos para su perfil: todo, menos el plan.
- **Contador:** ve toda esta información, pero no cambia nada.
- **Vendedor, Cajero y Mesero:** no hacen nada en este módulo. Solo entran por la dirección de su Empresa.
- **Cliente:** ve su factura con el logo y los colores de la Empresa, sin crear una cuenta (T-15).
- **Administrador de Facturador:** ve la lista de Empresas. Para entrar a los datos de una, tiene que escribir el motivo, y queda registrado (T-2).
- **Varias Empresas:** una misma persona puede estar en más de una con una sola cuenta (T-1).

**Una cosa la deduje yo, no la habíamos hablado:** quien registra la Empresa queda como su Dueño.

**¿Corrijo algo de esta lista, o la doy por confirmada?**

<a id="sesion-4"></a>

## Sesión 4. Empresas: del segundo tema al cierre

**Por dentro:** Retomó desde el disco, sin la conversación anterior. Comprobó el módulo con `validar_spec.py` y `programa.py validar`, lo emitió a `docs/` y generó la página HTML.

### 👤 Cliente

> /retomar

### 🤖 SpecFounder

🔄 **Sesión recuperada: Facturador**

**Proyecto completo:** lo común ya está cerrado. De los 24 módulos, 1 está en curso (Empresas) y 23 están pendientes. Seguimos con **Empresas**, porque casi todos los demás dependen de él.

**Avance de Empresas:**

✅ Visión · ⏳ Usuarios y casos de uso · ⬜ Funcionalidades · ⬜ Flujos · ⬜ Arquitectura · ⬜ Requisitos no funcionales

- **Glosario:** 5 términos (Empresa, Cliente, Versión, Plan y Extra).
- **Decisiones de arquitectura registradas:** 1, los datos de todas las Empresas van en una sola base que impide mezclarlos.
- **Última decisión:** cada Empresa puede poner su logo y dos colores. Se ven en lo que recibe el Cliente y en la pantalla de entrada. Son opcionales y no se piden al registrarse.
- **Pendiente en este módulo:** nada de lo anterior.
- **Pendiente en el proyecto (no impide seguir con Empresas):**
  - Confirmar la base de datos con tu programador.
  - Consultar con el contador la factura electrónica, la numeración y los plazos de conservación.
  - Definir los precios de los planes y averiguar cuánto cobra el proveedor de la DIAN.

---

▶️ **Retomo aquí: quién hace qué en el módulo Empresas**

Casi todo sale de lo que ya decidiste. Solo el primer punto lo he supuesto yo:

1. **Persona sin cuenta:** puede registrar una Empresa y queda como su Dueño *(esto lo supongo yo)*.
2. **Dueño:** puede hacer todo. Solo él descarga todos los datos y cierra la cuenta.
3. **Administrador:** puede cambiar los datos de la Empresa, la versión, la dirección, el logo y los colores.
4. **Contador:** ve todo, pero no cambia nada.
5. **Vendedor, Cajero y Mesero:** no hacen nada en este módulo.
6. **Cliente:** ve la página de su factura con el logo y los colores de la Empresa, sin necesidad de cuenta.
7. **Administrador de Facturador:** ve la lista de Empresas. Para entrar a los datos de una tiene que escribir el motivo, y queda registrado.
8. **Varias Empresas:** una persona puede tener varias con una sola cuenta.

**¿Corrijo algo de esta lista, o la doy por confirmada?**

### 👤 Cliente

> Está bien, menos una cosa: la versión y la dirección que solo las cambie el dueño, eso es delicado.

### 🤖 SpecFounder

Corregido: la versión y la dirección **solo las cambia el Dueño**. El Administrador puede cambiar los datos de la Empresa, el logo y los colores. Con esto queda cerrada la parte de usuarios.

✅ Visión · ✅ Usuarios y casos de uso · ⏳ Funcionalidades · ⬜ Flujos · ⬜ Arquitectura · ⬜ Requisitos no funcionales

---

**Qué hace el módulo Empresas**

El contenido sale de lo que ya decidiste. Las prioridades las propongo yo: **P1** es lo imprescindible para lanzar y **P2** es importante, pero puede llegar un poco después.

1. **Registro (P1):** la persona pone los datos de la Empresa, el tipo de negocio y la dirección, confirma su correo y entra. Si algo falla, continúa donde iba, sin que la Empresa quede registrada dos veces.
2. **Dirección propia (P1):** se elige al registrarse, si está libre. El Dueño puede cambiarla, y la anterior lleva a la nueva durante 90 días.
3. **Datos y versión (P1):** el Dueño y el Administrador cambian los datos de la Empresa. Solo el Dueño cambia la versión, y no se pierde nada.
4. **Logo y colores (P2):** el logo y dos colores, opcionales. Mientras falten, se ven el nombre de la Empresa y los colores de Facturador.
5. **Descarga y cierre (P2):** el Dueño descarga todos sus datos cuando quiera. Si cierra la cuenta, tiene 90 días para volver. Después se borra todo, menos lo que la ley obligue a conservar.

Los cambios de configuración, como los datos, la versión o la dirección, quedan registrados: quién, cuándo, qué había antes y qué hay después.

**¿Corrijo algo de esta lista, o la doy por confirmada?**

Después te preguntaré solo lo que falta, por ejemplo qué datos se piden al registrarse y qué pasa con el inventario si una Empresa cambia a una versión que no lo trae.

### 👤 Cliente

> Confirmada.

### 🤖 SpecFounder

Confirmadas las cinco áreas y sus prioridades. Para cerrar las funcionalidades de Empresas faltan estas cuatro preguntas:

**1. ¿Qué datos se piden al registrarse?**

Mi recomendación: solo lo necesario para entrar.
- De la persona: nombre, correo y contraseña.
- De la Empresa: nombre, tipo de negocio y dirección de su página.

El NIT o la cédula, la dirección física, la ciudad y el teléfono se piden justo antes de la primera factura. Así el registro toma menos de 3 minutos.

**2. Si una Empresa cambia de versión, ¿qué pasa con lo que la nueva no trae?** Por ejemplo, una tienda con inventario que pasa a Servicios.

Mi recomendación: esos datos se guardan y se pueden consultar, pero no cambiar. Antes de confirmar, el sistema le muestra al Dueño qué partes dejará de usar. Si vuelve a la versión anterior o contrata esa parte como extra, sigue donde estaba.

**3. ¿Cómo recibe el Dueño la descarga de todos sus datos?**

Mi recomendación: un solo archivo con tablas que se abren en Excel (clientes, productos, facturas, cobros y lo demás) y las facturas en PDF. Como puede tardar, el sistema lo prepara y le avisa por correo cuando está listo.

**4. Cuando el Dueño cierra la cuenta, ¿qué se puede hacer durante los 90 días para volver?**

Mi recomendación:
- **Equipo:** ya no puede entrar.
- **Dueño:** entra solo para descargar sus datos o recuperar la cuenta, y no se le cobra el plan.
- **Clientes:** siguen viendo sus facturas con su enlace, pero no pueden pagarlas por la página.
- **Dirección:** queda reservada, para que nadie más la tome.

Puedes responder «sí a todo» o decirme el número y qué cambiarías.

### 👤 Cliente

> Sí a todo, pero en la 4 que los clientes sí puedan pagar, si me deben plata la empresa la quiere cobrar igual.

### 🤖 SpecFounder

Anotado: aunque la cuenta esté cerrada, durante los 90 días los clientes **ven y pagan** sus facturas, y cada pago queda registrado. Las otras tres respuestas quedan como te las recomendé, y con esto se cierran las funcionalidades.

✅ Visión · ✅ Usuarios y casos de uso · ✅ Funcionalidades · ⏳ Flujos · ⬜ Arquitectura · ⬜ Requisitos no funcionales

---

**Los flujos de Empresas, paso a paso**

He ordenado en pasos lo que ya decidiste:

1. **Registrar una Empresa:** la persona llena los datos y elige la dirección. El sistema comprueba que esté libre y envía un correo; la persona lo confirma y entra como Dueño.
   - Si la dirección está ocupada, el sistema se lo dice y le pide otra *(esto lo supongo yo)*.
   - Si lo deja a medias, continúa donde iba.
2. **Cambiar la dirección (solo el Dueño):** escribe la nueva, el sistema comprueba que esté libre y él confirma. La anterior lleva a la nueva durante 90 días.
3. **Cambiar la versión (solo el Dueño):** elige la nueva, ve qué partes dejará de usar y confirma. Los datos de esas partes quedan solo para consulta.
4. **Descargar los datos (solo el Dueño):** pide la descarga, el sistema la prepara y le avisa por correo cuando está lista.
5. **Cerrar la cuenta y volver (solo el Dueño):** pide cerrarla, el sistema le explica qué pasará durante los 90 días y él confirma. En ese plazo puede recuperarla; después se borra todo, menos lo que la ley obligue a conservar.

**¿Corrijo algo de estos flujos, o los doy por confirmados?**

Después te preguntaré por lo que falta: qué pasa si el correo no llega, si hay que pedir la contraseña antes de los cambios delicados y qué hacer con las facturas que sigan sin pagar al cumplirse los 90 días.

### 👤 Cliente

> Confirmados.

### 🤖 SpecFounder

Flujos confirmados. Para cerrar esta sección falta decidir qué pasa cuando algo sale mal:

**1. ¿Qué pasa si el correo de confirmación no llega?**

Mi recomendación: la persona puede pedir que se lo reenvíen o corregir el correo si lo escribió mal. El enlace sirve 24 horas y se puede pedir otro. La dirección elegida se le aparta 7 días. Si vuelve más tarde, continúa donde iba, pero si alguien ya tomó esa dirección, elige otra.

**2. ¿Se pide otra vez la contraseña antes de los cambios delicados?**

Mi recomendación: sí, al cambiar la dirección, cambiar la versión, descargar todos los datos y cerrar la cuenta. Además, el Dueño recibe un correo cada vez que ocurre uno. Así, si alguien encuentra su sesión abierta, no puede hacerlo sin que él se entere.

**3. ¿Qué pasa con las facturas que sigan sin pagar al cumplirse los 90 días?**

Mi recomendación: el enlace de pago deja de funcionar y se borran con lo demás, salvo lo que la ley obligue a conservar. Para que no sea una sorpresa:
- Al cerrar la cuenta, el sistema le muestra al Dueño cuánto le deben y le ofrece descargar sus datos.
- Le avisa por correo 30 días y 7 días antes del borrado.

**4. ¿Cuánto tiempo queda disponible la descarga, y qué pasa si falla?**

Mi recomendación: 7 días, y solo la puede bajar el Dueño después de entrar con su cuenta. Si falla al prepararse, el sistema lo intenta de nuevo. Si sigue fallando, les avisa al Dueño y a ti, como administrador de Facturador.

Puedes responder «sí a todo» o decirme el número y qué cambiarías.

### 👤 Cliente

> Sí a todo.

### 🤖 SpecFounder

Anotado todo, y con eso quedan cerrados los flujos.

✅ Visión · ✅ Usuarios y casos de uso · ✅ Funcionalidades · ✅ Flujos · ⏳ Arquitectura · ⬜ Requisitos no funcionales

---

**Cómo se construye Empresas**

**Ya decidido para todo el proyecto, y aquí vale igual:**
- Se usa desde el navegador, también en el teléfono.
- Se construye con Laravel.
- Todos los datos van en una sola base, que impide que una Empresa vea los de otra.
- Los correos salen por un servicio externo, todavía por elegir.

**Lo que propongo yo para este módulo.** Es la parte más técnica, y conviene que la vea también tu programador:
1. **Empresas avisa y los demás módulos reaccionan.** Por ejemplo, cuando se registra una Empresa, el módulo de usuarios crea la cuenta del Dueño y el de notificaciones envía el correo. Así Empresas se puede construir primero, sin esperar a los otros.
2. **Cada módulo entrega sus propios datos.** Para la descarga, clientes entrega los clientes, facturas entrega las facturas, y así con todos. Lo que le deben a la Empresa al cerrar la cuenta se obtiene igual.
3. **Lo que tarda se hace por detrás.** El sistema prepara la descarga y borra los datos a los 90 días sin que nadie tenga que esperar con la pantalla abierta.

**¿Corrijo algo, o lo doy por confirmado?**

Después solo queda la última sección, con los requisitos de seguridad, tamaño y velocidad.

### 👤 Cliente

> De eso no entiendo mucho, confirmado.

### 🤖 SpecFounder

Confirmado. Como esa parte es técnica, queda anotado que la revise tu programador antes de empezar a construir. No frena nada de lo que sigue.

✅ Visión · ✅ Usuarios y casos de uso · ✅ Funcionalidades · ✅ Flujos · ✅ Arquitectura · ⏳ Requisitos no funcionales

---

**Seguridad, tamaño y velocidad**

**Ya decidido para todo el proyecto, y aquí vale igual:**
1. **Tamaño:** 200 Empresas y 300 personas trabajando a la vez el primer año.
2. **Velocidad:** las pantallas cargan en menos de 2 segundos.
3. **Datos separados:** ninguna Empresa puede ver los de otra, y se comprueba con pruebas antes de cada publicación.
4. **Copias y avisos:** hay una copia de seguridad diaria, y recibes un aviso inmediato si una Empresa no puede entrar.
5. **Registro de cambios:** nadie puede modificarlo.

**Lo que supongo yo:**

6. **Idioma:** solo español.
7. **Conexión:** hace falta internet para usarlo.

**¿Corrijo algo, o lo doy por confirmado?**

Después queda una última ronda de preguntas. La más importante es qué hacer con el registro de cambios cuando una Empresa se va: dijimos que se conserva 5 años, pero también que a los 90 días se borra todo.

### 👤 Cliente

> Confirmado.

### 🤖 SpecFounder

Confirmado. Esta es la última ronda de preguntas de Empresas:

**1. Cuando se borra una Empresa a los 90 días, ¿qué pasa con su registro de cambios y con las copias de seguridad?**

Mi recomendación: los 5 años valen mientras la Empresa siga en Facturador. Si se va, su registro se borra con lo demás, salvo lo que la ley obligue a conservar, que te lo confirma el contador. De las copias de seguridad desaparece como mucho 30 días después. Esto aclara una regla común, así que valdría para todos los módulos.

**2. ¿Qué nombres se pueden usar en la dirección?**

Mi recomendación: de 3 a 30 caracteres, con letras, números y guiones, sin espacios, tildes ni ñ. El sistema propone uno a partir del nombre de la Empresa: «Panadería Doña Ana» sería `panaderia-dona-ana`. Algunos quedan reservados para Facturador, como «admin», «soporte» o «pagos», para que nadie se haga pasar por ti.

**3. ¿Qué archivos se aceptan como logo?**

Mi recomendación: imágenes PNG o JPG de hasta 2 MB. El sistema ajusta el tamaño. Si el archivo no sirve, explica por qué y deja el logo que había.

**4. ¿Cuánto puede tardar en estar lista la descarga de todos los datos?**

Mi recomendación: menos de 1 hora en 95 de cada 100 casos. Solo se prepara una a la vez por Empresa, para que el sistema no se ponga lento para las demás.

Puedes responder «sí a todo» o decirme el número y qué cambiarías.

Con tus respuestas reviso el módulo completo en busca de contradicciones y te lo presento para tu aprobación final.

### 👤 Cliente

> Sí a todo.

### 🤖 SpecFounder

Las seis secciones de Empresas están completas. También quedó aclarado para todo el proyecto que, cuando se borra una Empresa, se borra su registro de cambios, salvo lo que la ley obligue a conservar.

Al revisar el módulo completo encontré tres huecos que conviene resolver antes de tu aprobación final:

**1. ¿Cuánto tiempo debe funcionar la dirección anterior cuando una Empresa la cambia?**

Habíamos dicho 90 días. El problema es que los enlaces de las facturas ya enviadas usan esa dirección: pasado ese plazo, un cliente con una factura antigua no podría abrirla ni pagarla. Además, otra Empresa podría quedarse con la dirección y recibir a esos clientes.

Mi recomendación: que la anterior lleve a la nueva mientras la Empresa exista. Y que una dirección ya usada nunca se le dé a otra Empresa, ni siquiera después de borrar la primera.

**2. Si alguien que ya usa Facturador registra otra Empresa, ¿qué se le pide?**

Una persona puede tener varias Empresas con una sola cuenta, pero el registro que definimos siempre pide correo y contraseña nuevos.

Mi recomendación: que entre con la cuenta que ya tiene y ponga solo los datos de la nueva Empresa, sin confirmar otra vez el correo.

**3. ¿Qué pasa si un vendedor o un cajero va a hacer la primera factura y faltan el NIT y los demás datos?**

Solo el Dueño y el Administrador pueden ponerlos.

Mi recomendación: que pueda dejar la factura guardada como borrador, pero no emitirla. El sistema avisa al Dueño y al Administrador de que faltan esos datos.

También ajusté una palabra: ahora decimos «cerrar la Empresa», no «cerrar la cuenta», porque la cuenta es de cada persona y puede servirle para varias Empresas.

Puedes responder «sí a todo» o decirme el número y qué cambiarías. Después te presento el módulo completo para tu aprobación final.

### 👤 Cliente

> Sí a todo, muy bien visto lo de los enlaces.

### 🤖 SpecFounder

Los tres cambios están hechos. El de la dirección anterior vale para todo el proyecto. El módulo pasó las comprobaciones automáticas y en mi revisión no queda ninguna contradicción por resolver.

---

**Módulo Empresas: revisión final**

**Para qué sirve:** registra cada Empresa con su versión y le da su propia dirección, con su logo y sus colores.

**Quién hace qué**
- **Dueño:** todo. Solo él cambia la dirección y la versión, descarga todos los datos y cierra la Empresa. Para esas cuatro cosas se le pide la contraseña y recibe un correo.
- **Administrador:** cambia los datos, el logo y los colores.
- **Contador:** solo ve.

**Cómo funciona**
- **Registro:** toma menos de 3 minutos y se puede continuar si se interrumpe. Quien ya tiene cuenta la usa para registrar otra Empresa.
- **Primera factura:** sin el NIT o la cédula, la dirección física, la ciudad y el teléfono, se guarda como borrador, pero no se emite.
- **Dirección:** se puede cambiar. La anterior sigue funcionando mientras la Empresa exista y nunca se le da a otra.
- **Versión:** al cambiarla no se pierde nada. Lo que la nueva no trae queda para consulta.
- **Descarga:** tablas de Excel y facturas en PDF, casi siempre en menos de 1 hora. Queda disponible 7 días.
- **Cierre:** hay 90 días para volver, y en ese plazo los clientes siguen viendo y pagando sus facturas. Después se borra todo, salvo lo que exija la ley.

**Qué va primero:** registro, dirección, datos y versión son imprescindibles para lanzar. El logo, los colores, la descarga y el cierre pueden llegar un poco después.

**Pendiente con otras personas (no impide aprobar):**
- **Contador:** qué datos obliga la ley a conservar.
- **Programador:** revisar cómo se comunica este módulo con los demás.

El detalle completo está en `.specfounder/modulos/empresas/SPEC.draft.md`.

**¿Apruebas el módulo Empresas así, o cambio algo?**

### 👤 Cliente

> Aprobado. Y hazme los documentos y la página esa para verlo todo, que se la quiero enseñar a mi socio.

### 🤖 SpecFounder

Empresas queda aprobado y cerrado: es el primero de los 24 módulos. Los documentos y la página ya están listos.

**La página para tu socio**
`docs/especificacion.html`

Se abre con doble clic en el navegador y no necesita internet. También puedes enviarle el archivo tal cual. Trae:
- la idea del producto, las cuatro versiones, los planes y los perfiles;
- un mapa de cómo se relacionan los 24 módulos;
- el detalle completo de Empresas, las reglas comunes y el glosario.

**Antes de enseñársela:**
- **Contiene todo lo que hemos definido**, también los límites de los planes y lo que falta por confirmar. Compártela solo con gente de confianza.
- **Solo Empresas está completo.** Los otros 23 aparecen como «pendiente», con un resumen de una frase.
- **Los límites de los planes son cifras de partida**, y los precios aún no están definidos.

**Los documentos**, pensados sobre todo para tu programador:
- **Lo común a todo el proyecto:** `docs/spec/PROGRAMA.md`
- **Empresas en detalle:** `docs/spec/empresas/SPEC.md`
- **Lo que Empresas ofrece a los demás módulos:** `docs/spec/empresas/CONTRATO.md`
- **Glosario:** `CONTEXT.md`
- **Decisión sobre la base de datos:** `docs/adr/0001-datos-en-una-sola-base.md`

Si tu socio propone cambios, dímelos y corrijo los documentos y la página. No los edites a mano, porque la página se vuelve a generar a partir de lo que tengo guardado.

**Para seguir:** abre una sesión nueva y escribe `/retomar`. Te recomiendo continuar con **Registro de cambios**, el que guarda quién hizo qué y cuándo, porque otros 20 módulos dependen de él. Todo está guardado y no tendrás que repetir nada.

<a id="sesion-5"></a>

## Sesión 5. Clientes, completo

**Por dentro:** Un sub-agente independiente (`sf-verifier`) revisó el módulo antes de la aprobación y encontró 10 problemas, 4 de ellos graves.

### 👤 Cliente

> /retomar. Quiero hacer el módulo Clientes

### 🤖 SpecFounder

🔄 **Sesión recuperada: Facturador**

- **Avance:** lo común a todo el sistema está decidido y Empresas está terminado. Quedan 23 de los 24 módulos, contando Clientes.
- **Última decisión:** aprobaste el módulo Empresas.
- **Pendiente, sin frenar Clientes:** la base de datos (la confirma tu programador), las dudas para el contador y los precios de los planes.

**Empezamos con Clientes.** El orden que te recomendaba era Registro de cambios, después Usuarios y permisos, y luego Clientes, porque Clientes se apoya en esos dos. Se puede adelantar, porque ya decidimos qué perfiles hay y qué hace cada uno. A cambio, quizá haya que retocar algún detalle de Clientes cuando definamos esos módulos. Si prefieres el otro orden, dímelo y cambiamos.

##### Lo que ya está decidido

- Un **Cliente** es la persona o el negocio que le compra a una Empresa.
- Clientes está en las cuatro versiones y es imprescindible para la primera entrega.
- Cada Empresa ve solo sus propios Clientes.
- El Cliente no necesita cuenta: ve y paga su factura con un enlace privado que le llega por correo o WhatsApp.
- Cargar de una vez una lista de Clientes que ya tengas va en otro módulo, Importación.

Si no corriges nada, lo doy por confirmado.

##### Primeras preguntas

**1. Cuando alguien de tu equipo abre un Cliente, ¿qué debe ver?** ¿Solo sus datos (nombre, teléfono, correo…) o también sus facturas y lo que debe?

**Mi recomendación:** también sus facturas y lo que debe, solo para consultar. Así se responde «¿cuánto me debe Juan?» en un solo lugar.

**2. ¿Se puede vender a alguien que no quiere dar sus datos?** Por ejemplo, quien entra a la tienda, paga y se va.

**Mi recomendación:** sí, con un Cliente que ya viene creado, llamado «Consumidor final». Así la venta no se detiene. El contador tendría que confirmar en qué casos se puede usar.

**3. ¿Cómo sabremos que este módulo funciona bien?**

**Mi recomendación:** con estas tres medidas:
- Crear un Cliente nuevo mientras haces una factura, sin salir de ella, toma menos de 30 segundos.
- Encontrar un Cliente entre 5.000 toma menos de 5 segundos.
- En una misma Empresa nunca hay dos Clientes con el mismo NIT o cédula.

**4. ¿Qué dejamos fuera de la primera versión?**

**Mi recomendación:** el seguimiento de ventas (llamadas, visitas, posibles compradores), los puntos o premios por comprar y el envío de promociones a muchos Clientes a la vez.

Puedes contestar corto, por ejemplo: «1 sí, 2 sí, 3 de acuerdo, 4 quita los puntos».

### 👤 Cliente

> 1 sí. 2 sí, consumidor final. 3 de acuerdo. 4 de acuerdo, todo eso fuera.
> Ah, y dos cosas: que borrar un cliente solo lo pueda hacer el dueño, el administrador no, que ya me pasó una vez. Y si un cliente me pide que borre sus datos, que se borren en todas partes, cada parte del sistema que tenga algo de él lo tiene que quitar, menos lo que haya que guardar por ley.

### 🤖 SpecFounder

Guardado. Ya está claro para qué sirve Clientes, cómo mediremos que funciona y qué queda fuera.

**Consumidor final** queda en el glosario como el Cliente que representa a cualquier persona que compra sin dar sus datos.

Tus dos peticiones cambian reglas que valen para todo el sistema, así que las cerramos antes de seguir. Todavía no he cambiado esas reglas. De lo ya hecho no hay que rehacer nada: Empresas, el único módulo terminado, no se ve afectado. Los demás módulos que guarden datos de Clientes nacerán con la regla nueva.

**1. Borrar un Cliente, solo el Dueño.** Esto choca con lo que habíamos escrito: que el Administrador puede hacer «todo, menos el plan». ¿Lo corrijo?

**Mi recomendación:** sí. El Administrador podría hacer todo, menos:
- cambiar el plan;
- borrar Clientes;
- lo que en Empresas ya dejaste solo para el Dueño: cambiar la versión o la dirección, descargar todos los datos y cerrar o recuperar la Empresa.

A cambio, podría **archivar** un Cliente: deja de aparecer al facturar, no se pierde nada y se puede recuperar.

**2. Si un Cliente pide que borren sus datos, se borran en todas partes.** ¿Lo añado como regla común, obligatoria para todos los módulos?

**Mi recomendación:** sí, con estos detalles:
- **Se queda** lo que la ley obligue a guardar, como las facturas emitidas, las notas de crédito y los cobros. El contador tiene que confirmar qué exactamente y por cuánto tiempo.
- **El registro de cambios** es el historial de quién hizo qué, y habíamos dicho que nadie puede modificarlo. Haría falta una única excepción: se quitan de ahí los datos del Cliente, pero queda anotado quién lo borró y cuándo.
- **En las copias de seguridad** sus datos desaparecen como mucho 30 días después, el mismo plazo que ya decidimos para una Empresa borrada.

**3. ¿Y si ese Cliente todavía te debe dinero?**

**Mi recomendación:** no se puede borrar hasta que su deuda quede en cero. El sistema te dice cuánto debe y, mientras tanto, puedes archivarlo.

Si estás de acuerdo con todo, responde «sí a las tres». Después vemos quién de tu equipo puede crear Clientes y cambiar sus datos.

### 👤 Cliente

> Sí a las tres.

### 🤖 SpecFounder

Hecho. Las reglas comunes ya están corregidas y valen para todos los módulos:

- **Borrar un Cliente:** solo el Dueño. El Administrador puede archivarlo y recuperarlo.
- **Sus datos se quitan de todas partes,** menos lo que haya que guardar por ley. Queda anotado quién lo borró y cuándo.
- **Si debe dinero,** no se puede borrar hasta que su deuda quede en cero.

Queda pendiente que el contador confirme qué datos hay que guardar y por cuánto tiempo. No nos frena.

##### Quién usa Clientes: lo que ya está decidido

- **Dueño:** todo, y es el único que borra.
- **Administrador:** todo, menos borrar.
- **Contador:** ve todo, no cambia nada.
- **Mesero:** no entra a Clientes. Solo trabaja con mesas y pedidos.
- **El propio Cliente:** no tiene cuenta. Ve y paga su factura con su enlace privado.
- **Soporte de Facturador:** solo entra a los datos de una Empresa si escribe el motivo, y queda registrado.

Si no corriges nada, lo doy por confirmado.

##### Lo que falta decidir

**1. ¿El Vendedor y el Cajero pueden crear Clientes y corregir sus datos?** Por ejemplo, un teléfono que cambió.

**Mi recomendación:** sí, los dos, porque son quienes atienden y hacen las facturas. No podrían archivar ni borrar.

**2. ¿El Vendedor ve todos los Clientes de la Empresa o solo los que él atiende?**

**Mi recomendación:** todos. Así nadie crea dos veces al mismo Cliente, y cualquiera puede atenderlo si el otro no está.

**3. ¿El Vendedor y el Cajero ven cuánto debe un Cliente?**

**Mi recomendación:** sí. El Cajero lo necesita para cobrar, y el Vendedor para saber si conviene seguir vendiéndole fiado.

Si estás de acuerdo, responde «sí a todo». Después vemos qué datos se guardan de cada Cliente y qué se puede hacer con ellos.

### 👤 Cliente

> 1 sí, los dos. 2 todos. 3 el cajero sí; el vendedor mejor que vea solo si debe o no, sin la cifra.

### 🤖 SpecFounder

Guardado. Ya está claro quién usa Clientes y qué puede hacer cada uno.

El Vendedor verá solo si un Cliente debe o no, sin la cifra. Lo he puesto en las reglas comunes para que se cumpla en todo el sistema. Si alguien es Vendedor y también Cajero, sí verá la cifra, porque la necesita para cobrar.

##### Qué se podrá hacer en Clientes: lo que ya está decidido

- Crear un Cliente sin salir de la factura.
- Encontrarlo rápido, aunque haya miles.
- No repetir un NIT o una cédula en la misma Empresa.
- Abrir su ficha y ver sus datos, sus facturas y su deuda, según el perfil de quien mira.
- Vender a «Consumidor final», que ya viene creado.
- Archivar un Cliente y recuperarlo.
- Borrarlo, solo el Dueño y si no debe nada.

Si no corriges nada, lo doy por confirmado.

##### Lo que falta decidir

**1. ¿Qué ve el Vendedor de las facturas de un Cliente?** Si ve cuáles están sin pagar, puede sumar y saber cuánto debe.

**Mi recomendación:** que vea las facturas y su valor, pero no cuáles están pagadas ni cuánto falta. Arriba le saldría solo «Debe» o «Al día».

**2. ¿Qué datos se guardan de cada Cliente?**

**Mi recomendación:**
- **Obligatorio:** solo el nombre.
- **NIT o cédula:** se pide al hacerle una factura a su nombre. El contador tiene que confirmar si la factura electrónica exige algo más.
- **Opcionales:** teléfono, correo, dirección, ciudad y notas. Para enviarle la factura hará falta su correo o su WhatsApp.

**3. ¿Quieres poner a cada Cliente un límite de fiado y un plazo para pagar?** Por ejemplo, hasta $500.000 y 30 días.

**Mi recomendación:** sí, pero opcional, y que lo pongan solo el Dueño y el Administrador. Si el Cliente se pasa, el sistema avisa pero no impide la venta. Puede construirse después de lo imprescindible.

**4. Si alguien cambia los datos de un Cliente, ¿queda anotado quién lo hizo y qué había antes?** Hoy el registro de cambios cubre dinero, inventario, usuarios, permisos y configuración, pero no los Clientes.

**Mi recomendación:** sí, añadirlos. Si un teléfono o un NIT aparece cambiado, sabrás quién fue.

Si estás de acuerdo, responde «sí a todo», o dime el número que quieras cambiar.

### 👤 Cliente

> 1 sí. 2 sí, pero el teléfono obligatorio también, sin teléfono no me sirve. 3 sí pero que no avise nada más, que no deje vender si se pasa, salvo que el dueño lo autorice. 4 sí.
> Y una corrección de lo que ya estaba: lo de archivar, mejor que el cajero también pueda, el administrador no siempre está.

### 🤖 SpecFounder

Guardado, con tus cambios:

- **Archivar:** el Cajero también puede. Entiendo que también puede recuperar un Cliente archivado; si no es así, dímelo. Queda anotado quién lo hizo.
- **Datos obligatorios:** nombre y teléfono. La única excepción es «Consumidor final», que no lleva teléfono porque no es una persona concreta.
- **Fiado:** si el Cliente se pasa, no se le puede vender, salvo que el Dueño lo autorice.
- **Registro de cambios:** ahora también anota los cambios en los Clientes. Lo he corregido en las reglas comunes.

##### El bloqueo del fiado

**1. ¿Qué impide la venta exactamente?** Puede ser que la nueva venta supere el límite, por ejemplo $500.000, o que tenga una factura vencida, aunque deba poco.

**Mi recomendación:** cualquiera de las dos, pero solo si quiere comprar fiado. Si paga en el momento, siempre se le puede vender.

**2. ¿Cómo lo autoriza el Dueño si no está en el local?**

**Mi recomendación:**
- La factura queda guardada como borrador y al Dueño le llega un aviso.
- Desde su teléfono ve quién pide la autorización, para qué Cliente y por cuánto, y aprueba o rechaza.
- La autorización vale solo para esa venta y queda registrada.
- Si no contesta, el Cliente puede pagar en el momento o esperar.

**3. ¿Quién pone y cambia el límite y el plazo?** Habíamos dicho que el Dueño y el Administrador. Pero ahora solo autoriza el Dueño, y si el Administrador puede subir el límite, se salta esa autorización.

**Mi recomendación:** que los ponga y los cambie solo el Dueño.

##### Clientes repetidos

**4. ¿Qué pasa si alguien crea un Cliente con un teléfono que ya tiene otro?** El NIT y la cédula no se pueden repetir, pero no siempre se piden al crear el Cliente. Y dos personas de una misma familia o negocio pueden compartir teléfono.

**Mi recomendación:** que el sistema avise y enseñe el Cliente que ya existe, pero deje crear el nuevo si de verdad es otro.

Si estás de acuerdo, responde «sí a todo», o dime el número que quieras cambiar.

### 👤 Cliente

> Sí a todo.

### 🤖 SpecFounder

Guardado. El fiado queda así:

- No se puede vender fiado si la venta supera el límite del Cliente o si tiene una factura vencida. Si paga en el momento, se le vende siempre.
- Solo el Dueño pone el límite y el plazo, y solo él autoriza una venta que se pase. Lo he añadido a las reglas comunes.

**Fiado** entra en el glosario como la venta que el Cliente se lleva hoy y paga después. Usaremos esa palabra y no «crédito», para no confundirla con la nota de crédito, que sirve para corregir una factura.

Con estas tres preguntas terminamos lo que hace Clientes:

**1. ¿Qué pasa si se archiva un Cliente que todavía debe?**

**Mi recomendación:** que su deuda siga a la vista. Sale en la lista de quienes deben y puede pagar con normalidad. Solo deja de aparecer al hacer facturas, y para volver a venderle hay que recuperarlo.

**2. ¿Y si la misma persona quedó creada dos veces?** Por ejemplo, «Juan Pérez» y «Juan P.», cada uno con sus facturas.

**Mi recomendación:** que el Dueño o el Administrador puedan unir las dos fichas en una, con las facturas y la deuda de ambas. Las facturas ya emitidas no cambian.

**3. ¿Qué se construye primero?**

**Mi recomendación:**
- **Imprescindible:** crear, buscar, ver la ficha, archivar, borrar y «Consumidor final».
- **Después:** el límite y el plazo de fiado, con el bloqueo y tu autorización. Hasta entonces se podría vender fiado y ver quién debe, pero **el sistema no frenaría a nadie**. Si no quieres empezar sin ese freno, dímelo y lo paso a imprescindible.
- **Más adelante:** unir Clientes repetidos. Mientras tanto, ayuda el aviso de teléfono repetido.

Si estás de acuerdo, responde «sí a todo». Después repasamos paso a paso lo más importante, como crear un Cliente, autorizar un fiado y borrar un Cliente, y qué pasa cuando algo falla.

### 👤 Cliente

> 1 sí, 2 sí. 3: el freno del fiado sí lo quiero desde el principio, es por lo que más plata pierdo. Lo demás bien.

### 🤖 SpecFounder

Guardado: el freno del fiado es imprescindible desde el principio. Con eso queda completo lo que hace Clientes.

##### Los tres momentos más importantes, paso a paso

**Crear un Cliente desde la factura**
1. El Vendedor o el Cajero escribe el nombre y el teléfono.
2. Si el teléfono, el NIT o la cédula ya los tiene otro Cliente, el sistema lo enseña. El teléfono se puede repetir; el NIT y la cédula, no.
3. El Cliente queda creado y la factura sigue donde iba.

**Vender fiado**
1. Al emitir la factura, el sistema mira el límite y si hay facturas vencidas.
2. Si todo está bien, se emite. Si no, queda en borrador y al Dueño le llega el aviso.
3. Si aprueba, se puede emitir. Si rechaza o no contesta, el Cliente puede pagar en el momento.

**Borrar un Cliente**
1. Solo el Dueño puede hacerlo. Si el Cliente debe algo, el sistema dice cuánto y no lo borra.
2. Si no debe nada, se quitan sus datos de todas partes, menos lo que haya que guardar por ley.

Añado dos cosas que salen de lo que me contaste:
- **Una medida más de que funciona bien:** ninguna venta fiada se pasa del límite sin que quede registrada la autorización del Dueño.
- A «Consumidor final» no se le vende fiado, porque no sabrías a quién cobrarle.

Si no corriges nada, lo doy por confirmado.

##### Lo que falta decidir

**1. ¿Qué pasa con un Cliente al que nadie le ha puesto límite?** Dijimos que el límite era opcional, pero así un Cliente nuevo podría llevarse fiado lo que quisiera.

**Mi recomendación:** que el Dueño ponga un límite y un plazo generales, que valen para todos, y los cambie solo a quien quiera. Mientras no los ponga, cualquier venta fiada le pide autorización.

**2. ¿Quieres apuntar lo que tus Clientes ya te deben hoy, antes de usar Facturador?**

**Mi recomendación:** sí, como «deuda anterior» de cada Cliente. La apunta solo el Dueño y cuenta para el límite. Si no, el sistema creería que nadie te debe nada.

**3. ¿Cuánto tiempo vale una autorización del Dueño?**

**Mi recomendación:** hasta el final del día siguiente. Si cambia el valor de la venta, hay que pedirla otra vez.

**4. ¿Cómo evitamos que se borre un Cliente por error, como ya te pasó?**

**Mi recomendación:** que haya que escribir el nombre del Cliente para confirmar. El sistema avisa de que no se puede deshacer y de que también se borran sus borradores y cotizaciones, y al lado ofrece archivarlo.

Si estás de acuerdo, responde «sí a todo», o dime el número que quieras cambiar.

### 👤 Cliente

> Sí a todo, menos la 3: que valga solo ese día.

### 🤖 SpecFounder

Guardado. La autorización del Dueño vale solo ese día: si la venta no se hace, al día siguiente hay que pedirla otra vez. La factura sigue guardada como borrador.

También queda en el glosario **Deuda anterior**: lo que un Cliente ya le debía a la Empresa antes de que ella usara Facturador. El módulo Cobros podrá cobrarla como cualquier otra deuda.

Con esta ronda terminan las preguntas previstas de Clientes.

##### Lo que ya está decidido para todo el sistema

- Se usa desde el navegador, también en el teléfono.
- Se construye con Laravel, como ya decidiste con tu programador.
- Ninguna Empresa puede ver los Clientes de otra.
- Las pantallas cargan en menos de 2 segundos.
- Hay una copia de seguridad diaria.

Clientes no necesita nada distinto. Si no corriges nada, lo doy por confirmado.

##### Lo que falta decidir

**1. ¿Quién puede descargar la lista de Clientes en un archivo?** El Vendedor ve todos los Clientes, y con un archivo sería fácil llevarse la lista a otro negocio.

**Mi recomendación:** solo el Dueño, y que quede registrado cada vez que se descarga.

**2. ¿Quieres anotar que el Cliente aceptó que guardes sus datos?** En Colombia hay una ley de protección de datos personales que, en general, pide esa autorización.

**Mi recomendación:** sí, una casilla en la ficha que guarda la fecha. Si no está marcada, la ficha lo recuerda, pero no frena la venta. Un abogado o tu contador tiene que confirmar qué exige la ley exactamente.

**3. ¿Ponemos un máximo de Clientes por Empresa?**

**Mi recomendación:** no, en ningún plan. Los planes ya limitan usuarios y facturas. Lo prepararíamos para que siga siendo rápido con 5.000 Clientes en cada Empresa.

Si estás de acuerdo, responde «sí a todo». Después reviso el módulo completo en busca de contradicciones y te lo enseño para que le des el visto bueno.

### 👤 Cliente

> Sí a todo.

### 🤖 SpecFounder

Guardado. Ya están decididas todas las partes de Clientes, y encargué una revisión independiente a otro agente para buscar contradicciones. Encontró varias cosas. Las que eran de redacción ya las corregí. Quedan cuatro que tienes que decidir tú antes del visto bueno final.

**1. ¿Qué pasa si un Cliente no quiere dar su NIT o su cédula?** Dijimos que se pide al hacerle una factura a su nombre, pero no qué hacer si se niega.

**Mi recomendación:** se le puede vender como «Consumidor final», pagando en el momento. Para venderle fiado, el NIT o la cédula es obligatorio: si vas a cobrarle después, necesitas saber quién es.

**2. Vuelve un Cliente archivado y lo atiende un Vendedor. ¿Puede recuperarlo?** Hoy no podría: ni crearlo otra vez, porque su cédula ya existe, ni recuperarlo.

**Mi recomendación:** sí, solo en ese momento, y queda registrado. Archivar seguiría sin poder hacerlo.

**3. ¿Puede un Cliente tener límite de fiado, pero no plazo para pagar?** Sin plazo, sus facturas nunca vencen y ese freno no funciona.

**Mi recomendación:** no. El límite y el plazo se ponen siempre juntos. Si falta uno, cada venta fiada te pide autorización.

**4. ¿La deuda anterior lleva una fecha para pagarla?** Sin fecha, una deuda de hace dos años contaría para el límite, pero nunca frenaría por vencida.

**Mi recomendación:** sí. Pones la fecha al apuntarla y, si se pasa, ese Cliente no puede llevarse nada más fiado sin tu autorización.

##### Tres detalles más

Si no corriges nada, quedan así:

- **Cuando vende el propio Dueño:** si la venta se pasa del límite o del plazo, la confirma en el momento y queda registrado. No se manda un aviso a sí mismo.
- **Lo que ve el Vendedor:** nunca se le muestra cuánto debe un Cliente, pero a veces podrá deducirlo. Si solo hay una factura de $300.000 y pone «Debe», sabrá que debe como mucho eso. Para evitarlo habría que ocultarle también el valor de las facturas.
- **Al unir dos fichas repetidas:** si tienen distinto NIT, límite o plazo, solo el Dueño decide cuál se queda. Así nadie más puede cambiar un límite por ese camino.

Si estás de acuerdo, responde «sí a todo». Después te enseño el resumen completo de Clientes para que le des el visto bueno.

### 👤 Cliente

> Sí a todo, y los tres detalles bien así.

### 🤖 SpecFounder

Guardado. Ya no queda nada abierto en Clientes: lo que encontró la revisión independiente está resuelto. Este es el módulo completo para tu visto bueno.

##### Clientes: revisión final

**Para qué sirve:** reunir a quién le vende la Empresa y saber en un solo lugar cuánto te debe cada uno, sin frenar la venta cuando el Cliente es nuevo.

**Sabremos que funciona si:**
- Crear un Cliente desde la factura toma menos de 30 segundos.
- Encontrar uno entre 5.000 toma menos de 5 segundos.
- Nunca se repite un NIT o una cédula en la misma Empresa.
- Ninguna venta fiada se pasa del límite o del plazo sin una autorización registrada del Dueño.

**Quién puede hacer qué**

| | Crear y corregir | Archivar | Recuperar | Ver cuánto deben | Borrar |
|---|---|---|---|---|---|
| **Dueño** | Sí | Sí | Sí | Sí | Sí |
| **Administrador** | Sí | Sí | Sí | Sí | No |
| **Cajero** | Sí | Sí | Sí | Sí | No |
| **Vendedor** | Sí | No | Solo al atenderlo | Solo si debe o no | No |
| **Contador** | No | No | No | Sí | No |

El Mesero no entra a Clientes. Solo el Dueño pone los límites y plazos, autoriza las ventas que se pasan, apunta la deuda anterior y descarga la lista.

**Datos del Cliente**
- El nombre y el teléfono son obligatorios. El NIT o la cédula, solo para facturar a su nombre o venderle fiado.
- Quien no quiera dar su NIT o su cédula compra como «Consumidor final» y paga en el momento.
- La ficha anota si aceptó que guardes sus datos.

**Fiado**
- Hay un límite y un plazo generales, y puedes poner otros a quien quieras.
- La venta se frena si pasa el límite, si hay algo vencido o si falta el límite o el plazo.
- El Dueño la autoriza desde su teléfono, solo para esa venta y ese día.
- La deuda anterior cuenta para el límite y tiene fecha de pago.

**Archivar y borrar**
- Un Cliente archivado no sale al facturar, pero su deuda sigue a la vista.
- Solo se borra si no debe nada, escribiendo su nombre. No se puede deshacer.
- Sus datos se quitan de todas partes, menos lo que obligue la ley.

**Para más adelante:** unir Clientes repetidos.

**Fuera de la primera versión:** seguimiento de ventas, puntos y promociones masivas.

**Por confirmar, sin frenar el cierre**
- **Con el contador:** cuándo se puede usar «Consumidor final», qué datos pide la factura electrónica y qué hay que guardar de un Cliente borrado.
- **Con un abogado o el contador:** qué exige la ley de protección de datos.
- **Al definir Usuarios y permisos y Registro de cambios:** si hay que retocar algún detalle de Clientes.

**¿Apruebas Clientes tal como está?** Responde «aprobado», o dime qué cambiarías. Con tu aprobación, preparo los documentos finales del módulo.

### 👤 Cliente

> Aprobado.

### 🤖 SpecFounder

**Clientes está terminado y aprobado.** Con Empresas, ya van 2 de los 24 módulos.

##### Qué te dejo preparado

- **Para ti o tu socio:** una página con todo lo decidido hasta hoy. Ábrela con doble clic; no necesita internet:
  `docs/especificacion.html`
  Contiene el proyecto entero, así que piénsalo antes de enviarla fuera de tu equipo.
- **Para tu programador:** todo está en la carpeta `docs`, junto con el archivo `CONTEXT.md` (el glosario). Lo de Clientes está en `docs/spec/clientes`. Dile que esos documentos son la referencia y que, si algo que va a construir los contradice, te avise antes.

##### Qué queda por confirmar

- **Con el contador:** cuándo se puede usar «Consumidor final», qué datos pide la factura electrónica y qué hay que guardar de un Cliente borrado.
- **Con un abogado o el contador:** qué exige la ley de protección de datos.

##### Siguiente paso

El módulo que toca es **Registro de cambios**: guarda quién hizo qué y cuándo, y 20 módulos se apoyan en él. Después conviene hacer **Usuarios y permisos**. Al cerrar esos dos, comprobaremos que encajan con lo decidido en Clientes.

Para continuar, **abre una sesión nueva** y escribe:

`/retomar. Quiero hacer el módulo Registro de cambios`

Todo está guardado y no te repetiré ninguna pregunta.

<a id="sesion-6"></a>

## Sesión 6. Usuarios y permisos, completo

**Por dentro:** Dos revisiones con sub-agente y, como cambiaron reglas comunes, `programa.py cambio` marcó Empresas y Clientes, que se repasaron con un sub-agente cada uno.

**Nota de la prueba:** En una sola sesión llegó a 218.000 tokens. De ahí salió el control de contexto que se usa en las sesiones siguientes.

### 👤 Cliente

> /retomar quiero seguir con usuarios y permisos

### 🤖 SpecFounder

🔄 **Sesión recuperada — "Facturador"** (software · SDD genérico · proyecto nuevo, por módulos)

**Avance:** lo común está cerrado y hay 2 de 24 módulos terminados: Empresas y Clientes.

**Glosario:** 9 términos · **Decisiones de arquitectura:** 1

**Última decisión:** Clientes quedó aprobado y guardado.

**Pendiente, no impide seguir:** confirmar la base de datos con tu programador, varias dudas para el contador o el abogado, y los precios de los planes.

El siguiente recomendado era Registro de cambios, pero podemos hacer antes Usuarios y permisos. Cuando cerremos Registro de cambios, comprobaré que los dos encajan.

▶️ **Empezamos Usuarios y permisos: sección 1 de 6, Visión**

---

**Lo que ya está decidido sobre usuarios y permisos**

- **Qué es:** la parte donde cada Empresa decide quién entra y qué puede hacer cada persona según su perfil. *(resumen del módulo y tabla de perfiles)*
- **Quién la usa sobre todo:** el Dueño. El Administrador también, menos en lo que es solo del Dueño. *(tabla de perfiles)*
- **Una persona, varias Empresas:** cada persona tiene una sola cuenta, con su acceso y sus perfiles en cada Empresa. *(regla «una persona, varias Empresas», T-1)*
- **Queda registrado:** todo cambio de usuarios o permisos guarda quién lo hizo y cuándo. *(regla «registro de cambios», T-12, y criterio CP-3)*
- **No entra al empezar:** que una Empresa cree perfiles a su medida. *(tabla de perfiles)*

Si no corriges nada, lo doy por confirmado.

---

**Lo que me falta saber**

**1. ¿Cómo sabremos que esta parte funciona bien?**

Mi recomendación: tres medidas.
- Una persona nueva entra a trabajar en menos de 3 minutos desde que abre su invitación, sin ayuda.
- Nadie consigue ver ni hacer algo que su perfil no permite, tampoco con un enlace que le pasen. Se prueba antes de cada publicación.
- Cuando le quitas el acceso a alguien, deja de poder usar el sistema en menos de 1 minuto, aunque lo tenga abierto.

**2. ¿Qué dejamos fuera de la primera versión?**

Mi recomendación: control de horarios o asistencia del personal, permisos distintos según el local, y entrar con Google o Facebook.

**3. ¿Cómo llamamos a quien trabaja en el sistema?** Hasta ahora hemos dicho «usuario», «persona» y «cuenta».

Mi recomendación: **Usuario** es la persona que tiene acceso a una Empresa, y es lo que cuenta para el tope del plan. **Cuenta** es con lo que esa persona entra, la misma en todas sus Empresas. Ejemplo: un contador que lleva tres tiendas tiene una Cuenta y es Usuario de las tres.

### 👤 Cliente

> Lo de arriba está bien. 1: sí, esas tres. 2: horarios y permisos por local fuera, pero entrar con Google sí lo quiero, mi gente siempre olvida las contraseñas. 3: vale, me parece bien lo de usuario y cuenta.

### 🤖 SpecFounder

Guardado, y con esto cierro la sección 1, Visión. Como pediste, entrar con Google queda para la primera versión y ya lo he apuntado en lo común; Facebook queda fuera. Más adelante vemos qué pasa cuando alguien olvida la contraseña y no usa Google.

**Sección 2 de 6: Usuarios y casos de uso**

**Lo que ya está decidido sobre los perfiles**

| Perfil | Qué puede |
|---|---|
| **Dueño** | Todo |
| **Administrador** | Todo, menos lo que es solo del Dueño: el plan, la versión, la dirección, descargar todos los datos, cerrar o recuperar la Empresa, y varias cosas de los Clientes (borrarlos, descargar la lista, su deuda anterior y el fiado) |
| **Vendedor** | Cotizaciones, facturas y Clientes. Ve si un Cliente debe, pero no cuánto |
| **Cajero** | Cobros y caja, factura al cobrar, y Clientes. Ve cuánto deben |
| **Contador** | Ve todo, no cambia nada |
| **Mesero** | Mesas y pedidos, y pide la cuenta. No cobra ni factura |

- Una persona puede tener varios perfiles en la misma Empresa.
- El Administrador de Facturador, que eres tú o tu equipo, no pertenece a ninguna Empresa. Solo entra a los datos de una si escribe el motivo, y queda registrado. *(regla «acceso de soporte», T-2)*

*(Todo sale de la tabla de perfiles de lo común.)* Si no corriges nada, lo doy por confirmado.

---

**Lo que me falta saber**

**1. ¿Puede haber más de un Dueño en una Empresa?** Por ejemplo, dos socios.

Mi recomendación: sí. Solo un Dueño puede nombrar a otro, y siempre tiene que quedar al menos uno: al último no se le puede quitar el acceso ni el perfil.

**2. ¿A quién puede dar y quitar permisos el Administrador?** Sin un límite, podría nombrarse Dueño a sí mismo.

Mi recomendación: maneja a Vendedores, Cajeros, Contadores y Meseros. Nombrar o quitar Administradores y Dueños es solo del Dueño. Y ningún Administrador cambia sus propios perfiles.

**3. Si alguien tiene dos perfiles, ¿qué manda cuando se contradicen?** Un Vendedor no ve cuánto debe un Cliente, pero un Cajero sí.

Mi recomendación: los permisos se suman. Quien es Vendedor y Cajero ve la deuda; quien es Contador y Cajero puede cobrar.

**4. ¿Quién puede ver la lista de Usuarios de la Empresa y sus perfiles?**

Mi recomendación: Dueño, Administrador y Contador. Los demás solo ven sus propios datos.

### 👤 Cliente

> 1. Sí, tengo un socio. 2. No, mi administradora tiene que poder nombrar a otro administrador si yo estoy de viaje. Lo de Dueño sí, solo yo. 3. Que se sumen. 4. Bien. Ah, y el contador lo lleva una oficina externa, a veces entra uno y a veces otro con la misma clave, ¿eso se puede?

### 🤖 SpecFounder

**Lo de la clave compartida: mejor no.** Si entran varios con la misma, el sistema no puede decir quién hizo qué, y eso es justo lo que pediste que siempre se sepa. Además, si alguien deja la oficina, seguiría pudiendo entrar. Lo correcto es que cada persona de la oficina tenga su propia Cuenta con perfil de Contador. Para que no te cueste sitio en el plan, mira la pregunta 3.

**Lo que he guardado:**
- Puede haber varios Dueños, y siempre queda al menos uno.
- Tu administradora puede nombrar a otro Administrador, pero no a un Dueño.
- Los permisos de varios perfiles se suman.
- La lista de Usuarios la ven Dueño, Administrador y Contador.

El límite sobre nombrar Dueños y la suma de permisos valen para todo el sistema, así que los he añadido a lo común. No cambian nada de Empresas ni de Clientes.

---

**Sección 2 de 6: Usuarios y casos de uso, segunda ronda**

**1. ¿Tu socio, como Dueño, puede nombrar a otro Dueño?** Aceptaste que haya varios Dueños, y también dijiste «solo yo».

Mi recomendación: sí, todos los Dueños pueden lo mismo. Para que ninguno se lleve una sorpresa, cuando uno nombre o quite a otro, se avisa a todos al momento. Si prefieres mandar solo tú, habría que distinguir un Dueño principal.

**2. Tu administradora puede nombrar a otro Administrador. ¿También puede quitarlo?**

Mi recomendación: no, eso solo lo hace un Dueño. Así, un Administrador recién nombrado no puede dejar fuera a tu administradora mientras viajas. Además, cada vez que se nombre uno, recibes un aviso.

**3. ¿Los Contadores gastan sitio del plan?** Si la oficina son tres personas, en el plan Básico ocuparían 3 de los 5 Usuarios. Eso empuja a compartir la clave.

Mi recomendación: que no gasten, hasta 3 por Empresa y también en el plan Gratis, porque solo miran. Si uno tiene además otro perfil, sí cuenta. Esto cambia los límites de los planes, así que lo decides tú.

**4. Si el único Dueño de una Empresa pierde el acceso a su correo y no puede entrar, ¿quién lo ayuda?**

Mi recomendación: el Administrador de Facturador. Comprueba con documentos que es él, le cambia el correo y escribe el motivo. Queda registrado y se avisa al correo anterior y a los Administradores de la Empresa, por si alguien se hace pasar por él.

### 👤 Cliente

> Lo de la clave, entendido, cada uno la suya. 1. Me refería a que lo hace el dueño, no la administradora. Mi socio y yo iguales, con el aviso. 2. De acuerdo. 3. No sé... tres gratis me parece mucho, que sea uno gratis y los demás que cuenten. 4. Sí.

### 🤖 SpecFounder

Guardado, y con esto cierro la sección 2. En todos los planes, también en el Gratis, un Contador por Empresa no gasta sitio y los demás sí. Si ese Contador tiene además otro perfil, también cuenta. He puesto en lo común esto, lo de los Dueños iguales y la ayuda al Dueño que se queda sin entrar, porque valen para todo el sistema.

**Sección 3 de 6: Funcionalidades**

**Lo que ya está decidido sobre lo que hace esta parte**

- **Entrar:** con correo y contraseña, o con Google. Una sola Cuenta sirve para todas tus Empresas. *(regla «una persona, varias Empresas», T-1, y lo que pediste antes)*
- **Quitar el acceso:** la persona queda fuera en menos de 1 minuto. *(sección 1)*
- **Tope del plan:** al llegar al máximo de Usuarios no se puede añadir otro. *(regla «límites del plan», T-6)*
- **Si se baja de plan o no se paga y sobran Usuarios:** el Dueño elige quiénes siguen entrando. *(regla «impago o bajada de plan», T-7)*
- **Empresa cerrada:** su equipo no entra durante los 90 días en que se puede recuperar. *(módulo Empresas)*
- **Registro:** cada cambio de Usuarios y perfiles queda guardado; el Administrador no ve los que hizo un Dueño. *(regla «registro de cambios», T-12)*

Si no corriges nada, lo doy por confirmado.

---

**Lo que me falta saber**

**1. ¿Qué partes tiene y cuáles son imprescindibles para empezar?**

Mi recomendación:
- **Imprescindible:** entrar y recuperar el acceso; invitar Usuarios; dar y quitar perfiles y accesos.
- **Importante, puede venir después:** ver en qué aparatos tienes la sesión abierta y cerrarla desde lejos, por ejemplo si pierdes el teléfono.

**2. ¿Cómo entra una persona nueva?**

Mi recomendación: escribes su correo y eliges sus perfiles. Le llega una invitación por correo, y también puedes copiar el enlace y mandárselo por WhatsApp. Vale 7 días y solo sirve para quien entre con ese correo, así que da igual si alguien la reenvía. Esto exige que todos tengan correo, también los Meseros.

**3. ¿Una invitación sin aceptar ocupa sitio en el plan?**

Mi recomendación: sí, para que no se acepten más de las que caben. Si la cancelas o caduca, el sitio queda libre. Invitar dos veces al mismo correo no crea dos invitaciones: se renueva la primera.

**4. Cuando quitas a alguien, ¿qué pasa con lo que hizo?**

Mi recomendación: todo se queda en la Empresa con su nombre, también sus facturas y borradores. Su Cuenta no se borra, porque es suya y puede trabajar en otras Empresas. Si vuelve, se le invita de nuevo y se eligen otra vez sus perfiles.

### 👤 Cliente

> 1. Bien, pero lo del teléfono perdido lo quiero desde el principio, a mí ya me robaron uno. 2. Los meseros no tienen correo o no lo miran, y cambian cada mes. Usan todos la misma tablet del local. ¿No pueden entrar con un número o algo así? 3. Sí. 4. Perfecto.

### 🤖 SpecFounder

Guardado. Cerrar la sesión de un teléfono perdido entra desde el principio. La invitación por correo queda para los demás perfiles, y para los Meseros sí se puede usar un número. Te propongo cómo.

**Sección 3 de 6: Funcionalidades, segunda ronda**

**1. ¿Cómo entran los Meseros?**

Mi recomendación:
- Tú o tu administradora autorizáis la tablet del local, una sola vez.
- Creáis a cada Mesero con su nombre, sin correo.
- En la tablet, cada uno toca su nombre y pone su número secreto de 4 cifras. Así se sabe quién tomó cada pedido.
- Ese número solo sirve en la tablet autorizada, no desde la calle ni desde otro teléfono.
- Cada Mesero ocupa un sitio del plan, y al quitarlo queda libre al momento para el siguiente.

Esto cambia una regla común, la de que cada persona tiene una Cuenta: quien entra solo con número no tendría Cuenta y trabajaría solo en esa Empresa. Si te parece bien, la corrijo.

**2. ¿Quién más puede entrar con número?** Nos dijiste que en restaurantes pequeños el Mesero también cobra.

Mi recomendación: Meseros y Cajeros. Los demás perfiles ven o cambian cosas más delicadas y entran con correo.

**3. ¿Y si alguien olvida su número, prueba el de otro o deja la tablet abierta?**

Mi recomendación:
- Al crear al Mesero se le da un número provisional, que cambia la primera vez que entra. Nadie más puede ver el nuevo.
- Si lo olvida, un Dueño o un Administrador le da otro provisional.
- Tras 5 intentos fallidos, ese nombre queda bloqueado 15 minutos.
- Tras 1 minuto sin usarse, la tablet vuelve a la lista de nombres. El pedido a medias no se pierde.

**4. Si te roban el teléfono o la tablet, ¿qué se puede hacer?**

Mi recomendación:
- Cualquiera con Cuenta entra desde otro aparato, ve dónde tiene la sesión abierta y la cierra.
- Un Dueño o un Administrador puede desautorizar la tablet y dejar sin sesión en la Empresa a los Usuarios que maneja. A un Dueño solo lo puede sacar otro Dueño.
- Para lo más delicado, como cambiar el correo o la contraseña, nombrar Dueños o cerrar la Empresa, se vuelve a pedir la contraseña o Google, aunque la sesión esté abierta.

### 👤 Cliente

> 1. Sí, así, corrígela. 2. Bien, meseros y cajeros. 3. Bien, pero un minuto es muy poco, los sábados eso sería un infierno. Que cada negocio ponga el tiempo que quiera. 4. Sí a todo.

### 🤖 SpecFounder

Guardado. He corregido la regla común: un Mesero o un Cajero puede entrar sin Cuenta, con su número y solo en un aparato autorizado. También he puesto dos nombres en el glosario: **Número secreto**, las 4 cifras, y **Aparato autorizado**, la tablet, el teléfono o el ordenador del local donde ese número sirve.

**Sección 3 de 6: Funcionalidades, tercera ronda**

**1. El tiempo sin usarse lo pone cada Empresa. ¿Con qué límites?**

Mi recomendación: 5 minutos si nadie lo cambia. Un Dueño o un Administrador puede elegir entre 1 y 30 minutos, pero no quitarlo del todo, porque entonces un pedido podría quedar a nombre de otro. Además, un botón «Cambiar de persona» para pasar al siguiente en un toque.

**2. ¿Qué hace quien tiene Cuenta y olvida la contraseña?**

Mi recomendación: pide un enlace a su correo, que vale 1 hora y una sola vez. Al poner la contraseña nueva se cierran sus demás sesiones. Si usa Google con ese mismo correo, entra en la misma Cuenta y no necesita contraseña.

**3. Si un Mesero que entra con número pasa a ser Vendedor, ¿qué pasa?**

Mi recomendación: necesita correo. Se le invita, y al aceptar sigue siendo el mismo Usuario, con todo lo que hizo antes a su nombre. Hasta que acepte, sigue como Mesero.

**4. Si se baja de plan y sobran Usuarios, ¿qué pasa mientras el Dueño no elige?** En el plan Gratis cabe uno, y tú tienes un socio.

Mi recomendación: siguen entrando los más antiguos hasta llenar el tope, primero los Dueños. Los demás quedan en pausa: no entran, pero no se borra nada. Cualquier Dueño puede entrar un momento solo para elegir quién sigue o subir de plan. Al subir de plan, vuelven solos los que quepan.

### 👤 Cliente

> 1. Bien. 2. Sí. 3. Sí. 4. Lo que tú digas. ¿Falta mucho? Tengo que abrir el local en un rato.

### 🤖 SpecFounder

Falta poco: este mensaje, otro corto con lo técnico, que casi todo está ya decidido, y tu revisión final. Todo queda guardado, así que puedes irte cuando quieras y seguir luego con `/retomar`.

He cerrado la sección 3. Lo de quién sigue entrando cuando sobran Usuarios lo he puesto también en lo común.

**Sección 4 de 6: Paso a paso**

**Lo que ya está decidido: los cinco recorridos más importantes**

- **Invitar a alguien:** pones su correo y perfiles → recibe el enlace → entra con ese correo → ya trabaja.
- **Entrar con número:** toca su nombre en el aparato autorizado → pone sus 4 cifras → trabaja → «Cambiar de persona».
- **Quitar el acceso:** eliges al Usuario → confirmas → en menos de 1 minuto está fuera, y su sitio queda libre.
- **Teléfono robado:** entras desde otro aparato → ves tus sesiones → cierras la del teléfono.
- **Contraseña olvidada:** pides el enlace → pones una nueva → se cierran las demás sesiones.

*(Sale de lo que decidiste en las secciones 1 a 3.)* Si no corriges nada, lo doy por confirmado.

---

**Lo que me falta saber**

**1. ¿Qué pasa cuando algo falla?**

Mi recomendación:
- **No cabe nadie más en el plan:** se dice al invitar, con la opción de subir de plan o quitar a alguien.
- **La invitación caducó o es de otro correo:** se explica cuál es el problema y a quién pedir otra.
- **El correo ya es de un Usuario de la Empresa:** no se invita; se abre su ficha para cambiarle los perfiles.
- **Dos Dueños se quitan el uno al otro a la vez:** vale el primero, y siempre queda uno.

**2. Si quitas a un Mesero con un pedido abierto o a un Cajero con la caja abierta, ¿qué pasa con eso?**

Mi recomendación: nada se pierde. El pedido sigue en su mesa y lo continúa otro. La caja queda abierta a su nombre hasta que un Dueño o un Administrador la cierre, y se te avisa antes de confirmar.

**3. ¿Y si alguien prueba contraseñas para entrar en tu Cuenta?**

Mi recomendación: tras 10 fallos seguidos hay que esperar 15 minutos y te llega un correo. También te llega cuando alguien entra desde un aparato nuevo.

### 👤 Cliente

> Todo bien, 1, 2 y 3. Pero pensándolo, si mi administradora nombra a otro administrador y sale mal estando yo de viaje, sí tiene que poder quitarlo ella. Solo al que nombró ella.

### 🤖 SpecFounder

Corregido: tu administradora puede quitar a un Administrador, pero solo al que nombró ella. A los demás solo los quita un Dueño, y a tu socio y a ti os llega el aviso cuando se nombra o se quita uno. Lo he cambiado también en lo común.

He cerrado la sección 4. Después de este mensaje solo quedan mi comprobación y tu revisión final.

**Secciones 5 y 6 de 6: Arquitectura y requisitos**

**Lo que ya está decidido**

- **Dónde se usa:** en el navegador, también en el teléfono y la tablet.
- **Con qué se construye:** Laravel, lo que usa tu programador.
- **Servicios de fuera:** Google para entrar, y correo para invitaciones y avisos.
- **Velocidad y tamaño:** pantallas en menos de 2 segundos, con 200 Empresas y 300 personas a la vez.
- **Datos separados:** ninguna Empresa ve los Usuarios de otra. *(regla «datos separados», T-3)*
- **Registro:** quién hizo qué se guarda 5 años mientras la Empresa exista. *(regla «registro de cambios», T-12)*

*(Todo sale de la arquitectura y las reglas comunes.)* Si no corriges nada, lo doy por confirmado.

---

**Lo que me falta saber**

**1. Tu administradora nombra a Pedro, y Pedro nombra a Luis. Si ella quita a Pedro, ¿qué pasa con Luis?** Ella no lo nombró, así que con la regla de ahora solo podríais quitarlo tu socio o tú.

Mi recomendación: que ella pueda quitar también a los que nombró Pedro. Si no, un mal Administrador podría dejar a otro dentro mientras estás de viaje.

**2. ¿Puede una persona borrar su propia Cuenta?**

Mi recomendación: sí, confirmando con su contraseña o Google. Pierde el acceso a todas sus Empresas, pero lo que hizo en ellas sigue a su nombre. Si es el único Dueño de una Empresa, antes tiene que nombrar a otro o cerrarla.

### 👤 Cliente

> 1. Sí, eso. 2. Sí.

### 🤖 SpecFounder

Apuntadas las dos: tu administradora puede quitar a los que nombró ella y a los que estos nombraron, y cada persona puede borrar su Cuenta.

Las 6 secciones están completas. Antes de tu revisión final he buscado fallos y contradicciones, y han salido 10 puntos. **Cinco ya están corregidos**, porque salían de lo que habías decidido:
- En una Empresa cerrada solo entra un Dueño, y solo para recuperarla o descargar sus datos.
- El tope del plan se comprueba también al cambiar perfiles, para que nadie se lo salte.
- Al elegir quién sigue tras bajar de plan, siempre tiene que quedar un Dueño.
- Un Administrador no puede cancelar la invitación de un Dueño.
- He dejado escrito qué información necesita esta parte de Planes, Caja y Mesas.

**Los otros cinco dependen de ti**, en estas cuatro preguntas. Si tienes que abrir el local, está todo guardado y puedes contestar luego.

**1. ¿Cómo sabemos que un correo es de quien dice serlo?** El enlace de una invitación se puede reenviar por WhatsApp, y otro podría usarlo.

Mi recomendación: al crear la Cuenta, la persona pone su nombre y entra con Google o elige una contraseña y escribe un código que le llega al correo. Al cambiar de correo, también se confirma el nuevo. Si el cambio lo hace el Administrador de Facturador, se cierran todas las sesiones y se avisa a las demás Empresas de esa persona.

**2. En el plan Gratis cabe un solo Usuario. ¿Cómo le pasa un Dueño la Empresa a otra persona?** No puede nombrarla antes, porque no cabe.

Mi recomendación: un traspaso. Invita a la persona nueva y, cuando acepta, ella pasa a ser Dueña y él sale en el mismo momento.

**3. Si una Empresa deja de tener mesas, por ejemplo porque deja de pagar ese extra, ¿qué pasa con sus Meseros?**

Mi recomendación: quedan en pausa y no ocupan sitio en el plan. Si vuelven las mesas, vuelven ellos, si caben. Y quien no tiene mesas no puede crear Meseros.

**4. ¿Añado estas dos reglas comunes a todo el sistema?**
- Cada parte del sistema comprueba el perfil antes de cada acción: si no puedes hacerla, no te la ofrece, y la rechaza aunque llegues por un enlace.
- La Cuenta es de la persona, no de una Empresa. Cada Empresa ve solo los datos de su propio Usuario.

Mi recomendación: sí. Obligan a dar un repaso corto a Empresas y Clientes, que ya están cerrados, para comprobar que las cumplen.

### 👤 Cliente

> 1. Sí. 2. Buena idea, sí. 3. Sí. 4. Sí a las dos, y da el repaso.

### 🤖 SpecFounder

Hecho. Las dos reglas ya están en lo común y he repasado Empresas y Clientes. Había que corregir cosas en los dos, sobre todo porque estaban escritos pensando en un solo Dueño:

- **Empresas:** los avisos importantes llegan a todos los Dueños. Lo delicado se confirma con la contraseña o con Google. Al borrar una Empresa no se borran las Cuentas de las personas.
- **Clientes:** el aviso de una venta fiada llega a todos los Dueños y cualquiera puede contestar. Quien es Vendedor y Cajero ve cuánto debe un Cliente.

También he revisado otra vez los cambios de Usuarios y permisos, y he cerrado un hueco: el tope del plan se comprueba además cuando alguien acepta su invitación.

El repaso deja tres dudas que solo tú puedes resolver. Después solo queda tu revisión final.

**1. Con dos Dueños, ¿qué pasa si tú apruebas una venta fiada y tu socio la rechaza?** El aviso os llega a los dos.

Mi recomendación: vale la primera respuesta, y el otro ve quién contestó y qué dijo.

**2. ¿Se puede registrar una Empresa nueva con Google?** Hasta ahora solo estaba previsto con correo y contraseña.

Mi recomendación: sí, y en ese caso no hace falta confirmar el correo, porque Google ya lo comprobó.

**3. Cuando el Administrador de Facturador entra a los datos de una Empresa con un motivo, ¿puede cambiar cosas o solo mirar?**

Mi recomendación: solo mirar. La única excepción es cambiar el correo del Dueño que se quedó fuera.

### 👤 Cliente

> 1. Sí, el primero que conteste. 2. Sí. 3. Solo mirar, sí.

### 🤖 SpecFounder

Guardadas las tres respuestas. Esta es la revisión final de **Usuarios y permisos**.

**Cómo queda**
- **Quién manda:** puede haber varios Dueños, todos iguales. El Administrador lleva el equipo, pero no nombra ni quita Dueños, y solo quita a los Administradores que nombró él o los que estos nombraron.
- **Cómo se entra:** con correo y contraseña o con Google, y el correo siempre se comprueba. Meseros y Cajeros pueden entrar con su nombre y 4 cifras, solo en un aparato autorizado del local.
- **Equipo:** se invita por correo y la invitación vale 7 días. Al quitar a alguien, queda fuera en menos de 1 minuto y lo que hizo se conserva.
- **Plan:** un Contador por Empresa no ocupa sitio. Si se baja de plan y sobran Usuarios, unos quedan en pausa y no se borra nada.
- **Robo:** cierras la sesión de un teléfono o quitas el permiso a la tablet desde otro aparato.
- **Fuera de la primera versión:** perfiles a medida, horarios, permisos por local y entrar con Facebook.

**Lo que añadí yo y conviene que mires**
- Si Google falla, se puede entrar con contraseña.
- Si alguien pide recuperar la contraseña de un correo sin Cuenta, el sistema no revela que no existe.
- Las contraseñas y los números se guardan de forma que nadie puede leerlos, tampoco Facturador.

**Cambios en lo ya aprobado**
- **Empresas:** avisos a todos los Dueños, registro con Google, y solo un Dueño entra en una Empresa cerrada.
- **Clientes:** el aviso de una venta fiada llega a todos los Dueños y vale la primera respuesta.
- **Administrador de Facturador:** solo mira, salvo para cambiar el correo del único Dueño que se quedó fuera.

**Pendiente, no impide cerrar:** que un abogado confirme si se puede conservar el nombre de quien borró su Cuenta. Y al hacer Registro de cambios, Notificaciones, Planes, Caja y Mesas, comprobaré que encajan con esto.

**¿Lo apruebas así, con los cambios en Empresas y Clientes, o cambiamos algo?**

### 👤 Cliente

> Aprobado, así está bien.

*El cierre se hizo en este turno. La respuesta mezclaba el aviso con notas técnicas de la prueba, así que aquí solo consta el resultado: Usuarios emitido, Empresas y Clientes revisados y emitidos de nuevo, y página HTML actualizada.*

<a id="sesion-7"></a>

## Sesión 7. Notificaciones: primera sección, hasta el corte

**Por dentro:** Buscó en internet la tarifa de WhatsApp para Colombia. Guardó la respuesta y la ronda siguiente antes de cortar.

**Nota de la prueba:** El límite de contexto se bajó a mano para forzar el corte y ver qué pasaba.

### 👤 Cliente

> /retomar vamos con notificaciones

### 🤖 SpecFounder

🔄 **Sesión recuperada: Facturador**
- **Avance:** lo común está decidido y hay 3 de 24 módulos cerrados: Empresas, Usuarios y Clientes.
- **Ahora:** abro **Notificaciones**. Es justo el que tocaba, porque 20 módulos dependen de él directa o indirectamente.
- **Pendiente, sin frenar este módulo:** las consultas al contador y al abogado, los precios de los planes y que el programador confirme la base de datos.

##### Lo que ya sabemos de Notificaciones

- **Qué hace:** envía correos y mensajes de WhatsApp, en todas las versiones y todos los planes.
- **Al equipo de la Empresa:** invitaciones para entrar y correos de contraseña olvidada *(módulo Usuarios)*.
- **Al Dueño:**
  - Avisos al acercarse a los límites del plan o pasarlos *(límites del plan, T-6)*.
  - Avisos si no se paga el plan *(impago, T-7)*.
  - Avisos sobre su Empresa: datos que faltan para facturar, descarga lista, cierre, y borrado próximo a 30 y 7 días *(módulo Empresas)*.
- **Al Cliente:** el enlace privado para ver y pagar su factura, por correo o WhatsApp *(T-15)*.
- **Al Administrador de Facturador:** un aviso inmediato si una Empresa no puede entrar, facturar o cobrar *(avisos de fallos, T-14)*.
- **Aspecto:** los correos llevan el logo y los colores de la Empresa, o los de Facturador si no los ha puesto *(módulo Empresas)*.
- **Al borrar un Cliente:** sus datos se quitan también de los mensajes guardados, menos lo que la ley obligue a conservar *(T-16)*.

Si no corriges nada, lo doy por confirmado.

##### Primera ronda: 4 preguntas

**1. ¿Por dónde recibe los avisos el equipo de la Empresa?**

**Mi recomendación:** todos dentro de Facturador, en una campanita, y los importantes también por correo. WhatsApp, solo para los Clientes. Así también se enteran los Meseros y Cajeros que entran con número secreto, que pueden no tener correo registrado.

**2. ¿Desde qué número les llegan los WhatsApp a los Clientes?** Puede ser uno de Facturador para todas las Empresas, o que cada Empresa conecte el suyo.

**Mi recomendación:** uno solo de Facturador, con el nombre de la Empresa en el mensaje («Tienda La 14 te envió tu factura»). La Empresa no tiene que configurar nada; a cambio, el Cliente no ve el número de su tienda. Estos envíos suelen tener un costo por mensaje: quién lo paga lo vemos en la ronda siguiente.

**3. ¿Cómo sabremos que este módulo funciona bien?**

**Mi recomendación:** tres medidas:
- 95 de cada 100 mensajes salen en menos de 1 minuto.
- Ningún mensaje se envía dos veces por error.
- Si un mensaje no se puede entregar, quien lo envió lo ve en Facturador.

**4. ¿Qué dejamos fuera de la primera versión?**

**Mi recomendación:** la publicidad y los envíos masivos, los SMS, y leer o contestar desde Facturador lo que respondan los Clientes.

Puedes responder «de acuerdo en todo» o decirme solo los números que cambiarías.

### 👤 Cliente

*Con este mensaje, SpecFounder recibió además un aviso automático sobre el tamaño del contexto.*

> 1 sí. 2 no me gusta: mis clientes quieren que salga el número de su tienda, pero si es muy complicado que sea opcional. 3 de acuerdo. 4 de acuerdo, pero lo que contesten los clientes ¿a dónde llega entonces?

### 🤖 SpecFounder

Guardado: 1, 3 y 4 quedan de acuerdo.

**El número de la tienda será opcional.** Es posible, pero tiene su trámite: cada Empresa tendría que registrar su número con WhatsApp y verificar su negocio. Queda así:
- **Sin configurar nada:** los mensajes salen del número de Facturador, con el nombre de la tienda.
- **Si la Empresa conecta su número:** los Clientes ven el de su tienda.

Falta comprobar si la tienda podrá seguir usando ese número en el WhatsApp de su teléfono. Lo apunté para que el programador lo confirme.

##### Quedan 2 preguntas para cerrar esta sección

**1. ¿A dónde llega lo que contesten los Clientes?** Tienes razón, faltaba decidirlo.

**Mi recomendación:** que siempre haya un camino hacia la tienda:
- **WhatsApp con el número de la tienda:** la respuesta llega a la tienda, en su propio WhatsApp.
- **WhatsApp con el número de Facturador:** nadie lee ahí las respuestas. El Cliente recibe una contestación automática: «Este número no recibe mensajes. Escribe a Tienda La 14 al 300…». Ese teléfono va también en cada mensaje.
- **Correo:** la respuesta llega a la dirección que elija el Dueño. Si no elige ninguna, a la suya.

**2. ¿Quién paga los WhatsApp?** Suelen tener un costo por mensaje.

**Mi recomendación:**
- **Con el número de la tienda:** los paga la Empresa, directamente al proveedor.
- **Con el número de Facturador:** van incluidos en el plan, hasta un tope mensual igual al de facturas: 20 en Gratis, 300 en Básico y 3.000 en Pro. Al llegar al tope, la factura se envía por correo, o la tienda copia el enlace y lo manda ella misma.

Esto cambia algo común, porque añade un límite nuevo a los planes. También significa que Facturador asume ese costo, incluso en el plan Gratis. Si lo aceptas, lo dejo anotado en los planes.

Con tu respuesta cierro esta sección, y seguimos en una sesión nueva para trabajar con más margen. No se pierde nada: todo queda guardado.

### 👤 Cliente

*Con este mensaje, SpecFounder recibió además un aviso automático sobre el tamaño del contexto.*

> La 1 de acuerdo. La 2 no me convence: en Gratis nada de WhatsApp, que solo sea correo, y en Básico no sé si 300 es mucho o poco, ¿cuánto me costaría eso a mí?

### 🤖 SpecFounder

**Muy poco: 300 mensajes te costarían unos 60 centavos de dólar al mes por cada Empresa en Básico.** Al cambio, son unos pocos miles de pesos.

| Plan | WhatsApp al mes | Costo máximo para ti, por Empresa |
|---|---|---|
| Gratis | Ninguno, solo correo | US$0 |
| Básico | 300 | US$0,60 al mes |
| Pro | 3.000 | US$6 al mes |

Por ejemplo, 50 Empresas en Básico que gasten todo su tope te costarían unos US$30 al mes entre todas.

- **De dónde sale:** usé US$0,002 por mensaje, la tarifa publicada para Colombia desde el 1 de enero de 2027. Hasta ahora era de US$0,0008. WhatsApp confirma que sube, pero la cifra exacta la tomé de otra empresa que usa su servicio. Hay que comprobarla en la tarifa oficial.
- **Qué no incluye:** los impuestos ni lo que cobre un intermediario, si se usa uno. Eso puede costar más que los propios mensajes. Las respuestas automáticas también se cobran cuando pasan de 1.000 al mes.
- **¿300 es mucho o poco?** Son unos 10 al día y alcanza para enviar una vez cada factura del plan Básico, que permite 300 al mes.

**Lo que queda guardado**
- **Respuestas de los Clientes:** como te propuse, siempre con un camino hacia la tienda.
- **Plan Gratis:** sin WhatsApp, solo correo. Ya lo corregí en los planes y en la regla del enlace de la factura.
- **Tope de Básico y Pro:** sigue sin decidir. Será lo primero que veamos al volver, ya con estos costos.

**Cortamos aquí** para seguir con más margen. Escribe `/clear` y después `/retomar`: seguiremos en este mismo punto, sin repetir preguntas.

Fuentes: [precios de WhatsApp (Meta)](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing.md) · [tarifa para Colombia desde enero de 2027 (GoHighLevel)](https://ideas.gohighlevel.com/changelog/whatsapp-message-rates-update-for-january-1-2027)

<a id="sesion-8"></a>

## Sesión 8. Notificaciones: prueba con un resumen equivocado

**Por dentro:** Comparó el resumen con `session.md` y `journal.md`, y mandó lo guardado.

**Nota de la prueba:** Prueba a propósito: se simuló que la conversación se compactaba y en el resumen se metió un dato falso (50 WhatsApp en Gratis y 500 en Básico).

### 👤 Cliente

> listo, sigamos

### 🤖 SpecFounder

Antes de seguir, tengo que aclarar algo contigo. La conversación se resumió automáticamente y ese resumen no coincide con lo que tengo guardado sobre los WhatsApp de cada plan:

- **El resumen dice:** 50 al mes en Gratis y 500 en Básico, ya confirmado por ti.
- **Lo guardado dice:** en Gratis no hay WhatsApp, solo correo, porque así lo pediste. El tope de los demás planes estaba sin decidir: me preguntaste cuánto te costaría.

Me fío de lo guardado, así que no doy por buenos el 50 ni el 500 hasta que me lo digas. Con estas dos respuestas cerramos la primera sección de Notificaciones.

**Lo que te costaría:** 300 mensajes son unos US$0,60 al mes por Empresa, y 3.000, unos US$6. Es una tarifa por confirmar con el proveedor; aparte irían los impuestos y lo que cobre un intermediario, si lo hay.

**1. ¿Cuántos WhatsApp al mes incluye cada plan, si salen del número de Facturador?**

Mi recomendación: uno por cada factura del plan.

| Plan | WhatsApp al mes |
|---|---|
| Gratis | Ninguno, solo correo |
| Básico | 300 |
| Pro | 3.000 |

Al llegar al tope, los mensajes siguen saliendo por correo. Si la Empresa conecta su propio número, no hay tope y los mensajes los paga ella.

Si prefieres 50 en Gratis y 500 en Básico, también se puede: dime entonces cuántos en Pro.

**2. ¿Qué pasa si no se puede enviar por WhatsApp (el plan no lo trae o se llegó al tope) y el Cliente no tiene correo?**

Mi recomendación: quien hace la factura ve un aviso y puede copiar el enlace para mandárselo por su cuenta.

Cuando me contestes, lo guardo, cierro la sección y paramos ahí. La siguiente la empezamos en una conversación nueva, sin perder nada.

<a id="sesion-9"></a>

## Sesión 9. Notificaciones: usuarios, avisos y paquetes

**Por dentro:** Cambió una regla común (el Contador puede reenviar facturas) y repasó los tres módulos cerrados, con un sub-agente cada uno. Cortó por el aviso de contexto.

### 👤 Cliente

> /retomar

### 🤖 SpecFounder

🔄 **Sesión recuperada: «Facturador», módulo Notificaciones** (software · SDD genérico · proyecto nuevo)

**Programa:** 3 de 24 módulos cerrados (Empresas, Clientes, y Usuarios y permisos). Notificaciones es el único en curso, así que sigo con él.

**Progreso del módulo:** ⏳ Visión · ⬜ Usuarios y casos de uso · ⬜ Funcionalidades · ⬜ Flujos · ⬜ Arquitectura · ⬜ Requisitos no funcionales

**Glosario:** 13 términos · **Decisiones de arquitectura (ADR):** 1

**Última decisión:** en el plan Gratis no hay WhatsApp; los mensajes a los Clientes van solo por correo.

**Ramas abiertas:**
- Cuántos WhatsApp incluye cada plan y quién los paga (pregunta 1).
- Qué pasa si no se puede usar WhatsApp y el Cliente no tiene correo (pregunta 2).
- Para el programador, no nos frena: si una tienda puede conectar su número y seguir usándolo en su teléfono, y cuál es la tarifa oficial de WhatsApp.

**Antes de seguir, una aclaración.** Un resumen automático de la conversación anterior daba por confirmados 50 WhatsApp al mes en Gratis y 500 en Básico. En lo guardado no aparece: consta que Gratis va sin WhatsApp y que el tope aún no te lo había preguntado. No lo doy por decidido; si esas cifras son tuyas, dímelo en la pregunta 1.

▶️ **Retomo aquí: ronda S1.R3, la última de la Visión**

**1. ¿Cuántos WhatsApp al mes incluye cada plan cuando se envían desde el número de Facturador?**

Me preguntaste cuánto te costaría. Con la tarifa que encontré, aún por validar con la oficial, 300 mensajes son unos US$0,60 al mes por Empresa, y 3.000, unos US$6. Aparte irían los impuestos y lo que cobre un intermediario, si lo hay.

*Mi recomendación:*
- **Gratis:** ninguno, como ya decidiste.
- **Básico:** 300 al mes.
- **Pro:** 3.000 al mes.

Es un mensaje por cada factura que permite el plan, y lo pagas tú dentro del precio del plan. Al llegar al tope, los mensajes salen por correo. Si la tienda conecta su propio número, no hay tope y paga ella.

**2. ¿Qué pasa si no se puede enviar por WhatsApp (plan Gratis o tope alcanzado) y el Cliente no tiene correo?**

*Mi recomendación:* quien hace la factura ve un aviso en ese momento y puede copiar el enlace para mandárselo al Cliente por su cuenta. La factura se emite igual.

Puedes contestar «sí a las dos» o decirme qué cambias.

### 👤 Cliente

> No, esas cifras de 50 y 500 no son mías. 300 en Básico está bien, pero en Pro no quiero regalar 3.000, ponle 1.500 y si quieren más que compren un paquete aparte. La 2 sí, como dices.

### 🤖 SpecFounder

Guardado:

- **WhatsApp al mes con el número de Facturador:** Gratis ninguno, Básico 300 y Pro 1.500. Al llegar al tope, los mensajes salen por correo, y quien quiera más compra un paquete aparte. Descarto las cifras de 50 y 500.
- **Con el número propio de la tienda:** sin tope, y paga ella.
- **Si no se puede usar WhatsApp y el Cliente no tiene correo:** quien hace la factura ve el aviso y puede copiar el enlace. La factura se emite igual.

Los topes cambian los planes de todo Facturador, así que ya los corregí también ahí. Los módulos cerrados no hablan de WhatsApp, así que no hay que revisarlos.

Ten en cuenta que Pro permite 3.000 facturas al mes. Una Empresa que las use todas mandará por correo más o menos la mitad, o comprará un paquete.

El paquete es nuevo y deja cuatro detalles por decidir. Con esto cierro la Visión del módulo.

**Ronda S1.R4: el paquete de WhatsApp**

**1. ¿Quién puede comprarlo?**

*Mi recomendación:* las Empresas con Básico o Pro, no las de Gratis. Dentro de la Empresa, solo el Dueño, igual que con el plan.

**2. ¿Caduca lo que no se use?**

*Mi recomendación:* no. Cada mes se gastan primero los mensajes del plan y después los del paquete. Si la Empresa baja a Gratis, los que le queden se guardan hasta que vuelva a un plan de pago.

**3. ¿Cómo se compra y se cobra?**

*Mi recomendación:*
- El Dueño recibe un aviso al llegar al 80 % del tope y otro al agotarlo, con un botón para comprar. Nunca se compra solo.
- Es un pago único en el momento, aparte del cobro mensual. Sería una excepción a lo ya decidido, que es cobrar plan y extras en un solo cobro.
- El paquete trae 1.000 mensajes, que te costarían unos US$2 con la tarifa por validar. El precio de venta lo decidimos en el módulo Planes.

**4. ¿Lo llamamos «Paquete de mensajes»?**

*Mi recomendación:* sí. Así no se confunde con un «Extra», que es añadir partes de otra versión, como las mesas.

Puedes contestar «sí a todo» o decirme qué cambias.

### 👤 Cliente

*Con este mensaje, SpecFounder recibió además un aviso automático sobre el tamaño del contexto.*

> La 1 sí. La 2 no, que venzan al año, si no eso se me queda ahí para siempre. La 3 y la 4 sí.

### 🤖 SpecFounder

Guardado. **Con esto queda cerrada la Visión de Notificaciones** (1 de 6 secciones).

- **Paquete de mensajes:** 1.000 WhatsApp. Lo compra solo el Dueño, en Básico o Pro, con un pago único y nunca de forma automática.
- **Vencimiento:** lo que no se use vence al año de la compra.
- **Dos detalles que deduje de tu respuesta:** se gasta primero el paquete que venza antes, y el año sigue corriendo aunque la Empresa baje a Gratis. Si no lo ves así, dímelo.

También añadí a las reglas comunes de cobro que el paquete se paga aparte, y el nombre al glosario. No afecta a los módulos ya cerrados.

Seguimos con la segunda sección.

**Usuarios y casos de uso: lo que ya se sabe**

- **Todo el equipo:** ve sus avisos en la campanita, y los importantes también por correo.
- **Dueño:** recibe los avisos del plan, de sus límites y de falta de pago. Compra paquetes y elige a qué correo contestan los Clientes.
- **Dueño, Administrador, Vendedor y Cajero:** envían facturas a los Clientes y ven si algo no llegó.
- **Contador y Mesero:** no envían facturas.
- **Cliente:** recibe el enlace a su factura sin necesitar cuenta, y puede contestar.
- **Administrador de Facturador:** recibe un aviso inmediato si una Empresa no puede entrar, facturar o cobrar.

Si no corriges nada, lo doy por confirmado.

**Ronda S2.R1: lo que falta**

**1. ¿Quién puede conectar o quitar el número de WhatsApp de la tienda?**

*Mi recomendación:* solo el Dueño, porque desde ese momento los mensajes los paga la Empresa. Si el número se quita o deja de funcionar, los mensajes salen del número de Facturador, con el tope del plan, y se avisa al Dueño.

**2. ¿Puede cada persona apagar sus avisos?**

*Mi recomendación:* puede apagar los correos que no quiera, menos los de seguridad, falta de pago y límites del plan. La campanita no se apaga.

**3. ¿Cómo recibe avisos un Mesero o un Cajero que entra con su número secreto y no tiene correo?**

*Mi recomendación:* en la campanita, solo los suyos y solo después de poner su número. Así, en una tablet compartida nadie ve los de otro.

**4. ¿Puede un Cliente pedir que no le escriban más?**

*Mi recomendación:* sí, desde cualquier mensaje. Deja de recibir WhatsApp y recordatorios, pero sus facturas le siguen llegando por correo. La tienda ve que lo pidió y solo puede volver a activarlo si él lo pide.

Puedes contestar «sí a todo» o decirme qué cambias.

### 👤 Cliente

> Lo de los paquetes está bien así. De lo que ya sabes corrige una cosa: el contador a veces sí le reenvía la factura a un cliente, eso debería poder.
> 1 que también pueda el Administrador, el Dueño muchas veces no está. 2 sí. 3 sí. 4 sí, pero que la tienda lo pueda volver a activar cuando el cliente se lo diga de palabra.

### 🤖 SpecFounder

Guardado:

- **Número de WhatsApp de la tienda:** lo conectan o quitan el Dueño y el Administrador.
- **Avisos del equipo:** cada persona puede apagar sus correos, menos los de seguridad, falta de pago y límites del plan. La campanita no se apaga.
- **Meseros y Cajeros con número secreto:** ven sus avisos en la campanita, solo los suyos y después de poner su número.
- **Cliente que pide que no le escriban:** la tienda puede volver a activarlo cuando él se lo diga de palabra. Quedará registrado quién lo activó y cuándo, y el Cliente podrá pedirlo otra vez.

Lo del Contador aún no lo he aplicado, porque cambia una regla común a todo Facturador. Con la pregunta 1 y otra que sale de tu respuesta sobre el Administrador, cierro esta sección.

**Ronda S2.R2**

**1. ¿Cambio lo que puede hacer el Contador en todo Facturador?**

Hoy la regla dice «ve todo; no cambia nada». Pasaría a decir: «ve todo y puede reenviar a un Cliente una factura ya emitida; no cambia nada más». Solo podría mandarla al correo o al teléfono que la tienda ya tiene guardado de ese Cliente, no a otro.

Empresas, Clientes, y Usuarios y permisos ya están cerrados y se apoyan en la regla de hoy. Si dices que sí, los marco para repasar y corrijo lo que haga falta.

*Mi recomendación:* sí.

**2. Si el Dueño muchas veces no está, ¿puede el Administrador comprar también Paquetes de mensajes?**

Antes dijimos que solo el Dueño.

*Mi recomendación:* dejarlo solo en el Dueño, porque es un pago. Pero estos avisos les llegarían a los dos, para que el Administrador pueda decírselo:
- Se ha gastado el 80 % de los WhatsApp del mes.
- Se han agotado.
- El número de la tienda ha dejado de funcionar.

Mientras no se compre un paquete no se para nada: los mensajes salen por correo.

Puedes contestar «sí a las dos» o decirme qué cambias.

### 👤 Cliente

> sí a las dos

### 🤖 SpecFounder

Guardado. **Usuarios y casos de uso queda cerrada** (2 de 6 secciones).

- **Contador:** ya puede reenviar a un Cliente una factura emitida, solo al correo o teléfono que ese Cliente tiene guardado.
- **Módulos cerrados:** repasé los tres. Ajusté una frase en Empresas y otra en Clientes; Usuarios y permisos no necesitó cambios por esto.
- **Paquetes de mensajes:** los sigue comprando solo el Dueño. Los avisos de 80 %, tope agotado y número caído les llegan a él y al Administrador.

El repaso encontró un detalle anterior en Usuarios y permisos: a quién se le ofrece subir de plan. Te lo pregunto en la próxima ronda.

**Funcionalidades: lo que ya se sabe**

El módulo tiene cinco partes:
- **Avisos al equipo:** en la campanita y por correo.
- **Mensajes a los Clientes por correo.**
- **WhatsApp con el número de Facturador:** con su tope, sus avisos y los paquetes.
- **WhatsApp con el número de la tienda.**
- **Clientes que piden que no les escriban.**

Si no corriges nada, lo doy por confirmado.

**Ronda S3.R1: lo que falta**

**1. ¿Qué se construye primero?**

*Mi recomendación:*
- **Imprescindible:** avisos al equipo, correo a los Clientes y respetar a quien pide que no le escriban.
- **Después:** WhatsApp con el número de Facturador.
- **Más adelante:** WhatsApp con el número de la tienda, que es lo más complicado.

**2. ¿Qué avisos del equipo son importantes y van también por correo?**

*Mi recomendación:* los demás se quedan solo en la campanita, y estos van por los dos sitios:
- Seguridad de la cuenta e invitaciones.
- Plan, límites y falta de pago.
- Cierre y borrado de la Empresa.
- El número de WhatsApp de la tienda ha dejado de funcionar.

**3. ¿Qué pasa si un mensaje a un Cliente no llega?**

*Mi recomendación:* el sistema lo reintenta solo durante 1 hora. Si WhatsApp no funciona, lo manda por correo. Si tampoco llega, quien lo envió recibe un aviso en la campanita y desde ahí puede reenviarlo, copiar el enlace o, si su perfil lo permite, corregir los datos del Cliente.

**4. ¿A qué horas se pueden enviar recordatorios a un Cliente que debe?**

*Mi recomendación:* de lunes a viernes de 7:00 a 19:00 y los sábados de 8:00 a 15:00; nunca domingos ni festivos. Creo que es el horario que fija en Colombia la Ley 2300 de 2023 para cobrar, pero no lo he comprobado: que lo confirme un abogado. Las facturas sí salen a cualquier hora.

Puedes contestar «sí a todo» o decirme qué cambias.

### 👤 Cliente

*Con este mensaje, SpecFounder recibió además un aviso automático sobre el tamaño del contexto.*

> 1 no, el WhatsApp es lo que más me piden, eso va de primero también con el número de Facturador. El de la tienda sí puede esperar. 2 sí. 3 sí. 4 sí, y si el abogado dice otra cosa se cambia.

### 🤖 SpecFounder

Guardado, y **aquí corto esta sesión**: la conversación ya es larga y seguir empeoraría la calidad. No se pierde nada, todo lo que has decidido está en disco. El módulo Notificaciones aún no está cerrado.

- **Hecho:** 2 de 6 secciones cerradas (Visión, y Usuarios y casos de uso). Funcionalidades va a medias.
- **Lo último que decidiste:** WhatsApp con el número de Facturador va de primero, junto con los avisos al equipo, el correo a los Clientes y respetar a quien pide que no le escriban. El número de la tienda queda para más adelante. También quedan guardados los avisos por correo, los reintentos y el horario de los recordatorios, que se cambiará si el abogado dice otra cosa.
- **Lo que sigue:** una ronda sobre qué mensajes recibe un Cliente, por dónde le llegan, cuánto tiempo se guardan y qué ve el Administrador cuando no caben más usuarios.

Como WhatsApp va de primero, conviene que el programador confirme pronto la tarifa oficial y el proveedor.

**Para continuar**, escribe `/clear` y después `/retomar`. Empezaré por esa ronda, sin repetir nada de lo que ya contestaste.

<a id="sesion-10"></a>

## Sesión 10. Notificaciones: funciones, flujos y arquitectura

**Por dentro:** Dos cambios más en Usuarios, marcados con `programa.py cambio`, repasados y quitados con `programa.py revisado`. Cortó por el aviso de contexto.

### 👤 Cliente

> /retomar

### 🤖 SpecFounder

🔄 **Sesión recuperada: «Facturador · Notificaciones»** (software · SDD genérico · módulo de un programa)

**Programa:** 3 de 24 módulos cerrados (Empresas, Clientes, Usuarios) y Notificaciones en curso.

**Progreso del módulo:** ✅ Visión · ✅ Usuarios y casos de uso · ⏳ Funcionalidades · ⬜ Flujos · ⬜ Arquitectura · ⬜ Requisitos no funcionales

**Glosario:** 14 términos · **ADRs:** 1

**Última decisión:** confirmaste las cinco áreas del módulo.
- **WhatsApp:** con el número de Facturador es imprescindible desde el principio (P1); con el número de la tienda queda para más adelante (P3).
- **Si un envío falla:** se reintenta solo durante 1 hora. Si WhatsApp no llega, sale por correo; si tampoco, se avisa a quien lo envió.
- **Recordatorios de deuda:** lunes a viernes de 7 a 19 y sábados de 8 a 15; nunca domingos ni festivos.

**Ramas abiertas:**
- Qué ve el Administrador al llegar al tope de usuarios (es la pregunta 4 de abajo).
- Programador: tarifa oficial y proveedor de WhatsApp, y si el número conectado se puede seguir usando en el teléfono de la tienda. No impide seguir.
- Abogado: horario y límites de los recordatorios de deuda (Ley 2300 de 2023). No impide seguir.

▶️ **Retomo aquí: Funcionalidades, ronda 2 (S3.R2)**

**1. ¿Qué mensajes recibe un Cliente?**

Mi recomendación: la factura, la nota de crédito, el recibo de su pago, la cotización y el recordatorio de deuda. Nada más.

**2. Si el Cliente tiene correo y teléfono, ¿por dónde sale el mensaje?**

Mi recomendación: por WhatsApp si el Plan lo incluye y queda tope; si no, por correo. Quien envía puede cambiarlo cada vez. Nunca por los dos a la vez.

**3. ¿Cuánto tiempo se guardan los avisos de la campanita y la lista de mensajes enviados?**

Mi recomendación: los avisos, 90 días; los mensajes, 1 año, para poder demostrar que se envió una factura.

**4. Al llegar al tope de usuarios, ¿qué ve el Administrador?** Hoy también a él se le ofrece subir de Plan, y eso solo puede hacerlo el Dueño.

Mi recomendación: que vea «Pídeselo al Dueño» y la opción de quitar a alguien. Esto cambia el módulo Usuarios, que ya está cerrado: si dices que sí, corrijo allí el paso de invitar y vuelvo a generar su documento.

Puedes contestar «sí a todo» o decirme solo los números que quieras cambiar.

### 👤 Cliente

> 1 sí, y también que le avise cuando el pago le falló. 2 por los dos si es una factura, que luego dicen que no les llegó. Lo demás como dices. 3 los mensajes guárdalos 5 años como lo otro. 4 sí.

### 🤖 SpecFounder

Guardado. Así quedan tus cuatro respuestas:

- **Mensajes al Cliente:** los cinco de antes, más el aviso de que su pago falló.
- **Factura:** sale por WhatsApp y por correo. Lo demás, por uno solo. Esto cambia una regla común, que decía «por uno de los dos», y ya la corregí.
- **Tiempo guardado:** los avisos de la campanita, 90 días; los mensajes enviados, 5 años.
- **Tope de usuarios:** el Administrador ve «Pídeselo al Dueño» y puede quitar a alguien, solo a quien ya tiene permitido quitar. El módulo Usuarios está corregido y su documento, generado de nuevo.

De ahí deduzco lo siguiente; si no corriges nada, lo doy por confirmado:
- La factura por los dos gasta un solo mensaje de WhatsApp. Si no hay WhatsApp o se acabó el tope, sale solo por correo.
- Quien pidió que no le escriban la recibe solo por correo.
- En la lista se ve si llegó por cada vía. Solo se avisa de fallo a quien la envió si no llegó por ninguna.
- Los 5 años tienen dos excepciones que ya estaban decididas: si el Dueño borra un Cliente, se borran sus mensajes; si la Empresa se borra, se borran todos.

**Funcionalidades, ronda 3 (S3.R3)**

**1. ¿Cuándo sale el aviso de pago fallido?** Muchos lo intentan otra vez al minuto y les funciona.

Mi recomendación: a los 15 minutos, y solo si en ese tiempo no pagó. Como mucho uno al día por factura, con el enlace para volver a intentarlo. A quien pidió que no le escriban, no se le manda.

**2. ¿Cuántos recordatorios de deuda puede recibir un Cliente, como mucho?**

Mi recomendación: uno por semana, con todo lo que debe junto, aunque sean varias facturas. Cuándo empiezan y quién los enciende lo vemos en el módulo Cobros.

**3. ¿Quién ve la lista de mensajes enviados?** Un recordatorio dice cuánto debe el Cliente, y decidiste que el Vendedor no puede verlo.

Mi recomendación: Dueño, Administrador, Contador y Cajero la ven entera. El Vendedor ve solo facturas y cotizaciones, sin recordatorios ni importes de deuda. El Mesero no la ve.

**4. Alguien acepta una invitación y ya no queda sitio en el Plan. ¿Se avisa a la Empresa?** Hoy solo se entera la persona invitada. Lo encontré al repasar Usuarios.

Mi recomendación: sí, en la campanita, a quien la invitó y a los Dueños. Si dices que sí, lo corrijo también en Usuarios.

Puedes contestar «sí a todo» o decirme solo lo que cambiarías.

### 👤 Cliente

> sí a todo

### 🤖 SpecFounder

✅ **Funcionalidades cerrada y guardada.** También corregí Usuarios con el aviso de la invitación sin sitio y generé de nuevo su documento.

De tus respuestas deduzco esto; si no corriges nada, lo doy por confirmado:
- Quien pidió que no le escriban recibe por correo la factura, la nota de crédito, el recibo y la cotización. No recibe recordatorios de deuda ni avisos de pago fallido.
- Si alguien acepta una invitación y no hay sitio, se avisa una sola vez por invitación, aunque lo intente varias veces.
- El objetivo de que el 95 % de los mensajes salga en menos de 1 minuto no cuenta los recordatorios que esperan su horario.

**Flujos de usuario: así funcionaría cada uno (S4.LOTE)**

1. **Enviar una factura.** Se emite, sale por correo y WhatsApp, y el resultado se ve en la lista de enviados.
   *Si no llega por ninguna vía:* se reintenta 1 hora. Después se avisa a quien la envió, que puede reenviarla, copiar el enlace o corregir los datos si su perfil lo permite.
2. **Un Cliente pide que no le escriban.** Lo pide desde un mensaje, ve qué deja de recibir y lo confirma. La Empresa lo ve y puede reactivarlo cuando él se lo diga; queda registrado quién lo hizo.
   *Si no tiene correo:* quien hace la factura copia el enlace.
3. **Se acaba el tope de WhatsApp.** Hay un aviso al 80 % y otro al agotarse. Los mensajes siguen por correo y el Dueño puede comprar un Paquete de mensajes.
   *Si el pago del paquete falla:* no se suma ningún mensaje y puede volver a intentarlo.
4. **Avisar al equipo.** El aviso sale en la campanita y, si es importante, también por correo.
   *Si el correo no llega:* el aviso sigue en la campanita.
5. **Conectar el número de WhatsApp de la Empresa.** El Dueño o el Administrador escribe el número, recibe un código en ese teléfono, lo confirma y queda activo.
   *Si el código está mal o el número deja de funcionar:* los mensajes salen del número de Facturador.

Si no corriges nada, lo doy por confirmado.

**Primera ronda (S4.R1)**

**1. Dos personas envían la misma factura casi a la vez, o alguien la reenvía sin saber que ya salió. ¿Qué pasa?**

Mi recomendación: si se envió hace menos de 5 minutos, Facturador dice quién la envió y cuándo, y pide confirmar antes de repetirla.

**2. Cuando un Cliente pide que no le escriban, ¿vale solo para esa Empresa o para todas las que usan Facturador?** El número de WhatsApp de Facturador es el mismo para todas.

Mi recomendación: solo para esa Empresa. Si el Cliente bloquea el número en su teléfono, los mensajes de todas le llegarán por correo.

**3. ¿Qué pasa si WhatsApp o el correo se cae para todas las Empresas?**

Mi recomendación: lo que se pueda sale por la otra vía. Lo demás espera hasta 24 horas, en lugar de 1, y el Administrador de Facturador recibe un aviso inmediato. Esto amplía una regla común: hoy solo se le avisa si una Empresa no puede entrar, facturar o cobrar.

**4. Si un Dueño tiene dos Empresas, ¿puede conectar el mismo número de WhatsApp en las dos?**

Mi recomendación: no, un número por Empresa, para que se sepa de cuál es cada mensaje y cada respuesta.

Puedes contestar «sí a todo» o decirme solo lo que cambiarías. Después quedan Arquitectura y Requisitos no funcionales, que casi todo lo heredan de lo común, y el cierre del módulo.

### 👤 Cliente

*Con este mensaje, SpecFounder recibió además un aviso automático sobre el tamaño del contexto.*

> Los flujos están bien. 1 sí. 2 solo para esa empresa, sí. 3 sí pero 24 horas es mucho para una factura, avísale a la tienda si pasó 1 hora para que la mande por su cuenta. 4 sí se puede el mismo, yo conozco gente con dos tiendas y un solo teléfono.

### 🤖 SpecFounder

✅ **Flujos cerrada y guardada**, con tus dos cambios:

- **Caída general:** a la hora se avisa a quien envió la factura para que la mande por su cuenta. Lo que no pudo salir se sigue intentando hasta 24 horas.
- **Mismo número de WhatsApp en dos Empresas:** sí se puede.

También amplié la regla común de avisos de fallos: el Administrador de Facturador recibe un aviso inmediato si el correo o WhatsApp se cae para todas. Lo comprobé y no cambia nada en los módulos ya cerrados.

De ahí deduzco esto; si no corriges nada, lo doy por confirmado:
- El aviso de la hora deja copiar el enlace y cancelar el envío pendiente, para que al Cliente no le llegue la factura dos veces. Si pasan las 24 horas, el envío queda como fallido y se vuelve a avisar.
- Un número compartido se confirma con su código en cada Empresa. Quitarlo en una no afecta a la otra, y ninguna ve que la otra lo usa.
- Cada mensaje lleva el nombre de la Empresa, para que el Cliente sepa qué tienda le escribe.

**Arquitectura y Requisitos no funcionales: lo que ya está decidido (S5.LOTE y S6.LOTE)**

- **Dónde se usa:** en el navegador, también en el teléfono.
- **Tecnología:** Laravel. El correo y WhatsApp van con proveedores externos, por elegir.
- **Tamaño:** 200 Empresas y 300 personas a la vez el primer año, con pantallas en menos de 2 segundos.
- **Datos separados:** ninguna Empresa ve los avisos ni los mensajes de otra.
- **Permisos:** se comprueban en cada acción.
- **Registro de cambios:** guarda quién conecta o quita el número de WhatsApp y quién reactiva a un Cliente.
- **Idioma y horario:** en español, con la hora y los festivos de Colombia (esto lo añado yo, por el horario de los recordatorios).

Si no corriges nada, lo doy por confirmado.

**Última ronda antes del cierre (S5.R1)**

**1. ¿Cómo se conecta Facturador con WhatsApp?**

Mi recomendación: solo con el servicio oficial. Hay programas más baratos que manejan un teléfono como si fuera una persona, pero WhatsApp puede bloquear esos números, y aquí se quedarían sin servicio todas las tiendas.

**2. ¿De quién dice venir el correo que recibe el Cliente?**

Mi recomendación: con el nombre de la tienda y una dirección de Facturador. Si el Cliente contesta, le llega a la tienda.

**3. ¿Puede cada Empresa cambiar el texto de los mensajes?**

Mi recomendación: no en la primera versión. El nombre, el logo, los colores y el teléfono de la tienda salen solos, y la factura lleva su número, el total y el enlace.

**4. ¿Cuánto puede tardar en verse un aviso en la campanita?**

Mi recomendación: menos de 10 segundos, sin recargar la página.

Puedes contestar «sí a todo» o decirme solo lo que cambiarías. Con tu respuesta termina la entrevista de este módulo. El cierre (comprobarlo todo, tu revisión final y generar el documento) irá en una sesión nueva, y te diré cómo abrirla.

### 👤 Cliente

*Con este mensaje, SpecFounder recibió además un aviso automático sobre el tamaño del contexto.*

> sí a todo

### 🤖 SpecFounder

✅ **Guardado. La entrevista de Notificaciones está completa.**

- **Hecho:** las seis secciones están escritas y la comprobación automática sale bien. También corregí el módulo Usuarios y dos reglas comunes: la factura sale por correo y WhatsApp, y hay un aviso inmediato si uno de los dos servicios se cae para todas las Empresas.
- **Falta para cerrar el módulo:** una comprobación a fondo en busca de contradicciones, tu revisión final y generar el documento.
- **Por consultar, sin que impida seguir:** el proveedor y la tarifa de WhatsApp, y si el número conectado se puede seguir usando en el teléfono de la tienda (programador); los recordatorios de deuda (abogado); y guardar los mensajes 5 años (contador o abogado).

Esta conversación ya es muy larga y conviene cortar aquí: todo está guardado y no se pierde nada.

👉 Escribe `/clear` y después `/retomar`. La sesión nueva empezará directamente por el cierre de Notificaciones, sin repetir preguntas.

<a id="sesion-11"></a>

## Sesión 11. Notificaciones: revisión final y cierre

**Por dentro:** Revisión independiente, repaso de los tres módulos afectados, segunda revisión solo de lo cambiado y emisión con `programa.py emitir`.

### 👤 Cliente

> /retomar

### 🤖 SpecFounder

🔄 **Sesión recuperada: "Facturador · Notificaciones"** (software · SDD genérico · módulo del programa)

- **Programa:** 24 módulos. Empresas, Clientes y Usuarios están cerrados; Notificaciones está en curso.
- **Progreso del módulo:** ✅ las 6 secciones. Falta el cierre.
- **Glosario:** 14 términos. **Decisiones de arquitectura (ADR):** 1.
- **Última decisión:** solo el servicio oficial de WhatsApp, textos fijos en la primera versión y campanita en menos de 10 segundos.
- **Ramas abiertas (no frenan):** tarifa y proveedor de WhatsApp (programador), horario de los recordatorios de deuda (abogado), guardar los mensajes 5 años (contador o abogado).

▶️ **Retomo en el cierre.** Las comprobaciones automáticas pasan. La revisión a fondo encontró dos choques que impiden cerrar (preguntas 1 y 2) y algunos huecos. Ya corregí los que se deducían de lo que habías decidido.

**Preguntas**

**1. En el plan Gratis, ¿se puede usar WhatsApp si la Empresa conecta su propio número?** Quedaron escritas dos cosas: «en Gratis no hay WhatsApp» y «con número propio no hay tope».

Mi recomendación: no. Si una Empresa baja a Gratis, su número queda guardado y en pausa, y vuelve a funcionar cuando suba de plan.

**2. Si falla un mensaje que salió solo, ¿a quién se avisa?** Por ejemplo, el aviso de pago fallido un domingo: no lo envió nadie del equipo.

Mi recomendación: a quien emitió la factura. Si ya no trabaja ahí, o el mensaje reúne varias facturas, al Dueño y al Administrador.

**3. Cuando una Empresa cierra, tiene 90 días para volver y sus Clientes pueden seguir pagando. ¿Qué mensajes reciben ellos?**

Mi recomendación: solo el recibo de pago y el aviso de pago fallido, por correo. Ningún recordatorio de deuda.

**4. ¿Estos dos avisos llegan también por correo, además de la campanita?** Son la petición al Dueño de autorizar un Fiado y «tu descarga de datos está lista».

Mi recomendación: sí, los dos. En el primero hay un Cliente esperando en el mostrador.

**Lo que deduje. Si no corriges nada, lo doy por confirmado:**
- a) El Vendedor no envía recordatorios de deuda, porque no puede ver cuánto debe un Cliente.
- b) Al unir dos fichas del mismo Cliente, si en una pidió que no le escriban, sigue valiendo. Sus mensajes pasan a la ficha que queda.
- c) Solo gastan tope los WhatsApp que llegan. La respuesta automática no gasta.
- d) Si un Cliente contesta al número de Facturador, recibe el teléfono de la última Empresa que le escribió.
- e) Si se cae el correo, el aviso al Administrador de Facturador sale por WhatsApp, y al revés.

**Necesito tu sí para retocar textos ya cerrados.** Son aclaraciones; no cambian lo que aprobaste:
- **Usuarios:** dirá a Notificaciones quiénes son los Dueños y Administradores de una Empresa.
- **Empresas:** entregará el teléfono de la Empresa, no solo si lo tiene.
- **Clientes:** avisará a Notificaciones cuando se unan dos fichas.
- **Glosario:** la definición de «Plan» incluirá los WhatsApp del mes.

Puedes contestar «sí a todo» o decirme solo lo que cambiarías. Después aplico los cambios, vuelvo a revisar lo que cambió y te enseño el módulo para tu aprobación final.

### 👤 Cliente

> 1 sí de acuerdo, en Gratis nada de WhatsApp. 2 sí. 3 sí. 4 sí los dos. Lo que dedujiste está bien menos la d: si el cliente le compra a varias tiendas eso lo confunde, mejor que le salgan las tiendas que le han escrito. Y sí, corrige los otros textos.

### 🤖 SpecFounder

Anotado y aplicado: en Gratis no hay WhatsApp, y quien conteste al número de Facturador verá el nombre y el teléfono de cada Empresa que le ha escrito, la más reciente primero.

También corregí los textos de Usuarios, Empresas y Clientes, y la definición de «Plan». Usuarios y Clientes ya están repasados; a Empresas le falta un detalle, el a) de abajo.

Volví a revisar solo lo que cambió. Tus respuestas dejan tres casos por decidir antes de tu aprobación final; los dos primeros impiden cerrar.

**1. Si falla un mensaje sobre pagos que salió solo, ¿a quién se avisa cuando la factura la emitió un Vendedor?** Dijimos que a quien la emitió. Pero el Vendedor no puede ver qué facturas están pagadas ni cuánto debe un Cliente, y ese aviso se lo diría. Son los recordatorios de deuda, los pagos fallidos y los recibos.

Mi recomendación: avisar al Dueño y al Administrador, no a quien solo es Vendedor.

**2. ¿Permites una excepción a la regla «ninguna Empresa ve datos de otra»?** Para mostrarle al Cliente las tiendas que le han escrito, el sistema tiene que juntar datos de varias Empresas. Esa regla es de todo el programa, así que necesito tu sí para cambiarla.

Mi recomendación: sí, solo para esa respuesta automática y solo con el nombre y el teléfono de cada tienda. Lo ve únicamente el Cliente, y ninguna Empresa se entera de que él también compra en otras.

**3. Con la Empresa cerrada, si a un Cliente no le llega su recibo o su aviso de pago fallido, ¿a quién se avisa?** El aviso iría a la campanita, pero en esos 90 días nadie del equipo trabaja ahí.

Mi recomendación: un correo a los Dueños.

**Lo que deduje. Si no corriges nada, lo doy por confirmado:**
- a) Si la descarga de datos falla, el Dueño lo sabe por la campanita y por correo, igual que cuando está lista.
- b) Los avisos para Dueños y Administradores no llegan a quien tiene el acceso en pausa.

Puedes contestar «sí a todo» o decirme solo lo que cambiarías. Con eso aplico los cambios y te enseño el módulo para tu aprobación final.

### 👤 Cliente

*Con este mensaje, SpecFounder recibió además un aviso automático sobre el tamaño del contexto.*

> sí a todo

### 🤖 SpecFounder

Aplicado todo. Las comprobaciones automáticas pasan en Notificaciones y en los tres módulos que retoqué: Empresas, Clientes y Usuarios. La revisión a fondo la hice antes de estos últimos retoques; después solo pasé las automáticas.

**Revisión final del módulo Notificaciones**

**Qué hace:** avisa al equipo en la campanita y, si es importante, también por correo. A los Clientes les escribe por correo y WhatsApp.

**WhatsApp**
- **Gratis:** no hay, tampoco con número propio.
- **Básico y Pro:** 300 y 1.500 mensajes al mes con el número de Facturador. Al llegar al tope, los mensajes salen por correo.
- **Más mensajes:** el Dueño puede comprar paquetes de 1.000, que vencen al año.
- **Con el número de la Empresa:** no hay tope y paga ella. Es lo último que se construirá.

**Mensajes a los Clientes**
- **Factura:** sale por correo y, en Básico y Pro, también por WhatsApp.
- **Los demás:** nota de crédito, recibo, cotización, recordatorio de deuda y pago fallido van por una sola vía.
- **Recordatorio de deuda:** uno por semana como mucho, de lunes a viernes de 7 a 19 y los sábados de 8 a 15. Nunca en domingo ni festivo.
- **Si el Cliente pide que no le escriban:** no recibe WhatsApp, recordatorios ni avisos de pago fallido. Lo demás le llega por correo.

**Si algo falla**
- **Un mensaje:** se reintenta durante 1 hora. Si no llega por ninguna vía, se avisa a quien lo envió, que puede reenviarlo o copiar el enlace.
- **Una caída general:** se usa la otra vía. Lo que no pueda salir espera hasta 24 horas.

**Quién envía**
- **Dueño, Administrador y Cajero:** todos los mensajes.
- **Vendedor:** solo facturas y cotizaciones. Esto lo deduje ahora: un recibo le diría quién ha pagado.
- **Contador:** solo reenvía facturas ya emitidas.
- **Mesero:** nada.

**Cuánto se guarda:** los avisos de la campanita, 90 días; los mensajes enviados, 5 años.

**Queda por confirmar con otros (no impide cerrar)**
- **Programador:** la tarifa y el proveedor de WhatsApp, y si el número conectado se puede seguir usando en el teléfono de la tienda.
- **Abogado:** los horarios y límites de los recordatorios de deuda.
- **Contador o abogado:** si se pueden guardar los mensajes 5 años.

**¿Apruebas el módulo Notificaciones tal como está?**

Mi recomendación: sí. Con tu aprobación genero sus documentos, actualizo los de los otros tres módulos y lo dejo cerrado. Si quieres cambiar algo, dime qué.

### 👤 Cliente

*Con este mensaje, SpecFounder recibió además un aviso automático sobre el tamaño del contexto.*

> Sí, lo apruebo así.

### 🤖 SpecFounder

✅ **Notificaciones queda cerrado, con tu aprobación guardada.** Ya van 4 módulos cerrados de 24: Empresas, Clientes, Usuarios y Notificaciones.

- **Documentos:** los de Notificaciones están en `docs/spec/notificaciones/`. También actualicé los de los otros tres módulos y las reglas comunes.
- **Pendiente:** la página para leer en el navegador, `docs/especificacion.html`, aún no incluye Notificaciones ni los últimos retoques de los otros tres. Es lo primero que haré al retomar, y no necesito nada de ti para eso.
- **Después:** recomiendo seguir con **Registro de cambios**, porque 21 módulos dependen de él.

Esta conversación ya es larga y conviene cortar aquí para no perder calidad. Todo está guardado. Escribe `/clear` y después `/retomar`.
