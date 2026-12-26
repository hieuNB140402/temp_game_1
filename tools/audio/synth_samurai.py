#!/usr/bin/env python3
"""Sounds of the Hellfire Samurai mixed from the CC0 recordings already in the project (beast_kit.py finds them). The other cues of samurai_cues.json still come
from synth_cues.py or from the owner's own files.

  <venv python> -I tools/audio/synth_samurai.py <out folder> [cue id ...]     (needs numpy and GStreamer)

ultimate_gather: Yama's Slash gathers its power. Three breaths, as the picture has them (yama.py gather(): the fire stands highest at 0.35, 0.80 and 1.25 s of the
action, the cue starts at START, its "delayMs" in data/audio.json): each one drags more fire in, deeper and nearer than the last, the armour starts to tremble, and at 1.45 s, when the thumb
breaks the scabbard, all of it is swallowed at once: silence until the cut. Dry; nothing rings, nothing falls in pitch.

pyre_*: Heavenfire Descent (sk_karma_pyre), a sound for each thing the picture shows, no blade in any of them. The blow of each lies `at` seconds into its file, so its "delayMs"
is the picture's beat less that: pyre_torch (the sword lit, 0.21), pyre_plant (driven into the stones, 0.40), pyre_crack (the crack runs to the enemy, 0.40 to 0.54),
pyre_burst1..4 (the four pillars, 0.54 0.66 0.78 0.90, each deeper and larger), pyre_sky (the air drawn up, then the fire out of the sky, 1.08)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beast_kit as kit  # noqa: E402
from beast_kit import N, SR, armour, back, band, bloom, clear, cross, darken, edge, fit, grain, level, noise, place, rock, shape, take, tilt, under  # noqa: E402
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


LIT, COMBUST, BLAST, FIREBALL, GROUND, DEBRIS, WHOOSH, BOOM, BREATHFIRE = 539972, 412558, 258195, 431174, 222521, 703247, 523978, 825864, 157616


def roar(L, r, pitch, size, a=1.2):
    """Fire that breaks out: it opens in some 15 ms instead of being struck, a torn roar over a deep body a phone can still play, then it burns down."""
    fire = fit(take(FIRE, a, a + L * pitch + 0.1, pitch, 70, 8000, 0.002, 0.05), L)
    ball = fit(take(FIREBALL, 0.0, 0.9, pitch, 90, 6000, 0.002, 0.05), L)
    deep = fit(take(BLAST, 0.0, L * 0.8 * pitch + 0.2, 0.8 * pitch, 55, 700, 0.002, 0.05), L)
    x = bloom(darken(fire, 7500, 900, 0.10 * size), 0.014, 0.05 * size, 0.10 * size) * 1.2
    x += bloom(ball, 0.010, 0.03 * size, 0.055 * size) * 0.8
    x += np.tanh(3.0 * tilt(bloom(deep, 0.016, 0.05 * size, 0.07 * size)) * 2.0) * 0.45
    return x * grain(L, r, 20, 60, 0.45)


def open_up(x, k=3.4, dip=0.5):
    """Out of the mud: 170 to 480 Hz back, the tearing of the fire over 500 Hz forward."""
    return clear(kit.bare(x, k, 0.8), dip)


def torch(r):
    L = 0.24
    o = np.zeros(N(L))
    place(o, fit(take(LIT, 0.0, 0.5, 1.15, 200, 8000, 0.03, 0.05), L), 0, 1.0)
    place(o, fit(take(TORCH, 0.5, 1.0, 1.2, 250, 6000, 0.05, 0.05), L), 0, 0.6)
    t = np.arange(N(L)) / SR
    return o * np.clip(t / 0.09, 0, 1) ** 1.4 * np.clip((L - t) / 0.05, 0, 1)


def plant(r):
    L = 0.42
    o = np.zeros(N(L))
    place(o, rock(L, r, 0.9), 0, 1.0)
    place(o, armour(L, r, 0.9, 0.7), 0, 0.6)
    place(o, edge(0.2, 0.7, 0.62), 0, 0.5)      # the point into stone: short, low steel
    return clear(np.tanh(1.6 * level(o, 0.45)), 0.7)


def crack(r):
    """The stones tear open one after the other, towards the enemy: dry snaps that come quicker and louder, and the ground giving way under them."""
    L = 0.36
    o = level(fit(take(GROUND, 2.2, 2.2 + L * 0.9, 0.85, 70, 5000, 0.01, 0.05), L)) * 0.8
    ts = [0.0, 0.035, 0.066, 0.092, 0.114, 0.134, 0.152]
    for i, at in enumerate(ts):
        a = 0.6 + 1.37 * i
        place(o, shape(take(GROUND, a, a + 0.16, 0.8 + 0.05 * (i % 3), 160, 6500, 0.0006, 0.03), 0.010, 0.022, 0.0006), at, 0.5 + 0.09 * i)
    t = np.arange(N(L)) / SR
    return np.tanh(1.8 * level(open_up(o, 3.0), 0.5)) * np.where(t < 0.16, 1, np.exp(-np.maximum(t - 0.16, 0) / 0.06))


def burst(k):
    """Pillar k (0 to 3): the same fire, larger and deeper each time; stones thrown with it. It leaves room for the next, 120 ms later."""
    def make(r):
        L = 0.50 + 0.06 * k
        o = np.zeros(N(L))
        place(o, back(roar(0.10, r, 1.3, 0.6)) * 0.35, 0)
        place(o, roar(L - AT, r, 1.12 - 0.10 * k, 0.85 + 0.17 * k, 1.2 + 0.31 * k), AT)
        place(o, take(DEBRIS, 0.2 + 0.5 * k, 0.6 + 0.5 * k, 1.0, 400, 6000, 0.004, 0.15, 0.07), AT + 0.02, 0.30)
        t = np.arange(len(o)) / SR - AT - 0.045          # it lets go at once, so that the four are heard as four and there is a gap before the sky
        return np.tanh(1.7 * level(open_up(o), 0.40)) * (0.16 + 0.84 * np.exp(-np.maximum(t, 0) / (0.022 + 0.003 * k)))
    return make


def sky(r):
    """The air is drawn up into the clouds, a breath of nothing, then the column comes down: the largest fire of all, and what it leaves burning."""
    L = 1.30
    t = np.arange(N(L)) / SR - FALL
    o = np.zeros(N(L))
    up = fit(take(SUCK, 0.0, 0.5, 1.5, 200, 6000, 0.01, 0.01), FALL)
    down = fit(take(BREATHFIRE, 1.0, 1.5, 1.3, 120, 6500, 0.01, 0.01), FALL)
    s = np.arange(N(FALL)) / N(FALL)
    place(o, (level(up) + 0.8 * level(down)) * s ** 2.4 * np.clip((1 - s) / 0.10, 0, 1), 0, 0.30)
    n = L - FALL
    place(o, roar(n, r, 0.78, 2.3, 1.15), FALL, 1.25)
    place(o, level(bloom(fit(take(COMBUST, 0.2, 0.2 + n * 0.7, 0.7, 60, 4000, 0.002, 0.1), n), 0.02, 0.10, 0.20)), FALL, 0.55)
    place(o, np.tanh(3.0 * tilt(bloom(fit(take(BOOM, 0.0, n * 0.8, 0.9, 45, 500, 0.002, 0.1), n), 0.012, 0.10, 0.12))), FALL, 0.55)
    place(o, rock(n, r, 1.5), FALL + 0.01, 0.45)
    place(o, take(DEBRIS, 0.6, 1.9, 0.9, 250, 5000, 0.03, 0.4, 0.22), FALL + 0.10, 0.35)
    burn = fit(take(TORCH, 1.2, 1.2 + n, 0.9, 250, 5000, 0.08, 0.3), n) * np.exp(-np.arange(N(n)) / SR / 0.40)
    place(o, burn, FALL, 0.35)
    o = level(open_up(o), 0.42)
    e = np.sqrt(np.convolve(o ** 2, np.ones(N(0.03)) / N(0.03), "same") + 1e-6)   # its loudest moment is the landing: from there it only burns down
    want = np.where(t < 0, e, 0.42 * np.minimum(1, 0.3 + np.maximum(t, 0) / 0.02) * np.exp(-np.maximum(t - 0.07, 0) / 0.30))
    o = o * np.where(t < 0, 1, np.minimum(want / e, 3.0))
    return np.tanh(1.9 * o) * np.where(t > 0.8, np.clip((L - FALL - t) / (L - FALL - 0.8), 0, 1), 1)


AT, FALL = 0.03, 0.16                      # seconds before the blow in pyre_burst1..4 and in pyre_sky
CUES = {"ultimate_gather": gather, "pyre_torch": torch, "pyre_plant": plant, "pyre_crack": crack, "pyre_sky": sky} | {f"pyre_burst{k + 1}": burst(k) for k in range(4)}
PEAK = {"pyre_torch": 0.45, "pyre_plant": 0.80, "pyre_crack": 0.62, "pyre_burst1": 0.62, "pyre_burst2": 0.68, "pyre_burst3": 0.74, "pyre_burst4": 0.80, "pyre_sky": 0.95}


def master(x, cid):
    x = x - x.mean()
    k, e = (0.03, 0.004) if cid == "ultimate_gather" else (0.0005, 0.03)
    x[:N(k)] *= np.linspace(0, 1, N(k))
    x[-N(e):] *= np.linspace(1, 0, N(e))
    return x * PEAK.get(cid, 0.84) / np.abs(x).max()


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for cid in sys.argv[2:] or CUES:
        x = CUES[cid](np.random.default_rng(14))
        write_wav(out / f"{cid}.wav", master(x, cid))
        print(cid, "%.2f s" % (len(x) / SR))
