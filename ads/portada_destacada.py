"""Portada para la destacada de Instagram "Clientes": 1080x1920, ícono centrado (globo de chat con 5 estrellas)
dentro del círculo que Instagram recorta. Estilo FFS: negro con brillo rojo. Uso: python3 portada_destacada.py
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter
import generar_ads as g

OUT = g.HERE + "out/destacadas/"
RED, WHITE, GOLD = (226, 20, 32), (255, 255, 255), (236, 196, 92)
W, H = 1080, 1920


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def cover():
    c = Image.new("RGB", (W, H), (8, 8, 10))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W / 2 - 430, H / 2 - 430, W / 2 + 430, H / 2 + 430], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    c.paste(Image.new("RGB", (W, H), (150, 10, 18)), (0, 0), glow.point(lambda v: int(v * 0.85)))
    s = 4                                              # dibujar en grande para bordes suaves
    ic = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    d.rounded_rectangle([0, 0, 520 * s - 1, 340 * s], radius=80 * s, fill=WHITE + (255,))
    d.polygon([(110 * s, 330 * s), (110 * s, 450 * s), (230 * s, 330 * s)], fill=WHITE + (255,))
    for i in range(5):
        star(d, (80 + i * 90) * s, 170 * s, 40 * s, RED + (255,))
    ic = ic.resize((520, 460), Image.LANCZOS)
    sh = Image.new("RGBA", ic.size, (0, 0, 0, 0))
    sh.putalpha(ic.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6)))
    x, y = (W - 520) // 2, (H - 460) // 2 + 30
    c.paste(sh, (x + 6, y + 14), sh)
    c.paste(ic, (x, y), ic)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    im = cover()
    im.save(OUT + "destacada-clientes.jpg", quality=95, subsampling=0)
    r = 540                                            # vista previa del círculo como se verá en el perfil
    sq = im.crop((W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r)).resize((400, 400), Image.LANCZOS)
    m = Image.new("L", (400, 400), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 399, 399], fill=255)
    prev = Image.new("RGB", (400, 400), (255, 255, 255))
    prev.paste(sq, (0, 0), m)
    prev.save(OUT + "destacada-clientes-preview.png")
    print("ok")
