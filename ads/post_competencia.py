"""Posts 4:5 inspirados en el formato que más likes saca en la competencia (gráfico de promo 3x2 y 'matcheando'),
en estilo FFS (negro, brillo rojo, Anton/MontB). Solo fotos de producto de la tienda. Uso: python3 post_competencia.py
"""
import os
from PIL import ImageDraw
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import bg, red, white, pill, RED, GREY

OUT = g.HERE + "out/post_competencia/"
W, H = 1080, 1350


def ribbon(c, y, word="3X2", n=9):
    """Franja de texto repetido detrás de las jerseys (eco del 'ON SALE' de la competencia, en rojo tenue)."""
    t = text(("  " + word) * n, "Anton.ttf", 150, (90, 12, 18), 0.02)
    put(c, t, W / 2, y)


def post_3x2():
    c = bg(W, H)
    put(c, badge(120), 120, 130)
    put(c, pill("HASTA EL 31 DE DICIEMBRE", 34), W - 270, 130)
    put(c, white("PROMO DE FIN DE AÑO", 54, 0.12, "MontB.ttf"), W / 2, 225)
    put(c, red("3X2", 250, 0.02), W / 2, 415)
    put(c, jersey("fcb_1415_home.png", 380, 9), W / 2 - 300, 770)
    put(c, jersey("psg_home26.png", 380, -9), W / 2 + 300, 770)
    put(c, jersey("rm1415_third_ls.png", 440, 0), W / 2, 765)
    put(c, white("COMPRA 2 Y LA 3RA ES", 62, 0.03), W / 2, 1000)
    put(c, red("GRATIS", 150, 0.04), W / 2, 1100)
    put(c, white("ENVÍO GRATIS · APLICA EN TODAS LAS JERSEYS", 26, 0.1, "MontB.ttf", GREY), W / 2, 1205)
    put(c, white("FOOTBALLFRENZY.STORE · @FOOTFSHOP", 26, 0.12, "MontB.ttf"), W / 2, 1258)
    return c


def post_match():
    c = bg(W, H)
    put(c, badge(110), W / 2, 120)
    put(c, white("Tú y yo matcheando", 80, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 260)
    put(c, red("ESTA NAVIDAD", 120, 0.04), W / 2, 365)
    put(c, jersey("rm1718.png", 480, 4), W / 2 - 255, 745)
    put(c, jersey("cl_rm_1718ls.png", 480, -4), W / 2 + 255, 745)
    d = ImageDraw.Draw(c)
    d.line([(W / 2, 470), (W / 2, 1000)], fill=RED + (160,), width=3)
    put(c, white("ÉL", 44, 0.2, "MontB.ttf", GREY), W / 2 - 255, 1050)
    put(c, white("ELLA", 44, 0.2, "MontB.ttf", GREY), W / 2 + 255, 1050)
    put(c, white("Mándaselo a ya sabes quién", 50, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 1140)
    put(c, white("REAL MADRID 17/18 · LA DE KIEV · 3X2 HASTA EL 31 DIC", 24, 0.08, "MontB.ttf", GREY), W / 2, 1215)
    put(c, white("FOOTBALLFRENZY.STORE · ENVÍO GRATIS", 26, 0.12, "MontB.ttf"), W / 2, 1262)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    post_3x2().convert("RGB").save(OUT + "post-3x2.jpg", quality=94, subsampling=0)
    post_match().convert("RGB").save(OUT + "post-matcheando.jpg", quality=94, subsampling=0)
    print("ok")
