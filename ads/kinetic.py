"""Estilo "tipografía en movimiento" para los videos de Frenzy (gratis y local).

Cada palabra entra justo cuando se dice; las palabras clave van gigantes DETRÁS de Frenzy (mates de frenzy_mate.py),
otras van curvas alrededor de su cabeza, y la cámara se acerca y se aleja en cada frase con barrido. Formato inspirado
en un reel de referencia del dueño (21 dic 2026): se toma la técnica, no el video, ni la música, ni las personas.

Una toma (shot) = dict(t0, t1, pose, cam=[(t, zoom, x, y)], blur=0/1, els=[El...]). Tiempos en segundos absolutos.
Uso: python3 kinetic.py prueba [--hoja t1,t2,...]
"""
import multiprocessing
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import frenzy as fz

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
W, H, FPS = 1080, 1920, 30
RED, RED2 = (255, 74, 54), (214, 8, 24)
GOLD, GOLD2 = (255, 226, 120), (240, 158, 24)
WHITE = (255, 255, 255)
F = lambda n, s: ImageFont.truetype(HERE + "fonts/" + n, s)


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def back(x, s=1.4):
    """Llega pasándose tantito y regresa."""
    x = min(1.0, max(0.0, x)) - 1
    return x * x * ((s + 1) * x + s) + 1


# ------------------------------------------------------------ textos (sprites RGBA en numpy)
def _finish(mask, c1, c2, glow=None, pad=40):
    """Máscara -> letras con degradado vertical, filo claro y sombra."""
    m = np.pad(mask, pad)
    h, w = m.shape
    ys = np.nonzero(m.max(1))[0]
    g = np.clip((np.arange(h) - ys[0]) / max(1, ys[-1] - ys[0]), 0, 1)[:, None, None]
    rgb = np.array(c1) * (1 - g) + np.array(c2) * g
    rgb = np.broadcast_to(rgb, (h, w, 3)).copy()
    a = m.astype(np.float32) / 255
    if c1 != WHITE:     # filo de luz arriba a la izquierda
        edge = np.clip(a - np.roll(np.roll(a, 4, 0), 4, 1), 0, 1)[..., None]
        rgb = rgb * (1 - 0.55 * edge) + 255 * 0.55 * edge
    sh = cv2.GaussianBlur(np.roll(a, 8, 0), (0, 0), 13) * 0.95
    out = np.zeros((h, w, 4), np.float32)
    al = a + sh * (1 - a)
    base = np.array(glow if glow else (0, 0, 0), np.float32)
    out[..., :3] = (rgb * a[..., None] + base * (sh * (1 - a))[..., None]) / np.maximum(al, 1e-4)[..., None]
    out[..., 3] = al * 255
    return out.astype(np.uint8)


def word(txt, size, font="Poppins-Bold.ttf", c1=WHITE, c2=(214, 214, 220), track=-0.045, sy=1.0, glow=None):
    f = F(font, size)
    x, xs = 0.0, []
    for ch in txt:
        xs.append(x)
        x += f.getlength(ch) + track * size
    im = Image.new("L", (int(x + size), int(size * 1.7)), 0)
    d = ImageDraw.Draw(im)
    for ch, px in zip(txt, xs):
        d.text((size * 0.3 + px, size * 0.15), ch, font=f, fill=255)
    m = np.array(im.crop(im.getbbox()))
    if sy != 1:
        m = cv2.resize(m, None, fx=1, fy=sy, interpolation=cv2.INTER_CUBIC)
    return _finish(m, c1, c2, glow)


def BIG(txt, size, gold=False, sy=1.35):
    return word(txt, size, "Anton.ttf", GOLD if gold else RED, GOLD2 if gold else RED2, -0.01, sy)


def arc(parts, size, r, a0, up=True, font="Poppins-Bold.ttf"):
    """Texto curvo. parts=[(texto, color)]; a0 = ángulo del centro en grados (−90 = arriba). Devuelve un sprite por
    parte, todos del mismo tamaño y centrados en el centro del círculo (así cada palabra entra a su tiempo)."""
    f = F(font, size)
    s = r + size * 2
    txt = [(ch, i, c) for i, (t, c) in enumerate(parts) for ch in t]
    wid = [f.getlength(ch) * 0.96 for ch, _, _ in txt]
    tot = sum(wid)
    pos, outs = -tot / 2, [Image.new("L", (2 * s, 2 * s), 0) for _ in parts]
    for (ch, i, c), wd in zip(txt, wid):
        th = (pos + wd / 2) / r
        pos += wd
        ang = np.radians(a0) + (th if up else -th)
        g = Image.new("L", (size * 2, size * 2), 0)
        ImageDraw.Draw(g).text((size, size), ch, font=f, fill=255, anchor="mm")
        rot = -(np.degrees(ang) + 90) if up else -(np.degrees(ang) - 90)
        g = g.rotate(rot, Image.BICUBIC)
        x, y = s + r * np.cos(ang) - size, s + r * np.sin(ang) - size
        outs[i].paste(255, (int(x), int(y)), g)
    res = []
    for (t, c), im in zip(parts, outs):
        c1, c2 = {"w": (WHITE, (225, 225, 230)), "r": (RED, RED2), "g": (GOLD, GOLD2)}[c]
        sp = _finish(np.array(im), c1, c1 if c == "w" else c2, pad=0)
        res.append(sp)
    return res


def badge(txt, w=330, h=250, size=150):
    im = Image.new("RGBA", (w * 2 + 160, h * 2 + 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([80, 80, 80 + w * 2, 80 + h * 2], 36, fill=RED2 + (255,))
    d.text((80 + w, 80 + h), txt, font=F("Anton.ttf", size * 2), fill="white", anchor="mm")
    im = np.array(im.resize((w + 80, h + 80), Image.LANCZOS))
    gl = cv2.GaussianBlur(im[..., 3], (0, 0), 18)
    a = im[..., 3:4] / 255
    out = im.copy()
    out[..., :3] = im[..., :3] * a + np.array(RED) * (1 - a)
    out[..., 3] = np.maximum(im[..., 3], gl * 0.7)
    return out


# ------------------------------------------------------------ composición
class El:
    """Elemento en el mundo. frm = desplazamiento de entrada; depth > 1 se mueve más con la cámara; layer back/front."""

    def __init__(self, spr, x, y, t0, t1=99, frm=(0, 0), s0=1.0, rot0=0, rot=0, depth=1.0, layer="front", dur=0.22,
                 spin=0.0, float_=0.0):
        self.__dict__.update(locals())


def blit(c, spr, cx, cy, sc=1.0, rot=0.0, alpha=1.0, mb=(0, 0)):
    """Pega el sprite centrado en (cx, cy); mb = barrido en pixeles (desenfoque de movimiento)."""
    h, w = spr.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc)
    ca, sa = abs(m[0, 0]), abs(m[0, 1])
    n = int(max(abs(mb[0]), abs(mb[1])))
    pad = n + 2
    nw, nh = int(h * sa + w * ca) + 2 * pad, int(h * ca + w * sa) + 2 * pad
    x0, y0 = cx - nw / 2, cy - nh / 2
    ix0, iy0 = max(0, int(np.floor(x0))), max(0, int(np.floor(y0)))
    ix1, iy1 = min(W, int(np.ceil(x0 + nw))), min(H, int(np.ceil(y0 + nh)))
    if ix1 <= ix0 or iy1 <= iy0 or alpha <= 0.01:
        return
    m[0, 2] += cx - w / 2 - ix0
    m[1, 2] += cy - h / 2 - iy0
    pm = spr.astype(np.float32)
    pm[..., :3] *= pm[..., 3:4] / 255
    o = cv2.warpAffine(pm, m, (ix1 - ix0, iy1 - iy0), flags=cv2.INTER_AREA if sc < 0.6 else cv2.INTER_LINEAR)
    if n > 3:
        k = np.zeros((n | 1, n | 1), np.float32)
        q = (n | 1) // 2
        v = np.array(mb, float) / max(1, n) * q
        cv2.line(k, (int(q - v[0]), int(q - v[1])), (int(q + v[0]), int(q + v[1])), 1.0)
        o = cv2.filter2D(o, -1, k / k.sum())
    a = o[..., 3:4] / 255 * alpha
    reg = c[iy0:iy1, ix0:ix1]
    reg[:] = reg * (1 - a) + o[..., :3] * alpha


_P = {}


def plate():
    """Fondo de la tienda sin Frenzy (relleno y desenfocado, como lente de retrato)."""
    if "pl" not in _P:
        im = np.array(Image.open(fz.D + "saluda.png").convert("RGB"))
        ma = np.maximum.reduce([cv2.imread(fz.D + f"mate_{p}.png", 0) for p in ("saluda", "guino")])
        sm = cv2.resize(im, (188, 334), interpolation=cv2.INTER_AREA)
        mm = cv2.dilate((cv2.resize(ma, (188, 334)) > 8).astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
        fill = cv2.GaussianBlur(cv2.inpaint(sm, mm, 5, cv2.INPAINT_TELEA), (0, 0), 3)
        big = cv2.resize(fill, (941, 1672), interpolation=cv2.INTER_CUBIC)
        k = cv2.GaussianBlur(cv2.dilate(ma, np.ones((25, 25), np.uint8)), (0, 0), 12)[..., None] / 255
        out = cv2.GaussianBlur((im * (1 - k) + big * k).astype(np.uint8), (0, 0), 5)
        yy, xx = np.mgrid[0:1672, 0:941]
        vig = 1 - 0.55 * np.clip(np.hypot((xx - 470) / 620, (yy - 760) / 1000), 0, 1) ** 2
        out = np.clip(out * vig[..., None] * 0.72, 0, 255).astype(np.uint8)
        _P["pl"] = np.dstack([out, np.full(out.shape[:2], 255, np.uint8)])
    return _P["pl"]


def frenzy_sprite(pose, o, k):
    if "fr" not in _P:
        _P["fr"] = fz.Frenzy()
        _P["ma"] = {p: cv2.imread(fz.D + f"mate_{p}.png", 0) for p in fz.POSES}
    fr = _P["fr"]
    if o < 0.14 and pose in ("guino", "piensa"):
        im = fr.raw[pose]
    else:
        im = fr.clean[pose].copy()
        m, cx, cy = fr.mouth(pose, o, k)
        im.paste(m, (int(cx - m.width / 2), int(cy - m.height / 2)), m)
    return np.dstack([np.array(im), _P["ma"][pose]])


FX, FY, FS = W / 2, 1190, 1.0     # Frenzy en el mundo: centro del sprite y escala


def cam_at(keys, t):
    if t <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            u = ease((t - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * u for p, q in zip(a[1:], b[1:]))
    return keys[-1][1:]


def render(shots, t, k, env):
    s = max((x for x in shots if x["t0"] <= t), key=lambda x: x["t0"])
    lt, left = t - s["t0"], s["t1"] - t
    z, cx, cy = cam_at(s["cam"], t)
    z *= 1 + 0.012 * lt                      # deriva lenta, para que nunca esté quieta
    whip = 0.0
    if lt < 0.16 and s is not shots[0]:      # entra con golpe de cámara
        whip = 1 - lt / 0.16
        z *= 1 + 0.35 * whip ** 2
    if left < 0.1 and s is not shots[-1]:
        whip = max(whip, 1 - left / 0.1)
        z *= 1 + 0.25 * whip ** 2

    def proj(x, y, d):
        zz = 1 + (z - 1) * d
        return W / 2 + (x - W / 2 - (cx - W / 2) * d) * zz, H / 2 + (y - H / 2 - (cy - H / 2) * d) * zz, zz

    c = np.zeros((H, W, 3), np.float32)
    px, py, pz = proj(W / 2, H / 2, 0.45)
    blit(c, plate(), px, py, pz * 1.38)

    def draw(e):
        a = (t - e.t0) / e.dur
        if a <= 0 or t >= e.t1:
            return
        u, v = back(a), 1 - ease(a)
        out = ease((t - e.t1 + 0.12) / 0.12) if e.t1 < 90 else 0
        x, y, zz = proj(e.x + e.frm[0] * v, e.y + e.frm[1] * v + e.float_ * np.sin((t - e.t0) * 2.4), e.depth)
        blit(c, e.spr, x, y, zz * (e.s0 + (1 - e.s0) * u), e.rot + e.rot0 * v + e.spin * (t - e.t0),
             min(1, a * 2.2) * (1 - out), (e.frm[0] * v * 0.3, e.frm[1] * v * 0.3))

    for e in s["els"]:
        if e.layer == "back":
            draw(e)
    o = float(env[k]) if k < len(env) else 0.0
    x, y, zz = proj(FX, FY + s.get("dy", 0) + 7 * np.sin(t * 5.2) * (0.3 + o), 1.0)
    blit(c, frenzy_sprite(s["pose"], o, k), x, y, zz * s.get("fs", FS))
    if s.get("blur"):
        b = s["blur"] * ease((t - s.get("bt", s["t0"])) / 0.25)
        if b > 0.05:
            q = cv2.resize(c, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            c = cv2.resize(cv2.GaussianBlur(q, (0, 0), 5 * b), (W, H)) * (1 - 0.28 * b)
    for e in s["els"]:
        if e.layer == "front":
            draw(e)
    if whip > 0.05:                          # barrido radial del cambio de toma
        acc = c.copy()
        for i in range(1, 5):
            m = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + 0.035 * i * whip)
            acc += cv2.warpAffine(c, m, (W, H))
        c = acc / 5
    return np.clip(c, 0, 255).astype(np.uint8)


# ------------------------------------------------------------ sonido propio (sintetizado)
def sfx(kind, sr=24000):
    rng = np.random.default_rng(4)
    if kind == "whoosh":
        n = int(0.34 * sr)
        x = rng.standard_normal(n)
        x = np.convolve(x, np.ones(6) / 6, "same") - np.convolve(x, np.ones(60) / 60, "same")
        return x * np.sin(np.pi * np.linspace(0, 1, n)) ** 3 * 0.30
    if kind == "pop":
        n = int(0.09 * sr)
        tt = np.arange(n) / sr
        return np.sin(2 * np.pi * (520 * tt + 2600 * tt ** 2)) * np.exp(-tt * 48) * 0.22
    n = int(0.9 * sr)                        # golpe grave
    tt = np.arange(n) / sr
    return (np.sin(2 * np.pi * (52 * tt + 9 * (1 - np.exp(-tt * 18)))) * np.exp(-tt * 5.5) * 0.65
            + rng.standard_normal(n) * np.exp(-tt * 45) * 0.12)


def mix(lines, cues, total, out, sr=24000):
    a = np.zeros(int(total * sr) + sr)
    for t0, w in lines:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", w, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.int16) / 32768
        i = int(t0 * sr)
        a[i:i + len(x)] += x * 0.95
    for t0, kd in cues:
        x = sfx(kd)
        i = max(0, int(t0 * sr))
        a[i:i + len(x)] += x[:len(a) - i]
    a = np.tanh(a[:int(total * sr)] * 1.05)
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                        "-ar", "44100", out], input=(a * 32000).astype(np.int16).tobytes())
    p.check_returncode()


def _chunk(args):
    fn, k0, k1, out = args
    cv2.setNumThreads(1)
    shots, _, _, total, env = fn()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf",
                           "18", "-preset", "fast", "-threads", "1", out], stdin=subprocess.PIPE)
    for k in range(k0, k1):
        ff.stdin.write(render(shots, k / FPS, k, env).tobytes())
    ff.stdin.close()
    ff.wait()
    return out


def make(fn, out, jobs=4):
    from concurrent.futures import ProcessPoolExecutor
    import tempfile
    _, lines, cues, total, _ = fn()
    tmp = tempfile.mkdtemp()
    n = int(total * FPS)
    cut = [n * i // (jobs * 2) for i in range(jobs * 2 + 1)]
    # spawn: con fork los procesos se quedan trabados por los hilos de OpenCV
    with ProcessPoolExecutor(jobs, mp_context=multiprocessing.get_context("spawn")) as ex:
        fs = list(ex.map(_chunk, [(fn, a, b, f"{tmp}/{i}.mp4") for i, (a, b) in enumerate(zip(cut, cut[1:]))]))
    open(f"{tmp}/l.txt", "w").write("".join(f"file '{f}'\n" for f in fs))
    mix(lines, cues, total, f"{tmp}/a.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-i",
                    f"{tmp}/a.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out],
                   check=True)
    print("ok", out, round(total, 1))


# ------------------------------------------------------------ prueba: primeras 3 frases del #3
def prueba():
    V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "mu0708/"
    wavs = [V + f"l{i}.wav" for i in range(3)]
    A, B, C = 0.0, 3.22, 6.05                # inicio de cada frase
    total = 10.6
    env = np.zeros(int(total * FPS) + 2, np.float32)
    for t0, w in zip((A, B, C), wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    hx, hy = 567, 705                        # centro de la cabeza en el mundo
    L, R, U, Dn = (-500, 0), (500, 0), (0, -400), (0, 400)
    a1 = arc([("de la ", "w"), ("historia", "g")], 100, 520, 90, up=False)
    a2 = arc([("¿quién ", "w"), ("ganó?", "r")], 104, 400, -90)
    a3 = arc([("quedó en", "w")], 78, 400, -90)
    a4 = arc([("el ", "w"), ("de", "w")], 84, 400, -128)
    a5 = arc([("MANCHESTER UNITED ", "w"), ("07/08", "g")], 76, 640, -90, font="Anton.ttf")
    jer = Image.open(HERE + "src/mu0708_moscu.png")
    jer = np.array(jer.resize((830, int(jer.height * 830 / jer.width)), Image.LANCZOS))
    jp = np.pad(jer, ((50, 50), (50, 50), (0, 0)))
    gl = cv2.GaussianBlur(jp[..., 3], (0, 0), 24)
    al = jp[..., 3:4] / 255
    jp[..., :3] = jp[..., :3] * al + np.array(RED2) * (1 - al)
    jp[..., 3] = np.maximum(jp[..., 3], (gl * 0.8).astype(np.uint8))
    shots = [
        dict(t0=0, t1=1.44, pose="sorpresa", blur=1, bt=0.12, cam=[(0, 1.55, 560, 760), (0.3, 1.0, 540, 960)], els=[
            El(word("los", 150), 300, 620, 0.10, frm=U, depth=1.3),
            El(word("aficionados", 176), 540, 780, 0.20, frm=L, depth=1.3),
            El(word("ya", 190), 330, 960, 0.76, frm=L, depth=1.3),
            El(word("votaron", 250, c1=RED, c2=RED2), 570, 1130, 1.0, frm=(0, 500), s0=1.5, depth=1.3)]),
        dict(t0=1.44, t1=B, pose="sorpresa", cam=[(1.44, 1.0, 540, 900), (2.6, 1.0, 540, 940), (3.1, 1.02, 540, 955)],
             els=[
            El(word("por el", 92), 230, 175, 1.46, frm=U),
            El(BIG("MEJOR", 375, sy=1.35), 540, 460, 1.70, frm=(0, 260), s0=0.7, layer="back", depth=0.85, dur=0.28),
            El(BIG("BALÓN DE ORO", 182, gold=True, sy=1.25), 540, 1370, 1.96, frm=R, depth=1.15),
            El(a1[0], 540, 1120, 2.62, frm=(-120, 160), depth=1.15, rot0=25),
            El(a1[1], 540, 1120, 2.80, frm=(120, 160), depth=1.15, rot0=25)]),
        dict(t0=B, t1=B + 0.80, pose="piensa", cam=[(B, 1.12, 560, 800), (B + 0.8, 1.2, 560, 800)], els=[
            El(a2[0], hx, hy + 5, B, rot0=40, dur=0.25), El(a2[1], hx, hy + 5, B + 0.22, rot0=40, dur=0.25)]),
        dict(t0=B + 0.80, t1=C, pose="piensa", cam=[(B + 0.8, 1.5, 560, 760), (B + 1.25, 1.0, 540, 950)], els=[
            El(word("una", 125), 175, 1300, B + 0.80, frm=L), El(word("pista:", 125), 290, 1410, B + 0.98, frm=L),
            El(BIG("MESSI", 410, gold=True, sy=1.3), 540, 455, B + 1.34, frm=(0, 260), s0=0.7, layer="back", depth=0.85,
               dur=0.28),
            El(word("quedó en", 104), 290, 1550, B + 1.86, frm=L, depth=1.15),
            El(badge("2º", 300, 250, 170), 800, 1400, B + 2.12, frm=(300, 300), rot0=-120, rot=-8, depth=1.25),
            El(word("lugar", 130), 800, 1600, B + 2.40, frm=Dn, depth=1.25)]),
        dict(t0=C, t1=C + 1.90, pose="saluda", fs=1.16, dy=85,   # más grande: el brazo sale de cuadro
              cam=[(C, 1.45, 560, 740), (C + 0.42, 1.0, 540, 930),
                                                    (C + 1.3, 1.0, 540, 940), (C + 1.6, 1.02, 540, 960)], els=[
            El(word("ganó", 150), 800, 1230, C, frm=R, t1=C + 1.15),
            El(BIG("CRISTIANO", 258, sy=1.85), 540, 465, C + 0.42, frm=(0, 300), s0=0.7, layer="back", depth=0.85,
               dur=0.28),
            El(word("el de", 125), 230, 1260, C + 0.96, frm=L, depth=1.15),
            El(BIG("2008", 380, gold=True, sy=1.0), 540, 1500, C + 1.26, frm=(0, 420), s0=1.3, depth=1.2)]),
        dict(t0=C + 1.90, t1=total, pose="sorpresa", blur=1, cam=[(C + 1.9, 1.0, 540, 960), (C + 2.6, 1.0, 540, 960),
                                                                 (total, 1.05, 540, 960)], els=[
            El(word("y fue", 150), 330, 640, C + 1.92, frm=L, t1=C + 2.72),
            El(word("con", 180), 640, 800, C + 2.26, frm=R, t1=C + 2.72),
            El(word("esta", 270), 540, 1010, C + 2.46, frm=Dn, t1=C + 2.72),
            El(jp, 540, 980, C + 2.64, frm=(0, 900), s0=0.4, rot0=-50, rot=-3, spin=2.2, depth=1.2, dur=0.34, float_=8),
            El(a5[0], 540, 1020, C + 3.15, rot0=-60, dur=0.4), El(a5[1], 540, 1020, C + 3.45, rot0=-60, dur=0.4),
            El(badge("$800 · ENVÍO GRATIS", 640, 120, 66), 540, 1545, C + 3.75, frm=Dn)]),
    ]
    cues = [(s["t0"] - 0.12, "whoosh") for s in shots[1:]] + \
           [(x, "pop") for x in (0.2, 1.0, 1.96, B + 0.22, B + 2.12, C + 1.26, C + 3.75)] + \
           [(x, "hit") for x in (1.72, B + 1.36, C + 0.44, C + 2.72)]
    return shots, list(zip((A, B, C), wavs)), cues, total, env


if __name__ == "__main__":
    fn = {"prueba": prueba}[sys.argv[1]]
    if "--hoja" in sys.argv:
        sh, _, _, _, env = fn()
        ts = [float(x) for x in sys.argv[-1].split(",")]
        ims = [cv2.resize(render(sh, t, int(t * FPS), env), (300, 533), interpolation=cv2.INTER_AREA) for t in ts]
        rows = [np.hstack(ims[i:i + 7] + [np.zeros_like(ims[0])] * (7 - len(ims[i:i + 7]))) for i in range(0, len(ims), 7)]
        Image.fromarray(np.vstack(rows)).save("/tmp/claude-0/s/663685939626/scratchpad/ref_hyper/hoja.jpg")
    else:
        os.makedirs(HERE + "out/kinetic", exist_ok=True)
        make(fn, HERE + "out/kinetic/prueba-estilo.mp4")
