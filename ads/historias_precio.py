"""Historias de ventas (30 dic 2026), 1080x1920.
Precio: python3 historias_precio.py precio <carpeta_fotos> <salida>   (4 jerseys numeradas con precio; fotos de la tienda, <handle>_0.jpg)
Reseñas: python3 historias_precio.py resenas <json> <carpeta_fotos> <salida>
Las reseñas salen de Loox (página Opiniones) y van tal cual. El JSON y las fotos de clientes NO se suben al repo (es público).
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from generar_ads import put
from hf_ads import badge
from buenfin_2da50 import bg, red, white, pill, RED, GREY
from carrusel_opiniones import stars, bubble

W, H, MID = 1080, 1920, 540
IT = "PlayfairDisplay-MediumItalic.ttf"
# nombre: (línea blanca, línea roja, [(handle, nombre corto)])
PRECIO = {
    "1-ligamx": ("LIGA MX", "¿CUÁL ES LA TUYA?", [("tigres-uanl-home-mens-jersey-26-27", "TIGRES 26/27"), ("monterrey-home-mens-jersey-26-27", "MONTERREY 26/27"),
                 ("pumas-unam-home-mens-jersey-26-27", "PUMAS 26/27"), ("toluca-home-mens-jersey-26-27", "TOLUCA 26/27")]),
    "2-retro": ("RETRO QUE", "TODOS QUISIMOS", [("manchester-united-98-99-home-retro-jersey", "MAN UNITED 98/99"), ("portugal-2004-home-retro-jersey-ronaldo", "PORTUGAL 2004"),
                ("santos-home-retro-jersey-11-12-neymar", "SANTOS 11/12"), ("fc-barcelona-05-06-home-retro-jersey", "BARCELONA 05/06")]),
    "3-europa": ("LAS LOCALES", "DE EUROPA", [("liverpool-home-mens-jersey-26-27", "LIVERPOOL 26/27"), ("borussia-dortmund-home-mens-jersey-26-27", "DORTMUND 26/27"),
                 ("juventus-home-mens-jersey-26-27", "JUVENTUS 26/27"), ("como-home-mens-jersey-26-27", "COMO 26/27")]),
    "4-selecciones": ("ELIGE", "TU SELECCIÓN", [("spain-away-world-cup-2026-champions-mens-jersey", "ESPAÑA VISITANTE"), ("norway-home-world-cup-2026-mens-jersey", "NORUEGA LOCAL"),
                      ("brazil-away-world-cup-2026-mens-jersey-neymar-jr-10", "BRASIL VISITANTE"), ("england-x-palace-2026-27-mens-jersey", "INGLATERRA x PALACE")]),
    "5-especiales": ("EDICIONES", "FUERA DE LO COMÚN", [("23-24-italy-blue-versace-special-edition-fan-version", "ITALIA x VERSACE"), ("boca-juniors-edicion-especial-26-27", "BOCA ESPECIAL 26/27"),
                     ("brazil-special-edition-black-emerald-jersey-2025", "BRASIL ESMERALDA"), ("manchester-city-year-of-the-dragon-special-edition-mens-jersey-2024", "CITY DRAGÓN 2024")]),
    "6-barca-madrid": ("¿BARÇA", "O MADRID?", [("fc-barcelona-home-mens-jersey-26-27", "BARÇA LOCAL 26/27"), ("real-madrid-away-mens-jersey-26-27", "MADRID VISITA 26/27"),
                       ("fc-barcelona-third-mens-jersey-26-27", "BARÇA TERCERA 26/27"), ("real-madrid-third-mens-fan-jersey-26-27", "MADRID TERCERA 26/27")]),
}


def fit(im, w):
    return im if im.width <= w else im.resize((int(w), round(im.height * w / im.width)), Image.LANCZOS)


def redondo(im, r, borde=0):
    im = im.convert("RGBA")
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    im.putalpha(m)
    if not borde:
        return im
    f = Image.new("RGBA", (im.width + 2 * borde, im.height + 2 * borde), (0, 0, 0, 0))
    ImageDraw.Draw(f).rounded_rectangle([0, 0, f.width - 1, f.height - 1], r + borde, fill=RED + (255,))
    f.alpha_composite(im, (borde, borde))
    return f


def tarjeta(path, n, nombre, w=440, h=500):
    im = Image.open(path).convert("RGB")
    a = np.array(im)
    fondo = np.median(np.concatenate([a[:12].reshape(-1, 3), a[:, :8].reshape(-1, 3)]), 0)
    ys, xs = np.where(np.abs(a.astype(int) - fondo).max(2) > 22)
    im = im.crop((max(xs.min() - 14, 0), max(ys.min() - 14, 0), min(xs.max() + 14, im.width), min(ys.max() + 14, im.height)))
    im = ImageOps.contain(im, (w - 24, h - 146), Image.LANCZOS)
    c = Image.new("RGB", (w, h), tuple(int(v) for v in fondo))
    c.paste(im, ((w - im.width) // 2, 10 + (h - 146 - im.height) // 2))
    ImageDraw.Draw(c).rectangle([0, h - 124, w, h], fill=(18, 16, 18))
    c = c.convert("RGBA")
    put(c, fit(white(nombre, 34, 0.02, "MontB.ttf"), w - 30), w / 2, h - 96)
    put(c, white("$800", 66, 0.02, "Anton.ttf", RED), w / 2, h - 42)
    c = redondo(c, 30)
    f = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    f.alpha_composite(c, (30, 30))
    ImageDraw.Draw(f).ellipse([6, 6, 96, 96], fill=RED + (255,))
    put(f, white(str(n), 58), 51, 51)
    return f


def precio(k, src):
    t1, t2, js = PRECIO[k]
    c = bg(W, H)
    put(c, badge(120), MID, 185)
    put(c, white(t1, 116, 0.03), MID, 312)
    put(c, fit(red(t2, 116, 0.02), 940), MID, 448)
    for i, (hd, nom) in enumerate(js):
        put(c, tarjeta(os.path.join(src, hd + "_0.jpg"), i + 1, nom), MID + (-240, 240)[i % 2], 800 + 530 * (i // 2))
    put(c, pill("LLÉVATE 3 POR $1,600", 62), MID, 1652)
    put(c, white("Responde con el número y te mando el link", 44, 0.0, IT), MID, 1752)
    return c


def resena(foto, nombre, lineas):
    c = bg(W, H)
    put(c, badge(120), MID, 185)
    put(c, white("LO DICE", 88, 0.03), MID, 315)
    put(c, red(nombre.upper().rstrip(".") if " " not in nombre else nombre.upper(), 130, 0.03), MID, 435)
    im = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    alto = 720 if len(lineas) < 4 else 610
    ph = redondo(ImageOps.contain(im, (820, alto), Image.LANCZOS), 32, 8)
    y = 535
    c.alpha_composite(ph, ((W - ph.width) // 2, y))
    y += ph.height + 58
    put(c, stars(r=30, gap=76), MID, y)
    b = fit(bubble(lineas), 940)
    c.alpha_composite(b, ((W - b.width) // 2, y + 50))
    put(c, white("RESEÑA PUBLICADA EN NUESTRO SITIO", 28, 0.1, "MontB.ttf", GREY), MID, 1772)
    return c


if __name__ == "__main__":
    out = sys.argv[-1]
    os.makedirs(out, exist_ok=True)
    if sys.argv[1] == "precio":
        S = {f"precio-{k}": precio(k, sys.argv[2]) for k in PRECIO}
    else:
        S = {f"resena-{i}": resena(os.path.join(sys.argv[3], f"z_orig_{r[0]}.jpg"), r[1], r[2]) for i, r in enumerate(json.load(open(sys.argv[2])), 1)}
    for k, im in S.items():
        im.convert("RGB").save(os.path.join(out, k + ".jpg"), quality=92, subsampling=0)
        print(k)
