"""Reel de Frenzy "La jersey con la que se despidió Zidane" (29 dic 2026): Francia visitante 2006, final del Mundial.

Fondo: video que mandó el dueño, sin su audio y fuera del repo. Antes: ffmpeg -i video.mov -an -vf fps=30 -q:v 2 $FRANCIA/fr/%04d.jpg
Se evitan los tramos de la bolsa y las etiquetas (0 a 3.4 s y 4.3 a 8 s). Datos: gol de penal picado al 7' que pegó en el travesaño, 1-1,
expulsado al 110' por un cabezazo, Italia gana 5-3 en penales y Zidane es Balón de Oro del Mundial (Wikipedia, NPR, FIFA).
El penal y la tarjeta son dibujos propios. La jersey 2006 NO está en la tienda (solo la 1998): el cierre no la ofrece a la venta.
Uso: python3 francia.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, badge, FPS, HERE, W, H
from messi import fit
from madrid import cinta
from pauta3x2 import BLA
import tipos
from tipos import dur
import frenzy as fz

V = tipos.V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "francia/"
S = os.environ.get("FRANCIA", "/tmp/claude-0/s/663685939626/scratchpad/francia/")
P = [dict(ley=1.46, como=2.14, exp=3.08), dict(anio=.8, fra=1.84, ult=3.1, prof=4.0), dict(penal=.94, que=1.4, pica=2.16, gol=2.76),
     dict(diez=.36, dicen=1.18, resp=2.0, cab=2.9, roja=3.58), dict(pen=.92, quien=1.74, mun=3.04, zid=3.72), dict(borda=1.06, final=2.2), dict(genio=.9, vill=1.46, com=2.14)]
AZ, RO = (38, 74, 170), (214, 24, 36)
_c = {}
y_ = np.linspace(0, 1, H)
SH = (1.0 - .55 * np.clip(1 - y_ / .34, 0, 1) ** .7 - .55 * np.clip((y_ - .68) / .30, 0, 1))[:, None, None]


def BIG(*a, **k):
    return fit(K.BIG(*a, **k), 960)


def toma(t0, t1, a, b, k0, k1, gris=0, luz=1.0):
    """Segundos a..b del video estirados a [t0, t1]; k = (zoom, x, y), con (x, y) de 0 a 1 llevado a y=930. gris = 0 color, 1 blanco y negro."""
    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0)))
        q = min(747.0, (a + (b - a) * u) * 30)
        i = int(q)
        im = cv2.imread(f"{S}fr/{i + 1:04d}.jpg").astype(np.float32)
        if q - i > .1:
            im = im * (1 - q + i) + cv2.imread(f"{S}fr/{i + 2:04d}.jpg") * (q - i)
        z, x, y = (p + (r - p) * K.ease(u) for p, r in zip(k0, k1))
        s = W / 576 * z
        tx, ty = min(0, max(W - 576 * s, W / 2 - x * 576 * s)), min(0, max(H - 1024 * s, 930 - y * 1024 * s))
        im = cv2.warpAffine(im, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        im = im + .5 * (im - cv2.GaussianBlur(im, (0, 0), 2.5))
        im = np.clip(im[..., ::-1], 0, 255)
        if gris:
            g = im.mean(2, keepdims=True) * np.array([1.0, .97, .97], np.float32)
            im = im * (1 - gris) + g * gris
        return im * SH * luz
    return f


# ------------------------------------------------------------ dibujos
def bug(minuto, fra, ita, pen=None, w=760):
    """Marcador de transmisión: FRA 1 - 0 ITA y minuto."""
    h = 108
    im = Image.new("RGBA", (w + 40, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([20, 30, 20 + w, 30 + h], 16, fill=(0, 0, 0, 170))
    im = Image.fromarray(cv2.GaussianBlur(np.array(im), (0, 0), 9))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], 16, fill=(16, 14, 22, 255))
    d.rounded_rectangle([20, 20, 200, 20 + h], 16, fill=RO + (255,))
    d.rectangle([180, 20, 200, 20 + h], fill=RO + (255,))
    f, m = F("Anton.ttf", 62), 20 + h / 2 - 2
    d.text((110, m), minuto, font=f, fill="white", anchor="mm")
    for x, c in ((222, AZ), (234, (245, 245, 248)), (246, RO)):
        d.rectangle([x, 44, x + 11, 104], fill=c)
    d.text((275, m), "FRA", font=f, fill="white", anchor="lm")
    d.text((200 + (w - 180) / 2, m), f"{fra} - {ita}", font=F("Anton.ttf", 74), fill=(255, 214, 90), anchor="mm")
    d.text((w - 40, m), "ITA", font=f, fill="white", anchor="rm")
    for x, c in ((w - 28, (0, 140, 70)), (w - 16, (245, 245, 248)), (w - 4, RO)):
        d.rectangle([x, 44, x + 11, 104], fill=c)
    return np.array(im)


def tarjeta(w=430, h=600):
    im = Image.new("RGBA", (w + 160, h + 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([80, 100, 80 + w, 100 + h], 40, fill=(0, 0, 0, 200))
    im = Image.fromarray(cv2.GaussianBlur(np.array(im), (0, 0), 22))
    ca = np.zeros((h, w, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    g = 1.12 - .34 * (yy / h) + .10 * np.exp(-((xx - yy * .45 - 40) / 60.0) ** 2)
    ca[..., :3] = np.clip(np.array([226, 18, 30]) * g[..., None], 0, 255)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=255)
    ca[..., 3] = np.array(m)
    im.alpha_composite(Image.fromarray(ca), (80, 80))
    return np.array(im)


def balon(r):
    s = 4
    im = Image.new("RGBA", (2 * r * s, 2 * r * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = r * s
    d.ellipse([4, 4, 2 * R - 4, 2 * R - 4], fill=(246, 246, 250), outline=(20, 20, 26), width=2 * s)

    def pent(cx, cy, q, a):
        d.polygon([(cx + q * np.cos(a + k * 2 * np.pi / 5), cy + q * np.sin(a + k * 2 * np.pi / 5)) for k in range(5)], fill=(24, 24, 32))
    pent(R, R, R * .34, -np.pi / 2)
    for k in range(5):
        a = -np.pi / 2 + k * 2 * np.pi / 5
        d.line([(R + R * .34 * np.cos(a), R + R * .34 * np.sin(a)), (R + R * .66 * np.cos(a), R + R * .66 * np.sin(a))], fill=(24, 24, 32), width=3 * s)
        pent(R + R * .82 * np.cos(a), R + R * .82 * np.sin(a), R * .22, a + np.pi)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([4, 4, 2 * R - 4, 2 * R - 4], fill=255)
    im.putalpha(m)
    return np.array(im.resize((2 * r, 2 * r), Image.LANCZOS))


def cancha(tiro):
    """Penal dibujado: el balón sale en `tiro`, va picadito, pega en el travesaño y bota adentro."""
    PX, PY, TY = 640, 1420, 660                       # punto de penal; altura del travesaño

    def f(t):
        if "can" not in _c:
            im = np.zeros((H, W, 3), np.float32)
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            im[:] = (8, 8, 20)
            for lx in (170, 910):                    # reflectores
                im += np.exp(-(((xx - lx) / 260) ** 2 + ((yy - 330) / 210) ** 2))[..., None] * np.array([70, 80, 130], np.float32)
            pasto = yy > 1060
            banda = ((np.maximum(yy - 1060, 0) / (1 + np.maximum(yy - 1060, 0) / 420)) // 62) % 2
            im[pasto] = (np.array([16, 82, 44], np.float32) * (1 + .22 * banda[pasto][:, None]) * (1.05 - .45 * ((yy[pasto] - 1060) / 860))[:, None])
            im = np.clip(im, 0, 255).astype(np.uint8)
            for x in range(170, 911, 37):            # red
                cv2.line(im, (x, TY), (int(540 + (x - 540) * .90), 1010), (96, 98, 118), 2, cv2.LINE_AA)
            for y in range(TY, 1060, 34):
                cv2.line(im, (170, y), (910, y), (96, 98, 118), 2, cv2.LINE_AA)
            cv2.line(im, (0, 1064), (W, 1064), (225, 230, 235), 6, cv2.LINE_AA)
            for a, b in (((160, TY - 8), (160, 1066)), ((920, TY - 8), (920, 1066)), ((152, TY), (928, TY))):
                cv2.line(im, a, b, (250, 250, 252), 20, cv2.LINE_AA)
            cv2.ellipse(im, (PX, PY + 44), (34, 9), 0, 0, 360, (235, 238, 240), -1, cv2.LINE_AA)
            _c["can"] = im.astype(np.float32)
            _c["bal"] = {r: balon(r) for r in range(30, 71, 2)}
        c = _c["can"].copy()
        u = (t - tiro) / .85
        if u < 0:
            x, y, r, a = PX, PY, 62, 0
        elif u < 1:
            x, y, r, a = PX - 90 * u, PY + (TY + 22 - PY) * u - 330 * np.sin(np.pi * u) * (1 - .35 * u), 62 - 26 * u, 260 * u
        else:
            v = min(1, (t - tiro - .85) / .42)
            x, y, r, a = PX - 90 - 34 * v, TY + 22 + (1026 - TY - 22) * v * v, 36, 260 + 300 * v
            if v < .35:                              # tiembla el travesaño
                c = np.roll(c, int(7 * np.sin(v * 60)), 0)
            if t > tiro + 1.27:
                w_ = t - tiro - 1.27
                y -= 60 * abs(np.sin(w_ * 6)) * np.exp(-w_ * 3)
                c *= 1 + .9 * np.exp(-w_ * 6)
        s = _c["bal"][int(min(70, max(30, r)) // 2 * 2)]
        K.blit(c, s, x, y, 1.0, a)
        c[:560] *= np.linspace(.45, 1, 560)[:, None, None]
        c[1500:] *= np.linspace(1, .5, H - 1500)[:, None, None]
        return np.clip(c, 0, 255)
    return f


# ------------------------------------------------------------ sacudida del cabezazo
GOLPE = []
_render = K.render


def render(shots, t, k, env):
    c = _render(shots, t, k, env)
    for g in GOLPE:
        q = t - g
        if 0 <= q < .5:
            a = np.exp(-q * 8)
            c = cv2.warpAffine(c, np.float32([[1 + .10 * a, 0, -54 * a + 34 * a * np.sin(q * 70)], [0, 1 + .10 * a, -96 * a + 26 * a * np.cos(q * 83)]]),
                               (W, H), borderMode=cv2.BORDER_REFLECT)
            if q < .10:
                c = np.clip(c.astype(np.float32) * .35 + np.array([255, 235, 235]) * .65, 0, 255).astype(np.uint8)
    return c


K.render = render


# ------------------------------------------------------------ música propia
def musica(total, sr=24000):
    """Vals-trap parisino en La menor: acordeón, contrabajo, palmas y bombo a 96 bpm. Se apaga antes del cabezazo (solo late un corazón)
    y regresa lenta y triste con acordeón y cuerdas; el ritmo vuelve con el Balón de Oro."""
    b = 60 / 96
    n = int(total * sr) + 3 * sr
    out = np.zeros(n)
    rng = np.random.default_rng(10)
    _, lin, _, _, _ = escenas()
    corte, golpe = lin[3][0] + P[3]["dicen"] - .1, GOLPE[0]
    vuelve = lin[4][0] + P[4]["zid"] - .05

    def add(t0, x, g):
        i = int(t0 * sr)
        if 0 <= i < n:
            out[i:i + len(x)] += x[:n - i] * g

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def acord(m, d):                         # dos lengüetas un poco desafinadas
        t = np.arange(int(d * sr)) / sr
        x = 0
        for ct in (-7, 0, 8):
            f = 2 * np.pi * hz(m) * 2 ** (ct / 1200) * t
            x = x + sum(np.sin(h * f + h) * a for h, a in ((1, .7), (2, .55), (3, .5), (4, .28), (5, .22), (6, .12), (7, .08)))
        return x / 5 * np.minimum(1, t * 28) * np.minimum(1, (d - t) * 16) * (1 + .10 * np.sin(2 * np.pi * 5.5 * t))

    def bajo(m, d):
        t = np.arange(int(d * sr)) / sr
        f = 2 * np.pi * hz(m) * t
        return (np.sin(f) + .5 * np.sin(2 * f) * np.exp(-t * 5) + .2 * np.sin(3 * f) * np.exp(-t * 9)) * np.exp(-t * 3) * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 40)

    def cuerdas(m, d):
        t = np.arange(int(d * sr)) / sr
        x = sum(np.sin(2 * np.pi * hz(m) * 2 ** (ct / 1200) * h * t + h) / h for h in range(1, 8) for ct in (-6, 6))
        return x / 4 * np.minimum(1, t * 2.2) * np.minimum(1, (d - t) * 2.5)
    t = np.arange(int(.34 * sr)) / sr
    bombo = np.sin(2 * np.pi * (50 * t + 5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 11)
    lat = np.sin(2 * np.pi * (58 * t + 2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 17) + .35 * np.sin(2 * np.pi * 130 * t) * np.exp(-t * 26)
    rz = rng.standard_normal(int(.2 * sr))
    tn = np.arange(len(rz)) / sr
    palma = (rz - np.convolve(rz, np.ones(16) / 16, "same")) * np.exp(-tn * 24)
    hat = (rz - np.convolve(rz, np.ones(3) / 3, "same")) * np.exp(-tn * 85)
    ac = [(45, (60, 64, 69)), (41, (60, 65, 69)), (38, (62, 65, 69)), (40, (59, 64, 68))]       # Am F Dm E
    fr = {0: [(0, 76, .9), (1, 81, .45), (1.5, 80, .45), (2, 81, .9), (3, 84, .9)], 1: [(0, 81, 1.4), (1.5, 77, .45), (2, 76, .9), (3, 77, .9)],
          2: [(0, 74, .9), (1, 77, .45), (1.5, 76, .45), (2, 77, .9), (3, 81, .9)], 3: [(0, 80, 1.4), (1.5, 76, .45), (2, 80, .45), (2.5, 83, .45), (3, 80, .9)]}

    def ritmo(t0, tf, c0=0):
        c = c0
        while t0 < tf - .02:
            raiz, ch = ac[c % 4]

            def ev(q, x, g):
                if t0 + q * b < tf - .02:
                    add(t0 + q * b, x, g)
            for q in (0, 1.75, 2.5):
                ev(q, bombo, .8)
            for q in (1, 3):
                ev(q, palma, .30)
            for q in np.arange(0, 4, .5):
                ev(q, hat, .17)
            ev(3.75, hat, .12)
            for q, up in ((0, 0), (1.5, 0), (2, 7), (3, 12)):
                ev(q, bajo(raiz + up, .8 * b), .42)
            for q in (.5, 1.5, 2.5, 3.5):
                for m in ch:
                    ev(q, acord(m, .34 * b), .10)
            for q, m, d in fr[c % 4]:
                ev(q, acord(m, d * b), .17)
            t0 += 4 * b
            c += 1
    ritmo(0, corte)
    k = corte + .15
    while k < golpe - .25:                   # corazón
        add(k, lat, .95)
        add(k + .20, lat, .6)
        k += .72
    add(golpe, bombo, 1.2)
    t0, c = golpe + .9, 0                    # triste
    while t0 < vuelve - .3:
        raiz, ch = ac[c % 4]
        d = min(4 * b, vuelve - .1 - t0)
        for m in ch:
            add(t0, cuerdas(m, d), .07)
        add(t0, bajo(raiz, min(1.6, d)), .30)
        for q, m, l in fr[c % 4]:
            if q * b < d - .3 and q in (0, 2):
                add(t0 + q * b, acord(m, min(1.8 * b, d - q * b)), .12)
        t0 += 4 * b
        c += 1
    ritmo(vuelve, total + 1)
    f = np.fft.rfft(out)
    fq = np.fft.rfftfreq(n, 1 / sr)
    x = np.fft.irfft(f * (.6 + 1.5 / (1 + (240 / np.maximum(fq, 1)) ** 4)), n)
    x = np.tanh(x / np.percentile(np.abs(x), 99.6))
    return x / np.abs(x).max()


# ------------------------------------------------------------ tomas
def escenas():
    N = 7
    wavs = [V + f"l{i}.wav" for i in range(N)]
    gap = (.5, .5, 1.35, 1.0, .6, .6)
    ST = [.12]
    for i, g in enumerate(gap):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[-1] + dur(N - 1) + 1.7
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I = ST

    def p(i, k):
        return ST[i] + P[i][k]
    top = dict(frm=(0, -260), s0=1.15, dur=.32, depth=0)
    chica = dict(frm=(0, -300), dur=.32, depth=0)
    lado = dict(frm=(700, 0), dur=.35, depth=0)
    Y0, Y1, YT, g = 215, 440, 345, .1

    def sh(t0, t1, pose, bg, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, cam=[(0, 1, 540, 960)], bg=bg, els=els, **{**dict(fs=.46, dy=400, dx=-300), **kw})

    def mar(*a):
        return El(bug(*a), 540, 190, -1, depth=0)
    co, ex, ul = p(0, "como") - .1, p(0, "exp") - .1, p(1, "ult") - .1
    q2, pi = p(2, "que") - .1, p(2, "pica") - .1
    di, re_, ca, ro = p(3, "dicen") - .1, p(3, "resp") - .1, p(3, "cab"), p(3, "roja") - .1
    qu, zi = p(4, "quien") - .1, p(4, "zid") - .1
    red, GO = tarjeta(), pi + 1.42
    shots = [
        sh(0, co, None, toma(0, co, 20.35, 21.2, (1.0, .5, .5), (1.10, .5, .42)), [
            El(cinta("con esta jersey", 100), 540, Y0, -1, depth=0),
            El(BLA("SE DESPIDIÓ", 300), 540, 400, -1, depth=0),
            El(BIG("UNA LEYENDA", 330, gold=True, sy=1.0), 540, 1500, -1, depth=0)]),
        sh(co, ex, "piensa", toma(co, ex, 21.45, 21.95, (1.05, .5, .5), (1.18, .5, .5)), [
            El(BLA("¿Y CÓMO TERMINÓ?", 300, sy=1.2), 540, YT, co + .02, **top)]),
        sh(ex, B - g, "sorpresa", toma(ex, B, 24.0, 24.9, (1.0, .5, .5), (1.06, .5, .45), .85, .75), [
            El(BIG("¡EXPULSADO!", 330, sy=1.15), 540, YT, ex + .04, **top),
            El(red, 740, 960, ex + .10, frm=(0, 900), rot0=-40, rot=9, dur=.38, depth=0, float_=6)]),
        sh(B - g, p(1, "fra") - .1, "saluda", toma(B - g, p(1, "fra"), 16.5, 17.5, (1.0, .5, .5), (1.12, .45, .6)), [
            El(cinta("final del Mundial", 100), 540, Y0, B, **chica),
            El(BLA("2006", 420), 540, Y1 + 80, p(1, "anio"), **top)]),
        sh(p(1, "fra") - .1, ul, "guino", toma(p(1, "fra") - .1, ul, 8.7, 9.45, (1.0, .5, .4), (1.08, .5, .35)), [
            mar("0'", 0, 0), El(BLA("FRANCIA VS ITALIA", 290, sy=1.2), 540, Y1, p(1, "fra"), **top)]),
        sh(ul, C - g, "piensa", toma(ul, C, 22.0, 23.3, (1.0, .5, .5), (1.08, .5, .5)), [
            El(cinta("su último partido como", 78), 540, Y0, ul, **chica),
            El(BIG("PROFESIONAL", 330, gold=True, sy=1.1), 540, Y1 + 10, p(1, "prof") - .05, **top)]),
        sh(C - g, q2, "sorpresa", cancha(pi + .02), [
            mar("7'", 0, 0), El(BLA("¡PENAL!", 360), 540, Y1, p(2, "penal") - .05, **top)]),
        sh(q2, GO, "piensa", cancha(pi + .02), [
            mar("7'", 0, 0), El(BLA("¿QUÉ HACE EL 10?", 290, sy=1.2), 540, Y1, q2 + .05, t1=pi, **top),
            El(BIG("¡LA PICA!", 340, gold=True, sy=1.05), 540, Y1, pi + .02, **top)]),
        sh(GO, D - g, "guino", toma(GO, D, 9.0, 9.45, (1.05, .5, .35), (1.15, .5, .33)), [
            mar("7'", 1, 0), El(BIG("¡GOOOL!", 420, gold=True), 540, Y1 + 40, GO + .02, **top)]),
        sh(D - g, di, "saluda", toma(D - g, di, 13.7, 14.3, (1.0, .5, .45), (1.05, .5, .45), .35), [
            mar("110'", 1, 1), El(BLA("MINUTO 110", 330), 540, Y1, p(3, "diez") - .1, **top)]),
        sh(di, re_, "piensa", toma(di, re_, 21.45, 21.9, (1.1, .5, .5), (1.3, .5, .5), .8, .8), [
            mar("110'", 1, 1), El(BLA("LE DICEN ALGO...", 300, sy=1.15), 540, Y1, di + .05, **top)]),
        sh(re_, ca, "piensa", toma(re_, ca, 21.9, 22.3, (1.3, .5, .5), (1.6, .5, .5), 1, .65), [
            mar("110'", 1, 1), El(BLA("¿Y QUÉ HACE?", 300, sy=1.2), 540, Y1, re_ + .05, **top)]),
        sh(ca, ro, "sorpresa", toma(ca, ro, 24.0, 24.5, (1.25, .5, .5), (1.15, .5, .5), .5, .8), [
            mar("110'", 1, 1), El(BIG("¡UN CABEZAZO!", 330, sy=1.3), 540, Y1 + 20, ca - .25, **top)]),
        sh(ro, E - g, "sorpresa", toma(ro, E, 24.4, 24.9, (1.05, .5, .5), (1.0, .5, .5), 1, .55), [
            mar("110'", 1, 1), El(BLA("TARJETA ROJA", 310, sy=1.1), 540, Y1, ro + .05, **top),
            El(red, 740, 960, ro + .05, frm=(0, 900), rot0=-40, rot=9, dur=.38, depth=0, float_=6)]),
        sh(E - g, qu, "piensa", toma(E - g, qu, 20.35, 20.9, (1.0, .5, .5), (1.05, .5, .5), 1, .75), [
            mar("FIN", 1, 1), El(BLA("FRANCIA PERDIÓ", 300, sy=1.1), 540, Y1, E, **top),
            El(badge("5-3 EN PENALES", 620, 112, 72), 700, 1500, p(4, "pen"), **lado)]),
        sh(qu, zi, "saluda", toma(qu, zi, 16.7, 17.5, (1.05, .45, .6), (1.18, .42, .62), .3), [
            El(cinta("¿y quién fue", 96), 540, Y0, qu, **chica),
            El(BLA("EL MEJOR", 320), 540, 420, qu + .35, **top),
            El(BLA("DEL MUNDIAL?", 300), 540, 710, p(4, "mun") - .1, **top)]),
        sh(zi, G - g, "guino", toma(zi, G, 24.0, 24.95, (1.0, .5, .5), (1.08, .5, .45)), [
            El(BIG("¡ZIDANE!", 420, gold=True), 540, YT, zi + .03, **top),
            El(badge("BALÓN DE ORO DEL MUNDIAL", 620, 104, 58), 700, 1560, zi + .35, **lado)]),
        sh(G - g, I - g, "sorpresa", toma(G - g, I, 13.75, 15.5, (1.0, .55, .36), (1.35, .50, .40)), [
            El(cinta("trae bordada", 96), 540, Y0, p(5, "borda") - .1, **chica),
            El(BIG("LA FECHA DE LA FINAL", 270, gold=True, sy=1.35), 540, Y1, p(5, "borda") + .25, **top)], fs=.36, dy=480, dx=-370),
        sh(I - g, fin, "piensa", toma(I - g, fin, 24.0, 24.95, (1.0, .5, .5), (1.06, .5, .5), 0, .85), [
            El(BLA("¿GENIO", 330), 540, 290, p(6, "genio") - .1, **top),
            El(BIG("O VILLANO?", 330), 540, 600, p(6, "vill") - .1, **top),
            El(badge("COMENTA: GENIO O VILLANO", 620, 112, 60), 700, 1500, p(6, "com"), **lado),
            El(badge("footballfrenzyshop.store", 620, 96, 56), 700, 1640, p(6, "com") + .25, **lado)]),
    ]
    GOLPE[:] = [ca]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:] if x["t0"] not in (q2, ca, re_, di)]
    cues += [(t, "hit") for t in (ex + .12, p(1, "anio"), ul + .6, pi + .87, ca, ro + .1, zi + .05, p(5, "borda") + .3, p(6, "vill"))]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.45, .93)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 8)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/francia", exist_ok=True)
        import francia                        # para que los procesos hijos usen el render con sacudida
        K.make(francia.escenas, HERE + "out/francia/francia-zidane-frenzy.mp4")
