"""Reel 'La gran final del Apertura 2026' (Cruz Azul vs Chivas) con voz en español (gTTS, gratis) y CTA.
Cada escena dura lo que dura su frase de voz. Uso: python3 reel_final_ligamx.py
Requiere: pip install gTTS (y REQUESTS_CA_BUNDLE si hay proxy).
"""
import os
import subprocess
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, text, ease, back, background
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import red, white, pill, RED, GREY, WHITE

OUT = g.HERE + "out/reel_final/"
W, H, FPS = 1080, 1920, 30
BLUE = (20, 60, 170)

SCENES = [
    ("intro", "Se define el campeón del Apertura dos mil veintiséis. Esto es lo que tienes que saber de la gran final."),
    ("cruz", "Cruz Azul llega a su segunda final seguida. Le ganó dos a cero a Toluca, tres a dos en el global, y va por el bicampeonato."),
    ("chivas", "Enfrente estará Chivas, el líder del torneo, que dejó fuera a Rayados de Monterrey en semifinales."),
    ("fechas", "La ida se juega el jueves diez de diciembre en el Estadio Banorte. La vuelta, el domingo trece, en el Estadio Akron."),
    ("vs", "Entonces dime: ¿azul o rojiblanco?"),
    ("cta", "Vive la final con la jersey de tu equipo. Pide la tuya por mensaje directo o en footballfrenzyshop punto store. Envío gratis a todo México."),
]


def voice():
    from gtts import gTTS
    os.makedirs(OUT + "voz", exist_ok=True)
    durs = []
    for i, (_, line) in enumerate(SCENES):
        raw, fast = f"{OUT}voz/{i}_raw.mp3", f"{OUT}voz/{i}.wav"
        if not os.path.exists(fast):
            gTTS(line, lang="es", tld="com.mx").save(raw)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "atempo=1.18,apad=pad_dur=0.35",
                            "-ar", "44100", "-ac", "1", fast], check=True)
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fast]))
        durs.append(d)
    with open(OUT + "voz/list.txt", "w") as f:
        for i in range(len(SCENES)):
            f.write(f"file '{i}.wav'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "voz/list.txt",
                    "-c:a", "pcm_s16le", OUT + "voz/full.wav"], check=True)
    return durs


def bg(c1=(150, 10, 18), c2=None):
    glows = [(0.5, 0.55, 0.8, c1, 0.7)] + ([(0.5, 0.05, 0.5, c2, 0.35)] if c2 else [])
    c = background(W, H, glows=tuple(glows)).copy()
    d = ImageDraw.Draw(c)
    for y in (60, H - 60):
        d.line([(60, y), (W - 60, y)], fill=RED, width=3)
    return c


BGS = {"intro": bg(), "cruz": bg(BLUE), "chivas": bg((190, 20, 30)), "fechas": bg(), "vs": bg(BLUE, (190, 20, 30)), "cta": bg()}
CRUZ = jersey("encargo/cruzazul.png", 720, 0)
CHIV = jersey("encargo/chivas.png", 720, 0)
CRUZ_S = jersey("encargo/cruzazul.png", 470, -8)
CHIV_S = jersey("encargo/chivas.png", 470, 8)


def pop(c, lay, x, y, t, t0, dur=0.4):
    k = back(t, t0, dur)
    if k > 0.01:
        put(c, lay, x, y, alpha=min(1, ease(t, t0, 0.15)), scale=max(0.05, k))


def slide(c, lay, x, y, t, t0, dx=0, dy=70, dur=0.4):
    k = ease(t, t0, dur)
    if k > 0.01:
        put(c, lay, x + dx * (1 - k), y + dy * (1 - k), alpha=k)


def scene(name, lt):
    c = BGS[name].copy()
    if name == "intro":
        pop(c, badge(240), W / 2, 520, lt, 0.0, 0.5)
        pop(c, white("LA GRAN", 200, 0.01), W / 2, 820, lt, 0.3)
        pop(c, red("FINAL", 280, 0.01), W / 2, 1060, lt, 0.5)
        slide(c, pill("LIGA MX · APERTURA 2026", 54), W / 2, 1290, lt, 0.9)
    elif name == "cruz":
        put(c, CRUZ, W / 2, 760, alpha=ease(lt, 0, 0.3), scale=0.9 + 0.1 * ease(lt, 0, 0.6))
        slide(c, white("CRUZ AZUL", 150, 0.01), W / 2, 1260, lt, 0.3)
        slide(c, pill("2-0 A TOLUCA · 3-2 GLOBAL", 50, WHITE, BLUE), W / 2, 1420, lt, 0.9)
        slide(c, red("VA POR EL BICAMPEONATO", 76, 0.02), W / 2, 1560, lt, 2.2)
    elif name == "chivas":
        put(c, CHIV, W / 2, 760, alpha=ease(lt, 0, 0.3), scale=0.9 + 0.1 * ease(lt, 0, 0.6))
        slide(c, white("CHIVAS", 170, 0.01), W / 2, 1260, lt, 0.3)
        slide(c, pill("LÍDER DEL TORNEO", 52), W / 2, 1420, lt, 0.9)
        slide(c, red("ELIMINÓ A RAYADOS", 80, 0.02), W / 2, 1560, lt, 2.0)
    elif name == "fechas":
        slide(c, white("FECHAS", 170, 0.01), W / 2, 380, lt, 0.0, dy=-60)
        for i, (a, b, cc, t0) in enumerate((("IDA", "JUE 10 DIC · ESTADIO BANORTE", BLUE, 0.4),
                                             ("VUELTA", "DOM 13 DIC · ESTADIO AKRON", (190, 20, 30), 2.6))):
            y = 760 + i * 420
            k = ease(lt, t0, 0.4)
            if k > 0.01:
                card = Image.new("RGBA", (900, 300), (0, 0, 0, 0))
                ImageDraw.Draw(card).rounded_rectangle([0, 0, 899, 299], radius=34, fill=(18, 18, 22, 235), outline=cc + (255,), width=5)
                ta = text(a, "Anton.ttf", 120, WHITE, 0.03)
                tb = text(b, "MontB.ttf", 36, (220, 220, 225), 0.05)
                card.alpha_composite(ta, ((900 - ta.width) // 2, 40))
                card.alpha_composite(tb, ((900 - tb.width) // 2, 210))
                put(c, card, W / 2 + 80 * (1 - k) * (1 if i else -1), y, alpha=k)
    elif name == "vs":
        pop(c, CRUZ_S, W / 2 - 230, 850, lt, 0.0)
        pop(c, CHIV_S, W / 2 + 230, 870, lt, 0.15)
        v = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        ImageDraw.Draw(v).ellipse([0, 0, 179, 179], fill=RED + (255,), outline=WHITE + (255,), width=6)
        tv = text("VS", "Anton.ttf", 86, WHITE, 0.02)
        v.alpha_composite(tv, ((180 - tv.width) // 2, (180 - tv.height) // 2))
        pop(c, v, W / 2, 860, lt, 0.4)
        slide(c, white("¿AZUL O", 150, 0.01), W / 2, 1280, lt, 0.5)
        slide(c, red("ROJIBLANCO?", 150, 0.01), W / 2, 1450, lt, 0.7)
    else:
        pop(c, badge(220), W / 2, 380, lt, 0.0, 0.5)
        slide(c, white("VIVE LA FINAL CON", 92, 0.01), W / 2, 620, lt, 0.2)
        slide(c, red("LA JERSEY DE TU EQUIPO", 84, 0.01), W / 2, 740, lt, 0.35)
        pop(c, CRUZ_S, W / 2 - 220, 1060, lt, 0.5)
        pop(c, CHIV_S, W / 2 + 220, 1080, lt, 0.6)
        slide(c, pill("PIDE POR MENSAJE DIRECTO", 52), W / 2, 1400, lt, 1.4)
        slide(c, pill("O EN FOOTBALLFRENZYSHOP.STORE", 48, WHITE, (20, 20, 24)), W / 2, 1520, lt, 2.4)
        slide(c, white("ENVÍO GRATIS A TODO MÉXICO", 34, 0.1, "MontB.ttf"), W / 2, 1640, lt, 3.6)
    return c


def flash(c, lt):
    if lt < 0.12:
        c.alpha_composite(Image.new("RGBA", c.size, (255, 255, 255, int(140 * (1 - lt / 0.12)))))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    durs = voice()
    starts = [sum(durs[:i]) for i in range(len(durs))]
    total = sum(durs) + 0.6
    silent = OUT + "video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-preset", "medium", silent], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        t = n / FPS
        i = max(k for k in range(len(starts)) if starts[k] <= t)
        lt = t - starts[i]
        c = scene(SCENES[i][0], lt)
        if i:
            flash(c, lt)
        if t < 0.2:
            c = Image.blend(Image.new("RGBA", c.size, (0, 0, 0, 255)), c, t / 0.2)
        ff.stdin.write(c.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", OUT + "voz/full.wav", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT + "reel-final-ligamx.mp4"], check=True)
    os.remove(silent)
    for k, (name, _) in enumerate(SCENES):
        scene(name, durs[k] - 0.2).convert("RGB").save(f"{OUT}still-{k}.jpg", quality=85)
    print("ok", round(total, 1))
