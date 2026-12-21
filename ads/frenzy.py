"""Frenzy: el personaje de la marca (render 3D del dueño, src/frenzy/) como títere animado, gratis y local.

- Labios: se borra la boca de cada pose (inpainting de OpenCV) y se pega una boca que abre y cierra según el
  volumen de la voz en cada cuadro (sincronía de labios por amplitud).
- Brazos: cambia de pose en cada frase (saluda, sorpresa, guiño, piensa) con un rebote corto, y el cuerpo se mueve
  al hablar.
- Voz: la de Frenzy (Chatterbox sin voz de referencia, con más entusiasmo). NO es la voz del dueño.

Uso como módulo:  fr = Frenzy(); fr.frame(pose, openness, t) -> lienzo 1080x1920
"""
import os

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
D = HERE + "src/frenzy/"
W, H = 1080, 1920
POSES = ["saluda", "sorpresa", "guino", "piensa"]
# Caja de la boca original (coordenadas de la imagen 941x1672), centro y escala de la boca animada, giro
BOX = {"saluda": (415, 655, 590, 765), "sorpresa": (462, 668, 560, 780), "guino": (415, 615, 625, 700),
       "piensa": (500, 660, 600, 710)}
MOUTH = {"saluda": (502, 712, 1.0, 0), "sorpresa": (511, 728, 1.0, 0), "guino": (522, 660, 0.92, 4),
         "piensa": (548, 686, 0.55, 8)}


def _load(n):
    return np.array(Image.open(D + n + ".png").convert("RGB"))


def _erase(im, box):
    x0, y0, x1, y1 = box
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2 + 8, (y1 - y0) // 2 + 8), 0, 0, 360, 255, -1)
    return cv2.inpaint(im, m, 12, cv2.INPAINT_TELEA)


def _sprite(im, clean, box, pad=6):
    """Recorta la boca con transparencia: lo que cambió entre la pose y la pose sin boca."""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    a, b = im[y0:y1, x0:x1].astype(int), clean[y0:y1, x0:x1].astype(int)
    d = np.abs(a - b).sum(2)
    al = np.clip((d - 18) * 6, 0, 255).astype(np.uint8)
    al = cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (5, 5), 0)
    rgba = np.dstack([im[y0:y1, x0:x1], al])
    ys, xs = np.nonzero(al > 40)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return Image.fromarray(rgba, "RGBA")


class Frenzy:
    def __init__(self):
        raw = {p: _load(p) for p in POSES}
        self.clean = {p: Image.fromarray(_erase(raw[p], BOX[p])) for p in POSES}
        self.open = _sprite(raw["saluda"], np.array(self.clean["saluda"]), BOX["saluda"])
        self.oh = _sprite(raw["sorpresa"], np.array(self.clean["sorpresa"]), BOX["sorpresa"])
        line = _sprite(raw["guino"], np.array(self.clean["guino"]), BOX["guino"])
        self.closed = line.resize((int(line.width * 0.62), max(8, int(line.height * 0.55))), Image.LANCZOS)

    def mouth(self, pose, o, k):
        """o: apertura 0..1; k: número de cuadro (alterna formas en vocales largas)."""
        cx, cy, s, rot = MOUTH[pose]
        if pose == "sorpresa":
            sp = self.oh
            w, h = int(sp.width * s * (0.8 + 0.2 * o)), int(sp.height * s * (0.4 + 0.6 * o))
        elif o < 0.14:
            sp = self.closed
            w, h = int(sp.width * s), int(sp.height * s)
            cy += 12 * s
        elif o > 0.75 and (k // 5) % 3 == 2:
            sp = self.oh
            w, h = int(sp.width * s * 0.9), int(sp.height * s * (0.55 + 0.45 * o))
        else:
            sp = self.open
            w, h = int(sp.width * s * (0.82 + 0.18 * o)), int(sp.height * s * (0.25 + 0.75 * o))
        m = sp.resize((max(4, w), max(4, h)), Image.LANCZOS)
        if rot:
            m = m.rotate(rot, Image.BICUBIC, expand=True)
        return m, cx, cy

    def frame(self, pose, o=0.0, t=0.0, k=0, pop=1.0, talk=0.0):
        """Lienzo 1080x1920 con Frenzy en `pose`. pop: 0..1 del rebote al cambiar de pose; talk: 0..1 nivel de voz."""
        im = self.clean[pose].copy()
        m, cx, cy = self.mouth(pose, o, k)
        im.paste(m, (int(cx - m.width / 2), int(cy - m.height / 2)), m)
        # escala a pantalla completa + rebote y vaivén
        sc = W / im.width * (1.0 + 0.035 * (1 - pop) + 0.006 * talk)
        bob = 7 * np.sin(t * 5.2) * (0.4 + talk)
        big = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        c.paste(big, (int((W - big.width) / 2), int(H - big.height + 20 + bob)))
        return c


def envelope(wav_path, fps=30):
    """Apertura de boca por cuadro (0..1) a partir del volumen de la voz."""
    import subprocess
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", wav_path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps
    n = len(a) // hop
    r = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    r = r / (np.percentile(r, 95) + 1e-6)
    r = np.convolve(r, [0.25, 0.5, 0.25], "same")
    return np.clip(r, 0, 1)


def talk_video(parts, out, fps=30, gap=0.25, cap_y=1480):
    """parts = [(pose, wav, subtítulo)] -> video vertical con voz, labios sincronizados y cambio de pose por frase."""
    import subprocess
    import tempfile
    from generar_ads import put, ease
    from tiktok_serie import cap
    fr = Frenzy()
    tmp = tempfile.mkdtemp()
    segs, t0, files = [], 0.0, []
    for i, (pose, wav, sub) in enumerate(parts):
        env = envelope(wav, fps)
        d = len(env) / fps
        segs.append((t0, d, pose, env, cap(sub) if sub else None))
        sil = f"{tmp}/s{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", f"apad=pad_dur={gap}", "-ar", "24000",
                        "-ac", "1", sil], check=True)
        files.append(sil)
        t0 += d + gap
    total = t0 + 0.4
    lst = f"{tmp}/l.txt"
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    audio = f"{tmp}/a.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, audio], check=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(int(total * fps)):
        t = k / fps
        s = max((x for x in segs if x[0] <= t), key=lambda x: x[0])
        st, d, pose, env, cp = s
        j = int((t - st) * fps)
        o = float(env[j]) if j < len(env) else 0.0
        c = fr.frame(pose, o, t, k, pop=ease(t - st, 0, 0.18), talk=o)
        if cp is not None:
            put(c, cp, W / 2, cap_y, alpha=ease(t - st, 0, 0.1))
        ff.stdin.write(c.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    return total
