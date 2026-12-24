"""Reel de Navidad en inglés para Estados Unidos, sin Frenzy (24 dic 2026): gracias por los pedidos, 3x2, 5x3, tacos y envío gratis.

Verificado en Shopify el 24 dic 2026: 3x2 y 5x3 automáticos hasta el 25 ene 2027, envío a EE. UU. en $0. Las promos se anuncian
solo para jerseys. "boots/cleats" = tacos de fútbol. No promete fechas de entrega.
Música: arreglo propio de "Deck the Halls" (melodía galesa del siglo XVI, dominio público). Voz: voz_usa.py.
Uso: python3 navidad_usa.py [--hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, word, badge, cutout, FPS, HERE
import messi
import navidad

S = os.environ.get("USA", "/tmp/claude-0/s/663685939626/scratchpad/usax/")
V = S + "voz/"
ST = (0.1, 3.1, 7.3, 9.05, 11.75, 14.9, 17.3, 19.65)
FIN = 24.6


def musica(total, sr=24000):
    C, D, E, F, G, A, B, c, d = 72, 74, 76, 77, 79, 81, 83, 84, 71
    uno = [(G, 1.5), (F, .5), (E, 1), (D, 1), (C, 1), (D, 1), (E, 1), (C, 1),
           (D, .5), (E, .5), (F, .5), (D, .5), (E, 1.5), (D, .5), (C, 1), (d, 1), (C, 2)]
    dos = [(D, 1.5), (E, .5), (F, 1), (D, 1), (E, 1.5), (F, .5), (G, 1), (D, 1),
           (E, .5), (78, .5), (G, 1), (A, .5), (B, .5), (c, 1), (B, 1), (A, 1), (G, 2)]
    fin = [(G, 1.5), (F, .5), (E, 1), (D, 1), (C, 1), (D, 1), (E, 1), (C, 1),
           (A, .5), (A, .5), (A, .5), (A, .5), (G, 1.5), (F, .5), (E, 1), (D, 1), (C, 2)]
    return navidad.musica(total, sr, uno + uno + dos + fin, "CCGC" "CCGC" "GCGG" "CCFC")


def BIG(txt, size, gold=False, sy=1.35):
    """Dorada o blanca: el rojo no se lee sobre este fondo."""
    return messi.fit(K.BIG(txt, size, True, sy) if gold else word(txt, size, "Anton.ttf", track=-0.01, sy=sy), 930)


_F = {}


def fondo(t):
    """Negro con brillo rojo de la marca y dos guirnaldas de foquitos que parpadean."""
    if not _F:
        yy, xx = np.mgrid[0:K.H, 0:K.W].astype(np.float32)
        g = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 900) / 760) ** 2))[..., None]
        _F["b"] = np.array([10, 6, 8], np.float32) + g * np.array([118, 8, 17], np.float32)
        n, cable = 13, _F["b"]
        for f, (y0, h) in enumerate(((-10, 105), (1905, -95))):
            pt = [(int(x), int(y0 + h * (1 - ((x % 540) / 270 - 1) ** 2))) for x in range(0, 1081, 12)]
            cv2.polylines(cable, [np.array(pt)], False, (30, 60, 40), 5, cv2.LINE_AA)
            for i in range(n):
                x = 45 + i * 990 / (n - 1)
                y = y0 + h * (1 - ((x % 540) / 270 - 1) ** 2) + (14 if h > 0 else -14)
                col = ((255, 70, 60), (255, 200, 80), (80, 220, 120), (240, 240, 255))[i % 4]
                m = np.zeros((K.H, K.W), np.float32)
                cv2.circle(m, (int(x), int(y)), 13, 1, -1, cv2.LINE_AA)
                m = np.clip(m + 2.2 * cv2.GaussianBlur(m, (0, 0), 22), 0, 1)
                a, b, c, d = max(0, int(y) - 90), int(y) + 90, max(0, int(x) - 90), int(x) + 90
                _F[f, i] = (slice(a, b), slice(c, d)), m[a:b, c:d, None], np.array(col, np.float32), i + 3 * f
    c = _F["b"] * (1 + 0.06 * np.sin(t * 2.5))
    for k, v in _F.items():
        if k != "b":
            q, m, col, i = v
            m = m * (0.55 + 0.45 * np.sin(t * 5 + i * 2.1))
            c[q] = c[q] * (1 - m) + col * m
    return c


def bandera(w=420):
    """Bandera de Estados Unidos dibujada, con esquinas redondeadas."""
    s, h = 3, int(w / 1.9)
    im = Image.new("RGB", (w * s, h * s), "white")
    d = ImageDraw.Draw(im)
    f = h * s / 13
    for i in range(0, 13, 2):
        d.rectangle([0, i * f, w * s, (i + 1) * f], fill=(196, 22, 48))
    cw, ch = w * s * .4, f * 7
    d.rectangle([0, 0, cw, ch], fill=(18, 38, 98))
    for r in range(9):
        for q in range(6 - r % 2):
            x, y, a = cw * (q * 2 + 1 + r % 2) / 12, ch * (r + 1) / 10, f * .36
            d.polygon([(x + a * (1 if k % 2 == 0 else .4) * np.sin(k * np.pi / 5), y - a * (1 if k % 2 == 0 else .4) * np.cos(k * np.pi / 5))
                       for k in range(10)], fill="white")
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * s - 1, h * s - 1], 24 * s, fill=255)
    im.putalpha(m)
    im = np.array(im.resize((w, h), Image.LANCZOS))
    return np.pad(im, ((40, 40), (40, 40), (0, 0)))


def escenas():
    env = np.zeros(int(FIN * FPS) + 2, np.float32)
    A, B, C, D, E, G, I, J = ST
    L, R, U, Dn = (-700, 0), (700, 0), (0, -500), (0, 600)
    j = lambda f, w: cutout(f, w)
    tres = [j(f, 600) for f in ("chivas3.png", "psg_home26.png", "arg_last.png")]
    cinco = [j(f, 500) for f in ("bayern.png", "nuevas_dic/como.png", "mex_gold.png", "juve.png", "arsenal.png")]
    tacos = [j(f, w) for f, w in (("cleats/predator_corte.png", 540), ("cleats/f50y_corte.png", 520), ("cleats/f50m_corte.png", 520),
                                  ("f50rose3.png", 540))]
    big = dict(s0=1.35, dur=.24)
    hit = lambda s: dict(frm=(0, 0), s0=s, dur=.22)

    def sh(t0, t1, els, z=1.12, **kw):
        return dict(t0=t0, t1=t1, pose=None, nieve=True, bg=fondo, els=els, cam=[(t0, z, 540, 960), (t0 + .45, 1.0, 540, 960), (t1, 1.04, 540, 960)], **kw)

    def vuela(spr, x, y, t, i, rot=0, **kw):
        return El(spr, x, y, t, frm=[(-900, 0), (900, 0), (0, 1000)][i % 3], rot0=[-50, 50, -40][i % 3], rot=rot, depth=1.1, dur=.32, float_=9, **kw)
    shots = [
        sh(0, A + 1.30, [
            El(BIG("MERRY", 400, sy=1.05), 540, 370, -1, **hit(1.0)),
            El(j("cl_fcb_home26.png", 860), 540, 960, -1, rot=-3, float_=9, depth=1.1, dur=.3),
            El(BIG("CHRISTMAS", 300, gold=True, sy=1.2), 540, 1560, A + .28, frm=Dn, **big)]),
        sh(A + 1.30, B, [
            El(word("to all our fans in the", 100), 540, 330, A + 1.32, frm=U),
            El(BIG("UNITED", 370, sy=1.0), 540, 600, A + 2.0, frm=L, **big),
            El(BIG("STATES", 370, gold=True, sy=1.0), 540, 960, A + 2.22, frm=R, **big),
            El(bandera(560), 540, 1390, A + 1.5, frm=Dn, rot0=20, rot=-3, float_=8)]),
        sh(B, B + 2.45, [
            El(BIG("THANK YOU", 300, gold=True, sy=1.2), 540, 330, B, frm=U, **big),
            vuela(j("rm_home26_v2.png", 620), 310, 830, B + .32, 0, -7), vuela(j("america110.png", 620), 770, 1040, B + .54, 1, 7),
            El(word("for every", 130), 540, 1420, B + 1.0, frm=L),
            El(BIG("SINGLE ORDER", 230, sy=1.2), 540, 1610, B + 1.32, frm=Dn, **big)]),
        sh(B + 2.45, C, [
            El(word("we truly", 140), 540, 330, B + 2.45, frm=U, dur=.15),
            vuela(j("nuevas_dic/chivas4.png", 560), 300, 1400, B + 2.4, 0, -8), vuela(j("napoli100.png", 560), 780, 1430, B + 2.55, 1, 8),
            El(BIG("APPRECIATE", 260, sy=1.25), 540, 560, B + 3.0, frm=L, **big),
            El(BIG("YOU", 420, gold=True, sy=.95), 540, 920, B + 3.46, frm=Dn, **big)]),
        sh(C, D, [
            El(word("our gift to you is", 116), 540, 420, C + .15, frm=U),
            El(j("chivas_away26.png", 860), 540, 960, C + .3, s0=.4, rot0=40, rot=3, float_=9, depth=1.1, dur=.3),
            El(BIG("STILL ON!", 340, gold=True, sy=1.1), 540, 1560, C + .94, frm=Dn, **big)]),
        sh(D, E, [
            El(BIG("BUY 3", 400, sy=1.0), 540, 330, D, frm=U, **big),
            vuela(tres[0], 290, 830, D + .20, 0, -8), vuela(tres[1], 800, 880, D + .42, 1, 8), vuela(tres[2], 540, 1180, D + .64, 2, -2),
            El(BIG("PAY FOR 2", 330, gold=True, sy=1.05), 540, 1565, D + 1.38, frm=Dn, **big),
            El(badge("3X2 ON ALL JERSEYS", 620, 104, 60), 540, 1770, D + 1.9, frm=Dn)]),
        sh(E, G, [
            El(word("or go bigger", 130), 540, 260, E + .1, frm=U, t1=E + .98),
            El(BIG("BUY 5", 400, sy=1.0), 540, 320, E + 1.0, frm=U, **big),
            *[vuela(s, x, y, E + .25 + .17 * i, i, r) for i, (s, x, y, r) in enumerate(zip(cinco, (260, 820, 260, 820, 540), (720, 720, 1160, 1160, 940), (-8, 8, -5, 5, 0)))],
            El(BIG("PAY FOR 3", 330, gold=True, sy=1.05), 540, 1565, E + 1.84, frm=Dn, **big),
            El(badge("5X3 · ENDS JANUARY 25", 680, 104, 60), 540, 1770, E + 2.3, frm=Dn)]),
        sh(G, G + 1.0, [
            El(BIG("NEW BOOTS?", 290, sy=1.2), 540, 400, G + .1, frm=U, **big),
            El(j("cleats/predator_corte.png", 860), 540, 1050, G + .15, frm=(-1000, 0), rot0=-40, rot=-6, float_=9, depth=1.1, dur=.32)]),
        sh(G + 1.0, I, [
            El(word("we've got", 130), 540, 230, G + 1.0, frm=U),
            El(BIG("CLEATS TOO", 300, gold=True, sy=1.15), 540, 430, G + 1.34, frm=U, **big),
            *[vuela(s, x, y, G + 1.05 + .14 * i, i, r) for i, (s, x, y, r) in enumerate(zip(tacos, (290, 790, 290, 780), (800, 960, 1290, 1450), (-6, 6, -4, 5)))]]),
        sh(I, J, [
            El(BIG("FREE", 520, gold=True, sy=1.0), 540, 420, I + .15, frm=U, **big),
            El(BIG("SHIPPING", 330, sy=1.1), 540, 830, I + .30, frm=L, **big),
            El(word("to the U.S.", 150), 540, 1100, I + .75, frm=R),
            El(bandera(560), 540, 1420, I + .5, frm=Dn, rot0=-20, rot=3, float_=8)]),
        sh(J, J + 1.42, [
            El(word("tap the", 130), 540, 330, J, frm=U),
            El(BIG("LINK IN BIO", 310, gold=True, sy=1.15), 540, 560, J + .34, frm=U, **big),
            vuela(j("arsenal.png", 600), 310, 1050, J + .2, 0, -8), vuela(j("cleats/f50y_corte.png", 560), 740, 1420, J + .4, 1, 6)]),
        sh(J + 1.42, FIN, [
            El(BIG("HAPPY", 300, sy=1.0), 540, 300, J + 1.55, frm=U, **big),
            El(BIG("HOLIDAYS", 300, gold=True, sy=1.1), 540, 580, J + 2.0, frm=L, **big),
            vuela(j("cl_fcb_home26.png", 480), 230, 960, J + 1.75, 0, -8), vuela(j("arg_last.png", 480), 850, 960, J + 1.95, 1, 8),
            vuela(j("rm_home26_v2.png", 480), 540, 1000, J + 2.15, 2, 0), vuela(j("cleats/predator_corte.png", 420), 540, 1270, J + 2.4, 2, -4),
            El(BIG("FOOTBALL FRENZY SHOP", 170, sy=1.3), 540, 1505, J + 2.9, frm=Dn, **big),
            El(badge("footballfrenzyshop.store", 760, 104, 62), 540, 1640, J + 3.4, frm=Dn),
            El(badge("3X2 · 5X3 · FREE U.S. SHIPPING", 760, 92, 52), 540, 1765, J + 3.65, frm=Dn)]),
    ]
    cues = [(x["t0"] - .12, "whoosh") for x in shots[1:]]
    for s in shots:
        cues += [(e.t0 + .04, "hit") for e in s["els"] if e.s0 > 1.2]
    return shots, [(t, V + f"l{i}.wav") for i, t in enumerate(ST)], cues, FIN, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, _, env = escenas()
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in map(float, sys.argv[-1].split(","))]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 7)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)])).save(S + "hoja.jpg")
    else:
        K.make(escenas, HERE + "out/navidad/navidad-usa.mp4", mus=musica)
