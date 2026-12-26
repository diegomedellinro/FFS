"""Carrusel sencillo de la Barcelona visitante 26/27 con las fotos que mandó el dueño (26 dic 2026; dice que son suyas y que también
controla Ultra Football). Cambia los textos de esa marca por el logo y la página de FFS. Uso: python3 carrusel_kobe_fotos.py <carpeta>
"""
import glob
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from carrusel_kobe import HERE, F

W, H = 1080, 1350
OUT = HERE + "out/carrusel_kobe/"
PRE = ("a8044edf", "0a2ccc97", "492a5c02", "81cf49b1")


def limpia(im, zonas):
    """Rellena cada zona de fondo liso con el degradado de alrededor (membrana suave) y grano parecido."""
    for x0, y0, x1, y1 in zonas:
        m = np.zeros(im.shape[:2], np.uint8)
        m[y0:y1, x0:x1] = 255
        g = im[y0:y1, x0:x1].astype(np.float32)
        h, w = g.shape[:2]
        # resuelve Laplace desde los bordes reales de la zona; en la orilla de la foto se repite el vecino
        p = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)[y0:y1, x0:x1].astype(np.float32)
        Y0, Y1, X0, X1 = max(y0 - 1, 0), min(y1 + 1, im.shape[0]), max(x0 - 1, 0), min(x1 + 1, im.shape[1])
        s = cv2.GaussianBlur(im, (0, 0), 1.5)[Y0:Y1, X0:X1].astype(np.float32)
        a, b = y0 - Y0, x0 - X0
        s[a:a + h, b:b + w] = p
        for _ in range(6000):
            q = np.pad(s, ((1, 1), (1, 1), (0, 0)), "edge")
            v = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4
            s[a:a + h, b:b + w] = v[a:a + h, b:b + w]
        r = np.random.default_rng(1).normal(0, 1.2, (h, w, 1))
        im[y0:y1, x0:x1] = np.clip(s[a:a + h, b:b + w] + r, 0, 255).astype(np.uint8)
    return im


def lamina(im, n):
    h, w = im.shape[:2]
    k = max(W / w, H / h)
    im = Image.fromarray(im).resize((round(w * k), round(h * k)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H)).convert("RGBA")
    q = np.array(Image.open(HERE + "src/logo_ff.png").convert("RGBA")).astype(np.float32)
    q[..., 3] = np.clip((q[..., :3].max(2) - 40) / 70, 0, 1) * 255
    lg = Image.fromarray(q.astype(np.uint8))
    lg = lg.crop(lg.getchannel("A").getbbox())
    t = 96 if n == 1 else 74
    im.alpha_composite(lg.resize((lg.width * t // lg.height, t), Image.LANCZOS), (52, 46))
    if n == 1:
        d = ImageDraw.Draw(im)
        d.text((W - 52, H - 44), "BARCELONA VISITANTE 26/27", font=F("Anton.ttf", 40), fill="white", anchor="rs")
        d.text((52, H - 46), "footballfrenzyshop.store", font=F("MontB.ttf", 24), fill="white", anchor="ls")
    im.convert("RGB").save(OUT + f"fotos-{n}.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    for n, p in enumerate(PRE, 1):
        im = np.array(Image.open(glob.glob(f"{sys.argv[1]}/{p}*")[0]).convert("RGB"))
        print(n, im.shape)
        if n == 1:
            im = limpia(im, [(48, 22, 362, 112), (10, 1396, 285, 1452), (676, 1402, 1168, 1450)])
        lamina(im, n)
