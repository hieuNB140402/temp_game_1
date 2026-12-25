#!/usr/bin/env python3
"""Sounds of the Hellfire Samurai mixed from the CC0 recordings already in the project (beast_kit.py finds them). The other cues of samurai_cues.json still come
from synth_cues.py or from the owner's own files.

  <venv python> -I tools/audio/synth_samurai.py <out folder> [cue id ...]     (needs numpy and GStreamer)

ultimate_gather: Yama's Slash gathers its power. Three breaths, as the picture has them (yama.py gather(): the fire stands highest at 0.35, 0.80 and 1.25 s of the
action, the cue starts at START, its "delayMs" in data/audio.json): each one drags more fire in, deeper and nearer than the last, the armour starts to tremble, and at 1.45 s, when the thumb
breaks the scabbard, all of it is swallowed at once: silence until the cut. Dry; nothing rings, nothing falls in pitch."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beast_kit as kit  # noqa: E402
from beast_kit import N, SR, armour, band, cross, fit, grain, level, noise, place, take, under  # noqa: E402
from synth_cues import crackle, write_wav  # noqa: E402

START, END = 0.06, 1.47                  # seconds of the action
BREATHS = ((0.35, 0.50), (0.80, 0.74), (1.25, 1.0))
FIRE, TORCH, SUCK, VORTEX = 186932, 249809, 453850, 567241


def breath(t, at, up, down):
    """Drawn in over `up` seconds until `at`, swallowed over `down`: it opens like a lung, never struck."""
    return np.where(t < at, np.clip(1 + (t - at) / up, 0, 1) ** 1.7, np.exp(-((np.maximum(t - at, 0) / down) ** 2)))


def gather(r) -> np.ndarray:
    L = END - START
    t = np.arange(N(L)) / SR + START
    o = np.zeros(N(L))
    rise = np.clip((t - START) / (END - START), 0, 1)
    for i, (at, k) in enumerate(BREATHS):
        last = i == 2
        e = breath(t, at if not last else 1.41, 0.36 if not last else 0.46, 0.10 if not last else 0.05)
        fire = fit(take(FIRE, 1.2 + 0.25 * i, 1.2 + 0.25 * i + L * 0.95, 0.72 + 0.1 * i, 60, 6500, 0.02, 0.05), L)
        air = fit(take(SUCK, 0.0, L * 1.0, 0.8 + 0.12 * i, 120, 5000, 0.02, 0.05), L)
        o += level(cross(fire, take(VORTEX, 0.3, 1.5, 0.8, 60, 6000), 0.45, 40)) * e * k * 1.0
        o += level(cross(fit(noise(L, r), L), air, 1.0, 20)) * e ** 1.5 * k * 0.55
    o += level(under(L, r, 47.0, 1.0, 0.5)) * (0.10 + 0.65 * rise ** 1.6)
    o += level(fit(take(TORCH, 0.2, 0.2 + L * 1.1, 1.05, 500, 7000, 0.05, 0.05), L)) * (0.12 + 0.40 * rise ** 2)   # a real fire, close by
    o += level(band(crackle(L, 26, r), 700, 5000)) * (0.03 + 0.10 * rise ** 2)                                     # its embers
    a = fit(np.concatenate([np.zeros(N(1.08 - START)), armour(0.40, r, 1.0, 0.35)]), L)
    o += level(a) * grain(L, r, 16, 30, 0.9) * np.clip((t - 1.08) / 0.25, 0, 1) * 0.55
    shut = np.clip((END - t) / 0.03, 0, 1)
    return np.tanh(1.5 * level(kit.tilt(o) + 0.35 * o, 0.45)) * shut * (0.30 + 0.70 * rise ** 0.9)


CUES = {"ultimate_gather": gather}


def master(x):
    x = x - x.mean()
    x[:N(0.03)] *= np.linspace(0, 1, N(0.03))
    x[-N(0.004):] *= np.linspace(1, 0, N(0.004))
    return x * 0.84 / np.abs(x).max()


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for cid in sys.argv[2:] or CUES:
        write_wav(out / f"{cid}.wav", master(CUES[cid](np.random.default_rng(14))))
        print(cid, END - START)
