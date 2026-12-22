"""Reel de Frenzy: desglose del unboxing de la jersey de despedida de Messi con Argentina (versión jugador).

El video del unboxing lo mandó el dueño (22 dic 2026). Va sin su audio (traía una canción con derechos) y el original no
se sube al repo; tampoco se usa la toma de la etiqueta. Datos y fuentes: datos.py, EPIS["messi"].
Antes: ffmpeg -i unboxing.mp4 -an -q:v 2 $MESSI/fr/%04d.jpg ; fotos p2f.jpg y p3f.jpg de la ficha de la tienda.
Uso: python3 messi.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import kinetic as K
from kinetic import El, word, badge, cutout, FPS, HERE, GOLD
import frenzy as fz

S = os.environ.get("MESSI", "/tmp/claude-0/s/663685939626/scratchpad/messi/")
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "messi/"
ST = (0.0, 3.2, 6.3, 8.4, 11.05, 14.0, 17.85, 21.0)
FIN = 24.6
W, H = K.W, K.H

# sombra: arriba para el título y abajo para Frenzy y las letras
_y = np.linspace(0, 1, H)
SH = (1 - 0.62 * np.clip(1 - _y / 0.24, 0, 1) ** 0.8 - 0.80 * np.clip((_y - 0.50) / 0.35, 0, 1))[:, None, None]


def fit(spr, w=1010):
    """Achica una palabra para que quepa completa en la pantalla (el sprite trae 40 px de margen)."""
    k = min(1, (w + 80) / spr.shape[1])
    return cv2.resize(spr, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else spr


def BIG(*a, **k):
    return fit(K.BIG(*a, **k))


def clip(t0, t1, a, b, k0, k1):
    """Toma del unboxing de a a b (s) estirada a [t0, t1]. k = (zoom, x, y): el punto (x, y) de la toma, de 0 a 1,
    queda centrado arriba de Frenzy."""
    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0)))
        q = min(575.0, max(0.0, (a + (b - a) * u) * 30))
        i = int(q)
        im = cv2.imread(f"{S}fr/{i + 1:04d}.jpg").astype(np.float32)
        if q - i > 0.1 and i < 575:          # cámara lenta: mezcla los cuadros vecinos
            im = im * (1 - q + i) + cv2.imread(f"{S}fr/{i + 2:04d}.jpg") * (q - i)
        e = K.ease(u)
        z, x, y = (p + (r - p) * e for p, r in zip(k0, k1))
        z *= 1 + 0.25 * max(0, 1 - (t - t0) / 0.18) ** 2
        s = W / 576 * z
        tx = min(0, max(W - 576 * s, W / 2 - x * 576 * s))
        ty = min(0, max(H - 1024 * s, 690 - y * 1024 * s))
        im = cv2.warpAffine(im, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC,
                            borderMode=cv2.BORDER_REPLICATE)
        im = im + 0.5 * (im - cv2.GaussianBlur(im, (0, 0), 2.5))
        return np.clip(im[..., ::-1], 0, 255) * SH
    return f


def tarjeta(path, box, w):
    """Recorte de una foto de la tienda en una tarjeta con borde dorado."""
    im = Image.open(S + path).convert("RGB").crop(box)
    im = np.array(im.resize((w, int(im.height * w / im.width)), Image.LANCZOS))
    h = im.shape[0]
    big = np.zeros((h + 120, w + 120, 4), np.uint8)
    m = Image.new("L", (w + 120, h + 120), 0)
    from PIL import ImageDraw
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([50, 50, w + 70, h + 70], 44, fill=255)
    big[..., :3] = GOLD
    big[..., 3] = np.maximum(np.array(m), (cv2.GaussianBlur(np.array(m), (0, 0), 18) * 0.6).astype(np.uint8))
    n = Image.new("L", (w, h), 0)
    ImageDraw.Draw(n).rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=255)
    a = np.array(n)[..., None] / 255
    big[60:60 + h, 60:60 + w, :3] = big[60:60 + h, 60:60 + w, :3] * (1 - a) + im * a
    return big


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
    chest = dict(depth=0)
    mini = dict(fs=0.74, dy=305, cam=[(0, 1, 540, 960)])
    sol = tarjeta("p2f.jpg", (170, 40, 1110, 1040), 660)
    nuca = tarjeta("p3f.jpg", (325, 500, 625, 790), 760)
    last = cutout("arg_last.png", 860)

    def sh(t0, t1, pose, a, b, k0, k1, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, bg=clip(t0, t1, a, b, k0, k1), els=els, **{**mini, **kw})

    shots = [
        sh(A, A + 1.82, "sorpresa", 0.85, 2.6, (1.25, .5, .55), (1.35, .5, .55), [
            El(BIG("ADIDAS", 330, sy=1.05), 540, 250, 0.0, **top),
            El(word("quitó su", 150), 540, 1560, .50, frm=L, **chest),
            El(BIG("LOGO", 250, gold=True, sy=0.92), 540, 1715, 1.0, frm=Dn, s0=1.3, **chest)]),
        sh(A + 1.82, B, "sorpresa", 2.6, 4.1, (1.35, .5, .50), (1.2, .5, .45), [
            El(word("por un solo", 140), 540, 150, 1.86, frm=U, **chest),
            El(BIG("JUGADOR", 270, sy=1.1), 540, 1670, 2.50, frm=Dn, s0=1.3, **chest)]),
        dict(t0=B, t1=B + .46, pose="piensa", cam=[(B, 1.05, 555, 860), (B + .5, 1.15, 555, 840)], els=[
            El(BIG("¿QUIÉN?", 330, sy=1.1), 540, 1640, B, frm=Dn, s0=1.3, depth=0)]),
        sh(B + .46, B + 1.40, "sorpresa", 9.5, 10.6, (1.15, .47, .50), (1.0, .5, .50), [
            El(BIG("MESSI", 380, gold=True, sy=1.0), 540, 250, B + .48, **top)]),
        sh(B + 1.40, C, "guino", 4.7, 6.6, (1.15, .45, .42), (1.25, .45, .40), [
            El(word("la última que usó con", 100), 540, 1560, B + 1.44, frm=L, **chest),
            El(BIG("ARGENTINA", 250, sy=0.92), 540, 1715, B + 2.45, frm=Dn, s0=1.3, **chest)]),
        sh(C, C + 1.2, "piensa", 5.0, 6.0, (2.0, .28, .46), (2.6, .25, .46), [
            El(word("¿y qué pusieron", 118), 540, 1560, C, frm=L, **chest),
            El(BIG("AHÍ?", 260, sy=0.92), 540, 1715, C + .68, frm=Dn, s0=1.3, **chest)]),
        sh(C + 1.2, D, "guino", 13.45, 14.95, (1.2, .60, .62), (1.5, .60, .63), [
            El(BIG("EL LOGO", 290), 540, 230, C + 1.24, **top),
            El(BIG("DE LEO", 290, gold=True, sy=1.1), 540, 1670, C + 1.56, frm=Dn, s0=1.3, **chest)]),
        sh(D, D + 1.70, "saluda", 17.95, 19.15, (1.0, .5, .60), (1.0, .5, .60), [
            El(BIG("SOL DE MAYO", 235, gold=True), 540, 230, D + .12, **top),
            El(word("por delante", 150), 540, 1610, D + 1.10, frm=L, **chest)], fs=.6, dy=375),
        sh(D + 1.70, E, "saluda", 18.9, 19.15, (1.0, .5, .60), (1.1, .5, .60), [
            El(BIG("SOL DE MAYO", 235, gold=True), 540, 230, D, depth=0),
            El(sol, 540, 750, D + 1.72, frm=(900, 0), rot0=25, rot=-2, dur=.28, float_=5, depth=0),
            El(word("y por detrás", 150), 540, 1610, D + 1.92, frm=R, **chest)], fs=.6, dy=375),
        sh(E, E + 1.80, "sorpresa", 7.95, 9.4, (1.0, .5, .42), (1.0, .5, .50), [
            El(word("¿y atrás?", 160), 540, 1610, E + .1, E + .78, frm=L, **chest),
            El(BIG("MESSI 10", 300, gold=True, sy=1.0), 540, 1690, E + .80, frm=Dn, s0=1.3, **chest)], fs=.6, dy=375),
        sh(E + 1.80, G, "guino", 9.4, 10.9, (1.35, .45, .42), (1.55, .45, .42), [
            El(BIG("TIPOGRAFÍA", 255), 540, 230, E + 1.90, **top),
            El(BIG("OFICIAL", 290, gold=True, sy=1.1), 540, 1670, E + 2.48, frm=Dn, s0=1.3, **chest)]),
        dict(t0=G, t1=G + 1.22, pose="piensa", cam=[(G, 1.3, 555, 850), (G + .9, 1.42, 555, 830)], els=[
            El(word("pero casi", 130), 540, 330, G, frm=U, depth=0),
            El(BIG("NADIE VE ESTO", 205), 540, 1660, G + .34, frm=Dn, s0=1.3, depth=0)]),
        sh(G + 1.22, G + 2.04, "piensa", 7.9, 8.5, (2.2, .43, .11), (3.4, .43, .11), [
            El(BIG("EN EL CUELLO", 230, sy=1.1), 540, 1670, G + 1.60, frm=Dn, s0=1.3, **chest)]),
        sh(G + 2.04, I, "sorpresa", 8.5, 8.9, (3.4, .43, .11), (3.6, .43, .11), [
            El(nuca, 540, 660, G + 2.06, s0=.4, rot0=-20, rot=2, dur=.26, float_=5, depth=0),
            El(word("ARGENTINA", 130), 540, 1560, G + 2.10, frm=L, **chest),
            El(BIG("10 · MESSI", 250, gold=True, sy=0.92), 540, 1715, G + 2.56, frm=Dn, s0=1.3, **chest)]),
        sh(I, I + 1.34, "guino", 15.25, 16.15, (1.1, .55, .45), (1.3, .6, .45), [
            El(word("versión", 150), 540, 130, I + .36, frm=U, **chest),
            El(BIG("JUGADOR", 290, gold=True, sy=1.1), 540, 1670, I + .66, frm=Dn, s0=1.3, **chest)]),
        sh(I + 1.34, J, "guino", 11.5, 13.2, (1.1, .65, .50), (1.45, .68, .50), [
            El(BIG("CORTE AJUSTADO", 200), 540, 220, I + 1.38, **top),
            El(word("como en la cancha", 118), 540, 1580, I + 2.14, frm=L, **chest),
            El(badge("PIDE UNA TALLA MÁS", 620, 104, 58), 540, 1730, I + 1.75, frm=Dn, depth=0)]),
        dict(t0=J, t1=J + .82, pose="sorpresa", blur=.8, bt=J - .3, cam=[(J, 1.2, 540, 960), (J + .5, 1.0, 540, 960)], els=[
            El(BIG("¿LA QUIERES?", 235), 540, 330, J, **top),
            El(last, 540, 1060, J + .05, frm=(0, 900), rot0=-30, rot=-3, dur=.3, float_=8)]),
        dict(t0=J + .82, t1=FIN, pose="saluda", fs=1.16, dy=185, cam=[(J + .82, 1.35, 555, 850), (J + 1.3, 1.0, 540, 950), (FIN, 1.03, 540, 950)], els=[
            El(word("el link está en mi", 104), 540, 170, J + .84, frm=U),
            El(BIG("PERFIL", 380, sy=1.15), 540, 420, J + 1.54, layer="back", depth=.85, dur=.26, s0=.7, frm=(0, 260)),
            El(BIG("PIDE LA TUYA", 215, gold=True, sy=1.25), 540, 1440, J + 1.2, frm=L, depth=1.1),
            El(badge("3X2 HASTA EL 25 DE ENERO", 760, 110, 56), 540, 1640, J + 1.8, frm=Dn)]),
    ]
    cues = [(x["t0"] - .12, "whoosh") for x in shots[1:]]
    for s in shots:
        cues += [(e.t0 + .04, "hit") for e in s["els"] if e.t0 >= s["t0"] - .01 and e.s0 > 1.2]   # sin "pop": tapaba la voz
    return shots, list(zip(ST, wavs)), cues, FIN, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, _, env = escenas()
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (300, 533), interpolation=cv2.INTER_AREA)
               for t in map(float, sys.argv[-1].split(","))]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(S + "hoja.jpg")
    else:
        os.makedirs(HERE + "out/messi", exist_ok=True)
        K.make(escenas, HERE + "out/messi/messi-despedida-frenzy.mp4", mus=lambda *a: K.music(*a) * 0.6)
