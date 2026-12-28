"""Prepara los reels de Remotion "Tu primera jersey dice tu edad" (27 dic 2026): EDAD=barca (por omisión) o EDAD=madrid.
Escribe en remotion/: public/edad/audio.wav (voz + efectos), public/edad/frenzy/*.webp (Frenzy hablando, un cuadro por cuadro) y src/edad.json (tiempos).
Uso: python3 edad_prep.py   y luego   cd ../remotion && npx remotion render Edad ../ads/out/edad/edad-barca.mp4 && cd ../ads && python3 musicar.py edad_prep
"""
import json
import os
import shutil
from multiprocessing import Pool
import numpy as np
from PIL import Image
EQ = os.environ.get("EDAD", "barca")
os.environ.setdefault("FRENZY_VERSION", {"barca": "barcelona"}.get(EQ, EQ))
import frenzy as fz
import kinetic as K

V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + {"barca": "edad/"}.get(EQ, f"edad_{EQ}/")
R = K.HERE + "../remotion/"
CARPETA = {"barca": "edad"}.get(EQ, f"edad_{EQ}")
D = R + f"public/{CARPETA}/"
FOTOS = {"barca": (3, 4), "madrid": (2, 4, 6)}[EQ]        # frases en las que sale el círculo con el detalle
POSES = ["sorpresa", "guino", "saluda", "sorpresa", "piensa", "guino", "sorpresa", "saluda"]
GAP = (.55, .75, .75, .75, .75, .75, .6)
FPS = 30


def cuadro(a):
    k, pose, o = a
    im = Image.fromarray(K.frenzy_sprite(pose, o, k))
    im.resize((640, 1137), Image.LANCZOS).save(D + f"frenzy/{k:04d}.webp", quality=88, method=2)


def escenas():
    """Formato de musicar.py: (tomas, voces, efectos, total, None)."""
    wavs = [V + f"l{i}.wav" for i in range(8)]
    dur = [len(fz.envelope(w, FPS)) / FPS for w in wavs]
    st = [.12]
    for d, g in zip(dur, GAP):
        st.append(round(st[-1] + d + g, 3))
    fin = round(st[7] + dur[7] + 2.2, 2)
    cues = [(t - .15, "whoosh") for t in st[1:]] + [(t + .75 * d, "hit") for t, d in zip(st[1:7], dur[1:7])] \
        + [(st[i] + 1.15, "pop") for i in FOTOS]
    return [], list(zip(st, wavs)), cues, fin, dur


if __name__ == "__main__":
    _, voces, cues, fin, dur = escenas()
    st, wavs = map(list, zip(*voces))
    n = int(fin * FPS)
    env = np.zeros(n + 60, np.float32)
    for t, w in zip(st, wavs):
        e = fz.envelope(w, FPS)
        i = int(t * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e)
    shutil.rmtree(D + "frenzy", ignore_errors=True)
    os.makedirs(D + "frenzy")
    pose = [POSES[max([i for i, t in enumerate(st) if k / FPS >= t - .1] or [0])] for k in range(n)]
    with Pool(4) as p:
        p.map(cuadro, [(k, pose[k], float(env[k])) for k in range(n)], chunksize=20)
    K.mix(voces, cues, fin, D + "audio.wav", vol=0)
    json.dump(dict(st=st, dur=[round(x, 3) for x in dur], n=n), open(R + f"src/{CARPETA}.json", "w"))
    print(n, "cuadros", fin, "s")
