"""Prueba del estilo "póster en movimiento" (motor en poster.py): "Una para ti, otra para tu papá, y la tercera es gratis".
Jerseys de la tienda a $800: México dorada 2025, Francia 98 Zidane y Argentina 2006. 3x2 hasta el 25 ene 2027.
Uso: python3 poster3x2.py [--hoja t1,t2,...]   (la voz sale de datos.py --voz poster3x2)
"""
import os
import sys
import numpy as np
import frenzy as fz
import poster as M

V = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/") + "poster3x2/"
ST = (.4, 2.55, 5.15, 7.2, 10.0)            # inicio de cada frase
P = [(0.0, 0.42, 0.56, 0.74), (0.0, 0.4, 0.92, 1.06), (0.0, 0.2, 0.28), (0.0, 0.22, 0.68, 0.9), (0.0, 0.32, 0.58, 0.92, 1.32)]   # segundo de cada palabra
FIN = 13.6


def escenas():
    env = np.zeros(int(FIN * M.FPS) + 2, np.float32)
    wavs = [V + f"l{i}.wav" for i in range(5)]
    for t0, w in zip(ST, wavs):
        if os.path.exists(w):
            e = fz.envelope(w, M.FPS)
            i = int(t0 * M.FPS)
            env[i:i + len(e)] = np.maximum(env[i:i + len(e)], e[:len(env) - i])
    T = [[a + x for x in p] for a, p in zip(ST, P)]
    D = (540, 1090, 400)
    A, B, C, G, F = [-.5] + [x - .4 for x in ST[1:]]
    ps = [
        dict(t0=A, bg="crema", disco=D, cosas=[("mex_gold", 540, 1110, 800, -5, .15, T[0][3])],
             txt=[(430, [("Una", T[0][0]), ("es", T[0][1])], 104, 300), (580, [("para", T[0][2]), ("ti.", T[0][3])], 180, 700)]),
        dict(t0=B, bg="negro", disco=D, cambio=(-1, 0), cosas=[("zidane98", 540, 1110, 800, 5, .15, T[1][3])],
             txt=[(430, [("Otra,", T[1][0]), ("para", T[1][1])], 104, 300), (580, [("tu", T[1][2]), ("papá.", T[1][3])], 180, 700)]),
        dict(t0=C, bg="crema", disco=(540, 1110, 400), cambio=(0, -1), pose="piensa", frenzy=(540, 1370, .70),
             txt=[(430, [("¿Y", T[2][0]), ("la", T[2][1])], 104, 300), (580, [("tercera?", T[2][2])], 180, 700)]),
        dict(t0=G, bg="rojo", disco=D, cambio="circulo", cosas=[("arg06", 540, 1110, 800, -5, .2, T[3][3])],
             txt=[(430, [("La", T[3][0]), ("tercera", T[3][1]), ("es", T[3][2])], 104, 300), (590, [("¡gratis!", T[3][3])], 230, 800)]),
        dict(t0=F, bg="crema", cambio=(-1, 0), limpio=True, gigante=("3x2", 440, 1330, T[4][0]), cgig=M.NEGRO,
             cosas=[("zidane98", 262, 860, 420, 8, .15, 0, (-600, 0)), ("arg06", 818, 860, 420, -8, .25, 0, (600, 0)),
                    ("mex_gold", 540, 900, 500, 0, .35, 0)],
             txt=[(400, [("Llevas", T[4][0]), ("tres,", T[4][1])], 104, 300), (550, [("pagas", T[4][3]), ("dos.", T[4][4])], 180, 700, M.ROJO),
                  (1540, [("Hasta el 25 de enero", T[4][4] + .5)], 58, 600), (1610, [("footballfrenzyshop.store", T[4][4] + .7)], 50, 400)]),
    ]
    cues = [(p["t0"] - .02, "whoosh") for p in ps[1:]] + [(T[3][3], "hit")]
    return ps, list(zip(ST, wavs)), cues, FIN, env


if __name__ == "__main__":
    if "--hoja" in sys.argv:
        M.hoja("poster3x2", list(map(float, sys.argv[-1].split(","))), "/tmp/claude-0/s/663685939626/scratchpad/col/hoja.jpg")
    else:
        M.video("poster3x2", M.HERE + "out/poster/poster-3x2.mp4")
