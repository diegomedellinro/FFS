"""Creativos para la campaña de EE. UU. (dic 2026). Feed 4:5 + story 9:16.

  usa-ligamx  (español) "¿Vives en EE. UU.? Tu equipo de Liga MX" - Chivas, América, Cruz Azul
  usa-legends (inglés)  "Legends never retire" - Real Madrid 17/18 CR7, Argentina Last Dance, Real Madrid 26/27

Precio: US$41 (lo que la tienda cobra en EE. UU. por un jersey de $800 MXN). Envío gratis a EE. UU.
Sin días de entrega (no confirmados para EE. UU.). Solo recortes de productos de la tienda.
Uso: python3 meta_usa.py
"""
import os
import generar_ads as g
from generar_ads import put
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import bg as bg2, red, white, pill, RED, WHITE
from meta_navidad import tag, DARK, WEB

OUT = g.HERE + "out/meta_usa/"


def base(W, H):
    c = bg2(W, H)
    put(c, badge(120), W - 110, 130)
    return c


def trio(c, files, y, h):
    W = c.width
    put(c, jersey(files[0], h, 9), W / 2 - 290, y + 30)
    put(c, jersey(files[2], h, -9), W / 2 + 290, y + 30)
    put(c, jersey(files[1], h + 40, 0), W / 2, y)


def foot(c, line, sub):
    s = c.height > 1400
    if s:  # el botón de Meta tapa ~250 px abajo; el link va en el botón
        put(c, white(sub, 30, 0.06, "MontB.ttf"), c.width / 2, 1660)
        return
    put(c, pill(WEB, 44, WHITE, DARK), c.width / 2, c.height - 175)
    put(c, white(sub, 28, 0.06, "MontB.ttf"), c.width / 2, c.height - 100)


def creative(W, H, tg, l1, l2, files, price, note, sub):
    c = base(W, H)
    s = H > 1400
    y0 = 300 if s else 150
    put(c, tag(tg), W / 2, y0)
    put(c, white(l1, 120 if s else 100, 0.01), W / 2, y0 + (150 if s else 125))
    put(c, red(l2, 130 if s else 110, 0.01), W / 2, y0 + (300 if s else 250))
    jy = y0 + (720 if s else 545)
    trio(c, files, jy, 400 if s else 330)
    py = jy + (400 if s else 300)
    put(c, pill(price, 64), W / 2, py)
    put(c, white(note, 34, 0.06, "MontB.ttf"), W / 2, py + 85)
    foot(c, None, sub)
    return c


ADS = {
    "usa-ligamx": dict(tg="¿VIVES EN EE. UU.?", l1="TU EQUIPO DE", l2="LIGA MX",
                       files=("encargo/chivas.png", "america110.png", "encargo/cruzazul.png"),
                       price="US$41 C/U", note="PAGAS EN DÓLARES · ENVÍO GRATIS A EE. UU.",
                       sub="CHIVAS · AMÉRICA · CRUZ AZUL · PUMAS · TIGRES · TOLUCA"),
    "usa-legends": dict(tg="RETRO + 2026", l1="LEGENDS", l2="NEVER RETIRE",
                        files=("cl_rm_1718ls.png", "arg_last.png", "rm_home26_v2.png"),
                        price="$41 EACH", note="FREE SHIPPING TO THE US",
                        sub="REAL MADRID · ARGENTINA · LIGA MX · RETRO CLASSICS"),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, kw in ADS.items():
        creative(1080, 1350, **kw).convert("RGB").save(OUT + f"{name}-feed.jpg", quality=93)
        creative(1080, 1920, **kw).convert("RGB").save(OUT + f"{name}-story.jpg", quality=93)
        print("ok", name)
