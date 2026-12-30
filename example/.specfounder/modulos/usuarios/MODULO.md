---
id: usuarios
nombre: "Usuarios y permisos"
prioridad: P1
ediciones: [todas]
depende_de: [empresas, registro, notificaciones]                 # `id?` = opcional: se usa solo si la edición incluye ese módulo
---

# Usuarios y permisos

<!-- Contrato público del módulo: lo único que leen los demás. ≤ 60 líneas.
     El estado no se escribe: lo calcula programa.py desde session.md y TASKS.md. -->

## Resumen
Quién entra en cada Empresa y qué puede hacer: Cuentas, Usuarios, invitaciones, perfiles, Aparatos autorizados y sesiones.

## Expone
<!-- Lo que otros módulos pueden usar. - **nombre corto**: qué entrega -->
- **usuario actual**: quién está usando el sistema, en qué Empresa y con qué perfiles, o si es un Administrador de Facturador, sin Empresa
- **crear la Cuenta**: nombre y Google, o contraseña y correo confirmado; la usa también empresas al registrar una
- **perfiles**: si un Usuario puede hacer una acción, según la tabla de perfiles de PROGRAMA.md; con varios perfiles, los permisos se suman. Cómo se usa: T-17
- **usuarios que cuentan**: cuántos Usuarios e invitaciones pendientes gastan tope; no cuentan un Contador sin otro perfil, los Usuarios en pausa ni la invitación de un traspaso o de quien ya cuenta
- **usuarios de sobra**: quién sigue y quién queda en pausa al bajar de plan o no pagar (T-7)
- **tope de usuarios**: planes le dice cuántos caben, si la Empresa tiene el Extra de mesas y cuándo cambian; usuarios lo aplica al invitar, aceptar, dar de alta o cambiar perfiles
- **trabajo abierto**: caja y mesas le dicen qué tiene abierto cada Usuario; usuarios lo avisa antes de quitarle el acceso
- **nombre de quien lo hizo**: el nombre de un Usuario, también si ya no tiene acceso o borró su Cuenta
- **Dueños y Administradores**: quiénes lo son en una Empresa, sin los que tienen el acceso en pausa, para avisarles (T-17)
- **volver a comprobar**: pide otra vez la contraseña o Google antes de algo delicado
- **cambiar el correo de un Dueño**: solo para el Administrador de Facturador y solo si es el único Dueño; con motivo, registrado y con avisos

## Consume
<!-- - id-del-modulo: **nombre corto** — para qué (si es opcional, qué pasa sin él) -->
- empresas: **empresa** — a qué Empresa pertenece cada Usuario
- empresas: **estado de la Empresa** — si está cerrada, solo entra un Dueño, y solo para recuperarla o descargar sus datos
- empresas: **partes disponibles** — si la Versión trae mesas, para ofrecer el perfil Mesero o dejarlo en pausa
- empresas: **anuncios** — al registrarse una Empresa, quien la registra es su primer Dueño; al borrarla, se borran sus Usuarios
- empresas: **petición de datos** — entrega y borra los Usuarios de la Empresa; las Cuentas no, son de cada persona
- registro: **guardar un cambio** — altas, perfiles, accesos, aparatos y sesiones
- notificaciones: **enviar un correo** — invitaciones, contraseña olvidada y avisos a los Dueños
- notificaciones: **avisar al equipo** — a quien invitó y a los Dueños, si alguien acepta una invitación y ya no hay sitio en el Plan

## Entidades
<!-- Datos de los que este módulo es dueño; nadie más los modifica. - **Término del glosario** -->
- **Cuenta**
- **Usuario** (sus perfiles y su invitación)
- **Número secreto**
- **Aparato autorizado**
