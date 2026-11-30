"""Cyber Monday 'El carrito hackeado': reel 1080x1920 (~15 s) con estética de terminal + glitch,
historia de encuesta (3x2 o 5x3) e historia con espacio para el sticker de cuenta regresiva.
Uso: python3 cyber_monday.py
"""
import math
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import generar_ads as g
from generar_ads import put, text, ease, back, background
from hf_ads import badge
from buenfin_logo import jersey, shadow
from buenfin_2da50 import red, white, pill, RED, GREY, WHITE

OUT = g.HERE + "out/cyber_monday/"
W, H, FPS, DUR = 1080, 1920, 30, 15.0
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
NEON = (255, 40, 60)
URL = "footballfrenzyshop.store"


def bg():
    c = background(W, H, glows=((0.5, 0.55, 0.8, (110, 6, 14), 0.55),)).copy()
    d = ImageDraw.Draw(c)
    for y in range(0, H, 6):                      # CRT scanlines
        d.line([(0, y), (W, y)], fill=(0, 0, 0, 70), width=2)
    for x in range(0, W, 90):                     # faint grid
        d.line([(x, 0), (x, H)], fill=(255, 30, 50, 14), width=1)
    for y in range(0, H, 90):
        d.line([(0, y), (W, y)], fill=(255, 30, 50, 14), width=1)
    return c


BG = bg()


def mono(s, px, col=NEON):
    f = ImageFont.truetype(MONO, px)
    bb = f.getbbox(s or " ")
    im = Image.new("RGBA", (bb[2] + 8, bb[3] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 4), s, font=f, fill=col)
    return im


def typed(c, s, x, y, t, t0, cps=28, px=44, col=NEON, cursor=True):
    """Typewriter text, left-aligned at x."""
    n = int(max(0, t - t0) * cps)
    if t < t0:
        return
    part = s[:n]
    lay = mono(part + ("█" if cursor and (int(t * 3) % 2 == 0 or n < len(s)) else ""), px, col)
    c.alpha_composite(lay, (int(x), int(y)))


def glitch(c, k, seed):
    """RGB split + horizontal slice shifts. k 0..1."""
    if k <= 0.01:
        return c
    a = np.asarray(c.convert("RGB")).copy()
    rng = np.random.default_rng(seed)
    sh = int(18 * k)
    a[..., 0] = np.roll(a[..., 0], sh, axis=1)
    a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
    for _ in range(int(10 * k)):
        y0 = rng.integers(0, H - 60)
        hh = rng.integers(10, 80)
        a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], rng.integers(-90, 90), axis=1)
    return Image.fromarray(a).convert("RGBA")


def pop(c, lay, x, y, t, t0, dur=0.35):
    k = back(t, t0, dur)
    if k > 0.01:
        put(c, lay, x, y, alpha=min(1, ease(t, t0, 0.12)), scale=max(0.05, k))


def slide(c, lay, x, y, t, t0, dy=60, dur=0.3):
    k = ease(t, t0, dur)
    if k > 0.01:
        put(c, lay, x, y + dy * (1 - k), alpha=k)


def window(w, h, title):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(10, 10, 12, 235), outline=NEON + (255,), width=3)
    d.rectangle([3, 3, w - 4, 56], fill=(30, 8, 12, 255))
    for i, col in enumerate(((255, 80, 80), (255, 190, 60), (90, 220, 120))):
        d.ellipse([24 + i * 34, 18, 46 + i * 34, 40], fill=col)
    im.alpha_composite(mono(title, 24, (230, 230, 230)), (140, 14))
    return shadow(im, 0.6, 16)


J3 = [jersey(n, 300, r) for n, r in (("cl_fcb_home26.png", -8), ("rm_home26_v2.png", 0), ("america110.png", 8))]
J5 = [jersey(n, 230, r) for n, r in (("encargo/chivas.png", -10), ("cl_fcb_home26.png", -5), ("rm_home26_v2.png", 0),
                                     ("psg_home26.png", 5), ("america110.png", 10))]
WIN = window(940, 920, "carrito.exe")
LOGO = badge(300)


def price_swap(c, old, new, x, y, t, t0):
    """Old total gets deleted char by char, then new one is typed."""
    lt = t - t0
    if lt < 0:
        return
    keep = max(0, len(old) - int(lt * 14))
    if keep > 0:
        lay = mono(old[:keep] + "█", 96, (200, 200, 205))
    else:
        lt2 = lt - len(old) / 14
        n = min(len(new), int(lt2 * 12))
        lay = mono(new[:n] + ("█" if n < len(new) else ""), 110, NEON)
    put(c, lay, x, y)


def cart(c, t, t0, jers, old, new, label):
    lt = t - t0
    k = ease(t, t0, 0.3)
    put(c, WIN, W / 2, 1020 + 300 * (1 - k), alpha=k)
    n = len(jers)
    sp = 270 if n == 3 else 168
    for i, j in enumerate(jers):
        pop(c, j, W / 2 + (i - (n - 1) / 2) * sp, 860, lt, 0.25 + i * 0.12)
    typed(c, f"> items: {n}", 150, 1060, lt, 0.6, px=38, cursor=False)
    typed(c, "> total:", 150, 1130, lt, 0.9, px=38, cursor=False)
    price_swap(c, old, new, W / 2, 1270, t, t0 + 1.2)
    if lt > 2.6:
        pop(c, pill(label, 52), W / 2, 1410, lt, 2.6)


def frame(t):
    c = BG.copy()
    gk = 0.0
    if t < 2.0:                                                  # boot
        typed(c, "> conectando...", 90, 700, t, 0.2, px=46)
        typed(c, f"> {URL}", 90, 780, t, 0.8, px=46)
        typed(c, "> acceso concedido_", 90, 860, t, 1.5, px=46, cursor=False)
        gk = 0.9 if 1.85 < t < 2.0 else 0
    elif t < 4.0:                                                # logo + CYBER MONDAY
        lt = t - 2.0
        pop(c, LOGO, W / 2, 640, lt, 0.0, 0.4)
        pop(c, white("CYBER", 230, 0.02), W / 2, 960, lt, 0.25)
        pop(c, red("MONDAY", 230, 0.02), W / 2, 1180, lt, 0.4)
        slide(c, mono("> hackeamos el carrito", 40), W / 2, 1360, lt, 0.8)
        gk = max(0, 1 - lt / 0.35) + (0.6 if 1.85 < lt < 2.0 else 0)
    elif t < 8.0:
        lt = t - 4.0
        put(c, white("3 JERSEYS", 110, 0.01), W / 2, 330, alpha=ease(lt, 0, 0.3))
        cart(c, t, 4.0, J3, "$2,400", "$1,600", "3x2 ACTIVADO")
        gk = 0.7 if 3.85 < lt < 4.0 else 0
    elif t < 11.6:
        lt = t - 8.0
        put(c, white("5 JERSEYS", 110, 0.01), W / 2, 330, alpha=ease(lt, 0, 0.3))
        cart(c, t, 8.0, J5, "$4,000", "$2,400", "5x3 ACTIVADO")
        gk = max(0, 0.6 - lt / 0.3) + (0.7 if 3.45 < lt < 3.6 else 0)
    elif t < 13.6:                                               # countdown
        lt = t - 11.6
        pop(c, red("ÚLTIMAS HORAS", 150, 0.01), W / 2, 640, lt, 0.0)
        sec = 59 - int(lt * 12) % 60
        put(c, mono(f"23:59:{sec:02d}", 170), W / 2, 900)
        slide(c, white("TERMINA MAÑANA 1 DE DIC · 23:59", 56, 0.03), W / 2, 1110, lt, 0.4)
        gk = max(0, 0.6 - lt / 0.3)
    else:                                                        # close
        lt = t - 13.6
        pop(c, LOGO, W / 2, 720, lt, 0.0, 0.4)
        slide(c, pill("AUTOMÁTICO EN EL CARRITO · ENVÍO GRATIS", 42), W / 2, 1000, lt, 0.2)
        slide(c, mono(f"> {URL}", 46, WHITE), W / 2, 1100, lt, 0.35)
        gk = max(0, 0.5 - lt / 0.3)
    c = glitch(c, gk, int(t * 30))
    if t < 0.15:
        c = Image.blend(Image.new("RGBA", c.size, (0, 0, 0, 255)), c, t / 0.15)
    if t > DUR - 0.25:
        c = Image.blend(c, Image.new("RGBA", c.size, (0, 0, 0, 255)), (t - (DUR - 0.25)) / 0.25)
    return c


# ---------------------------------------------------------------- stories
def story_encuesta():
    c = BG.copy()
    put(c, badge(150), W / 2, 170)
    put(c, mono("> cyber_monday.exe", 40), W / 2, 330)
    put(c, white("¿CUÁL", 190, 0.01), W / 2, 500)
    put(c, red("TE LLEVAS?", 170, 0.01), W / 2, 690)
    for x, n, r in ((W / 2 - 250, "cl_fcb_home26.png", -7), (W / 2 + 250, "rm_home26_v2.png", 7)):
        put(c, jersey(n, 340, r), x, 990)
    for x, big, sub in ((W / 2 - 250, "3x2", "3 POR $1,600"), (W / 2 + 250, "5x3", "5 POR $2,400")):
        put(c, red(big, 130), x, 1240)
        put(c, white(sub, 44, 0.03), x, 1335)
    # 1420-1700 free for the poll sticker
    put(c, white(f"{URL.upper()} · TERMINA EL 1 DE DIC", 28, 0.08, "MontB.ttf"), W / 2, 1820)
    return c


def story_cuenta():
    c = BG.copy()
    put(c, badge(150), W / 2, 170)
    put(c, mono("> tiempo restante:", 44), W / 2, 380)
    put(c, white("CYBER", 210, 0.02), W / 2, 560)
    put(c, red("MONDAY", 210, 0.02), W / 2, 760)
    put(c, white("3x2 Y 5x3 TERMINAN MAÑANA", 66, 0.02), W / 2, 930)
    # 1020-1320 free for the countdown sticker
    for i, (n, r) in enumerate((("america110.png", -9), ("cl_fcb_home26.png", 0), ("cl_rm_third26.png", 9))):
        put(c, jersey(n, 260, r), W / 2 + (i - 1) * 270, 1480)
    put(c, pill("AUTOMÁTICO EN EL CARRITO · ENVÍO GRATIS", 40), W / 2, 1720)
    put(c, white(URL.upper(), 30, 0.1, "MontB.ttf"), W / 2, 1810)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    story_encuesta().convert("RGB").save(OUT + "story-encuesta.jpg", quality=94, subsampling=0)
    story_cuenta().convert("RGB").save(OUT + "story-cuenta-regresiva.jpg", quality=94, subsampling=0)
    out = OUT + "reel-carrito-hackeado.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-preset", "medium", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)):
        ff.stdin.write(frame(n / FPS).convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    for k, ts in enumerate((1.9, 3.6, 7.6, 11.3, 13.0, 14.6)):
        frame(ts).convert("RGB").save(OUT + f"still-{k}.jpg", quality=85)
    print("ok")
