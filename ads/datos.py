"""Serie "Datos de jerseys" con Frenzy (técnica de abrir y cerrar loops).

  travis    - #2: Clásico del 11 may 2025: el logo Cactus Jack de Travis Scott reemplazó al de Spotify; el Madrid
              iba 0-2 y el Barça ganó 4-3 con Travis en el estadio; edición limitada de 1,899 playeras (el Barça
              nació en 1899). Jersey: Retro FC Barcelona 2000/01 x Travis Scott Esqueleto, $800 (Shopify).
              Fuentes: newsroom.spotify.com 2025-05-02, fcbarcelona.com (noticias 4257581 y 4263015), ESPN.
  mu0708    - #3: final de Moscú 2008 (Man Utd vs Chelsea, primera final inglesa de Champions): 1-1 y penales;
              Cristiano falló, Terry se resbaló en el penal que daba el título, ganó el United 6-5 y Cristiano ganó
              el Balón de Oro 2008. Jersey: Retro Man Utd 07/08 Local Champions Manga Larga, $800 (Shopify).
  barca0809 - #1: el Barça 08/09 ganó Liga, Copa y Champions (primer triplete de un equipo español) y en 2009 ganó
              los 6 títulos que jugó (Liga, Copa, Champions, Supercopa de España, Supercopa de Europa y Mundial de
              Clubes): el primer equipo en lograrlo. Jersey: Retro FC Barcelona 08/09 Local, $800 (Shopify).

Escenas: Frenzy en pantalla completa (gancho y cierre) o gráfico de marca con Frenzy en recuadro, siempre hablando.
Uso:  vc/bin/python datos.py --voz barca0809   (genera la voz de Frenzy, Chatterbox sin referencia)
      python3 datos.py barca0809               (arma el video con labios sincronizados)
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
OUT = HERE + "out/datos/"
VOZ = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/")
GOLD = (233, 190, 72)

# (modo, pose, voz, subtítulo, gráfico)   modo: "full" = Frenzy completo, "pip" = gráfico + Frenzy en recuadro
EPIS = {
    "barca0809": [
        ("full", "sorpresa", "Este equipo ganó todo lo que jugó en un año.", "ganó TODO en un año", "hook"),
        ("pip", "piensa", "¿Quién? El Barcelona de dos mil nueve, con esta jersey.", "el Barça 08/09", "reveal"),
        ("pip", "saluda", "Primero ganó Liga, Copa y Champions. El primer triplete de un equipo español.",
         "el primer triplete español", "treble"),
        ("pip", "sorpresa", "Pero no paró ahí: también ganó las dos Supercopas y el Mundial de Clubes.",
         "y no paró ahí…", "six"),
        ("pip", "guino", "Seis de seis. Ningún equipo lo había hecho antes.", "6 de 6", "sixofsix"),
        ("full", "guino", "¿La tendrías? El link está en mi perfil.", "", "cta"),
    ],
    "travis": [
        ("full", "sorpresa", "Un rapero se metió a la camiseta del Barça en pleno Clásico.", "un rapero en el Clásico",
         "hook"),
        ("pip", "piensa", "¿Quién? Travis Scott. En mayo de dos mil veinticinco, su logo Cactus Jack reemplazó al de Spotify.",
         "Travis Scott × Barça", "cactus"),
        ("pip", "sorpresa", "¿Y el partido? El Madrid iba ganando dos a cero...", "el Madrid ganaba 2-0…", "score02"),
        ("pip", "saluda", "Y el Barça le dio la vuelta: cuatro a tres. Con Travis en el estadio.", "remontada 4-3",
         "score43"),
        ("pip", "guino", "Sacaron mil ochocientas noventa y nueve playeras. ¿Por qué ese número? Es el año en que nació el Barça.",
         "1,899 playeras = 1899", "units"),
        ("pip", "saluda", "Y nosotros la tenemos en versión retro, la dos mil, dos mil uno.", "retro 2000/01 × Travis Scott",
         "reveal"),
        ("full", "guino", "¿La tendrías? El link está en mi perfil.", "", "cta"),
    ],
    "mu0708": [
        ("full", "sorpresa", "Esta final de Champions se decidió por un resbalón.", "decidida por un resbalón", "hook"),
        ("pip", "piensa", "¿Cuál? Moscú, dos mil ocho. Manchester United contra Chelsea.", "Moscú 2008", "reveal"),
        ("pip", "saluda", "La primera final de Champions entre dos equipos ingleses. Y se fue a penales.",
         "final 100% inglesa", "final"),
        ("pip", "sorpresa", "Cristiano falló el suyo. Y Terry tenía el penal para ganarla...",
         "Terry tenía el penal…", "pens"),
        ("pip", "guino", "Pero se resbaló. Ganó el United, y Cristiano se llevó su primer Balón de Oro.",
         "…y se resbaló", "pens2"),
        ("full", "guino", "¿La tendrías? El link está en mi perfil.", "", "cta"),
    ],
}

# jersey (foto de la tienda), número del episodio, pastilla con el nombre, precio en Shopify
META = {
    "barca0809": ("fcb_0809_home.png", 1, "FC BARCELONA 08/09", 800),
    "travis": ("travis_skel_v2.png", 2, "BARÇA 2000/01 × TRAVIS SCOTT", 800),
    "mu0708": ("mu0708.png", 3, "MAN UTD 07/08 · FINAL DE MOSCÚ", 800),
}
# Tanda de penales de Moscú 2008 en orden de tiro (United tiró primero): True = gol
PENS = [("U", True), ("C", True), ("U", True), ("C", True), ("U", False), ("C", True), ("U", True), ("C", True),
        ("U", True), ("C", False), ("U", True), ("C", True), ("U", True), ("C", False)]


def gen_voz(name, only=None):
    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    os.makedirs(VOZ + name, exist_ok=True)
    for i, sc in enumerate(EPIS[name]):
        if only and i not in only:
            continue
        best = None
        for seed in (7, 3, 11, 21):  # descarta tomas con cola larga (la voz se "traba" al final)
            torch.manual_seed(seed)
            w = m.generate(sc[2], language_id="es", exaggeration=1.3, cfg_weight=0.3)
            d = w.shape[1] / m.sr
            limit = 0.11 * len(sc[2]) + 1.0
            if best is None or d < best[1]:
                best = (w, d)
            if d <= limit:
                break
        ta.save(f"{VOZ}{name}/l{i}.wav", best[0], m.sr)
        print("ok", i, round(best[1], 2), flush=True)


# ------------------------------------------------------------------ video
def build(name):
    import numpy as np
    import frenzy as fz
    from generar_ads import put, ease
    from buenfin_2da50 import white, pill, RED
    from buenfin_logo import jersey
    from tiktok_serie import W, H, bg, cap, big, pixelate, glow_under

    fr = fz.Frenzy()
    B = bg()
    jf, num, pname, price = META[name]
    J = jersey(jf, 760, 0)
    Js = jersey(jf, 520, 0)
    fps, gap = 30, 0.3

    def chip(txt, w=440, h=92, on=True):
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 40, fill=(28, 28, 34, 255),
                                             outline=(GOLD if on else RED) + (255,), width=6)
        im = im.resize((w, h), Image.LANCZOS)
        put(im, white(txt, 44, 0.03, "Anton.ttf"), w / 2, h / 2)
        return im

    TRE = [chip("LIGA"), chip("COPA DEL REY"), chip("CHAMPIONS")]
    SIX = TRE + [chip("SUPERCOPA DE ESPAÑA"), chip("SUPERCOPA DE EUROPA"), chip("MUNDIAL DE CLUBES")]
    tag = pill(f"DATOS DE JERSEYS #{num}", 54)
    t66 = white("6 DE 6", 260, 0.03, "Anton.ttf", GOLD)
    n1 = white("PRIMER TRIPLETE ESPAÑOL", 64, 0.02, "Anton.ttf", GOLD)
    nadie = white("NADIE LO HABÍA LOGRADO", 70, 0.02, "Anton.ttf")
    pl = pill(pname, 50 if len(pname) > 22 else 56)
    pr = pill(f"${price} · ENVÍO GRATIS", 56)
    spo = white("SPOTIFY", 150, 0.03, "Anton.ttf", (120, 120, 128))
    cj = white("CACTUS JACK", 170, 0.03, "Anton.ttf", GOLD)
    cla = pill("EL CLÁSICO · 11 MAYO 2025", 52)
    team = {"B": white("BARÇA", 90, 0.03, "Anton.ttf"), "R": white("MADRID", 90, 0.03, "Anton.ttf")}

    def score(b, r, big_=230):
        return white(f"{b}  -  {r}", big_, 0.03, "Anton.ttf", GOLD)
    S02, S43 = score(0, 2), score(4, 3)
    u1899 = white("1,899", 250, 0.03, "Anton.ttf", GOLD)
    upl = white("PLAYERAS EDICIÓN LIMITADA", 64, 0.02, "Anton.ttf")
    fund = pill("1899 · AÑO EN QUE NACIÓ EL BARÇA", 50)
    mos = white("MOSCÚ 2008", 190, 0.03, "Anton.ttf", GOLD)
    vs = white("MAN UTD  VS  CHELSEA", 80, 0.03, "Anton.ttf")
    pen = pill("1-1 · PENALES", 60)
    res = white("6-5", 230, 0.03, "Anton.ttf", GOLD)
    bdo = pill("BALÓN DE ORO 2008 · CRISTIANO", 50, bg_=GOLD, fg=(20, 20, 20))
    lbl = {"U": white("MAN UTD", 54, 0.03, "Anton.ttf"), "C": white("CHELSEA", 54, 0.03, "Anton.ttf")}

    def dot(state, d=78):
        im = Image.new("RGBA", (d * 3, d * 3), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        col = {True: (40, 170, 80), False: RED, None: (60, 60, 68), "?": GOLD}[state]
        dr.ellipse([6, 6, d * 3 - 7, d * 3 - 7], fill=col + (255,))
        w = d * 3
        if state is True:
            dr.line([(w * .27, w * .52), (w * .44, w * .68), (w * .74, w * .34)], fill="white", width=int(w * .1))
        elif state is False:
            dr.line([(w * .3, w * .3), (w * .7, w * .7)], fill="white", width=int(w * .1))
            dr.line([(w * .7, w * .3), (w * .3, w * .7)], fill="white", width=int(w * .1))
        elif state == "?":
            put(im, white("?", int(w * .7), 0, "Anton.ttf", (20, 20, 20)), w / 2, w / 2)
        return im.resize((d, d), Image.LANCZOS)
    DOTS = {k: dot(k) for k in (True, False, None, "?")}

    def shootout(c, shown, pending=False, lt=0.0):
        """Fila del United arriba, Chelsea abajo; `shown` tiros revelados; pending = siguiente tiro con '?'."""
        for r, team in enumerate("UC"):
            y = 640 + r * 150
            put(c, lbl[team], 200, y)
            kicks = [(i, g) for i, (t, g) in enumerate(PENS) if t == team]
            for j, (i, g) in enumerate(kicks):
                st = g if i < shown else ("?" if pending and i == shown else None)
                sc_ = 1.0 + (0.15 * abs(np.sin(lt * 6)) if st == "?" else 0)
                put(c, DOTS[st], 360 + j * 96, y, scale=sc_)
    q = white("¿LA TENDRÍAS?", 120, 0.03, "Anton.ttf")
    lk = cap("link en el perfil")

    def graphic(kind, c, lt):
        if kind == "reveal":
            glow_under(c, W / 2, 820)
            cells = int(16 + 500 * ease(lt, 0.2, 0.6) ** 2)
            put(c, J if cells > 380 else pixelate(J, cells), W / 2, 820, scale=0.97 + 0.03 * ease(lt, 0, 2))
            put(c, pl, W / 2, 1250, alpha=ease(lt, 0.7, 0.2))
        elif kind == "treble":
            put(c, Js, W / 2 - 210, 900, scale=0.75)
            for i, ch in enumerate(TRE):
                put(c, ch, W / 2 + 230, 720 + i * 130, alpha=ease(lt, 0.4 + 0.7 * i, 0.15))
            put(c, n1, W / 2, 1180, alpha=ease(lt, 2.6, 0.2))
        elif kind == "six":
            for i, ch in enumerate(SIX):
                x = W / 2 - 235 + (i // 3) * 470
                put(c, ch, x, 640 + (i % 3) * 130, alpha=1.0 if i < 3 else ease(lt, 0.9 + 0.55 * (i - 3), 0.15))
            put(c, Js, W / 2, 1230, scale=0.62)
        elif kind == "cactus":
            glow_under(c, W / 2, 800, 520, GOLD, 70)
            put(c, spo, W / 2, 640)
            if lt > 1.2:  # tachado
                x = 560 * ease(lt, 1.2, 0.3)
                ImageDraw.Draw(c).line([(W / 2 - 280, 640), (W / 2 - 280 + x, 640)], fill=RED + (255,), width=16)
            put(c, cj, W / 2, 860, alpha=ease(lt, 1.8, 0.2), scale=1.2 - 0.2 * ease(lt, 1.8, 0.3))
            put(c, cla, W / 2, 1060, alpha=ease(lt, 2.6, 0.2))
        elif kind in ("score02", "score43"):
            put(c, team["B"], W / 2 - 230, 600)
            put(c, team["R"], W / 2 + 230, 600)
            if kind == "score02":
                put(c, S02, W / 2, 820, alpha=ease(lt, 0.3, 0.2))
            else:
                glow_under(c, W / 2, 820, 480, GOLD, 70)
                put(c, S43, W / 2, 820, scale=1.25 - 0.25 * ease(lt, 0, 0.3))
                put(c, pill("REMONTADA", 56), W / 2, 1020, alpha=ease(lt, 1.2, 0.2))
            put(c, Js, W / 2 - 180, 1300, scale=0.5)
        elif kind == "units":
            glow_under(c, W / 2, 760, 520, GOLD, 70)
            put(c, u1899, W / 2, 700, scale=1.2 - 0.2 * ease(lt, 0, 0.3))
            put(c, upl, W / 2, 900, alpha=ease(lt, 0.5, 0.2))
            put(c, fund, W / 2, 1060, alpha=ease(lt, 3.0, 0.2))
            put(c, Js, W / 2 - 180, 1330, scale=0.45)
        elif kind == "final":
            glow_under(c, W / 2, 760, 520, GOLD, 70)
            put(c, mos, W / 2, 620, scale=1.2 - 0.2 * ease(lt, 0, 0.3))
            put(c, vs, W / 2, 800, alpha=ease(lt, 0.5, 0.2))
            put(c, pen, W / 2, 960, alpha=ease(lt, 2.4, 0.2))
            put(c, Js, W / 2, 1270, scale=0.55)
        elif kind == "pens":
            n = min(9, int(lt / 0.36))
            shootout(c, n, pending=n >= 9, lt=lt)
            put(c, Js, W / 2 - 180, 1250, scale=0.5)
        elif kind == "pens2":
            n = min(len(PENS), 10 + int(max(0, lt - 0.6) / 0.4)) if lt > 0.25 else 9
            shootout(c, n, pending=n == 9, lt=lt)
            put(c, res, W / 2 - 180, 1070, alpha=ease(lt, 2.3, 0.2), scale=1.2 - 0.2 * ease(lt, 2.3, 0.3))
            put(c, bdo, W / 2, 1300, alpha=ease(lt, 3.0, 0.2))
        elif kind == "sixofsix":
            glow_under(c, W / 2, 800, 520, GOLD, 80)
            put(c, t66, W / 2, 760, scale=1.25 - 0.25 * ease(lt, 0, 0.3))
            put(c, nadie, W / 2, 1000, alpha=ease(lt, 1.0, 0.2))
            put(c, Js, W / 2, 1300, scale=0.5, alpha=ease(lt, 0.3, 0.2))

    def pip(frame, lt):
        """Frenzy en recuadro abajo a la derecha (cabeza y torso), con borde rojo."""
        crop = frame.crop((140, 230, 940, 1230)).resize((400, 500), Image.LANCZOS)
        m = Image.new("L", crop.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, 399, 499], 40, fill=255)
        crop.putalpha(m)
        card = Image.new("RGBA", (416, 516), (0, 0, 0, 0))
        ImageDraw.Draw(card).rounded_rectangle([0, 0, 415, 515], 46, fill=RED + (255,))
        card.alpha_composite(crop, (8, 8))
        return card

    sc = EPIS[name]
    segs, t0, files = [], 0.0, []
    tmp = VOZ + name + "/"
    for i, s in enumerate(sc):
        wav = f"{tmp}l{i}.wav"
        env = fz.envelope(wav, fps)
        d = len(env) / fps + gap + (0.6 if s[4] == "cta" else 0)
        pad = f"{tmp}p{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", f"apad=whole_dur={d}", "-ar", "24000",
                        "-ac", "1", pad], check=True)
        files.append(pad)
        segs.append((t0, d, s, env, cap(s[3]) if s[3] else None))
        t0 += d
    total = t0
    open(tmp + "l.txt", "w").write("".join(f"file '{f}'\n" for f in files))
    audio = tmp + "a.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", tmp + "l.txt", audio],
                   check=True)

    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}datos-{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", path],
                          stdin=subprocess.PIPE)
    cover = None
    for k in range(int(total * fps)):
        t = k / fps
        st, d, s, env, cp = max((x for x in segs if x[0] <= t), key=lambda x: x[0])
        mode, pose, _, _, kind = s
        lt = t - st
        j = int(lt * fps)
        o = float(env[j]) if j < len(env) else 0.0
        f = fr.frame(pose, o, t, k, pop=ease(lt, 0, 0.18), talk=o)
        if mode == "full":
            c = f
            if kind == "hook":
                put(c, tag, W / 2, 150, alpha=ease(lt, 0.2, 0.2))
            if kind == "cta":
                put(c, q, W / 2, 230, alpha=ease(lt, 0, 0.2))
                put(c, Js, 790, 1330, scale=0.7, alpha=ease(lt, 0.2, 0.2))
                put(c, pr, W / 2, 1720, alpha=ease(lt, 0.5, 0.2))
                put(c, lk, W / 2, 1830, alpha=ease(lt, 0.9, 0.2))
            if cp is not None:
                put(c, cp, W / 2, 1480, alpha=ease(lt, 0, 0.1))
        else:
            c = B.copy()
            graphic(kind, c, lt)
            put(c, pip(f, lt), W - 240, H - 290, alpha=ease(lt, 0, 0.12))
            if cp is not None:
                put(c, cp, W / 2, 360, alpha=ease(lt, 0, 0.1))
        if kind == "reveal" and lt > 1.6 and cover is None:
            cover = c.convert("RGB")
        ff.stdin.write(c.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    if cover:
        cover.save(f"{OUT}datos-{name}-portada.jpg", quality=88)
    print("ok", name, round(total, 1))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--voz":
        names = [x for x in a[1:] if not x.isdigit()] or list(EPIS)
        only = {int(x) for x in a[1:] if x.isdigit()}
        for n in names:
            gen_voz(n, only)
    else:
        for n in a or EPIS:
            build(n)
