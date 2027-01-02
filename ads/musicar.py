"""Agrega música propia (sin letra ni derechos) a reels ya armados, sin volver a dibujar los cuadros. Baja sola cuando hay voz.

Objetivo medido en la banda que sí suena en un celular (300 a 8000 Hz): ver HABLA y PAUSA.
Salida: out/con_musica/<nombre>.mp4 (el original no se toca).
Uso: python3 musicar.py            (todos)   |   python3 musicar.py kaka top5
"""
import os
import subprocess
import sys
import numpy as np
import kinetic as K

R = K.HERE + "out/reels_ideas/reel-"
# nombre: (video, bpm, tono en semitonos). Los de Frenzy se remezclan desde sus voces; los demás desde su audio ya armado.
SOLO_VOZ = {"tarjeta": (R + "tarjeta-voz.mp4", 108, 2), "regalaron": (R + "regalaron-voz.mp4", 114, -2),
            "top5": (R + "top5-voz.mp4", 122, 0), "monitos3x2": (R + "monitos3x2-voz.mp4", 124, 3),
            "cena1": (R + "cena1-voz.mp4", 104, -1), "cena2": (R + "cena2-voz.mp4", 112, 1), "kaka": (R + "kaka-voz.mp4", 118, -3)}
FRENZY = {
    "regalo_madrid": ("madrid/regalo-madrid-frenzy.mp4", 0, 0),"america": ("datos/america-final-2013-frenzy.mp4", 120, 0), "madrid": ("madrid/madrid-diamantes-frenzy.mp4", 112, 3),
          "kobe": ("kobe/barcelona-kobe-frenzy.mp4", 116, -2), "napoli100": ("kinetic/datos-napoli100.mp4", 122, 1),
          "navidad": ("navidad/navidad-frenzy.mp4", 0, 0),
          "tres_madrid": ("madrid/tres-madrid-frenzy.mp4", 118, 5),
          "navidad_usa": ("navidad/navidad-usa.mp4", 0, 0),
          "pauta3x2": ("pauta/pauta-3x2-frenzy.mp4", 104, 2),
          "pauta_corta": ("pauta/pauta-corta-frenzy.mp4", 118, 0),
          "propositos": ("propositos/propositos-aficiones-frenzy.mp4", 114, 3),
          "retro": ("retro/jerseys-retro-frenzy.mp4", 0, 0),
          "francia": ("francia/francia-zidane-frenzy.mp4", 0, 0),
          "dragon": ("dragon/estrena-dragon.mp4", 0, 0),
          "reyes": ("reyes/carta-a-los-reyes.mp4", 0, 0),
          "elevador": ("elevador/el-elevador-1999.mp4", 0, 0),
          "psg": ("psg/estrellas-o-equipo.mp4", 0, 0),
          "ciegas": ("ciegas/ranking-a-ciegas-frenzy.mp4", 0, 0),
          "poster3x2": ("poster/poster-3x2.mp4", 100, -2),
          "pausa": ("poster/pausa-barca.mp4", 120, 1),
          "tipos": ("tipos/tipos-de-aficionados-frenzy.mp4", 126, 4),
          "rosa": ("barca/concepto-rosa-frenzy.mp4", 116, -1),
          "cr9": ("cr9/cristiano-el-9.mp4", 108, 2),
          "adivina": ("adivina/adivina-la-jersey.mp4", 116, 5),
          "edad_prep": ("edad/edad-barca.mp4", 120, -4),
          "edad_madrid": ("edad/edad-madrid.mp4", 112, 2)}
SR = 24000
# dB de la música bajo la voz (con 11 y 6 le pareció muy fuerte al dueño, con 23 y 18 no se oía) y subida de la voz
HABLA, PAUSA, VOZ_DB = 16.5, 11.5, 2.5


def banda(x):
    f = np.fft.rfft(x)
    hz = np.fft.rfftfreq(len(x), 1 / SR)
    f[(hz < 300) | (hz > 8000)] = 0
    return np.fft.irfft(f, len(x))


def rms(x):
    return np.sqrt((x ** 2).mean()) + 1e-9


def lee(f):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.int16) / 32768


def pista(total, bpm, tono):
    r = 2 ** (tono / 12)
    x = K.music_viva(total * r + 1, SR, bpm / r)
    return np.interp(np.arange(int(total * SR)) * r, np.arange(len(x)), x)


def mezcla(base, voz, mu):
    """base = audio del video sin música; voz = solo voz (o el mismo audio) para medir y para bajar la música."""
    n = len(base)
    voz, mu = np.pad(voz, (0, n))[:n], np.pad(mu, (0, n))[:n]
    q = int(.02 * SR)
    e = np.sqrt(np.convolve(banda(voz) ** 2, np.ones(q) / q, "same"))
    hab = e > 0.12 * np.percentile(e, 95)
    m = np.convolve(hab, np.ones(int(.35 * SR)), "same") > 0          # une las sílabas
    g = np.convolve(m, np.ones(int(.2 * SR)) / int(.2 * SR), "same")
    nivel = rms(banda(voz)[hab]) / rms(banda(mu))
    t = np.arange(n) / SR
    g = nivel * (10 ** (-PAUSA / 20) * (1 - g) + 10 ** (-HABLA / 20) * g) * np.clip(t / .15, 0, 1) * np.clip((n / SR - t) / .8, 0, 1)
    return base + mu * g, 20 * np.log10(rms(banda(voz)[hab]) / rms(banda(mu * g)[hab]))


def main(k):
    if k in SOLO_VOZ:
        src, bpm, tono = SOLO_VOZ[k]
        base = voz = lee(src)
        mu = pista(len(base) / SR, bpm, tono)
    else:
        src, bpm, tono = FRENZY[k]
        src = K.HERE + "out/" + src
        if k == "napoli100":
            datos = K.napoli100()
        else:
            datos = __import__("edad_prep" if k.startswith("edad") else k).escenas()   # edad_madrid: correr con EDAD=madrid
        _, lines, cues, total, _ = datos
        n = int(total * SR)
        voz = np.zeros(n + SR * 3)
        for t0, w in lines:
            x = lee(w)
            voz[int(t0 * SR):][:len(x)] += x * .95
        base = voz.copy()
        for t0, c in cues:
            x = K.sfx(c)
            i = max(0, int(t0 * SR))
            base[i:i + len(x)] += x[:len(base) - i]
        base, voz = base[:n], voz[:n]
        mu = pista(total, bpm, tono) if bpm else __import__(k).musica(total)
    y, db = mezcla(base, voz, mu)
    os.makedirs(K.HERE + "out/con_musica", exist_ok=True)
    out = K.HERE + f"out/con_musica/{k}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-af",
                    f"volume={VOZ_DB}dB,alimiter=limit=0.89:attack=3:release=60:level=disabled", "-c:a", "aac", "-ar", "44100", "-b:a", "160k", "-movflags", "+faststart", out],
                   input=y.astype(np.float32).tobytes(), check=True)
    print(f"{k}: música {db:.1f} dB bajo la voz, {len(y) / SR:.1f} s")


if __name__ == "__main__":
    for k in sys.argv[1:] or [*SOLO_VOZ, *FRENZY]:
        main(k)
