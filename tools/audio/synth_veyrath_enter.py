#!/usr/bin/env python3
"""Veyrath's roar as he comes into a fight (enter_roar.wav): python tools/audio/synth_veyrath_enter.py <assets/audio/sfx/enemies/enemy_veyrath> [roar|land]
The owner wanted it to ring out, uncanny and frightening (2026-12-25): the breath of the dead is drawn in for AT seconds; then a demon and a beast roar with one throat, a
scream far above them, a choir that slides out of tune under it, all of it in the vault of a dead cathedral, where it goes on after the jaws have shut."""
import sys
import wave
from pathlib import Path

import numpy as np

from beast_kit import N, SR, back, band, bend, fit, grain, level, noise, place, swell, take, throat, under
from synth_gravelayer import air, crash, slam

AT, HOLD, L = 0.24, 1.0, 2.7


def drift(x, depth, rate, ph=0.0):
    """The pitch sways: nothing living holds a note like this."""
    t = np.arange(len(x)) / SR; return np.interp(np.arange(len(x)) + depth * SR * np.sin(2 * np.pi * rate * t + ph), np.arange(len(x)), x)


def vault(x, r, secs=1.9, dark=2600):
    """The hall that answers."""
    n = N(secs); t = np.arange(n) / SR; ir = noise(secs, r) * np.exp(-t / (secs / 5.2)) * np.clip((t - 0.028) / 0.02, 0, 1); ir = band(ir, 110, dark)
    for at, g in ((0.061, 0.8), (0.097, 0.6), (0.143, 0.5)): ir[N(at)] += g * np.abs(ir).max()
    m = len(x) + n; return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]


def roar():
    r = np.random.default_rng(666); o = np.zeros(N(L)); B = 1.55; t = np.arange(N(B)) / SR
    env = np.interp(t, (0, 0.05, 0.16, 0.7, HOLD, 1.3, B), (0, 1.0, 0.88, 1.0, 0.85, 0.3, 0)) * (1 + 0.16 * np.sin(2 * np.pi * 6.3 * t))
    lure = fit(take(211872, 1.2, 1.2 + 0.9 * AT, 0.9, 250, 6000), AT); place(o, back(level(lure)) * swell(AT, AT, 0.012, 1.8), 0, 0.55)
    dry = np.zeros(N(L))
    place(dry, throat(515856, 0.1, B, r, (0.84, 0.62), 0.45, 55, 4200, (14, 34), 2.4) * env, AT, 1.0)                                    # the demon, near
    place(dry, throat(469123, 0.9, B, r, (0.62, 0.46), 0.6, 45, 2400, (10, 24), 3.0) * env, AT, 0.8)                                     # the beast under it
    cry = fit(bend(take(420682, 0.0, 1.4, 1.0, 500, 7000, 0.01, 0.1), 1.02, 0.72), B); place(dry, drift(level(cry), 0.0011, 5.1) * env * swell(B, 0.22, 0.6), AT, 0.5)    # the scream on top
    low = fit(bend(take(469141, 1.6, 4.4, 1.0, 250, 5000, 0.02, 0.1), 0.95, 0.6), B); place(dry, drift(level(low), 0.002, 3.3, 1.0) * env, AT, 0.3)
    choir = np.zeros(N(L - AT))
    for p, ph in ((0.74, 0.0), (0.78, 2.0), (0.52, 4.0)): choir += drift(fit(bend(take(207809, 0.0, 3.4, 1.0, 90, 5000, 0.05, 0.3), p, p * 0.84), L - AT), 0.003, 1.7, ph)  # three choirs that do not agree, sinking
    place(dry, level(choir) * swell(L - AT, 0.3, 1.5), AT, 0.55)
    place(dry, level(under(B, r, 44.0, 0.75, 0.7)) * env, AT, 0.5)
    dead = level(fit(take(211872, 0.8, 3.4, 0.7, 300, 5000, 0.05, 0.3), L - AT)) * grain(L - AT, r, 6, 18, 0.6) * swell(L - AT, 0.7, 1.2); place(dry, dead, AT, 0.3)            # they whisper on when he is done
    o += dry; o += 0.62 * level(vault(dry, r))
    f = np.maximum(np.fft.rfftfreq(len(o), 1 / SR), 1.0)                                          # a chest as wide as a gate, and enough above it for a phone
    o = np.fft.irfft(np.fft.rfft(o) * np.interp(np.log2(f), np.log2([45, 90, 160, 380, 750, 1400, 3000, 7000]), [0.8, 2.6, 3.4, 2.6, 0.95, 1.05, 1.25, 0.9]), len(o)); o = np.tanh(1.7 * o / np.abs(o).max()); o *= swell(L, 0.01, 0.35); return 0.95 * o / np.abs(o).max()


TOUCH = 0.15


def land():
    """He comes down on the stones (enter_land.wav): the air he pushes in front of him, cut off dead, then all his weight at once TOUCH s in, the paving broken under it, one slab falling back late."""
    r = np.random.default_rng(161); L = 1.25; o = np.zeros(N(L)); at = TOUCH
    place(o, air(at + 0.08, at - 0.012, 0.8), 0, 0.75)
    place(o, crash(L - at, r, 1.75, 0.46), at, 1.0); place(o, level(under(0.7, r, 38.0, 0.62, 0.3)) * swell(0.7, 0.012, 0.5), at, 0.55)
    place(o, slam(0.4, r, 0.55, 0.6, 1.5), at + 0.34, 0.26); place(o, slam(0.4, r, 0.45, 0.7, 1.4), at + 0.47, 0.2)
    o = np.tanh(1.5 * level(o, 0.36)); n = N(0.25); o[-n:] *= np.linspace(1, 0, n) ** 1.5; return 0.94 * o / np.abs(o).max()


if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else "roar"
    x = land() if which == "land" else roar(); p = Path(sys.argv[1]) / ("enter_%s.wav" % which)
    with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
    e = [np.sqrt((x[i:i + N(0.1)] ** 2).mean()) for i in range(0, len(x), N(0.1))]; print("%.2f s, rms by 0.1 s:" % (len(x) / SR), " ".join("%.2f" % v for v in e))
    f = np.abs(np.fft.rfft(x)) ** 2; q = np.fft.rfftfreq(len(x), 1 / SR); print({b: round(float(f[(q >= b[0]) & (q < b[1])].sum() / f.sum()), 3) for b in ((20, 120), (120, 400), (400, 1000), (1000, 2500), (2500, 8000))})
