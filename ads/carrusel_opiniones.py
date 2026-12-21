"""Carrusel 4:5 "Lo que dicen nuestros clientes" con mensajes REALES de clientes (texto tal cual) y la foto que
mandaron de su pedido, recortada para no mostrar nombres, fotos de perfil ni datos.
Las capturas son privadas: se leen de una carpeta local y los slides se guardan FUERA del repo (es público).
Uso: python3 carrusel_opiniones.py <carpeta_capturas> <carpeta_salida>
"""
import os
import sys
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from buenfin_2da50 import bg, red, white, pill, RED, GREY
from portada_destacada import star

W, H = 1080, 1350
CREAM = (245, 238, 225)
# (archivo, recorte de la foto del cliente, equipo, mensaje tal cual lo escribió)
REVIEWS = [
    ("fcb_messi", (247, 900, 661, 1442), "BARÇA Y MESSI · 3X2", ["Buenos días, me llegaron", "ayer en la noche,", "súper recomendables"]),
    ("fcb_rm", (48, 526, 705, 1402), "BARÇA Y REAL MADRID", ["Muchas gracias están súper,", "me llegaron recién.", "Muy buena calidad"]),
    ("liverpool", (219, 789, 717, 1614), "LIVERPOOL", ["Acaba de llegar.", "Impecable como siempre"]),
    ("juve", (40, 426, 602, 1426), "JUVENTUS", ["llego compañeroooooo", "esta super todo excelente"]),
    ("brasil", (163, 908, 598, 1582), "BRASIL", ["ya le llego la polera", "full calidad", "como siempre"]),
    ("barca", (72, 550, 618, 1275), "BARCELONA", ["ahi me llegó broo", "todo impeque"]),
]


def stars(n=5, r=34, gap=84, col=RED):
    im = Image.new("RGBA", (gap * (n - 1) + 2 * r + 4, 2 * r + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(n):
        star(d, r + 2 + i * gap, r + 2, r, col + (255,))
    return im


def photo(path, box, h):
    im = Image.open(path).convert("RGB").crop(box)
    w = round(im.width * h / im.height)
    im = im.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 30, fill=255)
    im.putalpha(m)
    fr = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle([0, 0, w + 15, h + 15], 36, fill=RED + (255,))
    fr.alpha_composite(im, (8, 8))
    return fr


def bubble(lines):
    ts = [text(l, "MontB.ttf", 40, (20, 20, 22), 0.0) for l in lines]
    w = max(t.width for t in ts) + 90
    h = sum(t.height for t in ts) + 16 * (len(ts) - 1) + 70
    b = Image.new("RGBA", (w, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=CREAM + (255,))
    d.polygon([(70, h - 2), (70, h + 38), (120, h - 2)], fill=CREAM + (255,))
    y = 35
    for t in ts:
        b.alpha_composite(t, (45, y))
        y += t.height + 16
    return b


def cover():
    c = bg(W, H)
    put(c, badge(140), W / 2, 170)
    put(c, white("LO QUE DICEN", 120, 0.03), W / 2, 420)
    put(c, white("NUESTROS", 120, 0.03), W / 2, 560)
    put(c, red("CLIENTES", 190, 0.04), W / 2, 730)
    put(c, stars(), W / 2, 900)
    put(c, white("MENSAJES REALES DE PEDIDOS ENTREGADOS", 30, 0.1, "MontB.ttf", GREY), W / 2, 1010)
    put(c, white("DESLIZA  >>", 56, 0.1), W / 2, 1150)
    return c


def slide(src, i):
    f, box, team, msg = REVIEWS[i]
    c = bg(W, H)
    put(c, pill(team, 42), W / 2, 120)
    p = photo(os.path.join(src, f + ".jpg"), box, 700)
    if p.width > 940:
        p = p.resize((940, round(p.height * 940 / p.width)), Image.LANCZOS)
    put(c, p, W / 2, 560)
    put(c, bubble(msg), W / 2, 1060)
    put(c, stars(r=22, gap=56), W / 2, 1190)
    put(c, white(f"{i + 1}/{len(REVIEWS)} · MENSAJE REAL DE CLIENTE", 24, 0.12, "MontB.ttf", GREY), W / 2, 1248)
    return c


def cta():
    c = bg(W, H)
    put(c, badge(140), W / 2, 170)
    put(c, white("¿YA TIENES LA TUYA?", 96, 0.03), W / 2, 420)
    put(c, white("Déjanos tu opinión", 80, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 580)
    put(c, white("en los comentarios", 80, 0.0, "PlayfairDisplay-MediumItalic.ttf"), W / 2, 680)
    put(c, red("3X2", 230, 0.03), W / 2, 900)
    put(c, white("HASTA EL 31 DE DICIEMBRE · ENVÍO GRATIS", 32, 0.1, "MontB.ttf"), W / 2, 1070)
    put(c, pill("FOOTBALLFRENZYSHOP.STORE", 46), W / 2, 1180)
    return c


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    slides = [cover()] + [slide(src, i) for i in range(len(REVIEWS))] + [cta()]
    for k, s in enumerate(slides, 1):
        s.convert("RGB").save(os.path.join(out, f"opiniones-{k:02d}.jpg"), quality=90, subsampling=0)
    print("ok", len(slides))
