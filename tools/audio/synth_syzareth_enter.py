#!/usr/bin/env python3
"""Syzareth's scream as he comes into a fight (enter_scream.wav): python tools/audio/synth_syzareth_enter.py <assets/audio/sfx/enemies/enemy_syzareth>
The owner: he gathers his strength, then screams with all of it (2026-12-25). For AT seconds everything is drawn into him, ever tighter, and it stops for a breath; then two throats that are one, a deep one
that tears and a high one far above it, break open at once, and the dead cathedral answers long after. Built with the tools of synth_veyrath_enter.py, from other recordings of the same voices."""
import sys
import wave
from pathlib import Path

import numpy as np

from beast_kit import N, SR, back, band, bend, fit, grain, level, noise, place, swell, take, throat, under
from synth_veyrath_enter import drift, vault

AT, L = 0.60, 3.3


def scream():
    r = np.random.default_rng(888); o = np.zeros(N(L)); B = 1.5; t = np.arange(N(B)) / SR
    env = np.interp(t, (0, 0.02, 0.12, 0.5, 0.86, 1.1, B), (0, 1.0, 0.9, 1.0, 0.9, 0.35, 0)) * (1 + 0.2 * np.sin(2 * np.pi * 11 * t) * np.interp(t, (0, 0.3, 0.9), (0.2, 0.7, 1.0)))
    G = AT - 0.05; g = np.arange(N(G)) / SR                                                       # gathering: air, a growl held behind the teeth, stones; then 50 ms of nothing
    place(o, back(level(fit(take(211872, 0.8, 1.7, 0.8, 200, 5200), G))) * swell(G, G - 0.004, 0.004, 1.7), 0, 0.42)
    place(o, throat(469123, 0.4, G, r, (0.40, 0.52), 0.5, 40, 1500, (8, 26), 2.6) * swell(G, G - 0.006, 0.006, 1.5) * (1 + 0.4 * np.sin(2 * np.pi * (9 + 9 * g / G) * g)), 0, 0.6)
    dry = np.zeros(N(L))
    place(dry, throat(515856, 0.35, B, r, (0.98, 0.66), 0.5, 60, 5200, (18, 40), 2.7) * env, AT, 1.0)                                      # the throat that tears
    place(dry, throat(469123, 1.2, B, r, (0.56, 0.38), 0.6, 40, 2200, (9, 20), 3.0) * env, AT, 0.85)                                      # the other, an octave under it
    hi = fit(bend(take(420682, 0.1, 1.5, 1.0, 600, 8000, 0.004, 0.1), 1.24, 0.86), B); place(dry, drift(level(hi), 0.0014, 7.3) * env, AT, 0.74)      # what is above both: all he has
    h2 = fit(bend(take(469141, 1.9, 4.2, 1.0, 400, 7000, 0.01, 0.1), 1.3, 0.8), B); place(dry, drift(level(h2), 0.0022, 5.9, 2.0) * env * swell(B, 0.10, 0.5), AT, 0.42)
    choir = np.zeros(N(L - AT))
    for p, ph in ((0.62, 0.0), (0.655, 2.0), (0.44, 4.0)): choir += drift(fit(bend(take(207809, 0.6, 3.6, 1.0, 80, 4600, 0.05, 0.3), p, p * 0.8), L - AT), 0.0035, 1.9, ph)
    place(dry, level(choir) * swell(L - AT, 0.12, 1.7), AT, 0.5)
    place(dry, level(under(B, r, 38.0, 0.8, 0.7)) * env, AT, 0.7); hit = band(noise(0.5, r), 40, 900) * np.exp(-np.arange(N(0.5)) / SR / 0.09); place(dry, level(hit), AT, 0.9)      # it leaves him as a blow
    dead = level(fit(take(211872, 0.8, 3.4, 0.7, 300, 5000, 0.05, 0.3), L - AT)) * grain(L - AT, r, 6, 18, 0.6) * swell(L - AT, 0.9, 1.2); place(dry, dead, AT, 0.25)
    o += dry; o += 0.7 * level(vault(dry, r, 2.2, 3000)) * np.interp(np.arange(len(o)) / SR, (0, AT, AT + 0.06), (0, 0, 1))
    f = np.maximum(np.fft.rfftfreq(len(o), 1 / SR), 1.0)
    o = np.fft.irfft(np.fft.rfft(o) * np.interp(np.log2(f), np.log2([45, 90, 160, 380, 750, 1400, 3000, 7000]), [0.8, 2.4, 3.0, 2.2, 1.0, 1.2, 1.45, 0.95]), len(o)); o = np.tanh(1.9 * o / np.abs(o).max()); o *= swell(L, 0.01, 0.4); return 0.95 * o / np.abs(o).max()


if __name__ == "__main__":
    x = scream(); p = Path(sys.argv[1]) / "enter_scream.wav"
    with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
    e = [np.sqrt((x[i:i + N(0.1)] ** 2).mean()) for i in range(0, len(x), N(0.1))]; print("%.2f s, rms by 0.1 s:" % (len(x) / SR), " ".join("%.2f" % v for v in e))
    f = np.abs(np.fft.rfft(x)) ** 2; q = np.fft.rfftfreq(len(x), 1 / SR); print({b: round(float(f[(q >= b[0]) & (q < b[1])].sum() / f.sum()), 3) for b in ((20, 120), (120, 400), (400, 1000), (1000, 2500), (2500, 8000))})
