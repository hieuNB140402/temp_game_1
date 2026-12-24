#!/usr/bin/env python3
"""Sounds of the Gargoyle (Crypt Sentinel): a throat of stone. A deep growl, slowed almost an octave, is spoken by granite dragged over granite,
with a second, darker throat under it; his dagger is a hard, dry
edge in a wind that whispers, and he breaks like the wall he came from. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_gargoyle.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/gargoyle_cues.json
"""
import sys

import numpy as np
from beast_kit import (N, armour, band, bend, darken, dried, fit, grain, level, main, place, rock, shape, shear, swell, take, tilt, cross, under, weight, edge, haunt, strike)

GROWL, GRANITE = 222523, 347149
LOW_SWOOSH, ROCK, FALL, DEBRIS, IRON, CLANK = 475135, 524312, 109360, 703247, 589621, 616492


def stone(L, a=0.1, pitch=0.8, lo=140, hi=4200):
    """Granite scraped over granite, as long as it is needed (the good part of the recording is a third of a second)."""
    x = np.concatenate([take(GRANITE, a, a + 0.32, p, lo, hi, 0.03, 0.05) for p in (pitch, pitch * 0.92, pitch * 1.06, pitch * 0.97)] * 2)
    return fit(x, L)


def voice(L, r, a, pitch=(0.8, 0.62), grit=0.55, rough=0.75, dark=0.8):
    """His voice (from second `a` of the growl), bent from one pitch to the other; the same shape ground out of granite; and the darker throat beneath."""
    g = fit(bend(take(GROWL, a, a + L * max(pitch) + 0.1, 1.0, 50, 5000, 0.01, 0.05), *pitch), L)
    g = band(np.tanh(2.6 * tilt(g) + 1.2 * g), 60, 1900) * grain(L, r, 16, 48, rough)
    s = band(cross(stone(L, 0.1, 0.6), g, 1.0, 30), 80, 2400) * grain(L, r, 11, 32, 0.6)
    return level(g) + grit * level(s) + dark * level(under(L, r, 44, 0.75)) * grain(L, r, 9, 24, 0.4)


def later(x, L, d):
    """The whole blow d seconds later: the wind is drawn in before it."""
    return np.concatenate([np.zeros(N(d)), x])[:N(L)]


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "garg_wake":   # he starts forward: a low grind in the chest, something breathing behind it
        place(o, voice(L, r, 0.7, (0.6, 0.72), 0.6) * swell(L, 0.14, 0.3), 0)
    elif cid == "garg_draw":   # the arm drawn back, stone on stone, a snarl that rises through the teeth
        place(o, stone(L, 0.1, 0.62, 90, 2600) * swell(L, 0.05, 0.12), 0, 0.8)
        place(o, voice(L, r, 1.2, (0.75, 1.0), 0.4) * swell(L, 0.2, 0.08, 1.5), 0, 0.9)
    elif cid == "garg_stab":   # straight and short; the point arrives 200 ms in: a hard edge, the weight behind it, a ghost dragged along
        place(o, take(LOW_SWOOSH, 0.1, 0.55, 1.3, 90, 2600, 0.01, 0.1), 0, 0.7)
        place(o, armour(0.3, r, 1.2, 0.35), 0.08, 0.6)
        place(o, weight(0.3, 0.8), 0.08, 0.5)
        o = dried(o, 0.19, 0.075)
        o = later(o, L, 0.12)
        place(o, haunt(L, 0.2, r, 0.95, 0.2, 0.7), 0, 0.85)
        o = strike(o, edge(0.25, 1.0, 1.12), 0.2, 1.7, 0.45)
    elif cid == "garg_rip":   # torn up from the hip; it arrives 200 ms in
        place(o, take(LOW_SWOOSH, 0.04, 0.6, 0.95, 70, 2400, 0.02, 0.18), 0, 0.8)
        place(o, weight(0.3, 0.8), 0.1, 0.55)
        place(o, shape(take(IRON, 0.05, 0.5, 0.75, 90, 2200), 0.03, 0.04), 0.1, 0.6)
        o = dried(o, 0.24, 0.09)
        o = later(o, L, 0.1)
        place(o, haunt(L, 0.2, r, 0.8, 0.26, 0.8), 0, 1.0)
        o = strike(o, edge(0.3, 1.35, 1.05), 0.2, 1.6, 0.45)
    elif cid == "garg_chop":   # both feet behind it, down into the floor, 200 ms in
        place(o, take(LOW_SWOOSH, 0.04, 0.6, 0.8, 60, 2000, 0.02, 0.16), 0, 0.8)
        place(o, armour(0.4, r, 1.5, 0.45), 0.09, 0.55)
        place(o, weight(0.4, 1.3), 0.09, 0.5)
        place(o, rock(L - 0.09, r, 1.2), 0.095, 0.85)
        o = dried(o, 0.3, 0.1)
        o = later(o, L, 0.11)
        place(o, haunt(L, 0.2, r, 0.64, 0.32, 0.95), 0, 1.0)
        o = strike(o, edge(0.3, 1.45, 0.95), 0.2, 1.9, 0.45)
    elif cid == "garg_hurt":   # chips off the chest and the air knocked out of him
        place(o, shape(take(ROCK, 0.0, 0.4, 0.7, 110, 3000), 0.025, 0.04), 0, 0.6)
        place(o, voice(L, r, 1.3, (0.95, 0.65), 0.4) * swell(L, 0.015, L * 0.7), 0.0, 1.0)
    elif cid == "garg_groan":   # Break: he reels, the knee and the dagger strike the floor (0.62 s in)
        place(o, voice(0.8, r, 1.9, (0.85, 0.5), 0.5) * swell(0.8, 0.04, 0.4), 0.05, 1.0)
        place(o, rock(L - 0.6, r, 1.0), 0.6, 0.6)
        place(o, weight(L - 0.6, 1.0), 0.6, 0.6)
        place(o, shape(take(CLANK, 0.1, 0.4, 0.36, 160, 1900), 0.02, 0.03), 0.62, 0.3)
    elif cid == "garg_rise":   # up again, wings thrown wide: the growl swells and climbs
        place(o, stone(0.4, 0.1, 0.55, 80, 2400) * swell(0.4, 0.1, 0.2), 0, 0.5)
        place(o, voice(L - 0.1, r, 1.6, (0.55, 0.88), 0.5, 0.75, 1.0) * swell(L - 0.1, 0.25, 0.25), 0.1, 1.0)
    elif cid == "garg_death":   # the last voice: opens hard and sinks into the ground, the stone in it breaking up
        place(o, voice(L, r, 1.5, (1.05, 0.42), 0.6, 0.85, 1.1) * swell(L, 0.03, 0.6), 0)
        place(o, shape(take(ROCK, 0.0, 0.5, 0.6, 90, 3000), 0.03, 0.05), 0, 0.5)
    elif cid == "garg_drop":   # the dagger on the stones, dull and once
        place(o, shape(take(CLANK, 0.1, 0.45, 0.38, 180, 2400), 0.015, 0.03), 0, 1.0)
        place(o, shape(take(CLANK, 0.1, 0.45, 0.48, 200, 2400), 0.01, 0.02), 0.11, 0.4)
    elif cid == "garg_fall":   # a statue on its knees, then on its chest
        place(o, rock(L, r, 1.5), 0, 0.9)
        place(o, weight(L, 1.4), 0, 0.9)
        place(o, shape(take(FALL, 0.0, 0.5, 0.55, 50, 1500), 0.06, 0.08), 0, 0.6)
        o = dried(o, 0.24, 0.1)
    elif cid == "garg_crumble":   # cracks, then he comes down as rubble and dust, and what lived in him goes out
        for t, g, p in ((0.0, 1.0, 0.58), (0.13, 0.75, 0.5), (0.3, 0.9, 0.55), (0.5, 0.5, 0.66)):
            place(o, shape(take(ROCK, 0.0, 0.6, p, 70, 3000), 0.04, 0.08), t, g)
        place(o, weight(0.6, 1.8), 0.0, 0.8)
        place(o, weight(0.5, 1.3), 0.3, 0.6)
        place(o, take(DEBRIS, 0.0, L * 0.7, 0.66, 120, 3200, 0.05, L * 0.5), 0.05, 0.75)
        place(o, under(L, r, 40, 0.7, 0.9) * swell(L, 0.2, 0.6), 0, 0.6)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("gargoyle", "gargoyle_cues.json", build, {"garg_stab", "garg_chop", "garg_rip", "garg_fall", "garg_crumble"}, {"garg_wake", "garg_draw", "garg_hurt", "garg_drop"}))
