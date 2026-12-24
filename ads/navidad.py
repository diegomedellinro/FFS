"""Video de Navidad de Frenzy (estilo kinetic): el chiste de los calcetines + 3x2, 5x3 y envío gratis.

Datos verificados en Shopify el 22 dic 2026: 3x2 y 5x3 automáticos activos hasta el 25 ene 2027; envío gratis a México y
otros 33 países (NO a todo el mundo). No promete fechas de entrega. Música: arreglo propio de "Jingle Bells" (J. Pierpont,
1857, dominio público). Voz: datos.py --voz navidad.
Uso: python3 navidad.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import kinetic as K
from kinetic import El, BIG, word, arc, badge, cutout, FPS, HERE, GOLD, GOLD2, RED, RED2
import frenzy as fz

V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "navidad/"
# inicio de cada frase y segundo en que se dice cada palabra clave dentro de ella
ST = (0.0, 2.5, 4.9, 7.25, 9.3, 12.0, 15.7, 18.75)
P = {0: (0, .50, 1.10, 1.68), 1: (0, .92, 1.68), 2: (0, .98, 1.58), 3: (0, .44, .88), 4: (0, .90, 1.70),
     5: (0, .90, 1.70, 2.64), 6: (0, .94, 2.08), 7: (0, 1.0, 1.74)}
FIN = 23.0


def musica(total, sr=24000, seq=None, acordes=None):
    """Jingle Bells con marimba, bajo, bombo suave y cascabeles (o la melodía `seq` y los `acordes` por compás que se pasen)."""
    b = 60 / 152
    n = int(total * sr) + 2 * sr
    out = np.zeros(n)
    rng = np.random.default_rng(2)

    def add(t0, x, g):
        i = int(t0 * sr)
        if i < n:
            out[i:i + len(x)] += x[:n - i] * g

    def nota(m, d, baj=False):
        f, t = 440 * 2 ** ((m - 69) / 12), np.arange(int(d * sr)) / sr
        if baj:
            x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
            return x * np.minimum(1, t * 200) * np.exp(-t * 5) * np.minimum(1, (d - t) * 60)
        x = sum(np.sin(2 * np.pi * f * h * t) * a * np.exp(-t * (4 + 4 * h)) for h, a in ((1, 1), (2, .4), (3, .2), (4, .22), (6.3, .08)))
        return x * np.minimum(1, t * 600)
    t = np.arange(int(0.22 * sr)) / sr
    nz = rng.standard_normal(len(t))
    casc = (nz - np.convolve(nz, np.ones(4) / 4, "same")) * 0.35
    for f in (5200, 6400, 7350, 8600):
        casc += np.sin(2 * np.pi * f * t + f) * 0.3
    casc *= np.exp(-t * 26)
    bombo = np.sin(2 * np.pi * (50 * t + 4.5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 14)
    E, F, G, C, D = 76, 77, 79, 72, 74
    mel = [(E, 1), (E, 1), (E, 2), (E, 1), (E, 1), (E, 2), (E, 1), (G, 1), (C, 1.5), (D, .5), (E, 4),
           (F, 1), (F, 1), (F, 1.5), (F, .5), (F, 1), (E, 1), (E, 1), (E, .5), (E, .5)]
    a = [(E, 1), (D, 1), (D, 1), (E, 1), (D, 2), (G, 2)]
    z = [(G, 1), (G, 1), (F, 1), (D, 1), (C, 4)]
    q = 0
    for m, d in seq or mel + a + mel + z + mel + a:
        add(q * b, nota(m, 0.7), 0.30)
        add(q * b, nota(m + 12, 0.4), 0.07)
        q += d
    ac = {"C": (48, 64, 67, 72), "F": (41, 65, 69, 72), "G": (43, 62, 67, 71), "D": (50, 66, 69, 72)}
    for bar, c in enumerate(acordes or "CCCCFCDG" "CCCCFCGC" "CCCCFCDG"):
        ra, *tr = ac[c]
        for k in range(4):
            tt = (bar * 4 + k) * b
            add(tt, bombo, 0.55 if k % 2 == 0 else 0.18)
            add(tt, casc, 0.20)
            add(tt + b / 2, casc, 0.11)
            if k % 2 == 0:
                add(tt, nota(ra + (7 if k else 0) - (12 if ra + 7 * bool(k) > 54 else 0), b * 1.6, True), 0.34)
            else:
                for m in tr:
                    add(tt, nota(m, 0.25), 0.08)
    return out / np.abs(out).max()


def regalo(w=300):
    """Etiqueta redonda dorada de GRATIS."""
    im = Image.new("RGBA", (w * 2, w * 2), (0, 0, 0, 0))
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    p = [(w + (w * (0.97 if i % 2 else 0.84)) * np.cos(i * np.pi / 18), w + (w * (0.97 if i % 2 else 0.84)) * np.sin(i * np.pi / 18))
         for i in range(36)]
    d.polygon(p, fill=GOLD2 + (255,))
    d.ellipse([w * .24, w * .24, w * 1.76, w * 1.76], fill=GOLD + (255,))
    d.text((w, w), "¡GRATIS!", font=K.F("Anton.ttf", int(w * .40)), fill=(170, 10, 20), anchor="mm")
    return np.array(im.resize((w, w), Image.LANCZOS))


def escenas():
    A, B, C, D, E, G, I, J = ST
    total = FIN
    env = np.zeros(int(total * FPS) + 2, np.float32)
    wavs = [V + f"l{i}.wav" for i in range(8)]
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    L, R, U, Dn = (-600, 0), (600, 0), (0, -400), (0, 500)
    hx, hy = 555, 800
    sock = cutout("calcetines.png", 560, (20, 150, 80))
    sock2 = cutout("calcetines.png", 440, (20, 150, 80))
    a2 = arc([("¿y la ", "w"), ("jersey?", "g")], 118, 470, -90)
    a4 = arc([("¿quieres ", "w"), ("más?", "r")], 118, 470, -90)
    tres = [cutout(f, 500) for f in ("chivas_away26.png", "napoli100.png", "arg_last.png")]
    cinco = [cutout(f, 430) for f in ("arsenal.png", "america110.png", "zidane98.png", "mex_gold.png", "bayern.png")]
    g3 = regalo(270)
    back = dict(layer="back", depth=0.85, dur=0.26, s0=0.7, frm=(0, 260))
    bar, nap = dict(ver="barcelona", gorro=True, nieve=True), dict(ver="napoli", gorro=True, nieve=True)
    sal = dict(pose="saluda", fs=1.16, dy=185)
    p = P
    shots = [
        dict(t0=0, t1=p[0][2] - 0.06, pose="sorpresa", dy=100, cam=[(0, 1.5, 555, 830), (0.35, 1.0, 540, 950)], els=[
            El(BIG("¿OTRA VEZ", 240, sy=1.7), 540, 400, 0.02, **back),
            El(word("te regalaron", 150), 540, 1480, p[0][1], frm=L, depth=1.2)], **nap),
        dict(t0=p[0][2] - 0.06, t1=B, pose="sorpresa", dy=100, cam=[(p[0][2] - 0.06, 1.35, 540, 880), (p[0][2] + 0.35, 1.0, 540, 950)], els=[
            El(BIG("CALCETINES", 232, gold=True, sy=1.7), 540, 400, p[0][2], **back),
            El(sock, 540, 1390, p[0][2] + 0.05, frm=(0, 1000), s0=0.4, rot0=-70, rot=-5, spin=3, depth=1.2, dur=0.34, float_=10),
            El(word("en Navidad?", 150), 540, 1690, p[0][3], frm=R, depth=1.1)], **nap),
        dict(t0=B, t1=B + p[1][1] - 0.05, cam=[(B, 1.3, 555, 850), (B + 0.8, 1.38, 555, 850)], els=[
            El(BIG("¡TRANQUILO!", 225, sy=1.5), 540, 1560, B + 0.02, frm=Dn, s0=1.3, depth=0)], **sal, **bar),
        dict(t0=B + p[1][1] - 0.05, t1=C, cam=[(B + p[1][1] - 0.05, 1.4, 555, 850), (B + p[1][1] + 0.4, 1.0, 540, 950)], els=[
            El(BIG("¡FELIZ", 360, sy=1.12), 540, 390, B + p[1][1], **back),
            El(BIG("NAVIDAD!", 275, gold=True, sy=1.15), 540, 1455, B + p[1][1] + 0.34, frm=Dn, s0=1.3, depth=1.2),
            El(word("futbolero", 170), 540, 1680, B + p[1][2], frm=R, depth=1.1)], **sal, **bar),
        dict(t0=C, t1=C + p[2][1] - 0.05, pose="piensa", dy=100, cam=[(C, 1.0, 555, 930), (C + 1, 1.1, 555, 900)], els=[
            El(a2[0], hx, hy, C, rot0=40), El(a2[1], hx, hy, C + 0.3, rot0=40)], **nap),
        dict(t0=C + p[2][1] - 0.05, t1=D, pose="guino", dy=100, cam=[(C + p[2][1] - 0.05, 1.35, 555, 860), (C + p[2][2] + 0.1, 1.0, 540, 950)], els=[
            El(word("esa te la", 130), 330, 170, C + p[2][1], frm=U),
            El(BIG("REGALAS", 310, sy=1.35), 540, 430, C + p[2][2], **back),
            El(BIG("TÚ", 400, gold=True, sy=1.0), 540, 1470, C + p[2][2] + 0.42, frm=Dn, s0=1.4, depth=1.2)], **bar),
        dict(t0=D, t1=E, pose="guino", dy=100, blur=0.8, cam=[(D, 1.2, 540, 960), (D + 0.4, 1.0, 540, 960), (E, 1.04, 540, 960)], els=[
            El(word("llevas", 130), 270, 210, D + 0.1, frm=L, t1=D + p[3][2]),
            El(BIG("3", 330, sy=1.0), 540, 300, D + p[3][1], frm=(0, -400), s0=1.5, t1=D + p[3][2]),
            El(tres[0], 280, 800, D + 0.12, frm=(-900, 0), rot0=-50, rot=-8, depth=1.1, dur=0.3, float_=8),
            El(tres[1], 800, 860, D + 0.34, frm=(900, 0), rot0=50, rot=8, depth=1.15, dur=0.3, float_=8),
            El(tres[2], 540, 1260, D + 0.56, frm=(0, 900), rot0=-40, rot=-3, depth=1.2, dur=0.3, float_=8),
            El(BIG("3X2", 430, gold=True, sy=0.95), 540, 330, D + p[3][2], frm=(0, -300), s0=1.6, depth=1.1),
            El(word("y pagas 2", 170), 540, 1640, D + p[3][2] + 0.05, frm=Dn, depth=1.1),
            El(g3, 780, 1150, D + p[3][2] + 0.3, s0=2.2, rot0=-90, rot=-12, depth=1.25)], **bar),
        dict(t0=E, t1=E + p[4][1] - 0.05, pose="sorpresa", dy=100, cam=[(E, 1.0, 555, 930), (E + 0.9, 1.1, 555, 900)], els=[
            El(a4[0], hx, hy, E, rot0=40), El(a4[1], hx, hy, E + 0.24, rot0=40)], **nap),
        dict(t0=E + p[4][1] - 0.05, t1=G, pose="sorpresa", dy=100, blur=0.8, bt=E + p[4][1] - 0.3,
             cam=[(E + p[4][1] - 0.05, 1.2, 540, 960), (E + p[4][1] + 0.4, 1.0, 540, 960), (G, 1.04, 540, 960)], els=[
            El(word("llevas", 130), 270, 210, E + p[4][1], frm=L, t1=E + p[4][2]),
            El(BIG("5", 330, sy=1.0), 540, 300, E + p[4][1] + 0.3, frm=(0, -400), s0=1.5, t1=E + p[4][2])] + [
            El(cinco[q], x, y, E + p[4][1] + 0.04 + 0.12 * q, frm=f, rot0=40 * (-1) ** q, rot=ro, depth=1.1 + 0.03 * q, dur=0.28, float_=7)
            for q, (x, y, f, ro) in enumerate(((230, 770, L, -9), (540, 720, U, 2), (850, 780, R, 9), (330, 1230, L, -6), (750, 1240, R, 7)))] + [
            El(BIG("5X3", 430, gold=True, sy=0.95), 540, 330, E + p[4][2], frm=(0, -300), s0=1.6, depth=1.1),
            El(word("y pagas 3", 170), 540, 1640, E + p[4][2] + 0.05, frm=Dn, depth=1.1)], **nap),
        dict(t0=G, t1=G + p[5][2] - 0.05, cam=[(G, 1.3, 555, 850), (G + 0.5, 1.0, 540, 950)], els=[
            El(word("y el envío es", 130), 440, 170, G + 0.04, frm=U),
            El(BIG("GRATIS", 360, gold=True, sy=1.2), 540, 430, G + p[5][1], **back)], **sal, **bar),
        dict(t0=G + p[5][2] - 0.05, t1=I, cam=[(G + p[5][2] - 0.05, 1.25, 555, 860), (G + p[5][2] + 0.4, 1.0, 540, 950)], els=[
            El(BIG("MÉXICO", 350, sy=1.2), 540, 390, G + p[5][2], **back),
            El(word("y a más de", 130), 540, 1340, G + p[5][3] - 0.4, frm=L, depth=1.15),
            El(BIG("30 PAÍSES", 255, gold=True, sy=1.2), 540, 1530, G + p[5][3], frm=Dn, s0=1.3, depth=1.2)], **sal, **bar),
        dict(t0=I, t1=I + p[6][2] - 0.05, pose="guino", dy=100, cam=[(I, 1.3, 555, 870), (I + 0.45, 1.0, 540, 950)], els=[
            El(BIG("MÁNDALE", 270, sy=1.55), 540, 400, I + 0.03, **back),
            El(word("este video", 170), 540, 1330, I + 0.45, frm=L, depth=1.15),
            El(word("al que siempre regala", 98), 540, 1500, I + p[6][1], frm=R, depth=1.15)], **nap),
        dict(t0=I + p[6][2] - 0.05, t1=J, pose="guino", dy=100, cam=[(I + p[6][2] - 0.05, 1.3, 540, 880), (I + p[6][2] + 0.35, 1.0, 540, 950)], els=[
            El(BIG("CALCETINES", 232, gold=True, sy=1.7), 540, 400, I + p[6][2], **back),
            El(sock2, 290, 1380, I + p[6][2] + 0.04, frm=(-800, 300), s0=0.4, rot0=70, rot=-8, spin=3, depth=1.2, dur=0.34, float_=10)], **nap),
        dict(t0=J, t1=total, cam=[(J, 1.35, 555, 850), (J + 0.5, 1.0, 540, 950), (total, 1.03, 540, 950)], els=[
            El(BIG("¡FELIZ", 360, sy=1.12), 540, 390, J + 0.02, t1=J + p[7][1], **back),
            El(BIG("NAVIDAD!", 275, gold=True, sy=1.15), 540, 1455, J + 0.36, J + p[7][1], frm=Dn, s0=1.3, depth=1.2),
            El(word("el link está en mi", 104), 540, 170, J + p[7][1], frm=U),
            El(BIG("PERFIL", 380, sy=1.15), 540, 420, J + p[7][2], **back),
            El(BIG("3X2 Y 5X3", 228, gold=True, sy=1.25), 540, 1440, J + p[7][1] + 0.3, frm=L, depth=1.1),
            El(badge("HASTA EL 25 DE ENERO · ENVÍO GRATIS", 940, 110, 50), 540, 1640, J + p[7][1] + 0.5, frm=Dn)], **sal, **bar),
    ]
    cues = [(x["t0"] - 0.12, "whoosh") for x in shots[1:]] + [(x, "pop") for x in (
        p[0][1], p[0][3], B + p[1][2], C + 0.3, D + 0.15, D + 0.36, D + 0.58, E + 0.24, G + p[5][3] - 0.4, I + 0.45, I + p[6][1],
        J + p[7][1])] + [(E + p[4][1] + 0.05 + 0.12 * q, "pop") for q in range(5)] + [(x, "hit") for x in (
            0.05, p[0][2] + 0.02, B + 0.05, B + p[1][1] + 0.02, B + p[1][1] + 0.36, C + p[2][2], C + p[2][2] + 0.44, D + p[3][2], E + p[4][2],
            G + p[5][1], G + p[5][2], G + p[5][3], I + 0.05, I + p[6][2], J + 0.04, J + p[7][2])]
    return shots, list(zip(ST, wavs)), cues, total, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        sh, _, _, _, env = escenas()
        ims = [cv2.resize(K.render(sh, t, int(t * FPS), env), (300, 533), interpolation=cv2.INTER_AREA)
               for t in map(float, sys.argv[-1].split(","))]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(
            "/tmp/claude-0/s/663685939626/scratchpad/nap/hoja_x.jpg")
    else:
        os.makedirs(HERE + "out/navidad", exist_ok=True)
        K.make(escenas, HERE + "out/navidad/navidad-frenzy.mp4", mus=musica)
