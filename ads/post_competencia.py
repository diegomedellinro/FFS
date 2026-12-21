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


def story_3x2():
    W2, H2 = 1080, 1920
    c = bg(W2, H2)
    put(c, badge(170), W2 / 2, 210)
    put(c, pill("HASTA EL 31 DE DICIEMBRE", 40), W2 / 2, 390)
    put(c, white("PROMO DE FIN DE AÑO", 60, 0.12, "MontB.ttf"), W2 / 2, 500)
    put(c, red("3X2", 330, 0.02), W2 / 2, 720)
    put(c, jersey("fcb_1415_home.png", 420, 9), W2 / 2 - 300, 1130)
    put(c, jersey("psg_home26.png", 420, -9), W2 / 2 + 300, 1130)
    put(c, jersey("rm1415_third_ls.png", 490, 0), W2 / 2, 1120)
    put(c, white("COMPRA 2 Y LA 3RA ES", 74, 0.03), W2 / 2, 1430)
    put(c, red("GRATIS", 190, 0.04), W2 / 2, 1560)
    put(c, white("ENVÍO GRATIS · APLICA EN TODAS LAS JERSEYS", 30, 0.1, "MontB.ttf", GREY), W2 / 2, 1700)
    put(c, white("FOOTBALLFRENZY.STORE · PIDE POR DM", 30, 0.12, "MontB.ttf"), W2 / 2, 1770)
    return c


def story_match():
    W2, H2 = 1080, 1920
    c = bg(W2, H2)
    put(c, badge(150), W2 / 2, 200)
    put(c, white("Tú y yo matcheando", 92, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W2 / 2, 400)
    put(c, red("ESTA NAVIDAD", 140, 0.04), W2 / 2, 530)
    put(c, jersey("rm1718.png", 560, 4), W2 / 2 - 255, 990)
    put(c, jersey("cl_rm_1718ls.png", 560, -4), W2 / 2 + 255, 990)
    ImageDraw.Draw(c).line([(W2 / 2, 680), (W2 / 2, 1300)], fill=RED + (160,), width=3)
    put(c, white("ÉL", 50, 0.2, "MontB.ttf", GREY), W2 / 2 - 255, 1350)
    put(c, white("ELLA", 50, 0.2, "MontB.ttf", GREY), W2 / 2 + 255, 1350)
    put(c, white("Mándaselo a ya sabes quién", 60, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W2 / 2, 1490)
    put(c, pill("3X2 HASTA EL 31 DIC", 46), W2 / 2, 1620)
    put(c, white("REAL MADRID 17/18 · LA DE KIEV · FOOTBALLFRENZY.STORE", 28, 0.08, "MontB.ttf", GREY), W2 / 2, 1760)
    return c


if __name__ == "__main__":
    story_3x2().convert("RGB").save(OUT + "story-3x2.jpg", quality=94, subsampling=0)
    story_match().convert("RGB").save(OUT + "story-matcheando.jpg", quality=94, subsampling=0)
    print("stories ok")
