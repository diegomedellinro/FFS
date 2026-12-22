"""Reel de Frenzy (versión Barcelona): los detalles de la jersey visitante 26/27 x Kobe Bryant, la misma que trae puesta.

Fondo: las 4 fotos de la ficha de la tienda (s1 frente, s2 espalda, s3 cuello, s4 maniquí) con movimiento de cámara. El
video que mandó el dueño era de otra tienda (Lyons Perú) y no se usó. Datos y fuentes: datos.py, EPIS["kobe"].
Uso: python3 kobe.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import kinetic as K
from kinetic import El, word, badge, cutout, FPS, HERE
from messi import BIG, SH
import frenzy as fz

S = os.environ.get("KOBE", "/tmp/claude-0/s/663685939626/scratchpad/j2/")
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "kobe/"
W, H = K.W, K.H
_im = {}


def foto(n, t0, t1, k0, k1, fy=690):
    """Cámara sobre la foto n de k0 a k1 = (escala, x, y); (x, y) es el punto de la foto que queda arriba de Frenzy."""
    def f(t):
        if n not in _im:
            _im[n] = np.array(Image.open(f"{S}s{n}.png").convert("RGB"))
        im = _im[n]
        h, w = im.shape[:2]
        u = K.ease(min(1, max(0, (t - t0) / (t1 - t0))))
        s, x, y = (p + (r - p) * u for p, r in zip(k0, k1))
        s *= 1 + 0.25 * max(0, 1 - (t - t0) / 0.18) ** 2
        s = max(s, H / h)
        tx = min(0, max(W - w * s, W / 2 - x * s + 10 * np.sin(t * 1.7)))
        ty = min(0, max(H - h * s, fy - y * s + 8 * np.sin(t * 2.3)))
        c = cv2.warpAffine(im, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_LANCZOS4,
                           borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        c += 0.7 * (c - cv2.GaussianBlur(c, (0, 0), 3))
        # brillo que cruza la tela, como si se moviera la luz
        q = (np.arange(W)[None] + 0.45 * np.arange(H)[:, None]) - (-300 + 2500 * ((t - t0) / max(0.6, t1 - t0)))
        c *= 1 + 0.30 * np.exp(-(q / 170.0) ** 2)[..., None]
        return np.clip(c, 0, 255) * SH
    return f


ST = (0.0, 2.5, 4.8, 7.3, 10.35, 12.45, 16.05, 18.75)
FIN = 22.3


def escenas():
    env = np.zeros(int(FIN * FPS) + 2, np.float32)
    wavs = [V + f"l{i}.wav" for i in range(8)]
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I, J = ST
    L, R, U, Dn = (-600, 0), (600, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.3, dur=0.24, depth=0)
    low = dict(frm=Dn, s0=1.3, depth=0)
    mini = dict(ver="barcelona", fs=0.74, dy=305, cam=[(0, 1, 540, 960)])
    big = dict(ver="barcelona")
    jer = cutout("barca_away.png", 860)
    kobe, esc, esc4, msg = (401, 371), (622, 376), (629, 340), (510, 625)

    def sh(t0, t1, pose, n, k0, k1, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, bg=foto(n, t0, t1, k0, k1), els=els, **{**mini, **kw})

    shots = [
        # gancho: Frenzy trae puesta la jersey; se acerca a su pecho
        dict(t0=A, t1=A + 1.26, pose="sorpresa", dy=100, cam=[(0, 1.5, 555, 830), (.35, 1.0, 540, 950)], els=[
            El(word("hay un mensaje de", 112), 540, 150, 0.0, frm=U, depth=0),
            El(BIG("KOBE", 460, gold=True, sy=1.05), 540, 430, .70, layer="back", depth=.85, dur=.24, s0=.7, frm=(0, 260))],
            **big),
        dict(t0=A + 1.26, t1=B, pose="sorpresa", dy=100, cam=[(A + 1.26, 1.0, 540, 960), (A + 1.9, 1.32, 540, 1130), (B, 1.36, 540, 1130)], els=[
            El(BIG("ESCONDIDO", 270, sy=1.2), 540, 300, A + 1.30, **top),
            El(word("en mi jersey", 150), 540, 1690, A + 1.86, frm=L, depth=0)], **big),
        dict(t0=B, t1=B + .60, pose="piensa", dy=0, cam=[(B, 1.1, 555, 840), (B + .6, 1.2, 555, 820)], els=[
            El(BIG("¿DÓNDE?", 330, sy=1.1), 540, 1640, B, **low)], **big),
        sh(B + .60, C, "piensa", 4, (1.95, 494, 520), (2.7, 494, 350), [
            El(word("espérate, primero", 118), 540, 1560, B + .64, frm=L, depth=0),
            El(BIG("MIRA EL PECHO", 230, gold=True, sy=.95), 540, 1715, B + 1.42, **low)]),
        sh(C, C + 1.12, "guino", 1, (3.6, 401, 371), (6.0, *kobe), [
            El(BIG("EL LOGO", 290), 540, 230, C + .10, **top),
            El(BIG("DE KOBE", 290, gold=True, sy=1.1), 540, 1670, C + .44, **low)]),
        sh(C + 1.12, D, "guino", 4, (5.6, 359, 335), (4.4, 359, 335), [
            El(word("en lugar", 150), 540, 150, C + 1.28, frm=U, depth=0),
            El(BIG("DEL DE NIKE", 250, sy=1.1), 540, 1670, C + 1.52, **low)]),
        sh(D, D + .90, "saluda", 2, (1.9, 512, 420), (2.5, 512, 330), [
            El(word("¿y la tela?", 160), 540, 1620, D + .10, frm=L, depth=0)], fs=.6, dy=375),
        sh(D + .90, D + 1.72, "saluda", 2, (3.0, 512, 330), (4.0, 540, 300), [
            El(BIG("PIEL DE", 270), 540, 220, D + .94, **top),
            El(BIG("SERPIENTE", 270, gold=True, sy=1.1), 540, 1670, D + 1.28, **low)], fs=.6, dy=375),
        sh(D + 1.72, E, "guino", 1, (3.4, 470, 235), (3.9, 560, 250), [
            El(word("como el apodo de Kobe", 90), 540, 1560, D + 1.76, frm=L, depth=0),
            El(BIG("MAMBA NEGRA", 235, gold=True, sy=.95), 540, 1715, D + 2.16, **low)]),
        sh(E, E + 1.0, "sorpresa", 1, (3.2, *esc), (4.4, *esc), [
            El(BIG("EL ESCUDO", 270), 540, 220, E + .22, **top),
            El(word("cambia de color", 135), 540, 1610, E + .62, frm=R, depth=0)]),
        sh(E + 1.0, G, "sorpresa", 4, (4.9, *esc4), (4.3, *esc4), [
            El(BIG("CAMBIA", 270), 540, 220, E + 1.02, **top),
            El(BIG("CON LA LUZ", 260, gold=True, sy=1.1), 540, 1670, E + 1.32, **low)]),
        dict(t0=G, t1=G + 1.20, pose="piensa", cam=[(G, 1.05, 555, 850), (G + 1.2, 1.18, 555, 830)], els=[
            El(word("¿y el", 140), 540, 170, G, frm=U, depth=0),
            El(BIG("MENSAJE?", 300, sy=1.1), 540, 1640, G + .28, **low)], **big),
        sh(G + 1.20, I, "piensa", 1, (2.0, 512, 400), (4.2, 505, 195), [
            El(word("escondido", 140), 540, 1550, G + 1.30, frm=L, depth=0),
            El(BIG("DENTRO DEL CUELLO", 230, gold=True, sy=.95), 540, 1710, G + 1.92, **low)]),
        sh(I, I + .56, "sorpresa", 3, (2.0, 512, 640), (2.3, *msg), [
            El(BIG("DICE:", 300), 540, 1650, I, **low)]),
        sh(I + .56, J, "saluda", 3, (2.3, *msg), (2.75, *msg), [
            El(word("deja el juego", 130), 540, 1560, I + .60, t1=I + 1.55, frm=L, depth=0),
            El(BIG("MEJOR", 330, gold=True, sy=.85), 540, 1715, I + 1.08, t1=I + 1.55, **low),
            El(word("deja el juego mejor", 104), 540, 1575, I + 1.50, frm=L, depth=0),
            El(word("de como lo encontraste", 88), 540, 1700, I + 1.62, frm=R, depth=0)]),
        dict(t0=J, t1=J + .82, pose="sorpresa", blur=.8, bt=J - .3, cam=[(J, 1.2, 540, 960), (J + .5, 1.0, 540, 960)], els=[
            El(BIG("¿LA QUIERES?", 235), 540, 330, J, **top),
            El(jer, 540, 1060, J + .05, frm=(0, 900), rot0=-30, rot=-3, dur=.3, float_=8)], **big),
        dict(t0=J + .82, t1=FIN, pose="saluda", fs=1.16, dy=185, cam=[(J + .82, 1.35, 555, 850), (J + 1.3, 1.0, 540, 950), (FIN, 1.03, 540, 950)], els=[
            El(word("el link está en mi", 104), 540, 170, J + .84, frm=U),
            El(BIG("PERFIL", 380, sy=1.15), 540, 420, J + 1.54, layer="back", depth=.85, dur=.26, s0=.7, frm=(0, 260)),
            El(BIG("PIDE LA TUYA", 215, gold=True, sy=1.25), 540, 1440, J + 1.2, frm=L, depth=1.1),
            El(badge("3X2 HASTA EL 25 DE ENERO", 760, 110, 56), 540, 1640, J + 1.8, frm=Dn)], **big),
    ]
    cues = [(x["t0"] - .12, "whoosh") for x in shots[1:]]
    for s in shots:
        cues += [(e.t0 + .04, "hit") for e in s["els"] if e.s0 != 1.0]
    return shots, list(zip(ST, wavs)), cues, FIN, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, _, env = escenas()
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (300, 533), interpolation=cv2.INTER_AREA)
               for t in map(float, sys.argv[-1].split(","))]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(S + "hoja.jpg")
    else:
        os.makedirs(HERE + "out/kobe", exist_ok=True)
        K.make(escenas, HERE + "out/kobe/barcelona-kobe-frenzy.mp4", mus=lambda *a: K.music(*a) * 0.6)
