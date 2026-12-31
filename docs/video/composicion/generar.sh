#!/usr/bin/env bash
# Regenera el video completo. Requiere macOS (voz `say`), Chrome, ffmpeg, Node 22+ y Python con numpy.
set -euo pipefail
cd "$(dirname "$0")"; TMP="${1:-$(mktemp -d)}"; SAL=../specfounder-recorrido
python3 1-narracion.py "$TMP/voz" >/dev/null
python3 2-armar.py
node 3-render.mjs "$TMP/render" "${TRABAJOS:-6}"
python3 4-audio.py "$TMP/voz" "$TMP/render/sfx.json" "$TMP/mezcla.wav"
# Menos de 10 MB: es el tope de GitHub para adjuntar videos en cuentas gratuitas.
ffmpeg -y -loglevel error -i "$TMP/render/video.mp4" -i "$TMP/mezcla.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 28 -tune animation -pix_fmt yuv420p -c:a aac -b:a 112k -shortest -movflags +faststart "$SAL.mp4"
ffmpeg -y -loglevel error -ss 14.1 -i "$SAL.mp4" -frames:v 1 -q:v 3 "$SAL.jpg"
ffmpeg -y -loglevel error -i "$SAL.jpg" -i capturas/boton-play.png -filter_complex "overlay=108:690" -q:v 3 "$SAL-play.jpg"
ls -lh "$SAL"*
