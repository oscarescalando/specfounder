#!/usr/bin/env python3
"""Genera la voz (macOS `say`), los tiempos por frase (tiempos.json) y los subtítulos (.vtt)."""
import json, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
AQUI = Path(__file__).parent; TMP = Path(sys.argv[1]); TMP.mkdir(parents=True, exist_ok=True)
g = json.loads((AQUI/"guion.json").read_text()); SR = 48000
ENTRADA, PAUSA, SALIDA = 0.75, 0.32, 0.7
def voz(txt, n):
    for k, v in sorted(g["pronunciacion"].items(), key=lambda x: -len(x[0])): txt = txt.replace(k, v)
    a, w = TMP/f"{n}.aiff", TMP/f"{n}.wav"
    subprocess.run(["say", "-v", g["voz"], "-r", str(g["velocidad"]), "-o", a, txt], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse", "-ar", str(SR), "-ac", "1", w], check=True)
    with wave.open(str(w)) as f: return f.getnframes()/SR
todas = [f.replace("|", "") for e in g["escenas"] for f in e["frases"]]
dur = list(ThreadPoolExecutor(4).map(lambda x: voz(x[1], f"f{x[0]:02}"), enumerate(todas)))
t = 0; escenas = []; i = 0
for e in g["escenas"]:
    ini = t; t += ENTRADA; fr = []
    for f in (x.replace("|", "") for x in e["frases"]):
        d = dur[i]; fr.append(dict(texto=f, ini=round(t, 3), fin=round(t+d, 3), wav=f"f{i:02}.wav")); t += d+PAUSA; i += 1
    t += SALIDA-PAUSA + (2.2 if e is g["escenas"][-1] else 0)
    t = round(t*g["fps"])/g["fps"]
    escenas.append(dict(id=e["id"], titulo=e["titulo"], transicion=e["transicion"], ini=round(ini, 4), fin=round(t, 4), frases=fr))
def trozos(f, crudo):
    """Los cortes de subtítulo van marcados con «|» en el guion; el tiempo se reparte por longitud."""
    out = [x.strip() for x in crudo.split("|")]; tot = sum(map(len, out)); a = f["ini"]; r = []
    for o in out:
        b = a+(f["fin"]-f["ini"])*len(o)/tot; r.append([round(a, 3), round(b, 3), o]); a = b
    r[-1][1] = round(r[-1][1]+.25, 3); return r
crudas = [f for e in g["escenas"] for f in e["frases"]]
subs = [s for f, c in zip([f for e in escenas for f in e["frases"]], crudas) for s in trozos(f, c)]
(AQUI/"tiempos.json").write_text(json.dumps(dict(fps=g["fps"], duracion=t, escenas=escenas, subs=subs), ensure_ascii=False, indent=1))
h = lambda x, c: f"{int(x//3600):02}:{int(x//60%60):02}:{int(x%60):02}{c}{int(round(x%1*1000))%1000:03}"
base = AQUI.parent/"specfounder-recorrido"
base.with_suffix(".vtt").write_text("WEBVTT\n\n"+"\n".join(f"{h(a,'.')} --> {h(b,'.')}\n{x}\n" for a, b, x in subs))
print(f"{t:.1f}s")
for e in escenas: print(e["id"], round(e["ini"]*30), round(e["fin"]*30), [round(f["ini"]-e["ini"], 1) for f in e["frases"]], round(e["fin"]-e["ini"], 1))
print(max(len(s[2]) for s in subs)); [print(s) for s in subs]
