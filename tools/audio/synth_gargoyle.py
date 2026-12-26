#!/usr/bin/env python3
"""Sounds of the Gargoyle (Crypt Sentinel): a throat of stone. A deep growl, slowed almost an octave, is spoken by granite dragged over granite,
with a second, darker throat under it. His blade is stone too
(2026-12-27): it bites and grinds, the slab of his body falls in behind it, chips run out; no steel, no whisper, nothing shrill. He breaks like the wall he came from. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_gargoyle.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/gargoyle_cues.json
"""
import sys

import numpy as np
from beast_kit import (N, SR, armour, band, bend, darken, dried, fit, grain, level, main, place, rock, shape, swell, take, tilt, cross, under, weight)

GROWL, GRANITE = 222523, 347149
LOW_SWOOSH, ROCK, FALL, DEBRIS, IRON, CLANK, WHOOSH, HEAVY, CONCRETE = 475135, 524312, 109360, 703247, 589621, 616492, 523978, 513694, 166118
CHIP = (2.86, 3.11)   # a clean strike in CONCRETE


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


def push(L, at, pitch=0.7):
    """The air a stone arm shoves along: broad and low, it stops where the blow falls. No whistle, no whisper."""
    t = np.arange(N(L)) / SR; x = level(fit(take(WHOOSH, 0.1, 0.1 + L * 1.2 * pitch, 1.2 * pitch, 60, 1500, 0.02, 0.08), L)) + 0.6 * level(fit(take(LOW_SWOOSH, 0.04, 0.04 + L * pitch, pitch, 80, 1800, 0.01, 0.08), L))
    return level(x) * np.where(t < at, (t / at) ** 2.2, np.exp(-(t - at) / 0.03))


def bite(L, r, size=1.0, pitch=1.0):
    """His blade is stone too: it does not ring, it bites. Rock split at one instant (hard, but nothing over some 5 kHz) and the edge that grinds on through for a tenth of a second."""
    o = np.zeros(N(L)); place(o, shape(take(ROCK, 0.0, 0.5, 0.95 * pitch, 260, 4800, 0.0008), 0.03 * size, 0.035 * size, 0.0008), 0, 1.0); place(o, shape(take(CONCRETE, *CHIP, 0.9 * pitch, 350, 5200, 0.0008), 0.02 * size, 0.03 * size, 0.0008), 0, 0.7)
    g = fit(np.concatenate([take(GRANITE, 0.1, 0.4, 1.25 * pitch, 300, 4600, 0.006, 0.04), take(GRANITE, 0.12, 0.42, 1.15 * pitch, 300, 4600, 0.01, 0.05)]), L); t = np.arange(len(g)) / SR
    place(o, level(g) * np.exp(-np.maximum(t - 0.06 * size, 0) / (0.035 * size)), 0.008, 0.75); return np.tanh(2.2 * o) * 0.6


def mass(L, size=1.0, pitch=0.62):
    """The slab of a body behind the edge: rock set down on rock, thick from its first moment, held some 0.07 s."""
    o = np.zeros(N(L)); place(o, shape(take(FALL, 0.0, 1.2, pitch, 60, 2400, 0.002), 0.06 * size, 0.07 * size, 0.002), 0, 1.1); place(o, weight(min(L, 0.5), 1.1 * size), 0, 0.8); place(o, shape(take(HEAVY, 0.0, 0.8, 0.7, 50, 900, 0.002), 0.06 * size, 0.06 * size, 0.002), 0.002, 0.6); return o


def crumbs(L, tau=0.16):
    """Chips and grit that run out after it."""
    t = np.arange(N(L)) / SR; return level(fit(take(DEBRIS, 0.9, 0.9 + L * 1.1, 1.1, 600, 5200, 0.01, 0.1), L)) * np.exp(-t / tau)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "garg_wake":   # he starts forward: a low grind in the chest, something breathing behind it
        place(o, voice(L, r, 0.7, (0.6, 0.72), 0.6) * swell(L, 0.14, 0.3), 0)
    elif cid == "garg_draw":   # the arm drawn back, stone on stone, a snarl that rises through the teeth
        place(o, stone(L, 0.1, 0.62, 90, 2600) * swell(L, 0.05, 0.12), 0, 0.8)
        place(o, voice(L, r, 1.2, (0.75, 1.0), 0.4) * swell(L, 0.2, 0.08, 1.5), 0, 0.9)
    elif cid == "garg_stab":   # the stone point goes in, 200 ms in: a short push of air, granite that bites and grinds in, the slab of him behind it, chips that run out
        place(o, push(L, 0.2, 0.8), 0, 0.5)
        place(o, bite(0.3, r, 1.1, 1.0), 0.2, 1.7)
        place(o, mass(L - 0.2, 0.7), 0.206, 0.62)
        place(o, crumbs(L - 0.24, 0.11), 0.24, 0.4)
    elif cid == "garg_rip":   # torn up from the hip, 200 ms in: the edge grinds through all the way, less weight than the others, chips thrown high
        place(o, push(L, 0.2, 0.85), 0, 0.55)
        place(o, bite(0.36, r, 1.55, 1.12), 0.2, 1.75)
        place(o, mass(L - 0.2, 0.55, 0.74), 0.21, 0.42)
        place(o, crumbs(L - 0.28, 0.14), 0.28, 0.5)
    elif cid == "garg_chop":   # both feet behind it, 200 ms in; two frames later the blade is in the paving: it splits, slabs heave and drop, gravel runs out
        place(o, push(L, 0.2, 0.55), 0, 0.7)
        place(o, bite(0.3, r, 1.15, 0.9), 0.2, 1.5)
        place(o, mass(L - 0.2, 1.05, 0.54), 0.206, 0.75)
        place(o, rock(L - 0.236, r, 1.15), 0.236, 0.85)
        place(o, shape(take(FALL, 1.0, 1.7, 0.7, 90, 3200, 0.004), 0.05, 0.07, 0.006), 0.39, 0.42)
        place(o, crumbs(L - 0.3, 0.26), 0.3, 0.6)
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
