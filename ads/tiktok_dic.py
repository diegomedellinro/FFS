"""4 videos verticales para TikTok (diciembre 2026), estilo de marca, sin voz
(en TikTok se les pone un sonido en tendencia al publicar).

  1. final      - Final Cruz Azul vs Chivas: "pide la de tu equipo"
  2. navidad    - "El regalo que sí van a usar" + 2 jerseys por $1,500
  3. promo      - La escalera de precios: 1 = $800, 2 = $1,500, 3 = $1,600
  4. retros     - Las retro más pedidas (lo que más vende en Shop)

El CTA lleva a la web (Instagram ya no está disponible). Uso: python3 tiktok_dic.py [nombre]
"""
import os
import subprocess
import sys
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, text, ease, back, background
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import red, white, pill, RED, GREY, WHITE

OUT = g.HERE + "out/tiktok_dic/"
W, H, FPS = 1080, 1920, 30
BLUE = (20, 60, 170)
CHIV_R = (190, 20, 30)
GREEN = (20, 120, 60)
WEB = "FOOTBALLFRENZYSHOP.STORE"


def bg(c1=(150, 10, 18), c2=None):
    glows = [(0.5, 0.55, 0.8, c1, 0.7)] + ([(0.5, 0.05, 0.5, c2, 0.35)] if c2 else [])
    c = background(W, H, glows=tuple(glows)).copy()
    d = ImageDraw.Draw(c)
    for y in (60, H - 60):
        d.line([(60, y), (W - 60, y)], fill=RED, width=3)
    return c


def pop(c, lay, x, y, t, t0, dur=0.4):
    k = back(t, t0, dur)
    if k > 0.01:
        put(c, lay, x, y, alpha=min(1, ease(t, t0, 0.15)), scale=max(0.05, k))


def slide(c, lay, x, y, t, t0, dx=0, dy=70, dur=0.4):
    k = ease(t, t0, dur)
    if k > 0.01:
        put(c, lay, x + dx * (1 - k), y + dy * (1 - k), alpha=k)


def vs_disc():
    v = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
    ImageDraw.Draw(v).ellipse([0, 0, 179, 179], fill=RED + (255,), outline=WHITE + (255,), width=6)
    tv = text("VS", "Anton.ttf", 86, WHITE, 0.02)
    v.alpha_composite(tv, ((180 - tv.width) // 2, (180 - tv.height) // 2))
    return v


def price_card(n, price, note, col, w=900, h=250):
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, w - 1, h - 1], radius=34, fill=(18, 18, 22, 235), outline=col + (255,), width=5)
    a = text(n, "Anton.ttf", 92, WHITE, 0.02)
    b = text(price, "Anton.ttf", 120, col, 0.01)
    c = text(note, "MontB.ttf", 30, (210, 210, 215), 0.05)
    card.alpha_composite(a, (50, (h - a.height) // 2 - 18))
    card.alpha_composite(b, (w - b.width - 50, (h - b.height) // 2 - 18))
    card.alpha_composite(c, (50, h - c.height - 26))
    return card


def snow(c, t, n=70, seed=7):
    import random
    rnd = random.Random(seed)
    d = ImageDraw.Draw(c)
    for _ in range(n):
        x0, sp, r, ph = rnd.uniform(0, W), rnd.uniform(90, 220), rnd.uniform(3, 8), rnd.uniform(0, H)
        y = (ph + sp * t) % (H + 40) - 20
        x = x0 + 18 * __import__("math").sin(t * 1.3 + ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 190))


# ------------------------------------------------------------------ videos

def v_final():
    B1, B2, B3 = bg(), bg(BLUE, CHIV_R), bg()
    CRUZ = jersey("encargo/cruzazul.png", 560, -6)
    CHIV = jersey("encargo/chivas.png", 560, 6)
    CRUZ_S = jersey("encargo/cruzazul.png", 470, -8)
    CHIV_S = jersey("encargo/chivas.png", 470, 8)
    VS = vs_disc()

    def f(t):
        if t < 3.2:
            c, lt = B1.copy(), t
            put(c, white("LA FINAL", 190, 0.01), W / 2, 560)       # gancho visible desde el cuadro 0
            pop(c, red("YA LLEGÓ", 210, 0.01), W / 2, 790, lt, 0.15)
            slide(c, pill("IDA HOY · VUELTA DOMINGO 13", 52), W / 2, 1010, lt, 0.6)
            slide(c, white("CRUZ AZUL VS CHIVAS", 70, 0.03), W / 2, 1160, lt, 1.2)
            pop(c, badge(200), W / 2, 1450, lt, 1.6, 0.5)
        elif t < 7.0:
            c, lt = B2.copy(), t - 3.2
            slide(c, CRUZ, W / 2 - 240, 820, lt, 0.0, dx=-200, dy=0)
            slide(c, CHIV, W / 2 + 240, 840, lt, 0.1, dx=200, dy=0)
            pop(c, VS, W / 2, 830, lt, 0.5)
            slide(c, white("¿AZUL O", 150, 0.01), W / 2, 1290, lt, 0.8)
            slide(c, red("ROJIBLANCO?", 150, 0.01), W / 2, 1460, lt, 1.1)
            slide(c, white("COMENTA TU EQUIPO", 46, 0.08, "MontB.ttf"), W / 2, 1610, lt, 2.0)
        else:
            c, lt = B3.copy(), t - 7.0
            pop(c, badge(200), W / 2, 360, lt, 0.0, 0.5)
            slide(c, white("PIDE LA JERSEY", 110, 0.01), W / 2, 590, lt, 0.2)
            slide(c, red("DE TU EQUIPO", 120, 0.01), W / 2, 720, lt, 0.35)
            pop(c, CRUZ_S, W / 2 - 220, 1030, lt, 0.5)
            pop(c, CHIV_S, W / 2 + 220, 1050, lt, 0.6)
            slide(c, pill("2 JERSEYS POR $1,500", 60), W / 2, 1360, lt, 1.2)
            slide(c, pill(WEB, 46, WHITE, (20, 20, 24)), W / 2, 1480, lt, 1.8)
            slide(c, white("ENVÍO GRATIS A TODO MÉXICO", 34, 0.1, "MontB.ttf"), W / 2, 1590, lt, 2.4)
        return c
    return f, 11.5


def v_navidad():
    GREEN_BG = bg((150, 10, 18), GREEN)
    J = [jersey("rm1718.png", 600, -7), jersey("arg_last.png", 600, 0), jersey("barca_away.png", 600, 7)]
    PAIR = [jersey("rm1718.png", 470, -8), jersey("arg_last.png", 470, 8)]

    def f(t):
        c = GREEN_BG.copy()
        snow(c, t)
        if t < 3.0:
            lt = t
            put(c, white("EL REGALO", 180, 0.01), W / 2, 600)
            pop(c, red("QUE SÍ VAN", 170, 0.01), W / 2, 820, lt, 0.2)
            pop(c, red("A USAR", 170, 0.01), W / 2, 1010, lt, 0.4)
            pop(c, badge(200), W / 2, 1360, lt, 1.0, 0.5)
        elif t < 7.5:
            lt = t - 3.0
            i = min(2, int(lt / 1.5))
            k = lt - i * 1.5
            put(c, J[i], W / 2 + 160 * (1 - ease(k, 0, 0.35)), 820, alpha=ease(k, 0, 0.25))
            labels = ["RETRO REAL MADRID 17/18", "ARGENTINA LAST DANCE", "BARCELONA VISITANTE 26/27"]
            slide(c, pill(labels[i], 46), W / 2, 1300, k, 0.15)
            put(c, white("PARA EL QUE VIVE EL FUTBOL", 52, 0.06, "MontB.ttf"), W / 2, 1480)
        else:
            lt = t - 7.5
            pop(c, PAIR[0], W / 2 - 210, 640, lt, 0.0)
            pop(c, PAIR[1], W / 2 + 210, 660, lt, 0.12)
            slide(c, white("2 JERSEYS", 150, 0.01), W / 2, 1010, lt, 0.4)
            slide(c, red("POR $1,500", 170, 0.01), W / 2, 1200, lt, 0.6)
            slide(c, white("UNA PARA TI, OTRA PARA REGALAR", 40, 0.06, "MontB.ttf"), W / 2, 1340, lt, 1.0)
            slide(c, pill(WEB, 46, WHITE, (20, 20, 24)), W / 2, 1470, lt, 1.5)
            slide(c, white("PIDE CON TIEMPO PARA QUE LLEGUE EN NAVIDAD", 30, 0.08, "MontB.ttf"), W / 2, 1580, lt, 2.0)
        return c
    return f, 12.0


def v_promo():
    B = bg()
    ONE = jersey("rm_away.png", 360, 0)
    TWO = [jersey("rm_away.png", 330, -8), jersey("barca_away.png", 330, 8)]
    cards = [("1 JERSEY", "$800", "PRECIO NORMAL", GREY),
             ("2 JERSEYS", "$1,500", "PROMO NUEVA · SIN CÓDIGO", RED),
             ("3 JERSEYS", "$1,600", "3X2 · LA TERCERA GRATIS", (236, 196, 92))]

    def f(t):
        c = B.copy()
        if t < 2.6:
            lt = t
            put(c, white("¿CUÁNTO PAGAS", 140, 0.01), W / 2, 640)
            pop(c, red("SI LLEVAS MÁS?", 140, 0.01), W / 2, 820, lt, 0.2)
            pop(c, ONE, W / 2 - 170, 1260, lt, 0.6)
            pop(c, TWO[0], W / 2 + 130, 1260, lt, 0.8)
            pop(c, TWO[1], W / 2 + 230, 1280, lt, 0.95)
        elif t < 8.4:
            lt = t - 2.6
            put(c, white("ENTRE MÁS, MENOS PAGAS", 70, 0.03), W / 2, 330)
            for i, (n, p, note, col) in enumerate(cards):
                t0 = 0.2 + i * 1.4
                k = ease(lt, t0, 0.4)
                if k > 0.01:
                    put(c, price_card(n, p, note, col), W / 2 + 120 * (1 - k), 680 + i * 330, alpha=k)
            slide(c, white("SE APLICA SOLO EN EL CARRITO", 38, 0.08, "MontB.ttf"), W / 2, 1640, lt, 4.4)
        else:
            lt = t - 8.4
            pop(c, badge(220), W / 2, 520, lt, 0.0, 0.5)
            slide(c, white("ARMA TU COMBO", 130, 0.01), W / 2, 820, lt, 0.2)
            slide(c, red("+200 JERSEYS", 130, 0.01), W / 2, 980, lt, 0.4)
            slide(c, pill(WEB, 46, WHITE, (20, 20, 24)), W / 2, 1180, lt, 0.9)
            slide(c, white("ENVÍO GRATIS A TODO MÉXICO", 34, 0.1, "MontB.ttf"), W / 2, 1290, lt, 1.4)
        return c
    return f, 11.5


def v_retros():
    B = bg((120, 10, 18), (236, 196, 92))
    # cuenta regresiva #5 -> #1 segun pedidos de 2026 (RM 17/18 es la mas vendida)
    items = [("encargo/toluca99.png", "TOLUCA 99/00", "LIGA MX"),
             ("arg06.png", "ARGENTINA 2006", "MESSI"),
             ("kaka.png", "AC MILAN 06/07", "KAKÁ"),
             ("mu0708.png", "MAN UNITED 07/08", "CHAMPIONS"),
             ("rm1718.png", "REAL MADRID 17/18", "CRISTIANO RONALDO")]
    J = [jersey(f, 640, 0) for f, _, _ in items]
    SEG = 1.5

    def f(t):
        c = B.copy()
        if t < 2.6:
            lt = t
            put(c, white("LAS RETRO", 190, 0.01), W / 2, 640)
            pop(c, red("MÁS PEDIDAS", 170, 0.01), W / 2, 860, lt, 0.2)
            slide(c, pill("TOP 5 · DICIEMBRE", 54), W / 2, 1080, lt, 0.6)
            pop(c, badge(200), W / 2, 1400, lt, 1.0, 0.5)
        elif t < 2.6 + SEG * 5:
            lt = t - 2.6
            i = min(4, int(lt / SEG))
            k = lt - i * SEG
            num = text(f"#{5 - i}", "Anton.ttf", 150, RED, 0.01)
            put(c, num, W / 2, 330, alpha=ease(k, 0, 0.2))
            put(c, J[i], W / 2, 900, alpha=ease(k, 0, 0.2), scale=0.88 + 0.12 * ease(k, 0, 0.5))
            slide(c, white(items[i][1], 90, 0.02), W / 2, 1380, k, 0.1)
            slide(c, pill(items[i][2], 46), W / 2, 1510, k, 0.25)
        else:
            lt = t - 2.6 - SEG * 5
            pop(c, badge(200), W / 2, 420, lt, 0.0, 0.5)
            slide(c, white("¿CUÁL ES TU", 140, 0.01), W / 2, 700, lt, 0.2)
            slide(c, red("FAVORITA?", 160, 0.01), W / 2, 880, lt, 0.35)
            slide(c, pill("2 JERSEYS POR $1,500", 60), W / 2, 1110, lt, 0.8)
            slide(c, pill(WEB, 46, WHITE, (20, 20, 24)), W / 2, 1230, lt, 1.2)
            slide(c, white("ENVÍO GRATIS A TODO MÉXICO", 34, 0.1, "MontB.ttf"), W / 2, 1340, lt, 1.6)
        return c
    return f, 2.6 + SEG * 5 + 3.5


VIDEOS = {"final": v_final, "navidad": v_navidad, "promo": v_promo, "retros": v_retros}


def render(name):
    f, total = VIDEOS[name]()
    path = f"{OUT}tiktok-{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-preset", "medium", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    prev = None
    for n in range(int(total * FPS)):
        t = n / FPS
        c = f(t)
        ff.stdin.write(c.convert("RGB").tobytes())
        prev = c
    ff.stdin.close()
    ff.wait()
    prev.convert("RGB").save(f"{OUT}tiktok-{name}-final.jpg", quality=85)
    f(0).convert("RGB").save(f"{OUT}tiktok-{name}-portada.jpg", quality=85)
    print("ok", name, total)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in (sys.argv[1:] or VIDEOS):
        render(name)
