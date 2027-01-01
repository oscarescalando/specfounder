# Integración — Claude Code

Claude Code es el harness de referencia de SpecFounder: soporta comandos, skills y sub-agentes nativos. La arquitectura correcta aquí es la **invertida**:

- **El hilo principal conduce la sesión** (vía `/iniciar`, que carga `core/coordinator.md`): selección, Visión, entrevista grill-me, glosario y vigilancia de ADRs son **interactivos**, y en Claude Code un sub-agente no puede conversar con el usuario (recibe un encargo y devuelve un informe final) ni invocar a otros sub-agentes. Por eso el "coordinator" **no se instala como sub-agente**.
- **Los sub-agentes hacen el trabajo batch**: explorar código en paralelo (`sf-explorer`), verificar afirmaciones (`sf-verifier`) y emitir artefactos (`sf-emitter`). Cada uno corre en su propia ventana de contexto — el código crudo que leen **nunca entra al hilo de la entrevista**, que es de donde sale el ahorro real de tokens (ver [`../RENDIMIENTO.md`](../RENDIMIENTO.md)).

## Instalación automática (recomendada)

Desde la raíz de este repo:

```bash
./scripts/install-claude-code.sh /ruta/a/tu/proyecto
```

El script instala en el proyecto objetivo:
- `.claude/specfounder/` — material de referencia (core, agents, monolith, domains, methodologies, persistence, RENDIMIENTO, AYUDA) con su estructura interna intacta.
- `.claude/commands/` — `/iniciar`, `/retomar`, `/ayuda` (con el frontmatter correcto, apuntando a la copia instalada).
- `.claude/agents/` — los 10 sub-agentes `sf-*` con `model`, `tools` y `maxTurns` propios (reparto en [`../RENDIMIENTO.md`](../RENDIMIENTO.md) §6).
- `.claude/skills/` — las skills `sf-*` con rutas ajustadas (catálogo en [`../REFERENCIA.md`](../REFERENCIA.md)).
- `.claude/specfounder/scripts/` — los scripts deterministas (guardado de la sesión, gates, tareas, programa, HTML, tablero).
- Un puntero en el `CLAUDE.md` del proyecto.

Después, abre Claude Code en el proyecto y escribe `/iniciar`.

### Barrera de commits (opcional)

```bash
./scripts/install-claude-code.sh /ruta/a/tu/proyecto --con-barrera
```

Cada commit se revisa con los hooks de git (`.githooks/commit-msg` y `.githooks/pre-commit`), que valen para cualquier persona o herramienta, y con un hook de Claude Code, que actúa antes de que Claude ejecute la orden y cubre también `--no-verify`.

- **Mensaje:** Conventional Commits y sin atribución de IA.
- **Contenido:** frena claves privadas, claves de AWS, tokens, JWT, archivos `.env` y contraseñas o claves de 16 caracteres o más escritas junto a su nombre. Es una red de seguridad: no reconoce todos los secretos posibles.
- **Valores de ejemplo:** añade `# ejemplo` en la misma línea. Una clave privada o un token con forma real se frenan siempre; si son de prueba, haz tú ese commit con `--no-verify`.
- **En cada clon:** git no copia esta configuración. Actívala con `git config core.hooksPath .githooks`.
- **Si la instalaste con la v2.7.1 o una anterior:** repite el comando con `--con-barrera` para actualizarla.

## Instalación manual (si prefieres controlar cada pieza)

1. **Comandos** → copia [`../comandos/iniciar.claude-code.md`](../comandos/iniciar.claude-code.md), [`retomar.claude-code.md`](../comandos/retomar.claude-code.md) y [`ayuda.claude-code.md`](../comandos/ayuda.claude-code.md) a `.claude/commands/` como `iniciar.md`, `retomar.md`, `ayuda.md`. ⚠️ El frontmatter (`---`) debe quedar como lo **primero** del archivo — si algo lo precede, Claude Code no reconoce la descripción ni el `model:`.

2. **Sub-agentes (solo los no interactivos)** → crea en `.claude/agents/` un archivo por sub-agente, con frontmatter + el contenido del archivo correspondiente de `../agents/`:

   | Sub-agente | Fuente | `model:` | `tools:` | Por qué este modelo |
   |---|---|---|---|---|
   | `sf-explorer` | `explorer.md` | `sonnet` | Read, Grep, Glob, Bash | Lectura de contexto grande; no requiere el modelo de razonamiento máximo. |
   | `sf-verifier` | `verifier.md` | `inherit` | Read, Grep, Glob, Bash | Refutar exige juicio: hereda el modelo de la sesión. |
   | `sf-analista-riesgos` | `analista-riesgos.md` | `inherit` | Read, Grep, Glob, Write, Edit, Bash | Calificar riesgos es juicio. Solo se lanza si se aplica la matriz de riesgo. |
   | `sf-emitter` | `emitter.md` | `haiku` | Read, Grep, Glob, Write, Edit, Bash | Relleno de plantillas casi determinista. |

   ```markdown
   ---
   name: sf-explorer
   description: Explorador de dimensión de SpecFounder (solo lectura). Lo lanza sf-map en paralelo; devuelve afirmaciones con evidencia archivo:línea.
   model: sonnet
   tools: Read, Grep, Glob, Bash
   ---
   <contenido de specfounder-v2/agents/explorer.md>
   ```

   > **No instales** `interviewer`, `vision-generator`, `glossarist` ni `architect-adr` como sub-agentes: son **sombreros del hilo principal** (así lo documentan sus propios archivos). Un "entrevistador" sub-agente no puede hacer una entrevista: no ve la conversación ni puede esperar respuestas.

3. **Skills** → copia las carpetas de `specfounder-v2/skills/` a `.claude/skills/` y cambia en ellas `../../` por `../../specfounder/`. Los scripts de `scripts/` van a `.claude/specfounder/scripts/`.

   > **Modelo de las skills:** corren en el modelo de quien las invoca salvo que declaren `model` en su frontmatter. Las del kit no lo hacen: las que cuestan delegan en un sub-agente que sí lo declara.

4. **Material de referencia** → copia `domains/`, `methodologies/` y `persistence/` a `.claude/specfounder/` (o deja el repo clonado accesible) para que el coordinator cargue el perfil de dominio y el adaptador **perezosamente** (solo el activo, solo cuando toca).

5. **CLAUDE.md** → añade el puntero:
   ```markdown
   ## SpecFounder v2
   Para crear/retomar el spec usa /iniciar (o /retomar). El estado vive en .specfounder/.
   La sesión la conduce el hilo principal; sf-explorer/sf-verifier/sf-emitter hacen el trabajo batch.
   ```

## Uso

- **Iniciar:** `/iniciar` — pregunta el dominio (código o creativo), luego —si es código— la metodología, y el modo. En modo existente lanza `sf-map` (exploradores en paralelo) antes de entrevistar.
- **Guardado:** tras cada respuesta, Claude ejecuta `sesion.py guardar`. La primera vez Claude Code te pide permiso: elige la opción de no volver a preguntar y el resto de la entrevista no se interrumpe. En proyectos por módulos lo pide una vez por módulo.
- **Aviso de respuesta sin guardar:** si la última respuesta no ha llegado a disco, un hook se lo dice a Claude antes de la siguiente pregunta o al terminar el turno. Actúa solo en la conversación que lleva la entrevista.
- **Retomar tras caída:** `/retomar` — `sesion.py retomar` lee `.specfounder/session.md` + journal y continúa donde quedó.
- **Ayuda:** `/ayuda` — guía de solo lectura (corre en `haiku`).
- **Permisos:** el agente necesita escribir en `.specfounder/`; los exploradores/verificador solo leen.

## Notas
- Si el proyecto es un repositorio, el agente pregunta al empezar si **versionar `.specfounder/` en git** (recomendado en equipos: la sesión sobrevive a cambios de máquina) o ignorarla. No es un default; es una decisión.
- Los artefactos finales que emite `sf-emitter` sí se versionan siempre.
