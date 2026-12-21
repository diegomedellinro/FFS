"""Serie "Datos de jerseys" con Frenzy (técnica de abrir y cerrar loops).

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
}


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
    J = jersey("fcb_0809_home.png", 760, 0)
    Js = jersey("fcb_0809_home.png", 520, 0)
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
    tag = pill("DATOS DE JERSEYS #1", 54)
    t66 = white("6 DE 6", 260, 0.03, "Anton.ttf", GOLD)
    n1 = white("PRIMER TRIPLETE ESPAÑOL", 64, 0.02, "Anton.ttf", GOLD)
    nadie = white("NADIE LO HABÍA LOGRADO", 70, 0.02, "Anton.ttf")
    pl = pill("FC BARCELONA 08/09", 56)
    pr = pill("$800 · ENVÍO GRATIS", 56)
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
