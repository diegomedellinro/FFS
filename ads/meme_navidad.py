"""Post navideño 'Amor, mira lo que te trajo Santa' (1080x1350), meme Man United 07/08 adaptado a la marca.
Se borran los íconos de Instagram, se agregan nieve, luces y franja navideña. Uso: python3 meme_navidad.py
"""
import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from meme_amor import caption
from buenfin_logo import shadow
from buenfin_2da50 import pill

SRC = g.SRC + "fotos/meme_mu0708_v2.jpg"
OUT = g.HERE + "out/meme_navidad/"
W, H = 1080, 1350
GREEN, RED, GOLD = (20, 110, 60), (210, 20, 35), (245, 200, 80)


def clean():
    a = cv2.imread(SRC)
    # IG like/comment/share + counts, each refilled from the side where the background is clean
    boxes = (((1040, 618, 1142, 708), "down"), ((1010, 728, 1156, 778), "up"), ((1044, 832, 1132, 918), "left"),
             ((1050, 942, 1122, 998), "left"), ((1056, 1052, 1142, 1134), "right"))
    for (x0, y0, x1, y1), how in boxes:
        if how == "down":
            a[y0:y1, x0:x1] = a[y1:y1 + 1, x0:x1]
        elif how == "up":
            a[y0:y1, x0:x1] = a[y0 - 1:y0, x0:x1]
        elif how == "left":
            a[y0:y1, x0:x1] = a[y0:y1, x0 - 1:x0]
        else:
            a[y0:y1, x0:x1] = a[y0:y1, x1:x1 + 1]
    a = cv2.medianBlur(a, 1)
    a = a[120:]                                            # drop the '1/4' counter
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))
    return im.resize((W, round(im.height * W / im.width)), Image.LANCZOS).convert("RGBA")


def lights(c, y0):
    d = ImageDraw.Draw(c)
    pts = [(x, y0 + 26 * math.sin(x / 70)) for x in range(-20, W + 40, 6)]
    d.line(pts, fill=(30, 30, 30), width=4)
    cols = [RED, GOLD, (40, 170, 90), (70, 140, 255)]
    for i, x in enumerate(range(20, W, 64)):
        y = y0 + 26 * math.sin(x / 70) + 16
        col = cols[i % 4]
        glow = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([20, 20, 60, 60], fill=col + (160,))
        c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)), (int(x - 40), int(y - 40)))
        d.ellipse([x - 9, y - 14, x + 9, y + 14], fill=col)


def snow(c, n=260, seed=4, top=0, bottom=None):
    bottom = bottom or c.height
    rng = np.random.default_rng(seed)
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(top, bottom)
        r = rng.uniform(1.5, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.uniform(140, 235))))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))


def build():
    c = Image.new("RGBA", (W, H), (10, 10, 12, 255))
    im = clean()
    c.alpha_composite(im, (0, 0))
    top = im.height
    y = np.linspace(0, 1, 140)[:, None]
    fade = Image.fromarray(np.repeat((y * 255).astype(np.uint8), W, 1))
    c.alpha_composite(Image.composite(Image.new("RGBA", (W, 140), (10, 10, 12, 255)), Image.new("RGBA", (W, 140), (0, 0, 0, 0)), fade), (0, top - 140))
    # red/green band with candy stripe edge
    d = ImageDraw.Draw(c)
    for i, x in enumerate(range(-40, W + 40, 40)):
        d.polygon([(x, top + 8), (x + 20, top + 8), (x + 40, top + 22), (x + 20, top + 22)], fill=RED if i % 2 else (255, 255, 255))
    snow(c, 140, top=0, bottom=top - 60)
    snow(c, 60, seed=9, top=top, bottom=H)
    lights(c, 26)
    put(c, caption("-AMOR, MIRA TU REGALO ESTA NAVIDAD", 50), W / 2, top + 95)
    put(c, text("Man United 07/08 manga larga · Final de Moscú", "MontB.ttf", 28, (200, 200, 205), 0.03), W / 2, top + 185)
    put(c, pill("REGALA JERSEYS ESTA NAVIDAD · FOOTBALLFRENZYSHOP.STORE", 34, (255, 255, 255), GREEN), W / 2, top + 270)
    put(c, text("ENVÍO GRATIS A TODO MÉXICO", "MontB.ttf", 24, (200, 200, 205), 0.12), W / 2, top + 350)
    put(c, badge(110), 90, 130)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build().convert("RGB").save(OUT + "post-meme-navidad.jpg", quality=94, subsampling=0)
    print("ok")
