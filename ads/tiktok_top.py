"""3 TikToks de los jerseys más pedidos, pensados para fans latinos en EE. UU. y México. Sin voz ni música
(el sonido en tendencia se agrega en la app de TikTok).

  top5   - "Los 5 más pedidos": cuenta regresiva #5 -> #1
  cr7    - "Las 3 eras de CR7 en el Madrid": 09/10, 14/15, 17/18 -> ¿1, 2 o 3? comenta
  ligamx - "Tu equipo de Liga MX, aunque vivas en EE. UU.": 6 equipos + pagas en dólares

Todo cuesta $800 MXN (US$41 en la tienda para EE. UU.). Solo recortes de productos de la tienda.
Uso: python3 tiktok_top.py [nombre]
"""
import os
import sys
from PIL import Image
import generar_ads as g
from generar_ads import put, ease
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import red, white, pill, RED, WHITE
import tiktok_dic
from tiktok_dic import W, H, WEB, bg, pop, slide

OUT = g.HERE + "out/tiktok_top/"
DARK = (20, 20, 24)
GOLD = (236, 190, 72)


def outro(c, lt, top="$800 MXN · US$41 C/U", mid="ENVÍO GRATIS A MÉXICO Y EE. UU."):
    pop(c, badge(260), W / 2, 470, lt, 0.0)
    slide(c, white("PÍDELA HOY", 130, 0.02), W / 2, 720, lt, 0.2)
    slide(c, pill(top, 66), W / 2, 900, lt, 0.5)
    slide(c, white(mid, 46, 0.03), W / 2, 1040, lt, 0.8)
    slide(c, white("2 POR $1,500 MXN EN JERSEYS PARTICIPANTES", 36, 0.03, "MontB.ttf"), W / 2, 1130, lt, 1.0)
    slide(c, pill(WEB, 50, WHITE, DARK), W / 2, 1290, lt, 1.2)
    slide(c, white("LINK EN EL PERFIL", 40, 0.1, "MontB.ttf"), W / 2, 1400, lt, 1.5)


# ---------------------------------------------------------------- top5
TOP = [  # (archivo, linea 1, linea 2)
    ("encargo/chivas.png", "CHIVAS", "LOCAL 26/27"),
    ("encargo/toluca99.png", "TOLUCA 99/00", "RETRO"),
    ("arg_last.png", "ARGENTINA", "MESSI LAST DANCE"),
    ("cl_rm_1718ls.png", "REAL MADRID 17/18", "MANGA LARGA · CR7"),
    ("rm_home26_v2.png", "REAL MADRID", "LOCAL 26/27"),
]


def v_top5():
    B = bg()
    intro, seg, end = 2.4, 2.3, 4.5
    js = [(jersey(f, 860, 0), a, b) for f, a, b in TOP]
    total = intro + seg * len(TOP) + end

    def f(t):
        c = B.copy()
        if t < intro:
            put(c, white("LOS 5", 230, 0.01), W / 2, 640)
            pop(c, red("MÁS PEDIDOS", 170, 0.01), W / 2, 870, t, 0.15)
            slide(c, pill("DE FOOTBALL FRENZY SHOP", 56, WHITE, DARK), W / 2, 1080, t, 0.6)
            slide(c, white("¿ADIVINAS CUÁL ES LA #1?", 58, 0.03), W / 2, 1230, t, 1.1)
            return c
        k = int((t - intro) // seg)
        if k < len(TOP):
            lt = t - intro - k * seg
            img, a, b = js[k]
            pop(c, red(f"#{5 - k}", 220, 0.01), W / 2, 260, lt, 0.0, 0.3)
            pop(c, img, W / 2, 870, lt, 0.1, 0.45)
            slide(c, white(a, 92, 0.02), W / 2, 1430, lt, 0.3)
            slide(c, pill(b, 52, WHITE, DARK), W / 2, 1560, lt, 0.45)
            slide(c, white("$800 MXN · US$41", 44, 0.05, "MontB.ttf"), W / 2, 1670, lt, 0.6)
            return c
        outro(c, t - intro - seg * len(TOP))
        return c

    return f, total


# ---------------------------------------------------------------- cr7
ERAS = [
    ("cl_rm_0910.png", "09/10", "LA PRIMERA"),
    ("rm1415_third_ls.png", "14/15", "LA DEL DRAGÓN"),
    ("cl_rm_1718ls.png", "17/18", "LA ÚLTIMA"),
]


def v_cr7():
    B = bg()
    intro, seg, vote, end = 2.6, 2.4, 4.0, 4.5
    js = [(jersey(f, 860, 0), y, n) for f, y, n in ERAS]
    small = [jersey(f, 400, 0) for f, _, _ in ERAS]
    total = intro + seg * 3 + vote + end

    def f(t):
        c = B.copy()
        if t < intro:
            put(c, white("LAS 3 ERAS", 190, 0.01), W / 2, 620)
            pop(c, red("DE CR7", 230, 0.01), W / 2, 850, t, 0.15)
            slide(c, pill("EN EL REAL MADRID", 64, WHITE, DARK), W / 2, 1070, t, 0.6)
            slide(c, white("TODAS MANGA LARGA", 54, 0.05), W / 2, 1210, t, 1.0)
            return c
        lt = t - intro
        k = int(lt // seg)
        if k < 3:
            lt -= k * seg
            img, y, n = js[k]
            put(c, white(f"{k + 1}", 120, 0.01), W / 2, 230)
            pop(c, img, W / 2, 860, lt, 0.0, 0.45)
            slide(c, red(y, 150, 0.01), W / 2, 1440, lt, 0.25)
            slide(c, pill(n, 58, WHITE, DARK), W / 2, 1600, lt, 0.45)
            return c
        lt -= 3 * seg
        if lt < vote:
            put(c, white("¿CUÁL ES LA MEJOR?", 100, 0.02), W / 2, 380)
            for i, s in enumerate(small):
                x = W / 2 + (i - 1) * 340
                pop(c, s, x, 860, lt, 0.1 * i, 0.4)
                pop(c, red(str(i + 1), 120, 0.01), x, 1160, lt, 0.4 + 0.1 * i, 0.3)
            slide(c, pill("COMENTA 1, 2 O 3", 72), W / 2, 1420, lt, 0.9)
            return c
        outro(c, lt - vote)
        return c

    return f, total


# ---------------------------------------------------------------- ligamx
TEAMS = [
    ("encargo/chivas.png", "CHIVAS"),
    ("america110.png", "AMÉRICA"),
    ("encargo/cruzazul.png", "CRUZ AZUL"),
    ("encargo/pumas.png", "PUMAS"),
    ("encargo/tigres.png", "TIGRES"),
    ("encargo/toluca99.png", "TOLUCA"),
]


def v_ligamx():
    B = bg()
    intro, seg, grid, end = 3.0, 1.3, 3.8, 4.5
    js = [(jersey(f, 820, 0), n) for f, n in TEAMS]
    small = [jersey(f, 330, 0) for f, _ in TEAMS]
    total = intro + seg * len(TEAMS) + grid + end

    def f(t):
        c = B.copy()
        if t < intro:
            put(c, white("¿VIVES EN", 150, 0.01), W / 2, 560)
            pop(c, red("EE. UU.?", 230, 0.01), W / 2, 780, t, 0.15)
            slide(c, white("TU EQUIPO DE LIGA MX", 86, 0.02), W / 2, 1000, t, 0.7)
            slide(c, pill("TE LLEGA HASTA TU CASA", 62, WHITE, DARK), W / 2, 1140, t, 1.1)
            slide(c, white("ENVÍO GRATIS · PAGAS EN DÓLARES", 44, 0.04, "MontB.ttf"), W / 2, 1270, t, 1.6)
            return c
        lt = t - intro
        k = int(lt // seg)
        if k < len(TEAMS):
            lt -= k * seg
            img, n = js[k]
            pop(c, img, W / 2, 830, lt, 0.0, 0.35)
            slide(c, red(n, 150, 0.01), W / 2, 1420, lt, 0.15, dy=40, dur=0.3)
            return c
        lt -= len(TEAMS) * seg
        if lt < grid:
            put(c, white("¿CUÁL ES LA TUYA?", 100, 0.02), W / 2, 260)
            for i, s in enumerate(small):
                x = W / 2 + (i % 3 - 1) * 340
                y = 620 + (i // 3) * 440
                pop(c, s, x, y, lt, 0.08 * i, 0.35)
            slide(c, pill("COMENTA TU EQUIPO", 72), W / 2, 1460, lt, 0.8)
            return c
        outro(c, lt - grid, top="US$41 · $800 MXN C/U", mid="ENVÍO GRATIS A EE. UU. Y MÉXICO")
        return c

    return f, total


VIDEOS = {"top5": v_top5, "cr7": v_cr7, "ligamx": v_ligamx}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    tiktok_dic.OUT = OUT
    tiktok_dic.VIDEOS = VIDEOS
    for name in (sys.argv[1:] or VIDEOS):
        tiktok_dic.render(name)
