"""Reel "La jersey del Balón de Oro": Milan 06/07 de Kaká, con la técnica de abrir y cerrar loops.

Cada frase responde la duda anterior y abre una nueva:
  algo que ninguna otra tuvo en 10 años (¿qué?) -> Milan 06/07 de Kaká (¿por qué?) -> Champions y algo más (¿qué?)
  -> Balón de Oro 2007 -> los 10 años siguientes solo Messi o Cristiano (2008-2017) -> ¿la tendrías?

Datos verificables: Milan campeón de la Champions 2006/07, Kaká Balón de Oro 2007; de 2008 a 2017 el Balón de Oro
fue siempre de Messi o de Cristiano. Foto del producto de la tienda (src/kaka.png). Sin fechas de entrega.
Uso: python3 kaka.py            (voz: python kaka.py --voz)
"""
import math
import sys

from PIL import Image, ImageDraw

from generar_ads import put, ease
from buenfin_2da50 import white, pill, RED
from buenfin_logo import jersey
import reels_ideas as ri
from tiktok_serie import W, bg, glow_under, pixelate, big, cap

GOLD = ri.GOLD
DARK = (14, 14, 18)
# Ganadores del Balón de Oro 2008-2017
YEARS = [(2008, "CRISTIANO"), (2009, "MESSI"), (2010, "MESSI"), (2011, "MESSI"), (2012, "MESSI"),
         (2013, "CRISTIANO"), (2014, "CRISTIANO"), (2015, "MESSI"), (2016, "CRISTIANO"), (2017, "CRISTIANO")]


def ball(d):
    """Balón dorado dibujado (círculo con brillo y costuras)."""
    s = 2
    im = Image.new("RGBA", (d * s, d * s), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse([0, 0, d * s - 1, d * s - 1], fill=GOLD + (255,))
    dr.ellipse([d * s * 0.16, d * s * 0.1, d * s * 0.5, d * s * 0.38], fill=(255, 236, 170, 255))
    cx = cy = d * s / 2
    r = d * s * 0.2
    pts = [(cx + r * math.cos(math.radians(a - 90)), cy + r * math.sin(math.radians(a - 90))) for a in range(0, 360, 72)]
    dr.polygon(pts, fill=(150, 110, 30, 255))
    for x, y in pts:
        dr.line([(x, y), (cx + (x - cx) * 2.4, cy + (y - cy) * 2.4)], fill=(150, 110, 30, 255), width=6 * s)
    return im.resize((d, d), Image.LANCZOS)


def chip(year, name, w=440, h=96):
    s = 2
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, w * s - 1, h * s - 1], 22 * s, fill=(28, 28, 34, 255), outline=RED + (255,), width=3 * s)
    im = im.resize((w, h), Image.LANCZOS)
    put(im, white(str(year), 52, 0.02, "Anton.ttf", GOLD), 100, h / 2)
    put(im, white(name, 46, 0.03, "Anton.ttf"), 290, h / 2)
    return im


def build():
    B = bg()
    J = jersey("kaka.png", 860, 0)
    Js = jersey("kaka.png", 560, 0)
    sc = []

    t10 = white("10 AÑOS", 190, 0.03, "Anton.ttf", RED)

    def s_hook(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1100)
        put(c, pixelate(J, 16), W / 2, 1100, scale=0.96 + 0.05 * lt / dur)
        put(c, big("???", 200), W / 2, 1100, alpha=ease(lt, 0.3, 0.2))
        put(c, t10, W / 2, 600, alpha=ease(lt, 0.9, 0.2), scale=1.2 - 0.2 * ease(lt, 0.9, 0.25))
        return c
    sc.append((3.0, s_hook, ["esta jersey tiene algo", "que ninguna otra tuvo", "en diez años"],
               "Esta jersey tiene algo que ninguna otra tuvo en diez años."))

    pl = pill("AC MILAN 06/07 · KAKÁ", 56)

    def s_reveal(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1100)
        cells = int(16 + 500 * ease(lt, 0.0, 0.5) ** 2)
        put(c, J if cells > 380 else pixelate(J, cells), W / 2, 1100, scale=0.98 + 0.05 * lt / dur)
        put(c, pl, W / 2, 1660, alpha=ease(lt, 0.5, 0.2))
        return c
    sc.append((2.6, s_reveal, ["es la del Milan 06/07", "la de Kaká"], "Es la del Milan cero seis cero siete. La de Kaká."))

    ch = white("CAMPEÓN DE CHAMPIONS", 96, 0.02, "Anton.ttf")
    yr = white("2007", 150, 0.03, "Anton.ttf", GOLD)
    mas = white("Y ALGO MÁS…", 110, 0.03, "Anton.ttf", RED)

    def s_ucl(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1200)
        put(c, Js, W / 2, 1260, scale=1.0 + 0.04 * lt / dur)
        put(c, ch, W / 2, 560, alpha=ease(lt, 0, 0.2))
        put(c, yr, W / 2, 710, alpha=ease(lt, 0.2, 0.2))
        put(c, mas, W / 2, 1640, alpha=ease(lt, 1.4, 0.2), scale=1.15 - 0.15 * ease(lt, 1.4, 0.25))
        return c
    sc.append((2.8, s_ucl, ["esa temporada", "ganó la Champions…", "y algo más"],
               "Esa temporada ganó la Champions... y algo más."))

    bo = white("BALÓN DE ORO", 150, 0.03, "Anton.ttf", GOLD)
    bl = ball(300)

    def s_gold(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1150, 560, GOLD, 90)
        put(c, Js, W / 2, 1300, scale=1.0 + 0.04 * lt / dur)
        put(c, bl.rotate(-40 * lt, Image.BICUBIC), W / 2 + 290, 1030, alpha=ease(lt, 0.2, 0.2),
            scale=0.5 + 0.5 * ease(lt, 0.2, 0.4))
        put(c, bo, W / 2, 570, alpha=ease(lt, 0, 0.15), scale=1.25 - 0.25 * ease(lt, 0, 0.3))
        put(c, yr, W / 2, 740, alpha=ease(lt, 0.3, 0.2))
        return c
    sc.append((2.6, s_gold, ["el Balón de Oro", "2007"], "El Balón de Oro dos mil siete."))

    chips = [chip(y, n) for y, n in YEARS]
    tit = white("LOS 10 AÑOS SIGUIENTES", 84, 0.02, "Anton.ttf")

    def s_years(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1000, 520)
        put(c, tit, W / 2, 520, alpha=ease(lt, 0, 0.2))
        for i, im in enumerate(chips):
            col, row = i // 5, i % 5
            x = W / 2 - 235 + col * 470
            y = 660 + row * 120
            put(c, im, x, y, alpha=ease(lt, 0.25 + 0.22 * i, 0.15))
        put(c, Js, W / 2, 1500, scale=0.62, alpha=ease(lt, 2.6, 0.25))
        return c
    sc.append((4.0, s_years, ["después de él", "durante diez años", "solo Messi o Cristiano", "lo ganaron"],
               "Después de él, durante diez años, solo lo ganaron Messi o Cristiano."))

    q = white("¿LA TENDRÍAS?", 130, 0.03, "Anton.ttf")
    pr = pill("$800 · ENVÍO GRATIS", 56)
    lk = cap("link en el perfil")

    def s_cta(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1050)
        put(c, J, W / 2, 1110, scale=0.82 + 0.04 * lt / dur)
        put(c, q, W / 2, 560, alpha=ease(lt, 0, 0.2))
        put(c, pr, W / 2, 1640, alpha=ease(lt, 0.5, 0.2))
        put(c, lk, W / 2, 1760, alpha=ease(lt, 0.9, 0.2))
        return c
    sc.append((3.2, s_cta, [], "¿La tendrías? Link en el perfil."))
    return sc


ri.REELS["kaka"] = build

if __name__ == "__main__":
    if sys.argv[1:2] == ["--voz"]:
        ri.voz(["kaka"])
    else:
        ri.render("kaka")
