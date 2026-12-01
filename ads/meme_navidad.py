"""Post navideño 'Amor, mira lo que te trajo Santa' (1080x1350), meme Man United 07/08 adaptado a la marca.
Se borran los íconos de Instagram, se agregan nieve, luces y franja navideña. Uso: python3 meme_navidad.py
"""
import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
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
    """Full-bleed art (wall extended upwards), only the caption in plain yellow and falling snow."""
    im = clean()
    ext = H - im.height
    top_rows = np.asarray(im.convert("RGB"))[:6].mean(axis=0, keepdims=True).astype(np.uint8)
    top_rows[:, :40] = top_rows[:, 40:41]                  # no ceiling sliver on the left edge
    pad = Image.fromarray(np.repeat(top_rows, ext, 0)).convert("RGBA")
    c = Image.new("RGBA", (W, H))
    c.alpha_composite(pad, (0, 0))
    c.alpha_composite(im, (0, ext))
    arr = np.asarray(c).copy()                             # paint the leftover ceiling corner green
    reg = arr[ext:ext + 60, :120]
    purple = (reg[..., 2].astype(int) > reg[..., 1].astype(int) + 20) | (reg[..., :3].max(axis=2) < 60)
    reg[purple] = arr[ext - 2, 60]
    c = Image.fromarray(arr)
    snow(c, 230, top=0, bottom=H)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 72)
    for i, line in enumerate(("AMOR, MIRA TU REGALO", "ESTA NAVIDAD")):
        bb = f.getbbox(line)
        t = Image.new("RGBA", (bb[2] + 20, bb[3] + 20), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((10 - bb[0], 10 - bb[1]), line, font=f, fill=(247, 200, 46))
        put(c, shadow(t, 0.35, 10), W / 2, 150 + i * 92)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build().convert("RGB").save(OUT + "post-meme-navidad.jpg", quality=94, subsampling=0)
    print("ok")
