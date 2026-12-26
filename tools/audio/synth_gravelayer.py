#!/usr/bin/env python3
"""Sounds of the Gravelayer, a normal enemy: a stone golem that lays the dead to rest. It has no throat. What is heard of it is a slab dragged over a slab, spoken through a long low groan, and, when the names cut
into it light up, the breath of those it buried. Its blows are masses set down: thick earth and rock, the force held a moment, then grit that runs out. Never a short dry knock (two pieces of wood), nothing
rings, nothing echoes. Tools: beast_kit.py; every recording is CC0 and was in the project already.

  python3 tools/audio/synth_gravelayer.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/gravelayer_cues.json
"""
import sys

import numpy as np
import beast_kit as kit
from beast_kit import N, SR, back, band, bare, bend, cross, fit, grain, level, main, noise, place, shape, swell, weight

FALLS, BREAKS, DEBRIS, HEAVY, DRAG, QUAKE = 109360, 524312, 703247, 513694, 347149, 222521
GROAN, SOULS, BREATH, DEEP, WHOOSH, GUST = 435149, 211872, 353147, 258195, 523978, 475135


def take(i, a, b, *rest, **k):
    """A cut that would run past the recording's end slides back into it."""
    n = len(kit.recording(i)) / SR; w = min(b - a, n - 0.01); a = max(0.0, min(a, n - w - 0.005)); return kit.take(i, a, a + w, *rest, **k)


def grind(L, r, pitch=(0.7, 0.6), a=0.12, rough=0.55):
    """Its voice: a slab drawn over a slab, slipping and catching, coloured by a groan far below a man's."""
    p = max(pitch); d = take(DRAG, a, a + 0.42, 1.0, 70, 3600, 0.03, 0.08); w = N(0.08); x = d                       # the one drag laid end to end, crossfaded, so that it can last
    while len(x) < N(L * p + 0.2): f = np.linspace(0, 1, w); x = np.concatenate([x[:-w], x[-w:] * (1 - f) + d[:w] * f, d[w:]])
    x = level(fit(bend(x, *pitch), L)); q = level(fit(take(QUAKE, 1.6, 1.6 + L * 1.1 + 0.1, 1.1, 160, 3000, 0.02, 0.1), L)); g = fit(bend(take(GROAN, 0.7, 0.7 + L * 0.55 + 0.1, 1.0, 60, 1500, 0.02, 0.1), 0.55, 0.48), L)
    return level(np.tanh(2.0 * (level(cross(x + 0.7 * q, g, 1.0, 20)) + 0.8 * level(g))) * grain(L, r, 7, 22, rough))


def names(L, r, up=0.5, pitch=0.62):
    """The names light up: many mouths draw one breath, low, no word in it."""
    x = level(fit(take(SOULS, 0.6, 0.6 + L * pitch + 0.05, pitch, 180, 3000, 0.05, 0.1), L)) + 0.7 * level(fit(take(BREATH, 0.45, 0.45 + L * 0.6 + 0.05, 0.6, 90, 1800, 0.05, 0.1), L)); return level(x) * swell(L, up, max(0.05, L - up), 1.4)


def grit(L, r, a=1.0, tau=0.25):
    """Sand and small stones running out of the joints."""
    t = np.arange(N(L)) / SR; return level(fit(take(DEBRIS, a, a + L * 1.05 + 0.05, 1.05, 700, 6500, 0.02, 0.15), L)) * np.exp(-t / tau)


def slam(L, r, size=1.0, pitch=0.62, wet=1.0):
    """A mass comes down on paving: rock and a deep, driven body at one instant, held some 0.1 s, and rubble that slides off. Broad from the first moment: no click stands in front of it."""
    o = np.zeros(N(L)); low = shape(take(DEEP, 0.0, 1.2, 0.72, 40, 620), 0.075 * size, 0.07 * size, 0.004); place(o, np.tanh(2.6 * kit.tilt(low) + 2.4 * low), 0, 0.85 * size)
    place(o, shape(take(FALLS, 0.0, 1.2, pitch, 75, 3400, 0.002), 0.07 * size, 0.09 * size, 0.003), 0.002, 1.25); place(o, shape(take(BREAKS, 0.0, 1.0, pitch * 0.95, 90, 4200, 0.002), 0.09 * size, 0.08 * size, 0.004), 0.006, 0.85)
    place(o, shape(take(QUAKE, 2.0, 2.7, 0.9, 120, 2600), 0.08 * size, 0.12 * size, 0.01), 0.012, 0.5); place(o, grit(max(0.1, L - 0.07), r, 0.25, 0.16 * size), 0.07, 0.42 * wet); return o


def crash(L, r, size=1.4, pitch=0.52):
    """The headstone bursts: a slam with a second mass under it and the rock itself torn open, thick and wide for some 0.15 s."""
    o = slam(L, r, size, pitch, 1.5); w = np.tanh(3.0 * level(fit(take(HEAVY, 0.0, 0.8, 0.6, 45, 1100, 0.002), min(L, 0.7)))); t = np.arange(len(w)) / SR
    place(o, w * np.where(t < 0.11 * size, 1.0, np.exp(-(t - 0.11 * size) / 0.08)), 0.0, 0.7)
    place(o, np.tanh(2.2 * shape(take(BREAKS, 0.0, 1.0, 0.66, 200, 4800, 0.002), 0.1 * size, 0.1 * size, 0.003)), 0.004, 0.75); return o


def air(L, at, pitch=0.62, gain=1.0):
    """What so heavy a thing pushes in front of it: a broad low stroke that stops where the blow falls."""
    t = np.arange(N(L)) / SR; x = level(fit(take(WHOOSH, 0.1, 0.1 + L * 1.3, 1.3, 50, 1500, 0.02, 0.08), L)) + 0.8 * level(fit(take(GUST, 0.02, 0.02 + L * pitch, pitch, 90, 2600, 0.01, 0.08), L))
    return level(x) * np.where(t < at, (t / at) ** 2.0, np.exp(-(t - at) / 0.03)) * gain


def blow(L, r, at, size=1.0, pitch=0.62, wind=0.8):
    o = np.zeros(N(L)); place(o, air(L, at, 0.62), 0, wind); place(o, slam(L - at, r, size, pitch), at, 1.0); return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L)); p = lambda x, at=0.0, g=1.0: place(o, x, at, g)
    if cid == "gl_wake": p(names(L, r, L * 0.7), 0, 0.9); p(grind(L, r, (0.62, 0.8), 0.1, 0.8) * swell(L, L * 0.8, 0.12, 1.5), 0, 0.8); p(grit(L, r, 1.1, 0.6), 0, 0.35)
    elif cid == "gl_gather":                                                                     # stones find their places one after another, thick and close together: a slide, not knocks
        p(grind(L, r, (0.8, 1.0), 0.12, 0.7) * swell(L, 0.12, 0.2), 0, 0.8)
        for i, (t, s, q) in enumerate(((0.05, 0.4, 0.8), (0.12, 0.45, 0.72), (0.2, 0.5, 0.78), (0.27, 0.45, 0.66), (0.33, 0.6, 0.6))): p(slam(0.3, r, s, q, 0.4), t, 0.42 + 0.06 * i)
    elif cid == "gl_head": p(slam(L, r, 0.7, 0.66, 0.7), 0.02, 0.9); p(names(L, r, 0.06, 0.7), 0.02, 0.5)
    elif cid == "gl_settle": p(slam(L, r, 0.85, 0.52, 1.2), 0.02, 0.9); p(grind(L * 0.8, r, (0.6, 0.5)) * swell(L * 0.8, 0.08, L * 0.5), 0.06, 0.55)
    elif cid == "gl_hurt": p(shape(take(BREAKS, 0.0, 0.7, 0.9, 200, 5200), 0.04, 0.05, 0.002), 0, 1.0); p(grind(L, r, (0.95, 0.65), 0.14) * swell(L, 0.03, L * 0.75), 0.01, 1.0); p(grit(L, r, 0.9, 0.18), 0.03, 0.5)
    elif cid == "gl_kneel": p(back(names(0.5, r, 0.15, 0.7)), 0, 0.7); p(grind(0.62, r, (0.8, 0.45), 0.12, 0.7) * swell(0.62, 0.05, 0.25), 0.02, 0.9); p(slam(L - 0.59, r, 0.95, 0.58), 0.59, 1.0)
    elif cid == "gl_rise": p(grind(L, r, (0.55, 0.8), 0.1, 0.8) * swell(L, L * 0.55, L * 0.4), 0, 1.0); p(names(L, r, L * 0.7), 0, 0.6); p(grit(L, r, 1.2, 0.5), 0.05, 0.3)
    elif cid == "gl_leave": p(names(L, r, L * 0.35, 0.55), 0, 1.0); p(names(L, r, L * 0.5, 0.74), 0.05, 0.6)
    elif cid == "gl_heap":
        for t, s, q, g in ((0.0, 0.5, 0.75, 0.55), (0.1, 0.7, 0.6, 0.75), (0.19, 0.6, 0.68, 0.7), (0.3, 0.95, 0.52, 1.0), (0.44, 0.5, 0.72, 0.5)): p(slam(min(0.7, L - t), r, s, q, 0.8), t, g)
        p(grind(L, r, (0.7, 0.4), 0.1, 0.8) * swell(L, 0.04, L * 0.7), 0, 0.5); p(grit(L - 0.3, r, 0.8, 0.35), 0.3, 0.5)
    elif cid == "gl_leap": p(grind(0.3, r, (0.7, 1.1), 0.12) * swell(0.3, 0.2, 0.05), 0, 0.7); p(slam(L - 0.24, r, 0.5, 0.75, 1.2), 0.24, 0.7); p(air(L, L - 0.06, 0.55), 0, 0.5)
    elif cid == "gl_land": p(slam(L, r, 0.95, 0.56, 1.1), 0.01, 1.0)
    elif cid == "gl_raise": p(grind(L, r, (0.6, 0.85), 0.1, 0.75) * swell(L, L * 0.6, 0.12), 0, 0.85); p(names(L, r, L * 0.85), 0, 0.85)
    elif cid == "gl_rest": p(blow(L, r, 0.12, 1.25, 0.5), 0, 1.0); p(names(L - 0.12, r, 0.03, 0.55), 0.14, 0.35)
    elif cid == "gl_tamp_1": p(blow(L, r, 0.1, 0.8, 0.66), 0, 1.0)
    elif cid == "gl_turn": p(grind(L, r, (0.7, 0.95), 0.14, 0.7) * swell(L, L * 0.65, 0.1), 0, 0.9); p(names(L, r, L * 0.8), 0, 0.45)
    elif cid == "gl_tamp_2": p(blow(L, r, 0.12, 1.1, 0.54), 0, 1.0)
    elif cid == "gl_dig": p(slam(0.5, r, 0.8, 0.66, 1.4), 0.02, 0.9); p(grit(0.5, r, 0.5, 0.2), 0.06, 0.6)
    elif cid == "gl_drag": p(level(fit(bend(take(DRAG, 0.1, 0.6, 1.0, 80, 4200, 0.03, 0.05), 0.72, 0.9), L)) * swell(L, 0.18, 0.08) * grain(L, r, 9, 26, 0.6), 0, 0.7); p(grind(L, r, (0.55, 0.85), 0.1, 0.85) * swell(L, L * 0.85, 0.06, 1.3), 0, 1.0); p(shape(take(BREAKS, 0.0, 0.8, 0.8, 120, 4600), 0.06, 0.07, 0.006), L - 0.14, 0.9)
    elif cid == "gl_heave": p(names(L, r, L * 0.6), 0, 1.0); p(grind(L, r, (0.75, 0.55), 0.12, 0.8) * swell(L, 0.12, 0.2), 0, 0.6)
    elif cid == "gl_throw": p(air(L, 0.1, 0.6), 0, 0.9); x = level(fit(take(WHOOSH, 0.05, 0.05 + (L - 0.1) * 1.5, 1.5, 60, 2200, 0.03, 0.1), L - 0.1)); t = np.arange(len(x)) / SR; p(x * (0.62 + 0.38 * np.cos(2 * np.pi * 5.2 * t)) * swell(L - 0.1, 0.05, 0.1), 0.1, 0.85); p(grind(0.2, r, (1.0, 0.7)) * swell(0.2, 0.03, 0.12), 0.02, 0.6)
    elif cid == "gl_break": p(crash(L, r, 1.55, 0.5), 0, 1.0); p(slam(0.5, r, 0.7, 0.6, 1.2), 0.2, 0.5); p(slam(L - 0.36, r, 0.6, 0.52, 1.4), 0.36, 0.42)   # the stone bursts, then two large pieces come down
    elif cid == "gl_split": p(crash(0.5, r, 1.05, 0.66), 0, 1.0); p(slam(0.45, r, 0.85, 0.6), 0.25, 0.7); p(slam(L - 0.38, r, 0.8, 0.52), 0.38, 0.65)
    elif cid == "gl_past": p(air(0.2, 0.12, 0.8), 0, 0.6); p(crash(L - 0.13, r, 1.3, 0.52), 0.13, 1.0)
    else: raise KeyError(cid)
    return np.tanh(1.15 * bare(level(o, 0.32), 1.5, 0.8))


if __name__ == "__main__": sys.exit(main("gravelayer", "gravelayer_cues.json", build, {"gl_rest", "gl_tamp_2", "gl_break"}, {"gl_wake", "gl_leave", "gl_raise", "gl_turn", "gl_heave", "gl_leap"}))
