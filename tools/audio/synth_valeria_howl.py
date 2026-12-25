#!/usr/bin/env python3
"""vv_howl, the scream of Valeria Veyr as she changes (Ashen Awakening): two CC0 recordings of women (art_src/hero_valeria/sound/, listed in its README.md).
The owner's words: a woman's voice, a scream that turns into a demon's; no man's voice in it (his first three choices had one, and he turned them down).

  <venv python> tools/audio/synth_valeria_howl.py <out dir>      (needs numpy and GStreamer; then wire_cues.py --manifest tools/audio/valeria_cues.json)

She draws the air in for LEAD s (the hush of the picture), then screams: her own scream breaks it open and dies in some 0.3 s, the demon woman takes it over, her
throat shaking, and the same voice speaks far below itself."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import beast_kit as kit  # noqa: E402
from beast_kit import N, SR, band, bend, fit, grain, level, place, take  # noqa: E402

HERS, DEMON = 673427, 333832
LEAD, L = 0.14, 1.45
T = np.arange(N(L)) / SR
kit.FOLDERS.insert(0, HERE.parents[1] / "art_src/hero_valeria/sound")


def even(x, w):
    """Its own swells levelled out half way: one breath, no wobble."""
    n = N(w)
    e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same") + 1e-7)
    return level(x / np.maximum(e, e.max() * 0.12) ** 0.6)


def voice(rec, a, b, speed, lo, hi, tail): return fit(bend(take(rec, a, b, 1.0, lo, hi, 0.003, tail), *speed), L)


def low(x, speed):
    """The same voice far below itself: the demon speaks with her mouth."""
    y = np.interp(np.arange(len(x)) * speed, np.arange(len(x)), x)
    return level(np.tanh(3 * band(y, 70, 2600) / (np.abs(y).max() + 1e-9)))


def scream(r):
    hers = even(voice(HERS, 0.05, 0.985, (1.0, 0.75), 200, 9500, 0.10), 0.03) * np.exp(-np.maximum(T - 0.16, 0) / 0.14)
    demon = even(voice(DEMON, 0.95, 0.95 + L * 1.18 + 0.15, (1.18, 0.92), 60, 9000, 0.12), 0.04)
    on = 1 / (1 + np.exp(-(T - 0.22) / 0.06))   # how far the demon has come through
    x = 1.2 * demon * (0.4 + 0.6 * on)
    shake = np.abs(band(kit.noise(L, r), 55, 95))
    shake = np.minimum(shake / np.percentile(shake, 92), 1)
    x = x * (1 - 0.45 * on + 0.45 * on * shake * 1.5)
    tear = 0.35 * level(band(np.tanh(5.0 * demon / (np.abs(demon).max() + 1e-9)), 700, 5200) * grain(L, r, 40, 110, 0.9))
    return 1.1 * hers + x + (0.55 * low(demon, 0.62) + 0.5 * low(demon, 0.33) + tear) * on


def howl():
    air = fit(take(HERS, 1.2, 1.2 + LEAD * 1.3, 1.0, 300, 5000, 0.004, 0.01)[::-1], LEAD) * np.linspace(0, 1, N(LEAD)) ** 2 * 0.35
    o = np.zeros(N(L + LEAD))
    place(o, air, 0)
    place(o, scream(np.random.default_rng(7)), LEAD)
    f = np.maximum(np.fft.rfftfreq(len(o), 1 / SR), 1.0)
    o = np.fft.irfft(np.fft.rfft(o) * np.interp(np.log2(f), np.log2([50, 100, 260, 500, 900, 3500, 7000, 11000]), [0.4, 1.4, 1.7, 1.4, 1.2, 1.0, 0.6, 0.3]), len(o))
    t = np.maximum(np.arange(len(o)) / SR - LEAD, 0)
    e = np.where(t > 0, np.minimum(t / 0.010, 1) ** 0.7 * np.exp(-np.maximum(t - 0.72, 0) / 0.24), 1)
    o = np.tanh(1.5 * level(o * e, 0.42))
    n = N(0.12)
    o[-n:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n))
    return kit.finish(kit.soft_end(o), "vv_howl", -12.5)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    kit.write_wav(out / "vv_howl.wav", howl())
