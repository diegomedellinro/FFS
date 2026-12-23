"""Reel de Frenzy (versión Madrid): las 3 jerseys del Real Madrid 26/27 y un dato de cada una, sobre un video del dueño.

El video (22 dic 2026) se ve de fondo todo el tiempo, sin su audio, y el original no se sube al repo. Las tarjetas de detalle
son recortes de las fotos de la tienda. Datos y fuentes: datos.py, EPIS["tresmadrid"].
Antes: ffmpeg -i video.mp4 -an -q:v 2 $TRES/fr/%04d.jpg ; $TRES/{rosa,blanca,verde}.png = recortes de detalle.
Uso: python3 tres_madrid.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import kinetic as K
from kinetic import El, badge, FPS, HERE
import messi
from messi import BIG
from madrid import cinta
import frenzy as fz

S = messi.S = os.environ.get("TRES", "/tmp/claude-0/s/663685939626/scratchpad/tri/")
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "tresmadrid/"
W, H, N = K.W, K.H, 642
ST = (0.0, 2.7, 6.4, 9.6, 13.4, 16.55, 19.6)
P = [dict(esconden=1.52), dict(rosa=.54, dibujo=1.32, arte=2.46), dict(blanca=.24, cuello=1.10, diam=1.96, corona=2.60),
     dict(verde=.30, inic=1.16, esc=2.36), dict(tres=1.40, paga=2.30), dict(dorsal=.60, costo=1.90), dict(link=.94, perfil=1.98)]
FIN = 23.4
y_ = np.linspace(0, 1, H)
SH = (1 - .50 * np.clip(1 - y_ / .22, 0, 1) ** .8 - .72 * np.clip((y_ - .56) / .32, 0, 1))[:, None, None]


def toma(t0, t1, a, b, k0, k1):
    """Segundos a..b del video estirados a [t0, t1]; k = (zoom, x, y), con (x, y) de 0 a 1 centrado arriba de Frenzy."""
    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0)))
        q = min(N - 2.0, (a + (b - a) * u) * 30)
        i = int(q)
        im = cv2.imread(f"{S}fr/{i + 1:04d}.jpg").astype(np.float32)
        if q - i > .1:
            im = im * (1 - q + i) + cv2.imread(f"{S}fr/{i + 2:04d}.jpg") * (q - i)
        e = K.ease(u)
        z, x, y = (p + (r - p) * e for p, r in zip(k0, k1))
        z *= 1 + .18 * max(0, 1 - (t - t0) / .18) ** 2
        s = W / 720 * z
        tx, ty = min(0, max(W - 720 * s, W / 2 - x * 720 * s)), min(0, max(H - 1280 * s, 760 - y * 1280 * s))
        im = cv2.warpAffine(im, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC)
        im = im + .45 * (im - cv2.GaussianBlur(im, (0, 0), 2.5))
        return np.clip(im[..., ::-1], 0, 255) * SH
    return f


def escenas():
    env = np.zeros(int(FIN * FPS) + 2, np.float32)
    wavs = [V + f"l{i}.wav" for i in range(7)]
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I = ST

    def p(i, k):
        return ST[i] + P[i][k]
    L, R, U, Dn = (-600, 0), (600, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.3, dur=.24, depth=0)
    low = dict(frm=Dn, s0=1.3, depth=0)
    lat = dict(fs=.66, dy=355, dx=235)       # Frenzy a la derecha, deja lugar a la tarjeta
    card = dict(s0=.4, rot0=-20, rot=-3, dur=.28, float_=5, depth=0)
    c = {k: messi.tarjeta(k + ".png", (0, 0, 600, 600), 470) for k in ("rosa", "blanca", "verde")}

    def sh(t0, t1, pose, a, b, k0, k1, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, ver="madrid", cam=[(0, 1, 540, 960)], bg=toma(t0, t1, a, b, k0, k1), els=els,
                    **{**dict(fs=.74, dy=305), **kw})
    todo = (1.0, .5, .42)
    shots = [
        sh(A, p(0, "esconden"), "sorpresa", .4, 2.2, (1.55, .55, .40), (1.35, .55, .40), [
            El(BIG("LAS 3 DEL MADRID", 250, gold=True, sy=1.25), 540, 250, 0.0, frm=(0, -120), s0=1.15, dur=.15, depth=0)]),
        sh(p(0, "esconden"), B, "sorpresa", 5.2, 6.6, (1.35, .55, .40), (1.6, .60, .42), [
            El(BIG("ESCONDEN ALGO", 230, sy=1.2), 540, 250, p(0, "esconden") + .02, **top)]),
        sh(B, p(1, "dibujo"), "piensa", 9.2, 10.5, (1.0, .35, .45), (1.15, .35, .45), [
            El(BIG("LA ROSA", 300, gold=True, sy=1.0), 540, 240, p(1, "rosa") - .1, **top),
            El(badge("TERCERA 26/27", 420, 92, 54), 540, 1760, p(1, "rosa"), frm=Dn, depth=0)]),
        sh(p(1, "dibujo"), C, "piensa", 10.5, 11.3, (1.5, .32, .70), (1.9, .32, .74), [
            El(BIG("ARTESANÍA LATINA", 220, gold=True, sy=1.25), 540, 290, p(1, "arte"), **top),
            El(cinta("su dibujo se inspira en la", 74), 540, 105, p(1, "dibujo"), frm=U, depth=0),
            El(c["rosa"], 290, 1380, p(1, "dibujo") + .12, frm=(-700, 0), **card)], **lat),
        sh(C, p(2, "cuello"), "guino", 11.7, 12.2, (1.0, .45, .42), (1.12, .48, .40), [
            El(BIG("LA BLANCA", 300, gold=True, sy=1.0), 540, 240, p(2, "blanca") - .1, **top),
            El(badge("LOCAL 26/27", 380, 92, 54), 540, 1760, p(2, "blanca"), frm=Dn, depth=0)]),
        sh(p(2, "cuello"), D, "guino", 12.2, 12.5, (1.5, .45, .24), (2.0, .42, .23), [
            El(cinta("en el cuello trae los", 74), 540, 105, p(2, "cuello"), frm=U, depth=0),
            El(BIG("DIAMANTES", 260, sy=1.0), 540, 300, p(2, "diam"), **top),
            El(BIG("DE LA CORONA", 205, gold=True, sy=1.1), 540, 1740, p(2, "corona"), **low),
            El(c["blanca"], 290, 1330, p(2, "cuello") + .12, frm=(-700, 0), **card)], **{**lat, "dy": 300}),
        sh(D, p(3, "inic"), "sorpresa", 13.5, 14.2, (1.0, .6, .42), (1.15, .6, .45), [
            El(BIG("LA VERDE", 300, gold=True, sy=1.0), 540, 240, p(3, "verde") - .1, **top),
            El(badge("VISITANTE 26/27", 460, 92, 54), 540, 1760, p(3, "verde"), frm=Dn, depth=0)]),
        sh(p(3, "inic"), E, "sorpresa", 13.9, 14.3, (1.7, .60, .66), (2.3, .60, .70), [
            El(cinta("las iniciales del club", 74), 540, 105, p(3, "inic"), frm=U, depth=0),
            El(BIG("ESCONDIDAS", 245, sy=1.1), 540, 300, p(3, "esc"), **top),
            El(BIG("EN LA TELA", 230, gold=True, sy=1.0), 540, 1740, p(3, "esc") + .45, **low),
            El(c["verde"], 290, 1330, p(3, "inic") + .15, frm=(-700, 0), **card)], **{**lat, "dy": 300}),
        sh(E, p(4, "tres"), "piensa", 16.0, 17.2, (1.1, .5, .42), todo, [
            El(BIG("¿CUÁL ELIJO?", 270, sy=1.1), 540, 245, E + .1, **top)]),
        sh(p(4, "tres"), G, "guino", 2.2, 4.2, (1.35, .55, .40), (1.45, .55, .40), [
            El(BIG("LLEVA 3", 300, sy=1.0), 540, 240, p(4, "tres"), **top),
            El(BIG("PAGA 2", 330, gold=True, sy=.95), 540, 1610, p(4, "paga"), **low),
            El(badge("3X2 HASTA EL 25 DE ENERO", 760, 100, 54), 540, 1810, p(4, "paga") + .25, frm=Dn, depth=0)]),
        sh(G, I, "guino", 20.0, 21.2, (1.0, .5, .42), (1.12, .45, .42), [
            El(cinta("ponle el", 74), 540, 95, G, frm=U, depth=0),
            El(BIG("DORSAL", 310, sy=.95), 540, 315, p(5, "dorsal"), **top),
            El(BIG("SIN COSTO", 310, gold=True, sy=.95), 540, 1610, p(5, "costo"), **low),
            El(badge("NOMBRE Y NÚMERO GRATIS", 720, 100, 54), 540, 1810, p(5, "costo") + .2, frm=Dn, depth=0)]),
        sh(I, p(6, "link"), "sorpresa", 6.0, 7.2, (1.3, .55, .40), (1.2, .55, .40), [
            El(BIG("¿CUÁL TE GUSTA?", 235, sy=1.2), 540, 245, I, **top)]),
        sh(p(6, "link"), FIN, "saluda", 19.0, 21.3, (1.3, .55, .42), todo, [
            El(cinta("el link está en mi", 80), 540, 95, p(6, "link"), frm=U, depth=0),
            El(BIG("PERFIL", 320, sy=.95), 540, 320, p(6, "perfil"), **top),
            El(BIG("PIDE LAS TUYAS", 225, gold=True, sy=1.05), 540, 1610, p(6, "link") + .3, frm=L, depth=0),
            El(badge("3X2 · DORSAL GRATIS", 640, 104, 60), 540, 1800, p(6, "perfil") + .3, frm=Dn, depth=0)]),
    ]
    cues = [(x["t0"] - .12, "whoosh") for x in shots[1:]]
    for s in shots:
        cues += [(e.t0 + .04, "hit") for e in s["els"] if e.s0 > 1.2]
    return shots, list(zip(ST, wavs)), cues, FIN, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, _, env = escenas()
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (300, 533), interpolation=cv2.INTER_AREA)
               for t in map(float, sys.argv[-1].split(","))]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(S + "hoja.jpg")
    else:
        os.makedirs(HERE + "out/madrid", exist_ok=True)
        K.make(escenas, HERE + "out/madrid/tres-madrid-frenzy.mp4")
