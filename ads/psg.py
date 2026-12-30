"""Reel "¿Estrellas o equipo?": el PSG ganó la Champions cuando ya se habían ido Messi, Neymar y Mbappé (29 dic 2026), con Frenzy.

Datos comprobados: jugaron juntos 2021-2023 sin ganar la Champions con el PSG; Messi y Neymar salieron en 2023 y Mbappé en 2024;
2024/25: PSG 5-0 Inter (31 may 2025); 2025/26: PSG 1-1 Arsenal, 4-3 en penales (30 may 2026). Fuentes: ESPN, ligue1.com, SI.
Ojo: Messi y Neymar SÍ la ganaron con el Barcelona, por eso siempre se dice "con el PSG". Tarjetas, copa y marcador son dibujos propios.
Voz: $FRENZY_VOZ/psg/l0..l5. Uso: python3 psg.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import kinetic as K
from kinetic import El, F, badge, cutout, FPS, HERE
from messi import fit
from madrid import cinta
from pauta3x2 import BLA, fondo
import tipos
from tipos import dur
import frenzy as fz

V = tipos.V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "psg/"
P = [dict(messi=.74, ney=1.26, mba=1.72, juntos=2.24, nunca=3.40), dict(ido=1.06, tres=2.2), dict(messi=.64, ney=1.66, mba=3.0),
     dict(no=1.0, primer=1.48, camp=2.32, cinco=3.74), dict(anio=1.0, volv=2.1), dict(estr=1.52, equipo=2.3, leo=2.92)]
ORO, ROJO, AZUL = (255, 208, 60), (226, 26, 40), (20, 38, 92)


def BIG(txt, size, w=960, **k):
    return fit(K.BIG(txt, size, **k), w)


def BL(txt, size, w=960, **k):
    return fit(BLA(txt, size, **k), w)


def carta(num, nom, gris=False, w=310, h=430):
    """Tarjeta de jugador: solo dorsal y nombre."""
    s = 2
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a, b, c = ((58, 58, 62), (92, 92, 98), (150, 150, 156)) if gris else (AZUL, ROJO, (255, 255, 255))
    d.rounded_rectangle([6, 6, w * s - 7, h * s - 7], 48, fill=a + (255,), outline=(120, 120, 126) if gris else ORO, width=10)
    d.rectangle([w * s * .36, 11, w * s * .64, h * s - 12], fill=b + (255,))
    d.rectangle([w * s * .34, 11, w * s * .36, h * s - 12], fill=c + (255,))
    d.rectangle([w * s * .64, 11, w * s * .66, h * s - 12], fill=c + (255,))
    d.text((w * s / 2, h * s * .40), num, font=F("Anton.ttf", 400), fill=(200, 200, 204) if gris else "white", anchor="mm", stroke_width=12, stroke_fill=(20, 20, 24) if gris else (10, 16, 46))
    d.rectangle([11, h * s * .755, w * s - 12, h * s * .925], fill=(20, 20, 24, 255) if gris else (10, 16, 46, 255))
    d.text((w * s / 2, h * s * .84), nom, font=F("Anton.ttf", 118), fill=(170, 170, 176) if gris else ORO, anchor="mm")
    return np.array(im.resize((w, h), Image.LANCZOS))


def copa(w=420, anio=None):
    """Copa dorada propia (no es el trofeo real)."""
    W_, H_ = 900, 1100
    m = Image.new("L", (W_, H_), 0)
    d = ImageDraw.Draw(m)
    for x in (30, 610):
        d.ellipse([x, 130, x + 260, 480], outline=255, width=52)
    ys = np.linspace(0, 1, 60)
    r = 270 * np.sqrt(np.clip(1 - ys ** 2.6, 0, 1))
    pts = [(450 - q, 90 + 560 * y) for q, y in zip(r, ys)] + [(450 + q, 90 + 560 * y) for q, y in zip(r[::-1], ys[::-1])]
    d.polygon(pts, fill=255)
    d.ellipse([170, 55, 730, 125], fill=255)
    d.polygon([(405, 630), (495, 630), (520, 850), (380, 850)], fill=255)
    d.ellipse([370, 690, 530, 750], fill=255)
    d.rounded_rectangle([290, 840, 610, 910], 20, fill=255)
    d.rounded_rectangle([230, 900, 670, 1050], 26, fill=255)
    x = np.linspace(0, 1, W_)
    g = .62 + .38 * np.exp(-((x - .40) / .07) ** 2) + .16 * np.exp(-((x - .63) / .05) ** 2) - .25 * np.abs(x - .5)
    col = np.clip(np.array([255, 200, 62])[None, :] * g[:, None] + 60 * np.exp(-((x - .40) / .03) ** 2)[:, None], 0, 255)
    im = np.dstack([np.repeat(col[None], H_, 0), np.array(m)]).astype(np.uint8)
    im = Image.fromarray(im)
    d = ImageDraw.Draw(im)
    d.ellipse([190, 65, 710, 115], fill=(120, 78, 14, 255))
    d.rounded_rectangle([230, 900, 670, 1050], 26, fill=(26, 20, 24, 255), outline=ORO, width=8)
    if anio:
        d.text((450, 972), anio, font=F("Anton.ttf", 118), fill=ORO, anchor="mm")
    b = Image.new("RGBA", (W_ + 160, H_ + 160), (0, 0, 0, 0))
    b.paste(im, (80, 80), im)
    a = np.array(b)
    gl = np.array(Image.fromarray(a[..., 3]).filter(ImageFilter.GaussianBlur(34)))
    k = a[..., 3:] / 255
    a[..., :3] = a[..., :3] * k + np.array(ORO) * (1 - k)
    a[..., 3] = np.maximum(a[..., 3], (gl * .45).astype(np.uint8))
    return cv2.resize(a, (w, int(w * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)


def marcador(g):
    """Marcador propio, sin escudos."""
    im = Image.new("RGBA", (1800, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 100, 1794, 554], 60, fill=(14, 12, 18, 250), outline=ORO, width=10)
    d.rounded_rectangle([560, 6, 1240, 150], 40, fill=ROJO)
    d.text((900, 76), "FINAL 2025", font=F("Anton.ttf", 104), fill="white", anchor="mm")
    d.text((320, 345), "PSG", font=F("Anton.ttf", 250), fill="white", anchor="mm")
    d.text((1490, 345), "INTER", font=F("Anton.ttf", 210), fill=(200, 200, 206), anchor="mm")
    d.text((900, 340), f"{g}-0", font=F("Anton.ttf", 330), fill=ORO, anchor="mm")
    return cv2.resize(np.array(im), (980, 305), interpolation=cv2.INTER_AREA)


def fuera():
    """Sello de salida, inclinado."""
    im = Image.new("RGBA", (640, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, 631, 211], 26, fill=(255, 255, 255, 245), outline=ROJO, width=16)
    d.text((320, 108), "SE FUE", font=F("Anton.ttf", 150), fill=ROJO, anchor="mm")
    return np.array(im.resize((250, 86), Image.LANCZOS))


_p = {}


def paris(fiesta=True):
    """Noche de París: brillo azul, torre dibujada a mano con luces que parpadean y confeti."""
    def f(t):
        if not _p:
            yy, xx = np.mgrid[0:K.H, 0:K.W].astype(np.float32)
            a = np.exp(-(((xx - 540) / 640) ** 2 + ((yy - 700) / 760) ** 2))[..., None]
            b = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 1500) / 420) ** 2))[..., None]
            im = Image.new("L", (K.W, K.H), 0)
            d = ImageDraw.Draw(im)
            half = lambda y: 7 + 385 * ((y - 150) / 1350) ** 2.6                   # curva de la torre
            ys = list(range(170, 1501, 26))
            for q in (-1, 1):
                for g in (1, .62):
                    d.line([(540 + q * half(y) * (g if y > 800 or g == 1 else 1), y) for y in ys], fill=255, width=9)
            for y0, y1 in zip(ys, ys[1:]):
                h0, h1 = half(y0), half(y1)
                for q in (-1, 1):
                    i0, i1 = (h0 * .62, h1 * .62) if y0 > 800 else (-h0, -h1)
                    if y0 > 800 or q == 1:
                        d.line([(540 + q * h0, y0), (540 + q * i1, y1)], fill=190, width=4)
                        d.line([(540 + q * i0, y0), (540 + q * h1, y1)], fill=190, width=4)
            for y in (800, 1130):
                d.rectangle([540 - half(y) - 26, y - 16, 540 + half(y) + 26, y + 16], fill=255)
            d.line([(540, 90), (540, 170)], fill=255, width=8)
            d.arc([540 - 200, 1190, 540 + 200, 1590], 180, 360, fill=255, width=12)
            m = np.array(im).astype(np.float32) / 255
            rg = np.random.default_rng(8)
            yl, xl = np.where(m > .9)
            k = rg.choice(len(yl), 170, replace=False)
            _p["b"] = a * np.array([24, 58, 170], np.float32) + b * np.array([130, 14, 34], np.float32) + np.array([5, 6, 16], np.float32)
            _p["b"] = _p["b"] + (m * .42 + cv2.GaussianBlur(m, (0, 0), 16) * .45)[..., None] * np.array([255, 190, 90], np.float32)
            _p["l"] = [(int(x), int(y), p) for x, y, p in zip(xl[k], yl[k], rg.uniform(0, 6.3, 170))]
            _p["c"] = [(rg.uniform(0, K.W), rg.uniform(0, K.H + 200), rg.uniform(170, 330), rg.uniform(0, 6.3), rg.integers(4), rg.uniform(12, 24)) for _ in range(75)]
        c = _p["b"].copy()
        for x, y, p in _p["l"]:
            v = np.sin(t * 5 + p)
            if v > .3:
                cv2.circle(c, (x, y), 2 + int(4 * v), (255, 240, 190), -1, cv2.LINE_AA)
        if fiesta:
            for x, y, vy, p, q, z in _p["c"]:
                y2, x2 = (y + vy * t) % (K.H + 200) - 100, x + 40 * np.sin(t * 2 + p)
                w = z * abs(np.cos(t * 5 + p)) + 3
                bx = cv2.boxPoints(((x2, y2), (w, z * 1.5), np.degrees(p + t)))
                cv2.fillConvexPoly(c, bx.astype(np.int32), ((235, 40, 54), (255, 255, 255), (255, 208, 60), (70, 120, 255))[q], cv2.LINE_AA)
        return c
    return f


# ------------------------------------------------------------ música: house a la francesa
def musica(total, sr=24000):
    """124 bpm, La menor: acordes filtrados que "respiran" con el bombo y bajo de disco. Se calla en "¿se acabó?" y explota con el campeonato."""
    b = 60 / 124
    n = int(total * sr) + 3 * sr
    rng = np.random.default_rng(75)
    lin = escenas()[1]
    pz, vu = lin[3][0] - .2, lin[3][0] + P[3]["primer"] - .15
    bat, arm = np.zeros(n), np.zeros(n)

    def add(o, t0, x, g):
        i = int(t0 * sr)
        if 0 <= i < n:
            o[i:i + len(x)] += x[:n - i] * g

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def acorde(ms, d, br):
        t = np.arange(int(d * sr)) / sr
        x = sum(np.sin(2 * np.pi * hz(m) * f * h * t + m) / h * np.exp(-h / (br * 9)) for m in ms for f in (.996, 1.004) for h in range(1, 13))
        return x * np.minimum(1, t * 200) * np.minimum(1, (d - t) * 60)

    def bajo(m, d):
        t = np.arange(int(d * sr)) / sr
        f = 2 * np.pi * hz(m) * t
        return np.tanh(2 * (np.sin(f) + .5 * np.sin(2 * f) + .25 * np.sin(3 * f))) * np.exp(-t * 3) * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 60)
    t = np.arange(int(.3 * sr)) / sr
    bombo = np.sin(2 * np.pi * (50 * t + 6 * (1 - np.exp(-t * 32)))) * np.exp(-t * 11)
    z = rng.standard_normal(int(.25 * sr))
    tn = np.arange(len(z)) / sr
    alto = z - np.convolve(z, np.ones(4) / 4, "same")
    hat, palma = alto * np.exp(-tn * 45), (z - np.convolve(z, np.ones(14) / 14, "same")) * np.exp(-tn * 22)
    ac = [(33, (60, 64, 67, 71)), (29, (60, 64, 65, 69)), (36, (59, 64, 67, 72)), (31, (59, 62, 67, 69))]      # Am9 Fmaj7 C G
    bj = ((0, 0), (.75, 0), (1.5, 12), (2, 0), (2.5, 7), (3.25, 12), (3.5, 10))

    def tramo(t0, tf, lleno):
        c = 0
        while t0 < tf - .02:
            r, ch = ac[c % 4]
            br = (.35 + .16 * (c % 4)) if not lleno else .95                      # el filtro se va abriendo
            for q, d in ((0, .7), (.75, .45), (1.5, .8), (2.5, .45), (3, .7)):
                if t0 + q * b < tf - .02:
                    add(arm, t0 + q * b, acorde(ch, d * b, br), .10)
            for q, u in bj:
                if t0 + q * b < tf - .02:
                    add(arm, t0 + q * b, bajo(r + u, .45 * b), .30)
            for q in np.arange(0, 4, .5):
                if t0 + q * b < tf - .02:
                    add(bat, t0 + q * b, bombo if q % 1 == 0 else hat, .8 if q % 1 == 0 else .26)
                    if q % 2 == 1:
                        add(bat, t0 + q * b, palma, .30)
                    if lleno:
                        add(bat, t0 + (q + .25) * b, hat, .12)
            t0 += 4 * b
            c += 1
    tramo(0, pz, False)
    tramo(vu, total + 1, True)
    x = np.arange(n) / sr
    fase = np.where(x < vu, x % b, (x - vu) % b) / b
    arm *= .25 + .75 * np.minimum(1, fase * 1.7) ** 1.3                           # respira con el bombo
    k = int((vu - pz) * sr)                                                       # subida de aire antes de volver
    s = rng.standard_normal(k)
    bat[int(pz * sr):int(pz * sr) + k] += (s - np.convolve(s, np.ones(6) / 6, "same")) * np.linspace(0, 1, k) ** 2.5 * .22
    o = arm + bat
    f = np.fft.rfft(o)
    fq = np.fft.rfftfreq(n, 1 / sr)
    o = np.fft.irfft(f * (.7 + 1.2 / (1 + (220 / np.maximum(fq, 1)) ** 4)), n)
    o = np.tanh(o / np.percentile(np.abs(o), 99.5))
    return o / np.abs(o).max()


# ------------------------------------------------------------ tomas
def escenas():
    wavs = [V + f"l{i}.wav" for i in range(6)]
    ST = [.12]
    for i, g in enumerate((.5, .5, .55, .6, .6)):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[5] + dur(5) + 1.6
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G = ST

    def p(i, k):
        return ST[i] + P[i][k]
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    low = dict(frm=(0, 400), s0=1.15, dur=.35, depth=0)
    chica = dict(frm=(0, -300), dur=.35, depth=0)
    sello = dict(s0=1.7, dur=.25, depth=0)
    izq, der = dict(frm=(-800, 0), rot0=20, dur=.4, depth=0), dict(frm=(800, 0), rot0=-20, dur=.4, depth=0)
    ch = dict(bg=fondo, fs=.70, dy=400, cam=[(0, 1, 540, 960)])
    J = (("30", "MESSI", "messi", 195, -4, "2023"), ("10", "NEYMAR", "ney", 540, 0, "2023"), ("7", "MBAPPÉ", "mba", 885, 4, "2024"))
    jer = lambda n, w: cutout(n + ".png", w)
    x3 = lambda y, t0=-1, **k: [El(carta(a, b_), x, y, t0, rot=r, depth=0, **k) for a, b_, _, x, r, _ in J]

    caen = []
    for a, b_, k, x, r, an in J:
        t = p(2, k) + .25
        caen += [El(carta(a, b_), x, 520, C - .1, t1=t + .16, rot=r, depth=0, dur=.05), El(carta(a, b_, True), x, 520, t - .02, rot=r, depth=0, dur=.05, float_=5),
                 El(fuera(), x, 470, t, rot=12, **sello), El(badge(an, 210, 92, 66), x, 800, t + .12, **low)]
    shots = [
        dict(t0=0, t1=p(0, "nunca") - .1, pose="sorpresa", **ch, els=[
            El(cinta("los tres, en el PSG", 92), 540, 120, -1, depth=0), *x3(480),
            El(BIG("¿CUÁNTAS", 230, gold=True, sy=.9), 540, 805, -1, t1=p(0, "juntos") - .05, depth=0),
            El(BIG("CHAMPIONS?", 230, gold=True, sy=.9), 540, 1035, -1, t1=p(0, "juntos") - .05, depth=0),
            *[El(carta(a, b_, w=350, h=486), x, 480, p(0, k) - .05, t1=p(0, k) + .55, s0=.88, dur=.18, rot=r, depth=0) for a, b_, k, x, r, _ in J],
            El(BL("¡JUNTOS!", 330, sy=1.0), 540, 930, p(0, "juntos"), **low)]),
        dict(t0=p(0, "nunca") - .1, t1=B - .1, pose="piensa", **ch, els=[
            El(cinta("Champions con el PSG", 86), 540, 120, p(0, "nunca") - .1, **chica),
            *[El(carta(a, b_, w=190, h=264), x, 330, p(0, "nunca") - .1, dur=.2, rot=r, depth=0) for (a, b_, _, _, r, _), x in zip(J, (300, 540, 780))],
            El(BIG("= 0", 470, gold=True, sy=1.0), 540, 720, p(0, "nunca") + .3, **sello)]),
        dict(t0=B - .1, t1=p(1, "ido") - .15, pose="piensa", **ch, els=[
            El(BL("¿CUÁNDO", 330, sy=1.0), 540, 240, B, **top), El(BIG("LA GANÓ?", 330, gold=True, sy=1.0), 540, 560, B + .25, **top),
            El(copa(250), 170, 1010, B + .4, **izq, rot=-8, float_=6), El(copa(250), 915, 1010, B + .55, **der, rot=8, float_=6)]),
        dict(t0=p(1, "ido") - .15, t1=C - .1, pose="sorpresa", **ch, els=[
            El(cinta("cuando ya se habían ido", 86), 540, 120, p(1, "ido") - .1, **chica), *x3(450, p(1, "ido"), frm=(0, -500), dur=.4),
            El(BIG("¡LOS TRES!", 300, gold=True, sy=1.0), 540, 840, p(1, "tres") - .05, **sello)]),
        dict(t0=C - .1, t1=D - .1, pose="piensa", **ch, els=[El(cinta("se fueron uno por uno", 86), 540, 120, C, **chica), *caen]),
        dict(t0=D - .1, t1=p(3, "no") - .08, pose="piensa", **ch, els=[
            El(BL("¿SE ACABÓ", 330, sy=1.0), 540, 300, D, **top), El(BL("EL EQUIPO?", 330, sy=1.0), 540, 640, D + .3, **top)]),
        dict(t0=p(3, "no") - .08, t1=p(3, "primer") - .12, pose="guino", **ch, els=[El(BIG("¡NO!", 760, gold=True, sy=1.0), 540, 480, p(3, "no") - .08, **sello)]),
        dict(t0=p(3, "primer") - .12, t1=p(3, "cinco") - .15, pose="saluda", **{**ch, "fs": .64, "dy": 470, "bg": paris()}, els=[
            El(cinta("primer año sin ellos: 24/25", 82), 540, 110, p(3, "primer") - .1, **chica),
            El(jer("psg_2425_cuarta", 800), 540, 590, p(3, "primer"), **izq, float_=6),
            El(copa(330), 190, 800, p(3, "camp"), rot=-8, **low, float_=5),
            El(BIG("¡CAMPEONES!", 270, gold=True, sy=1.0), 540, 1100, p(3, "camp") - .05, **low)]),
        dict(t0=p(3, "cinco") - .15, t1=E - .1, pose="sorpresa", **{**ch, "bg": paris()}, els=[
            *[El(marcador(g), 540, 330, p(3, "cinco") - .15 + g * .11, t1=(p(3, "cinco") - .15 + (g + 1) * .11) if g < 5 else 99, dur=.001, depth=0) for g in range(6)],
            El(BL("LA GOLEADA MÁS GRANDE", 210, sy=1.1), 540, 630, p(3, "cinco") + .75, **top),
            El(BL("EN UNA FINAL DE CHAMPIONS", 200, sy=1.1), 540, 820, p(3, "cinco") + .9, **top)]),
        dict(t0=E - .1, t1=p(4, "anio") - .12, pose="piensa", **ch, els=[El(BL("¿FUE", 380, sy=1.0), 540, 260, E, **top), El(BIG("SUERTE?", 400, gold=True, sy=1.0), 540, 640, E + .25, **top)]),
        dict(t0=p(4, "anio") - .12, t1=G - .1, pose="sorpresa", **{**ch, "fs": .64, "dy": 470, "bg": paris()}, els=[
            El(cinta("al año siguiente: 25/26", 86), 540, 110, p(4, "anio") - .1, **chica),
            El(jer("psg_2526_local", 740), 540, 590, p(4, "anio"), **der, float_=6),
            El(copa(370, "2025"), 180, 800, p(4, "volv") - .1, **izq, rot=-7), El(copa(370, "2026"), 900, 800, p(4, "volv") + .35, **sello, rot=7),
            El(BIG("¡OTRA VEZ!", 290, gold=True, sy=1.0), 540, 1105, p(4, "volv") + .1, **low)]),
        dict(t0=G - .1, t1=p(5, "leo") - .1, pose="guino", **ch, els=[
            El(cinta("¿qué gana más?", 100), 540, 130, G, **chica),
            El(jer("psg_2122_visita", 510), 280, 560, G + .1, **izq, float_=6),
            El(jer("psg_2627_local", 540), 795, 560, G + .3, **der, float_=6),
            El(BL("ESTRELLAS", 200, 460, sy=1.0), 280, 880, p(5, "estr"), **low), El(BIG("EQUIPO", 220, 460, gold=True, sy=1.0), 795, 880, p(5, "equipo"), **low)]),
        dict(t0=p(5, "leo") - .1, t1=fin, pose="saluda", **ch, els=[
            El(BL("¿ESTRELLAS", 300, sy=1.0), 540, 230, p(5, "leo") - .05, **top), El(BIG("O EQUIPO?", 330, gold=True, sy=1.0), 540, 530, p(5, "leo") + .1, **top),
            El(badge("COMENTA", 620, 150, 110), 540, 800, p(5, "leo") + .35, **sello),
            El(jer("psg_2627_visita", 380), 170, 1130, p(5, "leo") + .3, **izq, rot=-6, float_=6), El(jer("psg_2526_local", 370), 915, 1130, p(5, "leo") + .45, **der, rot=6, float_=6),
            El(badge("footballfrenzyshop.store", 740, 104, 62), 540, 1660, p(5, "leo") + .7, **low)]),
    ]
    for x in shots:                              # todo un poco más abajo: arriba va la interfaz de Instagram
        for e in x["els"]:
            if e.y < 1150:
                e.y += 70
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]]
    cues += [(p(0, k), "pop") for k in ("messi", "ney", "mba")] + [(p(2, k) + .25, "hit") for k in ("messi", "ney", "mba")]
    cues += [(t, "hit") for t in (p(0, "nunca") + .3, p(1, "tres"), p(3, "no"), p(3, "camp"), p(3, "cinco") + .4, p(4, "volv") + .35, p(5, "leo") + .35)]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.35, .92)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/psg", exist_ok=True)
        import psg
        K.make(psg.escenas, HERE + "out/psg/estrellas-o-equipo.mp4")
