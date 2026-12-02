"""Nuevas jerseys (1 dic 2026): Como local 26/27, Noruega tercera Mundial 2026, Chivas cuarta 26/27.
Reel 1080x1920 (~13 s) + historia general + 3 historias individuales. Uso: python3 nuevas_dic.py
"""
import math
import os
import subprocess
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, text, ease, back, background
from hf_ads import badge
from buenfin_logo import jersey, shadow
from buenfin_2da50 import red, white, pill, RED, GREY, WHITE

OUT = g.HERE + "out/nuevas_dic/"
W, H, FPS = 1080, 1920, 30
URL = "FOOTBALLFRENZYSHOP.STORE"
JERSEYS = [  # file, line 1, line 2, glow colour
    ("nuevas_dic/chivas4.png", "CHIVAS", "CUARTA 26/27", (20, 120, 60)),
    ("nuevas_dic/norway.png", "NORUEGA", "TERCERA · MUNDIAL 2026", (180, 180, 190)),
    ("nuevas_dic/como.png", "COMO 1907", "LOCAL 26/27", (30, 80, 200)),
]


def bg(col=(150, 10, 18)):
    c = background(W, H, glows=((0.5, 0.52, 0.8, col, 0.7), (0.5, 0.05, 0.5, (150, 10, 18), 0.3))).copy()
    d = ImageDraw.Draw(c)
    for y in (60, H - 60):
        d.line([(60, y), (W - 60, y)], fill=RED, width=3)
    return c


BG = bg()
BGS = [bg(c) for *_, c in JERSEYS]
J = [jersey(f, 760, 0) for f, *_ in JERSEYS]
JS = [jersey(f, 370, r) for (f, *_), r in zip(JERSEYS, (-8, 0, 8))]


def pop(c, lay, x, y, t, t0, dur=0.4, rot=0):
    k = back(t, t0, dur)
    if k > 0.01:
        put(c, lay, x, y, alpha=min(1, ease(t, t0, 0.15)), scale=max(0.05, k), rot=rot)


def slide(c, lay, x, y, t, t0, dx=0, dy=80, dur=0.4):
    k = ease(t, t0, dur)
    if k > 0.01:
        put(c, lay, x + dx * (1 - k), y + dy * (1 - k), alpha=k)


def flash(c, t, t0):
    k = 1 - ease(t, t0, 0.18)
    if 0 < k < 1 and t >= t0:
        c.alpha_composite(Image.new("RGBA", c.size, (255, 255, 255, int(150 * k))))


INTRO, EACH, OUTRO = 2.6, 2.8, 2.8
DUR = INTRO + EACH * len(JERSEYS) + OUTRO


def frame(t):
    if t < INTRO:
        c = BG.copy()
        pop(c, badge(240), W / 2, 560, t, 0.0, 0.5)
        pop(c, white("NUEVAS", 230, 0.01), W / 2, 860, t, 0.35)
        pop(c, red("JERSEYS", 230, 0.01), W / 2, 1080, t, 0.55)
        slide(c, pill("YA EN LA PÁGINA", 56), W / 2, 1290, t, 0.9)
    elif t < INTRO + EACH * len(JERSEYS):
        i = int((t - INTRO) // EACH)
        lt = t - INTRO - i * EACH
        f, a, b, _ = JERSEYS[i]
        c = BGS[i].copy()
        put(c, text(f"{i + 1:02d} / {len(JERSEYS):02d}", "MontB.ttf", 30, GREY, 0.2), W / 2, 150, alpha=ease(lt, 0, 0.3))
        # jersey drops in with a small spin, then floats
        k = back(lt, 0.0, 0.55)
        fl = 12 * math.sin(lt * 2.4) if lt > 0.6 else 0
        if k > 0.01:
            put(c, J[i], W / 2, 900 + fl, alpha=min(1, ease(lt, 0, 0.15)), scale=max(0.05, k), rot=(1 - ease(lt, 0, 0.55)) * 18)
        slide(c, white(a, 150, 0.01), W / 2, 1420, lt, 0.45)
        slide(c, red(b, 72, 0.02), W / 2, 1550, lt, 0.6)
        pop(c, pill("$800 · ENVÍO GRATIS", 50), W / 2, 1680, lt, 0.85)
        flash(c, lt, 0.0)
    else:
        lt = t - INTRO - EACH * len(JERSEYS)
        c = BG.copy()
        slide(c, white("¿CUÁL TE", 150, 0.01), W / 2, 330, lt, 0.0, dy=-60)
        slide(c, red("LLEVAS?", 170, 0.01), W / 2, 500, lt, 0.15, dy=-60)
        for i, j in enumerate(JS):
            pop(c, j, W / 2 + (i - 1) * 315, 960 + (40 if i != 1 else 0), lt, 0.3 + i * 0.12)
        pop(c, badge(170), W / 2, 1360, lt, 0.8)
        slide(c, pill("PIDE YA EN " + URL, 46), W / 2, 1560, lt, 1.0)
        slide(c, white("O MÁNDANOS DM · ENVÍO GRATIS A TODO MÉXICO", 28, 0.06, "MontB.ttf"), W / 2, 1650, lt, 1.15)
        flash(c, lt, 0.0)
    if t < 0.2:
        c = Image.blend(Image.new("RGBA", c.size, (0, 0, 0, 255)), c, t / 0.2)
    if t > DUR - 0.25:
        c = Image.blend(c, Image.new("RGBA", c.size, (0, 0, 0, 255)), (t - (DUR - 0.25)) / 0.25)
    return c


def story_all():
    c = BG.copy()
    put(c, badge(160), W / 2, 190)
    put(c, white("NUEVAS", 200, 0.01), W / 2, 420)
    put(c, red("EN LA TIENDA", 140, 0.01), W / 2, 590)
    for i, ((f, a, b, _), j) in enumerate(zip(JERSEYS, JS)):
        x = W / 2 + (i - 1) * 315
        put(c, j, x, 990 + (40 if i != 1 else 0))
        put(c, white(a, 52, 0.02), x, 1290)
        put(c, text(b, "MontB.ttf", 20, GREY, 0.06), x, 1345)
    put(c, pill("$800 C/U · ENVÍO GRATIS A TODO MÉXICO", 44), W / 2, 1560)
    put(c, white(URL + " · PIDE POR DM", 28, 0.08, "MontB.ttf"), W / 2, 1650)
    return c


def story_one(i):
    f, a, b, _ = JERSEYS[i]
    c = BGS[i].copy()
    put(c, badge(140), W / 2, 170)
    put(c, pill("NUEVA EN LA TIENDA", 46), W / 2, 330)
    put(c, J[i], W / 2, 900)
    put(c, white(a, 160, 0.01), W / 2, 1420)
    put(c, red(b, 76, 0.02), W / 2, 1560)
    put(c, pill("$800 · ENVÍO GRATIS", 52), W / 2, 1700)
    put(c, white(URL, 28, 0.1, "MontB.ttf"), W / 2, 1800)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    story_all().convert("RGB").save(OUT + "story-0-nuevas.jpg", quality=94, subsampling=0)
    for i, (f, a, *_ ) in enumerate(JERSEYS):
        story_one(i).convert("RGB").save(OUT + f"story-{i + 1}-{a.split()[0].lower()}.jpg", quality=94, subsampling=0)
    out = OUT + "reel-nuevas-jerseys.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-preset", "medium", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)):
        ff.stdin.write(frame(n / FPS).convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    print("ok", DUR)
