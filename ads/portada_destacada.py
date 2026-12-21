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


def icon_clientes(s):
    ic = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    d.rounded_rectangle([0, 0, 520 * s - 1, 340 * s], radius=80 * s, fill=WHITE + (255,))
    d.polygon([(110 * s, 330 * s), (110 * s, 450 * s), (230 * s, 330 * s)], fill=WHITE + (255,))
    for i in range(5):
        star(d, (80 + i * 90) * s, 170 * s, 40 * s, RED + (255,))
    return ic


def icon_envios(s):
    """Camión de reparto blanco con líneas de velocidad rojas."""
    ic = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    w = WHITE + (255,)
    d.rounded_rectangle([110 * s, 90 * s, 380 * s, 320 * s], radius=22 * s, fill=w)          # caja
    d.polygon([(390 * s, 150 * s), (460 * s, 150 * s), (515 * s, 230 * s), (515 * s, 320 * s), (390 * s, 320 * s)], fill=w)
    d.polygon([(410 * s, 170 * s), (452 * s, 170 * s), (490 * s, 228 * s), (410 * s, 228 * s)], fill=(20, 6, 8, 255))  # ventana
    for cx in (190, 440):                                                                     # llantas
        d.ellipse([(cx - 58) * s, (300 - 58) * s, (cx + 58) * s, (300 + 58) * s], fill=(20, 6, 8, 255))
        d.ellipse([(cx - 44) * s, (300 - 44) * s, (cx + 44) * s, (300 + 44) * s], fill=w)
        d.ellipse([(cx - 16) * s, (300 - 16) * s, (cx + 16) * s, (300 + 16) * s], fill=RED + (255,))
    for y, x0 in ((130, 0), (190, 30), (250, 10)):                                            # velocidad
        d.rounded_rectangle([x0 * s, (y - 11) * s, 85 * s, (y + 11) * s], radius=11 * s, fill=RED + (255,))
    return ic


def icon_promos(s):
    """Etiqueta de precio blanca con % rojo."""
    ic = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    tag = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(tag)
    w = WHITE + (255,)
    d.polygon([(60 * s, 230 * s), (170 * s, 90 * s), (470 * s, 90 * s), (470 * s, 370 * s), (170 * s, 370 * s)], fill=w)
    d.rounded_rectangle([170 * s, 90 * s, 470 * s, 370 * s], radius=40 * s, fill=w)
    d.ellipse([(150 - 26) * s, (230 - 26) * s, (150 + 26) * s, (230 + 26) * s], fill=(0, 0, 0, 0))  # ojillo
    t = g.text("%", "Anton.ttf", 205 * s, RED, 0.0)
    tag.alpha_composite(t, (int(325 * s - t.width / 2), int(230 * s - t.height / 2)))
    ic.alpha_composite(tag.rotate(-14, Image.BICUBIC, center=(260 * s, 230 * s)))
    return ic


ICONS = {"clientes": icon_clientes, "envios": icon_envios, "promos": icon_promos}


def cover(name="clientes"):
    c = Image.new("RGB", (W, H), (8, 8, 10))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W / 2 - 430, H / 2 - 430, W / 2 + 430, H / 2 + 430], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    c.paste(Image.new("RGB", (W, H), (150, 10, 18)), (0, 0), glow.point(lambda v: int(v * 0.85)))
    s = 4                                              # dibujar en grande para bordes suaves
    ic = ICONS[name](s)
    ic = ic.resize((520, 460), Image.LANCZOS)
    sh = Image.new("RGBA", ic.size, (0, 0, 0, 0))
    sh.putalpha(ic.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6)))
    x, y = (W - 520) // 2, (H - 460) // 2 + 30
    c.paste(sh, (x + 6, y + 14), sh)
    c.paste(ic, (x, y), ic)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in ICONS:
        im = cover(n)
        im.save(OUT + f"destacada-{n}.jpg", quality=95, subsampling=0)
        r = 540                                        # vista previa del círculo como se verá en el perfil
        sq = im.crop((W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r)).resize((400, 400), Image.LANCZOS)
        m = Image.new("L", (400, 400), 0)
        ImageDraw.Draw(m).ellipse([0, 0, 399, 399], fill=255)
        prev = Image.new("RGB", (400, 400), (255, 255, 255))
        prev.paste(sq, (0, 0), m)
        prev.save(OUT + f"destacada-{n}-preview.png")
    print("ok")
