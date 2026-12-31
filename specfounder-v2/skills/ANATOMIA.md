# Anatomía de una skill sf-*

> Convención al escribir o editar skills de SpecFounder. La aplica `scripts/validar_kit.py` (tope de líneas, descripción, enlaces). El principio: **lo que un paso necesita para ejecutarse se queda en el paso; el detalle y el porqué van a la referencia.**

## Formato

```markdown
---
name: sf-nombre            # = nombre de la carpeta (lo valida validar_kit.py)
description: <qué hace + Úsala cuando…>   # ≤ 300 caracteres; es su LÍNEA DE TRIGGER
---

# sf-nombre — <qué resuelve en una línea>

<2-4 líneas de contexto: el problema que resuelve y por qué así>

## Pasos (en orden)
1. …

## Salida
<formato exacto de lo que produce>

## Paradas
<cuándo NO continuar: condiciones que devuelven el control al hilo>
```

## Reglas

1. **Presupuesto:** objetivo ≤ 80 líneas; tope duro 120 (`validar_kit.py`). Si no cabe, es señal de que hay una referencia o un script dentro.
2. **Descripción = trigger.** Debe decir qué hace y en qué situación se invoca. Una skill sin trigger claro es peso muerto: el modelo nunca la cargará. El texto de la descripción se paga SIEMPRE (presupuesto always-on de `validar_kit.py`, ≤ 9,5 KB en total).
3. **`references/` para convenciones y tablas largas** — título + qué es + **por qué** + ejemplos bien/mal. Toda referencia enlazada desde el `SKILL.md`; ninguna suelta (lo valida `validar_kit.py`).
4. **`scripts/` para lo determinista.** Lo que un script puede comprobar no se escribe como prosa (RENDIMIENTO.md §8).
5. **Una convención compartida vive en UN solo lugar.** Si dos skills necesitan la misma regla, vive en una y la otra enlaza (`../otra-skill/references/convencion.md`).
6. **Rutas relativas `../../`** apuntan a la raíz de `specfounder-v2/` (el instalador las reapunta con `sed`).
7. **Estado siempre fuera:** una skill nunca guarda estado propio; el checkpoint lo hace `sf-checkpoint` (`sesion.py guardar`) contra `.specfounder/` según `../persistence/STATE-SCHEMA.md`.
