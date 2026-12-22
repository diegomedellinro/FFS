"""Silueta (mate) de Frenzy en cada pose, para poner texto o jerseys DETRÁS de él. Guarda src/frenzy/mate_<pose>.png.

El contorno se trazó a mano (coordenadas a media escala, 470x836) y GrabCut afina solo la orilla.
Uso: [FRENZY_VERSION=napoli|madrid] python3 frenzy_mate.py [hoja_de_revision.jpg]
"""
import os
import sys
import cv2
import numpy as np

from frenzy import carpeta

D = carpeta()
CAP = [(140, 215), (143, 165), (165, 140), (210, 127), (247, 123), (290, 128), (335, 142), (352, 165), (356, 215)]
POLY = {
    "saluda": CAP + [(376, 242), (375, 290), (358, 325), (345, 332), (343, 385), (335, 393), (297, 395), (297, 403),
                     (350, 412), (395, 425), (425, 470), (440, 560), (438, 570), (446, 640), (455, 705), (457, 760),
                     (440, 795), (410, 812), (394, 805), (392, 770), (378, 745), (388, 700), (385, 640), (370, 578),
                     (357, 580), (356, 650), (369, 740), (372, 790), (366, 797), (373, 836), (102, 836), (106, 797),
                     (104, 785), (116, 700), (131, 600), (128, 535), (65, 550), (30, 557), (5, 540), (0, 500), (0, 430),
                     (15, 420), (8, 370), (20, 330), (45, 303), (110, 320), (122, 375), (95, 400), (82, 425), (75, 450),
                     (130, 412), (205, 402), (205, 394), (160, 390), (155, 345), (135, 330), (120, 290), (120, 245)],
    "sorpresa": CAP + [(378, 245), (376, 290), (360, 325), (344, 332), (343, 392), (300, 400), (300, 404), (350, 412),
                       (356, 420), (338, 395), (362, 385), (365, 345), (390, 322), (418, 365), (420, 440), (450, 490),
                       (458, 530), (440, 568), (410, 575), (375, 560), (355, 545), (350, 600), (352, 650), (365, 740),
                       (371, 790), (363, 797), (371, 836), (103, 836), (108, 797), (105, 790), (118, 700), (133, 620),
                       (137, 545), (110, 558), (75, 570), (40, 560), (25, 525), (35, 480), (75, 430), (80, 370),
                       (95, 325), (110, 320), (142, 338), (140, 390), (162, 395), (135, 425), (150, 412), (205, 402),
                       (205, 397), (160, 390), (155, 345), (135, 325), (120, 290), (122, 240)],
    "guino": CAP + [(378, 245), (376, 290), (360, 325), (344, 332), (343, 388), (300, 393), (300, 404), (350, 412),
                    (352, 402), (385, 388), (390, 350), (400, 342), (415, 352), (418, 400), (435, 460), (460, 520),
                    (452, 560), (420, 568), (388, 552), (355, 545), (350, 600), (352, 650), (366, 740), (372, 790),
                    (365, 797), (372, 836), (103, 836), (108, 797), (106, 780), (116, 700), (128, 640), (126, 580),
                    (116, 630), (98, 700), (106, 742), (85, 768), (77, 800), (62, 810), (35, 790), (25, 745), (38, 700),
                    (45, 620), (57, 545), (80, 470), (120, 420), (205, 402), (205, 394), (160, 390), (155, 345),
                    (135, 330), (120, 290), (122, 240)],
    "piensa": [(127, 235), (128, 185), (142, 155), (175, 134), (225, 122), (280, 130), (335, 155), (347, 215),
               (367, 240), (365, 288), (352, 310), (350, 372), (297, 388), (298, 403), (370, 420), (415, 460), (440, 558),
               (438, 568), (454, 690), (458, 750), (440, 798), (410, 812), (396, 802), (388, 745), (388, 700), (372, 578),
               (355, 580), (357, 680), (372, 790), (375, 836), (105, 836), (108, 790), (130, 680), (135, 578), (95, 577),
               (70, 535), (75, 480), (95, 430), (140, 412), (190, 408), (208, 396), (175, 396), (168, 360), (145, 352),
               (125, 320), (112, 270)]}


# Zonas de solo brazo (x0, y0, x1, y1) donde la sombra de la piel se confunde con la madera: ahi no se limpia nada
BRAZOS = {"saluda": [(752, 1120, 941, 1385), (0, 1000, 118, 1125)], "sorpresa": [(40, 1040, 200, 1165), (770, 1040, 930, 1165)],
          "guino": [(800, 1030, 935, 1155), (60, 1100, 225, 1395)], "piensa": [(120, 1040, 262, 1170), (752, 1130, 941, 1385)]}


def limpia_azul(im, out, p):
    """Con jersey azul, del cuello al dobladillo solo puede haber azul, blanco o piel: lo demas que toque la orilla
    (madera, sombras de la tienda) es fondo y se quita. Los logos quedan porque estan rodeados de azul."""
    b, g, r = [im[..., i].astype(int) for i in range(3)]
    azul = (b - r > 25) & (g > r) & (b > 50)
    piel = (r > 148) & (g > 92) & (r > b)
    blanco = im.min(2) > 150
    ok = cv2.morphologyEx(((azul | piel | blanco) * 255).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    y0, y1 = 790, 1572
    malo = (out > 0) & (ok == 0)
    malo[:y0] = malo[y1:] = False
    malo &= cv2.distanceTransform(out, cv2.DIST_L2, 5) < 45
    malo[:850, 400:600] = False                       # la sombra del cuello es piel
    for a, b0, c, d in BRAZOS[p]:
        malo[b0:d, a:c] = False
    n, l = cv2.connectedComponents((malo | (out == 0)).astype(np.uint8), connectivity=4)
    fuera = np.unique(l[out == 0])
    out = np.where(np.isin(l, fuera[fuera > 0]) & malo, 0, out).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    out[y0:y1] = cv2.morphologyEx(cv2.morphologyEx(out, cv2.MORPH_CLOSE, k), cv2.MORPH_OPEN, k)[y0:y1]
    n, l, st, _ = cv2.connectedComponentsWithStats(out)
    return np.where(l == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)


# Retoques a mano de la version Madrid (coordenadas completas, 941x1672): (agrega, quita)
RETOQUES = {
    "saluda": ([[(0, 1000), (0, 1066), (15, 1087), (40, 1104), (70, 1110), (100, 1107), (122, 1102), (140, 1106),
                 (165, 1099), (195, 1082), (200, 1000)],
                [(716, 1120), (727, 1151), (878, 1103), (870, 1075), (760, 1090)],
                [(736, 1148), (753, 1205), (763, 1290), (800, 1300), (830, 1140)],
                [(228, 1076), (239, 1120), (248, 1180), (253, 1260), (300, 1260), (300, 1076)],
                [(870, 1104), (878, 1165), (893, 1240), (906, 1320), (903, 1400), (850, 1400), (850, 1104)]],
               [[(606, 787), (640, 790), (705, 825), (705, 847), (660, 826), (615, 809)],
                [(879, 1108), (915, 1108), (915, 1235), (902, 1235), (889, 1165)]]),
    "sorpresa": ([[(190, 1000), (192, 1113), (215, 1107), (237, 1094), (245, 1040)],
                  [(722, 1085), (745, 1111), (766, 1124), (775, 1118), (790, 1040)],
                  [(239, 1092), (248, 1130), (255, 1190), (257, 1250), (300, 1250), (300, 1092)]],
                 [[(326, 779), (323, 798), (304, 812), (285, 838), (277, 860), (330, 842), (384, 822), (396, 799),
                   (360, 787), (330, 779)],
                  [(600, 795), (640, 786), (672, 780), (676, 796), (690, 812), (705, 835), (712, 865), (660, 843),
                   (610, 822), (601, 802)]]),
    "guino": ([[(205, 868), (177, 895), (152, 940), (130, 1000), (114, 1045), (107, 1090), (118, 1098), (250, 1140),
                (260, 900)],
               [(110, 1098), (94, 1170), (79, 1245), (71, 1320), (67, 1402), (61, 1430), (53, 1470), (100, 1470),
                (120, 1400), (160, 1100)],
               [(715, 1075), (728, 1097), (752, 1116), (775, 1122), (805, 1131), (840, 1135), (860, 1060), (790, 1030)]],
              [[(250, 1145), (258, 1140), (262, 1200), (262, 1290), (245, 1330), (190, 1395), (183, 1395), (205, 1310),
                (222, 1240), (238, 1180)],
               [(645, 800), (700, 815), (700, 842), (660, 826), (645, 818)]]),
    "piensa": ([[(150, 960), (135, 990), (129, 1020), (129, 1050), (138, 1078), (160, 1080), (200, 980)],
                [(246, 1150), (256, 1190), (261, 1260), (259, 1310), (249, 1350), (241, 1400), (237, 1450), (233, 1490),
                 (300, 1490), (300, 1150)],
                [(236, 1480), (223, 1540), (213, 1580), (260, 1580), (260, 1480)],
                [(712, 1128), (727, 1160), (882, 1111), (872, 1070), (760, 1100)],
                [(734, 1158), (749, 1205), (758, 1290), (830, 1290), (830, 1120)]],
               [[(645, 800), (700, 815), (700, 838), (660, 824), (645, 816)]])}


def limpia_blanco(im, out, p):
    """Lo mismo para una jersey blanca con verde y rojo (Madrid): fuera de la cabeza solo puede haber tela blanca o gris,
    verde oscuro, rojo o piel; la madera oscura y la ropa morada que toquen la orilla se quitan."""
    b, g, r = [im[..., i].astype(int) for i in range(3)]
    piel = (r > 165) & (g > 100) & (r > b + 25) & (r - g < 95)
    tela = (im.min(2) > 105) & (im.max(2).astype(int) - im.min(2) < 42)
    verde = (g > r + 8) & (g >= b - 4)
    rojo = (r > 150) & (g < 90) & (b < 110)
    ok = cv2.morphologyEx(((piel | tela | verde | rojo) * 255).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    malo = (out > 0) & (ok == 0)
    malo[:600] = malo[1572:] = False
    malo[:712, 228:765] = malo[:850, 318:690] = False   # pelo, cara y sombra del cuello
    malo &= cv2.distanceTransform(out, cv2.DIST_L2, 5) < 60
    for a, b0, c, d in BRAZOS[p]:
        malo[b0:d, a:c] = False
    n, l = cv2.connectedComponents((malo | (out == 0)).astype(np.uint8), connectivity=4)
    fuera = np.unique(l[out == 0])
    out = np.where(np.isin(l, fuera[fuera > 0]) & malo, 0, out).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    out[712:1572] = cv2.morphologyEx(cv2.morphologyEx(out, cv2.MORPH_CLOSE, k), cv2.MORPH_OPEN, k)[712:1572]
    n, l, st, _ = cv2.connectedComponentsWithStats(out)
    return np.where(l == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)


def mate(p):
    im = cv2.imread(D + p + ".png")
    h, w = im.shape[:2]
    solid = np.zeros((h, w), np.uint8)
    cv2.fillPoly(solid, [np.array(POLY[p], np.int32) * 2], 255)
    el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    inner, outer = cv2.erode(solid, el(23), borderValue=255), cv2.dilate(solid, el(19))
    m = np.where(inner > 0, cv2.GC_FGD, np.where(solid > 0, cv2.GC_PR_FGD, np.where(outer > 0, cv2.GC_PR_BGD,
                                                                                 cv2.GC_BGD))).astype(np.uint8)
    # modelos de color locales: por bandas, porque el fondo y la ropa cambian de arriba a abajo
    out = np.zeros((h, w), np.uint8)
    for y0 in range(0, h, 180):
        a, b = max(0, y0 - 60), min(h, y0 + 240)
        mm = m[a:b].copy()
        if (mm == cv2.GC_FGD).sum() > 500:
            cv2.grabCut(im[a:b], mm, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
        r = np.where((mm == 1) | (mm == 3), 255, 0).astype(np.uint8)
        y1 = min(h, y0 + 180)
        out[y0:y1] = r[y0 - a:y1 - a]
    out = cv2.morphologyEx(cv2.morphologyEx(out, cv2.MORPH_CLOSE, el(9)), cv2.MORPH_OPEN, el(9))
    n, l, st, _ = cv2.connectedComponentsWithStats(out)
    out = np.where(l == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
    if os.environ.get("FRENZY_VERSION") == "napoli":
        out = limpia_azul(im, out, p)
    elif os.environ.get("FRENZY_VERSION") == "madrid":
        out = limpia_blanco(im, out, p)
        for v, polis in zip((255, 0), RETOQUES[p]):
            for q in polis:
                cv2.fillPoly(out, [np.array(q, np.int32)], v)
    out = cv2.GaussianBlur(cv2.erode(out, el(3)), (5, 5), 0)
    cv2.imwrite(D + f"mate_{p}.png", out)
    g = out[..., None] / 255
    return (im * g + np.array([80, 200, 60]) * (1 - g)).astype(np.uint8)


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    ims = list(ThreadPoolExecutor(4).map(mate, POLY))
    if len(sys.argv) > 1:
        cv2.imwrite(sys.argv[1], cv2.resize(np.hstack(ims), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
