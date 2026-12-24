"""Voz genérica estadounidense, gratis (Kokoro, licencia Apache 2.0): no imita a nadie. Corre en un venv con kokoro-onnx y soundfile.
Modelo: github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0 (kokoro-v1.0.onnx y voices-v1.0.bin) en $KOKORO.
Uso: python voz_usa.py <carpeta de salida> [voz]   (am_michael = hombre, af_heart = mujer)
"""
import os
import sys
import numpy as np

LINEAS = ["Merry Christmas to all our fans in the United States!",
          "Thank you so much for every single order. We truly appreciate you.",
          "And our gift to you is still on!",
          "Buy three jerseys, and pay for only two.",
          "Or go bigger. Buy five, and pay for only three!",
          "Need new boots? We've got cleats, too.",
          "And shipping to the U.S. is free.",
          "Tap the link in our bio, and happy holidays from Football Frenzy Shop!"]

if __name__ == "__main__":
    import soundfile as sf
    from kokoro_onnx import Kokoro
    d, out = os.environ.get("KOKORO", "/tmp/claude-0/s/663685939626/scratchpad/usax/kok/"), sys.argv[1]
    voz = sys.argv[2] if len(sys.argv) > 2 else "am_michael"
    os.makedirs(out, exist_ok=True)
    k = Kokoro(d + "kokoro-v1.0.onnx", d + "voices-v1.0.bin")
    for i, t in enumerate(LINEAS):
        x, sr = k.create(t, voice=voz, speed=1.08, lang="en-us")
        g = 0.11 / np.sqrt((x[abs(x) > 0.02] ** 2).mean())        # todas las frases al mismo volumen
        sf.write(f"{out}/l{i}.wav", np.tanh(x * g * 1.05) / 1.05, sr)
