"""Agrega la voz clonada del dueño (Chatterbox multilingüe, licencia MIT, corre local en CPU) a la serie
"DÍA X de 12". Cada escena se narra con el texto exacto de sus subtítulos y se coloca cuando aparece.

Necesita: el entorno con chatterbox-tts y la muestra limpia de voz (REF). La muestra NO se guarda en el repo.
Uso: python tiktok_voz.py dia1 [dia2 ...]
"""
import os
import re
import subprocess
import sys

import torch
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, HERE)
import tiktok_serie as ts  # noqa: E402

REF = os.environ.get("VOZ_REF", "/tmp/claude-0/s/663685939626/scratchpad/voz/ref.wav")
TMP = os.environ.get("VOZ_TMP", "/tmp/claude-0/s/663685939626/scratchpad/voz/")
OUT = HERE + "out/tiktok_serie_voz/"

# Cómo se dicen en voz alta los números de los subtítulos
SAY = {
    "17/18": "diecisiete dieciocho", "99/00": "noventa y nueve dos mil", "09/10": "cero nueve diez",
    "14/15": "catorce quince", "06/07": "cero seis cero siete", "26/27": "veintiséis veintisiete",
    "2018": "dos mil dieciocho", "2026": "dos mil veintiséis", "$800": "ochocientos pesos",
    "$1,500": "mil quinientos pesos", "$500": "quinientos pesos", "110": "ciento diez", "22": "veintidós", "12": "doce", "10": "diez", "9": "nueve", "7": "siete",
    "3": "tres", "1": "uno", "2": "dos", "4": "cuatro", "5": "cinco", "6": "seis", "8": "ocho", "11": "once", "hp": "a ache pe", "FMF": "efe eme efe", "ACNUR": "acnur",
}


def speak(s):
    for k in sorted(SAY, key=len, reverse=True):
        s = re.sub(r"(?<![\w/$])" + re.escape(k) + r"(?![\w/])", SAY[k], s)
    return s


def lines(ep):
    """(duración, texto) por escena, igual que build() en tiktok_serie.py."""
    n = ep["n"]
    sc = [(2.4, " ".join(ep["hook"])), (2.0, f"Día {n} de 12. Jerseys legendarios."),
          (2.4, ", ".join(ep["reveal"]))]
    sc += [(2.4, " ".join(d[2])) for d in ep["details"]]
    sc += [(2.4, ", ".join(ep["back"][1])), (2.4, " ".join(ep["story"])),
           (3.2, "$800, envío gratis, link en el perfil."), (2.2, "¿Te la pondrías?")]
    sc += [(2.8, "Mañana...")] if ep["nxt"] else [(3.6, "12 jerseys legendarios. ¿Cuál fue tu favorita?")]
    return [(d, speak(t[0].upper() + t[1:])) for d, t in sc]


def trim(wav, sr):
    """Quita silencio al inicio y final."""
    a = wav.abs().squeeze(0)
    idx = (a > 0.02).nonzero()
    if len(idx) == 0:
        return wav
    s, e = max(0, idx[0].item() - int(0.03 * sr)), min(len(a), idx[-1].item() + int(0.08 * sr))
    return wav[:, s:e]


def load():
    torch.manual_seed(7)
    return ChatterboxMultilingualTTS.from_pretrained(device="cpu")


def narrate(m, name, sc, vid, out):
    """sc = [(duración de escena, texto)]; coloca cada frase al inicio de su escena y mezcla con el video."""
    os.makedirs(TMP, exist_ok=True)
    sr = m.sr
    total = sum(d for d, _ in sc)
    track = torch.zeros(1, int((total + 0.5) * sr))
    t0, end = 0.0, 0.0
    for i, (d, txt) in enumerate(sc):
        fit = d - 0.12
        w = None
        for _ in range(3):  # hasta 3 tomas: se queda la más corta (las largas traen pausas raras)
            t = trim(m.generate(txt, language_id="es", audio_prompt_path=REF,
                                exaggeration=0.6, cfg_weight=0.5, temperature=0.7), sr)
            if w is None or t.shape[1] < w.shape[1]:
                w = t
            if w.shape[1] / sr <= fit * 1.1:
                break
        # recorta pausas internas largas (>0.25 s) y, si aún no cabe, acelera hasta 1.3x
        p = f"{TMP}{name}_{i}.wav"
        ta.save(p, w, sr)
        q = p.replace(".wav", "_f.wav")
        sil = "silenceremove=stop_periods=-1:stop_duration=0.25:stop_threshold=-42dB"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-af", sil, q], check=True)
        w, _ = ta.load(q)
        dur = w.shape[1] / sr
        if dur > fit:
            tempo = min(1.3, dur / fit)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-af", f"{sil},atempo={tempo:.3f}", q], check=True)
            w, _ = ta.load(q)
            dur = w.shape[1] / sr
        print(f"{name} {i:2d} {d:.1f}s voz {dur:.2f}s  {txt}")
        start = max(t0 + 0.06, end + 0.08)  # nunca se enciman dos frases
        end = start + dur
        s = int(start * sr)
        e = min(track.shape[1], s + w.shape[1])
        track[:, s:e] += w[:, : e - s]
        t0 += d
    wav = f"{TMP}{name}_voz.wav"
    ta.save(wav, track, sr)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", wav,
                    "-af", "loudnorm=I=-14:TP=-1.5", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print("ok", name)


def main(names):
    m = load()
    for name in names:
        narrate(m, name, lines(ts.EPS[name]), f"{HERE}out/tiktok_serie/tiktok-serie-{name}.mp4",
                f"{OUT}tiktok-serie-{name}-voz.mp4")


if __name__ == "__main__":
    main(sys.argv[1:] or list(ts.EPS))
