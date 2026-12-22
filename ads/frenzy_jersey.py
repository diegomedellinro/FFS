"""Le pone a Frenzy una jersey de la tienda, montando la foto del producto sobre la pose (gratis, sin IA).

Coordenadas en la imagen de la pose (941x1672). La foto se deforma por piezas (cuerpo, manga, manga, cuello), se le
suma volumen 3D (sombras en los costados, bajo la barbilla y luz al centro) y la tela acanalada del render original.
"""
import os
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import RBFInterpolator

D = os.path.dirname(os.path.abspath(__file__)) + "/src/frenzy/"
OY = 760
SHIRT = [(405, 45), (372, 50), (270, 70), (205, 84), (160, 115), (134, 152), (126, 195), (142, 235), (152, 270), (148, 308),
         (116, 345), (160, 340), (230, 311), (236, 370), (242, 450), (245, 520), (242, 590), (231, 660), (216, 740), (203, 810),
         (300, 835), (470, 841), (650, 837), (750, 811), (741, 740), (727, 650), (719, 570), (716, 470), (718, 390),
         (735, 396), (800, 383), (879, 357), (868, 250), (840, 170), (790, 112), (740, 84), (700, 74), (612, 50),
         (590, 45)]


def tps(photo, src, dst, h, w):
    f = RBFInterpolator(np.array(dst, float), np.array(src, float), kernel="thin_plate_spline", smoothing=1)
    s = 4
    yy, xx = np.mgrid[0:h:s, 0:w:s]
    m = f(np.c_[xx.ravel(), yy.ravel()].astype(float)).reshape(*xx.shape, 2).astype(np.float32)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.remap(photo, m[..., 0], m[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def poly(pts, h, w, soft=1.2):
    m = np.zeros((h * 2, w * 2), np.uint8)
    cv2.fillPoly(m, [np.int32(np.array(pts) * 2)], 255)
    return cv2.GaussianBlur(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA), (0, 0), soft).astype(np.float32) / 255


def sin_fondo(photo):
    """Cambia el fondo blanco por la tela mas cercana, para que no salga una orilla blanca."""
    white = (photo.min(2) > 235).astype(np.uint8)
    _, lab = cv2.connectedComponents(white, connectivity=4)
    edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    bg = np.isin(lab, edge[edge > 0]) & (white > 0)
    bg = cv2.dilate(bg.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    idx = distance_transform_edt(bg, return_distances=False, return_indices=True)
    fill = cv2.GaussianBlur(photo[idx[0], idx[1]], (0, 0), 5)
    return np.where(bg[..., None], fill, photo).astype(np.float32)


def saluda(photo):
    photo = sin_fondo(photo)
    im = np.array(Image.open(D + "saluda.png").convert("RGB")).astype(np.float32)
    t = im[OY:]
    h, w = t.shape[:2]
    # piel bajo el cuello viejo: se rellena para que el cuello en V deje ver el pecho
    neck = poly([(400, 30), (412, 80), (497, 172), (585, 80), (598, 30)], h, w)
    skin = np.array(im[OY + 60, 497])
    g = np.clip((np.arange(h) - 30) / 150, 0, 1)[:, None, None]
    out = t * (1 - neck[..., None]) + (skin * (1.0 - 0.16 * g)) * neck[..., None]
    keep = poly([(405, 0), (405, 62), (440, 92), (500, 106), (560, 92), (592, 62), (592, 0)], h, w, 5)[..., None]
    out = out * (1 - keep) + t * keep
    body = tps(photo, [(270, 128), (775, 128), (212, 370), (838, 370), (207, 660), (843, 660), (202, 958), (846, 958),
                       (527, 243), (527, 660), (527, 940), (400, 316), (663, 268), (663, 366), (627, 316), (699, 316), (352, 462), (692, 462), (527, 410), (527, 516)],
               [(272, 72), (712, 78), (232, 315), (716, 345), (252, 580), (712, 580), (208, 806), (746, 806),
                (497, 156), (485, 570), (478, 828), (386, 212), (616, 172), (616, 254), (586, 212), (646, 212), (345, 372), (624, 372), (489, 330), (488, 416)], h, w)
    sl = tps(photo, [(270, 128), (28, 240), (128, 412), (212, 370), (150, 183), (78, 326)],
             [(275, 72), (122, 178), (112, 350), (240, 315), (185, 92), (136, 262)], h, w)
    sr = tps(photo, [(775, 128), (1018, 245), (910, 418), (838, 370), (897, 183), (962, 332)],
             [(706, 76), (884, 340), (735, 402), (716, 345), (820, 140), (808, 384)], h, w)
    wl = poly([(278, 60), (60, 60), (60, 370), (232, 318), (250, 220), (262, 130)], h, w, 2.5)[..., None]
    wr = poly([(704, 60), (930, 60), (930, 420), (717, 400), (714, 300), (716, 180)], h, w, 2.5)[..., None]
    cloth = body * (1 - wl) * (1 - wr) + sl * wl + sr * wr
    # abertura del cuello en V + solapas
    mask = poly(SHIRT, h, w)
    vee = poly([(411, 20), (415, 62), (430, 92), (497, 151), (566, 92), (580, 62), (585, 20)], h, w)
    mask = np.maximum(mask, poly([(380, 40), (350, 60), (395, 122), (420, 118), (497, 172), (574, 118), (604, 122),
                                  (640, 60), (612, 40)], h, w)) * (1 - vee)
    # cuello: pieza aparte
    cl = tps(photo, [(425, 50), (383, 92), (400, 176), (445, 160), (527, 243), (440, 100), (520, 215)],
             [(398, 34), (362, 56), (392, 122), (428, 112), (497, 166), (413, 62), (494, 150)], h, w)
    cr = tps(photo, [(625, 50), (665, 92), (648, 178), (595, 160), (527, 243), (612, 100), (534, 215)],
             [(596, 34), (632, 56), (604, 122), (568, 112), (497, 166), (582, 62), (500, 150)], h, w)
    pl = poly([(400, 30), (360, 57), (393, 124), (427, 113), (497, 170), (497, 148), (430, 92), (413, 62)], h, w)
    pr = poly([(596, 30), (634, 57), (603, 124), (569, 113), (497, 170), (497, 148), (566, 92), (582, 62)], h, w)
    shc = cv2.GaussianBlur(np.maximum(pl, pr), (0, 0), 7)
    cloth *= (1 - 0.55 * np.roll(shc, 6, 0))[..., None]
    cloth = cloth * (1 - pl[..., None]) + cl * 0.88 * pl[..., None]
    cloth = cloth * (1 - pr[..., None]) + cr * 0.88 * pr[..., None]
    # volumen
    hard = (poly(SHIRT, h, w) > 0.5).astype(np.uint8)
    tor = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = np.interp(yy[:, 0], [70, 580, 830], [492, 482, 477])[:, None]
    hwid = np.interp(yy[:, 0], [70, 330, 580, 830], [235, 243, 232, 270])[:, None]
    u = np.clip(np.abs(xx - cx + 25) / hwid, 0, 1.25)
    tor = 1.10 - 0.36 * u ** 3.2
    dist = cv2.distanceTransform(hard, cv2.DIST_L2, 5)
    rim = 0.62 + 0.38 * np.clip(dist / 42, 0, 1) ** 0.6
    sleeves = np.maximum(wl, wr)[..., 0]
    light = tor * (1 - sleeves) + 1.0 * sleeves
    light *= rim
    for a, b in (((258, 110), (236, 318)), ((712, 110), (716, 350))):      # costuras de las mangas
        ln = np.zeros((h, w), np.float32)
        cv2.line(ln, a, b, 1.0, 10)
        light *= 1 - 0.42 * cv2.GaussianBlur(ln, (0, 0), 6)
    light *= 1 - 0.30 * np.exp(-((yy - 30) / 60) ** 2) * (np.abs(xx - 497) < 260)
    gray = cv2.cvtColor(t.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    rib = gray - cv2.GaussianBlur(gray, (0, 0), 4)
    logos = poly([(300, 150), (700, 150), (700, 480), (300, 480)], h, w, 10) + poly([(660, 700), (740, 700), (740, 780), (660, 780)], h, w, 6)
    rib = np.clip(rib, -14, 14) * (1 - np.clip(logos, 0, 1)) * 0.9
    warm = np.array([1.0, 0.985, 0.97])
    cloth = np.clip(cloth * light[..., None] * warm + rib[..., None], 0, 255)
    res = im.copy()
    res[OY:] = out * (1 - mask[..., None]) + cloth * mask[..., None]
    return np.clip(res, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    import sys
    ph = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)
    Image.fromarray(saluda(ph)).save(sys.argv[2])
