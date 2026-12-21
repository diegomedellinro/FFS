"""Reel animado de monitos (formato de comparación en pantalla dividida, estilo propio de la marca).

  monitos3x2 - "1 JERSEY vs 3X2": arriba el que compró una sola y la repite toda la semana,
               abajo el que aprovechó el 3x2 y estrena cada día. Cierra con la promo.

Jerseys: recortes de fotos reales de la tienda (src/). Sin precios ni fechas de entrega.
Uso: python3 monitos.py            (voz: python monitos.py --voz)
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFilter

import generar_ads as g
from generar_ads import put, ease, background
from buenfin_2da50 import white, pill, RED
import reels_ideas as ri
from tiktok_serie import W, H, bg, glow_under, cap

SS = 2                      # supersampling del monito
FW, FH = 620, 1000          # lienzo del monito (a escala 1)
SKIN = (246, 246, 246)
INKC = (14, 14, 18)
STINK = (150, 200, 90)
HALF = H // 2

ONE = "cl_rm_away26.png"
THREE = ["cl_rm_away26.png", "nuevas_dic/norway.png", "chivas_away26.png"]


def cutout(name, h):
    im = Image.open(g.SRC + name).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


JH = 250 * SS
_J = {}


def jer(name):
    if name not in _J:
        _J[name] = cutout(name, JH)
    return _J[name]


def figure(jname, pose="stand", t=0.0, mood="happy", slump=0.0):
    """Monito con el jersey puesto. Devuelve RGBA FWxFH; los pies quedan en (FW/2, FH-60)."""
    S = SS
    L = Image.new("RGBA", (FW * S, FH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    lw = 15 * S
    cx = FW * S / 2
    bob = (6 * math.sin(t * 2 * math.pi * 1.6) if pose == "celebrate" else 3 * math.sin(t * 2 * math.pi * 0.8)) * S
    feet = (FH - 60) * S
    leg = 190 * S
    j = jer(jname)
    jw, jh = j.size
    jtop = feet - leg - jh + 40 * S + bob + slump * 15 * S
    hip = jtop + jh - 40 * S

    def seg(p, q):
        d.line([p, q], fill=SKIN, width=lw)
        for x, y in (p, q):
            d.ellipse([x - lw / 2, y - lw / 2, x + lw / 2, y + lw / 2], fill=SKIN)

    # piernas
    for s in (-1, 1):
        seg((cx + s * 35 * S, hip), (cx + s * 70 * S, feet))
    # brazos (salen de las mangas)
    arm = 200 * S
    for s in (-1, 1):
        sh = (cx + s * jw * 0.30, jtop + jh * 0.17)
        if pose == "proud":
            el = (sh[0] + s * 120 * S, sh[1] + 90 * S)
            seg(sh, el)
            seg(el, (cx + s * jw * 0.33, hip - 20 * S))
            continue
        if pose == "celebrate":
            a = math.radians(145 + 12 * math.sin(t * 2 * math.pi * 1.6 + (s > 0) * math.pi))
        elif pose == "sad":
            a = math.radians(6)
        else:
            a = math.radians(22)
        seg(sh, (sh[0] + s * arm * math.sin(a), sh[1] + arm * math.cos(a)))
    # cuello + cabeza
    r = 62 * S
    hx = cx + slump * 18 * S
    hy = jtop - r + 18 * S + slump * 8 * S
    seg((cx, jtop + 20 * S), (hx, hy))
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=SKIN)
    # cara
    ey = hy - 6 * S + slump * 10 * S
    for s in (-1, 1):
        ex = hx + s * 22 * S
        if mood == "sad":
            d.line([(ex - 11 * S, ey + 4 * S), (ex + 11 * S, ey + 4 * S)], fill=INKC, width=5 * S)
        else:
            d.ellipse([ex - 7 * S, ey - 9 * S, ex + 7 * S, ey + 9 * S], fill=INKC)
    my = hy + 28 * S
    if mood == "sad":
        d.arc([hx - 20 * S, my, hx + 20 * S, my + 26 * S], 200, 340, fill=INKC, width=5 * S)
    else:
        d.arc([hx - 24 * S, my - 22 * S, hx + 24 * S, my + 12 * S], 20, 160, fill=INKC, width=6 * S)
    # jersey encima de brazos y piernas
    L.alpha_composite(j, (round(cx - jw / 2), round(jtop)))
    # sombra en el piso
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - 120 * S, feet - 10 * S, cx + 120 * S, feet + 22 * S], fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(10 * S))
    sh.alpha_composite(L)
    return sh.resize((FW, FH), Image.LANCZOS)


def stink(c, x, y, t, k=1.0):
    """Líneas de 'olor' que suben ondulando alrededor del monito."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, dx in enumerate((-150, 0, 150)):
        ph = (t * 0.9 + i * 0.33) % 1.0
        a = int(230 * k * math.sin(ph * math.pi))
        pts = [(x + dx + 18 * math.sin(u / 22 + t * 6 + i), y - ph * 120 - u) for u in range(0, 150, 6)]
        d.line(pts, fill=STINK + (a,), width=9, joint="curve")
    c.alpha_composite(lay)


def flies(c, x, y, t, n=3):
    d = ImageDraw.Draw(c)
    for i in range(n):
        a = t * (5 + i) + i * 2.1
        fx, fy = x + 120 * math.cos(a), y + 50 * math.sin(a * 1.7)
        d.ellipse([fx - 9, fy - 14, fx + 1, fy - 4], fill=(220, 220, 230))
        d.ellipse([fx - 1, fy - 14, fx + 9, fy - 4], fill=(220, 220, 230))
        d.ellipse([fx - 7, fy - 7, fx + 7, fy + 7], fill=(30, 30, 30))


def flash(c, x, y, lt, t0=0.0):
    k = (lt - t0) / 0.35
    if 0 <= k <= 1:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        r = 80 + 260 * k
        ImageDraw.Draw(lay).ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(200 * (1 - k))))
        c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))


def build():
    B = bg()
    top = background(W, HALF, glows=((0.5, 0.6, 0.7, (40, 44, 60), 0.9),)).copy()
    B.alpha_composite(top, (0, 0))
    ImageDraw.Draw(B).rectangle([0, HALF - 4, W, HALF + 4], fill=RED + (255,))
    vs = white("VS", 64, 0.02, "Anton.ttf")
    vsb = Image.new("RGBA", (130, 130), (0, 0, 0, 0))
    ImageDraw.Draw(vsb).ellipse([0, 0, 129, 129], fill=RED + (255,))
    vsb.alpha_composite(vs, ((130 - vs.width) // 2, (130 - vs.height) // 2 - 4))

    h_top = white("COMPRÓ 1 JERSEY", 74, 0.02, "Anton.ttf")
    h_bot = white("APROVECHÓ EL 3X2", 74, 0.02, "Anton.ttf", RED)
    FX = 300                      # x del monito
    FY = 455                      # centro del lienzo del monito (pies ~60 px sobre el borde)

    def base(lt, day=None):
        c = B.copy()
        put(c, h_top, W / 2, 80)
        put(c, h_bot, W / 2, HALF + 110)
        if day:
            p = pill(day, 46)
            put(c, p, 790, FY - 150, alpha=ease(lt, 0, 0.15))
            put(c, p, 790, HALF + FY - 150, alpha=ease(lt, 0, 0.15))
        return c

    def finish(c):
        put(c, vsb, W / 2, HALF)
        return c

    sc = []

    def s_hook(lt, dur):
        c = base(lt)
        k = ease(lt, 0.1, 0.5)
        put(c, figure(ONE, "stand", lt), FX - 500 * (1 - k), FY)
        put(c, figure(THREE[0], "stand", lt), FX - 500 * (1 - k), HALF + FY)
        put(c, white("1", 330, 0.0, "Anton.ttf"), 790, FY + 30, alpha=ease(lt, 0.5, 0.2), scale=1.15 - 0.15 * ease(lt, 0.5, 0.25))
        put(c, white("3X2", 260, 0.0, "Anton.ttf", RED), 790, HALF + FY + 30, alpha=ease(lt, 0.9, 0.2),
            scale=1.15 - 0.15 * ease(lt, 0.9, 0.25))
        return finish(c)
    sc.append((2.8, s_hook, [], "Comprar una jersey, contra el tres por dos."))

    def s_lunes(lt, dur):
        c = base(lt, "LUNES")
        put(c, figure(ONE, "proud", lt), FX, FY)
        put(c, figure(THREE[0], "proud", lt), FX, HALF + FY)
        put(c, white("ESTRENA", 70, 0.02, "Anton.ttf"), 790, FY + 90, alpha=ease(lt, 0.4, 0.2))
        put(c, white("ESTRENA", 70, 0.02, "Anton.ttf"), 790, HALF + FY + 90, alpha=ease(lt, 0.4, 0.2))
        return finish(c)
    sc.append((2.6, s_lunes, [], "Lunes: los dos estrenan."))

    def s_mier(lt, dur):
        c = base(lt, "MIÉRCOLES")
        put(c, figure(ONE, "stand", lt, "sad", 0.3), FX, FY)
        stink(c, FX, FY - 30, lt, 0.6)
        put(c, figure(THREE[1], "proud", lt), FX, HALF + FY)
        flash(c, FX, HALF + FY - 60, lt)
        put(c, white("LA MISMA", 70, 0.02, "Anton.ttf"), 790, FY + 90, alpha=ease(lt, 0.4, 0.2))
        put(c, white("OTRA NUEVA", 70, 0.02, "Anton.ttf", RED), 790, HALF + FY + 90, alpha=ease(lt, 0.4, 0.2))
        return finish(c)
    sc.append((2.6, s_mier, [], "Miércoles: uno ya repite."))

    def s_vier(lt, dur):
        c = base(lt, "VIERNES")
        put(c, figure(ONE, "sad", lt, "sad", 1.0), FX, FY)
        stink(c, FX, FY - 30, lt, 1.0)
        flies(c, FX, FY - 40, lt)
        put(c, figure(THREE[2], "celebrate", lt), FX, HALF + FY)
        flash(c, FX, HALF + FY - 60, lt)
        put(c, white("OTRA VEZ", 70, 0.02, "Anton.ttf"), 790, FY + 60, alpha=ease(lt, 0.4, 0.2))
        put(c, white("LA MISMA...", 70, 0.02, "Anton.ttf"), 790, FY + 140, alpha=ease(lt, 0.7, 0.2))
        put(c, white("¡Y OTRA!", 70, 0.02, "Anton.ttf", RED), 790, HALF + FY + 90, alpha=ease(lt, 0.4, 0.2))
        return finish(c)
    sc.append((2.8, s_vier, [], "Viernes... otra vez la misma."))

    trio = [cutout(f, 330) for f in THREE]
    tag = pill("HASTA EL 31 DIC · ENVÍO GRATIS", 50)
    l1 = white("COMPRA 2,", 150, 0.02, "Anton.ttf")
    l2 = white("LLÉVATE 3", 150, 0.02, "Anton.ttf", RED)
    lk = cap("link en el perfil")

    def s_cta(lt, dur):
        c = bg()
        glow_under(c, W / 2, 1250, 520)
        put(c, figure(THREE[2], "celebrate", lt), W / 2, 1160, alpha=ease(lt, 0, 0.2))
        for i, (im, rot) in enumerate(zip(trio, (12, 0, -12))):
            put(c, im.rotate(rot, Image.BICUBIC, expand=True), W / 2 + (i - 1) * 300, 380 + abs(i - 1) * 40,
                alpha=ease(lt, 0.1 * i, 0.2), scale=0.9 + 0.1 * ease(lt, 0.1 * i, 0.3))
        put(c, l1, W / 2, 700, alpha=ease(lt, 0.4, 0.2))
        put(c, l2, W / 2, 860, alpha=ease(lt, 0.6, 0.2))
        put(c, tag, W / 2, 1760, alpha=ease(lt, 1.0, 0.2))
        put(c, lk, W / 2, 1850, alpha=ease(lt, 1.4, 0.2))
        return c
    sc.append((4.2, s_cta, [], "Compra dos, llévate tres. Hasta el treinta y uno. Link en el perfil."))
    return sc


ri.REELS["monitos3x2"] = build

if __name__ == "__main__":
    if sys.argv[1:2] == ["--voz"]:
        ri.voz(["monitos3x2"])
    else:
        ri.render("monitos3x2")
