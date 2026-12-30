"""Cuts the sound of the siren on KrKw and BAT out of a recording of a German two-tone horn, as a loop without a seam. Needs numpy and soundfile. Writes addon/Sounds/Unimog_Siren.wav.
Recording: model/third_party/siren_workwithsounds/WWS_Policecarsiren.ogg, "WWS Policecarsiren" by Work With Sounds / Konrad Gutkowski, CC BY 4.0, https://commons.wikimedia.org/wiki/File:WWS_Policecarsiren.ogg: name them wherever the mod is published, and what was changed."""
from pathlib import Path

import numpy as np
import soundfile

HERE = Path(__file__).resolve().parent.parent
RATE, FADE, LEVEL = 48000, .04, -3      # s of overlap at the seam, dB peak
FIRST, ROUNDS = 3.0, 4      # s, where to look for the start: the horn is at full level from about 1.5 to 13 s. Rounds of low and high in the loop

x, rate = soundfile.read(HERE / "model/third_party/siren_workwithsounds/WWS_Policecarsiren.ogg"); x = x.mean(1)
n = round(len(x) * RATE / rate); spectrum = np.fft.rfft(x); wide = np.zeros(n // 2 + 1, complex); wide[:len(spectrum)] = spectrum; x = np.fft.irfft(wide, n) * n / len(x)      # 44.1 to 48 kHz
w = int(.02 * RATE); t = np.arange(w) / RATE; power = lambda f: np.array([abs(np.dot(x[i:i + w], np.exp(-2j * np.pi * f * t))) for i in range(0, n - w, w // 4)])
low = power(457) > power(606); step = w // 4; starts = [(i + 1) * step + w // 2 for i in np.nonzero(~low[:-1] & low[1:])[0]]      # where a low tone begins
starts = [s for i, s in enumerate(starts) if not i or s - starts[i - 1] > .5 * RATE]
a = next(s for s in starts if s > FIRST * RATE); b = starts[starts.index(a) + ROUNDS]; f = int(FADE * RATE)
fit = lambda k: np.corrcoef(x[a - f:a], x[k - f:k])[0, 1]; b = max(range(b - 600, b + 600), key=fit)      # end where the waves lie on each other
loop = x[a:b].copy(); up = np.sin(np.linspace(0, np.pi / 2, f)) ** 2; loop[-f:] = loop[-f:] * (1 - up) + x[a - f:a] * up
loop *= 10 ** (LEVEL / 20) / np.abs(loop).max(); out = HERE / "addon/Sounds/Unimog_Siren.wav"; soundfile.write(out, loop, RATE, "PCM_16")
print("wrote", out.name, f"{len(loop) / RATE:.2f} s, {ROUNDS} rounds of {len(loop) / RATE / ROUNDS:.2f} s, waves at the seam agree to {fit(b):.2f}, step over the seam {abs(loop[0] - loop[-1]):.3f}, usual up to {np.abs(np.diff(loop)).max():.3f}, level {20 * np.log10(loop.std()):.1f} dBFS")
