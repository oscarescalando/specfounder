---
spec_founder_version: "2.6.0"
session_id: "2026-12-30-clientes"
created_at: "2026-12-30T15:25:11Z"
updated_at: "2026-12-30T15:42:57Z"
domain: "software"                     # software | novela | serie-imagenes | guion-video | custom
methodology: "generic-sdd"                # openspec | github-spec-kit | generic-sdd | creative-bible (en creativo: siempre creative-bible)
project_mode: "nuevo"               # nuevo | nuevo-con-material | existente | re-spec-parcial | glosario-urgente
project_name: "Facturador · Clientes"
project_root: "."              # siempre "."; nunca la ruta del equipo
scope: "modulo"              # proyecto | programa (raíz de un proyecto grande) | modulo (.specfounder/modulos/<id>/)
phase: "emitido"             # seleccion | exploracion | vision | entrevista | cierre | emitido
vision_mode: "derivada"                # generada | aportada | derivada (vacío hasta definir la Visión)
current_section: 6             # 0 = en selección; luego 1..6
current_question_id: "ninguna"        # p.ej. S1.Q1 · S2.LOTE (confirmación por lotes)
sections:                      # claves fijas; la etiqueta de cada una depende del perfil de dominio
  s1_vision: "completa"
  s2_actores: "completa"
  s3_elementos: "completa"
  s4_estructura: "completa"
  s5_forma: "completa"
  s6_restricciones: "completa"
glossary_terms: 9
adr_count: 1
---

# Sesión: Facturador · Clientes

## Siguiente acción
> Módulo cerrado y emitido. En una sesión nueva, elegir módulo con `programa.py estado` (recomendado: `registro`).
> Al cerrar `registro` y `usuarios`, comprobar que ofrecen lo que `clientes` consume.

## Ramas abiertas
- (ninguna; lo pendiente del contador o de un abogado está en Supuestos y no frena el cierre)
