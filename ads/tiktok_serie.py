"""Serie TikTok "DÍA X de 12 · jerseys legendarios", inspirada en el formato de series diarias
(subtítulos en cursiva palabra por palabra, revelación pixelada, tour de detalles, teléfono con la
tienda, pregunta para comentar y adelanto pixelado del día siguiente).

  dia1 - Real Madrid 17/18 manga larga (Ronaldo 7)
  dia2 - Toluca 99/00 (Cardozo 9)
  dia3 - Argentina Messi Last Dance (Messi 10)

Fotos: las de cada producto en la tienda (src/serie/). Sin audio: graba tu voz leyendo los
subtítulos o pon un sonido en tendencia. Uso: python3 tiktok_serie.py [dia1 dia2 dia3]
"""
import os
import sys
import subprocess
from PIL import Image, ImageDraw, ImageFilter
import generar_ads as g
from generar_ads import put, text, ease, background
from hf_ads import badge
from buenfin_logo import jersey
from buenfin_2da50 import white, pill, RED, WHITE

W, H, FPS = 1080, 1920, 30
OUT = g.HERE + "out/tiktok_serie/"
SER = g.SRC + "serie/"
CREAM = (242, 224, 176)
GREY = (170, 170, 178)
DARK = (20, 20, 24)
ITAL = "PlayfairDisplay-MediumItalic.ttf"
BOLD = "Poppins-Bold.ttf"
CAP_Y = 360


def bg():
    return background(W, H, glows=((0.5, 0.42, 0.75, (160, 12, 20), 0.85),)).copy()


def cap(s, px=70):
    return white(s, px, 0.0, ITAL, CREAM)


def big(s, px=200):
    return white(s, px, 0.01, BOLD)


def pixelate(im, cells):
    a = im.copy()
    w, h = a.size
    sw = max(2, cells)
    small = a.resize((sw, max(2, round(h * sw / w))), Image.BILINEAR)
    return small.resize((w, h), Image.NEAREST)


def glow_under(c, cx, cy, r=420, col=(200, 20, 28), a=120):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=col + (a,))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(120)))


def detail_frames(fname, cx, cy, hf):
    """Recorte 9:16 de una foto del producto para un acercamiento lento a pantalla completa."""
    im = Image.open(SER + fname).convert("RGB")
    w, h = im.size
    ch = h * hf
    cw = ch * W / H
    if cw > w:
        cw, ch = w, w * H / W
    x0 = min(max(0, cx * w - cw / 2), w - cw)
    y0 = min(max(0, cy * h - ch / 2), h - ch)
    return im, (x0, y0, cw, ch)


def shade():
    """Degradado oscuro arriba (para leer el subtítulo) y viñeta."""
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    for y in range(820):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(235 * (1 - y / 820) ** 1.2)))
    for y in range(H - 500, H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * ((y - H + 500) / 500) ** 1.6)))
    return s


SHADE = None


def detail(spec, lt, dur):
    global SHADE
    if SHADE is None:
        SHADE = shade()
    im, (x0, y0, cw, ch) = spec
    z = 1.0 + 0.10 * (lt / dur)
    zw, zh = cw / z, ch / z
    zx, zy = x0 + (cw - zw) / 2, y0 + (ch - zh) / 2
    fr = im.resize((W, H), Image.BICUBIC, box=(zx, zy, zx + zw, zy + zh)).convert("RGBA")
    fr.alpha_composite(SHADE)
    return fr


def card(fname, w=880):
    im = Image.open(SER + fname).convert("RGB")
    h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=255)
    out = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, w + 15, h + 15], 46, fill=RED + (255,))
    im.putalpha(m)
    out.alpha_composite(im, (8, 8))
    return out


def phone(fname, title):
    """Teléfono dibujado con la ficha del producto (precio real: $800 MXN / US$41)."""
    pw, ph = 600, 1180
    p = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], 80, fill=(28, 28, 32, 255), outline=(90, 90, 98, 255), width=4)
    d.rounded_rectangle([18, 18, pw - 19, ph - 19], 64, fill=(8, 8, 10, 255))
    d.rounded_rectangle([pw / 2 - 80, 38, pw / 2 + 80, 72], 17, fill=(0, 0, 0, 255))
    lg = badge(110)
    p.alpha_composite(lg, ((pw - 110) // 2, 92))
    ph_im = Image.open(SER + fname).convert("RGB")
    iw = pw - 80
    ih = round(ph_im.height * iw / ph_im.width)
    ph_im = ph_im.resize((iw, ih), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (iw, ih), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, iw - 1, ih - 1], 26, fill=255)
    ph_im.putalpha(m)
    p.alpha_composite(ph_im, (40, 225))
    y = 225 + ih + 28
    for line in title:
        t = text(line, "MontB.ttf", 30, WHITE, 0.02)
        p.alpha_composite(t, (44, y))
        y += t.height + 8
    y += 14
    pr = text("$800 MXN", "Anton.ttf", 80, RED, 0.01)
    p.alpha_composite(pr, (44, y))
    y += pr.height + 4
    us = text("US$41 EN EE. UU.", "MontB.ttf", 26, GREY, 0.04)
    p.alpha_composite(us, (44, y))
    y += us.height + 22
    ch = pill("ENVÍO GRATIS", 30, WHITE, (45, 45, 52))
    p.alpha_composite(ch, (44, y))
    y += ch.height + 30
    d.rounded_rectangle([44, y, pw - 45, y + 96], 48, fill=RED + (255,))
    bt = text("AGREGAR AL CARRITO", "Anton.ttf", 40, WHITE, 0.03)
    p.alpha_composite(bt, ((pw - bt.width) // 2, y + (96 - bt.height) // 2 - 4))
    return p


# ------------------------------------------------------------------ episodios
EPS = {
    "dia1": dict(
        n=1, hero="cl_rm_1718ls.png", nxt="encargo/toluca99.png",
        hook=["si eres del Madrid", "te falta", "esta"],
        reveal=["la 17/18", "manga larga"],
        details=[("ffs-p4-04.jpg", (0.45, 0.50, 0.95), ["con el parche", "de campeón del mundo"]),
                 ("ffs-p4-03.jpg", ("card", 0.0, 0.68, 0.58, 1.0), ["y la final", "de Kiev 2018"])],
        back=("ffs-p4-02.jpg", ["atrás", "Ronaldo 7"]),
        story=["la última de Cristiano", "en el Madrid"],
        front="ffs-p4-01.jpg", title=["REAL MADRID 17/18 LOCAL", "MANGA LARGA · RONALDO 7"]),
    "dia2": dict(
        n=2, hero="encargo/toluca99.png", nxt="arg_last.png",
        hook=["si eres choricero", "esta", "es tuya"],
        reveal=["Toluca", "99/00"],
        details=[("y-q4-05.jpg", (0.52, 0.47, 0.85), ["la Victoria", "en el pecho"]),
                 ("y-q4-04.jpg", (0.50, 0.50, 1.0), ["el parche", "de la FMF"]),
                 ("y-q4-08.jpg", (0.76, 0.55, 1.0), ["y el escudo", "del Toluca"])],
        back=("y-q4-02.jpg", ["atrás", "Cardozo 9"]),
        story=["la era", "de Cardozo"],
        front="y-q4-05.jpg", title=["TOLUCA 99/00 LOCAL", "RETRO"]),
    "dia3": dict(
        n=3, hero="arg_last.png", nxt="encargo/chivas.png",
        hook=["si eres de Messi", "te falta", "esta"],
        reveal=["la Last Dance", "Mundial 2026"],
        details=[("ffs-p2-05.jpg", (0.50, 0.50, 1.0), ["el logo", "de Messi"]),
                 ("ffs-p2-04.jpg", (0.42, 0.48, 1.0), ["el escudo", "con 3 estrellas"]),
                 ("ffs-p2-03.jpg", (0.45, 0.55, 1.0), ["el sol", "con el 10"])],
        back=("ffs-p2-02.jpg", ["atrás", "Messi 10"]),
        story=["el último baile", "del 10"],
        front="ffs-p2-01.jpg", title=["ARGENTINA MESSI LAST DANCE", "MUNDIAL 2026"]),
    "dia4": dict(
        n=4, hero="encargo/chivas.png", nxt="cl_rm_0910.png",
        hook=["si eres del Rebaño", "esta", "es tuya"],
        reveal=["Chivas", "local 26/27"],
        details=[("chivas/3.jpg", (0.68, 0.30, 0.55), ["el escudo", "del Rebaño"]),
                 ("chivas/3.jpg", (0.50, 0.12, 0.50), ["el cuello", "azul marino"])],
        back=("chivas/2.jpg", ["atrás", "rayas rojiblancas"]),
        story=["la nueva", "del Guadalajara"],
        front="chivas/1.jpg", title=["CHIVAS GUADALAJARA", "LOCAL 26/27"]),
    "dia5": dict(
        n=5, hero="cl_rm_0910.png", nxt="america110.png",
        hook=["si eres de Cristiano", "te falta", "esta"],
        reveal=["la 09/10", "manga larga"],
        details=[("rm0910/1.jpg", (0.50, 0.42, 0.70), ["bwin", "en el pecho"]),
                 ("rm0910/1.jpg", (0.62, 0.28, 0.45), ["y el escudo", "del Madrid"])],
        back=("rm0910/2.jpg", ["atrás", "Ronaldo 9"]),
        story=["su primera temporada", "en el Madrid"],
        front="rm0910/1.jpg", title=["REAL MADRID 09/10 LOCAL", "MANGA LARGA · RONALDO 9"]),
    "dia6": dict(
        n=6, hero="america110.png", nxt="kaka.png",
        hook=["si eres americanista", "esta", "es tuya"],
        reveal=["América", "110 aniversario"],
        details=[("america/3.jpg", (0.50, 0.50, 1.0), ["el trébol", "de adidas"]),
                 ("america/4.jpg", (0.50, 0.55, 1.0), ["Club América", "110 años"])],
        back=("america/2.jpg", ["edición", "aniversario"]),
        story=["110 años", "de grandeza"],
        front="america/1.jpg", title=["CLUB AMÉRICA LOCAL", "110 ANIVERSARIO"]),
    "dia7": dict(
        n=7, hero="kaka.png", nxt="rm1415_third_ls.png",
        hook=["si eres del Milan", "te falta", "esta"],
        reveal=["Milan 06/07", "la de Kaká"],
        details=[("kaka_home/3.jpg", (0.50, 0.55, 1.0), ["Kaká", "en dorado"]),
                 ("kaka_home/5.jpg", (0.78, 0.60, 1.0), ["el escudo", "rossonero"])],
        back=("kaka_home/2.jpg", ["atrás", "Kaká 22"]),
        story=["el año", "del Balón de Oro"],
        front="kaka_home/1.jpg", title=["AC MILAN 06/07 LOCAL", "RETRO · KAKÁ 22"]),
    "dia8": dict(
        n=8, hero="rm1415_third_ls.png", nxt="barca_away.png",
        hook=["la jersey", "más ruda", "del Madrid"],
        reveal=["la del dragón", "14/15"],
        details=[("rm1415/3.jpg", (0.58, 0.62, 0.78), ["negra", "con franjas blancas"]),
                 ("rm1415/1.jpg", (0.56, 0.70, 0.34), ["el dragón", "en la tela"])],
        back=("rm1415/2.jpg", ["atrás", "Ronaldo 7"]),
        story=["la tercera", "de Cristiano"],
        front="rm1415/1.jpg", title=["REAL MADRID 14/15 TERCERA", "MANGA LARGA · RONALDO 7"]),
    "dia9": dict(
        n=9, hero="barca_away.png", nxt="encargo/cruzazul.png",
        hook=["si eres culé", "te falta", "esta"],
        reveal=["Barça", "visitante 26/27"],
        details=[("barca/1.jpg", (0.50, 0.55, 0.75), ["de negro", "a morado"]),
                 ("barca/3.jpg", (0.50, 0.45, 1.0), ["el cuello", "en morado"])],
        back=("barca/2.jpg", ["atrás", "el logo de ACNUR"]),
        story=["la nueva", "visitante del Barça"],
        front="barca/1.jpg", title=["FC BARCELONA", "VISITANTE 26/27"]),
    "dia10": dict(
        n=10, hero="encargo/cruzazul.png", nxt="encargo/tigres.png",
        hook=["si eres de La Máquina", "esta", "es tuya"],
        reveal=["Cruz Azul", "local 26/27"],
        details=[("cruzazul/3.jpg", (0.64, 0.32, 0.50), ["el escudo", "de La Máquina"]),
                 ("cruzazul/3.jpg", (0.50, 0.12, 0.45), ["el cuello", "estilo polo"])],
        back=("cruzazul/2.jpg", ["atrás", "azul total"]),
        story=["la nueva", "de La Máquina"],
        front="cruzazul/1.jpg", title=["CRUZ AZUL", "LOCAL 26/27"]),
    "dia11": dict(
        n=11, hero="encargo/tigres.png", nxt="rm_home26_v2.png",
        hook=["si eres tigre", "esta", "es tuya"],
        reveal=["Tigres", "local 26/27"],
        details=[("tigres/3.jpg", (0.82, 0.35, 1.0), ["el escudo", "de Tigres"]),
                 ("tigres/1.jpg", (0.50, 0.48, 0.70), ["amarillo", "y azul"])],
        back=("tigres/2.jpg", ["atrás", "amarillo total"]),
        story=["la nueva", "de los felinos"],
        front="tigres/1.jpg", title=["TIGRES UANL", "LOCAL 26/27"]),
    "dia12": dict(
        n=12, hero="rm_home26_v2.png", nxt=None,
        hook=["el gran final", "la más pedida", "de la tienda"],
        reveal=["Real Madrid", "local 26/27"],
        details=[("rm26/4.jpg", (0.50, 0.50, 1.0), ["el escudo", "bordado"]),
                 ("rm26/3.jpg", (0.45, 0.50, 1.0), ["detalles", "en verde"]),
                 ("rm26/5.jpg", (0.50, 0.50, 1.0), ["y hp", "en la manga"])],
        back=("rm26/front.jpg", ["la nueva", "del Madrid"]),
        story=["la más pedida", "de la tienda"],
        front="rm26/front.jpg", title=["REAL MADRID", "LOCAL 26/27"]),
}

ALL12 = ["cl_rm_1718ls.png", "encargo/toluca99.png", "arg_last.png", "encargo/chivas.png", "cl_rm_0910.png",
         "america110.png", "kaka.png", "rm1415_third_ls.png", "barca_away.png", "encargo/cruzazul.png",
         "encargo/tigres.png", "rm_home26_v2.png"]


def build(ep):
    B = bg()
    hero = jersey(ep["hero"], 900, 0)
    nxt_px = pixelate(jersey(ep["nxt"], 760, 0), 22) if ep["nxt"] else None
    grid = [jersey(f, 250, 0) for f in ALL12] if not ep["nxt"] else None
    n = ep["n"]
    scenes = []  # (dur, draw(c, lt, dur) -> canvas, captions)

    def s_hook(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1000)
        k = 1.0 + 0.03 * (lt / dur)
        put(c, pixelate(hero, 20), W / 2, 1000, scale=k)
        return c

    def s_title(lt, dur):
        c = B.copy()
        put(c, big(f"DÍA {n}", 230), W / 2, 900, alpha=ease(lt, 0, 0.15), scale=1.15 - 0.15 * ease(lt, 0, 0.3))
        put(c, cap("de 12", 80), W / 2, 1060, alpha=ease(lt, 0.25, 0.2))
        return c

    def s_reveal(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1000)
        cells = int(20 + 400 * ease(lt, 0, 0.5) ** 2)
        im = hero if cells > 300 else pixelate(hero, cells)
        put(c, im, W / 2, 1000, scale=1.0 + 0.04 * (lt / dur))
        return c

    def s_detail(spec):
        return lambda lt, dur: detail(spec, lt, dur)

    def s_crop(fname, box):
        im = Image.open(SER + fname)
        w, h = im.size
        cr = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
        tmp = OUT + "_crop.png"
        cr.save(tmp)
        cd = card("../../out/tiktok_serie/_crop.png", 960)
        os.remove(tmp)

        def fn(lt, dur):
            c = B.copy()
            put(c, cd, W / 2, 1000, scale=0.97 + 0.07 * (lt / dur), alpha=ease(lt, 0, 0.12))
            return c
        return fn

    bk = card(ep["back"][0])

    def s_back(lt, dur):
        c = B.copy()
        put(c, bk, W / 2, 1050, scale=0.96 + 0.06 * (lt / dur), alpha=ease(lt, 0, 0.12))
        return c

    def s_story(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 1000)
        put(c, hero, W / 2, 1000, scale=1.04 + 0.08 * (lt / dur))
        return c

    ph = phone(ep["front"], ep["title"])

    def s_phone(lt, dur):
        c = B.copy()
        k = ease(lt, 0, 0.45)
        put(c, ph, W / 2, 1110 + 500 * (1 - k), alpha=k)
        return c

    small = jersey(ep["hero"], 640, 0)

    def s_ask(lt, dur):
        c = B.copy()
        glow_under(c, W / 2, 950)
        put(c, small, W / 2, 950)
        put(c, pill("COMENTA SÍ O NO", 62), W / 2, 1420, alpha=ease(lt, 0.3, 0.2))
        return c

    def s_next(lt, dur):
        c = B.copy()
        put(c, big(f"DÍA {n + 1}", 200), W / 2, 620, alpha=ease(lt, 0.4, 0.2))
        glow_under(c, W / 2, 1150)
        put(c, nxt_px, W / 2, 1150, alpha=ease(lt, 0.6, 0.3))
        put(c, white("???", 120, 0.05, "Anton.ttf", RED), W / 2, 1660, alpha=ease(lt, 1.0, 0.2))
        return c

    scenes.append((2.4, s_hook, ep["hook"]))
    scenes.append((2.0, s_title, ["jerseys legendarios"]))
    scenes.append((2.4, s_reveal, ep["reveal"]))
    for f, box, cp in ep["details"]:
        fn = s_crop(f, box[1:]) if box[0] == "card" else s_detail(detail_frames(f, *box))
        scenes.append((2.4, fn, cp))
    scenes.append((2.4, s_back, ep["back"][1]))
    scenes.append((2.4, s_story, ep["story"]))
    scenes.append((3.2, s_phone, ["$800", "envío gratis", "link en el perfil"]))
    scenes.append((2.2, s_ask, ["¿te la pondrías?"]))
    def s_final(lt, dur):
        c = B.copy()
        for i, j in enumerate(grid):
            x = W / 2 + (i % 3 - 1) * 330
            y = 600 + (i // 3) * 280
            put(c, j, x, y, alpha=ease(lt, 0.06 * i, 0.2))
        put(c, pill("COMENTA TU FAVORITA", 60), W / 2, 1700, alpha=ease(lt, 0.9, 0.2))
        return c

    if ep["nxt"]:
        scenes.append((2.8, s_next, ["mañana"]))
    else:
        scenes.append((3.6, s_final, ["12 jerseys legendarios", "¿cuál fue tu favorita?"]))
    caps = {s: cap(s) for _, _, cl in scenes for s in cl}
    starts, t = [], 0.0
    for d, _, _ in scenes:
        starts.append(t)
        t += d
    total = t

    def f(t):
        i = max(k for k, s in enumerate(starts) if s <= t)
        d, fn, cl = scenes[i]
        lt = t - starts[i]
        c = fn(lt, d)
        j = min(len(cl) - 1, int(lt / (d / len(cl))))
        lj = lt - j * d / len(cl)
        put(c, caps[cl[j]], W / 2, CAP_Y, alpha=ease(lj, 0, 0.1))
        return c

    return f, total


def render(name):
    f, total = build(EPS[name])
    path = f"{OUT}tiktok-serie-{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-preset", "medium", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for k in range(int(total * FPS)):
        ff.stdin.write(f(k / FPS).convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    f(4.8).convert("RGB").save(f"{OUT}tiktok-serie-{name}-portada.jpg", quality=88)
    print("ok", name, round(total, 1))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in (sys.argv[1:] or EPS):
        render(name)
