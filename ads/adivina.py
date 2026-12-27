"""Reel de Frenzy: "¿Adivinas la jersey con un solo pedacito?" (27 dic 2026).

Reto de adivinar: 3 pedazos de jersey en una lupa, de fácil a casi imposible, con cuenta regresiva. La 1 y la 2 se revelan;
la 3 NO, para que la gente comente (respuesta: Jersey PSG Quinta Jordan 25/26, espalda). Todas de la tienda, $800:
Retro Francia 1998 Zidane, Chivas Tercera 26/27 y PSG Quinta Jordan 25/26. Para otra parte: cambiar PIEZAS, reveladas y voz.
Uso: python3 adivina.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, badge, cutout, FPS, HERE
from messi import fit
from madrid import cinta
from pauta3x2 import fondo, BLA
import tipos
from tipos import dur
import frenzy as fz

V = tipos.V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "adivina/"
P = [dict(pedazo=1.6), dict(tercera=.74, imp=1.46), dict(facil=1.16, ya=1.6), dict(noventa=1.0, zidane=2.15), dict(piensa=.74),
     dict(chivas=.44, negra=1.18), dict(tres=.6, no=1.38), dict(comenta=.05, amigo=.9)]
ROJO = (226, 26, 40)


def BIG(*a, **k):
    return fit(K.BIG(*a, **k), 960)


def lupa(n, w):
    """Pedazo n dentro de un círculo con aro blanco y rojo."""
    im = Image.open(HERE + f"src/adivina{n}.jpg").convert("RGB")
    q = min(im.size)
    im = im.crop(((im.width - q) // 2, (im.height - q) // 2, (im.width + q) // 2, (im.height + q) // 2)).resize((w * 2, w * 2), Image.LANCZOS)
    o = Image.new("RGBA", (w * 2 + 120, w * 2 + 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    d.ellipse([0, 0, w * 2 + 119, w * 2 + 119], fill=ROJO + (255,))
    d.ellipse([26, 26, w * 2 + 93, w * 2 + 93], fill=(255, 255, 255, 255))
    m = Image.new("L", (w * 2, w * 2), 0)
    ImageDraw.Draw(m).ellipse([0, 0, w * 2 - 1, w * 2 - 1], fill=255)
    o.paste(im, (60, 60), m)
    return np.array(o.resize((w + 60, w + 60), Image.LANCZOS))


def cuenta(t, x=880, y=930, paso=.65):
    """3, 2, 1 sobre la orilla de la lupa."""
    out = []
    for i, s in enumerate("321"):
        e = El(badge(s, 190, 190, 150), x, y, t + i * paso, t1=t + (i + 1) * paso, s0=1.5, dur=.16, depth=0)
        e.corte = True
        out.append(e)
    return out


def escenas():
    wavs = [V + f"l{i}.wav" for i in range(8)]
    CR = 1.95                                # lo que dura el 3-2-1
    gap = (.5, .6, CR + .35, .75, CR + .45, .7, .75)
    ST = [.12]
    for i, g in enumerate(gap):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[7] + dur(7) + 2.2
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I, J = ST

    def p(i, k):
        return ST[i] + P[i][k]
    L, R, U, Dn = (-800, 0), (800, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    low = dict(frm=Dn, s0=1.15, dur=.35, depth=0)
    chica = dict(frm=U, dur=.35, depth=0)
    chico = dict(bg=fondo, fs=.62, dy=430, cam=[(0, 1, 540, 960)])
    pop = dict(s0=.3, dur=.4, float_=6, depth=0)
    c1, c2 = D - .2 - CR, G - .3 - CR        # inicio de cada cuenta
    g = .1
    shots = [
        dict(t0=0, t1=B - g, pose="sorpresa", **{**chico, "fs": .68, "dy": 400}, els=[
            El(BLA("¿ADIVINAS LA JERSEY", 270, sy=1.0), 540, 230, -1, depth=0),
            El(BIG("CON UN PEDACITO?", 270, gold=True, sy=1.05), 540, 490, -1, depth=0),
            El(lupa(1, 270), 190, 830, -1, float_=8, depth=0), El(lupa(2, 270), 540, 770, -1, float_=-8, depth=0),
            El(lupa(3, 270), 890, 830, -1, float_=8, depth=0),
            El(BLA("?", 230, sy=1.0), 190, 830, .35, **pop), El(BLA("?", 230, sy=1.0), 540, 770, .6, **pop),
            El(BLA("?", 230, sy=1.0), 890, 830, .85, **pop)]),
        dict(t0=B - g, t1=C - g, pose="piensa", **chico, els=[
            El(cinta("la número 3 está", 100), 540, 150, p(1, "tercera") - .3, **chica),
            El(lupa(3, 640), 540, 670, B, rot0=20, **pop),
            El(BIG("CASI IMPOSIBLE", 300, gold=True, sy=1.0), 540, 1720, p(1, "imp") - .1, **low)]),
        dict(t0=C - g, t1=D - g, pose="piensa", **chico, els=[
            El(BLA("#1", 250, sy=.95), 230, 210, C, frm=L, dur=.35, depth=0),
            El(badge("FÁCIL", 420, 150, 120), 660, 210, p(2, "facil") - .1, frm=R, dur=.35, depth=0),
            El(lupa(1, 720), 540, 720, C + .15, rot0=20, **pop),
            El(BLA("¿YA LA TIENES?", 270, sy=1.0), 540, 1730, p(2, "ya") - .05, **low), *cuenta(c1)]),
        dict(t0=D - g, t1=E - g, pose="guino", **chico, els=[
            El(BLA("FRANCIA 98", 330, sy=.95), 540, 210, D, **top),
            El(cutout("zidane98.png", 940), 540, 760, D - .05, rot0=-12, rot=-2, **pop),
            El(BIG("LA DE ZIDANE", 300, gold=True, sy=1.0), 540, 1720, p(3, "zidane") - .1, **low)]),
        dict(t0=E - g, t1=G - g, pose="piensa", **chico, els=[
            El(BLA("#2", 250, sy=.95), 230, 210, E, frm=L, dur=.35, depth=0),
            El(badge("DIFÍCIL", 460, 150, 120), 680, 210, E + .3, frm=R, dur=.35, depth=0),
            El(lupa(2, 720), 540, 720, E + .15, rot0=20, **pop),
            El(BLA("¡PIÉNSALE BIEN!", 270, sy=1.0), 540, 1730, p(4, "piensa"), **low), *cuenta(c2)]),
        dict(t0=G - g, t1=I - g, pose="sorpresa", **chico, els=[
            El(BLA("¡CHIVAS!", 340, sy=.95), 540, 210, p(5, "chivas"), **top),
            El(cutout("chivas3.png", 840), 540, 760, G - .05, rot0=12, rot=2, **pop),
            El(BIG("NEGRA CON DORADO", 280, gold=True, sy=1.05), 540, 1720, p(5, "negra") - .05, **low)]),
        dict(t0=I - g, t1=J - g, pose="guino", **chico, els=[
            El(BLA("#3", 250, sy=.95), 180, 210, p(6, "tres") - .3, frm=L, dur=.35, depth=0),
            El(badge("CASI IMPOSIBLE", 640, 150, 104), 660, 210, p(6, "tres"), frm=R, dur=.35, depth=0),
            El(lupa(3, 760), 540, 740, I + .05, rot0=20, **pop),
            El(BIG("NO TE LA DIGO", 300, gold=True, sy=1.0), 540, 1720, p(6, "no"), **low)]),
        dict(t0=J - g, t1=fin, pose="saluda", **{**chico, "fs": .58, "dy": 370}, els=[
            El(BIG("COMENTA CUÁL ES", 270, gold=True, sy=1.05), 540, 170, J, **top),
            El(BLA("Y ETIQUETA AL QUE MÁS SABE", 200, sy=1.45), 540, 365, p(7, "amigo") - .1, **top),
            El(lupa(3, 530), 540, 800, J, **pop),
            El(badge("footballfrenzyshop.store", 720, 104, 62), 540, 1660, p(7, "amigo") + .6, frm=Dn, dur=.35, depth=0),
            El(badge("3X2 HASTA EL 25 DE ENERO", 720, 104, 58), 540, 1790, p(7, "amigo") + .8, frm=Dn, dur=.35, depth=0)]),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]]
    cues += [(t, "hit") for t in (p(1, "imp"), D, p(5, "chivas"), p(6, "no"))]
    cues += [(c + i * .65, "pop") for c in (c1, c2) for i in range(3)] * 2      # doble: el tic de la cuenta debe oírse
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.3, .93)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (324, 576), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 8)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/adivina", exist_ok=True)
        K.make(escenas, HERE + "out/adivina/adivina-la-jersey.mp4")
