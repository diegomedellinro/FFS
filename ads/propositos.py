"""Reel "El propósito de cada afición" (Liga MX, Año Nuevo 2027) con Frenzy: humor de aficionado, lo más compartido del estudio.

Loop abierto en el gancho ("el último nadie lo cumple") que se cierra con "dejar de comprar jerseys". Una libreta por afición:
propósito a mano, barra de avance y sello. Bromas ligeras de afición, sin ofender a nadie ni inventar datos.
Voz de Frenzy en $FRENZY_VOZ/propositos/l0..l7. P = segundo de cada palabra clave (Whisper).
Uso: python3 propositos.py [--hoja [1,2,3]]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, badge, cutout, FPS, HERE
from madrid import cinta
from pauta3x2 import fondo
import tipos
from tipos import BIG, dur
import frenzy as fz

V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "propositos/"
tipos.V = V
P = [dict(prop=.52, ultimo=2.1, nadie=2.72), dict(a=.78, b=1.55), dict(a=.86, b=1.78), dict(a=1.1, b=1.8), dict(a=.98, b=1.78),
     dict(a=.82, b=1.74), dict(dejar=1.16, jerseys=1.94), dict(etiqueta=.98, nunca=1.5)]
GAP = (.45, 1.0, 1.05, 1.05, 1.05, 1.05, 1.1)
ROJO, TINTA, AZUL = (214, 22, 38), (32, 28, 40), (40, 70, 170)
OUT = "out/propositos/propositos-aficiones-frenzy.mp4"
# (afición, color, jersey, renglones, avance %, sello, versión de Frenzy, pose al final)
EQ = [("AMÉRICA", (232, 190, 20), "america_home.png", ("Caerle bien", "a alguien"), 0, "IMPOSIBLE", "barcelona", "guino"),
      ("CHIVAS", (206, 24, 40), "encargo/chivas.png", ("Dejar de decir", "“este año sí”"), 4, "OTRA VEZ", "madrid", "piensa"),
      ("CRUZ AZUL", (18, 92, 200), "encargo/cruzazul.png", ("Llegar tranquilos", "al minuto 90"), 89, "CASI, CASI", "napoli", "sorpresa"),
      ("PUMAS", (24, 34, 84), "encargo/pumas.png", ("Cantar el Goya", "sin perder la voz"), 12, "YA SIN VOZ", "barcelona", "sorpresa"),
      ("TIGRES", (236, 150, 10), "encargo/tigres.png", ("Decir que el clásico", "no da nervios"), 7, "SÍ, AJÁ", "madrid", "guino")]


def hoja(n, color, equipo, ren, av, k):
    """Libreta: k = 0 título, 1 primer renglón, 2 propósito completo y avance."""
    W_, H_ = 940, 700
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, 40, W_ - 14, H_ - 8], 26, fill=(250, 246, 234, 255))
    for y in (326, 442):
        d.line([(40, y), (W_ - 40, y)], fill=(176, 200, 226), width=3)
    d.rounded_rectangle([14, 40, W_ - 14, 190], 26, fill=color + (255,))
    d.rectangle([14, 150, W_ - 14, 190], fill=color + (255,))
    for x in range(80, W_ - 40, 78):
        d.ellipse([x - 13, 56, x + 13, 82], fill=(20, 8, 12, 255))
        d.rounded_rectangle([x - 7, 14, x + 7, 74], 7, fill=(196, 196, 204, 255))
    d.text((56, 138), f"PROPÓSITO #{n}", font=F("Anton.ttf", 62), fill="white", anchor="lm")
    d.text((W_ - 56, 138), equipo, font=F("Anton.ttf", 78), fill="white", anchor="rm")
    for i, t in enumerate(ren[:k]):
        s = 92
        while F("Poppins-Bold.ttf", s).getlength(t) > W_ - 130:
            s -= 2
        d.text((W_ / 2, 278 + i * 116), t, font=F("Poppins-Bold.ttf", s), fill=TINTA, anchor="mm")
    if k == 2:
        d.text((60, 520), "AVANCE", font=F("Anton.ttf", 50), fill=(110, 100, 110), anchor="lm")
        d.text((W_ - 60, 520), f"{av} %", font=F("Anton.ttf", 66), fill=ROJO, anchor="rm")
        d.rounded_rectangle([60, 570, W_ - 60, 632], 31, fill=(222, 214, 200))
        if av:
            d.rounded_rectangle([60, 570, 60 + max(62, (W_ - 120) * av // 100), 632], 31, fill=ROJO)
    return np.array(im)


def sello(t):
    f = F("Anton.ttf", 120)
    w = int(f.getlength(t)) + 90
    im = Image.new("RGBA", (w, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w - 9, 191], 22, fill=(255, 255, 255, 238), outline=ROJO + (255,), width=12)
    d.text((w / 2, 96), t, font=f, fill=ROJO, anchor="mm")
    return np.array(im)


def escenas():
    wavs = [V + f"l{i}.wav" for i in range(8)]
    ST = [.12]
    for i, g in enumerate(GAP):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = round(ST[7] + dur(7) + 1.3, 2)
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])

    def p(i, k):
        return ST[i] + P[i][k]
    L, R, U, Dn = (-700, 0), (700, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    lento = dict(dur=.35, depth=0)
    fijo = dict(float_=6, depth=0)
    chico = dict(bg=fondo, fs=.74, dy=420, cam=[(0, 1, 540, 960)])
    fila = [("america_home.png", 190, 1000, 9), ("encargo/pumas.png", 890, 1000, -9), ("encargo/chivas.png", 330, 1090, 4),
            ("encargo/tigres.png", 750, 1090, -4), ("encargo/cruzazul.png", 540, 1130, 0)]
    m = p(0, "ultimo")
    shots = [
        dict(t0=0, t1=m - .08, pose="saluda", ver="barcelona", **{**chico, "dy": 560}, els=[
            *[El(cutout(n, 430), x, y - 60, -1, rot=r, **fijo) for n, x, y, r in fila],
            El(BIG("EL PROPÓSITO", 300, sy=1.0), 540, 330, -1, depth=0),
            El(BIG("DE CADA AFICIÓN", 270, gold=True, sy=1.05), 540, 570, -1, depth=0)]),
        dict(t0=m - .08, t1=ST[1] - .1, pose="sorpresa", ver="barcelona", dy=230, cam=[(m, 1.0, 540, 960), (ST[1], 1.1, 540, 960)], els=[
            El(BIG("EL ÚLTIMO", 330, sy=1.0), 540, 330, m, **top),
            El(BIG("NADIE LO CUMPLE", 270, gold=True, sy=1.15), 540, 600, p(0, "nadie"), frm=L, **lento)])]
    for i, (eq, col, j, ren, av, se, ver, pose) in enumerate(EQ, 1):
        a, b, t0, t1 = p(i, "a"), p(i, "b"), ST[i] - .1, ST[i + 1] - .1
        z = min(ST[i] + dur(i) + .02, t1 - .55) if i > 1 else p(1, "b") + .67      # sello: "¡imposible!" o al acabar la frase
        shots.append(dict(t0=t0, t1=t1, pose="saluda" if i % 2 else "piensa", pose2=pose, ver=ver, **chico, els=[
            El(cutout(j, 560), 760, 1330, t0 + .05, frm=R, rot0=-25, rot=-8, s0=.7, dur=.4, **fijo),
            El(hoja(i, col, eq, ren, av, 0), 540, 640, t0, t1=a + .25, frm=L, rot0=-6, **lento),
            El(hoja(i, col, eq, ren, av, 1), 540, 640, a - .03, t1=b + .25, dur=.06, depth=0),
            El(hoja(i, col, eq, ren, av, 2), 540, 640, b - .03, dur=.06, depth=0),
            El(sello(se), 540, 905, z, s0=2.0, dur=.16, rot=-7, depth=0)], z=z, dx=-190))
    a, b, c = ST[6], p(6, "dejar"), ST[7]
    pila = [("kaka.png", 190, 880, 10), ("arg06.png", 890, 880, -10), ("zidane98.png", 210, 1180, -7), ("arsenal.png", 870, 1180, 7),
            ("encargo/toluca99.png", 540, 900, 0), ("cl_rm_third26.png", 400, 1260, 4), ("encargo/atlante.png", 690, 1260, -4)]
    shots += [
        dict(t0=a - .1, t1=b - .08, pose="piensa", ver="barcelona", dy=200, cam=[(a - .1, 1.0, 540, 960), (b, 1.14, 540, 940)], els=[
            El(BIG("¿Y EL QUE", 300, sy=1.0), 540, 310, a - .05, **top),
            El(BIG("NADIE CUMPLE?", 280, gold=True, sy=1.1), 540, 560, a + .35, frm=L, **lento)]),
        dict(t0=b - .08, t1=c - .1, pose="guino", ver="barcelona", **{**chico, "fs": .62, "dy": 640}, els=[
            *[El(cutout(n, 430), x, y, b + .1 * k, rot=r, rot0=20, frm=(0, 900), s0=.7, dur=.4, **fijo) for k, (n, x, y, r) in enumerate(pila)],
            El(BIG("DEJAR DE COMPRAR", 250, sy=1.25), 540, 300, b, **top),
            El(BIG("JERSEYS", 360, gold=True, sy=1.0), 540, 555, p(6, "jerseys"), **top)]),
        dict(t0=c - .1, t1=fin, pose="saluda", ver="barcelona", **{**chico, "fs": .84, "dy": 400}, els=[
            El(BIG("COMENTA", 280, sy=1.0), 540, 290, c, **top),
            El(BIG("TU EQUIPO", 300, gold=True, sy=1.0), 540, 575, c + .3, frm=L, **lento),
            El(cinta("y etiqueta al que nunca cumple", 58), 540, 790, p(7, "etiqueta"), frm=Dn, **lento),
            El(badge("footballfrenzyshop.store", 640, 92, 54), 540, 910, p(7, "nunca") + .3, frm=Dn, **lento)])]
    # la pose cambia cuando cae el sello: misma toma partida en dos
    out = []
    for s in shots:
        q, z = s.pop("pose2", None), s.pop("z", None)
        if not q:
            out.append(s)
            continue
        out += [{**s, "t1": z}, {**s, "t0": z, "pose": q}]
    cues = [(x["t0"] - .1, "whoosh") for x, y in zip(out[1:], out) if x["els"] is not y["els"]]
    cues += [(x["t0"] + .03, "hit") for x, y in zip(out[1:], out) if x["els"] is y["els"]] + [(p(0, "nadie"), "hit"), (p(6, "jerseys"), "hit")]
    return out, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + .9 * (x["t1"] - x["t0"]) for x in s] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s", [round(t, 1) for t in ts])
    else:
        os.makedirs(HERE + "out/propositos", exist_ok=True)
        K.make(escenas, HERE + OUT)
