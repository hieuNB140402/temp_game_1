#!/usr/bin/env python3
"""Sounds of the Skullbeak: a carrion bird the size of a man. A vulture's rasp and a raven's croak bent far down, an eagle's scream torn open on top. Its wings are
heavy leather and air. Since Task 20.182 nothing of it is steel: a plume goes into flesh like a nail (a thick, wet stroke, its barbs dragged in after it), the claws rip cloth and hide, the beak is
bone that goes through him into the stones. Little above 3 kHz. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_skullbeak.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/skullbeak_cues.json
"""
import sys

import numpy as np
from beast_kit import N, bare, dried, fit, haunt, level, main, place, shape, swell, take, throat, under, weight

VULTURE, RAVEN, EAGLE = 188041, 716962, 583615
WINGS, FLUTTER, BONE, RATTLE = 596541, 651753, 574752, 202102
ROCK, DEBRIS, FALL = 524312, 703247, 109360
STAB, GUT, RIP, CARCASS, THUD, SLAM, CREAK = 385966, 522168, 530919, 234236, 640204, 591380, 664929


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


def tone(x, k=1.7): return np.tanh(k * x) * 0.6


def flap(L, size=1.0, pitch=0.62, a=0.24):
    """A whole wing, thick as a sail: the skin fills, one deep clap of air, the plumes rattle after it."""
    o = np.zeros(N(L)); place(o, level(fit(take(WINGS, a, a + L * pitch, pitch, 90, 2600, 0.02, 0.1), L)) * swell(L, L * 0.22, L * 0.6), 0, 1.0); place(o, take(475135, 0.04, 0.7, 0.55, 90, 1500, 0.04, 0.18), 0.02, 0.9 * size)
    place(o, shape(take(THUD, 0.17, 0.6, 0.62, 70, 700, 0.02), 0.05 * size, 0.06, 0.02), L * 0.24, 0.5 * size); place(o, level(fit(take(FLUTTER, 1.1, 1.1 + L * 0.7, 0.7, 260, 2600, 0.05, 0.1), L)) * swell(L, L * 0.5, L * 0.4), 0, 0.35)
    return bare(o, 1.7, 0.8)


def nail(L, r, at, size=1.0):
    """A plume like a nail: a short thick whirr of air, then it goes in. No click in front: the stroke opens within 4 ms, deep and wet, the barbs drag through, the quill hums dully and stops."""
    o = np.zeros(N(L)); air = fit(take(475135, 0.0, at * 1.1 + 0.02, 1.0, 180, 2400, 0.02, 0.01), at); place(o, level(air) * swell(at, at * 0.9, 0.012, 2.0), 0, 0.5)
    b = np.zeros(N(0.32)); place(b, shape(take(STAB, 0.24, 0.6, 0.62, 140, 2900, 0.004), 0.03 * size, 0.04 * size, 0.004), 0, 1.1); place(b, shape(take(CARCASS, 20.95, 21.4, 0.8, 200, 3000, 0.004), 0.035 * size, 0.05 * size, 0.004), 0.004, 0.8)
    place(b, shape(take(THUD, 0.17, 0.6, 0.85, 60, 1100, 0.003), 0.05 * size, 0.05 * size, 0.003), 0.002, 1.0 * size); place(b, shape(take(GUT, 0.05, 0.5, 0.8, 220, 2600, 0.01), 0.05, 0.05, 0.01), 0.03, 0.55)
    place(o, tone(b, 2.0), at, 1.5); t = np.arange(N(0.22)) / 44100; q = level(fit(take(CREAK, 1.0, 1.25, 0.8, 200, 1500, 0.01, 0.05), 0.22)) * (0.5 + 0.5 * np.sin(2 * np.pi * 27 * t)) * np.exp(-t / 0.05); place(o, q, at + 0.05, 0.5)
    fl = level(fit(take(FLUTTER, 1.35, 1.75, 0.9, 400, 3000, 0.02, 0.15), 0.3)) * swell(0.3, 0.05, 0.2); place(o, fl, at + 0.06, 0.35); return o


def rake(L, r, at, tears, size=1.0):
    """The claws: the wind of the whole bird in front of them, then cloth and hide torn, long, rip on rip, its weight on top."""
    o = np.zeros(N(L)); air = fit(take(475135, 0.0, at + 0.03, 0.8, 120, 2000, 0.02, 0.01), at + 0.02); place(o, level(air) * swell(at + 0.02, at * 0.9, 0.03, 1.6), 0, 0.75)
    b = np.zeros(N(L - at))
    for i, t in enumerate(tears):
        x = level(fit(take(RIP if i % 2 else GUT, 0.02 + 0.05 * i, 0.02 + 0.05 * i + 0.2, 0.86 - 0.05 * i, 240, 3300, 0.003, 0.03), 0.2)); e = np.arange(len(x)) / 44100; place(b, x * np.minimum(e / 0.004, 1) * np.exp(-np.maximum(e - 0.05 * size, 0) / 0.035), t, 1.0 - 0.1 * i)
    place(b, shape(take(CARCASS, 20.95, 21.5, 0.7, 180, 2800, 0.004), 0.08 * size, 0.06, 0.004), 0.0, 0.8); place(b, shape(take(THUD, 0.17, 0.7, 0.72, 55, 1000, 0.003), 0.06 * size, 0.06 * size, 0.003), 0.004, 1.0 * size); place(b, weight(min(L - at, 0.3), 0.7 * size), 0, 0.4)
    place(o, tone(b, 2.0), at, 1.45); return o


def plunge(L, r, at):
    """Out of the sky: a falling rush that thickens, a blink of nothing, bone through him and on into the paving; the slabs jump, the shed plumes strike all round."""
    o = np.zeros(N(L)); t = np.arange(N(at)) / 44100; w = level(fit(take(475135, 0.0, 0.5, 0.62, 80, 1800, 0.01, 0.02), at)) + 0.7 * level(fit(take(WINGS, 0.95, 1.4, 0.8, 150, 2400, 0.01, 0.02), at)); place(o, w * (t / at) ** 1.8 * np.clip((at - 0.012 - t) / 0.01, 0, 1), 0, 0.9)
    b = np.zeros(N(L - at)); place(b, shape(take(STAB, 0.24, 0.6, 0.5, 110, 2600, 0.003), 0.04, 0.05, 0.003), 0, 1.0); place(b, shape(take(BONE, 0.33, 0.8, 0.5, 130, 2400, 0.004), 0.05, 0.06, 0.004), 0.004, 0.7); place(b, shape(take(CARCASS, 20.95, 21.5, 0.65, 180, 2600, 0.004), 0.06, 0.07, 0.004), 0.004, 0.7)
    place(b, shape(take(THUD, 0.17, 0.9, 0.55, 45, 900, 0.003), 0.1, 0.09, 0.003), 0.0, 1.2); place(b, weight(0.5, 1.4), 0, 0.7); place(b, shape(take(ROCK, 0.0, 0.7, 0.62, 110, 2800, 0.004), 0.12, 0.1, 0.004), 0.04, 0.85); place(b, shape(take(FALL, 0.0, 1.0, 0.6, 70, 2200, 0.01), 0.14, 0.12, 0.01), 0.05, 0.6)
    place(o, tone(b, 2.2), at, 1.6)
    for i in range(7): place(o, shape(take(STAB, 0.24, 0.5, float(r.uniform(0.7, 0.95)), 220, 2800, 0.003), 0.012, 0.018, 0.003), at + 0.06 + 0.017 * i + float(r.uniform(0, 0.008)), 0.34)                 # the ring of nails
    k = L - at - 0.16; place(o, level(fit(take(DEBRIS, 0.4, 0.4 + k, 1.0, 300, 3200, 0.02, 0.2), k)) * np.exp(-np.arange(N(k)) / 44100 / 0.14), at + 0.16, 0.45); return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "sk_wake":   # it lowers the skull and rattles in its throat
        place(o, croak(L, r, 0.8, (0.5, 0.58), 0.95, 0.7) * swell(L, 0.08, 0.2), 0)
        place(o, fit(take(RATTLE, 0.05, 0.6, 0.8, 300, 3500, 0.02, 0.1), L), 0, 0.3)
    elif cid == "sk_rustle":   # the wings folded in, plume over plume
        place(o, level(fit(take(FLUTTER, 1.1, 1.6, 0.8, 180, 4500, 0.05, 0.12), L)) * swell(L, 0.1, 0.15), 0)
    elif cid == "sk_flick":
        o = flap(L, 1.0, 0.8)
    elif cid == "sk_quills":
        o = nail(L, r, 0.16, 1.0)
    elif cid == "sk_quills_down":   # thrown from the air, with the whole bird behind it
        o = nail(L, r, 0.18, 1.3)
    elif cid == "sk_rake":
        o = rake(L, r, 0.16, (0.0, 0.035, 0.07))
    elif cid == "sk_rake_both":
        o = rake(L, r, 0.16, (0.0, 0.03, 0.085, 0.12), 1.3)
    elif cid == "sk_lift":   # it throws itself off the stones
        o = flap(L, 1.5, 0.55)
        place(o, take(DEBRIS, 0.1, 0.6, 0.9, 200, 3000, 0.02, 0.25), 0.05, 0.35)
    elif cid == "sk_wing":
        o = flap(L, 1.0, 0.66, 0.9)
    elif cid == "sk_screech":   # high over him, before it drops
        place(o, (0.45 * scream(L, r, 2.4, (0.6, 0.42), 0.6) + croak(L, r, 0.0, (0.72, 0.5), 0.8, 0.8)) * swell(L, 0.03, 0.12), 0)
    elif cid == "sk_pierce":   # out of the sky, beak first; it arrives 200 ms in
        o = plunge(L, r, 0.2)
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
