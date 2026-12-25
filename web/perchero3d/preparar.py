"""Prepara jerseys.js para el perchero 3D: recortes de frente y espalda (fotos de la tienda) y su relieve.
Uso: python3 preparar.py <carpeta con p1.json (products.json de la tienda) e im/N_0.png, im/N_1.png>
"""
import base64, io, json, sys
import cv2
import numpy as np
from PIL import Image

D = sys.argv[1] + "/"
SRC = "../../ads/src/"
L = [  # n, recorte de frente ya hecho, handle, nombre, detalle
    (0, "barca_away", "barcelona-away-edition-man-player-jersey-26-27", "Barcelona visitante", "Temporada 26/27"),
    (3, "arg06", "argentina-2006-home-retro-jersey-messi", "Argentina 2006", "Retro, Messi 19"),
    (4, "kaka", "ac-milan-06-07-home-retro-jersey-kaka", "AC Milan 06/07", "Retro, Kaká 22"),
    (1, "cl_rm_away26", "real-madrid-away-mens-jersey-26-27", "Real Madrid visitante", "Temporada 26/27"),
    (9, "america110", "club-america-home-110th-anniversary-mens-jersey", "América 110 años", "Edición de aniversario"),
    (5, "zidane98", "france-1998-home-retro-jersey-zidane", "Francia 1998", "Retro, Zidane 10"),
    (10, "cl_rm_third26", "real-madrid-third-mens-fan-jersey-26-27", "Real Madrid tercera", "Temporada 26/27"),
    (2, "mex_gold", "mexico-third-gold-edition-mens-jersey-2025", "México dorada", "Edición 2025"),
    (6, "napoli100", "napoli-home-mens-jersey-26-27", "Napoli local", "Temporada 26/27"),
    (8, "chivas_away26", "chivas-guadalajara-away-mens-jersey-26-27", "Chivas visitante", "Temporada 26/27"),
]
G, ALTO = 40, 620


def quita_blanco(f, tol):
    im = np.array(Image.open(f).convert("RGB"))
    im = cv2.copyMakeBorder(im, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    h, w = im.shape[:2]
    m = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(im.copy(), m, (0, 0), 0, (tol,) * 3, (tol,) * 3, 8 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8))
    a = 255 - m[1:-1, 1:-1]
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    a = np.where(lab == 1 + st[1:, 4].argmax(), 255, 0).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8), iterations=2 if tol < 10 else 3), (0, 0), 1)
    return np.dstack([im, a])


def lado(im):
    y, x = np.where(im[..., 3] > 60)
    im = im[y.min():y.max() + 1, x.min():x.max() + 1]
    w = round(im.shape[1] * ALTO / im.shape[0])
    im = np.pad(np.array(Image.fromarray(im).resize((w, ALTO), Image.LANCZOS)), ((4, 4), (4, 4), (0, 0)))
    a = (im[..., 3] > 128).astype(np.uint8)
    # color de la orilla hacia afuera, para que no salga un borde blanco
    fuera = cv2.dilate(1 - a, np.ones((5, 5), np.uint8))
    rgb = im[..., :3].copy()
    base = rgb.astype(np.float32) * (1 - fuera)[..., None]
    p = cv2.blur(base, (15, 15)) / np.maximum(cv2.blur((1 - fuera).astype(np.float32), (15, 15)), 1e-3)[..., None]
    rgb = np.where(fuera[..., None] > 0, p, rgb).clip(0, 255).astype(np.uint8)
    b = io.BytesIO()
    Image.fromarray(np.dstack([rgb, im[..., 3]])).save(b, "WEBP", quality=84, exact=True)
    d = np.maximum(0, cv2.distanceTransform(a, cv2.DIST_L2, 5) - 16) / (ALTO * .25)
    z = np.sqrt(np.clip(1 - (1 - np.clip(d, 0, 1)) ** 2, 0, 1)).astype(np.float32)
    z = cv2.resize(cv2.GaussianBlur(z, (0, 0), 6), (G, G), interpolation=cv2.INTER_AREA)
    return dict(r=round(im.shape[1] / im.shape[0], 4), img="data:image/webp;base64," + base64.b64encode(b.getvalue()).decode(),
                z=base64.b64encode((z * 255).astype(np.uint8).tobytes()).decode()), im


P = {p["handle"]: p for p in json.load(open(D + "p1.json"))["products"]}
out, hoja = [], []
for n, src, h, nom, det in L:
    assert any(v["available"] for v in P[h]["variants"])
    f, a = lado(np.array(Image.open(SRC + src + ".png").convert("RGBA")))
    e, b = lado(quita_blanco(D + f"im/{n}_1.png", 5 if n in (3, 8) else 26))
    out.append(dict(nombre=nom, detalle=det, url="https://footballfrenzyshop.store/products/" + h, frente=f, espalda=e))
    hoja.append((a, b))
    print(h, [o["name"] + ":" + "/".join(o["values"]) for o in P[h]["options"]])
open("jerseys.js", "w").write("window.JERSEYS=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace('},{"nombre', '},\n{"nombre') + ";\n")
S = Image.new("RGB", (10 * 200, 2 * 200), (120, 20, 20))
for i, par in enumerate(hoja):
    for j, x in enumerate(par):
        t = Image.fromarray(x)
        t.thumbnail((195, 195))
        S.paste(t, (i * 200, j * 200), t)
S.save(D + "rec.jpg", quality=90)
