#!/usr/bin/env python3
"""Sounds of the Skullbeak: a carrion bird the size of a man. A vulture's rasp and a raven's croak bent far down, an eagle's scream torn open on top. Its wings are
heavy leather and air; its plumes are thrown knives, one hard edge each; its claws tear three edges at a time; its beak is bone, and falls out of the sky. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_skullbeak.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/skullbeak_cues.json
"""
import sys

import numpy as np
from beast_kit import N, armour, bare, blade, dried, edge, fit, haunt, level, main, place, rock, shape, strike, swell, take, throat, under, weight

VULTURE, RAVEN, EAGLE = 188041, 716962, 583615
WINGS, FLUTTER, BONE, RATTLE = 596541, 651753, 574752, 202102
ROCK, DEBRIS, FALL = 524312, 703247, 109360


def croak(L, r, a=0.0, pitch=(0.62, 0.48), rough=0.7, dark=0.6):
    """The rasp in the throat: vulture and raven together, and the dark under them."""
    return throat(VULTURE, a, L, r, pitch, rough, 90, 2800, (20, 55)) + 0.5 * throat(RAVEN, 0.32, L, r, (pitch[0] * 0.9, pitch[1] * 0.9), rough, 120, 3000, (24, 60)) + dark * level(under(L, r, 50, 0.8, 0.5))


def scream(L, r, a=2.4, pitch=(0.72, 0.5), dark=0.5):
    """The eagle's scream, dragged down until it is no bird's any more."""
    return throat(EAGLE, a, L, r, pitch, 0.45, 220, 4800, (30, 80), 2.0) + 0.7 * throat(VULTURE, 0.0, L, r, (pitch[0], pitch[1]), 0.7, 120, 3000) + dark * level(under(L, r, 56, 0.7, 0.6))


def beat(L, size=1.0, pitch=0.7, a=0.24):
    """One stroke of the wing: the leather cracks open, the air is shoved away."""
    o = np.zeros(N(L))
    x = fit(take(WINGS, a, a + L * pitch, pitch, 70, 4200, 0.02, 0.1), L)
    place(o, level(x) * swell(L, L * 0.25, L * 0.6), 0, 1.0)
    place(o, take(475135, 0.04, 0.6, 0.62, 50, 1500, 0.04, 0.18), 0, 0.8 * size)
    place(o, weight(L * 0.8, 0.5 * size), L * 0.15, 0.25 * size)
    return bare(o, 2.6, 0.6)


def quills(L, r, at, n, size=1.0):
    """Plumes thrown like knives: small edges one after the other, the hardest at second `at`."""
    o = np.zeros(N(L))
    place(o, armour(min(L - at, 0.3), r, 1.0 * size, 0.35), at, 0.8)
    place(o, weight(min(L - at, 0.3), 0.8 * size), at, 0.75)
    o = dried(o, at + 0.08, 0.07)
    place(o, haunt(L, at, r, 1.15, 0.16, 0.6), 0, 0.7)
    for i in range(n):
        t = at - 0.022 * (n - 1 - i) + (0.0 if i == n - 1 else float(r.uniform(-0.004, 0.004)))
        g = (0.35 + 0.3 * i / n) if i < n - 1 else 1.25
        o = strike(o, edge(0.16 if i < n - 1 else 0.25, 0.4 if i < n - 1 else 1.0 * size, float(r.uniform(0.95, 1.2)) if i < n - 1 else 1.0), max(0.0, t), g, 0.1 if i < n - 1 else 0.4)
    return o


def rake(L, r, at, tears, size=1.0):
    """The claws come through: the air drawn in ahead of them, one tear hard on the other as the talons bite, the weight of the bird behind them."""
    o = np.zeros(N(L))
    place(o, armour(min(L - at, 0.3), r, 0.9 * size, 0.3), at, 0.7)
    place(o, weight(min(L - at, 0.34), 1.0 * size), at, 0.9)
    o = dried(o, at + 0.1, 0.08)
    place(o, haunt(L, at, r, 1.0, 0.16, 0.7), 0, 0.85)
    for i, t in enumerate(tears):
        o = strike(o, edge(0.24, 1.0 * size, 1.06 - 0.07 * i), at + t, 1.25 - 0.18 * i, 0.4 if i == 0 else 0.15)
    return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "sk_wake":   # it lowers the skull and rattles in its throat
        place(o, croak(L, r, 0.8, (0.5, 0.58), 0.95, 0.7) * swell(L, 0.08, 0.2), 0)
        place(o, fit(take(RATTLE, 0.05, 0.6, 0.8, 300, 3500, 0.02, 0.1), L), 0, 0.3)
    elif cid == "sk_rustle":   # the wings folded in, plume over plume
        place(o, level(fit(take(FLUTTER, 1.1, 1.6, 0.8, 180, 4500, 0.05, 0.12), L)) * swell(L, 0.1, 0.15), 0)
    elif cid == "sk_flick":
        o = beat(L, 0.8, 1.0)
        place(o, take(475135, 0.04, 0.6, 1.25, 200, 5000, 0.02, 0.1), 0.02, 0.7)
    elif cid == "sk_quills":
        o = quills(L, r, 0.12, 1, 0.95)
    elif cid == "sk_quills_down":   # thrown from the air, with the whole bird behind it
        o = quills(L, r, 0.14, 1, 1.25)
    elif cid == "sk_rake":
        o = rake(L, r, 0.16, (0.0, 0.028, 0.056))
    elif cid == "sk_rake_both":
        o = rake(L, r, 0.16, (0.0, 0.026, 0.07, 0.096), 1.25)
    elif cid == "sk_lift":   # it throws itself off the stones
        o = beat(L, 1.6, 0.6)
        place(o, take(DEBRIS, 0.1, 0.6, 0.9, 200, 3000, 0.02, 0.25), 0.05, 0.35)
    elif cid == "sk_wing":
        o = beat(L, 1.0, 0.72, 0.9)
    elif cid == "sk_screech":   # high over him, before it drops
        place(o, scream(L, r) * swell(L, 0.03, 0.12), 0)
    elif cid == "sk_pierce":   # out of the sky, beak first; it arrives 200 ms in
        b = rock(0.7, r, 1.4)
        place(b, shape(take(BONE, 0.05, 0.4, 0.6, 150, 4000), 0.02, 0.04), 0, 0.8)
        o = blade(L, r, 0.2, 0.75, 1.5, 0.95, 1.9, 1.0, 0.34, 1.1, b, 0.22)
    elif cid == "sk_hurt":
        place(o, (0.45 * scream(L, r, 2.4, (0.72, 0.5), 0.3) + croak(L, r, 0.0, (0.85, 0.6), 0.6, 0.4)) * swell(L, 0.01, L * 0.7), 0, 1.0)
        place(o, take(FLUTTER, 1.5, 1.8, 1.0, 250, 4500, 0.01, 0.12), 0.02, 0.6)
    elif cid == "sk_groan":   # Break: both wings flung open, a lurch, it beats, it sinks (0.67 s)
        place(o, beat(0.4, 1.0, 0.8), 0.02, 0.6)
        place(o, croak(0.85, r, 0.0, (0.68, 0.38), 0.85, 0.9) * swell(0.85, 0.03, 0.45), 0.05, 1.0)
        place(o, beat(0.35, 0.7, 0.75, 0.9), 0.32, 0.4)
        place(o, weight(L - 0.67, 0.8), 0.67, 0.6)
        place(o, take(FLUTTER, 1.2, 1.6, 0.7, 120, 3000, 0.02, 0.2), 0.65, 0.6)
    elif cid == "sk_rise":   # it heaves up and throws the wings wide with a screech (0.44 s)
        place(o, croak(0.4, r, 0.8, (0.42, 0.6), 0.9, 0.8) * swell(0.4, 0.25, 0.08), 0, 0.7)
        place(o, beat(0.45, 1.3, 0.7), 0.24, 0.8)
        place(o, scream(L - 0.44, r, 2.4, (0.8, 0.55)) * swell(L - 0.44, 0.02, 0.3), 0.44, 1.0)
    elif cid == "sk_deathcry":   # the scream breaks, a wing snaps as it flees (0.8 s), and it falls with a rattle
        place(o, scream(0.75, r, 0.0, (0.85, 0.42), 0.7) * swell(0.75, 0.01, 0.4), 0, 1.0)
        place(o, beat(0.4, 0.9, 0.75, 0.9), 0.36, 0.5)
        place(o, croak(L - 0.6, r, 0.8, (0.45, 0.32), 1.0, 1.0) * swell(L - 0.6, 0.1, 0.3), 0.6, 0.7)
        place(o, shape(take(BONE, 0.05, 0.3, 0.8, 250, 5000), 0.012, 0.03), 0.8, 1.1)
    elif cid == "sk_fall":   # chest and skull on the stones, the wings after them
        place(o, weight(L, 1.3), 0, 0.8)
        place(o, shape(take(FALL, 0.0, 0.5, 0.62, 60, 1800), 0.04, 0.06), 0, 0.6)
        place(o, shape(take(BONE, 0.05, 0.4, 0.55, 150, 3500), 0.02, 0.04), 0.03, 0.7)
        place(o, take(FLUTTER, 1.2, 1.6, 0.7, 120, 3500, 0.02, 0.2), 0.05, 0.7)
        o = bare(dried(o, 0.3, 0.12), 3.0, 0.6)
    elif cid == "sk_ash":   # it comes apart into plumes; the bones rattle once, and something leaves
        place(o, level(fit(take(186932, 0.3, 0.3 + L * 0.6, 0.6, 60, 4000, 0.15, 0.4), L)) * swell(L, 0.2, 0.7), 0, 0.9)
        place(o, level(fit(take(FLUTTER, 0.4, 0.4 + L * 0.8, 0.8, 200, 4500, 0.1, 0.4), L)) * swell(L, 0.3, 0.6), 0, 0.7)
        place(o, take(RATTLE, 0.05, 0.9, 0.62, 200, 3500, 0.02, 0.3), 0.08, 0.6)
        place(o, under(L, r, 46, 0.65, 1.0) * swell(L, 0.2, 0.6), 0, 0.6)
        o = bare(o, 1.6, 0.8)
        place(o, haunt(L, 0.45, r, 0.6, 0.35, 1.3), 0, 0.5)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("skullbeak", "skullbeak_cues.json", build, {"sk_quills", "sk_quills_down", "sk_rake", "sk_rake_both", "sk_pierce", "sk_fall"}, {"sk_wake", "sk_rustle", "sk_wing", "sk_hurt"}))
