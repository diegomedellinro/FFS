"""Historias del Monterrey vs Chivas (vuelta de semifinales, 6 dic 2026, Estadio Akron, 20:07 CDMX).
1) Previa '¿Con quién vas?' con espacio para la encuesta, 2) 'Pide la de tu equipo' con CTA a DM / página.
Uso: python3 historia_mty_chivas.py
"""
import os
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, text, background
from hf_ads import badge
from buenfin_logo import shadow
from buenfin_2da50 import red, white, pill, RED, GREY, WHITE

OUT = g.HERE + "out/mty_chivas/"
W, H = 1080, 1920
MTY = g.SRC + "mty_home26_src.png"
CHV = g.SRC + "encargo/chivas.png"
NAVY = (20, 40, 90)


def bg():
    c = background(W, H, glows=((0.18, 0.55, 0.6, (20, 50, 130), 0.6), (0.82, 0.55, 0.6, (170, 20, 30), 0.6),
                                (0.5, 0.05, 0.5, (150, 10, 18), 0.3))).copy()
    d = ImageDraw.Draw(c)
    for y in (60, H - 60):
        d.line([(60, y), (W - 60, y)], fill=RED, width=3)
    return c


def card(path, w=440, h=520, label=None):
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(t).rounded_rectangle([0, 0, w - 1, h - 1], radius=30, fill=(255, 255, 255, 255))
    im = Image.open(path).convert("RGBA")
    if path.endswith("_src.png"):                        # product photo on white: trim margins
        m = round(im.width * 0.08)
        im = im.crop((m, m, im.width - m, im.height - m))
    else:
        im = im.crop(im.getchannel("A").getbbox())
    im.thumbnail((w - 50, h - (110 if label else 50)), Image.LANCZOS)
    t.alpha_composite(im, ((w - im.width) // 2, 25 + (h - (110 if label else 50) - im.height) // 2))
    if label:
        lab = text(label, "Anton.ttf", 50, (18, 18, 18), 0.02)
        t.alpha_composite(lab, ((w - lab.width) // 2, h - 85))
    return shadow(t, 0.6, 18)


def vs_badge():
    v = Image.new("RGBA", (170, 170), (0, 0, 0, 0))
    ImageDraw.Draw(v).ellipse([0, 0, 169, 169], fill=RED + (255,), outline=WHITE + (255,), width=6)
    t = text("VS", "Anton.ttf", 80, WHITE, 0.02)
    v.alpha_composite(t, ((170 - t.width) // 2, (170 - t.height) // 2))
    return shadow(v, 0.6, 14)


def previa():
    c = bg()
    put(c, badge(130), W / 2, 150)
    put(c, pill("HOY · SEMIFINAL VUELTA", 44), W / 2, 300)
    put(c, white("RAYADOS", 170, 0.01), W / 2, 450)
    put(c, red("VS CHIVAS", 170, 0.01), W / 2, 620)
    put(c, white("ESTADIO AKRON · 20:07 HRS · IDA 0-0", 34, 0.08, "MontB.ttf"), W / 2, 740)
    put(c, card(MTY, 440, 520, "MONTERREY"), W / 2 - 240, 1060)
    put(c, card(CHV, 440, 520, "CHIVAS"), W / 2 + 240, 1060)
    put(c, vs_badge(), W / 2, 1060)
    put(c, white("¿CON QUIÉN VAS?", 90, 0.01), W / 2, 1420)
    # 1500-1720 free for the poll sticker
    put(c, white("PIDE TU JERSEY POR DM O EN FOOTBALLFRENZYSHOP.STORE", 26, 0.06, "MontB.ttf"), W / 2, 1820)
    return c


def pedido():
    c = bg()
    put(c, badge(150), W / 2, 170)
    put(c, white("VÍVELO CON", 140, 0.01), W / 2, 380)
    put(c, red("LA DE TU EQUIPO", 130, 0.01), W / 2, 530)
    put(c, card(MTY, 450, 540, "MONTERREY 26/27"), W / 2 - 240, 900)
    put(c, card(CHV, 450, 540, "CHIVAS 26/27"), W / 2 + 240, 900)
    put(c, white("HAZ TU PEDIDO", 100, 0.01), W / 2, 1280)
    put(c, pill("POR MENSAJE DIRECTO", 56), W / 2, 1410)
    put(c, white("O EN", 44, 0.1, "MontB.ttf"), W / 2, 1510)
    put(c, pill("FOOTBALLFRENZYSHOP.STORE", 56, WHITE, (20, 20, 24)), W / 2, 1600)
    put(c, white("ENVÍO GRATIS A TODO MÉXICO", 30, 0.1, "MontB.ttf"), W / 2, 1730)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    previa().convert("RGB").save(OUT + "story-1-previa.jpg", quality=94, subsampling=0)
    pedido().convert("RGB").save(OUT + "story-2-pedido.jpg", quality=94, subsampling=0)
    print("ok")
