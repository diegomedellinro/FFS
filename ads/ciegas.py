"""Reel "Ranking a ciegas" con Frenzy (29 dic 2026): acomoda 5 jerseys del 1 al 5 sin saber cuál sigue y la última, la mejor, le queda en el 5.

Formato de reto (blind ranking); jerseys, tablero, guion y música propios. Para otra ronda: cambiar JER, las frases de voz y los tiempos P.
JER = (recorte en src/, nombre, lugar que le toca). Voz: $FRENZY_VOZ/ciegas/l0..l6.
Uso: python3 ciegas.py [--hoja | --hoja 1,2,3]
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
import kinetic as K
from kinetic import El, F, badge, cutout, FPS, HERE, W, H
from messi import fit
from madrid import cinta
from pauta3x2 import BLA, fondo
import tipos
from tipos import dur
import frenzy as fz

V = tipos.V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "ciegas/"
JER = [("ciegas_chelsea.png", "CHELSEA 2012", 1), ("ciegas_santos.png", "SANTOS · NEYMAR", 3), ("ciegas_united.png", "UNITED 98/99", 2),
       ("ciegas_toluca.png", "TOLUCA 99/00", 4), ("fcb_0809_home.png", "BARCELONA 08/09", 5)]
# por frase: rev = se descubre la jersey, pon = dice el lugar
P = [dict(cinco=2.0, sale=2.74), dict(rev=.0, frase=1.62, pon=2.55), dict(rev=.0, frase=1.22, pon=1.85), dict(rev=.0, frase=1.8, pon=2.8),
     dict(rev=.0, pon=2.35, perd=3.3), dict(rev=1.38, bar=2.4, pon=3.6), dict(com=1.76, uno=2.8)]
CX, CY = 690, 800                               # centro de la jersey grande
SX, SY0, SH_, SW = 36, 318, 222, 292            # tablero: 5 lugares a la izquierda
ORO, ROJO = (255, 208, 60), (226, 26, 40)
_c = {}
T = {}


def BIG(txt, size, w=640, **k):
    return fit(K.BIG(txt, size, **k), w)


def BL(txt, size, w=640, **k):
    return fit(BLA(txt, size, **k), w)


def silueta(s):
    q = s.copy()
    a = q[..., 3].astype(np.float32)
    borde = np.clip(cv2.GaussianBlur(a, (0, 0), 9) - a * .2, 0, 255)
    q[..., :3] = 14
    q[..., 0] = np.clip(14 + (a > 200) * (255 - cv2.erode(a, np.ones((9, 9)))) * .8, 0, 255)
    q[..., 3] = np.maximum(a, borde * .5).astype(np.uint8)
    return q


def ranura(n, estado, mal=False):
    """estado 0 vacía, 1 ocupada."""
    im = Image.new("RGBA", (SW, SH_ - 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = ROJO if mal else ORO
    d.rounded_rectangle([3, 3, SW - 4, SH_ - 16], 26, fill=(24, 14, 18, 235) if not estado else (70, 10, 16, 245) if mal else (58, 44, 8, 245),
                        outline=c + (255,) if estado else (120, 96, 102, 255), width=6)
    d.text((56, (SH_ - 12) / 2 - 4), str(n), font=F("Anton.ttf", 112), fill=c if estado else (190, 176, 180), anchor="mm")
    return np.array(im)


def tablero(t):
    if not _c:
        for i, (f, _, n) in enumerate(JER):
            g = cutout(f, 600)
            _c[i] = g
            _c["s", i] = silueta(g)
            _c["m", i] = cv2.resize(g, None, fx=.29, fy=.29, interpolation=cv2.INTER_AREA)
        for n in range(1, 6):
            _c["r", n, 0], _c["r", n, 1], _c["r", n, 2] = ranura(n, 0), ranura(n, 1), ranura(n, 1, True)
        _c["?"] = K.BIG("?", 420)
    c = fondo(t)
    puestas = {JER[i][2]: i for i in range(5) if t >= T["pon"][i] + .42}
    for n in range(1, 6):
        y = SY0 + (n - .5) * SH_
        x = SX + SW / 2 + 60 * (1 - K.ease(np.clip((t - .10 * n + .6) / .4, 0, 1))) * -8
        i = puestas.get(n)
        mal = n == 5 and i is not None
        z = 1.0
        if i is not None:
            q = t - T["pon"][i] - .42
            z = 1 + .16 * np.exp(-q * 7) * np.cos(q * 18)
            if mal:
                x += 7 * np.sin(t * 34) * np.exp(-q * 1.6)
        # el lugar que falta parpadea cuando ya solo queda uno
        solo = n == 5 and i is None and t > T["pon"][3] + .6
        K.blit(c, _c["r", n, 2 if mal or (solo and int(t * 5) % 2) else 1 if i is not None else 0], x, y, z)
        if i is not None:
            K.blit(c, _c["m", i], x + 58, y, z)
    ac = next((i for i in range(5) if t < T["pon"][i] + .42), None)      # jersey en juego
    if ac is None or t < T["ini"]:
        return c
    rev, pon = T["rev"][ac], T["pon"][ac]
    if t < rev:                                  # silueta con signo
        q = max(0, 1 - (rev - t) / .9)
        tm = (6 + 14 * q) * np.sin(t * 40) * (1 if ac == 4 else .25)
        ent = K.back(min(1, (t - max(T["ini"], T["pon"][ac - 1] + .42 if ac else 0)) / .35))
        K.blit(c, _c["s", ac], CX + tm, CY, max(.05, ent) * (1 + .015 * np.sin(t * 6)))
        K.blit(c, _c["?"], CX + tm, CY + 10, max(.05, ent) * (.92 + .06 * np.sin(t * 6)))
    elif t < pon:
        q = t - rev
        z = 1 + .28 * np.exp(-q * 8) * np.cos(q * 14)
        K.blit(c, _c[ac], CX, CY + 6 * np.sin(q * 2.6), z, 2.2 * np.sin(q * 2))
        if q < .22:
            c += (1 - q / .22) * 190
    else:                                        # vuela a su lugar
        u = K.ease((t - pon) / .42)
        x1, y1 = SX + SW / 2 + 58, SY0 + (JER[ac][2] - .5) * SH_
        K.blit(c, _c[ac], CX + (x1 - CX) * u, CY + (y1 - CY) * u - 120 * np.sin(np.pi * u), 1 - .71 * u, -20 * np.sin(np.pi * u))
    return np.clip(c, 0, 255)


# ------------------------------------------------------------ sonidos y música propios
_sfx = K.sfx


def sfx(kind, sr=24000):
    if kind == "ding":                           # lugar ocupado
        t = np.arange(int(.9 * sr)) / sr
        return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((988, 7, .10), (1319, 6, .10), (2637, 14, .03)))
    if kind == "redoble":
        n = int(1.5 * sr)
        t = np.arange(n) / sr
        r = np.random.default_rng(3).standard_normal(n)
        r = r - np.convolve(r, np.ones(10) / 10, "same")
        return r * (.4 + .6 * np.maximum(0, np.sin(2 * np.pi * 14 * t)) ** 3) * (.15 + .85 * t / 1.5) ** 1.5 * .11
    if kind == "trombon":                        # "uá uá uá uáaa"
        o = np.zeros(int(2.2 * sr))
        for k, (m, d) in enumerate(((58, .32), (57, .32), (56, .32), (55, 1.0))):
            t = np.arange(int(d * sr)) / sr
            f = 440 * 2 ** ((m - 69) / 12) * (1 + (.022 * np.sin(2 * np.pi * 6 * t) if k == 3 else 0))
            ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / sr
            x = sum(np.sin(h * ph) / h * (.55 + .45 * np.sin(np.pi * np.minimum(1, t / d * 1.3)) ** 2 if h > 2 else 1) for h in range(1, 9))
            i = int(k * .36 * sr)
            o[i:i + len(x)] += x * np.minimum(1, t * 40) * np.minimum(1, (d - t) * 12) * .085
        return o
    return _sfx(kind, sr)


K.sfx = sfx


def musica(total, sr=24000):
    """Programa de concursos: bajo brincón, marimba y palmas a 118 bpm en Do mayor. Se calla antes de la última y vuelve al final."""
    b = 60 / 118
    n = int(total * sr) + 3 * sr
    out = np.zeros(n)
    rng = np.random.default_rng(12)
    lin = escenas()[1]
    corte, vuelve = lin[5][0] - .15, lin[6][0] - .15

    def add(t0, x, g):
        i = int(t0 * sr)
        if 0 <= i < n:
            out[i:i + len(x)] += x[:n - i] * g

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def marimba(m, d=.5):
        t = np.arange(int(d * sr)) / sr
        f = hz(m)
        return (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .35 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 26)) * np.minimum(1, t * 700)

    def bajo(m, d):
        t = np.arange(int(d * sr)) / sr
        f = 2 * np.pi * hz(m) * t
        return np.tanh(1.6 * (np.sin(f) + .4 * np.sin(2 * f))) * np.exp(-t * 4.5) * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 40)

    def metal(ms, d):
        t = np.arange(int(d * sr)) / sr
        return sum(np.sin(2 * np.pi * hz(m) * h * t) / h for m in ms for h in range(1, 7)) * np.minimum(1, t * 60) * np.exp(-t * 7)
    t = np.arange(int(.3 * sr)) / sr
    bombo = np.sin(2 * np.pi * (52 * t + 5 * (1 - np.exp(-t * 34)))) * np.exp(-t * 13)
    rz = rng.standard_normal(int(.2 * sr))
    tn = np.arange(len(rz)) / sr
    palma = (rz - np.convolve(rz, np.ones(16) / 16, "same")) * np.exp(-tn * 26)
    hat = (rz - np.convolve(rz, np.ones(3) / 3, "same")) * np.exp(-tn * 80)
    ac = [(36, (64, 67, 72)), (33, (64, 69, 72)), (38, (65, 69, 74)), (31, (65, 71, 74))]              # C Am Dm G
    me = [(0, 79), (.75, 76), (1.5, 72), (2, 76), (2.75, 79), (3.5, 84)], [(0, 81), (.75, 76), (1.5, 72), (2, 76), (2.75, 81), (3.5, 84)], \
         [(0, 77), (.75, 81), (1.5, 86), (2, 81), (2.75, 77), (3.5, 74)], [(0, 79), (.75, 83), (1.5, 86), (2, 83), (2.75, 79), (3.5, 77)]

    def ritmo(t0, tf):
        c = 0
        while t0 < tf - .02:
            r, ch = ac[c % 4]

            def ev(q, x, g):
                if t0 + q * b < tf - .02:
                    add(t0 + q * b, x, g)
            for q in (0, 1, 2, 3):
                ev(q, bombo, .75)
            for q in (1, 3):
                ev(q, palma, .32)
            for q in np.arange(.5, 4, 1):
                ev(q, hat, .22)
            for q, u in ((0, 0), (.75, 0), (1.5, 7), (2, 12), (2.75, 7), (3.5, 5)):
                ev(q, bajo(r + u, .6 * b), .42)
            for q, m in me[c % 4]:
                ev(q, marimba(m), .34)
                if c % 8 >= 4:
                    ev(q + .25, marimba(m - 12), .18)
            for q in (1.5, 3.5):
                ev(q, metal(ch, .3), .055)
            t0 += 4 * b
            c += 1
    ritmo(0, corte)
    k = corte + .1
    while k < T["rev"][4] - .1:                  # tictac
        add(k, marimba(88, .2), .5)
        add(k + .25, marimba(83, .2), .4)
        k += .5
    ritmo(vuelve, total + 1)
    f = np.fft.rfft(out)
    fq = np.fft.rfftfreq(n, 1 / sr)
    x = np.fft.irfft(f * (.6 + 1.5 / (1 + (240 / np.maximum(fq, 1)) ** 4)), n)
    x = np.tanh(x / np.percentile(np.abs(x), 99.6))
    return x / np.abs(x).max()


# ------------------------------------------------------------ tomas
def escenas():
    N = 7
    wavs = [V + f"l{i}.wav" for i in range(N)]
    gap = (.75, .95, .95, .95, .9, 1.7)
    ST = [.12]
    for i, g in enumerate(gap):
        ST.append(round(ST[-1] + dur(i) + g, 2))
    fin = ST[-1] + dur(N - 1) + 1.7
    env = np.zeros(int(fin * FPS) + 2, np.float32)
    for t0, w in zip(ST, wavs):
        e = fz.envelope(w, FPS)
        i = int(t0 * FPS)
        env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    T.update(ini=0, rev=[ST[i + 1] + P[i + 1]["rev"] - .08 for i in range(5)], pon=[ST[i + 1] + P[i + 1]["pon"] for i in range(5)])

    def p(i, k):
        return ST[i] + P[i][k]
    ar = dict(frm=(0, -200), s0=1.15, dur=.28, depth=0)
    ab = dict(frm=(0, 220), s0=1.15, dur=.28, depth=0)
    tit = El(cinta("ranking a ciegas", 84), 540, 190, -1, depth=0)
    YN, YV = 405, 1255                           # nombre arriba, veredicto abajo de la jersey

    def sh(t0, t1, pose, els, **kw):
        return dict(t0=t0, t1=t1, pose=pose, cam=[(0, 1, 540, 960)], bg=tablero, els=[tit] + els, **{**dict(fs=.46, dy=400, dx=130), **kw})
    R, Q = T["rev"], T["pon"]

    def nom(i, t0, **k):
        return El(BL(JER[i][1], 210), CX, YN, t0, **{**ar, **k})

    def frase(txt, t0, t1=99, gold=False):
        return El(BIG(txt, 250, gold=gold), CX, YV, t0, t1=t1, **ab)
    shots = [sh(0, p(0, "sale") - .1, "saluda", [El(BL("5 JERSEYS", 260), CX, YN + 8, -1, depth=0),
                                                 El(BIG("¿CUÁL SIGUE?", 230, gold=True), CX, YV, p(0, "cinco"), **ab)]),
             sh(p(0, "sale") - .1, R[0], "piensa", [El(BL("¿QUÉ PUEDE", 230), CX, YN, p(0, "sale"), **ar),
                                                         El(BIG("SALIR MAL?", 260), CX, YV, p(0, "sale") + .3, **ab)])]
    veredicto = ["¡AL NÚMERO 1!", "AL NÚMERO 3", "AL NÚMERO 2", "AL NÚMERO 4"]
    fr = ["¡CAMPEÓN DE EUROPA!", "¡QUÉ JOYA!", "¡EL TRIPLETE!", None]
    for i in range(4):
        fin_i = R[i + 1] if i < 3 else ST[5] - .1
        els = [nom(i, R[i] + .05, t1=Q[i] + .3)]
        if fr[i]:
            els.append(frase(fr[i], p(i + 1, "frase") - .08, Q[i] - .1))
        shots.append(sh(R[i], Q[i] - .1, "sorpresa" if i in (0, 2) else "guino", els))
        els = [nom(i, -1, t1=Q[i] + .3), frase(veredicto[i], Q[i] - .06, gold=True)]
        if i == 3:
            els[1].t1 = p(4, "perd") - .05
            els.append(El(BIG("PERDÓN, TOLUCA", 230), CX, YV, p(4, "perd"), **ab))
        shots.append(sh(Q[i] - .1, fin_i, ("guino", "saluda", "guino", "piensa")[i], els))
    shots += [
        sh(ST[5] - .1, R[4], "piensa", [El(BL("LA ÚLTIMA ES...", 240, sy=1.1), CX, YN, ST[5], **ar)]),
        sh(R[4], Q[4] - .1, "sorpresa", [El(BIG("¡NO PUEDE SER!", 230), CX, YN, R[4] + .05, t1=p(5, "bar") - .1, **ar), nom(4, p(5, "bar") - .05),
                                         El(BIG("¡LA DE MESSI!", 250, gold=True), CX, YV, p(5, "bar") + .5, **ab)]),
        sh(Q[4] - .1, ST[6] - .1, "sorpresa", [El(BIG("¡SOLO QUEDA", 260), CX, 560, Q[4] - .05, **ar), El(BIG("EL 5!", 520, w=520), CX, 860, Q[4] + .3, **ab)]),
        sh(ST[6] - .1, fin, "saluda", [
            El(BL("¿Y TU", 330), CX, 440, ST[6], **ar), El(BIG("RANKING?", 330, gold=True), CX, 720, ST[6] + .25, **ar),
            El(badge("COMENTA DEL 1 AL 5", 620, 118, 74), CX, 980, p(6, "com"), frm=(700, 0), dur=.35, depth=0),
            El(badge("footballfrenzyshop.store", 620, 96, 56), CX, 1115, p(6, "com") + .25, frm=(700, 0), dur=.35, depth=0)])]
    cues = [(t - .02, "pop") for t in R] + [(t + .40, "ding") for t in Q[:4]] + [(t - .05, "whoosh") for t in Q]
    cues += [(R[4] - 1.45, "redoble"), (R[4], "hit"), (Q[4] + .40, "hit"), (ST[5] + dur(5) + .0, "trombon"), (p(6, "com"), "pop")]
    return shots, list(zip(ST, wavs)), cues, fin, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        s, _, _, fin, env = escenas()
        a = sys.argv[-1]
        ts = [x["t0"] + f * (x["t1"] - x["t0"]) for x in s for f in (.35, .9)] if a == "--hoja" else [float(x) for x in a.split(",")]
        ims = [cv2.resize(K.render(s, t, int(t * FPS), env), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 8)
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(V + "hoja.jpg")
        print(len(s), "tomas", round(fin, 1), "s")
    else:
        os.makedirs(HERE + "out/ciegas", exist_ok=True)
        import ciegas
        K.make(ciegas.escenas, HERE + "out/ciegas/ranking-a-ciegas-frenzy.mp4")
