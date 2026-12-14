"""TikTok vertical: ganó Cruz Azul + 15% de descuento en sus jerseys (descuento automático
"15% Cruz Azul" en Shopify). Sin voz: en TikTok se le pone un sonido en tendencia.
Uso: python3 tiktok_cruzazul.py"""
import math
import os
import random
from PIL import ImageDraw
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import red, white, pill, RED, WHITE
from tiktok_dic import W, H, FPS, WEB, bg, pop, slide
import tiktok_dic

OUT = g.HERE + "out/tiktok_cruzazul/"
CA = (0, 120, 220)
CA_LIGHT = (70, 170, 255)
NAVY = (10, 30, 90)


def confetti(c, t, n=90, seed=3):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(c)
    for _ in range(n):
        x0, sp, s, ph = rnd.uniform(0, W), rnd.uniform(260, 520), rnd.uniform(10, 20), rnd.uniform(0, H)
        col = rnd.choice([WHITE, CA_LIGHT, CA, (230, 235, 245)])
        y = (ph + sp * t) % (H + 60) - 30
        x = x0 + 30 * math.sin(t * 2 + ph)
        a = t * 4 + ph
        dx, dy = s * math.cos(a), s * 0.45 * math.sin(a)
        d.polygon([(x - dx, y - dy), (x + dy, y - dx * 0.4), (x + dx, y + dy), (x - dy, y + dx * 0.4)], fill=col)


def blue(s, px, track=0.01):
    from buenfin_2da50 import shadow
    return shadow(text(s, "Anton.ttf", px, CA_LIGHT, track), 0.6, 12)


def v_cruzazul():
    B1, B2, B3 = bg(CA, NAVY), bg(CA), bg((150, 10, 18), CA)
    LOC = jersey("encargo/cruzazul.png", 560, -6)
    TER = jersey("encargo/cruzazul_tercera.png", 560, 6)
    LOC_S = jersey("encargo/cruzazul.png", 440, -7)
    TER_S = jersey("encargo/cruzazul_tercera.png", 440, 7)

    def f(t):
        if t < 3.6:
            c, lt = B1.copy(), t
            confetti(c, t)
            put(c, white("¡GANÓ", 220, 0.01), W / 2, 620)          # gancho visible desde el cuadro 0
            pop(c, blue("CRUZ AZUL!", 230), W / 2, 880, lt, 0.15)
            slide(c, pill("LA MÁQUINA LO HIZO", 60, WHITE, CA), W / 2, 1120, lt, 0.7)
            slide(c, white("Y LO FESTEJAMOS CONTIGO", 58, 0.03), W / 2, 1290, lt, 1.3)
            pop(c, badge(210), W / 2, 1560, lt, 1.8, 0.5)
        elif t < 8.0:
            c, lt = B2.copy(), t - 3.6
            pop(c, red("15% DE", 230, 0.01), W / 2, 380, lt, 0.0)
            slide(c, white("DESCUENTO", 170, 0.01), W / 2, 590, lt, 0.25)
            slide(c, LOC, W / 2 - 235, 1060, lt, 0.5, dx=-220, dy=0)
            slide(c, TER, W / 2 + 235, 1080, lt, 0.6, dx=220, dy=0)
            slide(c, white("EN JERSEYS DE CRUZ AZUL", 66, 0.03), W / 2, 1460, lt, 1.2)
            slide(c, pill("$800", 70, (200, 200, 205), (40, 40, 46), strike=RED), W / 2 - 200, 1620, lt, 1.8)
            pop(c, pill("$680", 96), W / 2 + 150, 1620, lt, 2.2)
        else:
            c, lt = B3.copy(), t - 8.0
            pop(c, badge(200), W / 2, 330, lt, 0.0, 0.5)
            slide(c, white("PIDE LA TUYA", 130, 0.01), W / 2, 560, lt, 0.2)
            slide(c, blue("LOCAL O TERCERA", 104), W / 2, 700, lt, 0.35)
            pop(c, LOC_S, W / 2 - 215, 1000, lt, 0.5)
            pop(c, TER_S, W / 2 + 215, 1020, lt, 0.6)
            slide(c, pill("15% SE APLICA SOLO EN EL CARRITO", 50), W / 2, 1330, lt, 1.1)
            slide(c, pill(WEB, 46, WHITE, (20, 20, 24)), W / 2, 1450, lt, 1.6)
            slide(c, white("ENVÍO GRATIS A TODO MÉXICO", 36, 0.1, "MontB.ttf"), W / 2, 1565, lt, 2.2)
        return c
    return f, 12.5


if __name__ == "__main__":
    tiktok_dic.OUT = OUT
    tiktok_dic.VIDEOS = {"cruzazul": v_cruzazul}
    os.makedirs(OUT, exist_ok=True)
    tiktok_dic.render("cruzazul")
