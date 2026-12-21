"""Reels para IG y TikTok (estilo de la serie: fondo negro con brillo rojo, subtítulos en cursiva).

  raras  - "5 jerseys que casi nadie tiene" (top 5 retros de la tienda, cuenta regresiva)
  papa   - "¿Cuál le regalarías a tu papá?" (por tipo de papá + tarjeta de regalo al final)
  novio  - "¿Cuál le regalarías a tu novio?" (mismo formato; el más visto de la competencia)

Sin promesas de fecha de entrega. Precios reales: jerseys $800 MXN, tarjeta $500 / $800 / $1,500.
Uso: python3 reels_ideas.py [raras papa]        (voz: python reels_ideas.py --voz raras papa)
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

import generar_ads as g
from generar_ads import put, ease
from buenfin_logo import jersey
from buenfin_2da50 import white, pill, RED
import tiktok_serie as ts
from tiktok_serie import W, H, FPS, bg, cap, big, pixelate, glow_under, CAP_Y

OUT = g.HERE + "out/reels_ideas/"
GOLD = (233, 190, 72)


def gift_card(w=900):
    im = Image.open(g.HERE + "out/meta_reyes/tarjeta-producto.jpg").convert("RGB")
    im = im.crop((106, 296, 1094, 904))
    h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 34, fill=255)
    im.putalpha(m)
    return im


def make(scenes):
    """scenes = [(dur, fn(lt, dur) -> canvas, [subtítulos], voz)] -> (f(t), total)."""
    caps = {s: cap(s) for _, _, cl, _ in scenes for s in cl}
    starts, t = [], 0.0
    for d, *_ in scenes:
        starts.append(t)
        t += d

    def f(t):
        i = max(k for k, s in enumerate(starts) if s <= t)
        d, fn, cl, _ = scenes[i]
        lt = t - starts[i]
        c = fn(lt, d)
        if cl:
            j = min(len(cl) - 1, int(lt / (d / len(cl))))
            lj = lt - j * d / len(cl)
            put(c, caps[cl[j]], W / 2, CAP_Y, alpha=ease(lj, 0, 0.1))
        return c
    return f, t


# ------------------------------------------------------------------ idea 2: 5 que casi nadie tiene
TOP = [  # (n, recorte, nombre en la pastilla, subtítulos, voz)
    (5, "cl_rm_0910.png", "REAL MADRID 09/10", ["la 09/10", "la primera de Cristiano"],
     "Cinco. La 09/10, la primera de Cristiano."),
    (4, "encargo/toluca99.png", "TOLUCA 99/00", ["Toluca 99/00", "la era de Cardozo"],
     "Cuatro. Toluca 99/00, la era de Cardozo."),
    (3, "rm1415_third_ls.png", "REAL MADRID 14/15", ["la del dragón", "tercera 14/15"],
     "Tres. La del dragón, tercera 14/15."),
    (2, "cl_rm_1718ls.png", "REAL MADRID 17/18", ["la 17/18", "de la final de Kiev"],
     "Dos. La 17/18, de la final de Kiev."),
    (1, "kaka.png", "AC MILAN 06/07", ["Milan 06/07", "el Balón de Oro de Kaká"],
     "Milan 06/07, el Balón de Oro de Kaká."),
]


def raras():
    B = bg()
    js = {f: jersey(f, 820, 0) for _, f, *_ in TOP}
    sm = {f: jersey(f, 300, 0) for _, f, *_ in TOP}
    sc = []

    def s_hook(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1100, 520)
        pos = [(W / 2 - 300, 850), (W / 2, 850), (W / 2 + 300, 850), (W / 2 - 160, 1180), (W / 2 + 160, 1180)]
        for i, (_, f, *_) in enumerate(TOP):
            put(c, pixelate(sm[f], 14), *pos[i], alpha=ease(lt, 0.08 * i, 0.2), scale=0.88 + 0.03 * lt / dur)
        put(c, white("???", 120, 0.05, "Anton.ttf", RED), W / 2, 1600, alpha=ease(lt, 0.8, 0.2))
        return c
    sc.append((2.6, s_hook, ["5 jerseys", "que casi nadie tiene"], "Cinco jerseys que casi nadie tiene."))

    def item(n, f, name):
        num = white(f"#{n}", 230, 0.0, "Anton.ttf", RED)
        pl = pill(name, 54)

        def fn(lt, dur):
            c = B.copy()
            put(c, num, W / 2, 620, alpha=ease(lt, 0, 0.12), scale=1.2 - 0.2 * ease(lt, 0, 0.25))
            glow_under(c, W / 2, 1150)
            cells = int(16 + 500 * ease(lt, 0.15, 0.45) ** 2)
            im = js[f] if cells > 380 else pixelate(js[f], cells)
            put(c, im, W / 2, 1150, scale=0.98 + 0.05 * lt / dur)
            put(c, pl, W / 2, 1690, alpha=ease(lt, 0.5, 0.2))
            return c
        return fn

    for n, f, name, cl, voz in TOP:
        if n == 1:
            def s_tease(lt, dur, f=f):
                c = B.copy()
                glow_under(c, W / 2, 1150)
                put(c, big("#1", 260), W / 2, 560, alpha=ease(lt, 0, 0.15))
                put(c, pixelate(js[f], 18), W / 2, 1200, scale=1.0 + 0.04 * lt / dur)
                return c
            sc.append((1.8, s_tease, ["y la número 1…"], "Y la número uno..."))
        sc.append((3.4 if n in (5, 1) else 3.0, item(n, f, name), cl, voz))

    row = [sm[f] for _, f, *_ in TOP]
    pr = pill("$800 C/U · ENVÍO GRATIS", 52)

    def s_cta(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1000, 520)
        for i, j in enumerate(row):
            x = W / 2 + (i - 2) * 200
            put(c, j, x, 1000 + (0 if i % 2 else -40), scale=0.75, alpha=ease(lt, 0.06 * i, 0.2))
        put(c, pr, W / 2, 1400, alpha=ease(lt, 0.5, 0.2))
        put(c, white("COMENTA CUÁL TIENES", 64, 0.03, "Anton.ttf"), W / 2, 1580, alpha=ease(lt, 0.9, 0.2))
        return c
    sc.append((4.0, s_cta, ["¿cuál tienes tú?", "todas a $800", "link en el perfil"],
               "¿Cuál tienes tú? Todas a $800. Link en el perfil."))
    return sc


# ------------------------------------------------------------------ idea 3: regalo para papá
PAPAS = [  # (recorte, subtítulos, pastilla, voz)
    ("cl_rm_1718ls.png", ["si es madridista", "la de Cristiano"], "REAL MADRID 17/18",
     "Si es madridista: la de Cristiano."),
    ("encargo/chivas.png", ["si es del Rebaño", "la nueva de Chivas"], "CHIVAS 26/27",
     "Si es del Rebaño: la nueva de Chivas."),
    ("america110.png", ["si es americanista", "la del 110 aniversario"], "AMÉRICA 110 AÑOS",
     "Si es americanista: la del 110 aniversario."),
    ("kaka.png", ["de la vieja escuela", "la Milan de Kaká"], "AC MILAN 06/07",
     "Vieja escuela: la Milan de Kaká."),
]


def regalo(ITEMS, quien, label):
    B = bg()
    js = {f: jersey(f, 860, 0) for f, *_ in ITEMS}
    sm = {f: jersey(f, 380, 0) for f, *_ in ITEMS}
    sc = []

    def s_hook(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1100, 520)
        xs = [W / 2 - 300, W / 2 - 100, W / 2 + 100, W / 2 + 300]
        for i, (f, *_) in enumerate(ITEMS):
            put(c, sm[f], xs[i], 1080 + (i % 2) * 90, alpha=ease(lt, 0.1 * i, 0.2), scale=1.0 + 0.04 * lt / dur)
        put(c, white(label, 110, 0.04, "Anton.ttf", RED), W / 2, 1620, alpha=ease(lt, 0.7, 0.2))
        return c
    sc.append((2.6, s_hook, ["¿cuál le regalarías", f"a tu {quien}?"], f"¿Cuál le regalarías a tu {quien}?"))

    def item(f, name):
        pl = pill(name, 56)

        def fn(lt, dur):
            c = B.copy()
            glow_under(c, W / 2, 1100)
            k = ease(lt, 0, 0.3)
            put(c, js[f], W / 2 + 300 * (1 - k), 1100, alpha=k, scale=0.98 + 0.05 * lt / dur)
            put(c, pl, W / 2, 1690, alpha=ease(lt, 0.45, 0.2))
            return c
        return fn

    for f, cl, name, voz in ITEMS:
        sc.append((3.0, item(f, name), cl, voz))

    gc = gift_card(900)
    prices = pill("$500 · $800 · $1,500", 56)

    def s_gift(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1050)
        k = ease(lt, 0, 0.35)
        put(c, gc, W / 2, 1050 + 300 * (1 - k), alpha=k, scale=0.97 + 0.05 * lt / dur)
        put(c, prices, W / 2, 1520, alpha=ease(lt, 0.6, 0.2))
        put(c, white("ÉL ELIGE SU JERSEY", 64, 0.03, "Anton.ttf"), W / 2, 1680, alpha=ease(lt, 1.0, 0.2))
        return c
    sc.append((3.6, s_gift, ["¿no sabes su talla?", "mejor la tarjeta de regalo"],
               "¿No sabes su talla? Mejor la tarjeta de regalo."))

    row = [sm[f] for f, *_ in ITEMS]
    pr = pill("$800 · ENVÍO GRATIS", 52)

    def s_cta(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1000, 520)
        for i, j in enumerate(row):
            put(c, j, W / 2 + (i - 1.5) * 240, 1000, scale=0.72, alpha=ease(lt, 0.06 * i, 0.2))
        put(c, pr, W / 2, 1380, alpha=ease(lt, 0.4, 0.2))
        put(c, white("COMENTA CUÁL ELEGIRÍAS", 62, 0.03, "Anton.ttf"), W / 2, 1560, alpha=ease(lt, 0.8, 0.2))
        return c
    sc.append((3.4, s_cta, ["comenta cuál", "link en el perfil"], "Coméntalo. Link en el perfil."))
    return sc


NOVIO = [
    ("cl_rm_1718ls.png", ["si es de Cristiano", "la 17/18 de Kiev"], "REAL MADRID 17/18",
     "Si es de Cristiano: la 17/18 de Kiev."),
    ("arg_last.png", ["si es de Messi", "la Last Dance"], "ARGENTINA LAST DANCE",
     "Si es de Messi: la Last Dance."),
    ("encargo/chivas.png", ["si es del Rebaño", "la nueva de Chivas"], "CHIVAS 26/27",
     "Si es del Rebaño: la nueva de Chivas."),
    ("america110.png", ["si es americanista", "la del 110 aniversario"], "AMÉRICA 110 AÑOS",
     "Si es americanista: la del 110 aniversario."),
]

# ------------------------------------------------------------------ tarjeta de regalo (regalo de último momento)
VARIAS = ["arsenal.png", "chivas_away26.png", "arg06.png", "bayern.png", "america110.png", "psg4.png", "mu0708.png", "zidane98.png"]


def tarjeta():
    B = bg()
    gc = gift_card(900)
    gcs = gift_card(620)
    js = {f: jersey(f, 760, 0) for f in VARIAS}
    sm = {f: jersey(f, 300, 0) for f in VARIAS[:5]}
    sc = []

    def s_hook(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1100, 520)
        for i, f in enumerate(VARIAS[:5]):
            x = W / 2 + (i - 2) * 190
            put(c, pixelate(sm[f], 14), x, 1050 + (i % 2) * 70, alpha=ease(lt, 0.08 * i, 0.2), scale=0.9)
        put(c, white("¿NO LLEGA?", 150, 0.03, "Anton.ttf", RED), W / 2, 1520, alpha=ease(lt, 0.6, 0.2),
            scale=1.15 - 0.15 * ease(lt, 0.6, 0.25))
        return c
    sc.append((2.6, s_hook, ["¿tu regalo", "no llega a tiempo?"], "¿Tu regalo no llega a tiempo?"))

    sub = white("LLEGA A TU CORREO AL INSTANTE", 58, 0.03, "Anton.ttf")

    def s_card(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1050)
        k = ease(lt, 0, 0.35)
        put(c, gc, W / 2, 1050 + 300 * (1 - k), alpha=k, scale=0.97 + 0.05 * lt / dur)
        put(c, sub, W / 2, 1560, alpha=ease(lt, 0.7, 0.2))
        return c
    sc.append((3.4, s_card, ["regala la tarjeta", "llega al instante"], "Regala la tarjeta de regalo: llega al instante."))

    pills = [pill(p, 110) for p in ("$500", "$800", "$1,500")]

    def s_prices(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1050)
        put(c, gcs, W / 2, 760, alpha=0.9)
        for i, p in enumerate(pills):
            put(c, p, W / 2, 1180 + i * 190, alpha=ease(lt, 0.15 + 0.45 * i, 0.15),
                scale=1.2 - 0.2 * ease(lt, 0.15 + 0.45 * i, 0.2))
        return c
    sc.append((3.0, s_prices, ["de $500, $800", "o $1,500"], "De quinientos, ochocientos o mil quinientos pesos."))

    pl = pill("ELIGE SU JERSEY Y SU TALLA", 54)

    def s_elige(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1100)
        f = VARIAS[min(len(VARIAS) - 1, int(lt / (dur / len(VARIAS))))]
        put(c, js[f], W / 2, 1100, scale=1.0 + 0.03 * ((lt * 2.5) % 1))
        put(c, pl, W / 2, 1690, alpha=ease(lt, 0.2, 0.2))
        return c
    sc.append((3.4, s_elige, ["elige su jersey", "y su talla"], "Que elija su jersey y su talla."))

    def s_cta(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 900, 520)
        put(c, gcs, W / 2, 900, alpha=ease(lt, 0, 0.2))
        put(c, white("TARJETA DE REGALO", 96, 0.03, "Anton.ttf", RED), W / 2, 1300, alpha=ease(lt, 0.3, 0.2))
        put(c, white("LINK EN EL PERFIL", 64, 0.05, "Anton.ttf"), W / 2, 1450, alpha=ease(lt, 0.6, 0.2))
        return c
    sc.append((3.0, s_cta, ["link en el perfil"], "Link en el perfil."))
    return sc


# ------------------------------------------------------------------ 26 dic: ¿cuál te hubiera gustado que te regalaran?
REGALARON = [  # (recorte, pastilla, subtítulos, voz)
    ("nuevas_dic/como.png", "COMO 1907 · LOCAL 26/27", ["¿la del Como?"], "¿La del Como?"),
    ("nuevas_dic/norway.png", "NORUEGA · MUNDIAL 2026", ["¿la de Noruega", "del Mundial?"], "¿La de Noruega del Mundial?"),
    ("nuevas_dic/chivas4.png", "CHIVAS · CUARTA 26/27", ["¿la verde de Chivas?"], "¿La verde de Chivas?"),
    ("cl_fcb_home26.png", "BARCELONA · LOCAL 26/27", ["¿o la nueva del Barça?"], "¿O la nueva del Barça?"),
]


def regalaron():
    B = bg()
    js = {f: jersey(f, 860, 0) for f, *_ in REGALARON}
    sm = {f: jersey(f, 330, 0) for f, *_ in REGALARON}
    sc = []

    def s_hook(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1100, 520)
        for i, (f, *_) in enumerate(REGALARON):
            x, y = W / 2 + (-1 if i % 2 == 0 else 1) * 210, 900 + (i // 2) * 380
            put(c, pixelate(sm[f], 14), x, y, alpha=ease(lt, 0.08 * i, 0.2), scale=0.95 + 0.04 * lt / dur)
        put(c, white("???", 120, 0.05, "Anton.ttf", RED), W / 2, 1640, alpha=ease(lt, 0.8, 0.2))
        return c
    sc.append((2.8, s_hook, ["¿cuál te hubiera gustado", "que te regalaran?"], "¿Cuál te hubiera gustado que te regalaran?"))

    def item(n, f, name):
        num = white(str(n), 200, 0.0, "Anton.ttf", RED)
        pl = pill(name, 52)

        def fn(lt, dur):
            c = B.copy()
            put(c, num, W / 2, 600, alpha=ease(lt, 0, 0.12), scale=1.2 - 0.2 * ease(lt, 0, 0.25))
            glow_under(c, W / 2, 1150)
            k = ease(lt, 0, 0.3)
            put(c, js[f], W / 2 + 300 * (1 - k), 1150, alpha=k, scale=0.98 + 0.05 * lt / dur)
            put(c, pl, W / 2, 1700, alpha=ease(lt, 0.4, 0.2))
            return c
        return fn

    for n, (f, name, cl, voz) in enumerate(REGALARON, 1):
        sc.append((2.6, item(n, f, name), cl, voz))

    tag = pill("3X2 HASTA EL 31 DIC · ENVÍO GRATIS", 46)

    def s_cta(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1000, 520)
        for i, (f, *_) in enumerate(REGALARON):
            x = W / 2 + (i - 1.5) * 235
            put(c, sm[f], x, 980, scale=0.7, alpha=ease(lt, 0.06 * i, 0.2))
            put(c, white(str(i + 1), 80, 0.0, "Anton.ttf", RED), x, 1170, alpha=ease(lt, 0.06 * i, 0.2))
        put(c, white("COMENTA EL NÚMERO", 84, 0.03, "Anton.ttf"), W / 2, 1400, alpha=ease(lt, 0.4, 0.2))
        put(c, tag, W / 2, 1560, alpha=ease(lt, 0.8, 0.2))
        return c
    sc.append((3.4, s_cta, ["comenta el número", "link en el perfil"], "Comenta el número. Link en el perfil."))
    return sc


# ------------------------------------------------------------------ 27 dic: top 5 más vendidas de 2026 (datos reales de Shopify)
def photo_card(name, h, border=14):
    im = Image.open(g.SRC + name).convert("RGB")
    w = round(im.width * h / im.height)
    im = im.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=255)
    im.putalpha(m)
    out = Image.new("RGBA", (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 44, fill=RED + (255,))
    out.alpha_composite(im, (border, border))
    return out


# Ranking por piezas vendidas del 1 ene al 20 dic 2026 (empate en piezas: desempata el número de pedidos).
TOP_VENTAS = [  # (n, [recortes], pastilla, subtítulos, voz)
    (5, ["arg_last.png", "rm_home26_v2.png"], "EMPATE: ARGENTINA LAST DANCE · MADRID LOCAL 26/27",
     ["empate:", "la Last Dance y la del Madrid"], "Cinco: empate, la Last Dance y la del Madrid."),
    (4, ["barca_black.jpg"], "BARCELONA NEGRA · EDICIÓN ESPECIAL", ["la negra del Barça", "edición especial"],
     "Cuatro: la negra especial del Barça."),
    (3, ["barca_away.png"], "BARCELONA VISITANTE 26/27", ["la visitante del Barça"], "Tres: la visitante del Barça."),
    (2, ["cl_rm_away26.png"], "REAL MADRID VISITANTE 26/27", ["la verde del Madrid"], "Dos: la verde del Madrid."),
    (1, ["cl_rm_1718ls.png"], "REAL MADRID 17/18 · MANGA LARGA", ["la 17/18 de Cristiano", "manga larga"],
     "Y la número uno: la diecisiete dieciocho de Cristiano."),
]


def top5():
    B = bg()
    big_ = {}
    for _, fs, *_ in TOP_VENTAS:
        for f in fs:
            if f.endswith(".jpg"):
                big_[f] = photo_card(f, 760)
            else:
                big_[f] = jersey(f, 820 if len(fs) == 1 else 560, 0)
    sm = {f: (photo_card(f, 280) if f.endswith(".jpg") else jersey(f, 300, 0)) for _, fs, *_ in TOP_VENTAS for f in fs}
    sc = []

    def s_hook(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1100, 520)
        allf = [f for _, fs, *_ in TOP_VENTAS for f in fs]
        pos = [(W / 2 - 300, 860), (W / 2, 860), (W / 2 + 300, 860), (W / 2 - 300, 1180), (W / 2, 1180), (W / 2 + 300, 1180)]
        for i, f in enumerate(allf):
            put(c, pixelate(sm[f], 14), *pos[i], alpha=ease(lt, 0.07 * i, 0.2), scale=0.85)
        put(c, white("TOP 5 · 2026", 120, 0.04, "Anton.ttf", RED), W / 2, 1560, alpha=ease(lt, 0.7, 0.2))
        return c
    sc.append((2.4, s_hook, ["las 5 jerseys", "más vendidas del año"], "Las cinco jerseys más vendidas del año."))

    def item(n, fs, name):
        num = white(f"#{n}", 230, 0.0, "Anton.ttf", RED)
        pl = pill(name, 40 if len(name) > 32 else 52)

        def fn(lt, dur):
            c = B.copy()
            put(c, num, W / 2, 600, alpha=ease(lt, 0, 0.12), scale=1.2 - 0.2 * ease(lt, 0, 0.25))
            glow_under(c, W / 2, 1150)
            cells = int(16 + 500 * ease(lt, 0.15, 0.45) ** 2)
            xs = [W / 2] if len(fs) == 1 else [W / 2 - 250, W / 2 + 250]
            for x, f in zip(xs, fs):
                im = big_[f] if cells > 380 else pixelate(big_[f], cells)
                put(c, im, x, 1150, scale=0.98 + 0.05 * lt / dur)
            put(c, pl, W / 2, 1700, alpha=ease(lt, 0.5, 0.2))
            return c
        return fn

    for n, fs, name, cl, voz in TOP_VENTAS:
        if n == 1:
            def s_tease(lt, dur, f=fs[0]):
                c = B.copy()
                glow_under(c, W / 2, 1150)
                put(c, big("#1", 260), W / 2, 560, alpha=ease(lt, 0, 0.15))
                put(c, pixelate(big_[f], 18), W / 2, 1200, scale=1.0 + 0.04 * lt / dur)
                return c
            sc.append((1.4, s_tease, ["y la más vendida…"], "Y la más vendida..."))
        sc.append((3.2 if n in (5, 1) else 2.6, item(n, fs, name), cl, voz))

    tag = pill("3X2 HASTA EL 31 DIC · ENVÍO GRATIS", 46)

    def s_cta(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1000, 520)
        for i, (n, fs, *_) in enumerate(reversed(TOP_VENTAS)):
            put(c, sm[fs[0]], W / 2 + (i - 2) * 200, 1000 + (0 if i % 2 else -40), scale=0.72, alpha=ease(lt, 0.06 * i, 0.2))
        put(c, white("¿CUÁL TIENES TÚ?", 90, 0.03, "Anton.ttf"), W / 2, 1400, alpha=ease(lt, 0.4, 0.2))
        put(c, tag, W / 2, 1560, alpha=ease(lt, 0.8, 0.2))
        return c
    sc.append((3.0, s_cta, ["¿cuál tienes tú?", "link en el perfil"], "¿Cuál tienes tú? Link en el perfil."))
    return sc


REELS = {"raras": raras,
         "papa": lambda: regalo(PAPAS, "papá", "PARA PAPÁ"),
         "novio": lambda: regalo(NOVIO, "novio", "PARA TU NOVIO"),
         "tarjeta": tarjeta,
         "regalaron": regalaron,
         "top5": top5}


def render(name):
    sc = REELS[name]()
    f, total = make(sc)
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}reel-{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-preset", "medium", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for k in range(int(total * FPS)):
        ff.stdin.write(f(k / FPS).convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    f(1.8).convert("RGB").save(f"{OUT}reel-{name}-portada.jpg", quality=88)
    print("ok", name, round(total, 1))
    return sc


def voz(names):
    import tiktok_voz as tv
    m = tv.load()
    for name in names:
        sc = REELS[name]()
        lines = [(d, tv.speak(v)) for d, _, _, v in sc]
        tv.narrate(m, name, lines, f"{OUT}reel-{name}.mp4", f"{OUT}reel-{name}-voz.mp4")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--voz":
        voz(args[1:] or list(REELS))
    else:
        for n in (args or REELS):
            render(n)
