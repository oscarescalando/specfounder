# Video: recorrido por SpecFounder

[`specfounder-recorrido.mp4`](specfounder-recorrido.mp4) explica en 3:22 cómo instalar el kit, crear un proyecto, usar los comandos, entender las carpetas y leer la documentación HTML. Tiene narración en español latino y subtítulos en pantalla.

| Archivo | Para qué |
|---|---|
| `specfounder-recorrido.mp4` | El video: 1920×1080, 30 fps, H.264 + AAC |
| `specfounder-recorrido.jpg` | Portada para el reproductor (`poster`) |
| `specfounder-recorrido-play.jpg` | Portada con botón de play, para enlazarlo |
| `specfounder-recorrido.vtt` | Los mismos subtítulos como texto, para buscadores y lectores de pantalla |
| `composicion/composicion.html` | La composición: ábrela en el navegador para reproducirla o recorrerla |

Para incrustarlo en una página:

```html
<video src="docs/video/specfounder-recorrido.mp4" poster="docs/video/specfounder-recorrido.jpg" controls width="100%"></video>
```

GitHub no reproduce los `.mp4` del repositorio: solo ofrece descargarlos. Por eso el README enlaza la portada a [jsDelivr](https://cdn.jsdelivr.net/gh/oscarescalando/specfounder@main/docs/video/specfounder-recorrido.mp4), que sirve el archivo de la rama `main` y lo abre en el reproductor del navegador. Tras cambiar el video, jsDelivr puede tardar en mostrar la versión nueva.

Para que se reproduzca dentro del propio README, arrastra el `.mp4` al editor del README en github.com y usa el enlace que genera. El archivo pesa menos de 10 MB para caber en ese límite.

## Escenas

| Tiempo | Escena | Transición de entrada |
|---|---|---|
| 0:00 | El problema | — |
| 0:14 | Qué puedes crear | Barrido lateral |
| 0:24 | Paso 1: instalar | Empuje vertical |
| 0:38 | Tres comandos | Barrido lateral |
| 0:50 | Paso 2: crear el proyecto | Empuje vertical |
| 1:06 | Visión y entrevista | Barrido lateral |
| 1:23 | Proyecto existente | Barrido lateral |
| 1:35 | Carpeta de trabajo | Empuje vertical |
| 1:54 | Paso 3: emitir | Barrido lateral |
| 2:13 | Documentación HTML | Acercamiento a ventana |
| 2:39 | Proyectos grandes y extras | Barrido lateral |
| 2:52 | Paso 4: construir | Empuje vertical |
| 3:07 | Resumen | Trazo de plano |

## Cambiarlo

1. Edita `composicion/guion.json` (texto, voz, velocidad y pronunciación; `|` corta un subtítulo) o `composicion/composicion.src.html` (imagen).
2. Ejecuta `docs/video/composicion/generar.sh`. Los tiempos de cada escena se ajustan solos a la voz.

`composicion.html`, `tiempos.json` y el `.vtt` son generados: no los edites a mano. Las capturas y el mapa salen de `example/docs/especificacion.html` y de la guía de componentes del ejemplo.

La voz es Paulina, de macOS. Antes de un uso comercial, revisa la licencia de las voces del sistema de Apple o graba otra voz con el mismo guion.
