"""Utilería de Navidad para Frenzy, dibujada con código (gratis): gorro de Santa alineado a su cabeza y calcetines feos.
Uso: python3 navidad_props.py  -> src/frenzy/gorro.png y src/calcetines.png
"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
R = np.random.default_rng(3)


def curva(p, n=40):
    """Contorno cerrado suave (Catmull-Rom) por los puntos dados."""
    p = np.array(p, float)
    out = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.int32(out)


def volumen(m, col, radio, brillo=0.35, pelusa=0.0):
    """Le da cuerpo a una silueta: altura = distancia a la orilla, luz de arriba a la izquierda y filo morado a la
    derecha como en la tienda."""
    a = m.astype(np.float32) / 255
    d = np.minimum(cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) / radio, 1)
    h = cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) * radio, (0, 0), radio * 0.12 + 1)
    if pelusa:
        n = R.standard_normal(m.shape).astype(np.float32)
        h += pelusa * (cv2.GaussianBlur(n, (0, 0), 1.6) * 8 + cv2.GaussianBlur(n, (0, 0), 4) * 14)
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    nx, ny = -gx * nz, -gy * nz
    luz = np.clip(-0.42 * nx - 0.58 * ny + 0.70 * nz, 0, 1)
    c = np.array(col, np.float32) * ((0.62 + 0.42 * luz) if pelusa > 0.2 else (0.34 + 0.78 * luz))[..., None]
    c += 255 * brillo * (np.clip(-0.35 * nx - 0.5 * ny + 0.79 * nz, 0, 1) ** 22)[..., None]
    c += np.array([120, 60, 190]) * (np.clip(nx - 0.45, 0, 1) * 0.55)[..., None]
    return np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8)


def pega(base, spr, sombra=0.0, dy=10):
    a = spr[..., 3:4] / 255.0
    if sombra:
        s = cv2.GaussianBlur(np.roll(spr[..., 3], dy, 0), (0, 0), 11)[..., None] / 255 * sombra
        base[..., :3] = base[..., :3] * (1 - s)
    al = a + base[..., 3:4] / 255.0 * (1 - a)
    base[..., :3] = np.where(al > 0, (spr[..., :3] * a + base[..., :3] * (base[..., 3:4] / 255.0) * (1 - a)) / np.maximum(al, 1e-4), 0)
    base[..., 3:4] = al * 255
    return base


def gorro():
    H, W = 1672, 941
    f = lambda p: cv2.fillPoly(np.zeros((H, W), np.uint8), [curva(p)], 255, cv2.LINE_AA)
    c = np.zeros((H, W, 4), np.float32)
    rojo = (222, 22, 34)
    pega(c, volumen(f([(276, 430), (276, 330), (318, 236), (400, 172), (505, 146), (612, 168), (690, 238), (724, 330), (724, 430),
                       (500, 440)]), rojo, 130, 0.22))
    pega(c, volumen(f([(470, 150), (590, 142), (700, 190), (778, 275), (816, 385), (784, 402), (735, 330), (660, 268), (560, 226)]),
                    rojo, 48, 0.22), 0.5, 14)
    for (x0, y0, x1, y1) in ((560, 236, 655, 330), (520, 240, 560, 345), (610, 236, 700, 300)):     # arrugas de la tela
        ln = cv2.GaussianBlur(cv2.line(np.zeros((H, W), np.float32), (x0, y0), (x1, y1), 1.0, 7), (0, 0), 7)
        c[..., :3] *= (1 - 0.32 * ln)[..., None]
    p = np.zeros((H, W), np.uint8)
    for x in np.linspace(278, 722, 60):      # pelusa de la banda
        y = 408 + 24 * ((x - 500) / 222) ** 2
        cv2.circle(p, (int(x + R.normal(0, 3)), int(y + R.normal(0, 4))), int(42 + R.normal(0, 3)), 255, -1, cv2.LINE_AA)
    pega(c, volumen(p, (255, 250, 244), 44, 0.0, 0.8), 0.5, 12)
    b = np.zeros((H, W), np.uint8)
    for a in np.linspace(0, 2 * np.pi, 26):
        cv2.circle(b, (int(806 + 26 * np.cos(a) + R.normal(0, 2)), int(420 + 26 * np.sin(a) + R.normal(0, 2))), 27, 255, -1, cv2.LINE_AA)
    pega(c, volumen(b, (255, 251, 246), 50, 0.0, 0.8), 0.4)
    return c.astype(np.uint8)


def calcetin():
    H, W = 900, 760
    fo = curva([(200, 90), (430, 90), (438, 300), (446, 470), (520, 560), (640, 620), (668, 720), (600, 800), (440, 800), (290, 730),
                (208, 600), (196, 400)])
    m = cv2.fillPoly(np.zeros((H, W), np.uint8), [fo], 255, cv2.LINE_AA)
    im = Image.new("RGB", (W, H), (20, 118, 62))
    d = ImageDraw.Draw(im)
    for k, y in enumerate(range(150, 860, 92)):
        d.rectangle([0, y, W, y + 26], fill=(205, 28, 38))
        pts = [(x, y + 60 + (12 if i % 2 else -12)) for i, x in enumerate(range(0, W + 20, 20))]
        d.line(pts, fill=(245, 240, 230), width=9)
    d.ellipse([500, 590, 740, 860], fill=(205, 28, 38))
    d.ellipse([150, 560, 330, 760], fill=(205, 28, 38))
    s = volumen(m, (255, 255, 255), 95, 0.05, 0.12).astype(np.float32)
    s[..., :3] = s[..., :3] / 255 * np.array(im)
    c = np.zeros((H, W, 4), np.float32)
    pega(c, s)
    p = np.zeros((H, W), np.uint8)
    for x in np.linspace(190, 442, 26):
        cv2.circle(p, (int(x), int(92 + R.normal(0, 3))), 46, 255, -1, cv2.LINE_AA)
    pega(c, volumen(p, (255, 250, 244), 44, 0.0, 0.8), 0.4)
    return Image.fromarray(c.astype(np.uint8))


if __name__ == "__main__":
    Image.fromarray(gorro()).save(HERE + "src/frenzy/gorro.png", optimize=True)
    s = calcetin()
    par = Image.new("RGBA", (1050, 1000), (0, 0, 0, 0))
    for im, x, y in ((s.rotate(12, Image.BICUBIC, expand=True), 0, 0), (s.rotate(-6, Image.BICUBIC, expand=True), 230, 40)):
        par.alpha_composite(im.crop((0, 0, min(im.width, 1050 - x), min(im.height, 1000 - y))), (x, y))
    par.crop(par.getbbox()).save(HERE + "src/calcetines.png", optimize=True)
