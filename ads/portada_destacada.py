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


DARK = (20, 6, 8, 255)
SHIRT = [(-.42, -.45), (-.15, -.5), (-.08, -.43), (.08, -.43), (.15, -.5), (.42, -.45), (.62, -.2),
         (.46, -.06), (.34, -.16), (.34, .5), (-.34, .5), (-.34, -.16), (-.46, -.06), (-.62, -.2)]


def playera(d, cx, cy, k, fill, s, borde=None):
    P = [((cx + x * k) * s, (cy + y * k) * s) for x, y in SHIRT]
    if borde:
        d.line(P + P[:2], fill=borde, width=26 * s, joint="curve")
    d.polygon(P, fill=fill)


def icon_tallas(s):
    """Playera blanca con cinta de medir roja abajo."""
    ic = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    playera(d, 260, 185, 330, WHITE + (255,), s)
    d.rounded_rectangle([60 * s, 372 * s, 460 * s, 446 * s], radius=14 * s, fill=RED + (255,))
    for i in range(9):
        x = 92 + i * 42
        d.rounded_rectangle([(x - 4) * s, 372 * s, (x + 4) * s, (414 if i % 2 == 0 else 396) * s], radius=3 * s, fill=WHITE + (255,))
    return ic


def icon_versiones(s):
    """Dos playeras: blanca (aficionado) y roja (jugador)."""
    ic = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    playera(d, 175, 195, 280, WHITE + (255,), s)
    playera(d, 322, 262, 270, RED + (255,), s, borde=WHITE + (255,))
    return ic


def icon_tacos(s):
    """Taco de futbol de perfil con franjas y tachones rojos."""
    ic = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    def curva(p0, p1, p2, n=24):
        return [tuple(((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c) * s for a, b, c in zip(p0, p1, p2)) for t in (i / n for i in range(n + 1))]
    P = (curva((40, 95), (62, 150), (45, 215)) + curva((45, 215), (30, 280), (42, 330)) + curva((42, 330), (250, 340), (470, 330))
         + curva((470, 330), (525, 322), (498, 272)) + curva((498, 272), (470, 236), (380, 222)) + curva((380, 222), (285, 200), (215, 85))
         + curva((215, 85), (140, 150), (40, 95)))
    d.polygon(P, fill=WHITE + (255,))
    for i in range(3):                                                                         # agujetas
        x, y = 252 + i * 40, 128 + i * 32
        d.line([(x * s, (y + 14) * s), ((x - 48) * s, (y + 50) * s)], fill=RED + (255,), width=15 * s)
    d.rounded_rectangle([42 * s, 318 * s, 500 * s, 346 * s], radius=12 * s, fill=RED + (255,))  # suela
    for x in (75, 135, 310, 375, 440):
        d.polygon([((x - 20) * s, 344 * s), ((x + 20) * s, 344 * s), ((x + 12) * s, 392 * s), ((x - 12) * s, 392 * s)], fill=WHITE + (255,))
    return ic


def icon_pagos(s):
    """Tarjeta blanca con banda oscura y chip rojo."""
    tag = Image.new("RGBA", (520 * s, 460 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(tag)
    d.rounded_rectangle([45 * s, 85 * s, 475 * s, 365 * s], radius=36 * s, fill=WHITE + (255,))
    d.rectangle([45 * s, 135 * s, 475 * s, 195 * s], fill=DARK)
    d.rounded_rectangle([85 * s, 255 * s, 185 * s, 320 * s], radius=12 * s, fill=RED + (255,))
    for x in (300, 370):
        d.rounded_rectangle([x * s, 296 * s, (x + 55) * s, 314 * s], radius=9 * s, fill=RED + (255,))
    return tag.rotate(8, Image.BICUBIC, center=(260 * s, 225 * s))


ICONS = {"clientes": icon_clientes, "envios": icon_envios, "promos": icon_promos, "tallas": icon_tallas,
         "versiones": icon_versiones, "tacos": icon_tacos, "pagos": icon_pagos}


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
