<!-- La rellena `tareas.py pr [N]` con las tareas hechas de la fase. La primera línea es el título del
     PR y también el del commit de merge/squash. Lo que va entre < > lo completa quien abre el PR. -->
{{titulo}}

## Qué cambia

{{tareas}}

## Trazabilidad

| Tarea | Spec | Prueba |
|---|---|---|
{{traza}}

## Verificación

- Comando y resultado: <salida de la verificación única del proyecto>
- Riesgo del diff: <nivel de clasificar_riesgo.py>

## Queda fuera

{{pendientes}}

## Antes de fusionar

- [ ] La verificación pasa sobre la rama actualizada
- [ ] No quedan hallazgos bloqueantes de la revisión
- [ ] Migraciones y configuración nuevas: anotadas, con su vuelta atrás
