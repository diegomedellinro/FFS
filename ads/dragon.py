"""Reel de Año Nuevo "¡Estrena dragón!": Real Madrid tercera 14/15 manga larga Ronaldo, con Frenzy Madrid (30 dic 2026).

Tradición mexicana (calzón rojo = amor, amarillo = dinero) y remate: "este 2027 no estrenes calzones, ¡estrena dragón!".
Datos comprobados: la diseñó Yohji Yamamoto para adidas en 2014 y su firma va dentro del cuello (hypebeast, nssmag, footballfashion.org).
Calzones, tendedero, fuegos artificiales y brasas son dibujo propio; las fotos de la jersey son de la ficha de la tienda.
Voz: $FRENZY_VOZ/dragon/l0..l7. Uso: python3 dragon.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, badge, cutout, ease, FPS, HERE, W, H
from messi import fit
from madrid import cinta
from pauta3x2 import BLA
import tipos
from tipos import dur
import frenzy as fz

V = tipos.V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "dragon/"
P = [dict(rojo=1.0, amor=1.9, ama=2.6, din=3.7), dict(fut=1.2), dict(dra=1.0), dict(anio=1.3, sec=3.3, cue=4.0),
     dict(firma=1.0, jap=2.6), dict(siete=.8), dict(cal=2.0, dra=3.0), dict(ama=.6, dra=1.2, leo=2.2)]
P_ = os.path.join(V, "tiempos.json")
if os.path.exists(P_):
    import json
    P = json.load(open(P_))
ORO, ROJO, AMA, BRASA = (255, 208, 60), (222, 24, 38), (250, 196, 24), (255, 120, 30)


def BIG(txt, size, w=960, **k):
    return fit(K.BIG(txt, size, **k), w)


def BL(txt, size, w=960, **k):
    return fit(BLA(txt, size, **k), w)


def calzon(col, simbolo, w=400):
    """Calzón de caricatura colgado con dos pinzas."""
    im = Image.new("RGBA", (1000, 940), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    osc = tuple(int(c * .62) for c in col)
    cl = tuple(int(c + (255 - c) * .30) for c in col)
    d.polygon([(110, 230), (890, 230), (965, 830), (570, 860), (500, 560), (430, 860), (35, 830)], fill=col + (255,), outline=(20, 14, 20), width=16)
    d.polygon([(780, 240), (882, 240), (955, 822), (850, 832)], fill=osc + (255,))
    d.line([(500, 300), (500, 560)], fill=osc, width=12)
    for a, b in (((44, 790), (432, 818)), ((568, 818), (956, 790))):
        d.line([a, b], fill=osc, width=12)
    d.rounded_rectangle([88, 150, 912, 290], 26, fill=cl + (255,), outline=(20, 14, 20), width=16)
    for x in range(130, 890, 42):
        d.line([(x, 172), (x, 268)], fill=osc, width=6)
    for x, y, s in ((230, 420, 1), (400, 610, .8), (235, 700, .95), (650, 420, .9), (640, 690, 1), (770, 560, .8)):
        if simbolo == "$":
            d.text((x, y), "$", font=F("Anton.ttf", int(170 * s)), fill=(28, 120, 58), anchor="mm")
        else:
            r = 34 * s
            d.ellipse([x - 2 * r, y - r, x, y + r], fill="white")
            d.ellipse([x, y - r, x + 2 * r, y + r], fill="white")
            d.polygon([(x - 1.86 * r, y + .45 * r), (x + 1.86 * r, y + .45 * r), (x, y + 2.4 * r)], fill="white")
    for x in (190, 810):
        d.rounded_rectangle([x - 24, 20, x + 24, 210], 12, fill=(214, 164, 98), outline=(70, 44, 20), width=8)
        d.line([(x, 34), (x, 196)], fill=(120, 80, 36), width=6)
    a = np.array(im.resize((w, int(w * .94)), Image.LANCZOS))
    return a


def misterio(w=400):
    """Silueta de la jersey con signo de interrogación, colgada."""
    j = Image.open(HERE + "src/rm1415_third_ls.png").convert("RGBA")
    j = j.resize((w, j.height * w // j.width), Image.LANCZOS)
    a = np.array(j)
    a[..., :3] = (38, 30, 44)
    p = np.pad(a, ((60, 40), (40, 40), (0, 0)))
    g = cv2.GaussianBlur(p[..., 3], (0, 0), 16)
    k = p[..., 3:] / 255
    p[..., :3] = p[..., :3] * k + np.array(ORO) * (1 - k)
    p[..., 3] = np.maximum(p[..., 3], g)
    im = Image.fromarray(p)
    ImageDraw.Draw(im).text((im.width / 2, im.height * .52), "?", font=F("Anton.ttf", int(w * .62)), fill=ORO, anchor="mm")
    return np.array(im)


_d = {}


def capas(w):
    """Jersey ampliada y capa del dragón sola (gris azulado dentro del torso, sin letras ni escudos)."""
    if w not in _d:
        im = Image.open(HERE + "src/rm1415_third_ls.png").convert("RGBA")
        a = np.array(im).astype(np.float32)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        lum = a[..., :3].mean(2)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        torso = (xx > 150) & (xx < 497) & (yy > 175) & (yy < 655)
        m = np.clip((lum - 36) / 60, 0, 1) * np.clip((b - r - 3) / 10, 0, 1) * torso * (a[..., 3] > 200)
        letras = cv2.dilate(((lum > 165) | ((r - b) > 40)).astype(np.uint8), np.ones((7, 7), np.uint8))
        m = m * (1 - cv2.GaussianBlur(letras.astype(np.float32), (0, 0), 1.2))
        h = im.height * w // im.width
        jp = np.array(im.resize((w, h), Image.LANCZOS))
        q = jp[..., :3].astype(np.float32)
        jp[..., :3] = np.clip(q + .7 * (q - cv2.GaussianBlur(q, (0, 0), 3)), 0, 255)
        m = np.clip(cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC), 0, 1)
        _d[w] = jp, m, cv2.GaussianBlur(m, (0, 0), 14)
    return _d[w]


def noche(brasas=False, fuegos=True, linea=False):
    """Noche de Año Nuevo: brillo rojo de la marca, fuegos artificiales propios y, si se pide, tendedero o brasas."""
    if "n" not in _d:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = np.exp(-(((xx - 540) / 660) ** 2 + ((yy - 860) / 760) ** 2))[..., None]
        _d["n"] = a * np.array([150, 12, 26], np.float32) + (1 - yy / H)[..., None] * np.array([14, 12, 40], np.float32) + np.array([7, 4, 8], np.float32)
        rg = np.random.default_rng(27)
        _d["f"] = [(rg.uniform(90, 990), rg.uniform(170, 900), rg.uniform(150, 290), rg.uniform(0, 6.3), i) for i in range(12)]
        _d["b"] = rg.random((90, 5))

    def f(t):
        c = _d["n"].copy()
        if fuegos:
            g = np.zeros((H // 2, W // 2, 3), np.float32)
            for i, (x, y, r, p, q) in enumerate(_d["f"]):
                u = ((t + i * .42) % 5.04) / 1.7
                if u < 1:
                    e = 1 - (1 - u) ** 3
                    col = np.array((ORO, (255, 70, 80), (255, 255, 255), (120, 170, 255))[q % 4], np.float32) * (1 - u) ** 1.3
                    for k in range(26):
                        for rr, z in ((1, 1), (.62, .7)):
                            an = p + k * 2 * np.pi / 26 + (rr < 1) * .12
                            v = np.array([np.cos(an), np.sin(an)])
                            a0 = (np.array([x, y]) + v * r * rr * max(0, e - .16) + (0, 60 * u * u)) / 2
                            a1 = (np.array([x, y]) + v * r * rr * e + (0, 60 * u * u)) / 2
                            cv2.line(g, tuple(int(n) for n in a0), tuple(int(n) for n in a1), tuple(float(n) * z for n in col), 2, cv2.LINE_AA)
            g = g + 1.4 * cv2.GaussianBlur(g, (0, 0), 7)
            c += cv2.resize(g, (W, H)) * .75
        if brasas:
            g = np.zeros((H // 2, W // 2, 3), np.float32)
            for x, y, v, p, s in _d["b"]:
                yy = (1.05 - (y + t * (.10 + .16 * v)) % 1.1) * H
                xx = x * W + 50 * np.sin(t * (1 + v) + p * 6.3)
                cv2.circle(g, (int(xx / 2), int(yy / 2)), 1 + int(3.4 * s), tuple(float(n) * (.5 + .5 * np.sin(t * 7 + p * 9)) for n in BRASA), -1, cv2.LINE_AA)
            c += cv2.resize(g + 1.5 * cv2.GaussianBlur(g, (0, 0), 6), (W, H))
        if linea:
            xs = np.arange(-20, W + 21, 20)
            pts = np.stack([xs, 355 + 34 * np.sin(np.pi * np.clip(xs / W, 0, 1)) + 3 * np.sin(t * 2)], 1).astype(np.int32)
            cv2.polylines(c, [pts], False, (236, 226, 206), 7, cv2.LINE_AA)
        return c
    return f


def bestia(t0, t1, w0=960, w1=1080, cy=820, prende=0.0, apaga=False):
    """La jersey a toda pantalla con el dragón que se enciende como brasa, de abajo hacia arriba."""
    fn = noche(brasas=True, fuegos=False)
    jp, m, gl = capas(1100)
    h, w = m.shape
    fila = np.linspace(0, 1, h)[:, None]

    def f(t):
        c = np.clip(fn(t), 0, 255)
        u = ease((t - t0 - prende) / 1.1)
        fr = np.clip((fila - (1.15 - 1.3 * u)) / .14, 0, 1)
        lat = (.8 + .2 * np.sin(t * 6)) * (1 - .85 * ease((t - t1 + 1.1) / .9) if apaga else 1)   # al final se ve su color real
        borde = np.clip(1 - np.abs(fila - (1.12 - 1.3 * u)) / .07, 0, 1) * (u < 1)
        col = jp[..., :3].astype(np.float32) * .95
        col += (m * fr * lat)[..., None] * np.array([255, 120, 26], np.float32) * 1.25 + (gl * fr * lat)[..., None] * np.array([255, 60, 10], np.float32) * .6
        col += (m * borde)[..., None] * 255
        s = np.dstack([np.clip(col, 0, 255), jp[..., 3]]).astype(np.uint8)
        z = (w0 + (w1 - w0) * ease((t - t0) / max(.1, t1 - t0)) * 1.0) / w
        x = 540 + (6 * np.sin(t * 38) * (1 - u) if t > t0 + prende else 0)
        K.blit(c, s, x, cy, z)
        return np.clip(c, 0, 255)
    return f


def cuello(t0, tz, t1):
    """Foto del cuello de la tienda: toma abierta y acercamiento a la firma."""
    if "c" not in _d:
        a = np.array(Image.open(HERE + "src/rm1415_cuello.jpg").convert("RGB")).astype(np.float32)
        k = np.clip((a[..., 2] - a[..., 0] - 40) / 70, 0, 1)
        k = cv2.GaussianBlur(cv2.dilate(k, np.ones((3, 3))), (0, 0), .8)[..., None]
        q = a.copy()
        q[..., 2] = np.minimum(q[..., 2], np.maximum(q[..., 0], q[..., 1]) + 12)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        fo = np.exp(-(((xx - 480) / 520) ** 2 + ((yy - 120) / 420) ** 2))[..., None] * np.array([150, 14, 28]) + 8
        a = q * (1 - k) + fo * k
        lz = np.clip((a.shape[0] - np.arange(a.shape[0])) / 260, 0, 1)[:, None, None]      # se funde a negro antes de que acabe la foto
        a = a * lz + 10 * (1 - lz)
        _d["c"] = cv2.copyMakeBorder(a.astype(np.float32), 700, 1200, 700, 700, cv2.BORDER_REPLICATE)

    def f(t):
        u = ease((t - tz) / .9)
        z = np.exp(np.log(1.62) + (np.log(4.6) - np.log(1.62)) * u) * (1 + .015 * (t - t0))
        fx, fy = 470 + (352 - 470) * u, 330 + (202 - 330) * u
        M = np.float32([[z, 0, 540 - z * (fx + 700)], [0, z, 640 - z * (fy + 700)]])
        c = cv2.warpAffine(_d["c"], M, (W, H), flags=cv2.INTER_CUBIC)
        if u > .95:                                                          # trazo que rodea la firma
            e = ease((t - tz - .9) / .45)
            cv2.ellipse(c, (545, 640), (425, 165), -4, -100, -100 + 360 * float(e), (226, 26, 40), 13, cv2.LINE_AA)
        c = c * np.clip(1.02 - np.clip((np.arange(H) - 1000) / 900, 0, .75), 0, 1)[:, None, None]
        return np.clip(c, 0, 255)
    return f


# ------------------------------------------------------------ música: cumbia de fiesta que se vuelve "bestia"
def musica(total, sr=24000):
    """Cumbia propia (100 bpm, La menor) para los calzones; silencio en la pregunta; con el dragón, tambores graves y escala pentatónica."""
    b = 60 / 100
    n = int(total * sr) + 3 * sr
    rng = np.random.default_rng(2027)
    lin = escenas()[1]
    corte, vu = lin[1][0] - .15, lin[2][0] + P[2]["dra"] - .1
    o = np.zeros(n)

    def add(t0, x, g):
        i = int(t0 * sr)
        if 0 <= i < n:
            o[i:i + len(x)] += x[:n - i] * g

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def nota(m, d, br=5, dec=2.5, vib=0.0):
        t = np.arange(int(d * sr)) / sr
        fa = 2 * np.pi * hz(m) * t + vib * np.sin(2 * np.pi * 5.5 * t)
        x = sum(np.sin(fa * h) / h * np.exp(-h / br) for h in range(1, 12))
        return x * np.exp(-t * dec) * np.minimum(1, t * 250) * np.minimum(1, (d - t) * 50)

    z = rng.standard_normal(int(.3 * sr))
    tn = np.arange(len(z)) / sr
    alto = z - np.convolve(z, np.ones(4) / 4, "same")
    guiro = alto * (.4 + .6 * np.sign(np.sin(2 * np.pi * 46 * tn))) * np.minimum(1, tn * 40) * np.exp(-tn * 14)
    corto = alto * np.exp(-tn * 50)
    t = np.arange(int(.9 * sr)) / sr
    bombo = np.sin(2 * np.pi * (52 * t + 5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 9)
    taiko = (np.sin(2 * np.pi * (62 * t + 4 * (1 - np.exp(-t * 20)))) + .5 * np.sin(2 * np.pi * 118 * t) * np.exp(-t * 9)) * np.exp(-t * 5)
    taiko[:len(z)] += (z - np.convolve(z, np.ones(20) / 20, "same")) * np.exp(-tn * 60) * .5
    conga = np.sin(2 * np.pi * (210 * t + 3 * (1 - np.exp(-t * 40)))) * np.exp(-t * 20)
    ac = [(45, (57, 60, 64)), (50, (57, 62, 65)), (40, (56, 59, 64)), (45, (57, 60, 64))]
    mel = [(76, 0, .5), (74, .5, .5), (72, 1, .75), (71, 2, .5), (72, 2.5, .5), (69, 3, .9)], [(77, 0, .5), (76, .5, .5), (74, 1, .75), (72, 2, .5), (74, 2.5, .5), (69, 3, .9)], \
          [(76, 0, .5), (74, .5, .5), (71, 1, .75), (68, 2, .5), (71, 2.5, .5), (74, 3, .9)], [(72, 0, .5), (71, .5, .5), (69, 1, 1.5), (76, 3, .5), (72, 3.5, .5)]

    def cumbia(t0, tf):
        c = 0
        while t0 < tf - .02:
            r, ch = ac[c % 4]
            ev = [(q, guiro, .30) for q in range(4)] + [(q + .5, corto, .22) for q in range(4)] + [(q + .75, corto, .22) for q in range(4)]
            ev += [(0, bombo, .8), (2, bombo, .8), (1.5, conga, .4), (3, conga, .35), (3.5, conga, .45)]
            ev += [(0, nota(r, .9 * b, 4, 2), .7), (1, nota(r + 7, .5 * b, 4, 3), .55), (1.5, nota(r + 12, .5 * b, 4, 3), .5), (2, nota(r, .9 * b, 4, 2), .7), (3, nota(r + 7, .8 * b, 4, 3), .55)]
            ev += [(q + .5, nota(m, .32 * b, 6, 5), .16) for q in range(4) for m in ch]
            ev += [(q, nota(m, d * b, 8, 1.6, .18), .24) for m, q, d in mel[c % 4]]
            for q, x, g in ev:
                if t0 + q * b < tf - .02:
                    add(t0 + q * b, x, g)
            t0 += 4 * b
            c += 1

    def fiera(t0, tf):
        c = 0
        pen = [[(69, 0), (72, .75), (74, 1.5), (76, 2), (74, 3), (72, 3.5)], [(76, 0), (79, .75), (81, 1.5), (79, 2.5), (76, 3)],
               [(74, 0), (76, .75), (72, 1.5), (69, 2), (67, 3), (69, 3.5)], [(69, 0), (69, 1), (72, 1.5), (76, 2), (81, 3)]]
        while t0 < tf - .02:
            r = (33, 33, 29, 31)[c % 4]
            ev = [(q, taiko, g) for q, g in ((0, 1.0), (.75, .55), (1.5, .8), (2, .95), (2.75, .5), (3.25, .55), (3.5, .75))]
            ev += [(q / 4, corto, .16 if q % 2 else .26) for q in range(16)] + [(1, guiro, .5), (3, guiro, .5)]
            ev += [(0, nota(r + 12, 1.9 * b, 7, .8), .6), (2, nota(r + 12, 1.9 * b, 7, .8), .6), (0, nota(r + 19, 3.8 * b, 6, .5), .25)]
            ev += [(q, nota(m, 1.1 * b, 9, 4.5, .1), .42) for m, q in pen[c % 4]] + [(q + .02, nota(m - 12, 1.1 * b, 7, 4), .25) for m, q in pen[c % 4]]
            for q, x, g in ev:
                if t0 + q * b < tf - .02:
                    add(t0 + q * b, x, g)
            t0 += 4 * b
            c += 1
    cumbia(0, corte)
    k = int((vu - corte) * sr)                                                   # redoble y aire que sube
    s = rng.standard_normal(k)
    o[int(corte * sr):int(corte * sr) + k] += (s - np.convolve(s, np.ones(6) / 6, "same")) * np.linspace(0, 1, k) ** 3 * .4
    q, paso = corte + .3, .30
    while q < vu - .05:
        add(q, taiko, .25 + .5 * (q - corte) / (vu - corte))
        q += paso
        paso = max(.075, paso * .88)
    fiera(vu, total + 1)
    f = np.fft.rfft(o)
    fq = np.fft.rfftfreq(n, 1 / sr)
    o = np.fft.irfft(f * (.75 + .9 / (1 + (200 / np.maximum(fq, 1)) ** 4)), n)
    o = np.tanh(o / np.percentile(np.abs(o), 99.3))
    return o / np.abs(o).max()


# ------------------------------------------------------------ tomas
def escenas():
    wavs = [V + f"l{i}.wav" for i in range(8)]
    ST = [.12]
    for i, g in enumerate((.45, .35, 1.0, .75, .5, .55, .6)):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[7] + dur(7) + 1.5
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I, J = ST

    def p(i, k):
        return ST[i] + P[i][k]
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    low = dict(frm=(0, 400), s0=1.15, dur=.35, depth=0)
    sello = dict(s0=1.7, dur=.25, depth=0)
    izq, der = dict(frm=(-800, 0), rot0=20, dur=.4, depth=0), dict(frm=(800, 0), rot0=-20, dur=.4, depth=0)
    ch = dict(ver="madrid", fs=.70, dy=430, cam=[(0, 1, 540, 960)])
    solo = dict(pose=None, cam=[(0, 1, 540, 960)])
    cr, ca, mi = calzon(ROJO, "c"), calzon(AMA, "$"), misterio(330)
    ten = noche(linea=True)
    dj = cutout("rm1415_third_ls.png", 700, glow=BRASA, sharp=.5)
    x_ama = p(0, "ama") - .1
    shots = [
        dict(t0=0, t1=x_ama, pose="saluda", bg=ten, **ch, els=[
            El(BL("EN AÑO NUEVO", 210, sy=1.0), 540, 215, -1, depth=0),
            El(cr, 285, 560, -1, float_=7, depth=0), El(calzon(AMA, "$"), 795, 560, -1, float_=-7, depth=0),
            El(calzon(ROJO, "c", 500), 300, 600, p(0, "rojo") - .05, s0=.8, dur=.25, rot=-3, float_=6, depth=0),
            El(BIG("AMOR", 300, 480), 300, 930, p(0, "amor") - .1, **low)]),
        dict(t0=x_ama, t1=B - .15, pose="guino", bg=ten, **ch, els=[
            El(BL("EN AÑO NUEVO", 210, sy=1.0), 540, 215, -1, depth=0),
            El(cr, 270, 560, -1, float_=7, depth=0), El(calzon(AMA, "$", 500), 780, 600, x_ama, s0=.8, dur=.25, rot=3, float_=6, depth=0),
            El(BIG("AMOR", 200, 330), 270, 860, -1, depth=0),
            El(BIG("DINERO", 300, 480, gold=True), 780, 930, p(0, "din") - .1, **low)]),
        dict(t0=B - .15, t1=C - .12, pose="piensa", bg=ten, **ch, els=[
            El(cinta("¿y para los que amamos", 84), 540, 190, B - .1, **top),
            El(calzon(ROJO, "c", 230), 135, 500, -1, float_=5, depth=0), El(calzon(AMA, "$", 230), 945, 500, -1, float_=-5, depth=0),
            El(mi, 540, 565, B, frm=(0, -500), dur=.4, float_=6, depth=0),
            El(BIG("EL FUTBOL?", 290, sy=1.0), 540, 905, p(1, "fut") - .1, **low)]),
        dict(t0=C - .12, t1=D - .15, bg=bestia(C - .12, D - .15, 880, 1010, 830, max(0, P[2]["dra"] - .1)), **solo, els=[
            El(cinta("una jersey con un", 92), 540, 250, C - .05, t1=p(2, "dra") - .1, **top),
            El(BIG("DRAGÓN", 420, gold=True, sy=1.0), 540, 1490, p(2, "dra") - .05, **sello)]),
        dict(t0=D - .15, t1=p(3, "sec") - .3, pose="saluda", bg=noche(brasas=True), **ch, els=[
            El(dj, 540, 610, D - .1, **izq, float_=6),
            El(badge("REAL MADRID", 560, 118, 84), 540, 205, D + .1, **top),
            El(BIG("2014", 330, gold=True, sy=1.0), 540, 985, p(3, "anio") - .05, **low)]),
        dict(t0=p(3, "sec") - .3, t1=G - .15, bg=cuello(p(3, "sec") - .3, p(3, "cue") - .1, G), **solo, els=[
            El(BL("ESCONDE UN", 220, sy=1.0), 540, 1130, p(3, "sec") - .25, t1=E - .1, **low), El(BIG("SECRETO", 330, gold=True, sy=1.0), 540, 1370, p(3, "sec") - .05, t1=E - .1, **low),
            El(BL("¡ES LA FIRMA", 230, sy=1.0), 540, 1080, p(4, "firma") - .1, **low), El(BIG("DEL DISEÑADOR!", 250, gold=True, sy=1.0), 540, 1300, p(4, "firma") + .15, **low),
            El(cinta("Yohji Yamamoto, japonés", 80), 540, 1480, p(4, "jap") - .1, **low)]),
        dict(t0=G - .15, t1=I - .15, pose="sorpresa", bg=noche(brasas=True), **ch, els=[
            El(cutout("cr7_1415.png", 780, glow=BRASA, sharp=.5), 540, 640, G - .1, **der, float_=6),
            El(BIG("EL 7 DE RONALDO", 260, gold=True, sy=1.0), 540, 1090, p(5, "siete") - .05, **low)]),
        dict(t0=I - .15, t1=p(6, "dra") - .15, pose="piensa", bg=noche(), **ch, els=[
            El(BIG("2027", 380, gold=True, sy=1.0), 540, 300, I - .1, **top),
            El(BL("NO ESTRENES", 220, sy=1.0), 540, 560, p(6, "cal") - .75, **low),
            El(calzon(ROJO, "c", 380), 300, 850, p(6, "cal") - .2, **izq, rot=-7, float_=6), El(calzon(AMA, "$", 380), 780, 850, p(6, "cal"), **der, rot=7, float_=6)]),
        dict(t0=p(6, "dra") - .15, t1=J - .12, bg=bestia(p(6, "dra") - .15, J, 940, 1060, 860, apaga=True), **solo, els=[
            El(BL("¡ESTRENA", 300, sy=1.0), 540, 250, p(6, "dra") - .1, **top), El(BIG("DRAGÓN!", 420, gold=True, sy=1.0), 540, 1500, p(6, "dra") + .3, **sello)]),
        dict(t0=J - .12, t1=fin, pose="guino", bg=ten, **ch, els=[
            El(BL("¿CUÁL VAS A USAR?", 190, sy=1.0), 540, 215, J - .05, **top),
            El(calzon(ROJO, "c", 290), 170, 530, J, frm=(0, -400), dur=.35, float_=5, depth=0), El(calzon(AMA, "$", 290), 910, 530, p(7, "ama") - .1, frm=(0, -400), dur=.35, float_=-5, depth=0),
            El(cutout("rm1415_third_ls.png", 420, glow=BRASA, sharp=.5), 540, 610, p(7, "dra") - .1, frm=(0, -500), dur=.4, float_=6, depth=0),
            El(badge("1", 96, 96, 74), 170, 725, J + .15, **sello), El(badge("2", 96, 96, 74), 910, 725, p(7, "ama") + .05, **sello), El(badge("3", 96, 96, 74), 540, 890, p(7, "dra") + .15, **sello),
            El(badge("COMENTA TU NÚMERO", 800, 130, 88), 540, 1040, p(7, "leo"), **low),
            El(badge("footballfrenzyshop.store", 740, 104, 62), 540, 1660, p(7, "leo") + .4, **low)]),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]]
    cues += [(t, "pop") for t in (p(0, "rojo"), x_ama + .05, J, p(7, "ama"), p(7, "dra"))]
    cues += [(t, "hit") for t in (p(2, "dra") - .05, p(3, "anio"), p(5, "siete"), p(6, "dra"), p(7, "leo"))]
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
        os.makedirs(HERE + "out/dragon", exist_ok=True)
        import dragon
        K.make(dragon.escenas, HERE + "out/dragon/estrena-dragon.mp4")
