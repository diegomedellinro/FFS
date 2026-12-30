"""Reel "Ya no voy a comprar más jerseys / La jersey:" (Barcelona visitante 26/27 x Kobe, 29 dic 2026). Edición mínima, sin Frenzy ni voz.

El video va casi intacto: solo el inicio en cámara lenta (para leer la frase), tres letreros y música propia con los golpes en los cortes.
Uso: python3 nomas.py video.mp4 -> out/nomas/ya-no-compro-mas.mp4 (el video de fondo no se sube al repo)."""
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import F, HERE

VID, OUT = sys.argv[1], HERE + "out/nomas/"
CORTE, B, SR = 1.2033, .718, 44100                    # corte del video donde aparece la jersey; pulso que cae en los cortes
D0 = CORTE * 2                                        # el inicio va a la mitad de velocidad
FIN = D0 + 11.32 - CORTE


def letrero(n, lineas, px, y, blanco=True):
    """Texto en cajas, como el de la app."""
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = F("MontB.ttf", px)
    alto = int(px * 1.5)
    for i, s in enumerate(lineas):
        w = d.textlength(s, font=f)
        cy = y + i * (alto - 4)
        d.rounded_rectangle([540 - w / 2 - 34, cy - alto / 2, 540 + w / 2 + 34, cy + alto / 2], 24, fill=(255, 255, 255, 255) if blanco else (226, 20, 34, 255))
        d.text((540, cy), s, font=f, fill=(12, 12, 14) if blanco else "white", anchor="mm")
    im.save(OUT + n + ".png")


def musica():
    """Trap tranquilo en Re menor, 83.6 bpm: solo un piano lejano mientras se lee la frase y todo entra con la jersey."""
    n = int((FIN + 1) * SR)
    o, ar = np.zeros(n), np.zeros(n)
    rg = np.random.default_rng(24)

    def add(b, t0, x, g):
        i = int(t0 * SR)
        if 0 <= i < n:
            b[i:i + len(x)] += x[:n - i] * g

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def tecla(m, d=1.6):
        t = np.arange(int(d * SR)) / SR
        return sum(np.sin(2 * np.pi * hz(m) * h * t * (1 + .0004 * h * h)) * np.exp(-t * (2 + 1.6 * h)) / h ** 1.3 for h in range(1, 7)) * np.minimum(1, t * 400)

    def b808(m, d):
        t = np.arange(int(d * SR)) / SR
        f = hz(m) * (1 + 1.6 * np.exp(-t * 38))
        x = np.tanh(2.6 * np.sin(2 * np.pi * np.cumsum(f) / SR))
        return x * np.exp(-t * 1.7) * np.minimum(1, (d - t) * 25)
    z = rg.standard_normal(int(.4 * SR))
    t = np.arange(len(z)) / SR
    agudo = z - np.convolve(z, np.ones(6) / 6, "same")
    hat, palma = agudo * np.exp(-t * 70), agudo * (np.exp(-t * 16) + .7 * np.exp(-((t - .012) / .006) ** 2))
    frase = [(0, 74), (.5, 77), (1, 81), (1.75, 79), (2.5, 77), (3, 76), (3.5, 72)], [(0, 74), (.5, 77), (1, 82), (1.75, 81), (2.5, 77), (3, 74), (3.5, 69)]
    for q, m in ((0, 74), (1, 77), (2, 81), (2.75, 79)):
        add(ar, .05 + q * B, tecla(m), .30)
    k = int(.7 * SR)                                                              # aire que sube hasta el corte
    s = rg.standard_normal(k)
    add(o, D0 - .7, (s - np.convolve(s, np.ones(8) / 8, "same")) * np.linspace(0, 1, k) ** 3, .10)
    c, t0 = 0, D0
    while t0 < FIN:
        for q, m in frase[c % 2]:
            add(ar, t0 + q * B, tecla(m), .26)
            add(ar, t0 + q * B, tecla(m - 12), .13)
        r = (38, 34)[c % 2]
        for q, d in ((0, 1.4), (1.5, .8), (2.5, 1.3)):
            add(o, t0 + q * B, b808(r, d * B * 1.1), .50)
        for q in (1, 3):
            add(o, t0 + q * B, palma, .17)
        for q in np.arange(0, 4, .25):
            add(o, t0 + q * B, hat, .085 if q % .5 == 0 else .045)
        for q in (3.5, 3.5833, 3.6667):
            add(o, t0 + q * B, hat, .05)
        t0 += 4 * B
        c += 1
    e = np.zeros(n)
    for d, g in ((.27, .35), (.54, .18), (.81, .09)):
        e[int(d * SR):] += ar[:-int(d * SR)] * g
    x = np.tanh(1.3 * (o + ar + e))
    t = np.arange(n) / SR
    x *= np.clip((FIN - t) / .35, 0, 1)
    return (x / np.abs(x).max() * .8)[:int(FIN * SR)]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    letrero("a", ["“Ya no voy a comprar", "más jerseys”"], 66, 400)
    letrero("b", ["La jersey:"], 78, 400)
    letrero("c", ["Mándaselo al que siempre", "dice lo mismo"], 58, 400, False)
    fc = (f"[0:v]fps=60000/1001,split[p][q];[p]trim=0:{CORTE},setpts=2*(PTS-STARTPTS)[p1];[q]trim={CORTE},setpts=PTS-STARTPTS[q1];"
          f"[p1][q1]concat=n=2:v=1,fps=30,setsar=1[v];"
          f"[v][1:v]overlay=enable='lt(t,{D0 - .02:.3f})'[v1];[v1][2:v]overlay=enable='between(t,{D0 - .02:.3f},{FIN - 3.0:.3f})'[v2];"
          f"[v2][3:v]overlay=enable='gte(t,{FIN - 3.0:.3f})',format=yuv420p[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", VID, "-i", OUT + "a.png", "-i", OUT + "b.png", "-i", OUT + "c.png",
                    "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex", fc, "-map", "[o]", "-map", "4:a", "-t", f"{FIN:.3f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-af", "loudnorm=I=-15:TP=-4:LRA=9", "-c:a", "aac",
                    "-ar", "44100", "-b:a", "192k", "-movflags", "+faststart", OUT + "ya-no-compro-mas.mp4"], input=musica().astype(np.float32).tobytes(), check=True)
