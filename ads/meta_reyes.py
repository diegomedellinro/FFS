"""Creativos Reyes / fin de año (17 dic 2026 - 6 ene 2027).

  reyes-2x1500   Regalo de Reyes: 2 jerseys por $1,500          feed 4:5 + story 9:16
  reyes-tarjeta  Tarjeta de regalo: se entrega el mismo día     feed 4:5 + story 9:16

Sin promesa de entrega para el 6 de enero: con 7 a 13 días hábiles un pedido de esta
semana llega entre el 29 dic y ~7 ene. Por eso el pie lleva los días y la tarjeta de
regalo es la opción "llega a tiempo" (se recibe por correo al pagar).
El 3x2 y 5x3 automáticos vencen el 18 dic: aquí solo va el 2x$1,500 (sin fecha de fin).
Uso: python3 meta_reyes.py
"""
import os
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put
from buenfin_logo import jersey
from buenfin_2da50 import red, white, pill, RED, WHITE
import meta_navidad as mn

OUT = g.HERE + "out/meta_reyes/"
GOLD = (236, 190, 72)


def gold_tag(s, px=34):
    return pill(s, px, DARKTXT, GOLD)


DARKTXT = (24, 18, 6)


def reyes_2x1500(W, H):
    c = mn.base(W, H)
    s = H > 1400
    y0 = 300 if s else 150
    put(c, gold_tag("REGALO DE REYES"), W / 2, y0)
    put(c, white("2 JERSEYS", 150 if s else 128, 0.01), W / 2, y0 + (170 if s else 140))
    put(c, red("POR $1,500", 150 if s else 128, 0.01), W / 2, y0 + (330 if s else 275))
    jy = y0 + (760 if s else 565)
    jh = 470 if s else 380
    put(c, jersey("america110.png", jh, 8), W / 2 - 225, jy)
    put(c, jersey("encargo/cruzazul.png", jh, -8), W / 2 + 225, jy)
    py = jy + (420 if s else 290)
    put(c, pill("$1,600", 44, mn.GREY, mn.DARK, strike=RED), W / 2 - 170, py)
    put(c, pill("AHORRAS $100", 44), W / 2 + 150, py)
    put(c, white("UNA PARA TI, OTRA PARA REGALAR", 32, 0.08, "MontB.ttf"), W / 2, py + 75)
    mn.footer(c, H - (220 if s else 175))
    return c


def gift_card_art(w, h):
    cd = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(cd)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=(14, 14, 18, 255), outline=RED + (255,), width=6)
    d.rectangle([int(w * 0.70), 0, int(w * 0.76), h], fill=GOLD + (255,))
    t1 = white("TARJETA", int(h * 0.17), 0.02)
    t2 = red("DE REGALO", int(h * 0.17), 0.02)
    cd.alpha_composite(t1, (int(w * 0.07), int(h * 0.16)))
    cd.alpha_composite(t2, (int(w * 0.07), int(h * 0.44)))
    b = mn.badge(int(h * 0.30))
    cd.alpha_composite(b, (int(w * 0.87) - b.width // 2, int(h * 0.80) - b.height // 2))
    return cd


def reyes_tarjeta(W, H):
    c = mn.base(W, H)
    s = H > 1400
    y0 = 300 if s else 150
    put(c, gold_tag("¿SE TE HIZO TARDE?"), W / 2, y0)
    put(c, white("REGALA UNA", 140 if s else 118, 0.01), W / 2, y0 + (165 if s else 135))
    put(c, red("TARJETA", 150 if s else 128, 0.01), W / 2, y0 + (325 if s else 270))
    gw, gh = (820, 500) if s else (700, 420)
    gy = y0 + (720 if s else 590)
    put(c, gift_card_art(gw, gh), W / 2, gy)
    py = gy + gh / 2 + (80 if s else 60)
    put(c, pill("$500  ·  $800  ·  $1,500", 46 if s else 42), W / 2, py)
    put(c, white("LLEGA A TU CORREO AL PAGAR · TU FAN ELIGE SU JERSEY", 30 if s else 27, 0.06, "MontB.ttf"), W / 2, py + 75)
    if s:
        put(c, white("ENTRÉGALA HOY MISMO POR WHATSAPP", 27, 0.06, "MontB.ttf"), W / 2, 1680)
    else:
        put(c, pill(mn.WEB, 44, WHITE, mn.DARK), W / 2, H - 120)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("reyes-2x1500", reyes_2x1500), ("reyes-tarjeta", reyes_tarjeta)):
        fn(1080, 1350).convert("RGB").save(OUT + f"{name}-feed.jpg", quality=93)
        fn(1080, 1920).convert("RGB").save(OUT + f"{name}-story.jpg", quality=93)
        print("ok", name)
