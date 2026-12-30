"""Reel de Día de Reyes "Nunca puse mi equipo ni mi talla", con Frenzy Barcelona (hecho el 30 dic 2026, para el 5 ene 2027).

Humor: cada año pide "una jersey" y le traen calcetines, talla de bebé o la del rival; la culpa es de su carta. Cierre: comenta tu equipo y tu talla.
3x2 activo hasta el 25 ene 2027. No se promete entrega para Reyes. Noche, camellos, carta y regalos son dibujo propio.
Voz: $FRENZY_VOZ/reyes/l0..l6. Uso: python3 reyes.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, badge, cutout, FPS, HERE, W, H
from messi import fit
from madrid import cinta
from pauta3x2 import BLA
import tipos
from tipos import dur
import frenzy as fz

V = tipos.V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "reyes/"
P = [dict(jer=1.3, rey=2.0, mira=3.2), dict(calc=1.2), dict(jer=1.0, bebe=2.0), dict(jer=1.0, mad=2.6), dict(culpa=1.2, mia=2.0, eq=3.4, ta=4.2),
     dict(tres=1.0, lleva=1.7, paga=3.2), dict(carta=1.0, eq=2.0, ta=2.8, link=3.8)]
ORO, ROJO, TINTA = (255, 208, 60), (222, 24, 38), (62, 34, 20)


def BIG(txt, size, w=960, **k):
    return fit(K.BIG(txt, size, **k), w)


def BL(txt, size, w=960, **k):
    return fit(BLA(txt, size, **k), w)


def carta(ren, w=640, falta=False):
    """Carta en pergamino. ren = [(texto, tamaño, color)]."""
    im = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rg = np.random.default_rng(6)
    pts = [(40 + rg.uniform(-9, 9), y) for y in range(50, 951, 45)] + [(960 + rg.uniform(-9, 9), y) for y in range(950, 49, -45)]
    d.polygon(pts, fill=(250, 234, 200, 255), outline=(150, 104, 56), width=10)
    for y in (50, 950):
        d.rounded_rectangle([14, y - 36, 986, y + 36], 36, fill=(226, 192, 138, 255), outline=(150, 104, 56), width=9)
    y = 190
    for txt, s, c in ren:
        f = F("KaushanScript-Regular.ttf", s) if c == TINTA else F("Anton.ttf", s)
        d.text((500, y), txt, font=f, fill=c, anchor="mm")
        y += int(s * 1.42)
    return np.array(im.resize((w, w), Image.LANCZOS))


def regalo(w=420, col=ROJO):
    im = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ne = (24, 14, 20)
    osc = tuple(int(c * .7) for c in col)
    d.rounded_rectangle([110, 380, 790, 850], 24, fill=col, outline=ne, width=14)
    d.rectangle([640, 392, 778, 838], fill=osc)
    d.rectangle([385, 380, 515, 850], fill=ORO, outline=ne, width=10)
    d.rounded_rectangle([70, 270, 830, 410], 24, fill=col, outline=ne, width=14)
    d.rectangle([385, 272, 515, 408], fill=ORO, outline=ne, width=10)
    for q in (-1, 1):
        d.polygon([(450, 262), (450 + q * 230, 90), (450 + q * 270, 250)], fill=ORO, outline=ne, width=12)
    d.ellipse([395, 205, 505, 300], fill=(236, 176, 30), outline=ne, width=12)
    return np.array(im.resize((w, w), Image.LANCZOS))


def corona(w=200, col=ROJO):
    im = Image.new("RGBA", (800, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(80, 520), (40, 160), (230, 330), (400, 70), (570, 330), (760, 160), (720, 520)], fill=ORO, outline=(70, 40, 6), width=16)
    d.rounded_rectangle([74, 440, 726, 545], 20, fill=(236, 170, 30), outline=(70, 40, 6), width=14)
    for x, y, r in ((40, 160, 34), (400, 70, 38), (760, 160, 34)):
        d.ellipse([x - r + (14 if x < 100 else -14 if x > 700 else 0), y - r, x + r + (14 if x < 100 else -14 if x > 700 else 0), y + r], fill=col, outline=(70, 40, 6), width=10)
    for x in (200, 400, 600):
        d.ellipse([x - 30, 464, x + 30, 522], fill=col)
    return np.array(im.resize((w, int(w * .75)), Image.LANCZOS))


def camello():
    """Silueta de un rey en su camello (mira a la derecha), 700x700."""
    m = Image.new("L", (1400, 1400), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([330, 640, 960, 960], fill=255)
    d.polygon([(480, 720), (640, 500), (810, 720)], fill=255)
    d.ellipse([560, 510, 720, 700], fill=255)
    d.line([(880, 800), (1030, 850), (1110, 700), (1130, 540)], fill=255, width=105, joint="curve")
    d.ellipse([1075, 455, 1240, 575], fill=255)
    d.ellipse([1160, 490, 1310, 590], fill=255)
    d.polygon([(1090, 480), (1070, 410), (1130, 460)], fill=255)
    for x, dx in ((420, -40), (500, 26), (800, -26), (890, 34)):
        d.line([(x, 860), (x + dx, 1100), (x + dx * .4, 1320)], fill=255, width=58, joint="curve")
        d.ellipse([x + dx * .4 - 42, 1290, x + dx * .4 + 52, 1345], fill=255)
    d.line([(350, 760), (290, 960)], fill=255, width=26)
    d.polygon([(500, 720), (560, 330), (740, 330), (800, 720)], fill=255)          # rey con capa
    d.polygon([(560, 380), (430, 690), (560, 700)], fill=255)
    d.line([(700, 440), (850, 560), (980, 640)], fill=255, width=52, joint="curve")
    d.ellipse([570, 180, 730, 360], fill=255)
    d.polygon([(560, 215), (545, 70), (605, 140), (650, 50), (695, 140), (755, 70), (740, 215)], fill=255)
    return np.array(m.resize((700, 700), Image.LANCZOS)).astype(np.float32) / 255


_d = {}


def noche(t):
    """Desierto de noche con la estrella de Oriente y los tres Reyes caminando sobre la duna."""
    if "n" not in _d:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = np.exp(-(((xx - 540) / 760) ** 2 + ((yy - 1050) / 520) ** 2))[..., None]
        c = np.array([12, 10, 40], np.float32) + (yy / H)[..., None] * np.array([34, 8, 26], np.float32) + a * np.array([150, 26, 40], np.float32)
        du = 1180 + 46 * np.sin(xx / 260 + .6) + 18 * np.sin(xx / 97)
        k = np.clip((yy - du) / 3, 0, 1)[..., None]
        c = c * (1 - k) + (np.array([44, 10, 20], np.float32) + 46 * np.exp(-(yy - du) / 120)[..., None] * np.array([1, .45, .3], np.float32)) * k
        _d["n"], _d["du"] = c, du[0]
        rg = np.random.default_rng(6)
        _d["s"] = [(rg.integers(W), int(rg.uniform(20, 1120)), rg.uniform(0, 6.3), rg.uniform(1.2, 3.4)) for _ in range(110)]
        m = camello()
        _d["cam"] = np.dstack([np.full(m.shape, v, np.float32) for v in (22, 6, 14)] + [m * 255])
        g = np.exp(-(((xx - 900) / 130) ** 2 + ((yy - 300) / 130) ** 2))
        lz = np.exp(-np.abs(xx - 900) / 3 - np.abs(yy - 300) / 90) + np.exp(-np.abs(yy - 300) / 3 - np.abs(xx - 900) / 60)
        _d["e"] = (g * .55 + lz)[..., None] * np.array([255, 226, 150], np.float32)
    c = _d["n"].copy()
    for x, y, p, r in _d["s"]:
        v = .55 + .45 * np.sin(t * 2.4 + p)
        cv2.circle(c, (int(x), y), max(1, int(r * v + .4)), (255 * v, 244 * v, 220 * v), -1, cv2.LINE_AA)
    c += _d["e"] * (.8 + .2 * np.sin(t * 3))
    for i in range(3):
        x = 60 + i * 330 + 16 * t
        y = float(np.interp(x, np.arange(W), _d["du"])) - 100 + 5 * np.sin(t * 4 + i * 1.7)
        K.blit(c, _d["cam"], x, y, .42, 1.6 * np.sin(t * 4 + i * 1.7))
    return c


# ------------------------------------------------------------ música: bolero-cha de noche de Reyes con campanitas
def musica(total, sr=24000):
    """Propia, 108 bpm, Re menor: guitarra nylon, bajo, maracas y campanas; se calla en "la culpa fue mía" y vuelve alegre en Re mayor."""
    b = 60 / 108
    n = int(total * sr) + 3 * sr
    rng = np.random.default_rng(106)
    lin = escenas()[1]
    pz, vu = lin[4][0] + P[4]["culpa"] - .1, lin[5][0] - .1
    o = np.zeros(n)

    def add(t0, x, g):
        i = int(t0 * sr)
        if 0 <= i < n:
            o[i:i + len(x)] += x[:n - i] * g

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def cuerda(m, d, br=.5):
        q = max(2, int(sr / hz(m)))
        z = rng.uniform(-1, 1, q)
        z = np.convolve(np.r_[z, z], np.ones(4) / 4, "same")[:q]
        k = int(d * sr)
        r = np.arange(k // q + 2)
        fr = np.fft.rfft(z)
        f = np.arange(len(fr))
        y = np.concatenate([np.fft.irfft(fr * np.exp(-r_ * (.004 + .00022 * f ** 1.6 * br)), q) for r_ in r])[:k]
        return y * np.minimum(1, (d - np.arange(k) / sr) * 30)

    def campana(m, d=1.4):
        t = np.arange(int(d * sr)) / sr
        return sum(np.sin(2 * np.pi * hz(m) * h * t) * g * np.exp(-t * q) for h, g, q in ((1, 1, 3.2), (2.76, .5, 6), (5.4, .25, 11)))

    z = rng.standard_normal(int(.2 * sr))
    tn = np.arange(len(z)) / sr
    alto = z - np.convolve(z, np.ones(4) / 4, "same")
    maraca = alto * np.minimum(1, tn * 90) * np.exp(-tn * 42)
    t = np.arange(int(.6 * sr)) / sr
    bombo = np.sin(2 * np.pi * (56 * t + 4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 10)
    bongo = np.sin(2 * np.pi * (330 * t + 3 * (1 - np.exp(-t * 50)))) * np.exp(-t * 26)
    men = [(38, (57, 62, 65)), (43, (58, 62, 67)), (45, (57, 61, 64)), (38, (57, 62, 65))]
    may = [(38, (57, 62, 66)), (43, (59, 62, 67)), (45, (57, 61, 64)), (38, (57, 62, 66))]
    mm = [[(81, 0), (77, 1), (74, 1.5), (77, 2), (76, 3)], [(79, 0), (74, 1), (70, 1.5), (74, 2), (77, 3)], [(76, 0), (73, 1), (69, 1.5), (73, 2), (76, 3)], [(74, 0), (69, 1), (74, 2)]]
    mj = [[(78, 0), (81, .5), (86, 1), (81, 2), (78, 3)], [(79, 0), (83, .5), (86, 1), (83, 2), (79, 3)], [(76, 0), (81, .5), (85, 1), (81, 2), (76, 3)], [(78, 0), (74, 1), (81, 1.5), (86, 2)]]

    def tramo(t0, tf, ac, me, vivo):
        c = 0
        while t0 < tf - .02:
            r, ch = ac[c % 4]
            ev = [(q / 2, maraca, .34 if q % 2 else .5) for q in range(8)] + [(q, bongo, .22) for q in (0, .75, 1.5, 2.5, 3, 3.5)]
            ev += [(0, bombo, .7), (2.5, bombo, .6)] + ([(1, bombo, .45), (3, bombo, .5)] if vivo else [])
            ev += [(q, cuerda(r + s, 1.1 * b, 2), .9) for q, s in ((0, 0), (1.5, 7), (2, 12), (3, 7))]
            for q in ((.5, 1.5, 2.5, 3.5) if not vivo else (.5, 1, 1.5, 2.5, 3, 3.5)):
                ev += [(q + .012 * j, cuerda(m, .55 * b, .7), .42) for j, m in enumerate(ch)]
            ev += [(q, campana(m), .15) for m, q in me[c % 4]]
            for q, x, g in ev:
                if t0 + q * b < tf - .02:
                    add(t0 + q * b, x, g)
            t0 += 4 * b
            c += 1
    tramo(0, pz, men, mm, False)
    for i, m in enumerate((69, 68, 67, 66)):                                       # "uy": cuatro notas que bajan
        add(pz + .1 + i * .28, cuerda(m, .4 + .5 * (i == 3), .5), .8)
    tramo(vu, total + 1, may, mj, True)
    o = np.tanh(o / np.percentile(np.abs(o), 99.4))
    return o / np.abs(o).max()


# ------------------------------------------------------------ tomas
def escenas():
    wavs = [V + f"l{i}.wav" for i in range(7)]
    ST = [.12]
    for i, g in enumerate((.45, .75, .8, .85, .6, .6)):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[6] + dur(6) + 1.6
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I = ST

    def p(i, k):
        return ST[i] + P[i][k]
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    low = dict(frm=(0, 400), s0=1.15, dur=.35, depth=0)
    sello = dict(s0=1.7, dur=.25, depth=0)
    sale = dict(frm=(0, 260), s0=.3, dur=.4, depth=0)                              # sale de la caja
    izq, der = dict(frm=(-800, 0), rot0=20, dur=.4, depth=0), dict(frm=(800, 0), rot0=-20, dur=.4, depth=0)
    ch = dict(ver="barcelona", bg=noche, fs=.70, dy=430, cam=[(0, 1, 540, 960)])
    c1 = carta([("Queridos Reyes:", 112, TINTA), ("me porté muy bien.", 92, TINTA), ("Quiero una", 120, TINTA), ("JERSEY", 210, ROJO), ("— Frenzy", 80, TINTA)], 680)
    c2 = lambda w: carta([("Queridos Reyes:", 110, TINTA), ("quiero una jersey", 104, TINTA), ("EQUIPO: ______", 118, ROJO), ("TALLA: ______", 118, ROJO)], w)
    c3 = carta([("Queridos Reyes:", 110, TINTA), ("quiero una jersey", 104, TINTA), ("EQUIPO:  BARÇA", 118, ROJO), ("TALLA:  M", 118, ROJO), ("¡ahora sí!", 96, TINTA)], 650)
    bal = lambda n, w: cutout(n + ".png", w)

    def anio(edad, t):
        return [El(badge("A LOS", 210, 92, 66), 300, 200, t, **top), El(BIG(f"{edad} AÑOS", 210, 520, gold=True, sy=1.0), 670, 205, t + .1, **top)]
    shots = [
        dict(t0=0, t1=p(0, "mira") - .15, pose="saluda", **ch, els=[
            El(BL("LO QUE LE PIDO A LOS REYES", 190, sy=1.0), 540, 175, -1, depth=0), El(c1, 540, 640, -1, rot=-3, float_=6, depth=0)]),
        dict(t0=p(0, "mira") - .15, t1=B - .12, pose="piensa", **ch, els=[
            El(BL("LO QUE ME TRAEN:", 240, sy=1.0), 540, 220, p(0, "mira") - .1, **top),
            El(regalo(330, (40, 110, 200)), 220, 860, p(0, "mira"), **izq, float_=5), El(regalo(330, (30, 140, 80)), 860, 860, p(0, "mira") + .12, **der, float_=5),
            El(regalo(430), 540, 760, p(0, "mira") + .2, frm=(0, -700), dur=.45, depth=0, float_=6)]),
        dict(t0=B - .12, t1=C - .12, pose="sorpresa", **ch, els=[
            *anio(8, B - .05), El(regalo(330), 540, 960, -1, depth=0),
            El(bal("calcetines", 430), 540, 580, p(1, "calc") - .1, **sale, float_=7), El(BIG("¡CALCETINES!", 270, gold=False, sy=1.0), 540, 960, p(1, "calc") + .05, **sello)]),
        dict(t0=C - .12, t1=D - .12, pose="piensa", **ch, els=[
            *anio(15, C - .05), El(regalo(330, (40, 110, 200)), 540, 960, -1, depth=0),
            El(BL("¡UNA JERSEY!", 250, sy=1.0), 540, 420, p(2, "jer") - .1, t1=p(2, "bebe") - .1, **sello),
            El(bal("cl_fcb_home26", 640), 540, 680, p(2, "jer"), t1=p(2, "bebe") - .1, **sale),
            El(bal("cl_fcb_home26", 170), 540, 610, p(2, "bebe") - .15, s0=3.4, dur=.45, depth=0, float_=8),
            El(BIG("TALLA BEBÉ", 270, sy=1.0), 540, 900, p(2, "bebe"), **sello)]),
        dict(t0=D - .12, t1=E - .12, pose="sorpresa", **ch, els=[
            *anio(20, D - .05), El(regalo(330, (30, 140, 80)), 540, 960, -1, t1=p(3, "mad"), depth=0),
            El(BL("¡OTRA JERSEY!", 250, sy=1.0), 540, 480, p(3, "jer") - .1, t1=p(3, "mad") - .1, **sello),
            El(bal("rm_home26_v2", 620), 540, 640, p(3, "mad") - .15, **sale, float_=6),
            El(BIG("¡LA DEL RIVAL!", 270, sy=1.0), 540, 1010, p(3, "mad") + .1, **sello)]),
        dict(t0=E - .12, t1=p(4, "eq") - .5, pose="piensa", **ch, els=[
            El(BL("¿QUIÉN TUVO", 270, sy=1.0), 540, 290, E, **top), El(BL("LA CULPA?", 300, sy=1.0), 540, 580, E + .2, **top),
            El(BIG("¡YO!", 420, gold=True, sy=1.0), 540, 930, p(4, "mia") - .05, **sello)]),
        dict(t0=p(4, "eq") - .5, t1=G - .12, pose="sorpresa", **ch, els=[
            El(cinta("mi carta de todos los años", 76), 540, 170, p(4, "eq") - .45, **top), El(c2(760), 540, 640, p(4, "eq") - .45, **low, rot=-2, float_=4),
            El(badge("¡FALTA!", 250, 104, 80), 730, 655, p(4, "eq") + .1, rot=8, **sello), El(badge("¡FALTA!", 250, 104, 80), 730, 785, p(4, "ta") + .1, rot=8, **sello)]),
        dict(t0=G - .12, t1=I - .12, pose="guino", **ch, els=[
            El(cinta("los Reyes son tres, y las jerseys también", 62), 540, 165, G, **top),
            *[x for i, (n, xx, c) in enumerate((("america110", 195, ROJO), ("cl_fcb_home26", 540, (40, 110, 220)), ("juve", 885, (30, 150, 80)))) for x in (
                El(bal(n, 350), xx, 640, p(5, "tres") - .2 + .22 * i, frm=(0, -700), dur=.45, depth=0, float_=6),
                El(corona(190, c), xx, 385, p(5, "tres") + .15 + .22 * i, frm=(0, -400), dur=.35, depth=0, float_=6))],
            El(BL("LLEVA 3", 270, 460, sy=1.0), 285, 950, p(5, "lleva"), **low), El(BIG("PAGA 2", 280, 460, gold=True, sy=1.0), 795, 950, p(5, "paga") - .05, **low),
            El(badge("3x2 HASTA EL 25 DE ENERO", 680, 92, 58), 540, 1115, p(5, "paga") + .3, **low)]),
        dict(t0=I - .12, t1=fin, pose="saluda", **ch, els=[
            El(BL("HAZ BIEN TU CARTA", 220, sy=1.0), 540, 175, I, **top), El(c3, 540, 580, I + .05, **low, rot=-2, float_=4),
            El(badge("COMENTA: EQUIPO + TALLA", 880, 132, 88), 540, 1000, p(6, "eq") - .1, **sello),
            El(badge("footballfrenzyshop.store", 700, 96, 58), 540, 1135, p(6, "link") - .1, **low)]),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]]
    cues += [(t, "pop") for t in (p(1, "calc") - .1, p(2, "jer") - .1, p(3, "jer") - .1, p(5, "tres"), p(5, "tres") + .22, p(5, "tres") + .44)]
    cues += [(t, "hit") for t in (p(1, "calc") + .05, p(2, "bebe"), p(3, "mad") + .1, p(4, "mia"), p(4, "eq") + .1, p(4, "ta") + .1, p(5, "paga"), p(6, "eq"))]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.45, .92)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/reyes", exist_ok=True)
        import reyes
        K.make(reyes.escenas, HERE + "out/reyes/carta-a-los-reyes.mp4")
