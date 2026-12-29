"""Reel "Éramos felices y no lo sabíamos" (Milan 06/07), sin Frenzy y sin voz: textos al ritmo de una música propia (100 bpm).
python3 felices.py video.mp4 --hoja | python3 felices.py video.mp4  -> out/felices/felices.mp4 (después: cierre.py)
El video de fondo no se sube al repo. Recortes: src/milan0607_{frente,espalda}.png"""
import os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
from PIL import Image
import generar_ads as g
W, H, FPS, B = 1080, 1920, 30, .6
DUR = 18.6
OUT = g.HERE + "out/felices/"
VID = sys.argv[1]
RED, WHITE, CREMA = (232, 24, 34), (255, 255, 255), (246, 238, 226)
PF, MB, AN = "PlayfairDisplay-MediumItalic.ttf", "MontB.ttf", "Anton.ttf"
CARDS = [(3.0, "SIN", "RENTA"), (4.15, "SIN", "DEUDAS"), (5.32, "SIN", "JUNTAS"), (7.78, "SOLO", "FUTBOL"), (9.05, "Y", "KAKÁ")]
T2, T3, T4, T5 = 4 * B, 8 * B, 18 * B, 24 * B
F = []


def cargar():
    c = cv2.VideoCapture(VID)
    while True:
        ok, f = c.read()
        if not ok:
            break
        F.append(f[..., ::-1])


def ease(t, t0, d):
    x = min(1, max(0, (t - t0) / d)); return 1 - (1 - x) ** 4


@lru_cache(None)
def T(s, f, px, col, maxw=0, tr=0.0):
    im = g.text(s, f, px, col, tr)
    if maxw and im.width > maxw:
        return T(s, f, int(px * maxw / im.width), col, 0, tr)
    return np.array(im.crop(im.getbbox())).astype(np.float32)


@lru_cache(None)
def jer(n, h, borde=12):
    im = Image.open(g.SRC + f"milan0607_{n}.png").convert("RGBA")
    im = np.array(im.resize((round(im.width * h / im.height), h), Image.LANCZOS)); p = 30
    im = np.pad(im, ((p, p), (p, p), (0, 0)))
    a = im[..., 3]
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * borde + 1,) * 2)
    o = cv2.GaussianBlur(cv2.dilate((cv2.GaussianBlur(a, (0, 0), 5) > 120).astype(np.uint8) * 255, k), (0, 0), 1.6)
    e = a[..., None] / 255.
    rgb = im[..., :3] * e + np.array(CREMA) * (1 - e)
    return np.dstack([rgb, np.maximum(o, a)]).astype(np.float32)


def put(c, s, x, y, k=1., rot=0., a=1.):
    """Centra el sprite s en (x, y) con escala, giro y opacidad (c se modifica)."""
    if a <= .004:
        return
    h, w = s.shape[:2]
    if k != 1 or rot:
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, k); co, si = abs(M[0, 0]), abs(M[0, 1])
        nw, nh = int(h * si + w * co) + 2, int(h * co + w * si) + 2
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        pre = s.copy(); pre[..., :3] *= pre[..., 3:] / 255
        s = cv2.warpAffine(pre, M, (nw, nh), flags=cv2.INTER_LINEAR if k > .6 else cv2.INTER_AREA); pm = True
    else:
        pm = False
    h, w = s.shape[:2]; x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    s = s[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; al = s[..., 3:] / 255 * a; r = c[Y0:Y1, X0:X1]
    r[:] = r * (1 - al) + (s[..., :3] * a if pm else s[..., :3] * al)


def sombra(c, s, x, y, k=1., rot=0., a=.55):
    h = np.zeros_like(s); h[..., 3] = s[..., 3]
    q = cv2.copyMakeBorder(h, 40, 40, 40, 40, cv2.BORDER_CONSTANT); q = cv2.GaussianBlur(q, (0, 0), 16)
    put(c, q, x + 10, y + 20, k, rot, a)


def cam(img, k, dx=0, dy=0):
    M = np.float32([[k, 0, W / 2 * (1 - k) + dx], [0, k, H / 2 * (1 - k) + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def src(t):
    return F[min(len(F) - 1, max(0, int(round(t * 30))))]


YY = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
_x, _y = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
RAD = np.sqrt(_x ** 2 * .8 + (_y * 1.05) ** 2).astype(np.float32)[..., None]


@lru_cache(None)
def fondo(rojo):
    """Negro con brillo rojo o rojo de marca, con trama de puntos."""
    k = np.clip(1 - RAD * .85, 0, 1)
    if rojo:
        c = np.array((236, 26, 36), np.float32) * (.52 + .48 * k)
    else:
        c = np.array((8, 6, 8), np.float32) + np.array((150, 10, 18), np.float32) * k ** 1.6
    gx, gy = np.meshgrid(np.arange(W) % 27 - 13, np.arange(H) % 27 - 13)
    r = 9 * np.clip(YY[..., 0] * 1.25 - .55, 0, 1)
    d = np.clip(r - np.sqrt(gx ** 2 + gy ** 2) + .5, 0, 1)[..., None]
    return (c * (1 - .38 * d)).astype(np.float32)


@lru_cache(None)
def tira(s, px, col=WHITE, fd=RED):
    """Texto sobre una tira de color."""
    q = T(s, AN, px, col); h, w = q.shape[:2]; m = int(px * .24)
    b = np.zeros((h + 2 * m, w + 3 * m, 4), np.float32); b[...] = (*fd, 255)
    a = q[..., 3:] / 255; z = b[m:m + h, m * 3 // 2:m * 3 // 2 + w]; z[..., :3] = q[..., :3] * a + z[..., :3] * (1 - a)
    return np.pad(b, ((2, 2), (2, 2), (0, 0)))


def pop(c, s, x, y, t, t0, sh=True, desde=1.45, rot=0.):
    e = ease(t, t0, .28)
    if t < t0:
        return
    k = desde + (1 - desde) * e
    if sh:
        sombra(c, s, x, y, k, rot, .6 * e)
    put(c, s, x, y, k, rot, min(1, (t - t0) / .07 + .35))


def cinta(c, s, y, vx, t, a):
    w = s.shape[1] + 70; x = -((t * vx) % w)
    while x < W + w:
        put(c, s, x + s.shape[1] / 2, y, a=a); x += w


def cuadro(t):
    if t < T2:                                                             # 1. gancho
        k = 1.04 + .05 * t / T2 + .05 * (1 - ease(t, B * 2, .3)) * (t >= B * 2)
        c = cam(src(2.85 - t), k).astype(np.float32)      # al revés: entra completa (y evita el parpadeo del inicio)
        c *= 1 - .72 * np.clip(1 - YY / .36, 0, 1) - .25 * np.clip(YY * 3 - 2, 0, 1)
        e = .72 + .28 * ease(t, 0, .35)
        s = T("SI TE ACUERDAS", AN, 190, WHITE, 930); sombra(c, s, 540, 350); put(c, s, 540, 350, 1.12 - .12 * ease(t, 0, .35))
        pop(c, tira("DE ESTA JERSEY...", 128), 540, 545, t, B, desde=1.25, rot=1.5)
    elif t < T3:                                                           # 2. congelado con recorte
        u = t - T2; c = fondo(True).copy()
        for i, y in enumerate((330, 1600)):
            cinta(c, T("MILAN 06/07  •", AN, 150, (120, 8, 16)), y, (90, -90)[i] if i == 0 else 60, u + 5, .55)
        pop(c, T("YA TE DUELE", AN, 260, WHITE, 1000), 540, 520, t, T2, sh=False)
        dob = ease(t, T2 + 2 * B, .25)                                     # se "tuerce" en ESPALDA
        rot = -3 + 2 * np.sin(u * 2) + dob * 9 * np.exp(-(max(0, u - 2 * B)) * 2.2) * np.cos(max(0, u - 2 * B) * 17)
        s = jer("frente", 1060); k = 1.35 - .35 * ease(t, T2, .35)
        sombra(c, s, 540, 1090, k, rot); put(c, s, 540, 1090, k, rot)
        pop(c, T("LA ESPALDA", AN, 260, CREMA, 900), 540, 1450, t, T2 + 2 * B, rot=3)
    elif t < T4:                                                           # 3. lista
        i = min(4, int((t - T3) / (2 * B))); u = t - T3 - i * 2 * B; s0, a, b = CARDS[i]
        f = src(s0 + u * (.84 if i == 2 else .95))
        c = cam(cv2.resize(cv2.GaussianBlur(cv2.resize(f, (135, 240)), (0, 0), 5), (W, H)), 1.1).astype(np.float32) * .38 + np.array((26, 0, 2))
        w, h = 800, 1010; k = 1.0 + .06 * u + .22 * (1 - ease(u, 0, .3))
        x0, y0 = 540 - w // 2, 400
        card = cam(f, k)[(H - h) // 2 + (40 if i != 4 else 120):][:h, (W - w) // 2:(W + w) // 2].astype(np.float32)
        m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (44, 0), (w - 45, h - 1), 255, -1); cv2.rectangle(m, (0, 44), (w - 1, h - 45), 255, -1)
        for q in ((44, 44), (w - 45, 44), (44, h - 45), (w - 45, h - 45)):
            cv2.circle(m, q, 44, 255, -1, cv2.LINE_AA)
        s = np.dstack([card, m.astype(np.float32)]); lado = (-1) ** i
        r = lado * (1.6 + 5 * (1 - ease(u, 0, .35))); x = 540 + lado * 420 * (1 - ease(u, 0, .3))
        sombra(c, s, x, y0 + h / 2, 1, r); put(c, s, x, y0 + h / 2, 1, r)
        put(c, T("EN 2007:", MB, 62, CREMA, tr=.12), 540, 310)
        pop(c, tira(a, 92), 540, 1238, t, T3 + i * 2 * B, desde=1.2, rot=-lado * 2)
        pop(c, T(b, AN, 300, WHITE, 940), 540, 1455, t, T3 + i * 2 * B + .12, desde=1.6)
    elif t < T5:                                                           # 4. pausa nostálgica
        u = t - T4; f = cam(src(10.45 + u * .82), 1.02 + .02 * u).astype(np.float32)
        gris = f @ np.array((.3, .59, .11), np.float32); col = ease(t, T4 + 3 * B, .9)
        c = np.repeat(gris[..., None], 3, 2) * np.array((1.03, .98, .9)) * (1 - col) + f * col
        c *= (.62 + .12 * col) * np.clip(1.2 - RAD * .5, .3, 1)
        for i, (s, y) in enumerate((("ÉRAMOS", 610), ("FELICES", 885))):
            e = ease(t, T4 + .25 + i * .3, .7); q = T(s, AN, 250, WHITE, 900)
            sombra(c, q, 540, y + 50 * (1 - e), a=.7 * e); put(c, q, 540, y + 50 * (1 - e), a=e)
        q = T("y no lo sabíamos.", PF, 128, CREMA, 960); e = ease(t, T4 + 3 * B, .8)
        cor = q.copy(); cor[..., 3] *= np.clip(e * 1.3 - np.linspace(0, 1, q.shape[1]) * 1.0, 0, .25)[None] * 4
        sombra(c, cor, 540, 1125, a=.9); put(c, cor, 540, 1125)
    else:                                                                  # 5. compártelo
        u = t - T5; c = fondo(False).copy()
        cinta(c, T("ÉRAMOS FELICES  •", AN, 130, (120, 10, 18)), 1640, 70, u + 5, .5)
        e = ease(t, T5, .45); fl = np.sin(u * 2.2) * 1.2
        for n, x, sg in (("espalda", 730, 1), ("frente", 385, -1)):
            s = jer(n, 740 if n == "frente" else 690, 10); X = x + sg * 700 * (1 - e)
            sombra(c, s, X, 1220, 1, -sg * 7 + fl); put(c, s, X, 1220, 1, -sg * 7 + fl)
        pop(c, T("MÁNDASELO", AN, 270, WHITE, 960), 540, 400, t, T5)
        pop(c, T("AL AMIGO CON EL QUE", MB, 90, CREMA, 860), 540, 580, t, T5 + B, desde=1.15)
        pop(c, T("VEÍAS EL FUTBOL", AN, 200, RED, 900), 540, 720, t, T5 + 1.5 * B)
        p = ease(t, T5 + 3 * B, 1.0)                                       # avioncito de "enviar"
        if u > 3 * B:
            x, y = -60 + 900 * p, 1600 - 230 * np.sin(p * 1.5); v = np.float32([[-80, -66], [95, 0], [-80, 66], [-44, 0]])
            an = -.35; v = v @ np.array([[np.cos(an), np.sin(an)], [-np.sin(an), np.cos(an)]]) * 1.7 + (x, y)
            c = np.ascontiguousarray(c.astype(np.uint8)); cv2.fillPoly(c, [(v * 16 + (100, 160)).astype(np.int32)], (20, 0, 4), cv2.LINE_AA, 4)
            cv2.fillPoly(c, [(v * 16).astype(np.int32)], WHITE, cv2.LINE_AA, 4)
            cv2.fillPoly(c, [(v[[1, 2, 3]] * 16).astype(np.int32)], (205, 200, 205), cv2.LINE_AA, 4); c = c.astype(np.float32)
    # transición corta en cada corte: golpe de zoom con separación de color
    for tc in (T2, *[T3 + i * 2 * B for i in range(5)], T5):
        q = t - tc
        if 0 <= q < .16:
            z = 1 - q / .16; d = int(16 * z); b = c.copy()
            for kk in (1.03, 1.06, 1.09):
                b += cam(c, 1 + (kk - 1) * z * 1.5)
            c = b / 4; c[..., 0] = np.roll(c[..., 0], d, 1); c[..., 2] = np.roll(c[..., 2], -d, 1)
            c += (38 if tc in (T2, T5) else 14) * z
    rn = np.random.default_rng(int(t * FPS)); gr = cv2.resize(rn.normal(0, 5, (H // 2, W // 2)).astype(np.float32), (W, H))
    return np.clip(c + gr[..., None], 0, 255).astype(np.uint8)


def musica(sr=44100):
    """Tema propio: piano eléctrico nostálgico, 808, palmas y platillos; se queda solo el piano en la frase."""
    n = int(DUR * sr); L, R = np.zeros(n + sr * 3), np.zeros(n + sr * 3); rn = np.random.default_rng(4)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def add(t0, s, v, pan=0.):
        i = int(t0 * sr); s = s[:len(L) - i] * v; L[i:i + len(s)] += s * (1 - max(0, pan)); R[i:i + len(s)] += s * (1 + min(0, pan))

    def ep(m, d):
        x = np.arange(int((d + .9) * sr)) / sr; f = hz(m)
        s = np.sin(2 * np.pi * f * x + 1.5 * np.exp(-x * 5) * np.sin(2 * np.pi * 2 * f * x)) + .28 * np.sin(4 * np.pi * f * x) * np.exp(-x * 7)
        return s * np.exp(-x * 1.7) * np.clip(x / .006, 0, 1) * np.clip((d + .9 - x) / .3, 0, 1) * (1 + .12 * np.sin(2 * np.pi * 4.6 * x))

    def bajo(m, d):
        x = np.arange(int(d * sr)) / sr; f = hz(m) * (1 + .9 * np.exp(-x * 45))
        return np.tanh(2.1 * np.sin(2 * np.pi * np.cumsum(f) / sr)) * np.exp(-x * 1.9) * np.clip((d - x) / .05, 0, 1)

    def ruido(d, dec, lo):
        q = rn.normal(0, 1, int(d * sr)); q = q - np.convolve(q, np.ones(lo) / lo, "same"); return q * np.exp(-np.arange(len(q)) / sr * dec)

    kick = lambda: (lambda x: np.sin(2 * np.pi * (48 * x + 5.5 * (1 - np.exp(-x * 32)))) * np.exp(-x * 9))(np.arange(int(.35 * sr)) / sr)
    ac = [((53, 60, 64, 67), 29), ((55, 59, 62, 69), 31), ((52, 59, 62, 67), 28), ((57, 60, 64, 71), 33)]
    mel = {0: 76, 1.5: 74, 2: 72, 3: 67, 4: 74, 5.5: 72, 6: 71, 7: 67, 8: 71, 9.5: 72, 10: 74, 11: 79, 12: 76, 13: 72, 14: 71, 15: 69}
    tot = int(DUR / B)
    for b in range(0, tot, 2):
        ch, ba = ac[(b // 4) % 4]
        for i, m in enumerate(ch):
            add(b * B + i * .016 + (.0 if b % 4 == 0 else B / 2), ep(m, 1.1), .10, (-.4, .3, -.2, .4)[i])
    for b, m in mel.items():
        for rep in (0, 16):
            if (b + rep) * B < DUR - .5:
                add((b + rep) * B, ep(m, .8), .13, .15); add((b + rep + .75) * B, ep(m, .5), .045, -.6)
    for b in range(4, tot):
        if 18 <= b < 24:
            continue
        t = b * B; ba = ac[(b // 4) % 4][1]
        if b % 2 == 0:
            add(t, kick(), .55); add(t, bajo(ba + 12, 1.0), .26)
        else:
            add(t + B / 2, kick(), .38); add(t + B / 2, bajo(ba + 12, .3), .2)
            for d in (0, .011, .023):
                add(t + d, ruido(.2, 26, 7), .13)
        for h in ((0, .5) if b % 4 != 3 else (0, .33, .66, .83)):
            add(t + h * B, ruido(.06, 75, 3), .055 if h else .035, .3)
    for tc in (T2, T3, T5):                                                # soplido suave antes de los cortes grandes
        m = int(.45 * sr); q = rn.normal(0, 1, m); q = np.convolve(q, np.ones(12) / 12, "same") * np.linspace(0, 1, m) ** 2.5; add(tc - .45, q, .2)
    for tc in (T2, T5):
        add(tc, ruido(1.3, 3.6, 5), .06)
    x = rn.normal(0, 1, n) * .0016; cl = np.where(rn.random(n) > .99992, rn.normal(0, .06, n), 0); L[:n] += x + cl; R[:n] += x + cl
    s = np.stack([L[:n], R[:n]], 1); s = np.tanh(s * 1.25); s[-int(.35 * sr):] *= np.linspace(1, 0, int(.35 * sr))[:, None]
    return s / np.abs(s).max() * .8


def tramo(a):
    i0, i1, f = a
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264",
                          "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", f], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(cuadro(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); cv2.setNumThreads(1); cargar()
    if "--hoja" in sys.argv:
        ts = [0, 1.2, 2.3, 2.5, 4.3, 5.4, 6.6, 7.8, 9.0, 10.2, 13.9, 14.45, 16.6, 18.2]
        with Pool(4) as p:
            c = [cv2.resize(x, (360, 640), interpolation=cv2.INTER_AREA) for x in p.map(cuadro, ts)]
        cv2.imwrite(sys.argv[-1], np.vstack([np.hstack(c[:7]), np.hstack(c[7:])])[..., ::-1]); sys.exit()
    n = int(round(DUR * FPS)); q = [n * i // 4 for i in range(5)]; fs = [f"{OUT}p{i}.mp4" for i in range(4)]
    with Pool(4) as p:
        p.map(tramo, [(q[i], q[i + 1], fs[i]) for i in range(4)])
    import scipy.io.wavfile as wf
    wf.write(OUT + "m.wav", 44100, (musica() * 32767).astype(np.int16)); open(OUT + "l.txt", "w").write("".join(f"file '{f}'\n" for f in fs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", OUT + "l.txt", "-i", OUT + "m.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    OUT + "felices.mp4"], check=True)
    for f in fs + [OUT + "l.txt", OUT + "m.wav"]:
        os.remove(f)
