#!/usr/bin/env python3
"""Sounds of the Gargoyle Spearman: the Gargoyle's brother, leaner and meaner. He does not growl, he snaps: a short, torn snarl through the teeth. His spear is blunt
iron (2026-12-27): it goes in with one dull stroke, the shaft rubs after it, rust falls; the last chop brings the gate he guards down with it. Nothing rings. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_spearman.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/spearman_cues.json
"""
import sys

import numpy as np
from beast_kit import N, SR, fit, blade, dried, haunt, level, main, place, rock, shape, swell, take, throat, under, weight

SNARL, BARK, BELLOW, GRANITE = 466830, 631985, 442966, 347149
ROCK, FALL, DEBRIS, IRON, CLANK, WOOD, WHOOSH, GUST = 524312, 109360, 703247, 589621, 616492, 385966, 523978, 475135
THUD, SLAM, SCRAPE, DOOR, FIREDOOR, GATE = 640204, 591380, 530075, 814881, 475313, 336888      # the iron of his gate


def voice(L, r, a=0.1, pitch=(0.8, 0.66), rough=0.8, dark=0.6):
    """The snarl, a barked rasp over it, and the darker throat beneath."""
    return throat(SNARL, a, L, r, pitch, rough, 80, 2300, (24, 62)) + 0.5 * throat(BARK, 0.1 + a, L, r, (pitch[0] * 0.9, pitch[1] * 0.9), rough, 120, 2600, (30, 80)) + dark * level(under(L, r, 52, 0.8, 0.4))


def shaft(size=1.0):
    """Iron on old wood, held in two stone fists: a dull knock."""
    o = np.zeros(N(0.4))
    place(o, shape(take(IRON, 0.05, 0.4, 0.75, 110, 2200), 0.025, 0.035 * size), 0, 0.8)
    place(o, shape(take(WOOD, 0.18, 0.5, 0.7, 120, 2500), 0.02, 0.03 * size), 0, 0.6)
    return o


def push(L, at, pitch=0.9):
    """The air a long iron pole shoves aside: narrow, low, it stops where the point goes in."""
    t = np.arange(N(L)) / SR; x = level(fit(take(WHOOSH, 0.1, 0.1 + L * 1.2 * pitch, 1.2 * pitch, 80, 1700, 0.02, 0.08), L)) + 0.6 * level(fit(take(GUST, 0.04, 0.04 + L * pitch, pitch, 90, 2000, 0.01, 0.08), L))
    return level(x) * np.where(t < at, (t / at) ** 2.6, np.exp(-(t - at) / 0.025))


def punch(L, size=1.0, pitch=0.8):
    """A blunt iron point through plate: one dull stroke, a short rub of iron on iron as the shaft goes after it, the weight behind. Nothing rings, nothing over some 4 kHz."""
    o = np.zeros(N(L)); place(o, shape(take(SLAM, 1.42, 1.9, pitch, 170, 3600, 0.0008), 0.026 * size, 0.032 * size, 0.0008), 0, 1.1); place(o, shape(take(FIREDOOR, 0.12, 0.6, pitch, 140, 3000, 0.001), 0.03 * size, 0.035 * size, 0.001), 0.001, 0.8)
    place(o, shape(take(THUD, 0.17, 0.6, 0.9, 50, 1200, 0.002), 0.05 * size, 0.05 * size, 0.002), 0.004, 0.9); rub = level(fit(take(SCRAPE, 0.45, 0.45 + 0.2 * 0.62, 0.62, 260, 3000, 0.01, 0.06), 0.2)); t = np.arange(len(rub)) / SR
    place(o, rub * np.exp(-np.maximum(t - 0.07, 0) / 0.035), 0.014, 0.55); return np.tanh(2.0 * o) * 0.6


def flakes(L, tau=0.12):
    """Rust that comes off and falls: dry, small, soft."""
    t = np.arange(N(L)) / SR; return level(fit(take(DEBRIS, 1.6, 1.6 + L * 1.3, 1.3, 1100, 5200, 0.01, 0.1), L)) * np.exp(-t / tau)


def grate(L, r):
    """The gate comes down: heavy iron on paving, all its points at once, the frame settling into its groove."""
    o = np.zeros(N(L)); place(o, shape(take(DOOR, 1.42, 2.3, 0.72, 45, 2600, 0.002), 0.09, 0.1, 0.002), 0, 1.2); place(o, shape(take(SLAM, 1.42, 2.1, 0.55, 90, 2800, 0.001), 0.05, 0.07, 0.001), 0.0, 0.9); place(o, shape(take(FALL, 0.0, 1.0, 0.7, 70, 2600, 0.002), 0.06, 0.08, 0.002), 0.004, 0.7)
    place(o, shape(take(GATE, 5.55, 6.2, 0.7, 90, 2200, 0.01), 0.07, 0.09, 0.012), 0.11, 0.6); place(o, flakes(max(0.1, L - 0.2), 0.22), 0.2, 0.45); return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "spear_wake":   # he comes on: two short breaths through the teeth
        place(o, voice(0.32, r, 0.3, (0.62, 0.7)) * swell(0.32, 0.06, 0.16), 0, 0.8)
        place(o, voice(L - 0.36, r, 0.9, (0.66, 0.58)) * swell(L - 0.36, 0.06, 0.24), 0.36, 1.0)
    elif cid == "spear_draw":   # the spear drawn back through the fist, a snarl that tightens
        x = take(GRANITE, 0.1, 0.42, 0.8, 200, 3200, 0.05, 0.1)
        place(o, x, 0.02, 0.5)
        place(o, voice(L, r, 1.7, (0.8, 1.05), 0.7, 0.4) * swell(L, 0.2, 0.07, 1.4), 0, 0.9)
    elif cid == "spear_thrust":   # a long, narrow stroke; the point arrives 200 ms in: blunt iron, the rub of the shaft, rust falling
        place(o, push(L, 0.2), 0, 0.5)
        place(o, punch(0.4, 1.0), 0.2, 1.7)
        place(o, weight(min(0.4, L - 0.2), 0.8), 0.206, 0.45)
        place(o, flakes(L - 0.27), 0.27, 0.3)
    elif cid == "spear_cut":   # the blade swung over the head, 200 ms in; the gate comes down with it
        place(o, push(L, 0.2, 0.62), 0, 0.7)
        place(o, punch(0.4, 1.1, 0.68), 0.2, 1.3)
        place(o, grate(L - 0.2, r), 0.2, 1.0)
    elif cid == "spear_whirl":   # round over the head before the chop: the ghost turns with it
        for t, g in ((0.0, 0.7), (0.17, 1.0)):
            place(o, take(475135, 0.04, 0.6, 1.5, 200, 5000, 0.08, 0.16), t, g)
        place(o, haunt(L, 0.3, r, 0.9, 0.12, 0.9), 0, 0.8)
    elif cid == "spear_hurt":   # a bark cut short, chips
        place(o, shape(take(ROCK, 0.0, 0.4, 0.85, 140, 3600), 0.02, 0.035), 0, 0.5)
        place(o, voice(L, r, 1.75, (1.05, 0.7), 0.6, 0.4) * swell(L, 0.012, L * 0.75), 0, 1.0)
    elif cid == "spear_groan":   # Break: he reels, stabs the butt down to hold himself (0.38 s), the knee gives way (0.62 s)
        place(o, voice(0.85, r, 0.15, (0.85, 0.48), 0.8, 0.8) * swell(0.85, 0.03, 0.45), 0.04, 1.0)
        place(o, shaft(1.2), 0.36, 0.7)
        place(o, rock(L - 0.6, r, 0.9), 0.6, 0.6)
        place(o, weight(L - 0.6, 0.9), 0.6, 0.5)
    elif cid == "spear_rise":   # up on the spear, and he snaps at the hero
        place(o, voice(0.45, r, 0.5, (0.5, 0.75), 0.8, 0.8) * swell(0.45, 0.25, 0.08), 0, 0.8)
        place(o, voice(L - 0.42, r, 1.75, (1.0, 0.62), 0.7, 0.8) * swell(L - 0.42, 0.02, 0.3), 0.42, 1.0)
    elif cid == "spear_death":   # the snarl torn open, falling, two last breaths of it
        place(o, voice(0.8, r, 0.1, (1.15, 0.5), 0.85, 0.8) * swell(0.8, 0.02, 0.45), 0, 1.0)
        place(o, voice(L - 0.72, r, 2.2, (0.6, 0.4), 0.9, 1.0) * swell(L - 0.72, 0.08, 0.35), 0.72, 0.6)
    elif cid == "spear_clatter":   # the spear on the stones: wood and iron, twice, dull
        for t, g, k in ((0.0, 1.0, 0.5), (0.13, 0.55, 0.62), (0.22, 0.25, 0.7)):
            place(o, shape(take(CLANK, 0.1, 0.45, k, 200, 3000), 0.012, 0.025), t, g * 0.8)
            place(o, shaft(0.8), t, g * 0.7)
    elif cid == "spear_fall":
        place(o, rock(L, r, 1.3), 0, 0.9)
        place(o, weight(L, 1.2), 0, 0.8)
        place(o, shape(take(FALL, 0.0, 0.5, 0.62, 60, 1800), 0.05, 0.07), 0, 0.6)
        o = dried(o, 0.22, 0.09)
    elif cid == "spear_crumble":   # thinner stone than his brother's: it cracks faster and runs longer
        for t, g, p in ((0.0, 1.0, 0.72), (0.09, 0.7, 0.62), (0.2, 0.8, 0.68), (0.36, 0.6, 0.78), (0.52, 0.4, 0.85)):
            place(o, shape(take(ROCK, 0.0, 0.6, p, 90, 3600), 0.03, 0.06), t, g)
        place(o, weight(0.5, 1.4), 0, 0.6)
        place(o, take(DEBRIS, 0.0, L * 0.8, 0.8, 150, 3800, 0.05, L * 0.5), 0.05, 0.8)
        place(o, under(L, r, 46, 0.7, 0.9) * swell(L, 0.2, 0.6), 0, 0.5)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("spearman", "spearman_cues.json", build, {"spear_thrust", "spear_cut", "spear_fall", "spear_crumble"}, {"spear_wake", "spear_draw", "spear_whirl", "spear_hurt", "spear_clatter"}))
