# ❓ AYUDA — Guía de SpecFounder v2 para usuarios

Esta es la guía general. Si algo no se entiende, escribe `/ayuda` en tu herramienta y el asistente te la explica y responde tus dudas. **No necesitas saber programar.**

---

## ¿Qué es esto, en simple?

SpecFounder es un asistente que **te entrevista** —en rondas cortas (hasta 4 preguntas respondibles), siempre con una recomendación en cada pregunta— y con tus respuestas arma la **especificación** (el "plano" o "spec") de lo que quieres crear. Sirve para dos grandes cosas:

- **Código:** un sistema, una app, una API, una página web… (cualquier tecnología).
- **Creativo:** una novela o libro, una serie de imágenes, un guion de video, o casi cualquier estructura.

Su objetivo es que **tú y la IA usen exactamente las mismas palabras con el mismo significado**, para que después, cuando generes el código o la obra, no haya malentendidos.

> Va **guardando tu avance** automáticamente. Si se cierra la sesión, puedes continuar donde quedaste.

---

## Los comandos disponibles

| Comando | Para qué sirve |
|---|---|
| **`/iniciar`** | Empezar una sesión nueva (o continuar si ya había una). Es el comando del día a día. |
| **`/retomar`** | Continuar una sesión que se interrumpió, sin repetir preguntas. |
| **`/ayuda`** | Mostrar esta guía y responder tus dudas. No empieza ni modifica nada. |

¿No tienes los comandos instalados? Ver [INICIAR.md](INICIAR.md) (instalación en 1 minuto) o usa [EMPEZAR-AQUI.md](EMPEZAR-AQUI.md) (copiar y pegar, sin instalar nada).

---

## Cómo funciona, paso a paso

Cuando escribes `/iniciar`, el asistente te lleva por estos pasos. **En cada paso te da una recomendación**: si no sabes qué responder, puedes seguirla.

1. **¿Para qué es el spec? (dominio)** — Eliges *Código* o *Creativo*, y el subtipo (software, novela, serie de imágenes, guion de video, u "otro"). Esto define el vocabulario de las preguntas y el resultado final.
2. **Metodología (solo si es código)** — Eliges cómo quieres el resultado: *OpenSpec*, *GitHub Spec-Kit* o *SDD genérico*. Si no conoces ninguna, elige **SDD genérico** (es portable y se puede cambiar después). *En proyectos creativos este paso no aparece: el resultado es una "Biblia".*
3. **¿Nuevo o existente?** — Si ya hay material (código, manuscrito, etc.), el asistente lo **mapea** primero: revisa todo en paralelo, anota de dónde salió cada dato, y luego solo te pide **confirmar por lotes** lo que encontró y responder lo que falte. Muchas menos preguntas.
4. **La Visión (solo proyectos nuevos)** — El "Norte" de tu proyecto. Puedes:
   - **Construirla:** cuentas tu idea con tus palabras y el asistente te propone **3 versiones** para que elijas (y puedes ajustarla o añadir algo).
   - **Aportarla:** si ya la tienes, la pegas.
   - Regla: una buena Visión cabe en **máximo 2 párrafos**.
5. **La entrevista (6 secciones)** — Te pregunta por las 6 partes de tu spec en rondas cortas, cada pregunta con su recomendación. Los nombres cambian según el dominio (ver tabla abajo).
6. **Revisión** — Cuando termina, verifica que nada se contradiga y te muestra todo para que lo revises.
7. **Resultado (emisión)** — Genera los archivos finales (la metodología que elegiste, o la "Biblia" si es creativo), los valida contra el formato de esa herramienta, y te da un mensaje de "entrega" con el siguiente paso concreto. En proyectos de código te recomienda si conviene o no una **matriz de riesgo** (opcional): qué puede salir mal en seguridad, en lo técnico y en el proyecto, y qué se hará para evitarlo; tú decides qué se acepta. También si quieres **observabilidad** (opcional): poder seguir paso a paso lo importante, como un pago o una venta, con el estándar OpenTelemetry, en cualquier lenguaje y sin frenar la aplicación. Si quieres, también te arma un plan de trabajo inicial ordenado por prioridades. Y si tu proyecto no usa ninguna de esas herramientas, el mismo kit puede **acompañarte mientras construyes**: ejecuta el plan tarea a tarea (verificando cada una), revisa los cambios según su riesgo real, actualiza la documentación por fase y convierte lo aprendido en reglas de tu proyecto. Para un cambio chico que no necesita spec completo, existe el **carril corto**: un plan de 1-3 fases y directo a construir.

---

## ¿Qué es cada cosa? (diccionario rápido)

- **Spec / especificación:** el documento que describe qué hay que construir, antes de construirlo.
- **Dominio:** el tipo de cosa que estás especificando (código o creativo).
- **Metodología (OpenSpec / Spec-Kit / SDD genérico):** el formato final del spec para proyectos de código. Son maneras distintas de organizar los mismos archivos. *SDD genérico* es la más simple.
- **Modo (nuevo / existente):** si partes de cero o de algo que ya existe.
- **Visión:** una o dos frases que dicen por qué existe el proyecto, qué problema resuelve y qué lo hace único.
- **Las 6 secciones:** las partes de tu spec. Según el dominio se llaman distinto:

  | # | Software | Novela | Serie de imágenes | Guion de video |
  |---|---|---|---|---|
  | 1 | Visión | Premisa y tema | Concepto visual | Logline |
  | 2 | Usuarios | Personajes y facciones | Sujetos consistentes | Personajes y voces |
  | 3 | Funcionalidades | Tramas y subtramas | Rasgos recurrentes | Beats / mensajes |
  | 4 | Flujos | Estructura narrativa | Línea de la serie | Fraccionamiento por partes |
  | 5 | Arquitectura | Mundo y escenarios | Guía de estilo | Formato y producción |
  | 6 | Requisitos no funcionales | Tono y estilo | Restricciones de producción | Restricciones |

- **Glosario / Canon:** la lista de términos importantes con su significado exacto. En obras creativas es la "biblia" (personajes, lugares, reglas) que evita tener que redefinir todo en cada capítulo o imagen.
- **Decisión irreversible (ADR):** una decisión difícil de cambiar después; el asistente la anota para no olvidarla.
- **Checkpoint:** el guardado que el asistente hace tras cada respuesta, antes de la siguiente pregunta.
- **Mapa del sistema (SYSTEM-MAP):** en proyectos existentes, la lista de lo que el asistente encontró en tu material, con la referencia exacta de dónde lo sacó.
- **Prioridad (P1/P2/P3):** qué es imprescindible (P1, el mínimo viable), qué es importante (P2) y qué es deseable (P3).
- **Programa / módulo:** en un proyecto grande, el programa es el conjunto y cada módulo una parte (Facturas, Clientes…) con su propio spec.
- **Edición y plan:** la edición decide qué módulos incluye tu producto; el plan, cuánto se puede usar y cuánto cuesta.
- **`.specfounder/`:** la carpeta donde se guarda tu avance (dentro de tu proyecto).
- **Biblia (`BIBLE.md` + `CANON.md`):** el resultado final de un proyecto creativo.
- **Handoff:** el mensaje final que le pasas a la siguiente IA/herramienta para que use tu spec como fuente de verdad.

---

## Preguntas frecuentes

**Se cerró la app / se cayó internet. ¿Perdí todo?**
No. Escribe `/retomar` (o vuelve a abrir el asistente): leerá tu avance y seguirá justo donde quedaste, sin repetir preguntas.

**¿Por qué me pide permiso para ejecutar `sesion.py guardar`?**
Es el guardado de tu avance: solo escribe en la carpeta `.specfounder/` de tu proyecto. Acéptalo y, si tu herramienta lo ofrece, marca que no vuelva a preguntar.

**No sé responder una pregunta.**
Cada pregunta trae una recomendación. Puedes aceptarla, o decir "no sé" y el asistente te propone una opción concreta.

**¿Tengo que elegir metodología si no soy técnico?**
Si dudas, elige **SDD genérico**. Después se puede convertir a otra sin reescribir nada.

**¿Esto escribe el código / la novela por mí?**
El trabajo principal es el **spec** (el plano): ese spec se usa para generar el código u obra con la herramienta que prefieras, con mucha menos confusión. Y si quieres, el mismo kit sigue ahí durante la construcción: te acompaña tarea a tarea (implementando y verificando cada una), revisa los cambios según su riesgo, mantiene la documentación al día y deja lo aprendido como reglas de tu proyecto para las próximas sesiones.

**¿Dónde quedan mis archivos?**
En tu proyecto: el avance en `.specfounder/` y, al final, los archivos del resultado (spec o Biblia) en la raíz.

**Ya tengo escrito lo que quiero construir (por ejemplo, un microservicio con las APIs que va a usar, sus estructuras y el flujo). ¿Igual me va a preguntar todo?**
No. Elige el modo **"nuevo, pero ya tengo material"**: pegas o señalas todo tu material, el asistente lo organiza (anotando de dónde salió cada dato), deriva la Visión para que la confirmes, y solo te pregunta lo que tu material no dice — típicamente qué pasa cuando una API falla, reintentos, seguridad de credenciales, prioridades y criterios de éxito. El resultado es el mismo spec de siempre, listo para pedir el desarrollo sobre ese documento.

**Mi proyecto es enorme (muchos módulos, varias versiones, planes…). ¿Cabe en una entrevista?**
No, y no hace falta. El asistente te propondrá trabajarlo **por módulos**: primero definen juntos lo que es común a todo (una sola vez) y después cada módulo en su propia sesión, el día que quieras. Al escribir `/retomar` verás qué módulos están listos y cuál conviene seguir. Varias personas pueden avanzar módulos distintos a la vez.

**¿Cómo le enseño el resultado a alguien que no usa estas herramientas?**
Pide "genera la documentación en HTML". Obtienes un archivo que se abre con doble clic en cualquier navegador, con todas las funcionalidades y un mapa de cómo se relacionan los módulos. Contiene todo tu spec: revisa con quién lo compartes.

**¿Puedo usarlo para algo que no está en la lista (un curso, un podcast, un juego)?**
Sí. Elige "otro" y el asistente arma un perfil a tu medida.

---

## ¿Por dónde empiezo ahora?

- Para **arrancar**: escribe `/iniciar` (o sigue [INICIAR.md](INICIAR.md) para instalar el comando, o [EMPEZAR-AQUI.md](EMPEZAR-AQUI.md) para copiar y pegar).
- Para **continuar** algo a medias: escribe `/retomar`.
- Para **entender más**: sigue preguntando aquí con `/ayuda`.
- Documentación completa: [README.md](README.md).
