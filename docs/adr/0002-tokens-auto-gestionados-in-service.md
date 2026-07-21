# ADR-0002 — Tokens auto-gestionados in-service

- **Estado:** Aceptado
- **Fecha:** 2026-07-09
- **Sección:** S2/S5 Autenticación

## Contexto
El servicio es consumido por **servicios internos** y por un **sistema externo**, y requiere validar el origen y controlar el abuso (SC-4). No se mencionó un IdP/gateway central existente.

## Decisión
El **ciclo de vida del token** (crear, registrar consumidor, asignar vigencia, revocar, validar) lo **gestiona el propio microservicio** en una superficie admin propia (tabla de tokens), con **un token por consumidor** y **vigencia** (fecha de vencimiento). La superficie `/admin/tokens` se protege con **master credential (env) + sólo red interna**; el consumidor externo sólo usa su token de consumo en `GET /debt`.

## Consecuencias
- **+:** autocontenido; control directo de vigencia/revocación por consumidor; soporta rate-limit y blacklist por consumidor.
- **−:** el servicio asume la responsabilidad de gestionar credenciales (rotación, almacenamiento hasheado, revocación inmediata).
- **Reversibilidad:** baja — migrar después a un IdP/gateway externo implica refactor de auth y migración de tokens.
