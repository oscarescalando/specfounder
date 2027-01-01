---
spec_founder_version: "2.6.0"
session_id: "2026-12-30-facturador"
created_at: "2026-12-30T15:02:38Z"
updated_at: "2026-12-31T23:19:41Z"
domain: "software"
methodology: "generic-sdd"
project_mode: "nuevo"
project_name: "Facturador"
project_root: "."
scope: "programa"
phase: "emitido"
vision_mode: "generada"
current_section: 3
current_question_id: "ninguna"
sections:
  s1_vision: "completa"
  s2_actores: "completa"
  s3_elementos: "completa"
  s4_estructura: "completa"
  s5_forma: "completa"
  s6_restricciones: "completa"
glossary_terms: 14
adr_count: 1
---

# Sesión: Facturador

## Siguiente acción
> `empresas`, `clientes`, `usuarios` y `notificaciones` están cerrados y emitidos en docs/spec/, y la guía de diseño, en docs/DISENO.md (v0.2).
> Elegir módulo con `programa.py estado` (sf-programa, parte B). Recomendado: `registro` (de él dependen 21 módulos). Con el sí: `programa.py abrir registro` y empezar por S1.LOTE.

## Ramas abiertas (no impiden seguir)
- [ ] Base de datos: PostgreSQL recomendada por ADR-0001; la confirma el programador antes del plan.
- [ ] Contador: factura electrónica (DIAN), rangos de numeración y plazos de conservación, antes de cerrar impuestos, facturas y factura-electronica.
- [ ] Precios de los planes y costo del proveedor de la DIAN, antes de cerrar planes.

- [ ] Abogado o contador: protección de datos personales de los Clientes; contador: «Consumidor final» y qué conservar de un Cliente borrado.
- [ ] Abogado: si se puede conservar el nombre de quien borró su Cuenta.
- [ ] Planes: qué se le ofrece al Dueño en Pro al llegar a 20 usuarios (no hay Plan superior), al abrir planes.
- [ ] Programador: tarifa y proveedor de WhatsApp; si el número conectado se puede seguir usando en el teléfono de la Empresa.
- [ ] Abogado: horario y límites de los recordatorios de deuda (Ley 2300 de 2023), antes de cerrar cobros; guardar 5 años los mensajes a los Clientes (o el contador).
