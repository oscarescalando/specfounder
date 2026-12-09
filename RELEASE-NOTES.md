# Notas de versión — v2.3.0 (2026-12-09)

## 📢 Novedades
- **Entrevista por rondas:** hasta 4 preguntas respondibles por turno, cada una con "Mi recomendación:"; las aprobaciones (gates, lotes, Visión) van SIEMPRE solas. Checkpoint por ronda. 3-4× menos turnos sin agrupar descubrimiento dependiente.
- **Corte por fase:** cada fase cierra sesión de verdad, con la "Siguiente acción" exacta en `session.md`; nunca se sigue con el contexto saturado (~150k). El resume de la sesión siguiente arranca sin re-preguntar.
- **Intake registrado (`sf-solicitud`):** tu pedido original queda intocable en `.specfounder/solicitudes/`, se normaliza a prompt SDD y se aprueba contigo antes de la Visión o del mapeo. Lo que el agente proponga sin que lo hayas dicho queda marcado `[inferido]`.
- **El spec valida solo (G1):** `validar_spec.py` — 0 tokens — comprueba forma y completitud de forma binaria (Visión ≤ 2 párrafos, ≥ 2 criterios medibles, ≥ 1 módulo P1, error path por flujo, sin placeholders ni cabos sueltos, topes de tamaño). `sf-validate` lo corre primero; el checklist en prosa ya no está copiado.
- **Tablero vivo:** plan, sub-agentes con su costo, consultas y contexto del turno, en `.specfounder/TABLERO.md` — alimentado por hooks, **0 tokens del hilo**. El cronista (haiku) redacta el resumen para quien vuelve tras una pausa.
- **Doble barrera de commits (opcional `--con-barrera`):** mensajes Conventional Commits sin atribución de IA + escaneo del diff staged por secretos, bloqueados antes de que entren al repo.

## 🆙 Cómo actualizar
- `git pull` y revisa los cambios en [CHANGELOG.md](CHANGELOG.md).
- **Cambios de comportamiento de sesión:** las sesiones v2.2 en curso se retoman igual (los ids de ronda solo aplican a preguntas nuevas). Las reglas inviolables cambiaron: "una pregunta por turno" → rondas + aprobaciones solas.
- Re-instala en tus proyectos con `./scripts/install-claude-code.sh /ruta` para recibir tablero, cronista y gates; añade `--con-barrera` si quieres la barrera de commits.
- `python3 scripts/validar_kit.py` debe terminar en `PASS` (ahora 110 comprobaciones).

## 👥 Contribuidores
- Ing. Oscar Lobo
