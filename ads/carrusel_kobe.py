"""Carrusel sencillo de la Barcelona visitante 26/27 x Kobe (26 dic 2026): frente, espalda, escudo y frase del cuello.

Formato tomado de un carrusel que mandó el dueño (jersey en ambiente oscuro, casi sin texto): solo el formato. Todas las fotos son de
la tienda ($KB/o/1..3.webp). Fondo negro con brillo rojo de la marca. Uso: python3 carrusel_kobe.py
"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
S = os.environ.get("KB", "/tmp/claude-0/s/663685939626/scratchpad/kb/") + "o/"
OUT = HERE + "out/carrusel_kobe/"
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def F(n, s):
    return ImageFont.truetype(HERE + "fonts/" + n, s)


def mancha(x, y, rx, ry):
    return np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2))[..., None]


def fondo(luces):
    c = np.full((H, W, 3), (9, 5, 7), np.float32)
    for x, y, rx, ry, k in luces:
        c += mancha(x, y, rx, ry) * np.array((165, 8, 24), np.float32) * k
    return c


def recorte(n):
    """Quita el fondo blanco conectado a la orilla; el borde se suaviza y se le saca el blanco."""
    im = cv2.imread(S + n)[..., ::-1].copy()
    m = np.zeros((im.shape[0] + 2, im.shape[1] + 2), np.uint8)
    for x in range(0, im.shape[1], 8):
        for y in (0, im.shape[0] - 1):
            if im[y, x].min() > 235 and not m[y + 1, x + 1]:
                cv2.floodFill(im.copy(), m, (x, y), 0, (14,) * 3, (14,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE)
    a = 255 - m[1:-1, 1:-1]
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = cv2.erode(a, np.ones((3, 3), np.uint8), iterations=2)
    dentro = cv2.erode(a, np.ones((3, 3), np.uint8), iterations=2)
    im = cv2.inpaint(im, ((dentro == 0) & (cv2.dilate(a, np.ones((9, 9), np.uint8)) > 0)).astype(np.uint8), 4, cv2.INPAINT_TELEA)
    return np.dstack([im, cv2.GaussianBlur(a, (0, 0), 1.0)])


def coloca(spr, s, x, y, rot=0):
    """Sprite centrado en (x, y) con escala s. Devuelve color y alfa del tamaño de la lámina."""
    h, w = spr.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s)
    m[:, 2] += (x - w / 2, y - h / 2)
    o = cv2.warpAffine(spr.astype(np.float32), m, (W, H), flags=cv2.INTER_LANCZOS4, borderValue=0)
    return np.clip(o[..., :3], 0, 255), np.clip(o[..., 3:4] / 255, 0, 1)


def nitido(c, k=.7, r=2.2):
    return np.clip(c + k * (c - cv2.GaussianBlur(c, (0, 0), r)), 0, 255)


def luz(c, x, y, rx, ry, base=.50, k=.75):
    """Oscurece y deja una luz suave, como foto de estudio."""
    c = 255 * (c / 255) ** 1.12
    return c * (base + k * mancha(x, y, rx, ry))


def contraluz(a, lado=1):
    """Filo rojo donde pega la luz del fondo."""
    al = a[..., 0]
    b = np.clip(al - cv2.warpAffine(al, np.float32([[1, 0, -5 * lado], [0, 1, 3]]), (W, H), borderMode=cv2.BORDER_REPLICATE), 0, 1)
    return cv2.GaussianBlur(b, (0, 0), 2)[..., None] * a * np.array((235, 30, 44), np.float32) * .28


def lamina(bg, spr, s, x, y, rot, l, lado=1):
    c, a = coloca(spr, s, x, y, rot)
    c = luz(nitido(c), *l) + contraluz(a, lado)
    som = cv2.GaussianBlur(a[..., 0], (0, 0), 38)[..., None]
    return bg * (1 - .55 * som) * (1 - a) + c * a


def firma(c, n, portada=False):
    rng = np.random.default_rng(n)
    c = c + cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7)[..., None] * 4.5   # grano fino
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).convert("RGBA")
    lg = Image.open(HERE + "src/logo_ff.png").convert("RGBA")
    q = np.array(lg).astype(np.float32)      # el logo trae cuadro negro: se quita lo oscuro
    q[..., 3] = np.clip((q[..., :3].max(2) - 40) / 70, 0, 1) * 255
    lg = Image.fromarray(q.astype(np.uint8))
    lg = lg.crop(lg.getchannel("A").getbbox())
    h = 92 if portada else 70
    lg = lg.resize((lg.width * h // lg.height, h), Image.LANCZOS)
    im.alpha_composite(lg, (56, 52))
    d = ImageDraw.Draw(im)
    if portada:
        d.text((W - 56, H - 56), "BARCELONA VISITANTE 26/27", font=F("Anton.ttf", 44), fill="white", anchor="rs")
        d.text((56, H - 58), "footballfrenzyshop.store", font=F("MontB.ttf", 24), fill=(225, 225, 230), anchor="ls")
    im.convert("RGB").save(OUT + f"kobe-{n}.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fr, es, cu = (recorte(f"{i}.webp") for i in (1, 2, 3))
    firma(lamina(fondo([(60, 900, 330, 520, .95), (1060, 560, 300, 480, .75), (540, 200, 700, 300, .22)]), fr, 1.04, 540, 660, 3,
                 (500, 520, 560, 660, .50, .52)), 1, True)
    firma(lamina(fondo([(20, 860, 420, 640, 1.0), (1060, 300, 300, 420, .5)]), es, 1.36, 590, 800, -6,
                 (520, 520, 560, 640, .50, .85), -1), 2)
    # escudo: acercamiento a la foto de frente
    c, a = coloca(np.dstack([cv2.imread(S + "1.webp")[..., ::-1], np.full((1024, 1024), 255, np.uint8)]), 4.5, 540 - (621 - 512) * 4.5, 660 - (376 - 512) * 4.5, 0)
    c = luz(nitido(c, 1.1, 3.5), 540, 640, 480, 580, .34, .92)
    firma(c * (1 - .9 * mancha(130, 0, 330, 230)), 3)
    # frase del cuello
    firma(lamina(fondo([(540, 60, 900, 330, .95)]), cu, 2.45, 540 + 12 * 2.45, 850 - (605 - 512) * 2.45, 0, (540, 780, 580, 520, .45, .85))
          * (1 - .985 * np.clip((yy - 980) / 290, 0, 1)[..., None] ** .85), 4)     # el pie se va a negro
    ims = [Image.open(OUT + f"kobe-{i}.jpg").resize((540, 675)) for i in (1, 2, 3, 4)]
    s = Image.new("RGB", (4 * 550, 675), "white")
    for i, im in enumerate(ims):
        s.paste(im, (i * 550, 0))
    s.save(S + "../rev.jpg")
