"""Reel de Frenzy (versión Madrid): los diamantes escondidos en la jersey local 26/27.

Fondo: fotos de la ficha de la tienda con movimiento de cámara (kobe.foto): s1 frente, s2 cuello, s4 escudo, s5 manga
(alargada en espejo por abajo). En s2 y s5 se subió el contraste del verde para que se vea el dibujo. Datos y fuentes: datos.py, EPIS["madrid"].
Uso: python3 madrid.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, word, badge, cutout, FPS, HERE
from messi import BIG
import frenzy as fz
import kobe

S = kobe.S = os.environ.get("MADRID", "/tmp/claude-0/s/663685939626/scratchpad/rm/")
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "madrid/"
ST = (0.0, 2.6, 5.05, 7.6, 9.95, 12.1, 13.65, 16.95)
FIN = 20.5


def foto(*a, luz=0.74):
    """Más oscura que en kobe.py: la tela es blanca y se comería a Frenzy y a las letras."""
    f = kobe.foto(*a)
    return lambda t: f(t) * luz


def cinta(txt, size):
    """Palabra chica blanca sobre cinta negra: sobre la jersey blanca no se leería."""
    w = word(txt, size)
    h0, w0 = w.shape[:2]
    a = Image.new("RGBA", (w0 + 30, h0 + 16), (0, 0, 0, 0))
    ImageDraw.Draw(a).rounded_rectangle([0, 0, w0 + 29, h0 + 15], 30, fill=(12, 10, 12, 225))
    a.alpha_composite(Image.fromarray(w.astype(np.uint8)), (15, 8))
    return np.array(a)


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
    big = dict(ver="madrid")
    mini = dict(ver="madrid", fs=0.74, dy=305, cam=[(0, 1, 540, 960)])
    jer = cutout(JER, 820)
    esc, corona, cuello, manga = (1130, 900), (1133, 570), (385, 760), (1050, 1600)

    def sh(t0, t1, pose, n, k0, k1, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, bg=foto(n, t0, t1, k0, k1, luz=.9 if n in (2, 5) else .74), els=els, **{**mini, **kw})

    shots = [
        dict(t0=A, t1=A + .68, pose="sorpresa", dy=100, cam=[(0, 1.4, 555, 830), (.3, 1.0, 540, 950)], els=[
            El(word("hay", 130), 540, 130, 0.0, frm=U, depth=0),
            El(BIG("DIAMANTES", 330, gold=True, sy=1.35), 540, 400, .10, layer="back", depth=.85, dur=.2, s0=.7, frm=(0, 260))], **big),
        dict(t0=A + .68, t1=B, pose="sorpresa", dy=100, cam=[(A + .68, 1.0, 540, 960), (A + 1.3, 1.28, 540, 1110), (B, 1.34, 540, 1110)], els=[
            El(BIG("ESCONDIDOS", 270, sy=1.2), 540, 270, A + .70, **top),
            El(cinta("en la jersey del", 92), 540, 1500, A + 1.24, frm=L, depth=0),
            El(BIG("MADRID", 300, gold=True, sy=.9), 540, 1700, A + 1.98, **low)], **big),
        dict(t0=B, t1=B + .46, pose="piensa", cam=[(B, 1.1, 555, 840), (B + .46, 1.2, 555, 820)], els=[
            El(BIG("¿DÓNDE?", 330, sy=1.1), 540, 1640, B, **low)], **big),
        sh(B + .46, C, "piensa", 1, (1.0, 1150, 700), (2.2, 1365, 650), [
            El(cinta("espérate, primero", 92), 540, 1535, B + .50, frm=L, depth=0),
            El(BIG("MIRA EL ESCUDO", 230, gold=True, sy=.95), 540, 1715, B + 1.44, **low)]),
        sh(C, C + 1.04, "guino", 4, (.95, *esc), (1.35, 1133, 640), [
            El(word("¿ves", 150), 540, 150, C, frm=U, depth=0),
            El(BIG("LA CORONA?", 260, gold=True, sy=1.1), 540, 1670, C + .26, **low)]),
        sh(C + 1.04, D, "guino", 4, (1.6, *corona), (2.1, *corona), [
            El(BIG("DIAMANTES", 270), 540, 230, C + 1.18, **top),
            El(BIG("Y PERLAS", 280, gold=True, sy=1.1), 540, 1670, C + 1.78, **low)]),
        dict(t0=D, t1=D + .90, pose="sorpresa", dy=60, cam=[(D, 1.25, 540, 900), (D + .9, 1.08, 540, 940)], els=[
            El(word("y de ahí", 150), 540, 150, D, frm=U, depth=0),
            El(BIG("SACARON", 300, sy=1.1), 540, 1640, D + .48, **low)], **big),
        sh(D + .90, E, "sorpresa", 2, (1.5, 1000, 900), (1.6, 520, 760), [
            El(BIG("LOS DIBUJOS", 260), 540, 230, D + .94, **top),
            El(BIG("DE LA TELA", 270, gold=True, sy=1.1), 540, 1670, D + 1.54, **low)]),
        dict(t0=E, t1=E + .80, pose="piensa", cam=[(E, 1.05, 555, 850), (E + .8, 1.2, 555, 830)], els=[
            El(BIG("¿NO LOS VES?", 260, sy=1.15), 540, 1640, E, **low)], **big),
        sh(E + .80, G, "piensa", 2, (1.2, 620, 760), (2.3, *cuello), [
            El(cinta("acércate al", 92), 540, 1535, E + .84, frm=L, depth=0),
            El(BIG("CUELLO VERDE", 240, gold=True, sy=.95), 540, 1715, E + 1.40, **low)]),
        sh(G, I, "saluda", 5, (1.0, 1000, 1200), (1.45, *manga), [
            El(cinta("y también están", 92), 540, 1535, G + .06, frm=L, depth=0),
            El(BIG("EN LAS MANGAS", 235, gold=True, sy=.95), 540, 1715, G + .68, **low)]),
        dict(t0=I, t1=I + 1.20, pose="guino", dy=60, cam=[(I, 1.0, 540, 960), (I + 1.2, 1.12, 540, 930)], els=[
            El(word("por eso su", 140), 540, 150, I, frm=U, depth=0),
            El(BIG("LEMA ES:", 320, sy=1.1), 540, 1640, I + .42, **low)], **big),
        sh(I + 1.20, J, "guino", 1, (1.35, 1150, 800), (1.0, 1150, 700), [
            El(cinta("nuestra", 92), 540, 105, I + 1.24, frm=U, depth=0),
            El(BIG("IDENTIDAD", 250, sy=1.0), 540, 325, I + 1.46, **top),
            El(cinta("es la", 92), 540, 1535, I + 2.14, frm=L, depth=0),
            El(BIG("ELEGANCIA", 300, gold=True, sy=.9), 540, 1720, I + 2.44, **low)]),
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


JER = "rm_home26_v2.png"

if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, _, env = escenas()
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (300, 533), interpolation=cv2.INTER_AREA)
               for t in map(float, sys.argv[-1].split(","))]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(S + "hoja.jpg")
    else:
        os.makedirs(HERE + "out/madrid", exist_ok=True)
        K.make(escenas, HERE + "out/madrid/madrid-diamantes-frenzy.mp4", mus=lambda *a: K.music(*a) * 0.6)
