---
id: "2026-12-30-facturador"
proyecto: "Facturador"
modo: "nuevo"
tipo_intake: "ingreso-libre"
estado: "aprobada"
fecha: "2026-12-30"
---

# Solicitud — Sistema de facturación para pequeñas empresas

## 1. Original textual (INTOCABLE — nunca se edita ni reordena)

> Código. Quiero hacer un sistema de facturación para venderlo a pequeñas empresas y que cada una lleve ahí su gestión. Muchos usuarios con distintos perfiles, que todo quede registrado, que cuando una empresa se registre se le cree su propia página, con planes, y pienso tener 4 versiones según el tipo de negocio. Van a ser más de 12 módulos.

## 2. Prompt normalizado

- **Dominio y modo:** software · proyecto nuevo, sin material escrito.
- **Qué es:** un sistema de facturación y gestión que se vende a pequeñas empresas; cada empresa lleva ahí su gestión.
- **Funcionalidades pedidas:**
  1. Muchos usuarios con distintos perfiles.
  2. Todo queda registrado.
  3. Al registrarse una empresa se crea su propia dirección. Ahí entran a trabajar sus usuarios, y ahí los clientes de esa empresa ven sus facturas y las pagan.
  4. Planes que las empresas pagan al dueño del sistema.
  5. Cuatro versiones según el tipo de negocio: Comercio (tiendas), Servicios (cobran por horas o proyectos), Restaurantes y Distribuidores (venden al mayor).
  6. Módulos (16): clientes, productos, facturas, cotizaciones, cobros, inventario, compras, proveedores, gastos, usuarios y permisos, reportes, impuestos, caja, mesas (Restaurantes), planes, notificaciones (correo y WhatsApp).
- **Resultado esperado:** un solo sistema para las cuatro versiones.
- **Restricciones dichas:** sin catálogo público. Comercio y Distribuidores llevan inventario; Restaurantes también, pero de ingredientes; Servicios no.
- **Por definir:** qué más cambia entre versiones.

## 3. Registro de ajustes

| Ajuste | Por qué |
|---|---|
| "su propia página" → "su propia dirección", con zona de trabajo y zona de facturas y pagos | aclarado en S0.Qa2 |
| "el cliente" (S0.Qa2) → "la empresa"; "sus clientes" → "los clientes de esa empresa" | la misma palabra nombraba a dos personas distintas; el término definitivo se fija en el glosario |
| "más de 12 módulos" → lista de 16 | enumerados en S0.Qa4 |
| "lo de los planes que me pagan a mí" → módulo "planes" | nombre corto |
| Restaurantes: inventario "por definir" → inventario de ingredientes | añadido por el usuario al aprobar: "Restaurantes también con inventario pero de ingredientes." |

## 4. Re-preguntas

| Pregunta (S0.Qa{n}) | Respuesta |
|---|---|
| S0.Qa1 Nombre del proyecto | "Facturador está bien por ahora." |
| S0.Qa2 Qué es "su propia página" | "Las dos: que el cliente entre a trabajar en su dirección y que también sus clientes puedan ver ahí sus facturas y pagarlas. Catálogo no." |
| S0.Qa3 Los 4 tipos de negocio y qué cambia | "Comercio (tiendas), Servicios (gente que cobra por horas o proyectos), Restaurantes y Distribuidores que venden al mayor. De acuerdo con un solo sistema. No tengo claro bien qué cambia, comercio y distribuidores llevan inventario, servicios no." |
| S0.Qa4 Módulos en mente | "clientes, productos, facturas, cotizaciones, cobros, inventario, compras, proveedores, gastos, usuarios y permisos, reportes, impuestos, caja, mesas para restaurantes, y lo de los planes que me pagan a mí. Ah, y notificaciones por correo y whatsapp." |

## 5. Aprobación y derivación

- **Aprobada por el solicitante:** sí · 2026-12-30
- **Deriva a:** sf-programa (proyecto grande: se propone tras la aprobación); si no, sf-vision
- **[inferido]**: nada
