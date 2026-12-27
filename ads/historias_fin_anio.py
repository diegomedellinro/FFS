"""6 historias del 27 dic 2026 (adelanto del top 5) y del 28 dic 2026 al 1 ene 2027 (1080x1920). Uso: python3 historias_fin_anio.py
28 respuesta del reto "adivina" (PSG Quinta Jordan) | 29 Messi 06 o Zidane 98 | 30 arma tu trío (3x2)
31 último día del 10 % automático (Shopify, termina 31 dic 23:59) | 1 ene propósitos 2027 con Frenzy
Los stickers (encuesta, link) los pone el dueño en la app; sin sticker, piden responder la historia.
"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put
from hf_ads import badge
from buenfin_logo import jersey, shadow
from buenfin_2da50 import bg, red, white, pill, RED, GREY
import kinetic as K

OUT = g.HERE + "out/historias_fin_anio/"
W, H = 1080, 1920
MID = W / 2
IT = "PlayfairDisplay-MediumItalic.ttf"


def it(s, px=60):
    return white(s, px, 0.0, IT)


def frenzy(pose, h, ver=None):
    im = Image.fromarray(K.frenzy_sprite(pose, 0.0, 0, ver))
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def abajo(c, im, x):
    """Frenzy recortado por la línea roja de abajo."""
    y = H - 60 - im.height
    c.alpha_composite(im, (int(x - im.width / 2), y))
    ImageDraw.Draw(c).line([(60, H - 60), (W - 60, H - 60)], fill=RED + (255,), width=6)


def respuesta():
    c = bg(W, H)
    put(c, badge(130), MID, 200)
    put(c, white("¿ADIVINASTE LA #3?", 70, 0.06, "MontB.ttf"), MID, 370)
    put(c, white("ERA LA DEL", 150, 0.03), MID, 520)
    put(c, red("PSG x JORDAN", 160, 0.02), MID, 700)
    put(c, jersey("psgjordan_espalda.png", 580, -4), MID - 215, 1100)
    put(c, jersey("psgjordan_frente.png", 580, 4), MID + 215, 1150)
    put(c, pill("$800 · CON 10% MENOS: $720", 62), MID, 1545)
    put(c, white("QUINTA 25/26 · 10% HASTA EL 31 DE DICIEMBRE", 30, 0.05, "MontB.ttf"), MID, 1640)
    put(c, it("¿Le atinaste? Respóndenos"), MID, 1735)
    return c


def duelo():
    c = bg(W, H)
    put(c, badge(130), MID, 200)
    put(c, white("SOLO PUEDES QUEDARTE UNA", 50, 0.05, "MontB.ttf"), MID, 370)
    put(c, white("¿MESSI 2006", 160, 0.02), MID, 530)
    put(c, red("O ZIDANE 98?", 160, 0.02), MID, 710)
    put(c, jersey("arg06.png", 470, 5), MID - 250, 1110)
    put(c, jersey("zidane98.png", 440, -5), MID + 250, 1110)
    put(c, white("VS", 120, 0.0, "Anton.ttf", RED), MID, 1110)
    put(c, pill("ARGENTINA 2006", 40), MID - 250, 1420)
    put(c, pill("FRANCIA 1998", 40), MID + 250, 1420)
    put(c, it("Responde con tu favorita"), MID, 1600)
    return c


def trio():
    c = bg(W, H)
    put(c, badge(130), MID, 200)
    put(c, white("ARMA TU TRÍO", 170, 0.03), MID, 400)
    put(c, red("PAGA SOLO 2", 170, 0.03), MID, 590)
    put(c, jersey("arsenal.png", 360, 7), MID - 255, 920)
    put(c, jersey("juve.png", 360, -7), MID + 255, 920)
    put(c, jersey("napoli100.png", 430, 0), MID, 1130)
    put(c, pill("3 JERSEYS: $2,400", 50, fg=(200, 200, 205), bg_=(40, 40, 46), strike=RED), MID, 1440)
    put(c, pill("PAGAS $1,600", 92), MID, 1560)
    put(c, white("3X2 HASTA EL 25 DE ENERO", 38, 0.08, "MontB.ttf"), MID, 1690)
    put(c, white("FOOTBALLFRENZYSHOP.STORE", 28, 0.14, "MontB.ttf", GREY), MID, 1760)
    return c


def ultimo():
    c = bg(W, H)
    put(c, badge(130), MID, 200)
    put(c, white("ÚLTIMO DÍA DEL AÑO,", 74, 0.03, "MontB.ttf"), MID, 370)
    put(c, white("ÚLTIMO DÍA DEL", 160, 0.02), MID, 520)
    put(c, red("10% MENOS", 195, 0.02), MID, 730)
    put(c, white("EN TODAS LAS JERSEYS", 64, 0.05, "MontB.ttf"), MID, 895)
    abajo(c, frenzy("sorpresa", 760), MID)
    put(c, jersey("bayern.png", 320, 8), 220, 1130)
    put(c, jersey("mex_gold.png", 320, -8), 860, 1130)
    put(c, pill("TERMINA HOY A LAS 11:59 PM", 58), MID, 1660)
    put(c, pill("NO SE COMBINA CON 3X2 NI 5X3", 34, bg_=(20, 20, 24)), MID, 1765)
    return c


def propositos():
    c = bg(W, H)
    put(c, badge(130), MID, 200)
    put(c, white("MIS PROPÓSITOS", 150, 0.02), MID, 390)
    put(c, red("2027", 260, 0.04), MID, 600)
    d = ImageDraw.Draw(c)
    for i, (s, ok) in enumerate((("Ir al gimnasio", 0), ("Ahorrar", 0), ("Dormir temprano", 0), ("Estrenar otra jersey", 1))):
        y = 830 + i * 112
        d.rounded_rectangle([170, y - 34, 238, y + 34], 14, fill=RED + (255,) if ok else None, outline=(255, 255, 255, 255), width=5)
        if ok:
            d.line([(184, y), (200, y + 18), (226, y - 18)], fill=(255, 255, 255, 255), width=10, joint="curve")
        t = white(s, 57 if ok else 62, 0.0, "MontB.ttf" if ok else IT)
        c.alpha_composite(t, (262, int(y - t.height / 2)))
    abajo(c, frenzy("guino", 600), MID)
    put(c, pill("¿CUÁL SERÁ LA PRIMERA? RESPÓNDENOS", 46), MID, 1750)
    return c


def top1():
    """27 dic: adelanto del reel "Las 5 más vendidas" (19:20); la #1 va en silueta."""
    c = bg(W, H)
    put(c, badge(130), MID, 200)
    put(c, white("LA JERSEY MÁS VENDIDA", 60, 0.04, "MontB.ttf"), MID, 370)
    put(c, white("DE 2026", 170, 0.04), MID, 520)
    put(c, red("¿CUÁL FUE?", 200, 0.03), MID, 720)
    im = Image.open(g.SRC + "rm1718.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    im = im.resize((round(im.width * 600 / im.height), 600), Image.LANCZOS)
    a = np.pad(np.array(im.getchannel("A")), 70)
    halo = np.clip(cv2.GaussianBlur(cv2.dilate(a, np.ones((9, 9), np.uint8)), (0, 0), 20).astype(float) * 1.1, 0, 255)
    borde = cv2.dilate(a, np.ones((9, 9), np.uint8))
    lay = lambda col, m: Image.fromarray(np.dstack([np.full(m.shape, v, np.uint8) for v in col] + [m.astype(np.uint8)]))
    for col, m in (((255, 40, 50), halo), (RED, borde), ((8, 8, 10), a)):
        put(c, lay(col, m), MID, 1160)
    put(c, white("?", 330), MID, 1170)
    put(c, pill("HOY 7:20 PM EN NUESTRO PERFIL", 58), MID, 1580)
    put(c, it("Responde con la que tú crees"), MID, 1710)
    return c


def recorte(src, dst):
    im = cv2.imread(src)
    q = cv2.GaussianBlur(im, (5, 5), 0).min(2)
    f = np.pad((q > 150).astype(np.uint8), 1, constant_values=1)
    cv2.floodFill(f, None, (0, 0), 2)
    m = ((f != 2)[1:-1, 1:-1] * 255).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.where(lab == 1 + st[1:, 4].argmax(), 255, 0).astype(np.uint8)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    o = Image.fromarray(cv2.cvtColor(np.dstack([im, m]), cv2.COLOR_BGRA2RGBA))
    o = o.crop(o.getchannel("A").getbbox())
    o.thumbnail((1100, 1100), Image.LANCZOS)
    o.save(dst)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, fn in (("27-mas-vendida", top1), ("28-respuesta", respuesta), ("29-messi-zidane", duelo), ("30-trio-3x2", trio), ("31-ultimo-dia-10", ultimo), ("01-propositos", propositos)):
        fn().convert("RGB").save(OUT + n + ".jpg", quality=94, subsampling=0)
    print("ok")
