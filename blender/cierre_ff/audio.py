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
def room(x):
    for d, g in [(.023, .2), (.041, .14), (.067, .1), (.103, .06)]: x[int(d * SR):] += g * filt(x, 1400)[:-int(d * SR)]
    return x
def bounce(v):
    t = span(.7); body = np.sin(TAU * (88 * t + 95 * .02 * (1 - np.exp(-t / .02)))) * np.exp(-t * 14)
    air = sum(a * np.sin(TAU * f * t + a) * np.exp(-t * k) for f, a, k in [(236, .45, 26), (392, .25, 40), (930, .1, 70)])
    return room((body + air + v * filt(rng.standard_normal(len(t)), (600, 1800 + 2200 * v), 'band') * np.exp(-t * 150)) * np.minimum(t / .0012, 1))
def buzz(d, k):
    t = span(d); s = sum(np.sin(TAU * 120 * h * t) / h for h in range(1, 16)) + .3 * filt(rng.standard_normal(len(t)), 2500, 'high')
    return filt(s, 3200) * np.exp(-t * k) * np.minimum(t / .002, 1)
def ignite():
    t = span(1.63); env = np.minimum(t / .02, 1) * np.minimum((1.63 - t) / .45, 1)
    chord = sum(np.sin(TAU * 440 * 2 ** ((m - 69 + c) / 12) * t) for m in (45, 52, 57, 61, 64, 69) for c in (-.05, .05)) * np.exp(-.7 * t) / 6
    return room((chord + 1.1 * np.sin(TAU * (46 * t + 40 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-4 * t) + .035 * buzz(1.63, .8)) * env)
# golpe (s), fuerza relativa, paneo
for t0, v, pan in [(10 / 30, 1, .44), (24 / 30, .7, .48), (33 / 30, .45, .5)]: put(bounce(v), t0, 1.05 * v ** .7, pan); put(buzz(.16, 26), t0, .1)
put(buzz(.05, 20), 38 / 30, .16); put(ignite(), 41 / 30, .8)
mix = np.tanh(1.7 * mix); peak = float(np.max(np.abs(mix)))
assert np.isfinite(peak) and peak > 1e-3 and mix.shape == (2, N_SAMPLES)
wavfile.write('build/audio.wav', SR, (mix.T / peak * .68 * 32767).astype(np.int16))
