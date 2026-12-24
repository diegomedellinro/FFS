"""Anuncio pagado con Frenzy (versión Barcelona): "Pagué dos jerseys y me llevé tres". 3x2, $1,600, envío gratis y 5x3.

Formato tomado de lo que más dura en pauta (La Casa del Jersey MX: "llévate 3 y paga 2 + envío gratis", 70 días, y su video
"iba por una", 64 días): solo el formato. Todo son fotos de la tienda ($PAUTA/f) y recortes (v/*.png): los videos que mandó el
dueño venían de TikTok o sin autor claro y en pauta pagada Meta los puede bajar por derechos.
Zona segura de Reels/Stories: lo importante va entre y=270 y y=1250. Voz: datos.py, EPIS["pauta3x2"].
Uso: python3 pauta3x2.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, word, badge, FPS, HERE, RED2
from messi import fit
from madrid import cinta
import frenzy as fz

S = os.environ.get("PAUTA", "/tmp/claude-0/s/663685939626/scratchpad/pauta/")
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "pauta3x2/"
W, H = K.W, K.H
ST = (0.2, 2.8, 5.75, 8.85, 13.2, 16.6, 20.0, 23.15)       # con aire entre frases: el dueño lo pidió menos rápido
P = [dict(tres=1.30), dict(yo=.72, madrid=1.62), dict(arg=.68, quise=1.62), dict(puesta=.94, gratis=2.62), dict(mil=.82),
     dict(gratis=.72, mex=1.90), dict(cinco=.90, tres=1.80), dict(escoge=.92, solo=2.26)]
FIN = 28.6
y_ = np.linspace(0, 1, H)
SH = (1 - .45 * np.clip(1 - y_ / .34, 0, 1) ** .7 - .75 * np.clip((y_ - .56) / .30, 0, 1))[:, None, None]
_im = {}


def BIG(*a, **k):
    return fit(K.BIG(*a, **k), 930)        # margen de 6 % a los lados


def BLA(txt, size, sy=1.0):
    """Letra blanca, para encima de fotos."""
    return fit(word(txt, size, "Anton.ttf", c2=(226, 226, 232), track=-.01, sy=sy), 930)


def foto(n, t0, t1, k0, k1, fy=760, luz=1.0):
    """Cámara sobre la foto n; k = (zoom sobre el mínimo que llena la pantalla, x, y) con (x, y) de 0 a 1."""
    def f(t):
        if n not in _im:
            im = Image.open(f"{S}f/{n}").convert("RGB")
            if im.width > 2400:
                im = im.resize((2400, im.height * 2400 // im.width), Image.LANCZOS)
            _im[n] = np.array(im)
        im = _im[n]
        h, w = im.shape[:2]
        u = K.ease(min(1, max(0, (t - t0) / (t1 - t0))))
        s, x, y = (p + (r - p) * u for p, r in zip(k0, k1))
        s = max(H / h, W / w) * max(1.0, s * (1 + .06 * max(0, 1 - (t - t0) / .4) ** 2) + .02 * (t - t0))
        tx = min(0, max(W - w * s, W / 2 - x * w * s + 8 * np.sin(t * 1.1)))
        ty = min(0, max(H - h * s, fy - y * h * s + 6 * np.sin(t * 1.3)))
        c = cv2.warpAffine(im, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC,
                           borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        c += .6 * (c - cv2.GaussianBlur(c, (0, 0), 3))
        q = (np.arange(W)[None] + .45 * np.arange(H)[:, None]) - (-300 + 2500 * ((t - t0) / max(.6, t1 - t0)))
        c *= luz * (1 + .22 * np.exp(-(q / 170.0) ** 2)[..., None])      # la luz cruza la tela
        return np.clip(c, 0, 255) * SH
    return f


def fondo(t):
    """Negro con brillo rojo de la marca, que late."""
    if "fondo" not in _im:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 760) / 620) ** 2))
        ang = np.arctan2(yy - 760, xx - 540)
        _im["fondo"] = a[..., None], ang
    a, ang = _im["fondo"]
    ray = .5 + .5 * np.sin(ang * 14 + t * .8)[..., None]
    return a * (.80 + .20 * ray + .06 * np.sin(t * 4)) * np.array([176, 10, 24], np.float32) + np.array([8, 4, 6], np.float32)


def jersey(n, w):
    im = Image.open(f"{S}v/{n}.png")
    im = im.resize((w, im.height * w // im.width), Image.LANCZOS)
    jp = np.pad(np.array(im), ((50, 50), (50, 50), (0, 0)))
    a = jp[..., 3:4] / 255
    gl = cv2.GaussianBlur(jp[..., 3], (0, 0), 22)
    jp[..., :3] = jp[..., :3] * a + np.array((0, 0, 0)) * (1 - a)
    jp[..., 3] = np.maximum(jp[..., 3], (gl * .75).astype(np.uint8))
    return jp


def tachado(txt, size):
    """Precio de antes, con raya roja."""
    s = word(txt, size, "Anton.ttf", c2=(200, 200, 206), track=-.01).copy()
    h, w = s.shape[:2]
    im = Image.fromarray(s)
    ImageDraw.Draw(im).line([(28, h * .60), (w - 28, h * .40)], fill=RED2 + (255,), width=max(8, size // 11))
    return np.array(im)


def escenas():
    env = np.zeros(int(FIN * FPS) + 2, np.float32)
    wavs = [V + f"l{i}.wav" for i in range(8)]
    for t0, w in zip(ST, wavs):
        if os.path.exists(w):
            e = fz.envelope(w, FPS)
            i = int(t0 * FPS)
            env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I, J = ST

    def p(i, k):
        return ST[i] + P[i][k]
    L, R, U, Dn = (-700, 0), (700, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.15, dur=.4, depth=0)
    j3 = [jersey(n, w) for n, w in (("cr2", 520), ("me2", 520), ("ba1", 560))]
    base = dict(ver="barcelona", fs=.70, dy=390, cam=[(0, 1, 540, 960)])

    def trio(t, y=800, paso=.2, **kw):
        k = dict(s0=.6, dur=.5, float_=6, depth=0, **kw)
        return [El(j3[0], 225, y, t, frm=L, rot0=25, rot=7, **k), El(j3[1], 855, y, t + paso, frm=R, rot0=-25, rot=-7, **k),
                El(j3[2], 540, y + 30, t + 2 * paso, frm=(0, -900), **k)]

    def sh(t0, t1, pose, bg, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, bg=bg, els=els, **{**base, **kw})

    lento = dict(dur=.4, depth=0)
    dos = [El(e.spr, e.x, e.y, -1, rot=e.rot, float_=6, depth=0) for e in trio(0)[:2]]
    cinco = [jersey(n, w) for n, w in (("ka1", 400), ("ts1", 430), ("am1", 400), ("me1", 400), ("cr1", 430))]
    pos = [(215, 960, 9), (865, 960, -9), (390, 1040, 4), (690, 1040, -4), (540, 1100, 0)]
    shots = [
        sh(0, B, "sorpresa", fondo, [
            *dos, El(BIG("PAGUÉ 2", 330, sy=1.0), 540, 400, -1, t1=p(0, "tres") - .05, depth=0),
            El(j3[2], 540, 830, p(0, "tres"), frm=(0, -900), s0=1.2, dur=.45, float_=6, depth=0),
            El(BIG("ME LLEVÉ 3", 330, gold=True, sy=1.0), 540, 400, p(0, "tres"), **top)]),
        sh(B, p(1, "yo"), "piensa", None, [El(BIG("¿CÓMO?", 380, sy=1.0), 540, 420, B, **top)], fs=1.0, dy=120,
           cam=[(B, 1.0, 540, 900), (p(1, "yo"), 1.05, 540, 900)]),
        sh(p(1, "yo"), C, "piensa", foto("cr4", p(1, "yo"), C, (1.05, .5, .6), (1.40, .37, .70), luz=.8), [
            El(cinta("yo solo quería", 92), 540, 330, p(1, "yo"), frm=U, **lento),
            El(BLA("LA DEL MADRID", 270, sy=1.1), 540, 520, p(1, "madrid"), **top)]),
        sh(C, p(2, "quise"), "sorpresa", foto("me4", C, p(2, "quise"), (1.0, .55, .45), (1.15, .5, .45)), [
            El(cinta("pero luego vi", 92), 540, 330, C + .05, frm=U, **lento),
            El(BIG("LA DE ARGENTINA", 250, gold=True, sy=1.2), 540, 520, p(2, "arg"), **top)]),
        sh(p(2, "quise"), D, "sorpresa", fondo, [
            El(j3[0], 270, 850, -1, rot=7, float_=6, depth=0),
            El(j3[1], 800, 850, p(2, "quise"), frm=R, rot0=-25, rot=-7, s0=.6, dur=.45, float_=6, depth=0),
            El(BIG("¡TAMBIÉN!", 330, sy=1.0), 540, 400, p(2, "quise") + .05, **top)]),
        sh(D, p(3, "puesta"), "piensa", foto("ba4", D, p(3, "puesta"), (1.0, .5, .45), (1.2, .5, .42)), [
            El(BLA("¿Y LA TERCERA?", 270, sy=1.1), 540, 370, D + .05, **top)]),
        sh(p(3, "puesta"), p(3, "gratis"), "guino", None, [
            El(cinta("la que traigo puesta", 92), 540, 330, p(3, "puesta") + .05, frm=U, **lento)], fs=1.0, dy=60,
           cam=[(p(3, "puesta"), 1.0, 540, 960), (p(3, "gratis"), 1.15, 540, 1100)]),
        sh(p(3, "gratis"), E, "sorpresa", fondo, [
            El(jersey("ba1", 820), 540, 850, p(3, "gratis"), s0=1.25, dur=.4, rot=-4, float_=6, depth=0),
            El(BIG("¡GRATIS!", 400, gold=True, sy=1.0), 540, 400, p(3, "gratis") + .02, **top)]),
        sh(E, G, "saluda", fondo, [
            *trio(E - .1, y=1050, paso=.12),
            El(cinta("las tres por", 80), 300, 315, E + .05, frm=U, **lento),
            El(tachado("$2,400", 120), 800, 315, E + .2, frm=U, **lento),
            El(BIG("$1,600", 400, gold=True, sy=1.0), 540, 560, p(4, "mil"), **top),
            El(badge("SALEN EN $533 CADA UNA", 700, 100, 62), 540, 790, p(4, "mil") + .7, frm=Dn, **lento)], dy=500),
        sh(G, I - .2, "guino", fondo, [
            El(jersey("am1", 640), 540, 830, G + .05, t1=p(5, "mex"), frm=R, rot0=-25, rot=5, s0=.6, dur=.45, float_=6, depth=0),
            El(BLA("¿Y EL ENVÍO?", 300, sy=1.05), 540, 380, G + .1, t1=p(5, "gratis") - .04, **top),
            El(BIG("ENVÍO GRATIS", 300, gold=True, sy=1.05), 540, 400, p(5, "gratis"), **top),
            El(BLA("A TODO MÉXICO", 240), 540, 655, p(5, "mex"), frm=L, **lento),
            El(cinta("llega en 7 a 13 días hábiles", 58), 540, 850, p(5, "mex") + .5, frm=Dn, **lento)]),
        sh(I - .2, p(6, "cinco"), "sorpresa", foto("mu3", I - .2, p(6, "cinco"), (1.0, .42, .52), (1.12, .42, .52), luz=.85), [
            El(BLA("¿QUIERES MÁS?", 280, sy=1.1), 540, 380, I, **top)]),
        sh(p(6, "cinco"), J, "sorpresa", fondo, [
            *[El(cinco[i], *pos[i][:2], p(6, "cinco") + .13 * i, rot=pos[i][2], frm=(0, 600), s0=.6, dur=.45, float_=5, depth=0) for i in range(5)],
            El(BIG("LLEVAS 5", 300, gold=True, sy=1.0), 540, 385, p(6, "cinco"), **top),
            El(BLA("PAGAS 3", 300), 540, 670, p(6, "tres"), frm=L, **lento)], dy=560),
        sh(J, p(7, "solo"), "saluda", fondo, [
            *trio(J, y=940, paso=.12),
            El(cinta("toca el botón", 92), 540, 610, J + .05, frm=U, **lento),
            El(BIG("ESCOGE LAS TUYAS", 250, gold=True, sy=1.2), 540, 390, p(7, "escoge"), **top)]),
        sh(p(7, "solo"), FIN, "saluda", None, [
            El(BIG("LLEVAS 3, PAGAS 2", 250, gold=True, sy=1.2), 540, 390, p(7, "solo"), **top),
            El(cinta("se aplica solo en el carrito", 66), 540, 575, p(7, "solo") + .3, frm=U, **lento),
            El(badge("ENVÍO GRATIS A TODO MÉXICO", 800, 100, 62), 540, 700, p(7, "solo") + .6, frm=Dn, **lento),
            El(cinta("footballfrenzyshop.store · hasta el 25 de enero", 42), 540, 835, p(7, "solo") + .9, frm=Dn, **lento)],
           fs=.94, dy=310, cam=[(p(7, "solo"), 1.05, 540, 960), (p(7, "solo") + .8, 1.0, 540, 960)]),
    ]
    cues = [(x["t0"] - .12, "whoosh") for x in shots[1:]]
    cues += [(x + .04, "hit") for x in (p(0, "tres"), p(3, "gratis"), p(4, "mil"), p(6, "cinco"))]   # solo 4 golpes, suaves
    return shots, list(zip(ST, wavs)), cues, FIN, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, _, env = escenas()
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (300, 533), interpolation=cv2.INTER_AREA)
               for t in map(float, sys.argv[-1].split(","))]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(S + "hoja2.jpg")
    else:
        os.makedirs(HERE + "out/pauta", exist_ok=True)
        K.make(escenas, HERE + "out/pauta/pauta-3x2-frenzy.mp4")
