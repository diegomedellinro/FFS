import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
DUR = 3; SR = 44100; TAU = 2 * np.pi; N_SAMPLES = int(round(DUR * SR)); rng = np.random.default_rng(7)
span = lambda d: np.arange(int(round(d * SR))) / SR
def filt(x, fc, btype='low'): return lfilter(*butter(2, np.array(fc) / (0.5 * SR), btype=btype), x)
mix = np.zeros((2, N_SAMPLES))
def put(x, t0, g=1, pan=0.5):
    i = max(0, int(round(t0 * SR))); n = max(0, min(len(x), N_SAMPLES - i))
    if n: mix[0, i:i+n] += x[:n] * g * (1 - pan); mix[1, i:i+n] += x[:n] * g * pan
def bounce(v):
    t = span(.6); rubber = np.sin(TAU * (105 * t + 85 * .022 * (1 - np.exp(-t / .022)))) * np.exp(-t * 17)
    wood = sum(a * np.sin(TAU * f * t + p) * np.exp(-t * k) for f, a, k, p in [(218, .5, 24, 0), (437, .34, 38, 1), (791, .2, 60, 2), (1310, .1, 95, 3)])
    slap = filt(rng.standard_normal(len(t)), (500, 1500 + 2500 * v), 'band') * np.exp(-t * 170)
    x = (rubber + wood + 1.1 * v * slap) * np.minimum(t / .0012, 1)
    for d, g in [(.017, .16), (.031, .1), (.053, .06)]: x[int(d * SR):] += g * filt(x, 1800)[:-int(d * SR)]
    return x
# golpe (s), fuerza = velocidad de impacto relativa, paneo
for t0, v, pan in [(15 / 30, 1, .46), (33 / 30, .6, .5), (43 / 30, .33, .53)]: put(bounce(v), t0, 1.25 * v ** .8, pan)
peak = float(np.max(np.abs(mix)))
assert np.isfinite(peak) and peak > 1e-3 and mix.shape == (2, N_SAMPLES)
wavfile.write('build/audio.wav', SR, (mix.T / peak * .88 * 32767).astype(np.int16))
