"""Reel de Frenzy (versión Barcelona): la jersey concepto rosa del Barcelona 25/26, sobre un video que mandó el dueño (26 dic 2026).

El video va de fondo sin su audio y el original no se sube al repo. Las tarjetas son fotos de la tienda ("Jersey FC Barcelona
Edición Concepto 25/26"). Guion de intriga: "esta jersey no la vas a ver en la cancha" -> ¿por qué? -> detalles -> ¿te la pondrías?
Antes: ffmpeg -i video.mov -an -vf fps=30 -q:v 2 $ROSA/fr/%04d.jpg ; $ROSA/{manga,escudo}.png = fotos de la tienda.
Uso: python3 rosa.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import kinetic as K
from kinetic import El, badge, FPS, HERE
import messi
from messi import fit
from madrid import cinta
from pauta3x2 import BLA                  # letra blanca: el rojo se pierde sobre el rosa
from tipos import dur
import tipos
import frenzy as fz

S = messi.S = os.environ.get("ROSA", "/tmp/claude-0/s/663685939626/scratchpad/rosa/")
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "rosa/"
tipos.V = V                                # dur() lee de aquí
VOZ = ["¡Esta jersey no la vas a ver en la cancha!", "¿Por qué? Porque es un concepto del Barcelona.",
       "Mira las mangas: el rosa se va haciendo blanco.", "¿Y estas líneas? Se cruzan, y parecen una red.",
       "¿Y el escudo? ¡También se pintó de rosa!", "Y atrás, le ponemos tu nombre y tu número, sin costo.",
       "¿Tú te la pondrías? Comenta, sí o no.", "Ya está en la tienda. El link está en mi perfil."]
P = [dict(no=.6, cancha=1.6), dict(porque=.9, concepto=1.4), dict(rosa=1.2, blanco=2.2), dict(cruzan=1.2, red=2.2),
     dict(tambien=1.0, rosa=1.8), dict(nombre=1.2, costo=2.8), dict(comenta=1.2, si=1.8), dict(link=1.4, perfil=2.3)]
W, H, N = K.W, K.H, 590
y_ = np.linspace(0, 1, H)
SH = (1 - .55 * np.clip(1 - y_ / .26, 0, 1) ** .8 - .72 * np.clip((y_ - .60) / .30, 0, 1))[:, None, None]


def BIG(*a, **k):
    return fit(K.BIG(*a, **k), 960)


def toma(t0, t1, a, b, k0, k1):
    """Segundos a..b del video estirados a [t0, t1]; k = (zoom, x, y), con (x, y) de 0 a 1 llevado a y=760 (arriba de Frenzy)."""
    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0)))
        q = min(N - 2.0, (a + (b - a) * u) * 30)
        i = int(q)
        im = cv2.imread(f"{S}fr/{i + 1:04d}.jpg").astype(np.float32)
        if q - i > .1:
            im = im * (1 - q + i) + cv2.imread(f"{S}fr/{i + 2:04d}.jpg") * (q - i)
        z, x, y = (p + (r - p) * K.ease(u) for p, r in zip(k0, k1))
        tx, ty = min(0, max(W - W * z, W / 2 - x * W * z)), min(0, max(H - H * z, 760 - y * H * z))
        im = cv2.warpAffine(im, np.float32([[z, 0, tx], [0, z, ty]]), (W, H), flags=cv2.INTER_CUBIC)
        return np.clip(im[..., ::-1], 0, 255) * SH
    return f


def escenas():
    wavs = [V + f"l{i}.wav" for i in range(8)]
    gap = (.45, .5, .5, .5, .5, .5, .55)
    ST = [.1]
    for i, g in enumerate(gap):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[7] + dur(7) + 1.4
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I, J = ST

    def p(i, k):
        return ST[i] + P[i][k]
    U, Dn = (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    low = dict(frm=Dn, s0=1.15, dur=.35, depth=0)
    chica = dict(frm=U, dur=.35, depth=0)
    card = dict(s0=.5, rot0=-20, rot=-3, dur=.4, float_=5, depth=0, frm=(-700, 0))
    lat = dict(fs=.66, dy=355, dx=235)
    c = {k: messi.tarjeta(k + ".png", (0, 0, 800, 800), 450) for k in ("manga", "escudo")}

    def sh(t0, t1, pose, a, b, k0, k1, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, ver="barcelona", cam=[(0, 1, 540, 960)], bg=toma(t0, t1, a, b, k0, k1), els=els,
                    **{**dict(fs=.70, dy=330), **kw})
    g = .12
    shots = [
        sh(0, B - g, "sorpresa", 5.45, 7.35, (1.25, .52, .26), (1.5, .52, .30), [
            El(cinta("esta jersey", 96), 540, 130, -1, depth=0),
            El(BLA("NO LA VERÁS", 260, sy=1.15), 540, 330, p(0, "no") - .1, **top),
            El(BIG("EN LA CANCHA", 260, gold=True, sy=1.0), 540, 1720, p(0, "cancha") - .1, **low)]),
        sh(B - g, p(1, "concepto") - .1, "piensa", 1.3, 2.4, (1.0, .5, .42), (1.15, .5, .42), [
            El(BLA("¿POR QUÉ?", 330, sy=1.0), 540, 250, B, **top)]),
        sh(p(1, "concepto") - .1, C - g, "guino", 2.4, 4.2, (1.15, .5, .42), (1.35, .5, .42), [
            El(cinta("porque es un", 88), 540, 120, p(1, "concepto") - .1, **chica),
            El(BIG("CONCEPTO", 340, gold=True, sy=1.0), 540, 320, p(1, "concepto"), **top),
            El(badge("BARCELONA 25/26", 560, 104, 62), 540, 1770, p(1, "concepto") + .5, frm=Dn, dur=.35, depth=0)]),
        sh(C - g, D - g, "sorpresa", 12.35, 14.1, (1.3, .55, .26), (2.0, .80, .27), [
            El(cinta("mira las", 88), 540, 110, C, t1=p(2, "blanco") - .12, **chica),
            El(cinta("van de", 88), 540, 110, p(2, "blanco") - .1, **chica),
            El(BLA("MANGAS", 330, sy=1.0), 540, 300, C + .15, t1=p(2, "blanco") - .12, **top),
            El(BIG("ROSA A BLANCO", 270, gold=True, sy=1.15), 540, 300, p(2, "blanco") - .1, **top),
            El(c["manga"], 280, 1390, p(2, "rosa") - .1, **card)], **lat),
        sh(D - g, p(3, "cruzan") - .1, "piensa", 16.5, 17.2, (1.15, .45, .50), (1.5, .40, .58), [
            El(BLA("¿Y ESTAS LÍNEAS?", 270, sy=1.2), 540, 250, D, **top)]),
        sh(p(3, "cruzan") - .1, E - g, "piensa", 17.2, 18.1, (1.7, .42, .66), (2.1, .45, .72), [
            El(cinta("se cruzan y parecen", 88), 540, 120, p(3, "cruzan"), **chica),
            El(BIG("UNA RED", 340, gold=True, sy=1.0), 540, 320, p(3, "red") - .1, **top)]),
        sh(E - g, G - g, "sorpresa", 0.05, .75, (1.45, .5, .74), (1.75, .5, .76), [
            El(BLA("¿Y EL ESCUDO?", 280, sy=1.15), 540, 250, E, t1=p(4, "tambien") - .1, **top),
            El(BIG("TAMBIÉN ES ROSA", 270, gold=True, sy=1.2), 540, 250, p(4, "tambien"), **top),
            El(c["escudo"], 280, 1390, p(4, "tambien") + .1, **card)], **lat),
        sh(G - g, p(5, "costo") - .1, "guino", 9.75, 10.75, (1.3, .55, .27), (1.45, .55, .29), [
            El(cinta("atrás le ponemos", 88), 540, 120, G, **chica),
            El(BLA("NOMBRE Y NÚMERO", 270, sy=1.2), 540, 310, p(5, "nombre") - .1, **top)]),
        sh(p(5, "costo") - .1, I - g, "guino", 18.3, 19.55, (1.0, .5, .42), (1.12, .5, .42), [
            El(cinta("con los tuyos", 88), 540, 120, p(5, "costo"), **chica),
            El(BIG("SIN COSTO", 330, gold=True, sy=1.0), 540, 315, p(5, "costo"), **top)]),
        sh(I - g, J - g, "piensa", 5.4, 7.4, (1.5, .52, .30), (1.25, .52, .27), [
            El(BLA("¿TE LA PONDRÍAS?", 270, sy=1.2), 540, 250, I, **top),
            El(BIG("SÍ", 300, gold=True, sy=1.0), 170, 1500, p(6, "si") - .1, **low),
            El(BLA("NO", 300, sy=1.0), 910, 1500, p(6, "si") + .2, **low),
            El(badge("COMENTA", 380, 110, 70), 540, 1780, p(6, "comenta"), frm=Dn, dur=.35, depth=0)]),
        sh(J - g, fin, "saluda", 1.6, 5.1, (1.0, .5, .42), (1.2, .5, .42), [
            El(cinta("ya está en la tienda", 88), 540, 120, J, **chica),
            El(BIG("LINK EN MI PERFIL", 260, gold=True, sy=1.25), 540, 310, p(7, "link"), **top),
            El(badge("footballfrenzyshop.store", 720, 104, 62), 540, 1650, p(7, "perfil"), frm=Dn, dur=.35, depth=0),
            El(badge("3X2 HASTA EL 25 DE ENERO", 720, 104, 58), 540, 1785, p(7, "perfil") + .25, frm=Dn, dur=.35, depth=0)]),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]]
    cues += [(t, "hit") for t in (p(0, "cancha"), p(1, "concepto"), p(3, "red"), p(4, "tambien"), p(5, "costo"), p(7, "link"))]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.3, .95)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 8)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(S + "hoja_f.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/barca", exist_ok=True)
        K.make(escenas, HERE + "out/barca/concepto-rosa-frenzy.mp4")
