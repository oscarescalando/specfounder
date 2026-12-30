---
spec_founder_version: "2.6.0"
session_id: "2026-12-30-notificaciones"
created_at: "2026-12-30T16:05:12Z"
updated_at: "2026-12-30T18:08:48Z"
domain: "software"                     # software | novela | serie-imagenes | guion-video | custom
methodology: "generic-sdd"                # openspec | github-spec-kit | generic-sdd | creative-bible (en creativo: siempre creative-bible)
project_mode: "nuevo"               # nuevo | nuevo-con-material | existente | re-spec-parcial | glosario-urgente
project_name: "Facturador · Notificaciones"
project_root: "."              # siempre "."; nunca la ruta del equipo
scope: "modulo"              # proyecto | programa (raíz de un proyecto grande) | modulo (.specfounder/modulos/<id>/)
phase: "emitido"            # seleccion | exploracion | vision | entrevista | cierre | emitido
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
glossary_terms: 14
adr_count: 1
---

# Sesión: Facturador · Notificaciones

## Siguiente acción
> Módulo cerrado, aprobado y emitido en docs/spec/notificaciones/. Manda el `session.md` de la raíz.

## Ramas abiertas
- [ ] Programador: tarifa oficial y proveedor de WhatsApp, pronto porque es P1; ¿el número conectado se puede seguir usando en el teléfono de la tienda? (no impide seguir)
- [ ] Abogado: horario y límites de los recordatorios de deuda, Ley 2300 de 2023 (no impide seguir)
- [ ] Contador o abogado: guardar 5 años los mensajes enviados a los Clientes (no impide seguir)

<!-- Este archivo es el CURSOR: manténlo pequeño y reescríbelo entero en cada checkpoint.
     El log de decisiones, contradicciones y notas vive en journal.md (solo-append). -->
