"""Datos de jerseys #5 con Frenzy: el portero que salvó la final América-Cruz Azul (Clausura 2013).

Fondo: fotos de la ficha de la tienda (s4 parche de la final, s5 espalda Chucho) con cámara, tienda de Frenzy y un
marcador global dibujado aquí (sin escudos de los clubes). Datos y fuentes: datos.py, EPIS["america1213"].
Uso: python3 america.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, word, badge, cutout, FPS, HERE
from messi import BIG
from madrid import cinta
import frenzy as fz
import kobe

S = kobe.S = os.environ.get("AMERICA", "/tmp/claude-0/s/663685939626/scratchpad/am/")
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "america1213/"
# inicio de cada frase y segundos de las palabras clave dentro de ella (Whisper)
ST = (0.0, 2.9, 5.7, 8.7, 12.05, 15.2, 17.6, 19.95)
P = [dict(salvando=.60, final=1.06, cabeza=1.30, si=2.06), dict(america=.32, contra=.88, dos=1.84),
     dict(dos=.90, jugador=1.44), dict(no=.86, al=1.46, metio=2.02, primero=2.68),
     dict(subio=.62, portero=1.28, remato=1.84, cabeza=2.42), dict(america=.78, penales=1.42), dict(parche=.76)]
FIN = 23.4
OUT = "out/datos/america-final-2013-frenzy.mp4"


def foto(n, t0, t1, k0, k1, luz=0.88):
    f = kobe.foto(n, t0, t1, k0, k1)
    return lambda t: f(t) * luz


def marcador(am, minuto, gol=False):
    """Marcador global: Cruz Azul 2, América am."""
    w, h = 960, 400
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w - 5, h - 5], 40, fill=(14, 10, 13, 242), outline=(214, 30, 40, 255), width=6)
    d.rounded_rectangle([w / 2 - 210, 18, w / 2 + 210, 86], 24, fill=(214, 30, 40, 255))
    d.text((w / 2, 52), minuto, font=F("Anton.ttf", 48), fill="white", anchor="mm")
    for y, eq, n, c in ((160, "CRUZ AZUL", 2, (235, 235, 240)), (305, "AMÉRICA", am, (255, 214, 40))):
        if eq == "AMÉRICA" and gol:
            d.rounded_rectangle([24, y - 66, w - 24, y + 66], 26, fill=(110, 84, 0, 255))
        d.text((60, y), eq, font=F("Anton.ttf", 100), fill=c, anchor="lm")
        d.text((w - 110, y), str(n), font=F("Anton.ttf", 128), fill=c, anchor="mm")
    return np.array(im)


def escenas():
    env = np.zeros(int(FIN * FPS) + 2, np.float32)
    wavs = [V + f"l{i}.wav" for i in range(8)]
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I, J = ST

    def p(i, k):
        return ST[i] + P[i][k]
    L, R, U, Dn = (-600, 0), (600, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.3, dur=0.24, depth=0)
    low = dict(frm=Dn, s0=1.3, depth=0)
    atras = dict(layer="back", depth=.85, dur=.24, s0=.7, frm=(0, 260))
    mini = dict(fs=0.74, dy=305, cam=[(0, 1, 540, 960)])
    fr, es = cutout("ame1213_frente.png", 860), cutout("ame1213_espalda.png", 860)
    parche, chucho = (585, 285), (541, 470)

    def cam(a, b, z=1.3):
        return [(a, z, 555, 830), (a + .35, 1.0, 540, 950), (b, 1.03, 540, 950)]

    def sh(t0, t1, pose, n, k0, k1, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, bg=foto(n, t0, t1, k0, k1), els=els, **{**mini, **kw})

    shots = [
        dict(t0=A, t1=p(0, "salvando"), pose="sorpresa", dy=100, cam=cam(A, p(0, "salvando"), 1.4), els=[
            El(word("¿un", 130), 540, 120, 0.0, frm=U, depth=0),
            El(BIG("PORTERO", 358, gold=True, sy=1.3), 540, 400, .10, **atras),
            El(badge("DATOS DE JERSEYS #5", 560, 104, 58), 540, 1690, 0.04, frm=Dn, depth=0)]),
        dict(t0=p(0, "salvando"), t1=p(0, "cabeza"), pose="sorpresa", dy=100, cam=cam(p(0, "salvando"), p(0, "cabeza")), els=[
            El(word("salvando una", 120), 540, 95, p(0, "salvando"), frm=L, depth=0),
            El(BIG("FINAL", 440, sy=1.05), 540, 420, p(0, "final"), **atras)]),
        dict(t0=p(0, "cabeza"), t1=B, pose="sorpresa", dy=100,
             cam=[(p(0, "cabeza"), 1.0, 540, 960), (p(0, "cabeza") + .5, 1.25, 540, 1080), (B, 1.32, 540, 1080)], els=[
            El(cinta("con la", 90), 540, 85, p(0, "cabeza"), frm=U, depth=0),
            El(BIG("CABEZA?", 330, gold=True, sy=1.1), 540, 330, p(0, "cabeza") + .06, **top),
            El(BIG("¡SÍ PASÓ!", 300, sy=1.1), 540, 1640, p(0, "si"), **low)]),
        dict(t0=B, t1=p(1, "america"), pose="piensa", cam=[(B, 1.1, 555, 840), (p(1, "america"), 1.2, 555, 820)], els=[
            El(BIG("¿DÓNDE?", 330, sy=1.1), 540, 1640, B, **low)]),
        sh(p(1, "america"), C, "piensa", 4, (1.7, 700, 420), (2.7, *parche), [
            El(BIG("AMÉRICA", 250, gold=True, sy=1.0), 540, 215, p(1, "america"), **top),
            El(cinta("contra Cruz Azul", 92), 540, 1535, p(1, "contra"), frm=L, depth=0),
            El(BIG("EN 2013", 290, sy=.95), 540, 1715, p(1, "dos"), **low)]),
        dict(t0=C, t1=p(2, "jugador"), pose="sorpresa", dy=150, cam=[(C, 1.0, 540, 960)], els=[
            El(marcador(0, "GLOBAL"), 540, 290, C, frm=(0, -500), dur=.26, depth=0),
            El(word("América perdía", 120), 540, 1470, C + .1, frm=L, depth=0),
            El(BIG("2 A 0", 330, sy=.95), 540, 1710, p(2, "dos"), **low)]),
        dict(t0=p(2, "jugador"), t1=D, pose="sorpresa", dy=100, cam=cam(p(2, "jugador"), D), els=[
            El(word("y con", 130), 250, 130, p(2, "jugador"), frm=U, depth=0),
            El(BIG("UNO MENOS", 285, sy=1.35), 540, 420, p(2, "jugador") + .1, **atras),
            El(cinta("expulsado al minuto 14", 80), 540, 1660, p(2, "jugador") + .3, frm=R, depth=0)]),
        dict(t0=D, t1=p(3, "al"), pose="piensa", cam=[(D, 1.05, 555, 850), (p(3, "al"), 1.2, 555, 830)], els=[
            El(word("¿y se rindió?", 140), 540, 1500, D, frm=L, depth=0),
            El(BIG("¡NO!", 330, sy=.95), 540, 1720, p(3, "no"), **low)]),
        dict(t0=p(3, "al"), t1=E, pose="guino", dy=150, cam=[(p(3, "al"), 1.0, 540, 960)], els=[
            El(marcador(0, "MINUTO 89"), 540, 290, p(3, "al"), p(3, "primero"), frm=(0, -500), dur=.24, depth=0),
            El(marcador(1, "MINUTO 89", True), 540, 290, p(3, "primero") - .03, s0=1.18, dur=.2, depth=0),
            El(word("metió el", 130), 540, 1470, p(3, "metio"), frm=L, depth=0),
            El(BIG("PRIMERO", 320, gold=True, sy=.95), 540, 1710, p(3, "primero"), **low)]),
        dict(t0=E, t1=p(4, "subio"), pose="piensa", cam=[(E, 1.05, 555, 850), (p(4, "subio"), 1.2, 555, 830)], els=[
            El(BIG("¿Y EL EMPATE?", 250, sy=1.1), 540, 1640, E, **low)]),
        dict(t0=p(4, "subio"), t1=p(4, "remato"), pose="sorpresa", dy=100,
             cam=cam(p(4, "subio"), p(4, "remato"), 1.4), els=[
            El(word("subió el", 120), 540, 95, p(4, "subio"), frm=U, depth=0),
            El(BIG("PORTERO", 358, gold=True, sy=1.3), 540, 410, p(4, "portero"), **atras)]),
        dict(t0=p(4, "remato"), t1=G, pose="sorpresa", dy=150, cam=[(p(4, "remato"), 1.0, 540, 960)], els=[
            El(marcador(1, "MINUTO 93"), 540, 290, p(4, "remato"), p(4, "cabeza"), dur=.08, depth=0),
            El(marcador(2, "MINUTO 93", True), 540, 290, p(4, "cabeza") - .03, s0=1.18, dur=.2, depth=0),
            El(word("la remató", 130), 540, 1470, p(4, "remato"), frm=L, depth=0),
            El(BIG("DE CABEZA", 300, sy=.95), 540, 1710, p(4, "cabeza"), **low)]),
        dict(t0=G, t1=p(5, "america"), pose="piensa", cam=[(G, 1.05, 555, 850), (p(5, "america"), 1.2, 555, 830)], els=[
            El(BIG("¿QUIÉN GANÓ?", 260, sy=1.1), 540, 1640, G, **low)]),
        dict(t0=p(5, "america"), t1=I, pose="saluda", fs=1.16, dy=185, cam=cam(p(5, "america"), I, 1.4), els=[
            El(BIG("AMÉRICA", 355, gold=True, sy=1.35), 540, 350, p(5, "america"), **atras),
            El(BIG("4-2 EN PENALES", 235, sy=1.05), 540, 1660, p(5, "penales") - .1, **low)]),
        sh(I, p(6, "parche"), "guino", 5, (1.5, 700, 430), (1.75, *chucho), [
            El(cinta("y esta jersey", 100), 540, 1640, I, frm=L, depth=0)]),
        sh(p(6, "parche"), J, "guino", 4, (1.9, *parche), (3.5, *parche), [
            El(cinta("trae el", 92), 540, 1500, p(6, "parche"), frm=L, depth=0),
            El(BIG("PARCHE DE LA FINAL", 190, gold=True, sy=1.05), 540, 1680, p(6, "parche") + .06, **low)]),
        dict(t0=J, t1=J + .82, pose="sorpresa", blur=.8, bt=J - .3, cam=[(J, 1.2, 540, 960), (J + .5, 1.0, 540, 960)], els=[
            El(BIG("¿LA QUIERES?", 235), 540, 330, J, **top),
            El(fr, 400, 960, J + .05, frm=(-900, 300), rot0=-30, rot=-6, dur=.3, float_=8, s0=.8),
            El(es, 725, 1430, J + .18, frm=(900, 300), rot0=30, rot=6, dur=.3, float_=8, s0=.8)]),
        dict(t0=J + .82, t1=FIN, pose="saluda", fs=1.16, dy=185,
             cam=[(J + .82, 1.35, 555, 850), (J + 1.3, 1.0, 540, 950), (FIN, 1.03, 540, 950)], els=[
            El(word("el link está en mi", 104), 540, 170, J + .84, frm=U),
            El(BIG("PERFIL", 380, sy=1.15), 540, 420, J + 1.54, **atras),
            El(BIG("PIDE LA TUYA", 215, gold=True, sy=1.25), 540, 1440, J + 1.2, frm=L, depth=1.1),
            El(badge("3X2 HASTA EL 25 DE ENERO", 760, 110, 56), 540, 1640, J + 1.8, frm=Dn)]),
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
        os.makedirs(HERE + "out/datos", exist_ok=True)
        K.make(escenas, HERE + OUT, mus=lambda *a: K.music(*a) * 0.6)
