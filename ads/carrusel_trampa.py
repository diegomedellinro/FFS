"""Carrusel 'El tipo de trampa en la que yo caería:' (1080x1350) con la caja de Football Frenzy.
Escena calcada de la referencia: caja de cartón inclinada (cara del logo al frente, panel derecho apoyado
en el piso), palito de madera y jersey doblada debajo. Se dibuja en 1179x1474 y se reduce a 1080x1350.
Slides: Barça, Real Madrid, Chivas + cierre. Uso: python3 carrusel_trampa.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from buenfin_logo import shadow
from buenfin_2da50 import pill, RED

OUT = g.HERE + "out/carrusel_trampa/"
W, H = 1179, 1474                      # work canvas (reference pixel space, 4:5)
OW, OH = 1080, 1350
DY = 30                                # reference y -> canvas y offset
BG, INK = (238, 238, 236), (14, 14, 14)
KRAFT = (198, 156, 108)
SLIDES = ["cl_fcb_home26.png", "rm_home26_v2.png", "encargo/chivas.png"]


def P(pts):
    return [(x, y + DY) for x, y in pts]


FRONT = P([(330, 365), (785, 495), (640, 790), (160, 668)])        # lid face with the logo
RIGHT = P([(785, 495), (1022, 815), (893, 1062), (640, 790)])      # right panel resting on the floor
RIM = P([(160, 668), (640, 790), (650, 806), (172, 686)])          # cardboard thickness on the open edge
INSIDE = P([(172, 686), (650, 806), (893, 1062), (330, 1000)])     # shade under the box
JERSEY = P([(300, 868), (800, 860), (848, 1262), (282, 1285)])     # folded jersey top face
STICK = P([(388, 706), (212, 1226)])


def coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def warp(tex, quad):
    w, h = tex.size
    return tex.transform((W, H), Image.PERSPECTIVE, coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)]), Image.BICUBIC)


def paste_quad(c, tex, quad):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(quad, fill=255)
    c.alpha_composite(Image.composite(warp(tex, quad), Image.new("RGBA", (W, H), (0, 0, 0, 0)), m))


def kraft(w, h, tone=1.0, seed=1, light=(1.06, 0.94)):
    """Cardboard: base colour, grain, faint horizontal fibres and a top-to-bottom light falloff."""
    rng = np.random.default_rng(seed)
    a = np.ones((h, w, 3), np.float32) * np.array(KRAFT, np.float32) * tone
    a *= np.linspace(light[0], light[1], h)[:, None, None]
    a += rng.normal(0, 4, (h, w, 1))
    a += rng.normal(0, 1, (h // 3 + 1, w)).repeat(3, 0)[:h, :, None] * 3
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")


def stamp(size):
    """Brand logo printed in dark ink (letters only, the black disc stays cardboard)."""
    b = badge(size).convert("RGBA")
    lum = np.asarray(b.convert("L"), float) * np.asarray(b.getchannel("A"), float) / 255
    ink = Image.new("RGBA", b.size, (30, 22, 16, 0))
    ink.putalpha(Image.fromarray(np.clip(lum * 1.4, 0, 235).astype(np.uint8)))
    return ink


def soft(c, quad, col, alpha, blur):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(quad, fill=alpha)
    c.alpha_composite(Image.composite(Image.new("RGBA", (W, H), col + (255,)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), m.filter(ImageFilter.GaussianBlur(blur))))


def folded(name):
    """Folded shirt: torso with collar (sleeves tucked behind), a few fabric layers under it."""
    im = Image.open(g.SRC + name).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    w, h = im.size
    torso = im.crop((int(w * 0.23), 0, int(w * 0.77), int(h * 0.80)))
    tw, th = torso.size
    m = Image.new("L", torso.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, int(th * 0.04), tw - 1, th - 1], radius=int(tw * 0.06), fill=255)
    a = np.minimum(np.asarray(m), 255)                     # keep collar dip from the original alpha at the top
    orig = np.asarray(torso.getchannel("A"))
    a[: int(th * 0.12)] = np.minimum(a[: int(th * 0.12)], orig[: int(th * 0.12)])
    base = Image.new("RGBA", torso.size, (0, 0, 0, 0))
    fill = torso.copy()
    fill.putalpha(Image.fromarray(a))
    # fold creases: soft light/dark bands near the sides and a gentle top shade (box shadow)
    sh = np.zeros((th, tw), np.float32)
    xs = np.linspace(0, 1, tw)
    sh += (np.clip(0.10 - xs, 0, None) + np.clip(xs - 0.90, 0, None))[None, :] * 4.0
    sh += np.linspace(0.35, 0.0, th)[:, None] * 0.9
    dark = Image.fromarray((np.clip(sh, 0, 1) * 160).astype(np.uint8))
    shade = Image.new("RGBA", torso.size, (0, 0, 0, 255))
    shade.putalpha(Image.fromarray(np.minimum(np.asarray(dark), a)))
    base.alpha_composite(fill)
    base.alpha_composite(shade)
    return base


def layers(c, name):
    """Fabric layers visible under the folded top face (bottom-left edge)."""
    im = Image.open(g.SRC + name).convert("RGB")
    col = np.asarray(im)[np.asarray(Image.open(g.SRC + name).getchannel("A")) > 200].reshape(-1, 3).mean(0)
    col = tuple(int(v * 0.55) for v in col)
    bl, br = JERSEY[3], JERSEY[2]
    for k in range(3, 0, -1):
        off = 9 * k
        d = ImageDraw.Draw(c)
        d.polygon([(bl[0] + 6, bl[1] - 30), (br[0] - 4, br[1] - 30), (br[0] - 10, br[1] + off), (bl[0] + 12, bl[1] + off)],
                  fill=tuple(int(v * (1 - 0.08 * k)) for v in col) + (255,))


def scene(c, name):
    soft(c, P([(250, 1290), (900, 1260), (1060, 1090), (893, 1062), (300, 1000)]), (0, 0, 0), 120, 35)  # floor shadow
    soft(c, INSIDE, (60, 42, 26), 170, 25)
    layers(c, name)
    soft(c, P([(282, 1300), (848, 1278), (850, 1300), (290, 1320)]), (0, 0, 0), 120, 10)                 # contact shadow
    paste_quad(c, folded(name), JERSEY)
    soft(c, P([(300, 868), (800, 860), (800, 960), (300, 980)]), (30, 20, 10), 90, 30)                   # box shade on jersey
    paste_quad(c, kraft(500, 520, 0.80, 2, (0.95, 1.02)), RIGHT)
    paste_quad(c, kraft(500, 30, 0.62, 4), RIM)
    lidtex = kraft(900, 560, 1.0, 1)
    st = stamp(430)
    lidtex.alpha_composite(st, ((900 - st.width) // 2, (560 - st.height) // 2 - 10))
    paste_quad(c, lidtex, FRONT)
    d = ImageDraw.Draw(c)
    d.line([FRONT[1], RIGHT[1]], fill=(170, 130, 88), width=3)        # crisp folds
    d.line([FRONT[1], FRONT[2]], fill=(150, 112, 74), width=3)
    # stick (in front of the jersey)
    (x0, y0), (x1, y1) = STICK
    d.line([(x0, y0), (x1, y1)], fill=(196, 160, 112), width=22)
    d.line([(x0 - 6, y0), (x1 - 6, y1)], fill=(226, 194, 146), width=6)
    d.ellipse([x1 - 11, y1 - 6, x1 + 11, y1 + 10], fill=(170, 132, 90))


def title(c):
    put(c, text("EL TIPO DE TRAMPA", "Anton.ttf", 120, INK, 0.0), W / 2, 170)
    a = text("EN LA QUE YO ", "Anton.ttf", 120, INK, 0.0)
    b = text("CAERÍA:", "Anton.ttf", 120, RED, 0.0)
    row = Image.new("RGBA", (a.width + b.width, max(a.height, b.height)), (0, 0, 0, 0))
    row.alpha_composite(a, (0, row.height - a.height))
    row.alpha_composite(b, (a.width, row.height - b.height))
    put(c, row, W / 2, 300)


def slide(n, name):
    c = Image.new("RGBA", (W, H), BG + (255,))
    title(c)
    scene(c, name)
    put(c, text(f"{n}/4", "MontB.ttf", 26, (130, 130, 130), 0.1), W - 80, H - 55)
    return c.resize((OW, OH), Image.LANCZOS)


def cierre():
    c = Image.new("RGBA", (OW, OH), BG + (255,))
    put(c, badge(220), OW / 2, 260)
    put(c, text("¿Y TÚ EN CUÁL", "Anton.ttf", 120, INK, 0.0), OW / 2, 500)
    put(c, text("CAERÍAS?", "Anton.ttf", 150, RED, 0.0), OW / 2, 650)
    put(c, text("Comenta: Barça, Madrid o Chivas", "MontB.ttf", 36, (70, 70, 70), 0.02), OW / 2, 800)
    put(c, pill("PIDE LA TUYA EN FOOTBALLFRENZYSHOP.STORE", 44), OW / 2, 960)
    put(c, text("ENVÍO GRATIS A TODO MÉXICO · PIDE POR DM", "MontB.ttf", 28, (90, 90, 90), 0.08), OW / 2, 1060)
    put(c, text("4/4", "MontB.ttf", 24, (130, 130, 130), 0.1), OW - 70, OH - 50)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i, f in enumerate(SLIDES, 1):
        slide(i, f).convert("RGB").save(f"{OUT}{i:02d}.jpg", quality=93, subsampling=0)
    cierre().convert("RGB").save(f"{OUT}04.jpg", quality=93, subsampling=0)
    print("ok")
