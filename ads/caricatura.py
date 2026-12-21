"""Serie animada de personajes (formato "Parte 1, 2, 3" de situaciones cotidianas en México),
con personajes propios de la marca que traen puestas las jerseys reales de la tienda.

  cena1 - "La cena de fin de año · Parte 1": llegas con la del América y toda tu familia es de Chivas.

Sin precios ni fechas de entrega. Uso: python3 caricatura.py        (voz: python caricatura.py --voz)
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFilter

import generar_ads as g
from generar_ads import ease, text
from buenfin_2da50 import white, pill, RED
import reels_ideas as ri
from tiktok_serie import W, H

S = 2                     # supersampling
BW, BH = 700, 1000        # lienzo base del personaje (pies en y=980)
INK = (28, 22, 30)
WHITE = (255, 255, 255)
BLUE = (62, 120, 235)


# ------------------------------------------------------------------ utilidades
def place(c, lay, cx, cy, alpha=1.0):
    """Pega lay centrado en (cx, cy) recortando lo que se salga del lienzo."""
    if alpha <= 0.01:
        return
    x0, y0 = round(cx - lay.width / 2), round(cy - lay.height / 2)
    l, t = max(0, -x0), max(0, -y0)
    r, b = min(lay.width, c.width - x0), min(lay.height, c.height - y0)
    if r <= l or b <= t:
        return
    part = lay.crop((l, t, r, b))
    if alpha < 0.999:
        part.putalpha(part.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(part, (x0 + l, y0 + t))


def cutout(name, h):
    im = Image.open(g.SRC + name).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


_J = {}


def jer(name):
    if name not in _J:
        _J[name] = cutout(name, 330 * S)
    return _J[name]


# ------------------------------------------------------------------ personajes
TU = dict(skin=(196, 140, 104), hair="short", hc=(34, 24, 22), jersey="america110.png", pants=(46, 58, 92))
TIO = dict(skin=(170, 116, 84), hair="bald", hc=(40, 30, 28), jersey="nuevas_dic/chivas4.png", pants=(60, 52, 48),
           mustache=True)
TIA = dict(skin=(210, 156, 120), hair="long", hc=(70, 38, 26), jersey="chivas_away26.png", pants=(70, 50, 80),
           earrings=True, lashes=True)
ABUELA = dict(skin=(200, 150, 118), hair="bun", hc=(205, 205, 212), jersey="chivas3.png", pants=(110, 70, 90),
              glasses=True, lashes=True)


def person(p, expr="happy", t=0.0, pose="stand", look=0.0, h=1000):
    """Personaje plano. expr: happy, shock, angry, nervous, flat. pose: stand, wave, point."""
    L = Image.new("RGBA", (BW * S, BH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)

    def P(*v):
        return [x * S for x in v]

    skin = p["skin"]
    dark = tuple(max(0, int(c * 0.82)) for c in skin)
    bob = 4 * math.sin(t * 2 * math.pi * 0.9)
    cx = BW / 2
    j = jer(p["jersey"])
    jw = j.width / S
    jt = 330 + bob
    # piernas y zapatos
    for s in (-1, 1):
        d.rounded_rectangle(P(cx + s * 48 - 34, 620 + bob, cx + s * 48 + 34, 950), 14 * S, fill=p["pants"])
        d.ellipse(P(cx + s * 52 - 50, 932, cx + s * 52 + 44, 982), fill=(30, 26, 30))
    # brazos (detrás del jersey)
    for s in (-1, 1):
        sx, sy = cx + s * jw * 0.33, jt + 60
        if pose == "point" and s == 1:
            ex, ey = sx + 300, sy + 10 + 6 * math.sin(t * 9)
        elif pose == "wave" and s == 1:
            a = math.radians(160 + 18 * math.sin(t * 10))
            ex, ey = sx + 250 * math.sin(a), sy + 250 * math.cos(a)
        elif pose == "hips":
            ex, ey = sx + s * 120, sy + 150
        else:
            ex, ey = sx + s * 40, sy + 250
        d.line(P(sx, sy, ex, ey), fill=skin, width=46 * S)
        d.ellipse(P(ex - 30, ey - 30, ex + 30, ey + 30), fill=skin)
        if pose == "hips":
            hx, hy = cx + s * jw * 0.30, jt + 250
            d.line(P(ex, ey, hx, hy), fill=skin, width=46 * S)
            d.ellipse(P(hx - 28, hy - 28, hx + 28, hy + 28), fill=skin)
    # cuello
    d.rounded_rectangle(P(cx - 34, jt - 50, cx + 34, jt + 40), 12 * S, fill=dark)
    # jersey
    L.alpha_composite(j, (round((cx - jw / 2) * S), round(jt * S)))
    # cabeza
    hx, hy = cx, 200 + bob
    rx, ry = 112, 124
    if p["hair"] == "long":
        d.rounded_rectangle(P(hx - 135, hy - 110, hx + 135, hy + 190), 90 * S, fill=p["hc"])
    if p["hair"] == "bun":
        d.ellipse(P(hx - 62, hy - 205, hx + 62, hy - 95), fill=p["hc"])
    for s in (-1, 1):
        d.ellipse(P(hx + s * rx - 24, hy - 10, hx + s * rx + 24, hy + 44), fill=dark)
        if p.get("earrings"):
            d.ellipse(P(hx + s * rx - 10, hy + 46, hx + s * rx + 10, hy + 66), fill=(240, 196, 70))
    d.ellipse(P(hx - rx, hy - ry, hx + rx, hy + ry), fill=skin)
    hc = p["hc"]
    if p["hair"] == "short":
        d.chord(P(hx - rx - 6, hy - ry - 14, hx + rx + 6, hy + 70), 180, 360, fill=hc)
        d.polygon(P(hx - 70, hy - 70, hx + 40, hy - 100, hx + 100, hy - 40, hx + 116, hy - 60, hx + 90, hy - 110), fill=hc)
    elif p["hair"] == "long":
        d.chord(P(hx - rx - 10, hy - ry - 16, hx + rx + 10, hy + 60), 180, 360, fill=hc)
    elif p["hair"] == "bun":
        d.chord(P(hx - rx - 6, hy - ry - 8, hx + rx + 6, hy + 40), 180, 360, fill=hc)
    elif p["hair"] == "bald":
        for s in (-1, 1):
            d.pieslice(P(hx + s * rx - 40, hy - 70, hx + s * rx + 40, hy + 30), 90 if s < 0 else 270,
                       270 if s < 0 else 450, fill=hc)
    # ojos
    blink = (t % 3.1) < 0.12
    ex0 = 42
    for s in (-1, 1):
        ex, ey = hx + s * ex0, hy + 4
        if blink:
            d.line(P(ex - 20, ey, ex + 20, ey), fill=INK, width=6 * S)
        elif expr == "angry":
            d.ellipse(P(ex - 20, ey - 8, ex + 20, ey + 16), fill=WHITE)
            d.ellipse(P(ex - 9 + look * 8, ey - 4, ex + 9 + look * 8, ey + 14), fill=INK)
        else:
            big = 1.35 if expr == "shock" else 1.0
            d.ellipse(P(ex - 22 * big, ey - 26 * big, ex + 22 * big, ey + 26 * big), fill=WHITE)
            pr = 9 if expr == "shock" else 13
            d.ellipse(P(ex - pr + look * 9, ey - pr, ex + pr + look * 9, ey + pr), fill=INK)
            d.ellipse(P(ex - 4 + look * 9 + 4, ey - 8, ex + 4 + look * 9 + 4, ey), fill=WHITE)
        if p.get("lashes") and not blink:
            d.line(P(ex + s * 18, ey - 22, ex + s * 30, ey - 34), fill=INK, width=4 * S)
        # cejas
        by = ey - (48 if expr == "shock" else 38)
        if expr == "angry":
            d.line(P(ex + s * 26, by - 8, ex - s * 22, by + 10), fill=INK, width=9 * S)
        elif expr == "nervous":
            d.line(P(ex + s * 24, by + 6, ex - s * 22, by - 8), fill=INK, width=8 * S)
        else:
            d.arc(P(ex - 24, by - 6, ex + 24, by + 18), 200, 340, fill=INK, width=8 * S)
        if p.get("glasses"):
            d.ellipse(P(ex - 34, ey - 34, ex + 34, ey + 34), outline=(60, 60, 70), width=6 * S)
    if p.get("glasses"):
        d.line(P(hx - 8, hy + 2, hx + 8, hy + 2), fill=(60, 60, 70), width=6 * S)
    # nariz
    d.arc(P(hx - 16, hy + 20, hx + 16, hy + 52), 300, 60, fill=dark, width=6 * S)
    # bigote
    my = hy + 78
    if p.get("mustache"):
        d.chord(P(hx - 56, my - 24, hx + 56, my + 20), 180, 360, fill=hc)
        my += 12
    # boca
    if expr == "happy":
        d.chord(P(hx - 40, my - 26, hx + 40, my + 26), 0, 180, fill=(120, 30, 40))
    elif expr == "shock":
        d.ellipse(P(hx - 20, my - 14, hx + 20, my + 30), fill=(90, 20, 30))
    elif expr == "nervous":
        d.line(P(hx - 34, my + 6, hx - 12, my - 4, hx + 12, my + 6, hx + 34, my - 4), fill=INK, width=6 * S)
    elif expr == "angry":
        d.arc(P(hx - 32, my, hx + 32, my + 36), 200, 340, fill=INK, width=7 * S)
    else:
        d.line(P(hx - 26, my + 6, hx + 26, my + 6), fill=INK, width=7 * S)
    if expr == "nervous":  # gota de sudor
        sx, sy = hx + rx - 10, hy - 60 + (t * 60) % 40
        d.polygon(P(sx, sy - 26, sx - 14, sy + 4, sx + 14, sy + 4), fill=(140, 200, 255))
        d.ellipse(P(sx - 14, sy - 8, sx + 14, sy + 18), fill=(140, 200, 255))
    out = L.resize((round(BW * h / BH), h), Image.LANCZOS)
    return out


def head_y(h):
    """Distancia del centro del lienzo al centro de la cabeza, para encuadres cerrados."""
    return (0.5 - 0.2) * h


# ------------------------------------------------------------------ escenario
def room():
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(c)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(52 - 22 * k), int(36 - 14 * k), int(78 - 30 * k), 255))
    floor = 1500
    d.rectangle([0, floor, W, H], fill=(58, 40, 36, 255))
    for x in range(-200, W + 200, 140):
        d.line([(x, floor), (x - 260, H)], fill=(48, 33, 30, 255), width=4)
    d.rectangle([0, floor - 26, W, floor], fill=(40, 28, 46, 255))
    # ventana con la noche
    d.rounded_rectangle([90, 560, 430, 1060], 18, fill=(18, 22, 52, 255), outline=(30, 22, 40, 255), width=22)
    d.ellipse([300, 620, 380, 700], fill=(246, 232, 180, 255))
    for i, (x, y) in enumerate(((150, 640), (220, 760), (170, 900), (360, 860), (260, 980), (330, 1000))):
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, 200))
    d.line([(260, 560), (260, 1060)], fill=(30, 22, 40, 255), width=14)
    d.line([(90, 810), (430, 810)], fill=(30, 22, 40, 255), width=14)
    # cuadro en la pared
    d.rounded_rectangle([620, 640, 900, 860], 10, fill=(90, 60, 40, 255))
    d.rectangle([640, 660, 880, 840], fill=(200, 30, 40, 255))
    d.polygon([(640, 840), (720, 740), (800, 840)], fill=(250, 250, 250, 255))
    d.polygon([(740, 840), (820, 770), (880, 840)], fill=(30, 60, 150, 255))
    # papel picado
    cols = [(232, 64, 90), (250, 180, 60), (80, 190, 140), (90, 140, 240), (200, 90, 220)]
    for row, (y0, sag) in enumerate(((420, 50), (500, 40))):
        pts = [(x, y0 + sag * math.sin(math.pi * x / W)) for x in range(0, W + 1, 20)]
        d.line(pts, fill=(220, 220, 220, 255), width=3)
        for i, x in enumerate(range(30 + row * 60, W, 120)):
            y = y0 + sag * math.sin(math.pi * x / W)
            d.rectangle([x - 42, y, x + 42, y + 70], fill=cols[(i + row) % 5] + (255,))
            d.polygon([(x - 42, y + 70), (x, y + 96), (x + 42, y + 70)], fill=cols[(i + row) % 5] + (255,))
            d.ellipse([x - 10, y + 22, x + 10, y + 42], fill=(52, 36, 78, 255))
    # luz cálida de lámpara
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([200, 500, 900, 1500], fill=(255, 190, 110, 60))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(160)))
    return c


def door_bg(B):
    """Variante del cuarto con la puerta abierta a la derecha (para la entrada)."""
    c = B.copy()
    d = ImageDraw.Draw(c)
    d.rectangle([700, 760, 1010, 1500], fill=(16, 14, 30, 255))
    d.rectangle([680, 740, 1030, 1500], outline=(96, 62, 44, 255), width=26)
    d.polygon([(1010, 760), (1070, 720), (1070, 1540), (1010, 1500)], fill=(120, 78, 54, 255))
    return c


# ------------------------------------------------------------------ textos
def caption(words, hl, maxw=W - 100):
    """Subtítulo en segunda persona con una palabra resaltada; parte en dos renglones si no cabe."""
    one = _caption(words, hl)
    if one.width <= maxw:
        return one
    ws = words.split()
    k = len(ws) // 2
    a, b = _caption(" ".join(ws[:k]), hl), _caption(" ".join(ws[k:]), hl)
    out = Image.new("RGBA", (max(a.width, b.width), a.height + b.height - 10), (0, 0, 0, 0))
    out.alpha_composite(a, ((out.width - a.width) // 2, 0))
    out.alpha_composite(b, ((out.width - b.width) // 2, a.height - 10))
    return out


def _caption(words, hl):
    px = 66
    parts = []
    for w in words.split():
        key = w.strip(".,¡!¿?…").lower() == hl.lower()
        parts.append((text(w, "Poppins-Bold.ttf", px, WHITE), key))
    gap = 18
    tw = sum(im.width for im, _ in parts) + gap * (len(parts) - 1) + 40
    hh = max(im.height for im, _ in parts) + 30
    out = Image.new("RGBA", (tw, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    x = 20
    for im, key in parts:
        y = (hh - im.height) // 2
        if key:
            d.rounded_rectangle([x - 10, y - 6, x + im.width + 10, y + im.height + 6], 14, fill=RED + (255,))
        out.alpha_composite(im, (x, y))
        x += im.width + gap
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sh.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.7)))
    sh.alpha_composite(out)
    return sh


def outlined(s, px, fill, stroke=(255, 255, 255), sw=10):
    f = g.font("Anton.ttf", px)
    bb = f.getbbox(s, stroke_width=sw)
    im = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im


def bubble(s, px=56):
    t = text(s, "Poppins-Bold.ttf", px, INK)
    b = Image.new("RGBA", (t.width + 80, t.height + 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 0, b.width - 1, t.height + 60], 40, fill=WHITE + (255,))
    d.polygon([(70, t.height + 58), (130, t.height + 58), (60, b.height - 1)], fill=WHITE + (255,))
    b.alpha_composite(t, (40, 30))
    return b


# ------------------------------------------------------------------ reel
def cena1():
    B = room()
    BD = door_bg(B)
    parte = outlined("PARTE", 70, WHITE, INK, 6)
    uno = outlined("1", 210, BLUE, WHITE, 10)
    titulo = [outlined("LA CENA DE", 92, WHITE, INK, 8), outlined("FIN DE AÑO", 120, RED, WHITE, 8)]
    CAPY = 1700

    def header(c, a=1.0):
        place(c, parte, W / 2, 110, a)
        place(c, uno, W / 2, 250, a)

    sc = []

    def s0(lt, dur):
        c = BD.copy()
        header(c)
        k = ease(lt, 0.3, 0.8)
        place(c, person(TU, "happy", lt, "stand", -0.6, 860), 860 - 220 * k, 1500 - 430)
        place(c, titulo[0], W / 2, 1530, ease(lt, 0, 0.2))
        place(c, titulo[1], W / 2, 1650, ease(lt, 0.15, 0.2))
        return c
    sc.append((2.6, s0, [], "La cena de fin de año. Parte uno."))

    cap1 = caption("Llegas a la cena de fin de año…", "cena")

    def s1(lt, dur):
        c = BD.copy()
        header(c)
        place(c, person(TU, "happy", lt, "wave", 0, 980), 560, 1500 - 490)
        place(c, cap1, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((2.8, s1, [], "Llegas a la cena de fin de año…"))

    cap2 = caption("con tu jersey del América", "América")

    def s2(lt, dur):
        c = B.copy()
        header(c)
        z = 1.0 + 0.12 * ease(lt, 0, 1.6)
        hh = round(1250 * z)
        place(c, person(TU, "happy", lt, "hips", 0, hh), W / 2, 1560 - hh / 2 + 140)
        place(c, cap2, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((2.6, s2, [], "con tu jersey, del América."))

    cap3 = caption("y todos en tu familia son de Chivas", "Chivas")
    bang = outlined("!", 120, RED, WHITE, 6)

    def s3(lt, dur):
        c = B.copy()
        header(c)
        turned = lt > 0.7
        e = "shock" if turned else "happy"
        lk = 0.0 if turned else -1.0
        for i, (p, x, hh) in enumerate(((TIA, 210, 820), (TIO, 540, 880), (ABUELA, 870, 720))):
            place(c, person(p, e, lt + i, "stand", lk, hh), x, 1500 - hh / 2 + 10)
            if turned:
                place(c, bang, x + 90, 1500 - hh - 10 + 10 * math.sin(lt * 12 + i), ease(lt, 0.7 + 0.08 * i, 0.1))
        place(c, cap3, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((3.0, s3, [], "Y todos en tu familia, son de las Chivas."))

    cap4 = caption("Tu tío te mira feo…", "feo")

    def s4(lt, dur):
        c = B.copy()
        hh = 2300
        e = "angry" if lt > 0.5 else "flat"
        place(c, person(TIO, e, lt, "stand", 0, hh), W / 2, 760 + head_y(hh) - 60 * ease(lt, 0, 2.0))
        place(c, cap4, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((2.4, s4, [], "Tu tío, te mira feo."))

    cap5 = caption("y tu abuela te dice:", "abuela")
    bub = bubble("¡Aquí no entras así!")

    def s5(lt, dur):
        c = BD.copy()
        header(c)
        place(c, person(ABUELA, "angry", lt, "point", 1.0, 820), 380, 1500 - 400)
        place(c, bub, 600, 660, ease(lt, 0.4, 0.15))
        place(c, cap5, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((3.0, s5, [], "Y tu abuela te dice: ¡aquí no entras así!"))

    cap6 = caption("¿Qué harías tú?", "tú")
    cont = outlined("CONTINUARÁ…", 110, WHITE, INK, 8)
    tag = pill("JERSEYS DE LOS DOS EQUIPOS · LINK EN EL PERFIL", 40)

    def s6(lt, dur):
        c = B.copy()
        header(c)
        hh = 1500
        place(c, person(TU, "nervous", lt, "stand", 0.8, hh), W / 2, 1640 - hh / 2 + 260)
        place(c, cap6, W / 2, 1560, ease(lt, 0, 0.12))
        place(c, cont, W / 2, 1700, ease(lt, 0.9, 0.2))
        place(c, tag, W / 2, 1830, ease(lt, 1.3, 0.2))
        return c
    sc.append((3.6, s6, [], "¿Qué harías tú? Continuará."))
    return sc


def heart(r, col=RED):
    im = Image.new("RGBA", (4 * r, 4 * r), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, 2 * r, 2 * r], fill=col + (255,))
    d.ellipse([2 * r, 0, 4 * r, 2 * r], fill=col + (255,))
    d.polygon([(int(0.15 * r), int(1.5 * r)), (int(3.85 * r), int(1.5 * r)), (2 * r, 4 * r)], fill=col + (255,))
    return im


def cena2():
    B = room()
    BD = door_bg(B)
    parte = outlined("PARTE", 70, WHITE, INK, 6)
    dos = outlined("2", 210, BLUE, WHITE, 10)
    titulo = [outlined("LA CENA DE", 92, WHITE, INK, 8), outlined("FIN DE AÑO", 120, RED, WHITE, 8)]
    CAPY = 1700
    TU2 = dict(TU, jersey="nuevas_dic/chivas4.png")

    def header(c, a=1.0):
        place(c, parte, W / 2, 110, a)
        place(c, dos, W / 2, 250, a)

    sc = []

    def s0(lt, dur):
        c = BD.copy()
        header(c)
        place(c, person(TU, "nervous", lt, "stand", -0.6, 860), 860, 1500 - 430)
        place(c, titulo[0], W / 2, 1530, ease(lt, 0, 0.2))
        place(c, titulo[1], W / 2, 1650, ease(lt, 0.15, 0.2))
        return c
    sc.append((2.6, s0, [], "La cena de fin de año. Parte dos."))

    cap1 = caption("Tu abuela no te deja entrar…", "abuela")

    def s1(lt, dur):
        c = BD.copy()
        header(c)
        place(c, person(ABUELA, "angry", lt, "point", 1.0, 760), 330, 1500 - 370)
        place(c, person(TU, "nervous", lt, "stand", -0.8, 860), 860, 1500 - 430)
        place(c, cap1, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((2.8, s1, [], "Tu abuela no te deja entrar…"))

    cap2 = caption("pero tú vienes preparado", "preparado")
    wink = outlined("JE JE", 90, WHITE, INK, 6)

    def s2(lt, dur):
        c = B.copy()
        header(c)
        hh = 1250
        place(c, person(TU, "happy", lt, "hips", 0.0, hh), W / 2, 1560 - hh / 2 + 140)
        place(c, wink, 820, 560 + 8 * math.sin(lt * 8), ease(lt, 0.5, 0.15))
        place(c, cap2, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((2.6, s2, [], "Pero tú vienes preparado."))

    cap3 = caption("Te quitas la del América…", "América")
    cap4 = caption("¡y abajo traías la de Chivas!", "Chivas")
    HH = 1250
    top = 1560 - HH + 140            # y de la parte superior del lienzo del personaje
    am = cutout("america110.png", round(330 * HH / BH))
    jy = top + (330 + 165) * HH / BH  # centro del jersey en pantalla

    def s3(lt, dur):
        c = B.copy()
        header(c)
        place(c, person(TU2, "happy", lt, "stand", 0.0, HH), W / 2, top + HH / 2)
        k = ease(lt, 0.9, 0.9)
        place(c, am, W / 2, jy - 900 * k, 1.0 - 0.6 * k)
        place(c, cap3, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((2.8, s3, [], "Te quitas la del América…"))

    def s4(lt, dur):
        c = B.copy()
        header(c)
        place(c, person(TU2, "happy", lt, "wave", 0.0, HH), W / 2, top + HH / 2)
        k = (lt) / 0.4
        if k <= 1:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            r = 120 + 380 * k
            ImageDraw.Draw(lay).ellipse([W / 2 - r, jy - r, W / 2 + r, jy + r], fill=(255, 255, 255, int(220 * (1 - k))))
            c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))
        place(c, cap4, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((2.6, s4, [], "¡Y abajo traías la de Chivas!"))

    cap5 = caption("y tu abuela te sirve doble pozole", "pozole")
    hts = [heart(r) for r in (16, 22, 28)]

    def s5(lt, dur):
        c = B.copy()
        header(c)
        for i, (p, x, hh, pose) in enumerate(((TIA, 170, 800, "stand"), (TIO, 410, 860, "hips"),
                                             (ABUELA, 640, 720, "wave"), (TU2, 880, 860, "wave"))):
            place(c, person(p, "happy", lt + i, pose, 0.0, hh), x, 1500 - hh / 2 + 10)
        for i in range(9):
            ph = (lt * 0.6 + i / 9) % 1.0
            x = 120 + (i * 113) % 860 + 20 * math.sin(lt * 3 + i)
            place(c, hts[i % 3], x, 640 - ph * 300, math.sin(ph * math.pi))
        place(c, cap5, W / 2, CAPY, ease(lt, 0, 0.12))
        return c
    sc.append((3.0, s5, [], "Y tu abuela te sirve doble pozole."))

    cap6 = caption("Moraleja: siempre trae una de repuesto", "repuesto")
    tag = pill("3X2 HASTA EL 31 DIC · LINK EN EL PERFIL", 44)
    trio = [cutout(f, 300) for f in ("america110.png", "nuevas_dic/chivas4.png", "chivas_away26.png")]

    def s6(lt, dur):
        c = B.copy()
        header(c)
        for i, (im, rot) in enumerate(zip(trio, (10, 0, -10))):
            place(c, im.rotate(rot, Image.BICUBIC, expand=True), W / 2 + (i - 1) * 290, 900 + abs(i - 1) * 40,
                  ease(lt, 0.1 * i, 0.2))
        place(c, cap6, W / 2, 1380, ease(lt, 0, 0.12))
        place(c, outlined("COMPRA 2, LLÉVATE 3", 96, WHITE, INK, 8), W / 2, 1600, ease(lt, 0.6, 0.2))
        place(c, tag, W / 2, 1760, ease(lt, 1.0, 0.2))
        return c
    sc.append((3.8, s6, [], "Moraleja: siempre trae una de repuesto. Compra dos, llévate tres."))
    return sc


ri.REELS["cena1"] = cena1
ri.REELS["cena2"] = cena2

if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--voz"]:
        ri.voz(args[1:] or ["cena1"])
    else:
        for n in args or ["cena1"]:
            ri.render(n)
