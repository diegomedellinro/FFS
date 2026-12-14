"""3 TikToks con formatos de interacción (comentarios/compartidos), sin voz.

  adivina  - "Adivina la jersey por el detalle": zoom, cuenta 3-2-1 y revelación (4 rondas)
  esto     - "Esto o esto": 5 duelos rápidos, comenta tu marcador
  ruleta   - "Deja que la ruleta arme tu 3x2": 3 rodillos de jerseys -> 3 por $1,600

Solo usa recortes de productos de la tienda. Uso: python3 tiktok_viral.py [nombre]
"""
import math
import os
import sys
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, ease
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import red, white, pill, RED, WHITE
import tiktok_dic
from tiktok_dic import W, H, WEB, bg, pop, slide

OUT = g.HERE + "out/tiktok_viral/"
DARK = (20, 20, 24)


def cta(c, lt, t0=0.0, line="3 JERSEYS POR $1,600"):
    slide(c, pill(line, 58), W / 2, 1440, lt, t0)
    slide(c, pill(WEB, 46, WHITE, DARK), W / 2, 1560, lt, t0 + 0.5)
    slide(c, white("ENVÍO GRATIS A TODO MÉXICO", 34, 0.1, "MontB.ttf"), W / 2, 1665, lt, t0 + 1.0)


# ---------------------------------------------------------------- adivina
ROUNDS = [  # archivo, nombre, recorte (fracciones x0,y0,x1,y1)
    ("kaka.png", ("AC MILAN 06/07", "KAKÁ 22"), (0.10, 0.30, 0.44, 0.54)),
    ("mu0708.png", ("MAN UNITED 07/08", "MANGA LARGA"), (0.35, 0.10, 0.65, 0.33)),
    ("cl_fcb_0809.png", ("BARÇA 08/09", "LA DEL TRIPLETE"), (0.20, 0.32, 0.52, 0.56)),
    ("encargo/toluca99.png", ("TOLUCA 99/00", "CARDOZO 9"), (0.25, 0.25, 0.60, 0.52)),
]


def zoom_card(fname, box, size=780):
    im = Image.open(g.SRC + fname).convert("RGBA")
    w, h = im.size
    crop = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    s = max(crop.size)
    sq = Image.new("RGBA", (s, s), (235, 235, 238, 255))
    sq.alpha_composite(crop, ((s - crop.width) // 2, (s - crop.height) // 2))
    sq = sq.resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], 46, fill=255)
    out = Image.new("RGBA", (size + 16, size + 16), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, size + 15, size + 15], 52, fill=RED + (255,))
    sq.putalpha(m)
    out.alpha_composite(sq, (8, 8))
    return out


def v_adivina():
    B = bg()
    intro = 2.4
    rd = 4.2
    cards = [(zoom_card(f, box), jersey(f, 760, 0), n) for f, n, box in ROUNDS]
    digits = {n: red(str(n), 200, 0) for n in (3, 2, 1)}
    total = intro + rd * len(ROUNDS) + 4.0

    def f(t):
        c = B.copy()
        if t < intro:
            put(c, white("ADIVINA", 200, 0.01), W / 2, 640)
            pop(c, red("LA JERSEY", 190, 0.01), W / 2, 860, t, 0.1)
            slide(c, pill("SOLO CON EL DETALLE", 60, WHITE, DARK), W / 2, 1070, t, 0.5)
            slide(c, white("SI ADIVINAS LAS 4 ERES LEYENDA", 50, 0.03), W / 2, 1220, t, 1.0)
            return c
        k = int((t - intro) // rd)
        if k < len(ROUNDS):
            lt = t - intro - k * rd
            card, full, (n1, n2) = cards[k]
            put(c, white(f"RONDA {k + 1}/4", 70, 0.05), W / 2, 230)
            if lt < 2.6:
                pop(c, card, W / 2, 900, lt, 0.0, 0.35)
                n = 3 - int(min(2, max(0, lt - 0.5) // 0.7))
                if lt > 0.5:
                    put(c, digits[n], W / 2, 1520, scale=1.0 + 0.25 * (1 - ((lt - 0.5) % 0.7) / 0.7))
                put(c, white("¿CUÁL ES?", 90, 0.02), W / 2, 380)
            else:
                rl = lt - 2.6
                pop(c, full, W / 2, 870, rl, 0.0, 0.35)
                slide(c, red(n1, 110, 0.01), W / 2, 1420, rl, 0.15)
                slide(c, white(n2, 64, 0.04), W / 2, 1560, rl, 0.3)
            return c
        lt = t - intro - rd * len(ROUNDS)
        pop(c, badge(200), W / 2, 330, lt, 0.0, 0.5)
        slide(c, white("¿CUÁNTAS", 170, 0.01), W / 2, 620, lt, 0.2)
        slide(c, red("ADIVINASTE?", 170, 0.01), W / 2, 810, lt, 0.4)
        slide(c, white("COMENTA TU RESULTADO", 56, 0.04), W / 2, 1000, lt, 0.7)
        slide(c, white("TODAS ESTÁN EN LA TIENDA", 56, 0.04), W / 2, 1220, lt, 1.0)
        cta(c, lt, 1.3)
        return c
    return f, total


# ---------------------------------------------------------------- esto o esto
DUELS = [
    ("cl_rm_1718ls.png", "MADRID 17/18", "cl_fcb_0809.png", "BARÇA 08/09"),
    ("kaka.png", "MILAN 06/07", "mu0708.png", "UNITED 07/08"),
    ("america110.png", "AMÉRICA 110", "chivas3.png", "CHIVAS 3RA"),
    ("arg06.png", "ARGENTINA 06", "arg_last.png", "ARG. LAST DANCE"),
    ("encargo/toluca99.png", "TOLUCA 99/00", "encargo/cruzazul.png", "CRUZ AZUL 26/27"),
]


def v_esto():
    B = bg()
    intro, dd = 2.2, 2.4
    duels = [(jersey(a, 430, -4), white(na, 58, 0.03), jersey(b, 430, 4), white(nb, 58, 0.03)) for a, na, b, nb in DUELS]
    one, two = pill("1", 80), pill("2", 80, WHITE, DARK)
    o = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
    ImageDraw.Draw(o).ellipse([0, 0, 149, 149], fill=WHITE + (255,))
    ot = red("O", 90, 0)
    o.alpha_composite(ot, ((150 - ot.width) // 2, (150 - ot.height) // 2))
    total = intro + dd * len(DUELS) + 4.0

    def f(t):
        c = B.copy()
        if t < intro:
            put(c, white("ESTO", 230, 0.01), W / 2, 640)
            pop(c, red("O ESTO", 230, 0.01), W / 2, 900, t, 0.1)
            slide(c, pill("SOLO PUEDES ELEGIR UNA", 60, WHITE, DARK), W / 2, 1140, t, 0.5)
            slide(c, white("ANOTA TUS RESPUESTAS", 54, 0.04), W / 2, 1290, t, 0.9)
            return c
        k = int((t - intro) // dd)
        if k < len(DUELS):
            lt = t - intro - k * dd
            ja, na, jb, nb = duels[k]
            put(c, white(f"{k + 1}/5", 70, 0.05), W / 2, 220)
            slide(c, ja, W / 2, 570, lt, 0.0, dx=-260, dy=0, dur=0.3)
            slide(c, jb, W / 2, 1330, lt, 0.05, dx=260, dy=0, dur=0.3)
            put(c, one, 150, 450)
            put(c, two, W - 150, 1210)
            slide(c, na, W / 2, 870, lt, 0.2, dur=0.25)
            slide(c, nb, W / 2, 1640, lt, 0.25, dur=0.25)
            pop(c, o, W / 2, 985, lt, 0.3, 0.3)
            return c
        lt = t - intro - dd * len(DUELS)
        pop(c, badge(200), W / 2, 330, lt, 0.0, 0.5)
        slide(c, white("COMENTA TU", 150, 0.01), W / 2, 600, lt, 0.2)
        slide(c, red("COMBINACIÓN", 150, 0.01), W / 2, 770, lt, 0.4)
        slide(c, pill("EJ: 1 - 2 - 1 - 1 - 2", 64, WHITE, DARK), W / 2, 960, lt, 0.7)
        slide(c, white("¿ALGUIEN TIENE LA MISMA QUE TÚ?", 50, 0.04), W / 2, 1110, lt, 1.0)
        cta(c, lt, 1.3)
        return c
    return f, total


# ---------------------------------------------------------------- ruleta
REEL = ["cl_rm_1718ls.png", "kaka.png", "america110.png", "arg_last.png", "mu0708.png", "chivas3.png",
        "cl_fcb_0809.png", "encargo/toluca99.png", "mex_gold.png", "encargo/cruzazul.png", "bayern.png", "arg06.png"]
STOPS = [2, 0, 7]  # índices donde para cada rodillo: América 110, Madrid 17/18, Toluca 99


def v_ruleta():
    B = bg()
    cell = 330
    thumbs = [jersey(f, 225, 0) for f in REEL]
    n = len(thumbs)
    xs = [W / 2 - 340, W / 2, W / 2 + 340]
    cy = 960
    stop_t = [4.2, 5.2, 6.2]
    total = 11.5

    def reel_pos(i, t):
        # posición (en celdas) del rodillo i: gira rápido y frena con ease-out hasta el índice STOPS[i]
        start = 1.3
        if t < start:
            return 0.0
        T = stop_t[i] - start
        final = 4 * n + STOPS[i] + i * n
        u = min(1.0, (t - start) / T)
        return final * (1 - (1 - u) ** 3)

    frame = Image.new("RGBA", (1000, cell + 40), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle([0, 0, 999, cell + 39], 40, outline=RED + (255,), width=8)

    def f(t):
        c = B.copy()
        put(c, white("DEJA QUE LA RULETA", 92, 0.02), W / 2, 300)
        put(c, red("ARME TU 3X2", 150, 0.01), W / 2, 450)
        if t > 1.0:
            wh = cell + 40
            tall = Image.new("RGBA", (1000, wh + 4 * cell), (12, 12, 16, 235))  # margen arriba/abajo
            for i in range(3):
                p = reel_pos(i, t)
                base = int(math.floor(p))
                frac = p - base
                for d in (-1, 0, 1, 2):
                    th = thumbs[(base + d) % n]
                    y = 2 * cell + wh / 2 + (d - frac) * cell
                    x = xs[i] - (W / 2 - 500)
                    tall.alpha_composite(th, (int(x - th.width / 2), int(y - th.height / 2)))
            win = tall.crop((0, 2 * cell, 1000, 2 * cell + wh))
            m = Image.new("L", win.size, 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, 999, wh - 1], 40, fill=255)
            win.putalpha(m)
            put(c, win, W / 2, cy, alpha=min(1, ease(t, 1.0, 0.3)))
            put(c, frame, W / 2, cy, alpha=min(1, ease(t, 1.0, 0.3)))
        if t < 6.4:
            if t > 1.3:
                put(c, white("GIRANDO...", 70, 0.06), W / 2, 1290, alpha=0.6 + 0.4 * abs(math.sin(t * 5)))
        else:
            lt = t - 6.4
            pop(c, pill("¡TE TOCARON ESTAS 3!", 64), W / 2, 1270, lt, 0.0)
            slide(c, white("AMÉRICA 110 · MADRID 17/18 · TOLUCA 99", 42, 0.03), W / 2, 1380, lt, 0.4)
            slide(c, pill("3 JERSEYS POR $1,600", 64), W / 2, 1510, lt, 1.0)
            slide(c, pill(WEB, 46, WHITE, DARK), W / 2, 1630, lt, 1.5)
            slide(c, white("COMENTA QUÉ TE SALIÓ A TI", 46, 0.05), W / 2, 1740, lt, 2.2)
        return c
    return f, total


VIDEOS = {"adivina": v_adivina, "esto": v_esto, "ruleta": v_ruleta}

if __name__ == "__main__":
    tiktok_dic.OUT = OUT
    tiktok_dic.VIDEOS = VIDEOS
    os.makedirs(OUT, exist_ok=True)
    for name in (sys.argv[1:] or VIDEOS):
        tiktok_dic.render(name)
