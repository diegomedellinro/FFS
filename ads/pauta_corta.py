"""Anuncio pagado corto (unos 12 s) para mensajes de Instagram: la oferta "3 jerseys por $1,600" desde el primer cuadro (28 dic 2026).

Prueba contra pauta3x2.py (28 s): ahí la gente ve 5 s en promedio. Usa sus mismos recortes de la tienda ($PAUTA/v).
Cierra con "dime qué equipo buscas" para que el mensaje llegue con equipo. En pauta va sin cierre_ff, para no alargarlo.
Zona segura de Reels/Stories: lo importante entre y=270 y y=1250. Uso: python3 pauta_corta.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import kinetic as K
from kinetic import El, badge, FPS, HERE
from madrid import cinta
from pauta3x2 import BIG, BLA, fondo, jersey, tachado
import tipos
from tipos import dur
import frenzy as fz

V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "pauta_corta/"
tipos.V = V
P = [dict(mil=1.55), dict(llevas=.76), dict(numero=1.02, costo=1.38), dict(dime=.82, equipo=1.16)]
GAP = (.4, .4, .45)


def escenas():
    wavs = [V + f"l{i}.wav" for i in range(4)]
    ST = [.1]
    for i, g in enumerate(GAP):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = round(ST[3] + dur(3) + 1.5, 2)
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D = ST

    def p(i, k):
        return ST[i] + P[i][k]
    L, R, U, Dn = (-700, 0), (700, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    lento = dict(dur=.35, depth=0)
    fijo = dict(float_=6, depth=0)

    def sh(t0, t1, pose, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, ver="barcelona", bg=fondo, els=els, **{**dict(fs=.70, dy=430, cam=[(0, 1, 540, 960)]), **kw})
    cr, me, ba, am, ka = (jersey(n, w) for n, w in (("cr2", 500), ("me2", 500), ("ba1", 540), ("am1", 520), ("ka1", 520)))
    g = .12
    shots = [
        # cuadro 1 ya trae todo: jerseys, "3 JERSEYS" y el precio de antes
        sh(0, B - g, "sorpresa", [
            El(cr, 225, 1040, -1, rot=7, **fijo), El(me, 855, 1040, -1, rot=-7, **fijo), El(ba, 540, 1080, -1, **fijo),
            El(BIG("3 JERSEYS", 330, sy=1.0), 540, 370, -1, **fijo),
            El(tachado("$2,400", 170), 540, 640, -1, t1=p(0, "mil"), depth=0),
            El(BIG("$1,600", 270, gold=True, sy=1.0), 540, 645, p(0, "mil"), **top)], dy=590),
        sh(B - g, C - g, "guino", [
            El(am, 260, 900, B - g, frm=L, rot0=25, rot=7, dur=.4, **fijo), El(ka, 820, 900, B, frm=R, rot0=-25, rot=-7, dur=.4, **fijo),
            El(BLA("PAGAS 2", 330), 540, 400, B - g, t1=p(1, "llevas") - .05, **top),
            El(ba, 540, 960, p(1, "llevas"), frm=(0, -900), s0=1.2, dur=.4, **fijo),
            El(BIG("TE LLEVAS 3", 330, gold=True, sy=1.0), 540, 400, p(1, "llevas"), **top)], dy=470),
        sh(C - g, D - g, "saluda", [
            El(cr, 270, 990, C - g, frm=L, rot0=25, rot=6, dur=.4, **fijo), El(me, 810, 990, C, frm=R, rot0=-25, rot=-6, dur=.4, **fijo),
            El(BLA("TU NOMBRE", 280), 540, 370, C, **top),
            El(BIG("Y TU NÚMERO", 270, gold=True, sy=1.0), 540, 585, p(2, "numero"), frm=L, **lento),
            El(badge("SIN COSTO", 520, 130, 88), 540, 1290, p(2, "costo"), frm=Dn, **lento)], dy=640),
        sh(D - g, fin, "saluda", [
            El(cinta("toca el botón y dime", 88), 540, 300, D - g, frm=U, **lento),
            El(BIG("¿QUÉ EQUIPO", 300, sy=1.0), 540, 500, D + .05, **top),
            El(BIG("BUSCAS?", 330, gold=True, sy=1.0), 540, 755, p(3, "equipo"), frm=R, **lento),
            El(badge("ENVÍO GRATIS A TODO MÉXICO", 780, 100, 60), 540, 950, p(3, "equipo") + .6, frm=Dn, **lento),
            El(cinta("3x2 hasta el 25 de enero", 50), 540, 1060, p(3, "equipo") + .9, frm=Dn, **lento)], fs=.86, dy=420),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]] + [(p(0, "mil"), "hit"), (p(1, "llevas"), "hit")]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (300, 533), interpolation=cv2.INTER_AREA)
               for t in map(float, sys.argv[-1].split(","))]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 6)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)])).save(V + "hoja.jpg")
        print(fin, [x["t0"] for x in s])
    else:
        K.make(escenas, HERE + "out/pauta/pauta-corta-frenzy.mp4")
