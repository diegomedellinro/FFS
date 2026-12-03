"""Carrusel 'El tipo de trampa en la que yo caería:' (1080x1350) con la caja de Football Frenzy.
Caja de cartón dibujada en perspectiva con el logo estampado, palito y jersey doblada debajo.
Slides: Barça, Real Madrid, Chivas + cierre. Uso: python3 carrusel_trampa.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from buenfin_logo import shadow
from buenfin_2da50 import pill, RED

OUT = g.HERE + "out/carrusel_trampa/"
W, H = 1080, 1350
BG, INK = (238, 238, 236), (14, 14, 14)
KRAFT = (196, 152, 104)
SLIDES = [("cl_fcb_home26.png", "BARÇA"), ("rm_home26_v2.png", "REAL MADRID"), ("encargo/chivas.png", "CHIVAS")]

TOP = [(150, 560), (590, 380), (830, 640), (390, 830)]          # lid face (logo side)
SIDE = [(590, 380), (830, 640), (870, 1010), (650, 760)]        # front panel hanging down
INNER = [(390, 830), (830, 640), (870, 1010), (470, 1150)]      # dark inside


def coeffs(dst, src):
    """Perspective coeffs mapping output quad dst -> input rect src (for Image.transform)."""
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def kraft(w, h, tone=1.0, seed=1):
    rng = np.random.default_rng(seed)
    a = np.ones((h, w, 3), np.float32) * np.array(KRAFT, np.float32) * tone
    a += rng.normal(0, 6, (h, w, 1))
    fib = rng.normal(0, 1, (h // 4 + 1, w)).repeat(4, 0)[:h, :, None] * 4      # horizontal fibres
    a += fib
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")


def warp(tex, quad):
    w, h = tex.size
    c = coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)])
    return tex.transform((W, H), Image.PERSPECTIVE, c, Image.BICUBIC)


def stamp(size):
    """Brand badge printed in black ink on the cardboard."""
    b = badge(size).convert("RGBA")
    a = b.getchannel("A")
    lum = b.convert("L")                                  # letters (bright) become ink, black disc stays clear
    ink = Image.new("RGBA", b.size, (28, 22, 18, 0))
    ink.putalpha(Image.fromarray((np.asarray(lum, float) * np.asarray(a, float) / 255 * 0.85).astype(np.uint8)))
    return ink


def box(c):
    sh = Image.new("L", (W, H), 0)                                  # floor shadow
    ImageDraw.Draw(sh).polygon([(380, 1170), (890, 1020), (940, 1060), (420, 1220)], fill=150)
    c.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), sh.filter(ImageFilter.GaussianBlur(30))))
    under = Image.new("L", (W, H), 0)                              # soft shade under the lid
    ImageDraw.Draw(under).polygon([(390, 830), (830, 640), (870, 1010), (520, 1120)], fill=120)
    c.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (40, 28, 18, 255)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), under.filter(ImageFilter.GaussianBlur(40))))


def lid(c):
    top = kraft(900, 600, 1.0, 1)
    st = stamp(380)
    top.alpha_composite(st, ((900 - st.width) // 2, (600 - st.height) // 2))
    rim = [(150, 560), (390, 830), (402, 872), (158, 598)]          # wall thickness on the open edge
    for quad, tex in ((SIDE, kraft(500, 600, 0.82, 2)), (rim, kraft(400, 60, 0.7, 4)), (TOP, top)):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(quad, fill=255)
        c.alpha_composite(Image.composite(warp(tex, quad), Image.new("RGBA", (W, H), (0, 0, 0, 0)), m))
    d = ImageDraw.Draw(c)
    d.line(TOP + [TOP[0]], fill=(150, 112, 74), width=3)
    d.line([SIDE[1], SIDE[2], SIDE[3], SIDE[0]], fill=(150, 112, 74), width=3)


def folded(name, w=540):
    im = Image.open(g.SRC + name).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    band = im.crop((int(w * 0.2), 0, int(w * 0.8), round(im.height * 0.72)))   # folded: torso only
    m = Image.new("L", band.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, band.width - 1, band.height - 1], radius=28, fill=255)
    ImageDraw.Draw(m).rectangle([0, 0, band.width - 1, 40], fill=255)
    a = Image.fromarray(np.minimum(np.asarray(band.getchannel("A")), np.asarray(m)))
    band.putalpha(a)
    return shadow(band, 0.45, 18)


def stick(c):
    d = ImageDraw.Draw(c)
    d.line([(408, 812), (262, 1238)], fill=(205, 168, 120), width=20)
    d.line([(400, 812), (254, 1238)], fill=(225, 190, 140), width=6)
    d.ellipse([250, 1228, 276, 1250], fill=(180, 140, 96))


def title(c):
    put(c, text("EL TIPO DE TRAMPA", "Anton.ttf", 104, INK, 0.0), W / 2, 140)
    l2a = text("EN LA QUE YO ", "Anton.ttf", 104, INK, 0.0)
    l2b = text("CAERÍA:", "Anton.ttf", 104, RED, 0.0)
    row = Image.new("RGBA", (l2a.width + l2b.width, max(l2a.height, l2b.height)), (0, 0, 0, 0))
    row.alpha_composite(l2a, (0, row.height - l2a.height))     # align on the baseline
    row.alpha_composite(l2b, (l2a.width, row.height - l2b.height))
    put(c, row, W / 2, 260)


def slide(n, name):
    c = Image.new("RGBA", (W, H), BG + (255,))
    title(c)
    box(c)
    put(c, folded(name), 650, 1010)
    lid(c)
    stick(c)
    put(c, text(f"{n}/4", "MontB.ttf", 24, (130, 130, 130), 0.1), W - 70, H - 50)
    return c


def cierre():
    c = Image.new("RGBA", (W, H), BG + (255,))
    put(c, badge(220), W / 2, 260)
    put(c, text("¿Y TÚ EN CUÁL", "Anton.ttf", 120, INK, 0.0), W / 2, 500)
    put(c, text("CAERÍAS?", "Anton.ttf", 150, RED, 0.0), W / 2, 650)
    put(c, text("Comenta: Barça, Madrid o Chivas", "MontB.ttf", 36, (70, 70, 70), 0.02), W / 2, 800)
    put(c, pill("PIDE LA TUYA EN FOOTBALLFRENZYSHOP.STORE", 44), W / 2, 960)
    put(c, text("ENVÍO GRATIS A TODO MÉXICO · PIDE POR DM", "MontB.ttf", 28, (90, 90, 90), 0.08), W / 2, 1060)
    put(c, text("4/4", "MontB.ttf", 24, (130, 130, 130), 0.1), W - 70, H - 50)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i, (f, _) in enumerate(SLIDES, 1):
        slide(i, f).convert("RGB").save(f"{OUT}{i:02d}.jpg", quality=93, subsampling=0)
    cierre().convert("RGB").save(f"{OUT}04.jpg", quality=93, subsampling=0)
    print("ok")
