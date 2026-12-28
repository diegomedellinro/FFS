"""Reel de Frenzy (versión Madrid, en chiquito): "El regalo perfecto no exis..." con la Real Madrid local 26/27 (28 dic 2026).

Fondo: video que mandó el dueño, sin su audio; traía un letrero arriba ("El regalo perfecto no existe"), por eso toda toma se
recorta con zoom >= 1.27 y sin el 20 % de arriba. Se evita el tramo 14.8-17.5 s (etiqueta colgando). El original no se sube al repo.
Lo que se dice se ve en el video: dibujo en las letras, tejido del cuello y hoyitos de la tela.
Antes: ffmpeg -i video.mov -an -vf fps=30 -q:v 2 $REGALO/fr/%04d.jpg
$REGALO/st/1.jpg y 7.jpg = frente y espalda de la ficha real-madrid-home-men-jersey-26-27 (el nombre y número se dibujan de ejemplo).
Uso: python3 regalo_madrid.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import kinetic as K
from kinetic import El, badge, FPS, HERE
import messi
from messi import fit
from madrid import cinta
from pauta3x2 import BLA
import tipos
from tipos import dur
import frenzy as fz

S = os.environ.get("REGALO", "/tmp/claude-0/s/663685939626/scratchpad/nuevo/")
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "regalo_madrid/"
tipos.V = V
P = [dict(regalo=.14, no=.92), dict(mira=1.02, letras=1.54), dict(mueves=.96, dibujo=1.96), dict(tejido=2.06), dict(aire=2.0),
     dict(nombre=1.76, costo=2.24), dict(video=.7, regalar=1.84), dict(link=.14, perfil=.72)]
W, H, N = K.W, K.H, 909
y_ = np.linspace(0, 1, H)
SH = (.93 - .52 * np.clip(1 - y_ / .27, 0, 1) ** .7 - .60 * np.clip((y_ - .66) / .30, 0, 1))[:, None, None]


def BIG(*a, **k):
    return fit(K.BIG(*a, **k), 960)


def toma(t0, t1, a, b, k0, k1):
    """Segundos a..b del video estirados a [t0, t1]; k = (zoom, x, y), con (x, y) de 0 a 1 llevado a y=860."""
    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0)))
        q = min(N - 2.0, (a + (b - a) * u) * 30)
        i = int(q)
        im = cv2.imread(f"{S}fr/{i + 1:04d}.jpg").astype(np.float32)
        if q - i > .1:
            im = im * (1 - q + i) + cv2.imread(f"{S}fr/{i + 2:04d}.jpg") * (q - i)
        z, x, y = (p + (r - p) * K.ease(u) for p, r in zip(k0, k1))
        z = max(z, 1.27)
        s = W / 720 * z
        tx = min(0, max(W - 720 * s, W / 2 - x * 720 * s))
        ty = min(-.212 * 1280 * s, max(H - 1280 * s, 860 - y * 1280 * s))     # -.212: fuera el letrero del video
        im = cv2.warpAffine(im, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC)
        im = im + .45 * (im - cv2.GaussianBlur(im, (0, 0), 2.5))
        return np.clip(im[..., ::-1], 0, 255) * SH
    return f


def musica(total, sr=24000):
    """Tema nuevo y propio: dembow a 94 bpm en Re menor, con bajo 808, guitarra pulsada y flauta. Se corta en el "¡Espérate!"."""
    b = 60 / 94
    n = int(total * sr) + 2 * sr
    out = np.zeros(n)
    rng = np.random.default_rng(26)
    corte = escenas()[1][1][0] if os.path.exists(V + "l1.wav") else 2.5     # inicio de "¡Espérate!"
    drop = corte + 1.0

    def add(t0, x, g):
        i = int(t0 * sr)
        if 0 <= i < n:
            out[i:i + len(x)] += x[:n - i] * g

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def cuerda(m, d=.9):                     # Karplus-Strong: suena a guitarra
        p = int(sr / hz(m))
        k = int(d * sr)
        afina = hz(m) * (p + .5) / sr            # el retardo es entero: se corrige estirando
        k0, k = k, int(k * afina) + 2
        r = rng.uniform(-1, 1, p)
        r = (r + np.roll(r, 1) + np.roll(r, 2)) / 3
        ts = []
        while len(ts) * p < k:
            ts.append(r)
            r = .994 * (.5 * r + .5 * np.roll(r, 1))
        x = np.concatenate(ts)[:k]
        k = k0
        x = np.interp(np.arange(k) * afina, np.arange(len(x)), x)
        return x * np.minimum(1, np.arange(k)[::-1] / (.05 * sr)) / (np.abs(x).max() + 1e-9)

    def bajo(m, d):
        t = np.arange(int(d * sr)) / sr
        x = np.sin(2 * np.pi * (hz(m) * t + .9 * (1 - np.exp(-t * 40))))
        return np.tanh(2.2 * x) * np.exp(-t * 2.2) * np.minimum(1, (d - t) * 40)

    def flauta(m, d):
        t = np.arange(int(d * sr)) / sr
        vib = .012 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 4)
        f = 2 * np.pi * np.cumsum(hz(m) * (1 + vib)) / sr
        x = np.sin(f) + .22 * np.sin(2 * f) + .07 * np.sin(3 * f) + .02 * rng.standard_normal(len(t))
        return x * np.minimum(1, t * 25) * np.minimum(1, (d - t) * 14)
    t = np.arange(int(.3 * sr)) / sr
    bombo = np.sin(2 * np.pi * (50 * t + 5 * (1 - np.exp(-t * 34)))) * np.exp(-t * 12)
    rz = rng.standard_normal(int(.16 * sr))
    tn = np.arange(len(rz)) / sr
    alto = rz - np.convolve(rz, np.ones(7) / 7, "same")
    caja = alto * np.exp(-tn * 34) + .6 * np.sin(2 * np.pi * 210 * tn) * np.exp(-tn * 40)
    plato = (rz - np.convolve(rz, np.ones(3) / 3, "same")) * np.exp(-tn * 95)
    acordes = [(38, (62, 65, 69)), (34, (62, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67))]      # Dm Bb F C
    frase = [(0, 74, .7), (1, 77, .45), (1.5, 76, .45), (2, 74, .9), (3.25, 72, .6),
             (4, 74, .7), (5, 70, .45), (5.5, 72, .45), (6, 74, 1.5),
             (8, 77, .7), (9, 81, .45), (9.5, 79, .45), (10, 77, .9), (11.25, 76, .6), (12, 76, .7), (13, 72, .45), (13.5, 74, .45), (14, 76, 1.5)]
    # intro calmada: solo guitarra
    for q in np.arange(0, corte - .15, b / 2):
        add(q, cuerda((62, 69, 65, 69)[int(round(q / b * 2)) % 4], .7), .5)
    for c in range(int((total - drop) / (4 * b)) + 1):
        t0 = drop + c * 4 * b
        raiz, ac = acordes[c % 4]
        for q in range(4):
            add(t0 + q * b, bombo, .8)
        for q in (.75, 1.5, 2.75, 3.5):
            add(t0 + q * b, caja, .42)
        for q in np.arange(0, 4, .5):
            add(t0 + (q + .25) * b, plato, .16)
        for q, d in ((0, .7), (.75, .6), (1.5, .45), (2, .7), (2.75, .6), (3.5, .45)):
            add(t0 + q * b, bajo(raiz, d * b), .42)
        for q, j in zip((0, .5, 1, 1.5, 2, 2.5, 3, 3.5), (0, 1, 2, 1, 0, 2, 1, 2)):
            add(t0 + q * b, cuerda(ac[j], .8), .40)
        if c % 4 == 0:
            for q, m, d in frase:
                add(t0 + q * b, flauta(m, d * b), .20)
    f = np.fft.rfft(out)                     # menos grave: que se oiga en el celular
    fr = np.fft.rfftfreq(n, 1 / sr)
    x = np.fft.irfft(f * (.6 + 1.6 / (1 + (240 / np.maximum(fr, 1)) ** 4)), n)
    x = np.tanh(x / np.percentile(np.abs(x), 99.6))
    return x / np.abs(x).max()


_T = {}


def tarjeta(k):
    """Foto de la tienda en tarjeta; en la espalda se dibuja un nombre de ejemplo."""
    if k not in _T:
        im = Image.open(f"{S}st/{dict(frente=1, espalda=7)[k]}.jpg").convert("RGB")
        if k == "espalda":
            d = ImageDraw.Draw(im)
            f = [ImageFont.truetype(HERE + "fonts/Anton.ttf", z) for z in (150, 560)]
            d.text((985, 560), "SU NOMBRE", font=f[0], fill=(18, 62, 58), anchor="mm")
            d.text((985, 960), "10", font=f[1], fill=(18, 62, 58), anchor="mm")
        im.save(f"{S}st/{k}_{os.getpid()}.png")
        messi.S, v = S, messi.S
        _T[k] = messi.tarjeta(f"st/{k}_{os.getpid()}.png", (250, 60, 1750, 1960) if k == "espalda" else (150, 60, 1900, 1960), 560)
        messi.S = v
    return _T[k]


def escenas():
    wavs = [V + f"l{i}.wav" for i in range(8)]
    gap = (.35, .6, .9, .7, .7, .7, .5)
    ST = [.15]
    for i, g in enumerate(gap):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[7] + dur(7) + 1.6
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I, J = ST

    def p(i, k):
        return ST[i] + P[i][k]
    Dn = (0, 500)
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    chica = dict(frm=(0, -300), dur=.35, depth=0)
    lado = dict(frm=(600, 0), dur=.35, depth=0)
    Y0, Y1, XB, YB = 200, 425, 735, 1500      # renglón chico, renglón grande, letrero junto a Frenzy

    def sh(t0, t1, pose, a, b, k0, k1, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, ver="madrid", cam=[(0, 1, 540, 960)], bg=toma(t0, t1, a, b, k0, k1), els=els,
                    **{**dict(fs=.50, dy=345, dx=-275), **kw})
    g = .1
    shots = [
        # gancho: la frase se queda a medias, como el meme; Frenzy todavía no sale
        sh(0, B - g, None, .1, 2.0, (1.30, .5, .56), (1.45, .5, .56), [
            El(cinta("el regalo perfecto", 100), 540, Y0, -1, depth=0),
            El(BLA("NO EXIS...", 330, sy=1.0), 540, Y1, p(0, "no") - .1, **top)]),
        sh(B - g, p(1, "letras") - .15, "sorpresa", 2.2, 3.6, (1.30, .45, .42), (1.45, .4, .44), [
            El(BIG("¡ESPÉRATE!", 330, gold=True, sy=1.0), 540, 380, B, **top)], fs=.62, dy=300, dx=-230),
        sh(p(1, "letras") - .15, C - g, "piensa", 3.6, 4.3, (1.7, .45, .42), (1.9, .42, .42), [
            El(cinta("mira bien", 92), 540, Y0, p(1, "letras") - .15, **chica),
            El(BLA("LAS LETRAS", 310, sy=1.0), 540, Y1, p(1, "letras"), **top)]),
        sh(C - g, p(2, "dibujo") - .15, "piensa", 3.5, 5.0, (1.9, .42, .42), (2.1, .45, .40), [
            El(cinta("si las mueves", 92), 540, Y0, p(2, "mueves") - .1, **chica)]),
        sh(p(2, "dibujo") - .15, D - g, "sorpresa", 5.0, 6.6, (2.2, .5, .38), (2.7, .55, .34), [
            El(cinta("sale un", 92), 540, Y0, p(2, "dibujo") - .15, **chica),
            El(BIG("DIBUJO ESCONDIDO", 270, gold=True, sy=1.25), 540, Y1, p(2, "dibujo"), **top)]),
        sh(D - g, E - g, "guino", 7.6, 10.6, (1.5, .5, .40), (2.1, .48, .38), [
            El(BLA("¿Y EL CUELLO?", 290, sy=1.1), 540, 380, D, t1=p(3, "tejido") - .25, **top),
            El(cinta("trae un dibujo", 92), 540, Y0, p(3, "tejido") - .2, **chica),
            El(BIG("TEJIDO", 340, gold=True, sy=1.0), 540, Y1, p(3, "tejido") - .1, **top)]),
        sh(E - g, G - g, "piensa", 23.4, 25.0, (1.35, .5, .60), (1.75, .42, .62), [
            El(BLA("¿Y ESTOS AGUJERITOS?", 280, sy=1.4), 540, 380, E, t1=p(4, "aire") - .35, **top),
            El(cinta("para que entre", 92), 540, Y0, p(4, "aire") - .3, **chica),
            El(BIG("EL AIRE", 340, gold=True, sy=1.0), 540, Y1, p(4, "aire") - .1, **top)]),
        sh(G - g, p(5, "nombre") - .25, "sorpresa", 18.0, 19.2, (1.30, .45, .60), (1.4, .42, .60), [
            El(BLA("¿Y LO MEJOR?", 300, sy=1.1), 540, 380, G, **top)]),
        sh(p(5, "nombre") - .25, I - g, "guino", 19.2, 21.6, (1.4, .42, .60), (1.30, .5, .60), [
            El(cinta("atrás le ponemos", 92), 540, Y0, p(5, "nombre") - .25, **chica),
            El(BIG("SU NOMBRE", 330, gold=True, sy=1.0), 540, Y1, p(5, "nombre") - .1, **top),
            El(tarjeta("espalda"), 730, 1010, p(5, "nombre") - .1, rot=3, rot0=14, **lado),
            El(badge("SIN COSTO", 440, 120, 78), XB, 1430, p(5, "costo"), **lado)]),
        sh(I - g, J - g, "guino", 12.0, 14.3, (1.30, .55, .52), (1.45, .55, .50), [
            El(cinta("mándale este video a", 92), 540, Y0, I, **chica),
            El(BLA("QUIEN TE LA DEBE", 270, sy=1.15), 540, Y1, p(6, "video") + .3, **top),
            El(fit(BIG("REGALAR", 270, gold=True, sy=1.1), 560), 755, YB - 40, p(6, "regalar") - .1, **lado)]),
        sh(J - g, fin, "saluda", 27.6, 30.1, (1.30, .5, .52), (1.38, .5, .50), [
            El(cinta("la del video es Player", 84), 540, Y0, J, **chica),
            El(BIG("LINK EN MI PERFIL", 270, gold=True, sy=1.25), 540, Y1, p(7, "link"), **top),
            El(tarjeta("frente"), 740, 1010, J + .1, rot=-3, rot0=-14, **lado),
            El(badge("3X2 HASTA EL 25 DE ENERO", 600, 104, 50), XB - 5, YB, p(7, "perfil"), **lado)]),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]]
    cues += [(t, "hit") for t in (B, p(2, "dibujo"), p(3, "tejido"), p(4, "aire"), p(5, "nombre"), p(7, "link"))]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.4, .95)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 8)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(S + "hoja_f.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        K.make(escenas, HERE + "out/madrid/regalo-madrid-frenzy.mp4")
