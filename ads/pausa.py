"""Reto "Solo el 1% lo pausa en el momento exacto" con la Barcelona visitante 26/27 y Frenzy (motor de carteles: poster.py).

La jersey va cortada en piezas que se mueven y solo se arma completa en 5 de los 500 cuadros del video (1 %): dos en el nivel 1,
dos en el 2 y uno en el 3. En esos cuadros, y solo ahí, sale el premio "ERES DEL 1%", para que se note quién sí le atinó.
El final se une con el inicio para que se repita sin corte.
Uso: python3 pausa.py [--hoja cuadro1,cuadro2,...]   (la voz sale de datos.py --voz pausa)
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import frenzy as fz
import kinetic as K
import poster as M

W, H, FPS = M.W, M.H, M.FPS
V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "pausa/"
N = 500                                     # cuadros totales
FIN = N / FPS
ST = (.15, 3.4, 6.85, 10.5, 14.05)          # inicio de cada frase
CX, CY, JW = 540, 960, 780
ORO = (250, 190, 62)
# (primer cuadro, cuadros en los que sale completa, fondo, texto)
NIV = [(0, (190, 191), "crema", "Nivel 1"), (200, (290, 291), "rojo", "Nivel 2"), (311, (393,), "oro", "Nivel 3"), (415, (), "crema", "")]
GANA = {k for n in NIV for k in n[1]}
M.TINTA["oro"], M.DISCO["oro"] = M.TINTA["crema"], M.ROJO
_c = {}


def fondo(bg):
    if bg == "oro" and "oro" not in _c:
        _c["oro"] = M.papel("crema") * (np.array(ORO, np.float32) / np.array(M.CREMA, np.float32))
    return _c["oro"] if bg == "oro" else M.papel(bg)


def jersey():
    if "j" not in _c:
        im = Image.open(M.HERE + "src/barca_away.png").convert("RGBA")
        im = im.resize((JW, im.height * JW // im.width), Image.LANCZOS)
        a = np.array(im)
        rgb = a[..., :3].astype(np.float32)                 # un poco más de luz: es muy oscura
        a[..., :3] = np.clip(255 * (rgb / 255) ** .82, 0, 255)
        _c["j"] = a
        m = np.pad((a[..., 3] > 90).astype(np.uint8) * 255, 40)
        _c["cont"] = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0] - 40
    return _c["j"]


def piezas(i):
    """Cortes de cada nivel: 3 franjas, 5 franjas y 3x3 cuadros. Devuelve [(sprite, dx, dy)] respecto al centro."""
    if ("p", i) not in _c:
        a = jersey()
        h, w = a.shape[:2]
        fi, co = [(3, 1), (5, 1), (3, 3), (3, 1)][i]
        r = []
        for f in range(fi):
            for c in range(co):
                y0, y1, x0, x1 = h * f // fi, h * (f + 1) // fi, w * c // co, w * (c + 1) // co
                r.append((a[y0:y1, x0:x1], (x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - h / 2))
        _c["p", i] = r
    return _c["p", i]


def lugar(i, k):
    """[(dx, dy, giro)] de cada pieza en el cuadro k; todo en cero = jersey completa."""
    n = len(piezas(i))
    if k in GANA:
        return [(0, 0, 0)] * n
    k0, g, _, _ = NIV[i]
    if i == 3:                                              # cierre: termina igual que empieza el nivel 1
        return lugar(0, k - N)
    c = (g[0] + g[-1]) / 2
    t = (k - c - np.sign(k - c) * (len(g) - 1) / 2) / FPS       # segundos al momento exacto
    r = []
    for j in range(n):
        s = 1 if j % 2 else -1
        if i == 0:
            r.append((s * 300 * np.sin(2 * np.pi * (.50, .62, .41)[j] * t), 0, 0))
        elif i == 1:
            r.append((s * 310 * np.sin(2 * np.pi * (.72, .95, .61, .83, 1.08)[j] * t), 0, 0))
        else:
            f, an = .62 + .07 * ((j * 4) % 9), j * 2.4
            q = np.sin(2 * np.pi * f * t)
            r.append((215 * q * np.cos(an) * s, 165 * q * np.sin(an), 55 * s * np.sin(2 * np.pi * .8 * f * t)))
    return r


def revisa():
    """Fuera de los cuadros buenos siempre debe haber una pieza visiblemente corrida."""
    e = [max(max(abs(x), abs(y)) for x, y, _ in lugar(max(j for j, n in enumerate(NIV) if n[0] <= k), k)) for k in range(N)]
    malos = [(k, round(e[k])) for k in range(N) if k not in GANA and e[k] < 24]
    print("cuadros completos:", sorted(GANA), f"= {100 * len(GANA) / N:.1f} %; menor desfase fuera:",
          round(min(e[k] for k in range(N) if k not in GANA)), "px; dudosos:", malos)
    assert not malos


def texto(c, txt, y, size, peso, col, x=None, al=1.0, sc=1.0):
    spr, an = M.palabra(txt, size, peso, col)
    cx = 540 if x is None else x
    K.blit(c, spr, cx + (spr.shape[1] / 2 - size * .3 - an / 2) * sc, y, sc, 0, al)


def capa(i, k, env):
    bg = NIV[i][2]
    ink = M.TINTA[bg]
    t = k / FPS
    c = fondo(bg).copy()
    win = k in GANA
    a = jersey()
    h, w = a.shape[:2]
    K.blit(c, M.disco(440, M.CREMA if bg == "rojo" else M.ROJO), CX, CY, 1, 0, 1)
    if win:
        K.blit(c, M.disco(440, (255, 250, 235)), CX, CY, 1.04, 0, 1)
    else:                                                   # silueta punteada: ahí se tiene que armar
        p = _c["cont"] + [CX - w / 2, CY - h / 2]
        o = M.CREMA if bg != "rojo" else M.NEGRO
        for q in range(0, len(p) - 16, 34):
            M.lin(c, p[q:q + 17:4], o, 5)
    sh = np.zeros((h // 1, w, 4), np.uint8)
    for (spr, px, py), (dx, dy, g) in zip(piezas(i), lugar(i, k)):
        K.blit(c, spr, CX + px + dx, CY + py + dy, 1, g, 1)
    del sh
    # encabezado fijo: quien llegue tarde entiende el reto
    texto(c, "FOOTBALL FRENZY SHOP", 250, 30, 700, ink)
    if i < 3:
        texto(c, "Solo el", 335, 74, 300, ink, 300)
        texto(c, "1%", 335, 128, 900, M.ROJO if bg == "crema" else ink, 505)
        texto(c, "lo pausa", 335, 74, 300, ink, 742)
        texto(c, "en el momento exacto", 450, 92, 800, ink)
    else:
        u = K.ease((k - NIV[3][0]) / 9)
        texto(c, "¿En qué nivel", 335, 92, 300, ink, al=u)
        texto(c, "te quedaste?", 455, 138, 800, M.ROJO, al=u)
    # Frenzy
    pose = ("sorpresa" if t < 3.25 else "saluda", "guino", "sorpresa", "piensa")[i]
    o = float(env[k]) if k < len(env) else 0
    K.blit(c, K.frenzy_sprite(pose, o, k), 235, 1640 + 5 * np.sin(t * 5.2) * (.3 + o), .46, 0, 1)
    if win:
        texto(c, "¡Eres del 1%!", 1478, 92, 900, ink, 695)
        texto(c, f"{NIV[i][3]} superado", 1568, 60, 600, ink, 695)
    elif i < 3:
        u = K.back((k - NIV[i][0]) / 12, 1.1) if i else 1
        texto(c, NIV[i][3], 1450, 150, 900, ink, 665, min(1, max(0, u)), max(.05, u))
        texto(c, ("Pausa cuando esté completa", "Ahora va más rápido", "Este es para leyendas")[i], 1555, (43, 56, 56)[i], 500, ink, 665)
    else:
        texto(c, "Comenta", 1450, 140, 900, ink, 665, u)
        texto(c, "1, 2, 3 o ninguno", 1555, 62, 500, ink, 665, u)
    return c


def cuadro(_, t, k, env):
    i = max(j for j, n in enumerate(NIV) if n[0] <= k)
    c = capa(i, k, env)
    u = (k - NIV[i][0] + 1) / 12
    if i and u < 1:                                         # el disco crece hasta volverse el fondo nuevo
        s = u * u * (3 - 2 * u)
        m = np.zeros((H, W), np.float32)
        cv2.circle(m, (CX, CY), int(1500 * s), 1, -1, cv2.LINE_AA)
        m = m[..., None]
        c = capa(i - 1, k, env) * (1 - m) + c * m
    return np.clip(c, 0, 255).astype(np.uint8)


def escenas():
    M.cuadro = cuadro                                       # poster.video() y poster.hoja() dibujan con este
    jersey()
    env = np.zeros(N + 2, np.float32)
    wavs = [V + f"l{i}.wav" for i in range(5)]
    for t0, w in zip(ST, wavs):
        if os.path.exists(w):
            e = fz.envelope(w, FPS)
            i = int(t0 * FPS)
            e = e[:len(env) - i]
            env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e)
    cues = [(n[0] / FPS, "whoosh") for n in NIV[1:]] + [(min(n[1]) / FPS, "pop") for n in NIV[:3]]
    return [], list(zip(ST, wavs)), cues, FIN, env


if __name__ == "__main__":
    jersey()
    revisa()
    if "--hoja" in sys.argv:
        M.hoja("pausa", [int(x) / FPS + 1e-4 for x in sys.argv[-1].split(",")], "/tmp/claude-0/s/663685939626/scratchpad/col/hoja.jpg")
    else:
        M.video("pausa", M.HERE + "out/poster/pausa-barca.mp4")
