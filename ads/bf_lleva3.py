"""'Quedan pocas horas · Lleva 3 paga 2' (Black Friday) adaptado a la marca: pila de jerseys + cintas rojas.
Post 1080x1350 e historia 1080x1920. Uso: python3 bf_lleva3.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter
import generar_ads as g
from generar_ads import put, text, background
from hf_ads import badge
from buenfin_logo import shadow
from buenfin_2da50 import red, white, pill, RED, GREY, WHITE

OUT = g.HERE + "out/bf_lleva3/"
STACK = ["rm_home26_v2.png", "cl_rm_third26.png", "psg_home26.png", "cl_fcb_lamine.png", "cl_fcb_home26.png"]   # bottom → top


def folded(name, w):
    """Shirt shown as a folded block: chest band only, rounded bottom shadow."""
    im = Image.open(g.SRC + name).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    s = w / im.width
    im = im.resize((w, round(im.height * s)), Image.LANCZOS)
    band = im.crop((0, round(im.height * 0.06), w, round(im.height * 0.42)))
    m = Image.new("L", band.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([int(w * 0.13), 0, int(w * 0.87), band.height], radius=26, fill=255)
    band.putalpha(Image.composite(band.getchannel("A"), m, m).point(lambda v: 255 if v > 0 else 0))
    sh = Image.new("RGBA", band.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([0, band.height - 18, w, band.height], fill=(0, 0, 0, 90))
    band.alpha_composite(Image.composite(sh, Image.new("RGBA", band.size, (0, 0, 0, 0)), band.getchannel("A")))
    return shadow(band, 0.7, 14)


def tape(W, label="BLACK FRIDAY", h=110, angle=8):
    t = text(label, "Anton.ttf", 70, WHITE, 0.08)
    strip = Image.new("RGBA", (W * 2, h), RED + (255,))
    x = 0
    while x < strip.width:
        strip.alpha_composite(t, (x, (h - t.height) // 2))
        x += t.width + 50
    return shadow(strip.rotate(angle, Image.BICUBIC, expand=True), 0.6, 14)


def build(W, H, top_y, stack_y, w, step, tapes, footer_y):
    c = background(W, H, glows=((0.5, 0.6, 0.8, (150, 10, 18), 0.7),)).copy()
    put(c, badge(110), 90, 90)
    put(c, white("QUEDAN POCAS HORAS", 54, 0.06, "MontB.ttf"), W / 2, top_y)
    put(c, white("LLEVA 3", 190, 0.01), W / 2, top_y + 160)
    put(c, red("PAGA 2", 210, 0.01), W / 2, top_y + 345)
    blocks = [folded(n, w) for n in STACK]
    for i, b in enumerate(blocks):                       # bottom first so upper ones overlap
        put(c, b, W / 2 + (8 if i % 2 else -8), stack_y - i * step)
    for y, ang in tapes:
        put(c, tape(W, angle=ang), W / 2, y)
    put(c, pill("3 JERSEYS POR $1,600 · AUTOMÁTICO EN EL CARRITO", 36), W / 2, footer_y)
    put(c, white("FOOTBALLFRENZYSHOP.STORE · ENVÍO GRATIS · HASTA EL 1 DE DIC", 24, 0.08, "MontB.ttf"), W / 2, footer_y + 75)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build(1080, 1350, 110, 1090, 520, 95, [(700, 7), (1075, -6)], 1225).convert("RGB").save(OUT + "post-lleva3.jpg", quality=94, subsampling=0)
    build(1080, 1920, 280, 1560, 700, 150, [(950, 7), (1500, -6)], 1740).convert("RGB").save(OUT + "story-lleva3.jpg", quality=94, subsampling=0)
    print("ok")
