#!/usr/bin/env python3
"""Mezcla: voz + música original sintetizada + efectos. Uso: 4-audio.py <voz> <sfx.json> <salida.wav>"""
import json, sys, wave
from pathlib import Path
import numpy as np
SR = 48000; A = Path(__file__).parent; T = json.loads((A/"tiempos.json").read_text()); N = int(T["duracion"]*SR); rng = np.random.default_rng(7)
voz = np.zeros(N)
for f in (f for e in T["escenas"] for f in e["frases"]):
    with wave.open(str(Path(sys.argv[1])/f["wav"])) as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2")/32768
    i = int(f["ini"]*SR); voz[i:i+len(x)] += x[:N-i]
act = np.abs(voz) > .02; voz *= .13/np.sqrt(np.mean(voz[act]**2)); voz = np.tanh(voz*1.15)/1.15
mus = np.zeros((N, 2)); hz = lambda m: 440*2**((m-69)/12); pulso = 60/84; comp = 4*pulso
def pon(b, t, x, pan=0.):
    i = int(t*SR); x = x[:max(0, N-i)]; b[i:i+len(x), 0] += x*np.sqrt((1-pan)/2); b[i:i+len(x), 1] += x*np.sqrt((1+pan)/2)
ACO = [(50, [57, 62, 66, 69]), (47, [54, 59, 62, 66]), (43, [55, 59, 62, 67]), (45, [52, 57, 61, 64])]
def colchon(n):
    d = comp+1.2; t = np.arange(int(d*SR))/SR; env = np.clip(t/1.0, 0, 1)*np.clip((d-t)/1.2, 0, 1)
    return sum(np.sin(2*np.pi*hz(n)*k*(1+dt)*t)*a for k, a in ((1, 1), (2, .25), (3, .08)) for dt in (-.0015, .0015))*env*.05
def pulsa(n):
    t = np.arange(int(.9*SR))/SR; return (np.sin(2*np.pi*hz(n)*t)+.3*np.sin(4*np.pi*hz(n)*t))*np.exp(-t*5.5)*np.clip(t/.004, 0, 1)*.075
cache = {}
m = lambda f, n: cache.setdefault((f.__name__, n), f(n))
for k in range(int(T["duracion"]/comp)+1):
    b, ns = ACO[k % 4]; t0 = k*comp
    for j, n in enumerate(ns): pon(mus, t0, m(colchon, n), (j-1.5)*.35)
    pon(mus, t0, m(colchon, b)*1.3)
    if k >= 2:
        for s, j in enumerate([0, 2, 1, 3, 2, 1, 3, 2]): pon(mus, t0+s*pulso/2, m(pulsa, ns[j]+12), .45*(-1)**s)
env = np.convolve(np.pad(np.abs(voz)[::480], 40, mode="edge"), np.ones(50)/50, "same")[40:-40]; duck = 1-.55*np.clip(np.interp(np.arange(N), np.arange(len(env))*480, env)/.05, 0, 1)
tt = np.arange(N)/SR; mus *= (duck*np.clip(tt/1.5, 0, 1)*np.clip((T["duracion"]-tt)/2.5, 0, 1))[:, None]
def efecto(k):
    if k == "tecla": t = np.arange(int(.025*SR))/SR; return rng.normal(size=len(t))*np.exp(-t*260)*.035
    if k == "clic": t = np.arange(int(.18*SR))/SR; return (np.sin(2*np.pi*880*t)+.6*np.sin(2*np.pi*1318*t))*np.exp(-t*26)*.06
    if k == "pop": t = np.arange(int(.12*SR))/SR; return np.sin(2*np.pi*(420*t+900*t*t))*np.exp(-t*34)*.07
    d = {"aire": .72, "paso": .3, "trazo": 1.0}[k]; t = np.arange(int(d*SR))/SR; x = rng.normal(size=len(t)); c = {"aire": 28, "paso": 14, "trazo": 6}[k]
    x = np.convolve(x, np.ones(c)/c, "same"); return x*np.sin(np.pi*t/d)**2*{"aire": .16, "paso": .07, "trazo": .03}[k]
sfx = np.zeros((N, 2))
for t, k in json.loads(Path(sys.argv[2]).read_text()): pon(sfx, max(0, t), efecto(k))
mix = voz[:, None]+mus*.6+sfx; mix *= .68/np.abs(mix).max()
with wave.open(sys.argv[3], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype("<i2").tobytes())
r = lambda x: 20*np.log10(np.sqrt(np.mean(x[act]**2))+1e-9); print(f"voz {r(voz):.1f} dB · música bajo la voz {r(mus.mean(1)*.6):.1f} dB")
