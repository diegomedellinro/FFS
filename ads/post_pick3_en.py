"""Post en inglés "Pick 3. Pay for 2." con 6 jerseys (fotos de la tienda) y Frenzy (28 dic 2026). Uso: python3 post_pick3_en.py
Sale en 4:5 (Instagram/Facebook) y 1:1 (tienda). Las 6 están activas en Shopify; 3x2 hasta el 25 ene 2027; envío gratis incluye EE. UU."""
import os
from PIL import Image, ImageDraw, ImageFont
import generar_ads as g
from generar_ads import put
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import bg, red, white, pill, RED
from historias_fin_anio import frenzy

OUT = g.HERE + "out/post_pick3_en/"
W, MID = 1080, 540
JER = [("psg_home26.png", "PSG HOME"), ("arsenal.png", "ARSENAL HOME"), ("cl_rm_away26.png", "REAL MADRID AWAY"),
       ("barca3.png", "BARÇA THIRD"), ("napoli100.png", "NAPOLI HOME"), ("juve.png", "JUVENTUS THIRD")]


def num(n, d=62):
    k = 4
    im = Image.new("RGBA", (d * k, d * k), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse([4, 4, d * k - 5, d * k - 5], fill=RED + (255,), outline="white", width=3 * k)
    dr.text((d * k / 2, d * k / 2), str(n), font=ImageFont.truetype(g.HERE + "fonts/Anton.ttf", 36 * k), fill="white", anchor="mm")
    return im.resize((d, d), Image.LANCZOS)


def post(H, tit, jw, y0, paso, fh, pie):
    c = bg(W, H + 400).crop((0, 200, W, H + 200))       # sin la línea roja de arriba, que cruzaría el título
    put(c, badge(tit[3]), 80, 80)
    put(c, white("PICK 3.", tit[0], .02), MID, tit[1])
    put(c, red("PAY FOR 2.", tit[0], .02), MID, tit[2])
    for i, (f, _) in enumerate(JER):
        x, y = (190, W - 190)[i % 2], y0 + paso * (i // 2)
        put(c, jersey(f, jw, (-4, 4)[i % 2]), x, y)
        put(c, num(i + 1), x + (-1, 1)[i % 2] * jw * .40, y - jw * .36)
    fr = frenzy("sorpresa", fh)
    y = pie - fr.height
    c.alpha_composite(fr, (int(MID - fr.width / 2), int(y)))
    d = ImageDraw.Draw(c)
    d.rectangle([0, pie, W, H], fill=(8, 6, 8, 255))
    d.line([(0, pie), (W, pie)], fill=RED + (255,), width=5)
    put(c, white("COMMENT YOUR 3 NUMBERS", 52, .04), MID, pie + 44)
    put(c, white("FREE SHIPPING TO THE US, MEXICO & 30+ COUNTRIES", 25, .05, "MontB.ttf"), MID, pie + 92)
    put(c, white("footballfrenzyshop.store", 27, .03, "MontB.ttf"), MID, pie + 130)
    return c.convert("RGB")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    post(1350, (138, 98, 245, 110), 292, 474, 279, 700, 1190).save(OUT + "pick3-4x5.jpg", quality=95, subsampling=0)
    post(1080, (112, 78, 196, 96), 240, 352, 222, 560, 925).save(OUT + "pick3-1x1.jpg", quality=95, subsampling=0)
