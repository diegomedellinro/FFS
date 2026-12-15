"""Creativos Meta - Ofertas navideñas / fin de año (dic 2026).

  nav-2x1500   2 jerseys por $1,500 (la oferta con más margen)      feed 4:5 + story 9:16
  nav-3x2      3 jerseys por $1,600 (gancho del mercado)             feed 4:5 + story 9:16
  nav-equipo   "¿De qué equipo es?" 4 aficionados, 1 tienda          feed 4:5 + story 9:16
  nav-reel     video 9:16 de 10 s con nieve, precios y envío gratis

Sin promesa de entrega en Navidad: el pie dice 7 a 13 días hábiles.
Solo recortes de productos de la tienda. Uso: python3 meta_navidad.py
"""
import random
import subprocess
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, text, ease
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import bg as bg2, red, white, pill, RED, WHITE
import tiktok_dic as td

OUT = g.HERE + "out/meta_navidad/"
DARK = (20, 20, 24)
GREY = (200, 200, 206)
WEB = "FOOTBALLFRENZYSHOP.STORE"
FOOT = "ENVÍO GRATIS A TODO MÉXICO · 7 A 13 DÍAS HÁBILES"


def flakes(c, n=55, seed=3, top=0.0, bot=1.0):
    rnd = random.Random(seed)
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y = rnd.uniform(0, c.width), rnd.uniform(top, bot) * c.height
        r = rnd.uniform(2.5, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(70, 170)))
    c.alpha_composite(lay)


def tag(s, px=34):
    """Etiqueta blanca con texto rojo (OFERTAS NAVIDEÑAS)."""
    return pill(s, px, RED, WHITE)


def price_block(old, new, label, big=150):
    o = text(old, "Anton.ttf", int(big * 0.47), GREY, 0.02, strike=RED)
    n = red(new, big, 0.01)
    lb = white(label, 40, 0.06, "MontB.ttf")
    w = max(o.width + n.width + 30, lb.width)
    out = Image.new("RGBA", (w, lb.height + n.height - 10), (0, 0, 0, 0))
    out.alpha_composite(lb, ((w - lb.width) // 2, 0))
    x = (w - (o.width + 30 + n.width)) // 2
    out.alpha_composite(o, (x, lb.height + (n.height - o.height) // 2 - 6))
    out.alpha_composite(n, (x + o.width + 30, lb.height - 16))
    return out


def footer(c, y):
    if c.height > 1400:  # story: el botón de Meta tapa ~250 px abajo; el link va en el botón
        put(c, white(FOOT, 27, 0.06, "MontB.ttf"), c.width / 2, 1680)
        return
    put(c, pill(WEB, 44, WHITE, DARK), c.width / 2, y)
    put(c, white(FOOT, 27, 0.06, "MontB.ttf"), c.width / 2, y + 75)


def base(W, H):
    c = bg2(W, H)
    flakes(c, 60 if H > 1400 else 45)
    put(c, badge(120), W - 110, 130)
    return c


# ------------------------------------------------------------------ 2 x 1500
def nav_2x1500(W, H):
    c = base(W, H)
    s = H > 1400
    y0 = 300 if s else 150
    put(c, tag("OFERTAS NAVIDEÑAS"), W / 2, y0)
    put(c, white("2 JERSEYS", 150 if s else 128, 0.01), W / 2, y0 + (170 if s else 140))
    put(c, red("POR $1,500", 150 if s else 128, 0.01), W / 2, y0 + (330 if s else 275))
    jy = y0 + (760 if s else 565)
    jh = 560 if s else 380
    put(c, jersey("america110.png", jh, 8), W / 2 - 210, jy)
    put(c, jersey("encargo/chivas.png", jh, -8), W / 2 + 210, jy)
    py = jy + (420 if s else 290)
    put(c, pill("$1,600", 44, GREY, DARK, strike=RED), W / 2 - 170, py)
    put(c, pill("AHORRAS $100", 44), W / 2 + 150, py)
    put(c, white("SE APLICA SOLO EN EL CARRITO", 32, 0.08, "MontB.ttf"), W / 2, py + 75)
    footer(c, H - (220 if s else 175))
    return c


# ------------------------------------------------------------------ 3 x 2
def nav_3x2(W, H):
    c = base(W, H)
    s = H > 1400
    y0 = 300 if s else 150
    put(c, tag("OFERTAS DE FIN DE AÑO"), W / 2, y0)
    put(c, white("LLEVA 3", 150 if s else 128, 0.01), W / 2, y0 + (170 if s else 140))
    put(c, red("PAGA 2", 150 if s else 128, 0.01), W / 2, y0 + (330 if s else 275))
    jy = y0 + (740 if s else 545)
    jh = 470 if s else 320
    put(c, jersey("kaka.png", jh, 10), W / 2 - 300, jy + 20)
    put(c, jersey("cl_fcb_0809.png", jh, -10), W / 2 + 300, jy + 20)
    put(c, jersey("encargo/cruzazul.png", jh + 40, 0), W / 2, jy)
    py = jy + (440 if s else 310)
    put(c, price_block("$2,400", "$1,600", "3 JERSEYS POR", 150 if s else 116), W / 2, py)
    put(c, white("SALEN EN $533 CADA UNA", 32, 0.08, "MontB.ttf"), W / 2, py + (135 if s else 105))
    footer(c, H - (220 if s else 175))
    return c


# ------------------------------------------------------------------ de que equipo es
FANS = [
    ("america110.png", "EL AMERICANISTA"),
    ("encargo/chivas.png", "EL CHIVA"),
    ("encargo/cruzazul.png", "EL CELESTE"),
    ("kaka.png", "EL NOSTÁLGICO"),
]


def card(fname, label, w, h, lp=40):
    cd = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(cd).rounded_rectangle([0, 0, w - 1, h - 1], 34, fill=(16, 16, 20, 235), outline=RED + (255,), width=4)
    j = jersey(fname, int(h * 0.68), 0)
    cd.alpha_composite(j, ((w - j.width) // 2, int(h * 0.03)))
    t = white(label, lp, 0.04)
    cd.alpha_composite(t, ((w - t.width) // 2, h - t.height - 14))
    return cd


def nav_equipo(W, H):
    c = base(W, H)
    s = H > 1400
    y0 = 300 if s else 140
    put(c, tag("OFERTAS NAVIDEÑAS"), W / 2, y0)
    put(c, white("¿DE QUÉ EQUIPO", 112 if s else 96, 0.01), W / 2, y0 + (140 if s else 115))
    put(c, red("ES TU FAN?", 112 if s else 96, 0.01), W / 2, y0 + (265 if s else 220))
    cw, ch = (450, 400) if s else (430, 280)
    gy = y0 + (430 if s else 300)
    gap = 26
    for i, (f, lab) in enumerate(FANS):
        x = W / 2 + (-1 if i % 2 == 0 else 1) * (cw + gap) / 2
        y = gy + ch / 2 + (i // 2) * (ch + gap)
        put(c, card(f, lab, cw, ch, 40 if s else 34), x, y)
    py = gy + 2 * ch + gap + (52 if s else 48)
    put(c, pill("2 POR $1,500  ·  3 POR $1,600", 50 if s else 42), W / 2, py)
    footer(c, H - (175 if s else 165))
    return c


# ------------------------------------------------------------------ reel
def nav_reel(path):
    W, H, FPS = td.W, td.H, td.FPS
    B = td.bg()
    tot = 10.5
    j2 = (jersey("america110.png", 520, 8), jersey("encargo/chivas.png", 520, -8))
    j3 = (jersey("kaka.png", 420, 10), jersey("encargo/cruzazul.png", 460, 0), jersey("cl_fcb_0809.png", 420, -10))
    c1 = td.price_card("2 JERSEYS", "$1,500", "AHORRAS $100", RED)
    c2 = td.price_card("3 JERSEYS", "$1,600", "LA TERCERA GRATIS", RED)

    def frame(t):
        c = B.copy()
        td.snow(c, t)
        put(c, badge(110), W - 105, 160)
        if t < 2.6:
            td.pop(c, tag("OFERTAS NAVIDEÑAS", 44), W / 2, 620, t, 0.0)
            td.pop(c, white("JERSEYS DE", 150, 0.01), W / 2, 820, t, 0.3)
            td.pop(c, red("FIN DE AÑO", 170, 0.01), W / 2, 1010, t, 0.6)
            td.slide(c, white("ENVÍO GRATIS A TODO MÉXICO", 44, 0.06, "MontB.ttf"), W / 2, 1200, t, 1.1)
        elif t < 5.4:
            lt = t - 2.6
            td.slide(c, j2[0], W / 2 - 210, 760, lt, 0.0, dx=-200, dy=0)
            td.slide(c, j2[1], W / 2 + 210, 760, lt, 0.1, dx=200, dy=0)
            td.pop(c, c1, W / 2, 1250, lt, 0.4)
            td.slide(c, white("SE APLICA SOLO EN EL CARRITO", 36, 0.08, "MontB.ttf"), W / 2, 1450, lt, 0.8)
        elif t < 8.0:
            lt = t - 5.4
            td.slide(c, j3[0], W / 2 - 290, 790, lt, 0.0, dx=-200, dy=0)
            td.slide(c, j3[2], W / 2 + 290, 790, lt, 0.1, dx=200, dy=0)
            td.pop(c, j3[1], W / 2, 760, lt, 0.2)
            td.pop(c, c2, W / 2, 1250, lt, 0.4)
            td.slide(c, white("SALEN EN $533 CADA UNA", 40, 0.08, "MontB.ttf"), W / 2, 1450, lt, 0.8)
        else:
            lt = t - 8.0
            td.pop(c, white("PIDE LA TUYA", 140, 0.01), W / 2, 700, lt, 0.0)
            td.slide(c, pill(WEB, 52, WHITE, DARK), W / 2, 900, lt, 0.3)
            td.slide(c, pill("ENVÍO GRATIS", 70), W / 2, 1060, lt, 0.6)
            td.slide(c, white("A TODO MÉXICO · 7 A 13 DÍAS HÁBILES", 32, 0.08, "MontB.ttf"), W / 2, 1180, lt, 0.9)
        return c

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(tot * FPS)
    for i in range(n):
        f = frame(i / FPS).convert("RGB")
        p.stdin.write(f.tobytes())
        if i == int(1.8 * FPS):
            f.save(path.replace(".mp4", "-portada.jpg"), quality=92)
        if i in (int(4.8 * FPS), int(7.5 * FPS)):
            f.save(path.replace(".mp4", f"-{i // FPS}s.jpg"), quality=92)
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("nav-2x1500", nav_2x1500), ("nav-3x2", nav_3x2), ("nav-equipo", nav_equipo)):
        fn(1080, 1350).convert("RGB").save(OUT + f"{name}-feed.jpg", quality=93)
        fn(1080, 1920).convert("RGB").save(OUT + f"{name}-story.jpg", quality=93)
        print("ok", name)
    nav_reel(OUT + "nav-reel.mp4")
    print("ok reel")
