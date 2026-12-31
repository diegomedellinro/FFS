"""Historia "¡Feliz Año Nuevo 2027!" (1080x1920) con Frenzy saludando y fuegos artificiales propios. Uso: python3 historia_anio_nuevo.py"""
import cv2
import numpy as np
from PIL import Image
from generar_ads import put, text
from hf_ads import badge, shadowed
from buenfin_2da50 import bg, white, pill
from historias_fin_anio import OUT, MID, W, H, frenzy, abajo

ORO = (255, 205, 92)


def fuegos(c):
    """Fuegos artificiales dibujados a tamaño completo, lejos de los textos."""
    f = np.zeros((H, W, 3), np.float32)
    rg = np.random.default_rng(27)
    for x, y, r, col in ((150, 190, 190, ORO), (930, 215, 210, (255, 60, 72)), (150, 1120, 215, (255, 255, 255)), (935, 1090, 235, ORO), (70, 700, 120, (255, 60, 72)), (1030, 720, 110, (255, 255, 255))):
        for k in range(34):
            an = k * 2 * np.pi / 34 + rg.uniform(-.05, .05)
            v, L = np.array([np.cos(an), np.sin(an)]), r * rg.uniform(.78, 1)
            for i in range(14):
                u = .28 + .72 * i / 14
                q = np.array([x, y]) + v * L * u + (0, 26 * u * u)
                q2 = np.array([x, y]) + v * L * (u + .06) + (0, 26 * (u + .06) ** 2)
                cv2.line(f, tuple(int(n * 8) for n in q), tuple(int(n * 8) for n in q2), tuple(n * u ** 1.6 for n in col), 3, cv2.LINE_AA, 3)
            cv2.circle(f, tuple(int(n) for n in np.array([x, y]) + v * L * 1.08 + (0, 30)), 4, col, -1, cv2.LINE_AA)
    f = f * .8 + 1.3 * cv2.GaussianBlur(f, (0, 0), 12)
    o = np.array(c.convert("RGB")).astype(np.float32) + f * .8
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert("RGBA")


def historia(pose="guino"):
    c = fuegos(bg(W, H))
    put(c, badge(130), MID, 190)
    put(c, white("¡FELIZ AÑO NUEVO", 128, 0.02), MID, 370)
    put(c, shadowed(text("2027!", "Anton.ttf", 330, ORO, 0.03)), MID, 610)
    put(c, white("GRACIAS POR SER PARTE", 48, 0.04, "MontB.ttf"), MID, 850)
    put(c, white("DE FOOTBALL FRENZY SHOP", 48, 0.04, "MontB.ttf"), MID, 912)
    abajo(c, frenzy(pose, 850), MID)
    put(c, pill("¡ESPERAMOS QUE SIGAS CON NOSOTROS!", 56), MID, 1690)
    return c


if __name__ == "__main__":
    historia().convert("RGB").save(OUT + "01-feliz-2027.jpg", quality=94, subsampling=0)
