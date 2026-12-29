"""Reel de Frenzy "Jerseys retro que cuentan una historia" (29 dic 2026), con look de cinta VHS y música vintage propia.

Fondo: video que mandó el dueño (dice que es suyo y que él lo subió a Pinterest), sin su audio y fuera del repo. Trae en medio el letrero
"Vintage football jerseys": toda toma lo deja centrado en y=963 y la etiqueta Dymo (`dymo()`) lo tapa siempre.
Antes: ffmpeg -i video.mp4 -vf fps=30 $RETRO/raw/%04d.png (y $RETRO/fr/%04d.jpg, los mismos cuadros con el letrero rellenado).
Fotos de la tienda (src/retro/): Atlético 04/05 local, Milan 06/07 visitante, Manchester United 07/08 visitante y
Barcelona 08/09 local. Datos: Columbia Pictures patrocinó al Atleti de 2003 a 2005 y cambiaba la película (FourFourTwo, Footy Headlines);
Milan campeón en Atenas 2007 (UEFA); Cristiano, 42 goles y Balón de Oro 2008 (UEFA, FourFourTwo); final de Roma 2009.
Uso: python3 retro.py [--hoja | --hoja 1,2,3]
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

V = tipos.V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "retro/"
S = os.environ.get("RETRO", "/tmp/claude-0/s/663685939626/scratchpad/retro/")
SRC = HERE + "src/retro/"
P = [dict(jersey=1.08, si=2.42), dict(anio=1.85, pelis=3.36), dict(anio=1.14, milan=2.12, champ=2.9, quien=3.5, estre=3.92, kaka=4.45), dict(cris=1.2, cuantos=2.1, n=3.26),
     dict(final=.95, barca=1.66, messi=2.3), dict(final=1.8), dict(comenta=1.12, n=1.48)]
CREMA, MOST, NAR, LAD = (240, 226, 196), (232, 170, 52), (216, 92, 36), (150, 26, 30)
_c = {}


def BIG(*a, **k):
    return fit(K.BIG(*a, **k), 960)


# ------------------------------------------------------------ fondos
def franjas(t):
    """Franjas setenteras que dan la vuelta y caminan despacio, sobre el negro de la marca."""
    if "fr" not in _c:
        s = 2
        im = np.zeros((H // s + 300, W // s + 300, 3), np.uint8)
        im[:] = (26, 8, 10)
        ctr = (W // s + 60, H // s - 60)
        for r, c in ((640, LAD), (560, NAR), (480, MOST), (400, CREMA), (320, (26, 8, 10))):
            cv2.circle(im, ctr, r, c, -1, cv2.LINE_AA)
        for r, c in ((250, LAD), (200, NAR), (150, MOST), (100, (26, 8, 10))):
            cv2.circle(im, (110, 150), r, c, -1, cv2.LINE_AA)
        im = cv2.GaussianBlur(cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC), (0, 0), 1.2)
        _c["fr"] = im.astype(np.float32) * .62
    dx, dy = 150 + 60 * np.sin(t * .35), 150 + 50 * np.cos(t * .3)
    return _c["fr"][int(dy):int(dy) + H, int(dx):int(dx) + W].copy()


def foto(n, t0, t1, k0, k1, luz=.80, fy=1040):
    """Acercamiento a pantalla completa: k = (ancho visible de la foto de 0 a 1, x, y)."""
    def f(t):
        if n not in _c:
            _c[n] = np.array(Image.open(SRC + n + ".jpg").convert("RGB"))
        im = _c[n]
        h, w = im.shape[:2]
        u = K.ease(min(1, max(0, (t - t0) / (t1 - t0))))
        z, x, y = (p + (q - p) * u for p, q in zip(k0, k1))
        s = max(W / (w * z), H / h, W / w)
        tx = min(0, max(W - w * s, W / 2 - x * w * s))
        ty = min(0, max(H - h * s, fy - y * h * s))
        c = cv2.warpAffine(im, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        c += .5 * (c - cv2.GaussianBlur(c, (0, 0), 3))
        g = np.linspace(0, 1, H)
        g = luz - .42 * np.clip(1 - g / .30, 0, 1) - .45 * np.clip((g - .70) / .30, 0, 1)
        return np.clip(c, 0, 255) * g[:, None, None]
    return f


def toma(t0, t1, a, b, z0=1.0, z1=1.05, luz=.92):
    """Cuadros a..b del video del dueño estirados a [t0, t1]; el letrero siempre queda en (540, YD)."""
    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0)))
        q = a + (b - a) * u
        i = int(q)
        im = cv2.imread(f"{S}fr/{i + 1:04d}.jpg").astype(np.float32)
        if q - i > .1 and i < b and i + 1 not in CAMBIOS:
            im = im * (1 - q + i) + cv2.imread(f"{S}fr/{i + 2:04d}.jpg") * (q - i)
        s = 1.91 * (z0 + (z1 - z0) * u)
        im = cv2.warpAffine(im, np.float32([[s, 0, 540 - 284 * s], [0, s, YD - 513 * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        im = im + .5 * (im - cv2.GaussianBlur(im, (0, 0), 2.5))
        g = np.linspace(0, 1, H)
        g = luz - .52 * np.clip(1 - g / .32, 0, 1) ** .7 - .40 * np.clip((g - .72) / .28, 0, 1)
        return np.clip(im[..., ::-1], 0, 255) * g[:, None, None]
    return f


YD = 963
CAMBIOS = {11, 22, 36, 52, 70, 80, 96, 106, 119, 129, 139, 240, 252, 262, 274, 290}


def dymo(txt, col=(176, 18, 28), w=960, h=138):
    """Etiqueta de plástico con letras realzadas, como las de los casetes."""
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    ImageDraw.Draw(im).rectangle([40, 50, 40 + w, 50 + h], fill=(0, 0, 0, 170))
    a = cv2.GaussianBlur(np.array(im), (0, 0), 12)
    g = np.linspace(1.18, .82, h)[:, None, None]
    a[40:40 + h, 40:40 + w] = np.dstack([np.clip(np.array(col) * np.broadcast_to(g, (h, w, 3)), 0, 255), np.full((h, w), 255)]).astype(np.uint8)
    a[46:49, 40:40 + w, :3] = np.clip(a[46:49, 40:40 + w, :3].astype(int) + 60, 0, 255)
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    z, tr = 78, 9
    while True:
        f = F("MontB.ttf", z)
        n = sum(f.getlength(c) + tr for c in txt) - tr
        if n < w - 70:
            break
        z -= 2
    x = 40 + (w - n) / 2
    for c in txt:
        for dx, col2 in ((3, (90, 4, 10)), (0, (250, 246, 236))):
            d.text((x + dx, 40 + h / 2 + dx), c, font=f, fill=col2, anchor="lm")
        x += f.getlength(c) + tr
    return np.array(im)


def polaroid(n, box, w, pie, num=None):
    """Foto de la tienda como foto instantánea vieja, con pie escrito a mano."""
    im = Image.open(SRC + n + ".jpg").convert("RGB")
    a, b, c, d = box
    im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
    m, q = int(w * .06), w - 2 * int(w * .06)
    im = im.resize((q, int(im.height * q / im.width)), Image.LANCZOS)
    im = Image.fromarray(np.clip(np.array(im) * np.array([.985, .95, .87]) + np.array([6, 4, 0]), 0, 255).astype(np.uint8))
    hh = im.height + m + int(w * .22)
    o = Image.new("RGBA", (w + 120, hh + 120), (0, 0, 0, 0))
    ImageDraw.Draw(o).rounded_rectangle([60, 74, 60 + w, 74 + hh], 10, fill=(0, 0, 0, 190))
    sh = cv2.GaussianBlur(np.array(o), (0, 0), 20)
    o = Image.fromarray(sh)
    dr = ImageDraw.Draw(o)
    dr.rounded_rectangle([60, 60, 60 + w, 60 + hh], 8, fill=(246, 240, 224, 255))
    o.paste(im, (60 + m, 60 + m))
    f = F("KaushanScript-Regular.ttf", int(w * .115))
    while f.getlength(pie) > q:
        f = F("KaushanScript-Regular.ttf", f.size - 2)
    dr.text((60 + w / 2, 60 + hh - w * .115), pie, font=f, fill=(48, 30, 34), anchor="mm")
    if num:
        r = int(w * .15)
        cx, cy = 60 + int(w * .14), 60 + int(w * .14)
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 8, 24), outline=(246, 240, 224), width=6)
        dr.text((cx, cy), str(num), font=F("Anton.ttf", int(r * 1.35)), fill="white", anchor="mm")
    return np.array(o)


# ------------------------------------------------------------ look VHS (se aplica a todo el cuadro)
CORTES, REW = [], []          # los llena escenas(): cortes con estática, y tramos de rebobinado (t0, t1, año a, año b)
_osd = {}


def osd(txt, size=54):
    if txt not in _osd:
        f = F("MontB.ttf", size)
        im = Image.new("L", (int(f.getlength(txt)) + 40, size + 40), 0)
        ImageDraw.Draw(im).text((20, 14), txt, font=f, fill=255)
        _osd[txt] = np.array(im).astype(np.float32) / 255
    return _osd[txt]


def pon(c, m, x, y, a=1.0):
    h, w = m.shape
    for d, col in ((4, (10, 6, 8)), (0, (236, 238, 226))):
        r = c[y + d:y + d + h, x + d:x + d + w]
        r[:] = r * (1 - m[..., None] * a) + np.array(col, np.float32) * m[..., None] * a


def vhs(c, t, k):
    c = c.astype(np.float32)
    rng = np.random.default_rng(1000 + k)
    # color corrido y calidez de cinta
    s = 5
    c = np.dstack([np.roll(c[..., 0], s, 1), c[..., 1], np.roll(c[..., 2], -s, 1)]) * .55 + c * .45
    c = c * np.array([1.05, 1.0, .90], np.float32) + np.array([9, 5, 6], np.float32)
    # estática: fuerte en cada corte y en el rebobinado, casi nada el resto
    f = max([0] + [1 - abs(t - q) / .16 for q in CORTES if abs(t - q) < .16])
    r = next((q for q in REW if q[0] <= t < q[1]), None)
    if r:
        f = max(f, .75)
        c = np.roll(c, int((t - r[0]) * 5200) % H, 0)
        c = cv2.blur(c, (1, 61))
        c *= .45
    if f > 0:
        dx = (rng.standard_normal(H // 24 + 2) * 46 * f).astype(np.float32)
        dx = cv2.resize(dx[:, None], (1, H), interpolation=cv2.INTER_NEAREST)[:, 0]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        c = cv2.remap(c, xx + dx[:, None], yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # banda de seguimiento que baja
    y0 = int((t * 260) % (H + 700)) - 200
    for y, g, al in [(y0, 46, .16)] + [(int(rng.integers(0, H)), int(rng.integers(8, 40)), .75 * f) for _ in range(int(9 * f))]:
        a, b = max(0, y), min(H, y + g)
        if b > a:
            nz = (cv2.resize(rng.random((max(1, (b - a) // 3), W // 14)).astype(np.float32), (W, b - a)) > .62) * 235.0
            c[a:b] = c[a:b] * (1 - al) + nz[..., None] * al
    # renglones, grano y viñeta
    if "vig" not in _c:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        v = 1 - .34 * np.clip(np.hypot((xx - 540) / 760, (yy - 960) / 1250), 0, 1) ** 3
        v[::4] *= .90
        v[1::4] *= .95
        _c["vig"] = v[..., None]
    c *= _c["vig"]
    gr = np.random.default_rng(k // 3).standard_normal((H // 3, W // 3)).astype(np.float32)     # suave: con más, Instagram lo aplasta
    c += cv2.resize(gr, (W, H))[..., None] * 3
    # letras de la videocasetera
    if r:
        u = (t - r[0]) / (r[1] - r[0])
        if int(t * 8) % 2 == 0 or u > .8:
            pon(c, flechas(), 370, 740)
        pon(c, osd("ADELANTANDO", 58), 315, 600)
        pon(c, osd(str(int(round(r[2] + (r[3] - r[2]) * min(1, u * 1.15)))), 230), 270, 860)
    else:
        a = next((q[1] for q in reversed(ANIOS) if t >= q[0]), None)
        if a and int(t * 1.6) % 6 != 5:
            pon(c, osd("PLAY  " + a, 44), 700, 1690, .9)
    return np.clip(c, 0, 255).astype(np.uint8)


def flechas():
    if "fl" not in _osd:
        im = Image.new("L", (340, 110), 0)
        d = ImageDraw.Draw(im)
        for x in (60, 170):
            d.polygon([(x + 95, 55), (x, 5), (x, 105)], fill=255)
        _osd["fl"] = np.array(im).astype(np.float32) / 255
    return _osd["fl"]


ANIOS = []
_render = K.render


def render(shots, t, k, env):
    return vhs(_render(shots, t, k, env), t, k)


K.render = render
_sfx0 = K._sfx


def _sfx(kind, sr):
    if kind != "rew":
        return _sfx0(kind, sr)
    n = int(1.0 * sr)                        # cinta que corre rápido y se detiene con un "clac"
    t = np.arange(n) / sr
    rng = np.random.default_rng(9)
    fr = 900 + 1500 * np.clip(t / .8, 0, 1) + 160 * np.sin(2 * np.pi * 17 * t)
    x = np.sin(2 * np.pi * np.cumsum(fr) / sr) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 23 * t))) * .22
    z = rng.standard_normal(n)
    x += (z - np.convolve(z, np.ones(5) / 5, "same")) * .10
    x *= np.minimum(1, t * 20) * np.clip((.88 - t) * 30, 0, 1)
    i = int(.9 * sr)
    x[i:] += rng.standard_normal(n - i) * np.exp(-np.arange(n - i) / sr * 90) * .9
    return x


K._sfx = _sfx


# ------------------------------------------------------------ música vintage propia
def musica(total, sr=24000):
    """Soul de vinil a 88 bpm: piano eléctrico, bajo que camina, batería con swing, trompeta con sordina y ruido de aguja.
    Empieza como radio vieja y se abre en el "¡Sí, existió!"; se frena como cinta cuando se adelanta."""
    b = 60 / 88
    n = int(total * sr) + 3 * sr
    out = np.zeros(n)
    rng = np.random.default_rng(70)
    _, lin, _, _, _ = escenas()
    drop = lin[0][0] + P[0]["si"] - .05

    def add(t0, x, g):
        i = int(t0 * sr)
        if i < 0:
            x, i = x[-i:], 0
        if i < n:
            out[i:i + len(x)] += x[:n - i] * g

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def piano(m, d):                         # tipo Rhodes: FM suave con campanita y trémolo
        t = np.arange(int(d * sr)) / sr
        f = 2 * np.pi * hz(m) * t
        x = np.sin(f + 1.1 * np.exp(-t * 5) * np.sin(f)) + .18 * np.exp(-t * 14) * np.sin(14 * f * .5)
        return x * np.exp(-t * 1.7) * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 18) * (1 + .22 * np.sin(2 * np.pi * 5 * t))

    def bajo(m, d):
        t = np.arange(int(d * sr)) / sr
        f = 2 * np.pi * hz(m) * t
        x = np.sin(f) + .5 * np.sin(2 * f) * np.exp(-t * 6) + .25 * np.sin(3 * f) * np.exp(-t * 9)
        return x * np.exp(-t * 2.4) * np.minimum(1, t * 200) * np.minimum(1, (d - t) * 40)

    def tromp(m, d):                         # con sordina: pocos graves y vibrato que entra tarde
        t = np.arange(int(d * sr)) / sr
        vib = .007 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .18) * 5, 0, 1)
        f = 2 * np.pi * np.cumsum(hz(m) * (1 + vib - .03 * np.exp(-t * 40))) / sr
        x = sum(a * np.sin(h * f) for h, a in ((1, .55), (2, .8), (3, .9), (4, .6), (5, .4), (6, .22)))
        return x * np.minimum(1, t * 30) * np.minimum(1, (d - t) * 12) / 2.2
    t = np.arange(int(.32 * sr)) / sr
    bombo = np.sin(2 * np.pi * (54 * t + 4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 14)
    rz = rng.standard_normal(int(.26 * sr))
    tn = np.arange(len(rz)) / sr
    alto = rz - np.convolve(rz, np.ones(9) / 9, "same")
    caja = np.convolve(alto, np.ones(3) / 3, "same") * np.exp(-tn * 20) + .5 * np.sin(2 * np.pi * 190 * tn) * np.exp(-tn * 30)
    plato = (rz - np.convolve(rz, np.ones(3) / 3, "same")) * np.exp(-tn * 60)
    # Dm9 · G13 · Cmaj9 · Am7: ii-V-I de toda la vida
    ac = [(38, (60, 64, 65, 69)), (43, (59, 64, 65, 69)), (36, (59, 62, 64, 67)), (45, (60, 64, 67, 72))]
    cam = [(0, 7, 12, 10), (0, 4, 7, 9), (0, 4, 7, 11), (0, 3, 7, 5)]
    frase = {0: [(.5, 77, .4), (1, 76, .4), (1.5, 74, .9), (3, 72, .4), (3.5, 74, .5)], 1: [(0, 76, 1.4), (2.5, 74, .4), (3, 71, .8)],
             2: [(.5, 72, .4), (1, 74, .4), (1.5, 76, .9), (3, 79, .8)], 3: [(0, 76, 1.8)]}
    sw = .10 * b                             # retraso del contratiempo
    c0 = -int(np.ceil(drop / (4 * b)))
    for c in range(c0, int((total - drop) / (4 * b)) + 2):
        t0 = drop + c * 4 * b
        r, ch = ac[c % 4]
        for m in ch:
            add(t0, piano(m, 2.3 * b), .17)
            add(t0 + 2.5 * b + sw, piano(m, 1.3 * b), .13)
        if c < 0:
            continue
        for q in (0, 1.5, 2.5):
            add(t0 + q * b + (sw if q % 1 else 0), bombo, .8)
        for q in (1, 3):
            add(t0 + q * b + .012, caja, .34)
        for q in np.arange(0, 4, .5):
            add(t0 + q * b + (sw if q % 1 else 0), plato, .11 if q % 1 else .17)
        for q, j in enumerate(cam[c % 4]):
            add(t0 + q * b, bajo(r + j, .92 * b), .40)
        if c % 8 < 4:
            for q, m, d in frase[c % 4]:
                add(t0 + q * b + (sw if q % 1 else 0), tromp(m, d * b), .11)
    f = np.fft.rfft(out)                     # más medio y menos grave, para el celular; y sin brillo, como cinta
    fr = np.fft.rfftfreq(n, 1 / sr)
    x = np.fft.irfft(f * (.55 + 1.5 / (1 + (240 / np.maximum(fr, 1)) ** 4)) / (1 + (fr / 6500) ** 4), n)
    rad = np.fft.irfft(f * (fr > 420) * (fr < 2900), n)
    x, rad = x / np.percentile(np.abs(x), 99.6), rad / np.percentile(np.abs(rad), 99.6)
    tt = np.arange(n) / sr
    g = np.clip((tt - drop) / .06, 0, 1)
    x = np.tanh(x * g + .85 * rad * (1 - g))
    # lloro de cinta y frenado en cada rebobinado
    pos = tt + .0011 * np.sin(2 * np.pi * .7 * tt) + .00016 * np.sin(2 * np.pi * 6.3 * tt)
    x = np.interp(pos, tt, x)
    for a, z, *_ in REW:
        i, j, k = int((a - .30) * sr), int(a * sr), int(z * sr)
        u = np.arange(j - i) / (j - i)
        x[i:j] = np.interp((a - .30) + .30 * (u - u * u / 2), tt, x) * (1 - u ** 3)
        x[j:k] = 0
    # aguja: soplido y tronidos
    cr = np.zeros(n)
    for i in rng.integers(0, n - 60, int(total * 9)):
        cr[i:i + 50] += rng.standard_normal(50) * np.exp(-np.arange(50) / 7) * rng.uniform(.05, .28)
    x += cr + .008 * rng.standard_normal(n)
    return x / np.abs(x).max()


# ------------------------------------------------------------ tomas
def escenas():
    N = 7
    wavs = [V + f"l{i}.wav" for i in range(N)]
    gap = (.45, 1.25, .75, .6, .5, .7)
    ST = [.15]
    for i, g in enumerate(gap):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[-1] + dur(N - 1) + 2.0
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I = ST

    def p(i, k):
        return ST[i] + P[i][k]
    Dn, L, R = (0, 500), (-800, 0), (800, 0)
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    chica = dict(frm=(0, -300), dur=.35, depth=0)
    entra = dict(dur=.42, depth=0, float_=5)
    Y0, Y1 = 215, 440
    PX, PY = 610, 1010
    lleno = (0, 0, 1, 1)

    def sh(t0, t1, pose, bg, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, cam=[(0, 1, 540, 960)], bg=bg, els=els, **{**dict(fs=.46, dy=400, dx=-300), **kw})
    g = .1
    rw = (C - 1.05, C - g)
    atl = polaroid("a1", (.06, .02, .92, .98), 720, "Atlético · 04/05")
    man = polaroid("c1", (.12, .0, .88, .96), 720, "Man. United · 07/08")
    m = [polaroid(n, bx, 335 if q % 2 else 385, pie, q) for n, bx, pie, q in (("a1", (.06, .02, .92, .98), "Atlético", 1), ("b2", (.12, .08, .88, .98), "Milan", 2),
                                                            ("c1", (.12, .0, .88, .96), "United", 3), ("d1", (.0, .04, 1, .98), "Barcelona", 4))]
    si, qk, kk = p(0, "si") - .12, p(2, "quien") - .1, p(2, "kaka") - .08
    cu, nn, ba = p(3, "cuantos") - .1, p(3, "n") - .1, p(4, "barca") - .1

    def et(txt):
        return El(dymo(txt), 540, YD, -1, depth=0)
    shots = [
        sh(0, si, None, toma(0, si, 23, 51), [
            El(BLA("¿EL HOMBRE ARAÑA", 300, sy=1.1), 540, 330, -1, depth=0), et("¿EN UNA JERSEY?")]),
        sh(si, B - g, "sorpresa", franjas, [
            El(BIG("¡SÍ, EXISTIÓ!", 330, gold=True, sy=1.05), 540, 330, si + .05, **top),
            El(atl, PX, PY, si + .05, frm=Dn, rot0=-16, rot=3, **entra)]),
        sh(B - g, p(1, "pelis") - .1, "guino", toma(B - g, p(1, "pelis"), 53, 68), [
            et("ATLÉTICO DE MADRID"), El(BLA("2004", 420), 540, 340, p(1, "anio"), **top)]),
        sh(p(1, "pelis") - .1, rw[0], "sorpresa", toma(p(1, "pelis"), rw[0], 70, 78), [
            et("LA JERSEY ANUNCIABA"), El(BIG("¡PELÍCULAS!", 330, gold=True, sy=1.1), 540, 340, p(1, "pelis"), **top)]),
        sh(rw[0], C - g, None, toma(rw[0], C, 70, 78), []),
        sh(C - g, p(2, "milan") - .12, "guino", toma(C - g, p(2, "milan"), 81, 94), [
            et("MILAN VISITANTE"), El(BLA("2007", 420), 540, 340, C, **top)]),
        sh(p(2, "milan") - .12, qk, "saluda", toma(p(2, "milan") - .1, qk, 107, 117), [
            et("EL MILAN GANA"), El(BLA("LA CHAMPIONS", 320, sy=1.1), 540, 340, p(2, "champ") - .1, **top)]),
        sh(qk, kk, "piensa", toma(qk, kk, 97, 104), [
            et("¿Y QUIÉN FUE"), El(BLA("LA ESTRELLA?", 320, sy=1.1), 540, 340, p(2, "estre") - .1, **top)]),
        sh(kk, D - g, "sorpresa", toma(kk, D, 120, 137, 1, 1.02), [
            El(BIG("¡KAKÁ!", 420, gold=True), 540, 340, kk + .02, **top), et("BALÓN DE ORO 2007")]),
        sh(D - g, cu, "guino", franjas, [
            El(cinta("un año después", 96), 540, 170, D, **chica),
            El(BLA("CRISTIANO", 330), 540, 385, p(3, "cris") - .1, **top),
            El(man, PX, PY + 20, D + .05, frm=L, rot0=-18, rot=-3, **entra)]),
        sh(cu, nn, "piensa", foto("c2", cu, nn, (.75, .5, .5), (.62, .5, .5)), [
            El(BLA("¿CUÁNTOS GOLES?", 310, sy=1.1), 540, 340, cu + .05, **top)]),
        sh(nn, E - g, "sorpresa", foto("c2", nn, E, (.62, .5, .5), (.55, .5, .5), .50), [
            El(BIG("42", 700, gold=True), 640, 800, nn, s0=1.5, dur=.3, depth=0),
            El(BLA("GOLES", 280), 640, 1290, nn + .25, frm=Dn, dur=.35, depth=0),
            El(cinta("en la temporada 07/08", 84), 540, Y0, nn + .1, **chica)]),
        sh(E - g, ba, "piensa", franjas, [
            El(cinta("¿y quién le ganó", 96), 540, 170, E, **chica),
            El(BLA("LA SIGUIENTE FINAL?", 290, sy=1.35), 540, 370, p(4, "final") - .3, **top),
            El(man, PX, PY + 40, -1, rot=-3, **entra)]),
        sh(ba, p(4, "messi") - .1, "guino", toma(ba, p(4, "messi"), 241, 251), [
            et("¡EL BARCELONA!"), El(BLA("2009", 420), 540, 340, ba + .1, **top)]),
        sh(p(4, "messi") - .1, G - g, "sorpresa", toma(p(4, "messi") - .1, G, 275, 301, 1, 1.02), [
            et("EL DEL 10"), El(BIG("¡MESSI!", 420, gold=True), 540, 340, p(4, "messi") - .05, **top)]),
        sh(G - g, p(5, "final") - .15, "piensa", toma(G - g, p(5, "final"), 253, 260), [
            et("MIRA EL PECHO")]),
        sh(p(5, "final") - .15, I - g, "sorpresa", toma(p(5, "final") - .15, I, 263, 272, 1, 1.12), [
            et("LA TRAE ESCRITA"), El(BIG("FINAL DE ROMA", 320, gold=True, sy=1.15), 540, 340, p(5, "final") - .05, **top)], fs=.31, dx=-395, dy=520),
        sh(I - g, fin, "saluda", franjas, [
            El(BLA("¿CUÁL TE PONDRÍAS?", 270, sy=1.3), 540, 290, I, t1=p(6, "comenta") - .05, **top),
            El(BIG("COMENTA: 1, 2, 3 O 4", 270, gold=True, sy=1.35), 540, 290, p(6, "comenta"), **top),
            *[El(s, x, y, I + .1 + .16 * i, frm=f, rot0=14, rot=r, **entra) for i, (s, x, y, f, r) in enumerate(zip(
                m, (300, 780, 300, 780), (705, 705, 1190, 1190), (L, R, L, R), (-3, 3, 2, -3)))],
            El(badge("footballfrenzyshop.store", 600, 96, 54), 690, 1560, p(6, "comenta") + .5, frm=R, dur=.35, depth=0),
            El(badge("3X2 HASTA EL 25 DE ENERO", 600, 96, 52), 690, 1680, p(6, "comenta") + .7, frm=R, dur=.35, depth=0)], fs=.42, dy=420, dx=-345),
    ]
    CORTES[:] = [s["t0"] for s in shots[1:]]
    REW[:] = [(rw[0], rw[1], 2004, 2007)]
    ANIOS[:] = [(si, "2004"), (C - g, "2007"), (D - g, "2008"), (ba, "2009"), (I - g, None)]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:] if x["t0"] != rw[0] and x["t0"] != C - g] + [(rw[0], "rew")]
    cues += [(t, "hit") for t in (si + .1, p(1, "pelis"), kk + .05, nn + .05, p(4, "messi"), p(5, "final"))]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.45, .88)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 8)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/retro", exist_ok=True)
        import retro                          # para que los procesos hijos usen el render con look VHS
        K.make(retro.escenas, HERE + "out/retro/jerseys-retro-frenzy.mp4")
