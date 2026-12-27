"""Recortes limpios de las espaldas de Cristiano (fotos de la tienda) para cr9.py. Uso: python3 cr9_recortes.py <carpeta con las fotos>
La foto b1_2 (Madrid 09/10) trae una mancha azul entre la manga y el torso: es un hueco, aquí queda transparente.
"""
import sys
import cv2
import numpy as np

FOTOS = {"b1_2": [], "b2_2": [(304, 652), (709, 666)], "ffs-p4-02": [(376, 700), (912, 700)], "y-q3-03": []}


def recorta(f, semillas):
    im = cv2.imread(f)
    h, w = im.shape[:2]
    azul = (im[..., 0] > 200) & (im[..., 2] < 150) & (im[..., 0].astype(int) - im[..., 2] > 90)
    m = np.zeros((h + 2, w + 2), np.uint8)
    ini = [(x, y) for x in range(0, w, 6) for y in (0, h - 1)]
    for x, y in ini + semillas:
        if im[y, x].min() > 240 and not m[y + 1, x + 1]:
            cv2.floodFill(im.copy(), m, (x, y), 0, (6,) * 3, (6,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE)
    a = 255 - m[1:-1, 1:-1]
    a[azul] = 0
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    _, l, st, _ = cv2.connectedComponentsWithStats(a)
    a = np.where(l == 1 + st[1:, 4].argmax(), 255, 0).astype(np.uint8)
    # tapa huecos chicos (brillos blancos dentro de la tela) y deja los grandes
    n, l, st, _ = cv2.connectedComponentsWithStats(255 - a)
    for i in range(1, n):
        if st[i, 4] < 250:
            a[l == i] = 255
    a = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    a = ((cv2.GaussianBlur(a, (0, 0), 4) > 127) * 255).astype(np.uint8)      # orilla pareja
    a = cv2.erode(a, np.ones((3, 3), np.uint8))
    return np.dstack([im, cv2.GaussianBlur(a, (0, 0), 1)])


if __name__ == "__main__":
    for n, s in FOTOS.items():
        r = recorta(f"{sys.argv[1]}/{n}.jpg", s)
        x, y, w, h = cv2.boundingRect(r[..., 3])
        cv2.imwrite(f"{sys.argv[1]}/c_{n}.png", r[y:y + h, x:x + w])
