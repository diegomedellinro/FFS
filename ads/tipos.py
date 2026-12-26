"""Reel "Tipos de aficionados" con Frenzy: cinco tipos, uno por tarjeta, y al final "¿cuál eres tú?".

Formato: humor de aficionado (lo más compartido de virales_investigacion.md) + lista numerada con un número prometido al inicio
(el #4) para que se queden. Solo el formato; textos, dibujos y chistes propios. No se burla de ningún club: la voz no los nombra.
Voz de Frenzy (Chatterbox): frases en VOZ, wavs en $FRENZY_VOZ/tipos/l0..l7. P = segundo de cada palabra clave (Whisper).
Uso: python3 tipos.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, word, badge, cutout, FPS, HERE
from messi import fit
from madrid import cinta
from pauta3x2 import fondo
import frenzy as fz

V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "tipos/"
VOZ = ["Todos tenemos un amigo como el número cuatro.", "Número uno: el que solo aparece en la final.",
       "Número dos: el que le grita a la tele, como si lo oyeran.", "Número tres: el que siempre dice, ¡esa hasta yo la metía!",
       "Número cuatro: el que jura que ya no le va a su equipo.", "¿Y el domingo? ¡Llega con la jersey puesta!",
       "Número cinco: el que tiene más jerseys que calcetines. ¡Ese soy yo!",
       "¿Y tú cuál eres? Comenta tu número, y etiqueta a tu amigo el cuatro."]
P = [dict(amigo=.82, num=1.46), dict(el=1.06, final=1.95), dict(el=1.03, tele=1.75, como=1.98), dict(el=1.02, esa=2.12, metia=2.75),
     dict(el=1.2, jura=1.5, ya=1.88), dict(ya=1.2, jersey=1.74), dict(el=1.18, calc=2.2, ese=2.9),
     dict(comenta=1.3, etiqueta=2.46, cuatro=3.4)]
ROJO, ORO, VERDE, GRIS = (226, 26, 40), (255, 208, 60), (60, 200, 100), (150, 146, 152)
OUT = "out/tipos/tipos-de-aficionados-frenzy.mp4"


def BIG(*a, **k):
    return fit(K.BIG(*a, **k), 960)


def dur(i):
    import wave
    with wave.open(V + f"l{i}.wav") as w:
        return w.getnframes() / w.getframerate()


# ------------------------------------------------------------ tarjetas dibujadas aquí
def lienzo(h, w=940):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w - 5, h - 5], 44, fill=(16, 11, 14, 245), outline=ROJO + (255,), width=6)
    return im, d


def marca(d, x, y, ok):
    c = VERDE if ok else ROJO
    d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=c)
    p = [(x - 19, y + 1), (x - 5, y + 16), (x + 20, y - 14)]
    if ok:
        d.line(p, fill="white", width=11, joint="curve")
    else:
        d.line([(x - 15, y - 15), (x + 15, y + 15)], fill="white", width=11)
        d.line([(x + 15, y - 15), (x - 15, y + 15)], fill="white", width=11)


def asistencia(final):
    im, d = lienzo(500)
    d.text((470, 66), "PARTIDOS QUE VIO", font=F("Anton.ttf", 56), fill=GRIS, anchor="mm")
    for i, (t, ok) in enumerate((("Jornadas 1 a 17", 0), ("Liguilla", 0), ("LA FINAL", 1))):
        y = 172 + i * 118
        if ok and not final:
            continue
        if ok:
            d.rounded_rectangle([26, y - 54, 914, y + 58], 24, fill=(86, 66, 6, 255))
        d.text((62, y), t, font=F("Anton.ttf" if ok else "Poppins-Bold.ttf", 84 if ok else 62), fill=ORO if ok else "white", anchor="lm")
        marca(d, 850, y, ok)
    return np.array(im)


def tele(grito):
    im = Image.new("RGBA", (940, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 920, 550], 30, fill=(20, 20, 24, 255), outline=(92, 92, 100, 255), width=8)
    d.polygon([(330, 550), (610, 550), (670, 625), (270, 625)], fill=(52, 52, 58, 255))
    x0, y0, x1, y1 = 52, 52, 888, 518
    for i in range(8):
        d.rectangle([x0 + i * 104.5, y0, x0 + (i + 1) * 104.5, y1], fill=(34, 128, 58) if i % 2 else (42, 146, 68))
    d.line([(470, y0), (470, y1)], fill=(235, 245, 235), width=6)
    d.ellipse([380, 195, 560, 375], outline=(235, 245, 235), width=6)
    for x, xx in ((x0, x0 + 130), (x1 - 130, x1)):
        d.rectangle([x, 165, xx, 405], outline=(235, 245, 235), width=6)
    for x, y, c in ((230, 300, "w"), (330, 160, "w"), (350, 430, "w"), (610, 210, "r"), (690, 400, "r"), (780, 280, "r"), (520, 330, "w")):
        d.ellipse([x - 21, y - 21, x + 21, y + 21], fill=(250, 250, 250) if c == "w" else ROJO, outline=(20, 20, 20), width=4)
    d.ellipse([548, 346, 572, 370], fill=(255, 230, 90), outline=(20, 20, 20), width=3)
    if grito:
        d.rounded_rectangle([120, 100, 820, 330], 60, fill="white", outline=(20, 20, 20), width=8)
        d.polygon([(420, 322), (530, 322), (500, 420)], fill="white")
        d.line([(420, 326), (500, 420), (530, 326)], fill=(20, 20, 20), width=8, joint="curve")
        d.text((470, 213), "¡PÁSALAAA!", font=F("Anton.ttf", 150), fill=ROJO, anchor="mm")
    return np.array(im)


def porteria():
    im = Image.new("RGBA", (940, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in range(110, 831, 45):
        d.line([(x, 130), (x, 540)], fill=(255, 255, 255, 90), width=3)
    for y in range(130, 541, 45):
        d.line([(110, y), (830, y)], fill=(255, 255, 255, 90), width=3)
    d.line([(100, 548), (100, 120), (840, 120), (840, 548)], fill="white", width=20, joint="curve")
    return np.array(im)


def balon(r=62):
    n = r * 2 + 20
    im = Image.new("RGBA", (n * 3, n * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, R = n * 1.5, r * 3
    d.ellipse([c - R, c - R, c + R, c + R], fill="white", outline=(20, 20, 20), width=12)

    def pent(x, y, q, a0):
        return [(x + q * np.cos(a0 + i * 2 * np.pi / 5), y + q * np.sin(a0 + i * 2 * np.pi / 5)) for i in range(5)]
    d.polygon(pent(c, c, R * .36, -np.pi / 2), fill=(20, 20, 20))
    for i in range(5):
        a = -np.pi / 2 + i * 2 * np.pi / 5
        d.line([(c + R * .36 * np.cos(a), c + R * .36 * np.sin(a)), (c + R * .72 * np.cos(a), c + R * .72 * np.sin(a))], fill=(20, 20, 20), width=11)
        d.polygon(pent(c + R * .84 * np.cos(a), c + R * .84 * np.sin(a), R * .2, a + np.pi), fill=(20, 20, 20))
    return np.array(im.resize((n, n), Image.LANCZOS))


def mensajes(n):
    """Lo que dice en la semana (burbujas propias, no un chat real)."""
    im, d = lienzo(500)
    for i, (dia, t) in enumerate((("LUNES", "Ya no le voy."), ("MIÉRCOLES", "Ahora sí es en serio."), ("VIERNES", "Me da igual si gana."))[:n]):
        y = 92 + i * 155
        d.text((60, y), dia, font=F("Anton.ttf", 44), fill=ORO, anchor="lm")
        d.rounded_rectangle([270, y - 56, 900, y + 56], 40, fill=(56, 48, 54, 255))
        d.text((585, y), t, font=F("Poppins-Bold.ttf", 50), fill="white", anchor="mm")
    return np.array(im)


def cajon():
    im, d = lienzo(270)
    for x, n, t, c in ((250, "27", "JERSEYS", ORO), (690, "2", "CALCETINES", (235, 235, 240))):
        d.text((x, 105), n, font=F("Anton.ttf", 170), fill=c, anchor="mm")
        d.text((x, 222), t, font=F("Anton.ttf", 56), fill="white", anchor="mm")
    d.line([(470, 40), (470, 230)], fill=ROJO, width=6)
    return np.array(im)


def lista(marca4):
    im, d = lienzo(720)
    for i, t in enumerate(("Solo aparece en la final", "Le grita a la tele", "“Esa hasta yo la metía”", "“Ya no le voy”", "Más jerseys que calcetines")):
        y = 86 + i * 137
        if marca4 and i == 3:
            d.rounded_rectangle([24, y - 62, 916, y + 62], 28, fill=(86, 66, 6, 255), outline=ORO + (255,), width=5)
        d.ellipse([50, y - 50, 150, y + 50], fill=ROJO)
        d.text((100, y - 2), str(i + 1), font=F("Anton.ttf", 68), fill="white", anchor="mm")
        d.text((182, y), t, font=F("Poppins-Bold.ttf", 52), fill="white", anchor="lm")
    return np.array(im)


def escenas():
    wavs = [V + f"l{i}.wav" for i in range(8)]
    gap = (.45, .95, .9, .8, .45, .75, .6)            # aire para leer cada tarjeta
    ST = [.12]
    for i, g in enumerate(gap):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[7] + dur(7) + 1.9
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])

    def p(i, k):
        return ST[i] + P[i][k]
    L, R, U, Dn = (-700, 0), (700, 0), (0, -400), (0, 500)
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    low = dict(frm=Dn, s0=1.15, dur=.35, depth=0)
    lento = dict(dur=.35, depth=0)
    atras = dict(layer="back", depth=.85, dur=.3, s0=.7, frm=(0, 260))
    chico = dict(bg=fondo, fs=.80, dy=330, cam=[(0, 1, 540, 960)])
    Z = lambda n, w: cutout(n + ".png", w)

    def numero(i, pose, ver, j, t1):
        """Presentación del tipo i: número gigante detrás de Frenzy y una jersey a cada lado."""
        t = ST[i]
        return dict(t0=t - .1, t1=t1, pose=pose, ver=ver, dy=140, cam=[(t - .1, 1.12, 540, 900), (t + .4, 1.0, 540, 960)], els=[
            El(BIG(f"#{i}" if i < 5 else "#5", 620, gold=True, sy=1.0), 540, 400, t, **atras),
            El(Z(j[0], 430), 205, 1500, t + .1, frm=L, rot0=25, rot=9, s0=.7, dur=.4, float_=6, depth=0),
            El(Z(j[1], 430), 875, 1500, t + .22, frm=R, rot0=-25, rot=-9, s0=.7, dur=.4, float_=6, depth=0)])
    A, B, C, D, E, G, I, J = ST
    pila = [("kaka", 215, 820, 10), ("arg06", 865, 820, -10), ("zidane98", 230, 1130, -7), ("arsenal", 850, 1130, 7),
            ("napoli100", 540, 790, 0), ("cl_rm_third26", 540, 1120, 3)]
    shots = [
        dict(t0=0, t1=B - .1, pose="sorpresa", dy=140, cam=[(0, 1.0, 540, 960), (p(0, "num"), 1.05, 540, 950), (B, 1.14, 540, 980)], els=[
            El(cinta("todos tenemos un", 100), 540, 110, -1, depth=0),
            El(BIG("AMIGO", 400, sy=1.1), 540, 440, -1, layer="back", depth=.85, t1=p(0, "num") - .04),
            El(BIG("#4", 530, gold=True, sy=1.0), 540, 450, p(0, "num"), **{**atras, "s0": .5}),
            El(badge("5 TIPOS DE AFICIONADO", 800, 128, 82), 540, 1560, -1, depth=0)]),
        numero(1, "saluda", "madrid", ("psg_home26", "bayern"), p(1, "el")),
        dict(t0=p(1, "el"), t1=C - .1, pose="saluda", ver="madrid", **chico, els=[
            El(cinta("el que solo aparece", 88), 540, 140, p(1, "el"), frm=U, **lento),
            El(asistencia(False), 540, 720, p(1, "el") + .05, t1=p(1, "final"), frm=L, **lento),
            El(asistencia(True), 540, 720, p(1, "final") - .03, dur=.1, depth=0),
            El(BIG("EN LA FINAL", 215, gold=True, sy=1.05), 540, 325, p(1, "final"), **top)]),
        numero(2, "sorpresa", "barcelona", ("ame1213_frente", "chivas3"), p(2, "el")),
        dict(t0=p(2, "el"), t1=p(2, "como"), pose="sorpresa", ver="barcelona", **chico, els=[
            El(cinta("el que le grita", 88), 540, 140, p(2, "el"), frm=U, **lento),
            El(BIG("A LA TELE", 215, gold=True, sy=1.05), 540, 325, p(2, "tele") - .1, **top),
            El(tele(False), 540, 800, p(2, "el") + .05, frm=R, **lento)]),
        dict(t0=p(2, "como"), t1=D - .1, pose="sorpresa", ver="barcelona", **chico, els=[
            El(cinta("como si lo oyeran", 100), 540, 330, p(2, "como"), frm=U, **lento),
            El(tele(False), 540, 800, -1, t1=p(2, "como") + .12, depth=0),
            El(tele(True), 540, 800, p(2, "como") + .1, s0=1.12, dur=.2, depth=0)]),
        numero(3, "piensa", "napoli", ("mex_gold", "rm1415_third"), p(3, "el")),
        dict(t0=p(3, "el"), t1=E - .1, pose="guino", ver="napoli", **chico, els=[
            El(cinta("el que siempre dice", 88), 540, 140, p(3, "el"), t1=p(3, "esa") - .02, frm=U, **lento),
            El(porteria(), 540, 835, p(3, "el") + .05, frm=L, **lento),
            El(BIG("¡ESA HASTA YO", 220, sy=1.05), 540, 215, p(3, "esa"), **top),
            El(BIG("LA METÍA!", 250, gold=True, sy=1.0), 540, 415, p(3, "metia") - .1, **top),
            El(balon(), 890, 640, p(3, "el") + .5, frm=(-560, 720), rot0=300, s0=1.7, dur=.7, depth=0, float_=5)]),
        numero(4, "piensa", "barcelona", ("chivas_away26", "america110"), p(4, "el")),
        dict(t0=p(4, "el"), t1=G - .1, pose="piensa", ver="barcelona", **chico, els=[
            El(cinta("el que jura que", 88), 540, 140, p(4, "el"), frm=U, **lento),
            El(BIG("YA NO LE VA", 215, gold=True, sy=1.05), 540, 325, p(4, "ya"), **top),
            El(mensajes(1), 540, 740, p(4, "el") + .05, t1=p(4, "ya"), frm=L, **lento),
            El(mensajes(2), 540, 740, p(4, "ya") - .03, t1=p(4, "ya") + .6, dur=.08, depth=0),
            El(mensajes(3), 540, 740, p(4, "ya") + .57, dur=.08, depth=0)]),
        dict(t0=G - .1, t1=p(5, "ya"), pose="piensa", ver="barcelona", dy=140, cam=[(G - .1, 1.05, 540, 940), (p(5, "ya"), 1.2, 540, 900)], els=[
            El(BIG("¿Y EL DOMINGO?", 260, sy=1.2), 540, 330, G, **top)]),
        dict(t0=p(5, "ya"), t1=I - .1, pose="saluda", ver="barcelona", dy=140, cam=[(p(5, "ya"), 1.0, 540, 960), (I, 1.04, 540, 960)], els=[
            El(cinta("¡llega con la", 100), 540, 110, p(5, "ya"), frm=U, **lento),
            El(BIG("JERSEY", 370, gold=True, sy=1.15), 540, 440, p(5, "jersey") - .08, **atras),
            El(BIG("PUESTA!", 330, sy=1.0), 540, 1620, p(5, "jersey") + .25, **low)]),
        dict(t0=I - .1, t1=p(6, "ese"), pose=None, bg=fondo, cam=[(0, 1, 540, 960)], els=[
            El(BIG("#5", 420, gold=True, sy=1.0), 540, 330, I, t1=p(6, "el"), **top),
            *[El(Z(n, 420), x, y, I + .15 + .16 * k, rot=r, rot0=20, frm=(0, 900), s0=.7, dur=.4, float_=5, depth=0) for k, (n, x, y, r) in enumerate(pila)],
            El(cinta("el que tiene más jerseys", 80), 540, 140, p(6, "el"), frm=U, **lento),
            El(BIG("QUE CALCETINES", 215, gold=True, sy=1.05), 540, 325, p(6, "calc") - .1, **top),
            El(cajon(), 540, 1500, p(6, "el") + .1, frm=Dn, **lento)]),
        dict(t0=p(6, "ese"), t1=J - .1, pose="guino", ver="barcelona", dy=140, cam=[(p(6, "ese"), 1.25, 545, 860), (p(6, "ese") + .5, 1.0, 540, 960)], els=[
            El(BIG("¡ESE SOY YO!", 330, gold=True, sy=1.3), 540, 400, p(6, "ese"), **atras)]),
        dict(t0=J - .1, t1=p(7, "etiqueta"), pose="saluda", ver="barcelona", **chico, els=[
            El(BIG("¿CUÁL ERES?", 250, gold=True, sy=1.0), 540, 260, J, t1=p(7, "comenta") - .03, **top),
            El(BIG("COMENTA TU NÚMERO", 230, gold=True, sy=1.3), 540, 260, p(7, "comenta"), **top),
            El(lista(False), 540, 760, J + .05, frm=L, **lento)]),
        dict(t0=p(7, "etiqueta"), t1=fin, pose="guino", ver="barcelona", **chico, els=[
            El(cinta("y etiqueta a tu amigo", 84), 540, 110, p(7, "etiqueta"), frm=U, **lento),
            El(BIG("EL #4", 215, gold=True, sy=.9), 540, 285, p(7, "cuatro") - .1, **top),
            El(lista(False), 540, 760, -1, t1=p(7, "cuatro"), depth=0),
            El(lista(True), 540, 760, p(7, "cuatro") - .02, dur=.08, depth=0),
            El(badge("footballfrenzyshop.store", 640, 92, 54), 540, 1560, p(7, "cuatro") + .3, frm=Dn, **lento)]),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]]
    cues += [(t + .03, "hit") for t in (p(0, "num"), p(1, "final"), p(3, "metia"), p(5, "jersey"), p(6, "ese"), p(7, "cuatro"))]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in ((.92,) if x["t1"] - x["t0"] < 1.4 else (.4, .92))] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/tipos", exist_ok=True)
        K.make(escenas, HERE + OUT)
