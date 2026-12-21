"""Historia 1080x1920 "Envíos" para la destacada. Solo datos confirmados: envío gratis a todo México,
7 a 13 días hábiles. Sin fechas de entrega. Uso: python3 historia_envios.py
"""
import os
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from buenfin_2da50 import bg, red, white, pill, RED, GREY
from portada_destacada import icon_envios

OUT = g.HERE + "out/destacadas/"
W, H = 1080, 1920


def step(n, title, sub):
    b = Image.new("RGBA", (860, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 0, 859, 169], radius=36, fill=(16, 16, 18, 235), outline=RED + (255,), width=3)
    d.ellipse([30, 35, 130, 135], fill=RED + (255,))
    t = text(str(n), "Anton.ttf", 62, (255, 255, 255), 0.0)
    b.alpha_composite(t, (80 - t.width // 2, 85 - t.height // 2))
    t1 = text(title, "Anton.ttf", 52, (255, 255, 255), 0.02)
    t2 = text(sub, "MontB.ttf", 26, GREY, 0.04)
    b.alpha_composite(t1, (165, 32))
    b.alpha_composite(t2, (165, 32 + t1.height + 12))
    return b


def story():
    c = bg(W, H)
    put(c, badge(150), W / 2, 190)
    ic = icon_envios(4).resize((390, 345), Image.LANCZOS)
    put(c, ic, W / 2, 470)
    put(c, white("ENVÍO", 150, 0.04), W / 2, 760)
    put(c, red("GRATIS", 190, 0.04), W / 2, 930)
    put(c, white("A TODO MÉXICO", 70, 0.08), W / 2, 1075)
    put(c, pill("LLEGA EN 7 A 13 DÍAS HÁBILES", 50), W / 2, 1205)
    put(c, step(1, "HACES TU PEDIDO", "EN FOOTBALLFRENZYSHOP.STORE O POR DM"), W / 2, 1390)
    put(c, step(2, "PREPARAMOS TU JERSEY", "LA EMPACAMOS Y LA ENVIAMOS"), W / 2, 1580)
    put(c, step(3, "LLEGA A TU CASA", "SIN COSTO DE ENVÍO"), W / 2, 1770)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    story().convert("RGB").save(OUT + "historia-envios.jpg", quality=94, subsampling=0)
    print("ok")
