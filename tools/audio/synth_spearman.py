#!/usr/bin/env python3
"""Sounds of the Gargoyle Spearman: the Gargoyle's brother, leaner and meaner. He does not growl, he snaps: a short, torn snarl through the teeth. His spear is a long
rush of wind with a narrow, hard point at its end, and iron on an old wooden shaft. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_spearman.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/spearman_cues.json
"""
import sys

import numpy as np
from beast_kit import N, blade, dried, haunt, level, main, place, rock, shape, swell, take, throat, under, weight

SNARL, BARK, BELLOW, GRANITE = 466830, 631985, 442966, 347149
ROCK, FALL, DEBRIS, IRON, CLANK, WOOD = 524312, 109360, 703247, 589621, 616492, 385966


def voice(L, r, a=0.1, pitch=(0.8, 0.66), rough=0.8, dark=0.6):
    """The snarl, a barked rasp over it, and the darker throat beneath."""
    return throat(SNARL, a, L, r, pitch, rough, 80, 2300, (24, 62)) + 0.5 * throat(BARK, 0.1 + a, L, r, (pitch[0] * 0.9, pitch[1] * 0.9), rough, 120, 2600, (30, 80)) + dark * level(under(L, r, 52, 0.8, 0.4))


def shaft(size=1.0):
    """Iron on old wood, held in two stone fists: a dull knock."""
    o = np.zeros(N(0.4))
    place(o, shape(take(IRON, 0.05, 0.4, 0.75, 110, 2200), 0.025, 0.035 * size), 0, 0.8)
    place(o, shape(take(WOOD, 0.18, 0.5, 0.7, 120, 2500), 0.02, 0.03 * size), 0, 0.6)
    return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "spear_wake":   # he comes on: two short breaths through the teeth
        place(o, voice(0.32, r, 0.3, (0.62, 0.7)) * swell(0.32, 0.06, 0.16), 0, 0.8)
        place(o, voice(L - 0.36, r, 0.9, (0.66, 0.58)) * swell(L - 0.36, 0.06, 0.24), 0.36, 1.0)
    elif cid == "spear_draw":   # the spear drawn back through the fist, a snarl that tightens
        x = take(GRANITE, 0.1, 0.42, 0.8, 200, 3200, 0.05, 0.1)
        place(o, x, 0.02, 0.5)
        place(o, voice(L, r, 1.7, (0.8, 1.05), 0.7, 0.4) * swell(L, 0.2, 0.07, 1.4), 0, 0.9)
    elif cid == "spear_thrust":   # long wind, narrow point; it arrives 200 ms in
        o = blade(L, r, 0.2, 1.25, 0.85, 1.2, 1.7, 0.95, 0.22, 0.9, shaft(0.8) * 0.8, 0.09)
    elif cid == "spear_cut":   # the blade swung over the head and down into the floor
        b = rock(0.6, r, 1.2) * 0.95
        place(b, shaft(1.2), 0, 0.5)
        o = blade(L, r, 0.2, 0.78, 1.35, 0.95, 1.9, 1.0, 0.32, 0.9, b, 0.2)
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
