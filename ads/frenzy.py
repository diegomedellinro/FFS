"""Frenzy: el personaje de la marca (render 3D del dueño, src/frenzy/) como títere animado, gratis y local.

- Labios: se borra la boca de cada pose (inpainting de OpenCV) y se pega una boca que abre y cierra según el
  volumen de la voz en cada cuadro (sincronía de labios por amplitud).
- Brazos: cambia de pose en cada frase (saluda, sorpresa, guiño, piensa) con un rebote corto, y el cuerpo se mueve
  al hablar.
- Voz: la de Frenzy (Chatterbox sin voz de referencia, con más entusiasmo). NO es la voz del dueño.

Versiones: "barcelona" (original), "napoli" y "madrid". Se elige con Frenzy("napoli") o FRENZY_VERSION=napoli.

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
BOX = {"saluda": (412, 650, 594, 768), "sorpresa": (462, 668, 560, 780), "guino": (430, 620, 630, 705),
       "piensa": (500, 660, 600, 710)}
MOUTH = {"saluda": (502, 712, 1.0, 0), "sorpresa": (511, 728, 1.0, 0), "guino": (524, 670, 0.9, 4),
         "piensa": (548, 686, 0.55, 8)}


# Versiones de Frenzy segun la jersey que trae puesta (mismas 4 poses, misma medida y encuadre)
VERSIONES = {"barcelona": D, "napoli": D + "napoli/", "madrid": D + "madrid/"}


def carpeta(version=None):
    """Carpeta de la version pedida; si no se dice, la de FRENZY_VERSION o la de Barcelona (la original)."""
    v = version or os.environ.get("FRENZY_VERSION") or "barcelona"
    if v not in VERSIONES:
        raise ValueError(f"Frenzy no tiene version {v!r}; hay: {', '.join(VERSIONES)}")
    return VERSIONES[v]


def _load(n, version=None):
    return np.array(Image.open(carpeta(version) + n + ".png").convert("RGB"))


def _erase(im, box):
    """Borra la boca: marca los pixeles de la caja que no parecen piel (labios, dientes, sombra de la sonrisa) y los
    rellena con la piel de alrededor. No toca la nariz porque queda fuera de la caja."""
    x0, y0, x1, y1 = box
    reg = im[y0:y1, x0:x1].astype(int)
    ring = np.concatenate([im[y0 - 6:y0, x0:x1].reshape(-1, 3), im[y1:y1 + 6, x0:x1].reshape(-1, 3),
                           im[y0:y1, x0 - 6:x0].reshape(-1, 3), im[y0:y1, x1:x1 + 6].reshape(-1, 3)])
    skin = np.median(ring, 0)
    far = np.abs(reg - skin).sum(2) > 40
    m = np.zeros(im.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = far.astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((11, 11), np.uint8))
    m[:y0 - 2] = 0
    return cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA)


def _sprite(im, clean, box, ell, pad=6):
    """Recorta solo la boca con transparencia: lo que cambió entre la pose y la pose sin boca, dentro de una elipse
    ajustada a los labios (así no arrastra piel ni la punta de la nariz)."""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    a, b = im[y0:y1, x0:x1].astype(int), clean[y0:y1, x0:x1].astype(int)
    d = np.abs(a - b).sum(2)
    al = np.clip((d - 35) * 5, 0, 255).astype(np.uint8)
    e = np.zeros_like(al)
    cx, cy, rx, ry = ell
    cv2.ellipse(e, (cx - x0, cy - y0), (rx, ry), 0, 0, 360, 255, -1)
    al = np.minimum(al, cv2.GaussianBlur(e, (9, 9), 0))
    al = cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (5, 5), 0)
    rgba = np.dstack([im[y0:y1, x0:x1], al])
    ys, xs = np.nonzero(al > 40)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return Image.fromarray(rgba, "RGBA")


def _smile(w=120, h=26, ss=4):
    """Boca cerrada dibujada: una sonrisa delgada que se adelgaza en las puntas (sin recortar nada de la cara)."""
    from PIL import ImageDraw
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    n = 40
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        pts = []
        for u in (u0, u1):
            x = (0.04 + 0.92 * u) * w * ss
            y = (0.25 + 0.5 * (1 - (2 * u - 1) ** 2)) * h * ss
            pts.append((x, y))
        th = (1.5 + 3.5 * (1 - abs(2 * ((u0 + u1) / 2) - 1) ** 2)) * ss
        dr.line(pts, fill=(48, 28, 22, 255), width=int(th))
    return im.resize((w, h), Image.LANCZOS)


class Frenzy:
    def __init__(self, version=None):
        raw = {p: _load(p, version) for p in POSES}
        self.clean = {p: Image.fromarray(self._sin_boca(raw[p], p, version)) for p in POSES}
        self.open = _sprite(raw["saluda"], np.array(self.clean["saluda"]), BOX["saluda"], (502, 713, 80, 46))
        self.oh = _sprite(raw["sorpresa"], np.array(self.clean["sorpresa"]), BOX["sorpresa"], (511, 728, 40, 52))
        self.raw = {p: Image.fromarray(raw[p]) for p in POSES}
        self.closed = _smile()

    @staticmethod
    def _sin_boca(im, p, version):
        """La cara es la misma en todas las versiones: se usa el parche ya limpio de la original, que no deja manchas
        en la barbilla, igualando el tono y difuminando la orilla."""
        if carpeta(version) == D:
            return _erase(im, BOX[p])
        base = _load(p, "barcelona")
        x0, y0, x1, y1 = BOX[p]
        m = np.zeros(im.shape[:2], np.uint8)
        m[y0 - 4:y1 + 6, x0 - 14:x1 + 14] = 255
        ring = (cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0) & (m == 0)
        dif = np.median(im[ring].astype(int) - base[ring], 0)
        a = (cv2.GaussianBlur(m, (13, 13), 0) / 255.0)[..., None]
        return np.clip(im * (1 - a) + (_erase(base, BOX[p]) + dif) * a, 0, 255).astype(np.uint8)

    def mouth(self, pose, o, k):
        """o: apertura 0..1; k: número de cuadro (alterna formas en vocales largas)."""
        cx, cy, s, rot = MOUTH[pose]
        if pose == "sorpresa":
            sp = self.oh
            w, h = int(sp.width * s * (0.8 + 0.2 * o)), int(sp.height * s * (0.4 + 0.6 * o))
        elif o < 0.14:
            sp = self.closed
            w, h = int(sp.width * s), int(sp.height * s)
            cy += 8 * s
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
        if o < 0.14 and pose in ("guino", "piensa"):
            im = self.raw[pose].copy()          # su boca original ya es cerrada
        else:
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


def talk_video(parts, out, fps=30, gap=0.25, cap_y=1480, version=None):
    """parts = [(pose, wav, subtítulo)] -> video vertical con voz, labios sincronizados y cambio de pose por frase."""
    import subprocess
    import tempfile
    from generar_ads import put, ease
    from tiktok_serie import cap
    fr = Frenzy(version)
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
