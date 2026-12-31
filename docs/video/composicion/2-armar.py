#!/usr/bin/env python3
"""Incrusta tiempos, capturas y mapa SVG en composicion.html (autocontenido)."""
import base64, json
from pathlib import Path
A = Path(__file__).parent
img = {p.stem: "data:image/jpeg;base64,"+base64.b64encode(p.read_bytes()).decode() for p in sorted((A/"capturas").glob("*.jpg"))}
h = (A/"composicion.src.html").read_text()
for k, v in {"/*TIEMPOS*/": (A/"tiempos.json").read_text(), "/*IMAGENES*/": json.dumps(img), "/*MAPA*/": json.dumps((A/"capturas/mapa.svg").read_text())}.items(): h = h.replace(k, v)
(A/"composicion.html").write_text(h); print(len(h)//1024, "KB")
