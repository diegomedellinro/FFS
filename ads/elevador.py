"""Reel "El elevador que se perdió la final": Champions 1999, Manchester United 2-1 Bayern, con Frenzy y la jersey retro 98/99 (2 ene 2027).

Datos comprobados (FIFA, Champions Journal de la UEFA y Wikipedia): Lennart Johansson, presidente de la UEFA, dejó su asiento al minuto 90 con el Bayern
ganando 1-0, bajó en elevador para entregar la copa y se perdió los goles (90+1 y 90+3, los dos tras tiros de esquina de Beckham). Su frase:
"Los ganadores están llorando y los perdedores están bailando".
Ojo: la jersey de la tienda es la local de liga 98/99 (con cierre); en la final usaron otra de Europa. Decir "de esa temporada", nunca "la de la final".
Muñecos, copa, elevador, estadio y marcador son dibujo propio. Voz: $FRENZY_VOZ/elevador/l0..l6. Uso: python3 elevador.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, W, H, FPS, HERE, badge, cutout
from madrid import cinta
from pauta3x2 import fondo
from psg import BIG, BL, copa
from francia import balon
import tipos
from tipos import dur
import frenzy as fz

V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "elevador/"
P = [dict(llego=2.26, otro=4.08), dict(min=2.1, bayern=3.0), dict(que=2.48), dict(t1=.05, g1=1.24, t2=2.55, g2=4.1), dict(gan=1.88, perd=3.1),
     dict(cierre=2.14, siete=3.34), dict(amigo=.7, va=1.9)]
ORO, ROJO, PLATA = (255, 208, 60), (214, 16, 32), (176, 182, 194)
_c = {}


# ------------------------------------------------------------ dibujo propio
def mono(tipo, q=0):
    """Muñeco de 420x760. tipo: senor (traje y copa), duda (traje), gris, llora (gris), patea (q=1 tira) y baila (rojo); q = cuadro 0..11 del movimiento."""
    if (tipo, q) in _c:
        return _c[tipo, q]
    s = 2
    im = Image.new("RGBA", (420 * s, 760 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a = 2 * np.pi * q / 12
    piel, osc = (244, 204, 172), (22, 20, 28)
    lin = lambda p, w, c: (d.line([(x * s, y * s) for x, y in p], fill=c, width=w * s, joint="curve"),
                           [d.ellipse([(x - w / 2) * s, (y - w / 2) * s, (x + w / 2) * s, (y + w / 2) * s], fill=c) for x, y in p])
    traje = tipo in ("senor", "duda")
    cam = (34, 42, 74) if traje else ROJO if tipo in ("baila", "patea") else PLATA
    pan = (26, 32, 58) if traje else (246, 246, 246) if tipo in ("baila", "patea") else (70, 74, 86)
    dx = 22 * np.sin(a) if tipo == "baila" else 0
    dy = -34 * abs(np.sin(a)) if tipo == "baila" else 5 * np.sin(a) if tipo == "llora" else 2.5 * np.sin(a)
    hx, hy = 210 + dx * 1.3, 170 + dy + (26 if tipo == "llora" else 0)
    top, cad = 292 + dy, 500 + dy
    # piernas
    for z in (-1, 1):
        rod = (210 + z * 44 + dx * .5 + (z * 26 * np.sin(a) if tipo == "baila" else 0), 600 + dy * .6)
        pie = (210 + z * 50, 712 + (min(0, 46 * z * np.sin(a)) if tipo == "baila" else 0))
        if tipo == "patea" and q and z < 0:             # patada
            rod, pie = (146, 596), (92, 660)
        lin([(210 + z * 36 + dx, cad), rod, pie], 50, pan if traje else piel)
        if not traje:
            lin([(210 + z * 36 + dx, cad - 6), (rod[0] * .6 + (210 + z * 36) * .4, rod[1] - 30)], 64, pan)
            lin([((rod[0] + pie[0]) / 2, (rod[1] + pie[1]) / 2), pie], 46, cam)
        lin([pie, (pie[0] + z * 20, pie[1] + 10)], 34, osc)
    # cuerpo
    d.rounded_rectangle([(118 + dx) * s, top * s, (302 + dx) * s, (cad + 24) * s], 54 * s, fill=cam)
    if traje:
        d.polygon([((172 + dx) * s, top * s), ((248 + dx) * s, top * s), ((210 + dx) * s, (top + 130) * s)], fill="white")
        d.polygon([((200 + dx) * s, (top + 14) * s), ((220 + dx) * s, (top + 14) * s), ((226 + dx) * s, (top + 92) * s), ((210 + dx) * s, (top + 116) * s), ((194 + dx) * s, (top + 92) * s)], fill=ROJO)
    else:
        d.polygon([((174 + dx) * s, top * s), ((246 + dx) * s, top * s), ((210 + dx) * s, (top + 42) * s)], fill=piel)
    # cabeza (caricatura genérica, no es retrato)
    for z in (-1, 1):
        d.ellipse([(hx + z * 92 - 20) * s, (hy - 14) * s, (hx + z * 92 + 20) * s, (hy + 34) * s], fill=piel)
    d.ellipse([(hx - 94) * s, (hy - 104) * s, (hx + 94) * s, (hy + 106) * s], fill=piel)
    pelo = (222, 222, 228) if traje else (70, 42, 26) if tipo in ("baila", "patea") else (212, 168, 84)
    d.pieslice([(hx - 98) * s, (hy - 112) * s, (hx + 98) * s, (hy + 62) * s], 184, 356, fill=pelo)
    for z in (-1, 1):
        ex = hx + z * 36
        if tipo == "baila":
            d.arc([(ex - 18) * s, (hy - 4) * s, (ex + 18) * s, (hy + 32) * s], 190, 350, fill=osc, width=8 * s)
        elif tipo == "llora":
            d.line([((ex - 18) * s, (hy + 14 + 6 * z) * s), ((ex + 18) * s, (hy + 14 - 6 * z) * s)], fill=osc, width=8 * s)
            for g in range(3):
                u = ((q / 12 + g / 3) % 1)
                y = hy + 24 + 110 * u
                r = 9 + 5 * (1 - u)
                d.ellipse([(ex + z * 8 * u - r) * s, (y - r) * s, (ex + z * 8 * u + r) * s, (y + r * 1.5) * s], fill=(74, 176, 255))
        else:
            r = 20 if tipo == "duda" else 11
            if tipo == "duda":
                d.ellipse([(ex - r) * s, (hy + 10 - r) * s, (ex + r) * s, (hy + 10 + r) * s], fill="white", outline=osc, width=4 * s)
                r = 7
            d.ellipse([(ex - r) * s, (hy + 10 - r) * s, (ex + r) * s, (hy + 10 + r) * s], fill=osc)
    if tipo == "baila":
        d.chord([(hx - 40) * s, (hy + 18) * s, (hx + 40) * s, (hy + 82) * s], 0, 180, fill=(120, 20, 30))
    elif tipo == "llora":
        d.chord([(hx - 32) * s, (hy + 46) * s, (hx + 32) * s, (hy + 98) * s], 180, 360, fill=(120, 20, 30))
    elif tipo == "duda":
        d.ellipse([(hx - 15) * s, (hy + 46) * s, (hx + 15) * s, (hy + 82) * s], fill=(120, 20, 30))
    else:
        d.arc([(hx - 34) * s, (hy + 18) * s, (hx + 34) * s, (hy + 66) * s], 20, 160, fill=osc, width=7 * s)
    # brazos
    for z in (-1, 1):
        ho = (210 + z * 84 + dx, top + 42)
        if tipo == "baila":
            man = (210 + z * 170 + dx, 150 + dy + 50 * np.sin(a + z))
            cod = (210 + z * 162 + dx, 300 + dy)
        elif tipo == "llora":
            cod, man = (210 + z * 150, top + 130), (hx + z * 98, hy + 70)
        elif tipo == "senor":
            cod, man = (210 + z * 118, top + 140), (210 + z * 62, top + 190)
        else:
            cod, man = (210 + z * 150, top + 130), (210 + z * 182, top + 60)
        lin([ho, cod, man], 44, cam if traje else piel)
        if not traje:
            lin([ho, ((ho[0] + cod[0]) / 2, (ho[1] + cod[1]) / 2)], 56, cam)
        lin([man, man], 46, piel)
    im = im.resize((420, 760), Image.LANCZOS)
    b = np.array(im)
    if tipo == "senor":
        K_ = Image.fromarray(copa(210))
        im.alpha_composite(K_, (210 - K_.width // 2, 400))
        b = np.array(im)
    # orilla blanca tipo calcomanía
    o = cv2.GaussianBlur(cv2.dilate(b[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (0, 0), 1)
    k = b[..., 3:] / 255
    b = np.dstack([(b[..., :3] * k + 255 * (1 - k)).astype(np.uint8), np.maximum(o, b[..., 3])])
    _c[tipo, q] = b
    return b


def cuadro(t, v=1.0):
    return int(t * 12 * v) % 12


def pega(c, spr, x, y, sc=1.0, rot=0.0):
    K.blit(c, spr, x, y, sc, rot)


def luces(txt, w=420, h=130, flecha=True):
    """Pantalla del elevador: en vez del piso marca el minuto."""
    if ("luz", txt, w) not in _c:
        im = Image.new("RGB", (w * 2, h * 2), (16, 8, 10))
        d = ImageDraw.Draw(im)
        d.rectangle([3, 3, w * 2 - 4, h * 2 - 4], outline=(120, 120, 130), width=8)
        x = w + (50 if flecha else 0)
        d.text((x, h), txt, font=F("Anton.ttf", int(h * 1.3)), fill=(255, 60, 40), anchor="mm")
        if flecha:
            d.polygon([(70, h * .68), (150, h * .68), (110, h * 1.4)], fill=(255, 60, 40))
        a = np.array(im).astype(np.float32)
        _c["luz", txt, w] = cv2.resize(np.clip(a + cv2.GaussianBlur(a, (0, 0), 16) * .9, 0, 255), (w, h), interpolation=cv2.INTER_AREA)
    return _c["luz", txt, w]


X0, X1, Y0, Y1 = 190, 890, 640, 1560                 # hueco de la puerta


def puerta(ab, txt, dentro):
    """Elevador de frente. ab(t) = qué tan abierta (0..1); txt(t) = pantalla; dentro(c, t) pinta lo que hay adentro."""
    def f(t):
        if "pared" not in _c:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            g = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 900) / 900) ** 2))[..., None]
            p = np.array([30, 12, 16], np.float32) + g * np.array([104, 20, 28], np.float32)
            p[(xx % 360 < 5) | (yy % 480 < 5)] *= .55                         # losas
            p[yy > Y1 + 24] = (np.array([46, 30, 32], np.float32) * (1.3 - .6 * ((yy - Y1) / 360))[..., None])[yy > Y1 + 24]
            cv2.rectangle(p, (X0 - 42, Y0 - 42), (X1 + 42, Y1 + 24), (150, 152, 162), -1)
            cv2.rectangle(p, (X0 - 42, Y0 - 42), (X1 + 42, Y1 + 24), (210, 212, 222), 5)
            _c["pared"] = p
            h, w = Y1 - Y0, (X1 - X0) // 2
            x = np.linspace(0, 1, w)
            br = 150 + 46 * np.sin(x * 9) * np.exp(-x) + 40 * np.exp(-((x - .5) / .16) ** 2)
            ac = np.random.default_rng(3).normal(0, 4, (1, w)) + br[None]
            hoja = np.repeat(np.repeat(ac, h, 0)[..., None], 3, 2).astype(np.float32) * np.array([.95, .97, 1.05], np.float32)
            hoja[:, -5:] = 60
            _c["hoja"] = hoja
        c = _c["pared"].copy()
        cab = np.zeros((H, W, 3), np.float32)
        dentro(cab, t)
        a = float(np.clip(ab(t), 0, 1))
        w = (X1 - X0) // 2
        k = int(w * (1 - a))
        c[Y0:Y1, X0:X1] = cab[Y0:Y1, X0:X1]
        if k > 0:
            c[Y0:Y1, X0:X0 + k] = _c["hoja"][:, w - k:]
            c[Y0:Y1, X1 - k:X1] = _c["hoja"][:, ::-1][:, :k]
        l = luces(txt(t))
        c[450:450 + l.shape[0], 540 - l.shape[1] // 2:540 + l.shape[1] // 2] = l
        return c
    return f


def cabina(c, t, x=540, y=1150, sc=1.12):
    """Interior con luz cálida, espejo y el señor con la copa."""
    yy = np.linspace(0, 1, H)[:, None, None].astype(np.float32)
    c[:] = np.array([236, 196, 130], np.float32) * (1.05 - .55 * yy)
    for z in range(0, W, 117):
        c[:, z:z + 4] *= .8
    c[1480:] = (92, 52, 40)
    cv2.rectangle(c, (0, 1250), (W, 1266), (150, 110, 66), -1)
    pega(c, mono("senor", cuadro(t, .5)), x, y, sc)


def smooth(a, b, t):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def tiro(t0, t1):
    """Corte del edificio: la cabina baja por el cubo con el señor adentro."""
    def f(t):
        if "cubo" not in _c:
            p = np.zeros((H, W, 3), np.float32) + np.array([20, 12, 18], np.float32)
            for i in range(7):
                y = i * 320 - 40
                cv2.rectangle(p, (0, y), (W, y + 26), (74, 40, 46), -1)
                for x in (60, 190, 800, 930):
                    cv2.rectangle(p, (x, y + 90), (x + 90, y + 230), (150, 104, 54) if (i + x) % 3 else (54, 34, 40), -1)
            cv2.rectangle(p, (306, 0), (774, H), (8, 6, 10), -1)
            for x in (306, 774):
                cv2.line(p, (x, 0), (x, H), (130, 130, 142), 12)
            _c["cubo"] = p
        c = _c["cubo"].copy()
        y = 560 + 420 * smooth(t0, t1, t) + 3 * np.sin(t * 22)
        for x in (500, 580):
            cv2.line(c, (x, 0), (x, int(y - 270)), (120, 120, 130), 6, cv2.LINE_AA)
        a, b = int(y - 270), int(y + 270)
        s = slice(max(a, 0), min(b, H))
        c[s, 330:750] = np.array([240, 198, 130], np.float32) * np.linspace(1.05, .7, 540)[max(0, -a):540 - max(0, b - H), None, None]
        cv2.rectangle(c, (330, a), (750, b), (196, 198, 208), 14)
        pega(c, mono("senor", cuadro(t, .5)), 540, y + 2, .66)
        return c
    return f


def cancha(tiros):
    """Portería de noche. tiros = [(salida, gol, lado)]: el centro viene del córner, lo rematan con el pie (así fueron los dos goles reales) y se va a la red."""
    TY, SU = 520, 940

    def f(t):
        if "can" not in _c:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            im = np.zeros((H, W, 3), np.float32) + np.array([8, 8, 22], np.float32)
            rg = np.random.default_rng(4)
            for _ in range(900):                                                # tribuna
                x, y = rg.integers(0, W), rg.integers(300, 900)
                cv2.circle(im, (int(x), int(y)), 6, [(120, 24, 30), (70, 70, 84), (44, 40, 60)][rg.integers(3)], -1)
            for lx in (150, 930):
                im += np.exp(-(((xx - lx) / 240) ** 2 + ((yy - 300) / 190) ** 2))[..., None] * np.array([110, 120, 170], np.float32)
            pa = yy > SU
            ba = (np.maximum(yy - SU, 0) / (1 + np.maximum(yy - SU, 0) / 500) // 66) % 2
            im[pa] = np.array([18, 96, 48], np.float32) * (1 + .2 * ba[pa][:, None]) * (1.05 - .4 * (yy[pa] - SU) / 980)[:, None]
            cv2.line(im, (0, SU), (W, SU), (230, 234, 238), 6, cv2.LINE_AA)
            _c["can"] = np.clip(im, 0, 255)
            _c["bal"] = balon(44)
        c = _c["can"].copy()
        gol = [t - g for _, g, _ in tiros if 0 <= t - g < 1.6]
        q = gol[-1] if gol else 9
        red = 46 * np.exp(-q * 3.2) * np.cos(q * 15) if q < 1.6 else 0
        n = np.zeros((H, W), np.uint8)
        for x in range(200, 881, 34):                                           # red que se infla con el gol
            cv2.polylines(n, [np.array([(x + red * np.exp(-((x - 640) / 130) ** 2) * np.sin(np.pi * u), TY + (SU - TY) * u - red * .5 * np.exp(-((x - 640) / 130) ** 2)) for u in np.linspace(0, 1, 9)], np.int32)], False, 255, 2, cv2.LINE_AA)
        for y in range(TY, SU, 34):
            cv2.polylines(n, [np.array([(x, y - red * np.exp(-((x - 640) / 130) ** 2) * np.sin(np.pi * (y - TY) / (SU - TY))) for x in range(200, 881, 20)], np.int32)], False, 255, 2, cv2.LINE_AA)
        k = n[..., None] / 255 * .5
        c = c * (1 - k) + 225 * k
        for p0, p1 in (((196, TY - 6), (196, SU)), ((884, TY - 6), (884, SU)), ((188, TY), (892, TY))):
            cv2.line(c, p0, p1, (250, 250, 252), 20, cv2.LINE_AA)
        act = [x for x in tiros if x[0] <= t] or [tiros[0]]
        s, g, z = act[-1]
        fest = any(0 <= t - g2 for _, g2, _ in act[-1:])
        # un defensa gris y el rematador rojo
        pega(c, mono("llora" if fest else "gris", cuadro(t) if fest else 0), 300, 1060, .72)
        pega(c, mono(*(("baila", cuadro(t, 1.3)) if fest else ("patea", int(t > g - .36)))), 720, 1075, .76)
        u = (t - s) / (g - .28 - s)
        if u < 0:
            bx, by, r = -60, 1200, 1.1
        elif u < 1:                                                             # centro con comba
            bx, by, r = -60 + 682 * u, 1180 + 112 * u - 560 * np.sin(np.pi * u), 1.15 - .2 * u
        else:
            v = np.clip((t - g + .28) / .28, 0, 1)
            bx, by, r = 622 + 18 * v, 1292 - 562 * v + (150 * min(1, max(0, t - g)) ** 2 if t > g else 0), .95 - .22 * v
        pega(c, _c["bal"], bx, by, r, t * 420)
        if q < .5:
            c += 120 * np.exp(-q * 9)
        return np.clip(c, 0, 255)
    return f


def fiesta(ini):
    """Cancha a mitades: el señor de espaldas a la lógica, los grises llorando y los rojos bailando con confeti."""
    def f(t):
        if "fie" not in _c:
            cancha([(0, 9, 0)])(0)
            b = _c["can"].copy()
            b[:, :540] *= np.array([.55, .62, .85], np.float32)
            b[:, 540:] = np.clip(b[:, 540:] * np.array([1.35, 1.0, .95], np.float32) + np.array([24, 4, 4], np.float32), 0, 255)
            _c["fie"] = b
            rg = np.random.default_rng(6)
            _c["conf"] = [(rg.uniform(560, W), rg.uniform(0, 1500), rg.uniform(160, 320), rg.uniform(0, 6.3), rg.integers(3), rg.uniform(12, 22)) for _ in range(46)]
        c = _c["fie"].copy()
        cv2.line(c, (540, 300), (540, H), (255, 255, 255), 8, cv2.LINE_AA)
        if t >= ini[0]:
            for i, (x, y, s) in enumerate(((135, 920, .62), (410, 930, .62), (272, 1130, .84))):
                pega(c, mono("llora", (cuadro(t) + 4 * i) % 12), x, y, s)
        if t >= ini[1]:
            for x, y, vy, p, q, z in _c["conf"]:
                y2, x2 = (y + vy * t) % 1500, x + 26 * np.sin(t * 2 + p)
                if x2 > 556:
                    cv2.fillConvexPoly(c, cv2.boxPoints(((x2, y2), (z * abs(np.cos(t * 5 + p)) + 3, z * 1.5), np.degrees(p + t))).astype(np.int32), ((235, 40, 54), (255, 255, 255), ORO)[q], cv2.LINE_AA)
            for i, (x, y, s) in enumerate(((675, 920, .62), (948, 930, .62), (812, 1130, .84))):
                pega(c, mono("baila", (cuadro(t, 1.2) + 4 * i) % 12), x, y, s)
        return c
    return f


def marcador(a, b, mn):
    """Marcador propio, sin escudos."""
    im = Image.new("RGBA", (1800, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 90, 1794, 514], 56, fill=(14, 12, 18, 250), outline=ORO, width=10)
    d.rounded_rectangle([640, 6, 1160, 166], 40, fill=ROJO)
    d.text((900, 84), mn, font=F("Anton.ttf", 120), fill="white", anchor="mm")
    d.text((360, 340), "MAN UNITED", font=F("Anton.ttf", 132), fill=(255, 92, 84), anchor="mm")
    d.text((1450, 340), "BAYERN", font=F("Anton.ttf", 150), fill=(206, 210, 220), anchor="mm")
    d.text((900, 345), f"{a}-{b}", font=F("Anton.ttf", 260), fill=ORO, anchor="mm")
    return cv2.resize(np.array(im), (980, 283), interpolation=cv2.INTER_AREA)


def mini():
    """Recuadro: el señor sigue tan tranquilo en el elevador."""
    w, h = 300, 380
    im = np.zeros((h, w, 3), np.float32) + np.array([240, 198, 130], np.float32) * np.linspace(1.05, .7, h)[:, None, None]
    im = np.dstack([np.clip(im, 0, 255), np.full((h, w), 255)]).astype(np.uint8)
    p = Image.fromarray(im)
    m = Image.fromarray(mono("senor", 0))
    p.alpha_composite(m.resize((210, 380), Image.LANCZOS), (45, 24))
    d = ImageDraw.Draw(p)
    d.rectangle([0, 0, w, 56], fill=(16, 8, 10, 255))
    d.text((w / 2, 28), "MIENTRAS TANTO...", font=F("Anton.ttf", 32), fill=(255, 90, 60), anchor="mm")
    d.rectangle([0, 0, w - 1, h - 1], outline="white", width=8)
    return np.array(p)


def nota():
    """Nota musical de elevador."""
    im = Image.new("RGBA", (160, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in (14, 90):
        d.ellipse([x, 140, x + 52, 180], fill="white")
        d.rectangle([x + 42, 40, x + 52, 160], fill="white")
    d.polygon([(56, 40), (142, 20), (142, 52), (56, 72)], fill="white")
    return np.array(im.resize((72, 90), Image.LANCZOS))


def detalle(n, w, h, fx=.5, fy=.5, z=1.0):
    im = Image.open(HERE + f"src/{n}").convert("RGB")
    k = max(w / im.width, h / im.height) * z
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    x, y = int((im.width - w) * fx), int((im.height - h) * fy)
    im = im.crop((x, y, x + w, y + h)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=255)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], 40, outline="white", width=10)
    im.putalpha(m)
    return np.array(im)


# ------------------------------------------------------------ sonidos y música propios
_sfx = K.sfx


def sfx(kind, sr=24000):
    if kind == "ding":                               # campanita del elevador
        t = np.arange(int(1.4 * sr)) / sr
        x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((880, 4, .14), (1760, 6, .05), (2640, 10, .02)))
        return x
    if kind == "gol":                                # estadio que ruge
        n = int(2.0 * sr)
        t = np.arange(n) / sr
        r = np.random.default_rng(9).standard_normal(n)
        r = np.convolve(r, np.ones(9) / 9, "same") - np.convolve(r, np.ones(70) / 70, "same")
        return r * np.minimum(1, t * 9) * np.exp(-t * 1.7) * .17
    return _sfx(kind, sr)


K.sfx = sfx


def musica(total, sr=24000):
    """Bossa tranquila de elevador; en los tiros de esquina se corta y entran tambores de estadio; con los goles explota, y cierra con la bossa en versión fiesta."""
    b = 60 / 126
    n = int(total * sr) + 3 * sr
    out = np.zeros(n)
    rng = np.random.default_rng(99)
    lin = escenas()[1]
    c0, c1, c2 = lin[3][0] - .15, lin[4][0] - .15, lin[5][0] - .15

    def add(t0, x, g):
        i = int(t0 * sr)
        if 0 <= i < n:
            out[i:i + len(x)] += x[:n - i] * g

    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def rhodes(ms, d, g=1.0):
        t = np.arange(int(d * sr)) / sr
        return sum(np.sin(2 * np.pi * hz(m) * t + 1.3 * np.exp(-t * 5) * np.sin(2 * np.pi * hz(m) * 2 * t)) for m in ms) * np.exp(-t * 2.6) * np.minimum(1, t * 250) * np.minimum(1, (d - t) * 40) * g

    def bajo(m, d):
        t = np.arange(int(d * sr)) / sr
        return (np.sin(2 * np.pi * hz(m) * t) + .4 * np.sin(4 * np.pi * hz(m) * t) + .18 * np.sin(6 * np.pi * hz(m) * t)) * np.exp(-t * 3) * np.minimum(1, t * 200) * np.minimum(1, (d - t) * 50)

    def flauta(m, d):
        t = np.arange(int(d * sr)) / sr
        f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 4))
        ph = 2 * np.pi * np.cumsum(f) / sr
        return (np.sin(ph) + .25 * np.sin(2 * ph) + .08 * np.sin(3 * ph)) * np.minimum(1, t * 25) * np.minimum(1, (d - t) * 14)
    z = rng.standard_normal(int(.25 * sr))
    tn = np.arange(len(z)) / sr
    al = z - np.convolve(z, np.ones(4) / 4, "same")
    shk, aro = al * np.exp(-tn * 60), np.sin(2 * np.pi * 1700 * tn) * np.exp(-tn * 90) + al * np.exp(-tn * 130) * .4
    palma = (z - np.convolve(z, np.ones(14) / 14, "same")) * np.exp(-tn * 22)
    tt = np.arange(int(.6 * sr)) / sr
    bombo = np.sin(2 * np.pi * (50 * tt + 6 * (1 - np.exp(-tt * 30)))) * np.exp(-tt * 10)
    tam = (np.sin(2 * np.pi * (88 * tt + 5 * (1 - np.exp(-tt * 22)))) + .5 * np.sin(2 * np.pi * 176 * tt) * np.exp(-tt * 9)) * np.exp(-tt * 6) + rng.standard_normal(len(tt)) * np.exp(-tt * 50) * .3
    ac = [(48, (64, 67, 71, 74)), (45, (64, 67, 72, 76)), (50, (65, 69, 72, 76)), (43, (65, 69, 71, 76))]     # Cmaj9 Am7 Dm9 G13
    mel = [[(0, 79, 1.4), (1.5, 76, .9), (2.5, 74, 1.3)], [(0, 76, 1.9), (2.5, 72, .9), (3.5, 74, .5)], [(0, 77, 1.4), (1.5, 76, .9), (2.5, 72, 1.3)], [(.5, 74, .9), (1.5, 71, .9), (2.5, 67, 1.4)]]

    def bossa(t0, tf, viva):
        k = 0
        while t0 < tf - .03:
            r, ch = ac[k % 4]
            dentro = lambda q: t0 + q * b < tf - .05
            for q, d in ((0, .9), (1.5, .6), (2.5, .5), (3.5, .5)):
                if dentro(q):
                    add(t0 + q * b, rhodes(ch, d * b + .25), .075)
            for q, u in ((0, 0), (1.5, 7), (2, 7), (3.5, 0)):
                if dentro(q):
                    add(t0 + q * b, bajo(r, .5 * b + .15) if not u else bajo(r + u - 12, .5 * b + .15), .26)
            for q in np.arange(0, 4, .5):
                if dentro(q):
                    add(t0 + q * b, shk, .16 if q % 1 else .09)
            for q in (0, 1.5, 3) if k % 2 == 0 else (1, 2.5):
                if dentro(q):
                    add(t0 + q * b, aro, .16)
            for q, m, d in mel[k % 4]:
                if dentro(q):
                    add(t0 + q * b, flauta(m, d * b), .15)
            if viva:
                for q in range(4):
                    if dentro(q):
                        add(t0 + q * b, bombo, .55)
                        if q % 2:
                            add(t0 + q * b, palma, .28)
            t0 += 4 * b
            k += 1
    bossa(0, c0, False)
    i3 = lin[3][0]
    t = c0                                            # tambores de tribuna que aprietan hacia cada gol
    gs = [i3 + P[3]["g1"], i3 + P[3]["g2"]]
    k = 0
    while t < c1 - .05:
        prox = min([g - t for g in gs if g > t] or [1])
        add(t, tam, .50 if k % 4 == 0 else .30)
        if any(0 <= t - g < 1.1 for g in gs):
            add(t, palma, .34)
            add(t, rhodes((60, 64, 67, 72), .5), .06)
        t += b / 2 if prox > .7 else b / 4
        k += 1
    for g in gs:
        for j, m in enumerate((60, 64, 67, 72, 76)):
            add(g + j * .05, flauta(m + 12, .9), .13)
    bossa(c1 + P[4]["perd"] + .1, c2, True)           # se queda callada mientras él no entiende; vuelve cuando bailan
    for q in (0, .9, 1.8):
        add(c1 + .3 + q, aro, .22)                    # tic, tac
    bossa(c2, total + 1, True)
    f = np.fft.rfft(out)
    fq = np.fft.rfftfreq(n, 1 / sr)
    out = np.fft.irfft(f * (.7 + 1.2 / (1 + (230 / np.maximum(fq, 1)) ** 4)), n)
    out = np.tanh(out / np.percentile(np.abs(out), 99.5))
    return out / np.abs(out).max()


# ------------------------------------------------------------ tomas
def escenas():
    tipos.V = V
    N = 7
    wavs = [V + f"l{i}.wav" for i in range(N)]
    ST = [.12]
    for i, g in enumerate((.55, .5, .55, .75, .6, .55)):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[-1] + dur(N - 1) + 1.6
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    A, B, C, D, E, G, I = ST
    p = lambda i, k: ST[i] + P[i][k]
    top = dict(frm=(0, -260), s0=1.15, dur=.35, depth=0)
    low = dict(frm=(0, 400), s0=1.15, dur=.35, depth=0)
    sello = dict(s0=1.7, dur=.25, depth=0)
    izq, der = dict(frm=(-800, 0), rot0=20, dur=.4, depth=0), dict(frm=(800, 0), rot0=-20, dur=.4, depth=0)
    cam = [(0, 1, 540, 960)]
    ch = dict(bg=fondo, fs=.70, dy=400, cam=cam)
    lado = dict(fs=.52, dx=300, dy=440, cam=cam)
    g1, g2, t1, t2 = p(3, "g1"), p(3, "g2"), p(3, "t1"), p(3, "t2")
    jer = lambda n, w: cutout(n + ".png", w)
    s0 = p(0, "llego") - .1
    shots = [
        dict(t0=0, t1=s0, pose="piensa", **{**lado, "bg": puerta(lambda t: 1 - smooth(1.1, 2.2, t), lambda t: "90", cabina)}, els=[
            El(BL("¿QUÉ PASÓ EN", 150, sy=1.0), 540, 140, -1, depth=0), El(BIG("ESTE ELEVADOR?", 200, gold=True, sy=1.0), 540, 335, -1, depth=0)]),
        dict(t0=s0, t1=B - .1, pose="sorpresa", **ch, els=[
            El(BL("¡YA ERA OTRO", 290, sy=1.0), 540, 330, s0 + .25, **top), El(BIG("CAMPEÓN!", 380, gold=True, sy=1.0), 540, 680, p(0, "otro"), **sello),
            El(copa(300), 170, 1060, s0 + .4, **izq, rot=-8, float_=6), El(copa(300), 915, 1060, s0 + .5, **der, rot=8, float_=6)]),
        dict(t0=B - .1, t1=C - .1, pose="piensa", **ch, els=[
            El(cinta("final de la Champions", 92), 540, 250, B, **top), El(BIG("1999", 420, gold=True, sy=1.0), 540, 560, B + .5, t1=p(1, "min") - .05, **sello),
            El(BIG("MINUTO 90", 300, sy=1.0), 540, 460, p(1, "min"), **sello),
            El(marcador(0, 1, "90:00"), 540, 830, p(1, "bayern") - .1, **low)]),
        dict(t0=C - .1, t1=D - .1, pose="guino", **{**lado, "bg": tiro(C, D + .3)}, els=[
            El(cinta("el presidente de la UEFA baja", 66), 540, 230, C, t1=p(2, "que") - .05, **top),
            El(nota(), 250, 640, C + .5, **izq, float_=16), El(nota(), 850, 760, C + .9, **der, float_=16), El(nota(), 220, 980, C + 1.4, **izq, float_=16),
            El(BL("¿QUÉ PODÍA PASAR?", 260, sy=1.0), 540, 260, p(2, "que"), **top)]),
        dict(t0=D - .1, t1=t2 - .2, pose="sorpresa", **{**lado, "fs": .46, "dx": 330, "dy": 500, "bg": cancha([(t1, g1, 0)])}, els=[
            El(marcador(0, 1, "90+1"), 540, 300, D - .1, t1=g1 + .05, depth=0, dur=.05), El(marcador(1, 1, "90+1"), 540, 300, g1, depth=0, s0=1.15, dur=.25),
            El(mini(), 210, 1510, D + .25, **izq, float_=5), El(nota(), 385, 1340, D + .8, **low, float_=12),
            El(BIG("¡GOL!", 400, gold=True, sy=1.0), 540, 730, g1 + .35, **sello)]),
        dict(t0=t2 - .2, t1=E - .1, pose="sorpresa", **{**lado, "fs": .46, "dx": 330, "dy": 500, "bg": cancha([(t2, g2, 0)])}, els=[
            El(marcador(1, 1, "90+3"), 540, 300, t2 - .2, t1=g2 + .05, depth=0, dur=.05), El(marcador(2, 1, "90+3"), 540, 300, g2, depth=0, s0=1.15, dur=.25),
            El(mini(), 210, 1510, t2 - .2, depth=0, dur=.05, float_=5), El(nota(), 385, 1340, t2 + .1, **low, float_=12),
            El(BIG("¡OTRO GOL!", 300, gold=True, sy=1.0), 540, 730, g2 + .35, **sello)]),
        dict(t0=E - .1, t1=p(4, "gan") - .1, pose=None, **{**lado, "bg": puerta(lambda t: smooth(E + .1, E + .8, t), lambda t: "¿?", _duda)}, els=[
            El(BL("NO ENTIENDE", 230, sy=1.0), 540, 270, E + .9, **top)]),
        dict(t0=p(4, "gan") - .1, t1=G - .1, pose="sorpresa", fs=.50, dx=0, dy=530, cam=cam, bg=fiesta((p(4, "gan") - .2, p(4, "perd") - .1)), els=[
            El(BL("GANADORES", 150, 480, sy=1.0), 270, 390, p(4, "gan") - .05, **top), El(badge("LLORANDO", 360, 110, 84), 270, 570, p(4, "gan") + .7, **sello),
            El(BL("PERDEDORES", 150, 480, sy=1.0), 812, 390, p(4, "perd") - .05, **top), El(badge("BAILANDO", 360, 110, 84), 812, 570, p(4, "perd") + .7, **sello),
            El(cinta("así lo contó él: Lennart Johansson", 50), 540, 245, p(4, "gan") + .2, **top)]),
        dict(t0=G - .1, t1=p(5, "cierre") - .1, pose="saluda", **ch, els=[
            El(cinta("la jersey de esa temporada", 70), 540, 220, G, **top), El(jer("u_frente", 860), 540, 650, G + .05, **low, float_=6),
            El(BIG("98/99", 300, gold=True, sy=1.0), 540, 1085, G + .6, **sello)]),
        dict(t0=p(5, "cierre") - .1, t1=p(5, "siete") - .15, pose="guino", **ch, els=[
            El(BL("CIERRE EN EL CUELLO", 220, sy=1.0), 540, 270, p(5, "cierre") - .05, **top),
            El(detalle("u_det2.jpg", 900, 620, z=1.02), 540, 720, p(5, "cierre"), **der)]),
        dict(t0=p(5, "siete") - .15, t1=I - .1, pose="sorpresa", **ch, els=[
            El(jer("u_espalda", 880), 540, 765, p(5, "siete") - .1, **izq, float_=6), El(BIG("EL 7 DE BECKHAM", 260, gold=True, sy=1.0), 540, 250, p(5, "siete"), **top)]),
        dict(t0=I - .1, t1=fin, pose="guino", **ch, els=[
            El(BL("MÁNDASELO AL QUE", 250, sy=1.0), 540, 270, I, **top), El(BIG("SE VA ANTES", 330, gold=True, sy=1.0), 540, 530, p(6, "va") - .1, **sello),
            El(BL("DE QUE ACABE EL PARTIDO", 210, sy=1.0), 540, 770, p(6, "va") + .7, **low),
            El(jer("u_frente", 420), 185, 1180, I + .3, **izq, rot=-6, float_=6), El(jer("u_espalda", 420), 900, 1180, I + .45, **der, rot=6, float_=6),
            El(badge("footballfrenzyshop.store", 740, 104, 62), 540, 1640, p(6, "va") + 1.0, **low)]),
    ]
    cues = [(x["t0"] - .1, "whoosh") for x in shots[1:]] + [(.05, "ding"), (C + .05, "ding"), (E + .05, "ding"), (g1, "gol"), (g2, "gol")]
    cues += [(t, "hit") for t in (2.2, p(0, "otro"), p(1, "min"), g1, g2, p(5, "siete"), p(6, "va") - .1)]
    return shots, list(zip(ST, wavs)), cues, fin, env


def _duda(c, t):
    fiesta((0, 0))(t)
    c[:] = cv2.GaussianBlur(_c["fie"], (0, 0), 9)
    pega(c, mono("duda", cuadro(t, .6)), 540, 1150, 1.12)
    im = word_q()
    pega(c, im, 330, 760 + 12 * np.sin(t * 4), 1, -12)
    pega(c, im, 760, 790 + 12 * np.sin(t * 4 + 1.5), 1, 12)


def word_q():
    if "q" not in _c:
        _c["q"] = BIG("?", 230, gold=True, sy=1.0)
    return _c["q"]


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.35, .92)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 8)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/elevador", exist_ok=True)
        import elevador
        K.make(elevador.escenas, HERE + "out/elevador/el-elevador-1999.mp4", mus=elevador.musica)
