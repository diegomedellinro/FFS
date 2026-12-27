"""Reel de Frenzy (versión Madrid): "Cristiano no siempre fue el 7 del Madrid" (27 dic 2026).

Dato histórico + intriga (cada frase abre una duda). Datos comprobados: en 2009/10 usó el 9 porque el 7 era de Raúl y pasó al 7 en
2010/11 (goal.com, SI); 33 goles esa temporada en todas las competencias (Wikipedia, Sportskeeda); 451 goles en total según
realmadrid.com. Jerseys de la tienda, $800: Retro Madrid 09/10 "Ronaldo 9", 14/15 y 17/18 "Ronaldo 7" (cr9_recortes.py).
La jersey de Raúl es un dibujo: no la vendemos. Uso: python3 cr9.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, badge, cutout, FPS, HERE
from messi import fit
from madrid import cinta
from pauta3x2 import fondo, BLA
import tipos
from tipos import dur
import frenzy as fz

V = tipos.V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "cr9/"
P = [dict(no=.62, siete=1.36), dict(anio=.63, nueve=2.0), dict(porque=.8, raul=2.02), dict(mal=.48, goles=1.6), dict(fue=1.1, siete=1.64, cris=2.2),
     dict(total=1.02, n=1.8), dict(nueve=.7, anio=2.2), dict(comenta=1.43, siete=1.75, nueve=2.13)]
ROJO, ORO = (226, 26, 40), (255, 208, 60)


def BIG(*a, **k):
    return fit(K.BIG(*a, **k), 960)


def raul(w=640):
    """Espalda blanca dibujada, con RAÚL 7 (ilustración propia, sin escudos)."""
    im = Image.new("RGBA", (1300, 1300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = [(470, 90), (830, 90), (1040, 170), (1250, 500), (1060, 620), (980, 480), (980, 1210), (320, 1210), (320, 480), (240, 620), (50, 500), (260, 170)]
    d.polygon(p, fill=(244, 244, 247))
    d.line(p + p[:2], fill=(20, 20, 26), width=14, joint="curve")
    d.arc([470, 20, 830, 180], 0, 180, fill=(20, 20, 26), width=26)
    for a, b in (((70, 485), (250, 598)), ((1230, 485), (1050, 598))):
        d.line([a, b], fill=(90, 60, 160), width=20)
    d.text((650, 300), "RAÚL", font=F("Anton.ttf", 170), fill=(30, 28, 60), anchor="mm")
    d.text((650, 750), "7", font=F("Anton.ttf", 640), fill=(30, 28, 60), anchor="mm")
    return np.array(im.resize((w, w), Image.LANCZOS))


def tacha(w=560):
    im = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for a, b in (((60, 60), (w - 60, w - 60)), ((w - 60, 60), (60, w - 60))):
        d.line([a, b], fill=(255, 255, 255), width=74)
    for a, b in (((60, 60), (w - 60, w - 60)), ((w - 60, 60), (60, w - 60))):
        d.line([a, b], fill=ROJO, width=50)
    return np.array(im)


def contador(n, t, d=.9, size=560):
    """Números que suben hasta n: una lista de El que se van relevando."""
    ps = [int(round(n * K.ease((i + 1) / 12))) for i in range(12)]
    out = [El(BIG(str(v), size, gold=True, sy=1.0), 540, 470, t + i * d / 12, t1=t + (i + 1) * d / 12, dur=.001, depth=0) for i, v in enumerate(ps[:-1])]
    for e in out:
        e.corte = True                       # se relevan de golpe, sin desvanecerse
    return out + [El(BIG(str(n), size, gold=True, sy=1.0), 540, 470, t + 11 * d / 12, s0=1.18, dur=.12, depth=0)]


def escenas():
    wavs = [V + f"l{i}.wav" for i in range(8)]
    gap = (.5, .6, .75, .7, .65, .75, .6)
    ST = [.12]
    for i, g in enumerate(gap):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[7] + dur(7) + 2.0
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I, J = ST

    def p(i, k):
        return ST[i] + P[i][k]
    L, R, U, Dn = (-800, 0), (800, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    low = dict(frm=Dn, s0=1.15, dur=.35, depth=0)
    chica = dict(frm=U, dur=.35, depth=0)
    atras = dict(layer="back", depth=.85, dur=.3, s0=.7, frm=(0, 260))
    chico = dict(ver="madrid", bg=fondo, fs=.72, dy=370, cam=[(0, 1, 540, 960)])
    tienda = dict(ver="madrid", dy=140)
    n9, k14, k17, az = (lambda w: cutout("cr9_0910.png", w)), (lambda w: cutout("cr7_1415.png", w)), (lambda w: cutout("cr7_1718.png", w)), (lambda w: cutout("cr7_1718azul.png", w))
    g = .1
    shots = [
        dict(t0=0, t1=B - g, pose="sorpresa", **tienda, cam=[(0, 1.0, 540, 960), (B, 1.1, 540, 940)], els=[
            El(cinta("Cristiano no siempre fue", 82), 540, 110, -1, depth=0),
            El(BIG("7", 700, gold=True, sy=1.0), 540, 530, -1, layer="back", depth=.85),
            El(tacha(), 540, 530, p(0, "siete") + .1, s0=1.8, dur=.25, layer="back", depth=.85),
            El(BLA("DEL MADRID", 260, sy=1.0), 540, 1640, p(0, "siete") + .25, **low)]),
        dict(t0=B - g, t1=p(1, "nueve") - .15, pose="piensa", **chico, els=[
            El(BLA("¿QUÉ?", 330, sy=1.0), 540, 270, B, t1=p(1, "anio") + .08, **top),
            El(cinta("en su primer año", 100), 540, 330, p(1, "anio") + .05, **chica),
            El(BLA("2009/10", 380, sy=1.0), 540, 610, p(1, "anio") + .2, **top)]),
        dict(t0=p(1, "nueve") - .15, t1=C - g, pose="sorpresa", **{**chico, "fs": .60, "dy": 440}, els=[
            El(cinta("usó el número", 92), 540, 110, p(1, "nueve") - .1, **chica),
            El(n9(1000), 540, 690, p(1, "nueve"), frm=(0, 900), rot0=-25, rot=-2, s0=.7, dur=.45, float_=6, depth=0),
            El(BIG("¡EL 9!", 300, gold=True, sy=.9), 540, 1720, p(1, "nueve") + .3, **low)]),
        dict(t0=C - g, t1=p(2, "porque") - .05, pose="piensa", **tienda, cam=[(C, 1.05, 540, 940), (C + 1, 1.18, 540, 900)], els=[
            El(BLA("¿POR QUÉ?", 330, sy=1.0), 540, 330, C, **top)]),
        dict(t0=p(2, "porque") - .05, t1=D - g, pose="guino", **chico, els=[
            El(cinta("el 7 ya tenía dueño", 100), 540, 130, p(2, "porque"), **chica),
            El(raul(760), 540, 720, p(2, "porque") + .1, frm=R, rot0=20, rot=2, dur=.4, float_=6, depth=0),
            El(BIG("RAÚL", 330, gold=True, sy=.9), 540, 1700, p(2, "raul") - .08, **low)]),
        dict(t0=D - g, t1=p(3, "goles") - .1, pose="piensa", **chico, els=[
            El(BLA("¿LE FUE MAL", 270, sy=1.0), 540, 190, D, **top),
            El(BLA("CON EL 9?", 270, sy=1.0), 540, 430, D + .35, **top),
            El(n9(560), 540, 860, D + .1, frm=L, rot0=20, rot=5, dur=.4, float_=6, depth=0)]),
        dict(t0=p(3, "goles") - .1, t1=E - g, pose="sorpresa", **chico, els=[
            El(cinta("metió", 100), 540, 130, p(3, "goles") - .1, **chica),
            *contador(33, p(3, "goles")),
            El(BLA("GOLES", 280, sy=.95), 540, 870, p(3, "goles") + .6, **top),
            El(badge("SOLO EN 2009/10", 560, 112, 74), 540, 1770, p(3, "goles") + .9, frm=Dn, dur=.35, depth=0)]),
        dict(t0=E - g, t1=p(4, "siete") - .15, pose="piensa", **chico, els=[
            El(cinta("al año siguiente", 92), 540, 110, E, **chica),
            El(BLA("RAÚL SE FUE", 270, sy=1.0), 540, 300, p(4, "fue") - .3, **top),
            El(raul(620), 540, 770, E + .05, t1=p(4, "fue") + .1, frm=L, dur=.4, float_=6, depth=0),
            El(raul(620), 540, 770, p(4, "fue") - .02, frm=(0, 0), dur=.05, spin=26, depth=0)]),
        dict(t0=p(4, "siete") - .15, t1=G - g, pose="sorpresa", **{**chico, "fs": .60, "dy": 440}, els=[
            El(BLA("¿Y EL 7?", 330, sy=1.0), 540, 420, p(4, "siete") - .1, t1=p(4, "cris"), **top),
            El(k14(860), 540, 640, p(4, "cris") - .1, frm=(0, 900), rot0=25, rot=2, s0=.7, dur=.45, float_=6, depth=0),
            El(BIG("¡PARA CRISTIANO!", 270, gold=True, sy=1.1), 540, 1720, p(4, "cris"), **low)]),
        dict(t0=G - g, t1=p(5, "n") - .1, pose="piensa", **tienda, cam=[(G, 1.0, 540, 960), (G + 1.6, 1.14, 540, 920)], els=[
            El(BLA("¿CUÁNTOS METIÓ", 270, sy=1.1), 540, 220, G, **top),
            El(BIG("EN TOTAL?", 290, gold=True, sy=1.0), 540, 480, p(5, "total") - .1, **top)]),
        dict(t0=p(5, "n") - .1, t1=I - g, pose="sorpresa", **{**chico, "fs": .66, "dy": 400}, els=[
            *contador(451, p(5, "n"), 1.1, 520),
            El(cinta("con el Real Madrid", 92), 540, 130, p(5, "n") + .1, **chica),
            El(BLA("GOLES", 260, sy=.95), 540, 850, p(5, "n") + .9, **top),
            El(k17(400), 170, 1240, p(5, "n") + .3, frm=L, rot0=25, rot=9, dur=.4, float_=6, depth=0),
            El(az(380), 915, 1240, p(5, "n") + .5, frm=R, rot0=-25, rot=-9, dur=.4, float_=6, depth=0),
            El(badge("DATO: REALMADRID.COM", 560, 96, 58), 540, 1790, p(5, "n") + 1.0, frm=Dn, dur=.35, depth=0)]),
        dict(t0=I - g, t1=J - g, pose="guino", **{**chico, "fs": .60, "dy": 440}, els=[
            El(cinta("la del 9: solo la usó", 92), 540, 110, I, **chica),
            El(n9(980), 540, 720, I - .05, frm=(0, 900), rot0=20, rot=2, s0=.7, dur=.45, float_=8, depth=0),
            El(BIG("UN AÑO", 300, gold=True, sy=.95), 540, 1720, p(6, "anio"), **low)]),
        dict(t0=J - g, t1=fin, pose="saluda", **{**chico, "fs": .68, "dy": 400}, els=[
            El(BLA("¿CON CUÁL TE QUEDAS?", 260, sy=1.35), 540, 240, J, t1=p(7, "comenta") - .1, **top),
            El(BIG("COMENTA: 7 O 9", 260, gold=True, sy=1.2), 540, 240, p(7, "comenta"), **top),
            El(k17(500), 280, 740, J + .1, frm=L, rot0=25, rot=5, dur=.4, float_=6, depth=0),
            El(n9(520), 785, 730, J + .25, frm=R, rot0=-25, rot=-5, dur=.4, float_=6, depth=0),
            El(BLA("7", 330, sy=1.0), 130, 1330, p(7, "siete") - .05, **low),
            El(BIG("9", 330, gold=True, sy=1.0), 950, 1330, p(7, "nueve") - .05, **low),
            El(badge("footballfrenzyshop.store", 720, 104, 62), 540, 1660, p(7, "nueve") + .4, frm=Dn, dur=.35, depth=0),
            El(badge("3X2 HASTA EL 25 DE ENERO", 720, 104, 58), 540, 1790, p(7, "nueve") + .6, frm=Dn, dur=.35, depth=0)]),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]]
    cues += [(t, "hit") for t in (p(0, "siete"), p(1, "nueve") + .3, p(2, "raul"), p(3, "goles") + .85, p(4, "cris"), p(5, "n") + 1.05, p(6, "anio"))]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.35, .93)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 9)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 9]) for i in range(0, len(ims), 9)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/cr9", exist_ok=True)
        K.make(escenas, HERE + "out/cr9/cristiano-el-9.mp4")
