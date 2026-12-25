"""Estilo "póster en movimiento" (25 dic 2026): carteles crema, negro y rojo, recorte sobre un círculo, texto fino + negrita que
entra palabra por palabra con la voz, y cambios con barrido o con un círculo que crece. La técnica viene de un reel que mandó el
dueño; el video, la música y los personajes son propios.

Toque de la marca: la jersey entra en blanco y negro y se pinta de color cuando se dice la palabra clave.
Un póster = dict(t0, bg, txt=[(línea, [(palabra, t)], tamaño, negrita)], ...). Ver poster3x2.py.
"""
import multiprocessing
import os
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import kinetic as K

W, H, FPS, HERE = K.W, K.H, K.FPS, K.HERE
CREMA, NEGRO, ROJO = (238, 222, 188), (20, 18, 18), (226, 26, 22)
TINTA = {"crema": (34, 28, 26), "negro": (248, 236, 210), "rojo": (252, 242, 222)}
DISCO = {"crema": ROJO, "negro": ROJO, "rojo": NEGRO}
_c = {}


def fuente(size, peso):
    f = ImageFont.truetype(HERE + "fonts/InterTight.ttf", size)
    f.set_variation_by_axes([peso])
    return f


def cache(fn):
    def g(*a):
        k = (fn.__name__, *a)
        if k not in _c:
            _c[k] = fn(*a)
        return _c[k]
    return g


@cache
def papel(bg):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx - 540) / 900, (yy - 900) / 1250)[..., None]
    base = np.array({"crema": CREMA, "negro": NEGRO, "rojo": ROJO}[bg], np.float32)
    if bg == "negro":
        c = base + np.array((74, 46, 30)) * np.clip(1 - d * 1.5, 0, 1) ** 1.3
    else:
        c = base * (1.04 - .16 * np.clip(d, 0, 1.2) ** 2)
    rng = np.random.default_rng(3)
    return (c + cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), .8)[..., None] * 5).astype(np.float32)


@cache
def palabra(txt, size, peso, color):
    f = fuente(size, peso)
    im = Image.new("L", (int(f.getlength(txt) + size), int(size * 1.6)), 0)
    d, x = ImageDraw.Draw(im), size * .3
    for ch in txt:
        d.text((x, size * 1.15), ch, font=f, fill=255, anchor="ls")
        x += f.getlength(ch) - size * .035
    a = np.array(im)
    return np.dstack([np.full((*a.shape, 3), color, np.uint8), a]), x - size * .3


@cache
def disco(r, color):
    n = 2 * r + 8
    m = np.zeros((n, n), np.uint8)
    cv2.circle(m, (n // 2, n // 2), r, 255, -1, cv2.LINE_AA)
    return np.dstack([np.full((n, n, 3), color, np.uint8), m])


@cache
def recorte(n, w):
    """(color, blanco y negro cálido, sombra) del recorte de la tienda src/<n>.png."""
    im = Image.open(HERE + f"src/{n}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox())
    a = np.pad(np.array(im.resize((w, im.height * w // im.width), Image.LANCZOS)), ((60, 60), (60, 60), (0, 0)))
    g = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    g = np.clip((g - .5) * 1.12 + .54, 0, 1)[..., None]
    bn = np.dstack([(np.array((24, 20, 18)) * (1 - g) + np.array((246, 236, 214)) * g).astype(np.uint8), a[..., 3]])
    s = np.zeros_like(a)
    s[..., 3] = cv2.GaussianBlur(a[..., 3], (0, 0), 20) * .55
    return a, bn, s


def pinta(n, w, u):
    """Mezcla: el color sube desde abajo conforme u va de 0 a 1."""
    a, bn, s = recorte(n, w)
    if u <= 0 or u >= 1:
        return (bn if u <= 0 else a), s
    h = a.shape[0]
    y = np.arange(h)[:, None, None] - np.arange(a.shape[1])[None, :, None] * .18
    k = np.clip((y - (1.1 - 1.3 * u) * h) / 70, 0, 1)
    o = a.copy()
    o[..., :3] = a[..., :3] * k + bn[..., :3] * (1 - k)
    return o, s


def lin(c, p, color, g=3):
    cv2.polylines(c, [np.int32(np.array(p) * 8)], False, color, g, cv2.LINE_AA, 3)


def dibuja(p, t, k, env):
    """Un póster completo en el segundo t."""
    lt = t - p["t0"]
    bg = p["bg"]
    ink = TINTA[bg]
    c = papel(bg).copy()
    z = 1 + .010 * lt                                   # acercamiento muy lento
    e = lambda d, dur=.5: K.ease((lt - d) / dur)
    b = lambda d, dur=.6: K.back((lt - d) / dur, 1.1) if lt > d else 0
    X = lambda x: 540 + (x - 540) * z
    Y = lambda y: 960 + (y - 960) * z

    def cosa(n, x, y, w, rot, d, tc, frm=(0, 700)):
        u = b(d)
        if lt <= d:
            return
        v = 1 - K.ease((lt - d) / .6)
        spr, s = pinta(n, w, (t - tc) / .55)
        yy = Y(y) + frm[1] * (1 - u) + 7 * np.sin(t * 1.5 + x)
        xx = X(x) + frm[0] * (1 - u)
        r = rot + 1.3 * np.sin(t * 1.1 + x) + 10 * v
        al = min(1, (lt - d) * 6)
        K.blit(c, s, xx + 16, yy + 26, z, r, al)
        K.blit(c, spr, xx, yy, z, r, al, (frm[0] * v * .12, frm[1] * v * .12))

    # adornos finos
    if p.get("gigante"):
        txt, size, y, tg = p["gigante"]
        if t > tg:
            u = K.back((t - tg) / .5, 1.1)
            spr, an = palabra(txt, size, 900, p.get("cgig", ink))
            K.blit(c, spr, X(540) - size * .3 - an / 2 + spr.shape[1] / 2, Y(y) + 260 * (1 - u), z, 0, min(1, (t - tg) * 6), (0, 60 * (1 - min(1, u))))
    if p.get("disco"):
        x, y, r = p["disco"]
        K.blit(c, disco(r, p.get("cdisco", DISCO[bg])), X(x), Y(y), z * max(.01, b(.02)), 0, 1)
    q = e(.25)
    ox = 60 * (1 - q)
    if q > 0 and not p.get("limpio"):
        o = c.copy()
        dc = NEGRO if bg == "rojo" else ROJO
        cv2.circle(o, (int(X(120) - ox), int(Y(745))), 21, dc, -1, cv2.LINE_AA)
        for s_ in (1, -1):
            lin(o, [(X(950) + ox - 20, Y(745) - 20 * s_), (X(950) + ox + 20, Y(745) + 20 * s_)], dc)
        lin(o, [(X(70), Y(300)), (X(70), Y(300) + 380 * q)], ink, 1)
        c[:] = c * (1 - q) + o * q
    for a in p.get("cosas", []):
        cosa(*a)
    if p.get("pose"):
        d = p.get("dpose", .1)
        if lt > d:
            v = 1 - K.ease((lt - d) / .6)
            o = float(env[k]) if k < len(env) else 0
            x, y, s = p["frenzy"]
            f = K.frenzy_sprite(p["pose"], o, k)
            K.blit(c, f, X(x), Y(y) + 800 * (1 - b(d)) + 6 * np.sin(t * 5.2) * (.3 + o), z * s, 0, min(1, (lt - d) * 6), (0, 70 * v))
    # etiqueta
    if q > 0:
        s1, an = palabra("FOOTBALL FRENZY SHOP", 30, 700, ink)
        K.blit(c, s1, X(540) - an / 2 + s1.shape[1] / 2 - 9, Y(p.get("yet", 262)) - 30 * (1 - q), 1, 0, q)
    # texto: cada palabra aparece al decirse, del gris al tono pleno, con barrido corto
    for y, pal, size, peso, *col in p["txt"]:
        col = col[0] if col else ink
        sp = size * .24
        sprs = [(palabra(w, size, peso, col), tw) for w, tw in pal]
        x = 540 - (sum(s[1] for s, _ in sprs) + sp * (len(sprs) - 1)) / 2
        for (spr, an), tw in sprs:
            if t > tw - .06:
                u = K.ease((t - tw + .06) / .3)
                K.blit(c, spr, X(x - size * .3 + spr.shape[1] / 2 + 34 * (1 - u)), Y(y), z, 0, u, (26 * (1 - u), 0))
            x += an + sp
    return c


def barrido(c, dx, dy):
    n = int(max(abs(dx), abs(dy)))
    if n < 4:
        return c
    q = cv2.resize(c, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    q = cv2.blur(q, (max(1, int(abs(dx) / 2)), max(1, int(abs(dy) / 2))), borderType=cv2.BORDER_REPLICATE)
    return cv2.resize(q, (W, H))


DUR = .5            # duración del cambio; suave, como pidió el dueño


def cuadro(ps, t, k, env):
    i = max(j for j, p in enumerate(ps) if j == 0 or p["t0"] <= t)
    p = ps[i]
    u = (t - p["t0"]) / DUR
    b = dibuja(p, t, k, env)
    if i == 0 or u >= 1:
        return np.clip(b, 0, 255).astype(np.uint8)
    a = dibuja(ps[i - 1], t, k, env)
    s = u * u * (3 - 2 * u)
    if p.get("cambio") == "circulo":                    # el disco crece hasta volverse el fondo nuevo
        x, y, r = ps[i - 1]["disco"]
        m = np.zeros((H, W), np.float32)
        cv2.circle(m, (x, y), int(r + (1500 - r) * s), 1, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 3 + 14 * s)[..., None]
        c = a * (1 - m) + b * m
    else:
        dx, dy = p.get("cambio", (-1, 0))
        v = 6 * u * (1 - u) / 1.5
        ox, oy = int(dx * W * s), int(dy * H * s)
        c = np.empty_like(a)
        yy, xx = np.arange(H), np.arange(W)
        w = np.concatenate([a, b], 1) if dx < 0 else np.concatenate([b, a], 1) if dx else \
            np.concatenate([a, b], 0) if dy < 0 else np.concatenate([b, a], 0)
        x0 = -ox if dx < 0 else W - ox if dx else 0
        y0 = -oy if dy < 0 else H - oy if dy else 0
        c = barrido(w[y0:y0 + H, x0:x0 + W], 110 * v * dx, 170 * v * dy)
    return np.clip(c, 0, 255).astype(np.uint8)


_g = {}


def _ini(mod):
    cv2.setNumThreads(1)
    _g["d"] = __import__(mod).escenas()


def _uno(k):
    ps, _, _, _, env = _g["d"]
    return cv2.imencode(".jpg", cuadro(ps, k / FPS, k, env)[..., ::-1], [1, 96])[1].tobytes()


def hoja(mod, ts, out, cols=6):
    _ini(mod)
    ps, _, _, _, env = _g["d"]
    ims = [cv2.resize(cuadro(ps, t, int(t * FPS), env), (330, 587), interpolation=cv2.INTER_AREA) for t in ts]
    ims += [np.zeros_like(ims[0])] * (-len(ims) % cols)
    Image.fromarray(np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)])).save(out, quality=92)


def video(mod, out):
    """Solo imagen con la voz; la música la pone musicar.py."""
    _, lines, cues, total, _ = __import__(mod).escenas()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    wav = out[:-4] + ".wav"
    K.mix(lines, cues, total, wav)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with multiprocessing.get_context("spawn").Pool(os.cpu_count(), _ini, (mod,)) as pool:
        for b in pool.imap(_uno, range(int(total * FPS)), 4):
            p.stdin.write(b)
    p.stdin.close()
    assert p.wait() == 0
    os.remove(wav)
    print("ok", out, total)
