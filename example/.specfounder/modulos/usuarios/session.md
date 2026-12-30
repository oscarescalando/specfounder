---
spec_founder_version: "2.6.0"
session_id: "2026-12-30-usuarios"
created_at: "2026-12-30T15:50:24Z"
updated_at: "2026-12-30T16:01:16Z"
domain: "software"                     # software | novela | serie-imagenes | guion-video | custom
methodology: "generic-sdd"                # openspec | github-spec-kit | generic-sdd | creative-bible (en creativo: siempre creative-bible)
project_mode: "nuevo"               # nuevo | nuevo-con-material | existente | re-spec-parcial | glosario-urgente
project_name: "Facturador · Usuarios y permisos"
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
glossary_terms: 13
adr_count: 1
---

# Sesión: Facturador · Usuarios y permisos

## Siguiente acción
> Módulo cerrado y emitido. Elegir el siguiente desde la raíz (`programa.py estado`).

## Ramas abiertas (no impiden cerrar)
- [ ] `registro`, `notificaciones` y `planes` están sin especificar: al abrirlos, comprobar que encajan con este contrato.
