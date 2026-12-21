"""Piezas del 24 y 25 de diciembre (estilo FFS). Uso: python3 navidad_posts.py
  24: post 'Tarjeta de regalo de último minuto' (4:5) + historia 'Feliz Nochebuena' (9:16)
  25: post 'Feliz Navidad' árbol de jerseys (4:5) + historia '¿Qué jersey te regalaron?' (responde por DM)
Sin promesas de entrega para Navidad: el regalo de último minuto es la tarjeta (llega al correo).
"""
import math
import os
import random
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import bg, red, white, pill, RED, GREY
from reels_ideas import gift_card
from portada_destacada import star

OUT = g.HERE + "out/navidad/"
GOLD = (236, 196, 92)


def snow(c, n=70, seed=3):
    """Puntitos blancos tenues (nieve) sobre el fondo."""
    rnd = random.Random(seed)
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y, r = rnd.uniform(0, c.width), rnd.uniform(0, c.height), rnd.uniform(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(40, 110)))
    c.alpha_composite(lay)


def gold_star(r):
    im = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0))
    star(ImageDraw.Draw(im), r + 4, r + 4, r, GOLD + (255,))
    return im


def post_tarjeta():
    W, H = 1080, 1350
    c = bg(W, H)
    snow(c)
    put(c, badge(120), 120, 130)
    put(c, pill("NAVIDAD", 36), W - 170, 130)
    put(c, white("¿REGALO DE", 96, 0.03), W / 2, 300)
    put(c, red("ÚLTIMO MINUTO?", 130, 0.03), W / 2, 420)
    put(c, gift_card(620), W / 2, 715)
    put(c, pill("$500 · $800 · $1,500", 60), W / 2, 990)
    put(c, white("LLEGA A TU CORREO AL INSTANTE", 46, 0.04), W / 2, 1100)
    put(c, white("Que elija su jersey y su talla", 46, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 1180)
    put(c, white("FOOTBALLFRENZYSHOP.STORE", 28, 0.14, "MontB.ttf", GREY), W / 2, 1258)
    return c


def story_nochebuena():
    W, H = 1080, 1920
    c = bg(W, H)
    snow(c, 120)
    put(c, badge(220), W / 2, 520)
    put(c, white("Feliz", 150, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 860)
    put(c, red("NOCHEBUENA", 190, 0.04), W / 2, 1040)
    put(c, gold_star(46), W / 2, 1210)
    put(c, white("Gracias por elegirnos este año", 54, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 1340)
    put(c, white("— FOOTBALL FRENZY SHOP", 32, 0.14, "MontB.ttf", GREY), W / 2, 1430)
    return c


TREE = [["america110.png"], ["psg4.png", "mu0708.png"], ["zidane98.png", "chivas3.png", "arg_last.png"]]


def post_navidad():
    W, H = 1080, 1350
    c = bg(W, H)
    snow(c)
    put(c, white("Feliz", 110, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 150)
    put(c, red("NAVIDAD", 170, 0.05), W / 2, 290)
    put(c, gold_star(52), W / 2, 445)
    h, gap = 230, 260
    for r, row in enumerate(TREE):                     # árbol de jerseys
        y = 560 + r * 225
        for i, f in enumerate(row):
            x = W / 2 + (i - (len(row) - 1) / 2) * gap
            put(c, jersey(f, h, (i - (len(row) - 1) / 2) * -4), x, y)
    put(c, white("GRACIAS POR SER PARTE DE ESTE AÑO", 34, 0.1, "MontB.ttf"), W / 2, 1180)
    put(c, badge(90), W / 2, 1265)
    return c


def story_pregunta():
    W, H = 1080, 1920
    c = bg(W, H)
    snow(c, 120)
    put(c, badge(150), W / 2, 220)
    put(c, white("¿QUÉ JERSEY", 150, 0.03), W / 2, 520)
    put(c, red("TE REGALARON?", 140, 0.03), W / 2, 680)
    for i, f in enumerate(["arsenal.png", "chivas_away26.png", "arg06.png"]):
        put(c, jersey(f, 300, (i - 1) * -6), W / 2 + (i - 1) * 290, 1030 + abs(i - 1) * 30)
    put(c, white("Respóndenos esta historia", 64, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 1360)
    put(c, white("y mándanos foto", 64, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 1450)
    put(c, pill("¡TE LEEMOS!", 56), W / 2, 1600)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, fn in [("24-post-tarjeta", post_tarjeta), ("24-historia-nochebuena", story_nochebuena),
                  ("25-post-navidad", post_navidad), ("25-historia-pregunta", story_pregunta)]:
        fn().convert("RGB").save(OUT + n + ".jpg", quality=94, subsampling=0)
    print("ok")


def story_clasico():
    """26 dic: historia '¿Chivas o América?' (encuesta: el sticker se agrega en la app, o responden por DM)."""
    W, H = 1080, 1920
    c = bg(W, H)
    put(c, badge(140), W / 2, 200)
    put(c, white("EL CLÁSICO", 90, 0.08, "MontB.ttf"), W / 2, 400)
    put(c, white("¿CHIVAS", 170, 0.03), W / 2, 580)
    put(c, red("O AMÉRICA?", 170, 0.03), W / 2, 760)
    put(c, jersey("nuevas_dic/chivas4.png", 420, 5), W / 2 - 250, 1150)
    put(c, jersey("america110.png", 420, -5), W / 2 + 250, 1150)
    put(c, white("VS", 110, 0.0, "Anton.ttf", RED), W / 2, 1150)
    put(c, pill("CHIVAS CUARTA 26/27", 34), W / 2 - 250, 1430)
    put(c, pill("AMÉRICA 110 AÑOS", 34), W / 2 + 250, 1430)
    put(c, white("Respóndenos con tu equipo", 60, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 1600)
    return c


if __name__ == "__main__":
    story_clasico().convert("RGB").save(OUT + "26-historia-clasico.jpg", quality=94, subsampling=0)
    print("clasico ok")
