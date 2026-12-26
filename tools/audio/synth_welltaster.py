#!/usr/bin/env python3
"""Sounds of the Welltaster, a normal enemy: the man who drank the first mouthful of the village well every dawn. His throat is full of it: he speaks through water, a deep torn voice that bubbles and
gulps, never clear until the last mouthful. His water is heavy and burns: it is drawn in, comes over in one mass, and hisses out low. His wings are large and of leather, one deep stroke at a time.
Nothing rings, nothing knocks. Tools: beast_kit.py; every recording is CC0 and was in the project already.

  python3 tools/audio/synth_welltaster.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/welltaster_cues.json
"""
import sys

import numpy as np
import beast_kit as kit
from beast_kit import N, SR, back, band, bare, bend, fit, grain, level, main, place, shape, swell

HURT, GROWL, GROAN, DEMON, SOULS, BREATH = 442966, 559953, 435149, 515856, 211872, 353147
SPLASH, SLOSH, HANDS, DIVE, DRAIN, RUMBLE, FALLS, DROPS = 442773, 676380, 637974, 529794, 422655, 885125, 379905, 607071
WINGS, FLUTTER, LEATHER, BONES = 596541, 651753, 664929, 202102
RUSH, BURST, BALL, FLASH = 244926, 186932, 431174, 260555
WHOOSH, SWOOSH, AXE, RIP, WET = 523978, 475135, 147290, 522168, 521958
GRIND, DEBRIS, QUAKE, ROCK = 347149, 703247, 531862, 524312


def real(i, a, L, pitch=1.0, lo=60, hi=9000, on=0.0008):
    n = len(kit.recording(i)) / SR; w = min(L * pitch + 0.02, n - 0.01); a = max(0.0, min(a, n - w - 0.005)); return level(fit(kit.take(i, a, a + w, pitch, lo, hi, on, 0.03), L))


def gargle(L, r, a=0.9, pitch=0.62):
    """Water moved by breath: a drain that swallows, slowed until each gulp is heard."""
    return level(real(DRAIN, a, L, pitch, 90, 3200, 0.02) + 0.6 * real(DRAIN, a + 0.7, L, pitch * 0.72, 70, 2200, 0.02))


def voice(rec, a, L, p0, p1, r, wet=0.8, rough=0.5):
    """His voice: a deep throat bent from one speed to the other, a demon an octave under it, and all of it through the water that stands in his neck."""
    m = max(p0, p1); x = level(fit(bend(real(rec, a, L * m + 0.1, 1.0, 45, 6000, 0.01), p0, p1), L)); x = level(x + 0.55 * level(band(np.tanh(4.5 * x), 320, 2600)) + 0.6 * kit.throat(DEMON, 0.3, L, r, (0.62, 0.5), 0.8, 45, 1400, (10, 30)))
    g = gargle(L, r); e = np.abs(band(g, 60, 900)); w = N(0.012); e = np.convolve(e, np.ones(w) / w, "same"); e = e / (np.percentile(e, 92) + 1e-9); return level(x * (1 - rough + rough * np.clip(e, 0, 1.3)) + 0.45 * wet * g * (0.3 + np.convolve(np.abs(x), np.ones(w) / w, "same") * 3))


def stroke(L, at=0.10, size=1.0, pitch=0.62):
    """One stroke of the wings: the skins fill, a deep push of air at second `at`, the edges flutter after it."""
    t = np.arange(N(L)) / SR; o = np.zeros(N(L)); push = np.where(t < at, (t / at) ** 2.4, np.exp(-(t - at) / (0.10 * size)))
    place(o, real(WHOOSH, 0.1, L, 1.25, 95, 2200, 0.02) * push, 0, 0.9); place(o, real(SWOOSH, 0.02, L, pitch, 130, 3400, 0.01) * push, 0, 1.0)
    place(o, shape(real(WINGS, 2.24, min(L, 0.6), pitch, 95, 4200), 0.06 * size, 0.09 * size, 0.004), max(0.0, at - 0.03), 1.35); place(o, real(FLUTTER, 1.45, L, 0.7, 90, 2600, 0.02) * swell(L, at + 0.05, max(0.05, L - at - 0.06)) * 0.4, 0, 1.0); return level(o)


def splash(L, size=1.0, pitch=0.7, burn=0.6):
    """A mass of water that strikes and burns: broad and deep at once, held some 0.1 s, then foam and low fire. No drop, no bubble stands in front of it."""
    o = np.zeros(N(L)); t = np.arange(N(L)) / SR
    place(o, np.tanh(2.2 * shape(real(SPLASH, 0.0, L, pitch, 55, 4200, 0.002), 0.09 * size, 0.12 * size, 0.004) * 3), 0, 0.8); place(o, shape(real(DIVE, 0.0, L, pitch * 0.9, 60, 5000, 0.001), 0.06 * size, 0.10 * size, 0.003), 0, 0.9)
    place(o, kit.weight(L, 0.9 * size), 0.0, 0.55); place(o, real(FALLS, 2.0, L, 0.8, 120, 5200, 0.02) * np.exp(-t / (0.16 * size)) * np.minimum(1, t / 0.03), 0.01, 0.55)
    place(o, shape(real(BALL, 0.0, L, 0.72, 50, 4200), 0.09 * size, 0.15 * size, 0.006), 0.004, 0.8 * burn); place(o, real(RUSH, 0.35, L, 0.85, 60, 2800, 0.02) * np.exp(-t / (0.2 * size)), 0.02, 0.6 * burn); return level(o)


def flame(L, r, up=0.1): return level(real(RUSH, 0.35, L, 0.8, 55, 3000, 0.02) * grain(L, r, 6, 20, 0.5) + 0.5 * real(BURST, 1.7, L, 0.7, 120, 4600, 0.02)) * swell(L, up, L * 0.6)
def suck(L, r): return level(back(splash(L, 1.3, 0.7, 0.5)) + 0.8 * gargle(L, r) * swell(L, L * 0.8, 0.03, 1.6)) * swell(L, L * 0.92, 0.02, 1.5)
def pouring(L, a=9.0, pitch=0.75): return level(real(FALLS, a, L, pitch, 200, 5200, 0.03) + 0.9 * real(HANDS, 1.0, L, 0.8, 140, 4800, 0.03) + 0.5 * real(RUMBLE, 1.2, L, 0.8, 60, 900, 0.03))
def stone(L, r, pitch=0.7, rough=0.7): return level(np.tanh(2.0 * real(GRIND, 0.12, L, pitch, 70, 3400, 0.03) * 3) * grain(L, r, 8, 24, rough) + 0.6 * real(ROCK, 0.2, L, 0.7, 90, 3000, 0.02) * swell(L, 0.05, L * 0.6))
def crumbs(L): t = np.arange(N(L)) / SR; return real(DEBRIS, 0.9, L, 0.95, 400, 6000, 0.02) * np.exp(-t / 0.2)
def slap(L, r): return level(shape(real(WET, 0.0, L, 0.62, 70, 3600), 0.05, 0.06, 0.003) + 0.8 * shape(real(SLOSH, 0.08, L, 0.7, 120, 4200), 0.05, 0.10, 0.004) + 0.5 * kit.weight(L, 0.5))


def hook(L, r, size=1.0):
    """The horn hook goes through: a smooth glide of the edge, then the flesh it opens and the weight of the tail behind it."""
    o = np.zeros(N(L)); place(o, shape(real(AXE, 0.0, L, 0.86, 500, 6500), 0.05, 0.05, 0.004), 0, 0.7); place(o, shape(real(RIP, 0.02, L, 0.75, 110, 4600), 0.08 * size, 0.09 * size, 0.004), 0.02, 1.0); place(o, kit.weight(L, 0.95 * size), 0.025, 0.7); place(o, splash(L, 0.7 * size, 0.85, 0.7), 0.03, 0.6); return level(o)


def slither(L, r, p0=0.6, p1=0.95):
    """The tail runs over the stones: hide dragged, its thorns rattling dully, leather that stretches."""
    m = max(p0, p1); x = level(fit(bend(real(BONES, 1.0, L * m + 0.1, 1.0, 120, 2600, 0.02), p0, p1), L)); return level(0.55 * x + 0.9 * real(GRIND, 0.1, L, 1.1, 180, 3600, 0.03) * grain(L, r, 14, 40, 0.6) + 0.6 * real(LEATHER, 0.55, L, 0.7, 80, 2400, 0.02))


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L)); p = lambda x, at=0.0, g=1.0: place(o, x, at, g)
    if cid == "wt_clap": p(slap(L, r), 0.02, 1.0); p(crumbs(L), 0.05, 0.35)
    elif cid == "wt_pull": p(voice(GROAN, 0.7, 0.5, 0.75, 0.95, r) * swell(0.5, 0.18, 0.12), 0, 1.0); p(stone(0.42, r, 0.6) * swell(0.42, 0.25, 0.08), 0.02, 0.5); p(slither(0.18, r, 1.0, 0.7) * swell(0.18, 0.04, 0.08), 0.29, 0.9); p(slap(L - 0.41, r), 0.41, 1.0); p(crumbs(L - 0.4), 0.42, 0.6)
    elif cid == "wt_haul": p(voice(GROAN, 0.6, L, 0.62, 1.0, r, 1.0) * swell(L, L * 0.8, 0.05, 1.2), 0, 1.0); p(stone(L, r, 0.75, 0.8) * swell(L, L * 0.6, 0.08), 0, 0.55); p(real(LEATHER, 1.6, L, 0.7, 80, 2600, 0.02) * swell(L, L * 0.7, 0.05), 0, 0.5)
    elif cid == "wt_out": p(stroke(L, 0.06, 1.3, 0.55), 0, 1.0); p(splash(L - 0.05, 1.25, 0.62), 0.05, 1.0); p(voice(GROWL, 0.0, 0.62, 0.72, 0.55, r) * swell(0.62, 0.05, 0.4), 0.09, 0.8)
    elif cid == "wt_sink": p(stone(L, r, 0.55, 0.8) * swell(L, 0.06, L * 0.6), 0, 1.0); p(crumbs(L), 0.02, 0.5); p(gargle(L, r) * swell(L, 0.1, L * 0.6), 0, 0.5)
    elif cid == "wt_hurt": p(voice(HURT, 0.0, L, 0.72, 0.55, r, 0.7) * swell(L, 0.015, L * 0.6), 0, 1.0); p(slap(L, r), 0.0, 0.7)
    elif cid == "wt_drop": p(voice(HURT, 0.0, 0.55, 0.62, 0.42, r) * swell(0.55, 0.02, 0.35), 0, 0.95); p(stroke(0.35, 0.08, 0.7, 0.8), 0.18, 0.5); p(slap(L - 0.55, r), 0.55, 1.0); p(kit.weight(L - 0.55, 1.1), 0.55, 0.8); p(pouring(L - 0.6) * swell(L - 0.6, 0.06, L * 0.4), 0.6, 0.9)
    elif cid == "wt_lift": p(suck(0.45, r), 0, 0.8); p(voice(GROWL, 0.0, 0.6, 0.5, 0.75, r) * swell(0.6, 0.35, 0.2), 0.05, 0.8); p(stroke(L - 0.4, 0.12, 1.15), 0.4, 1.0); p(flame(L - 0.45, r), 0.45, 0.5)
    elif cid == "wt_fall": p(voice(HURT, 0.0, 0.5, 0.6, 0.38, r) * swell(0.5, 0.02, 0.35), 0, 1.0); p(slap(L - 0.31, r), 0.31, 0.9); p(kit.weight(L - 0.31, 1.0), 0.31, 0.7); p(back(flame(0.3, r)), 0.38, 0.6)
    elif cid == "wt_drink":                                                                      # clean water now, the only clear sound he has: it runs, he swallows it, and the breath goes out of him
        p(real(HANDS, 1.4, 0.45, 1.0, 250, 6500, 0.05) * swell(0.45, 0.12, 0.2), 0, 0.6); p(shape(real(DRAIN, 0.0, 0.3, 0.8, 90, 2600, 0.01), 0.07, 0.07, 0.02), 0.2, 0.9); p(real(BREATH, 0.45, L - 0.36, 0.62, 80, 2600, 0.05) * swell(L - 0.36, 0.12, (L - 0.36) * 0.7), 0.36, 1.0); p(shape(real(DROPS, 2.35, 0.5, 0.75, 160, 4200, 0.004), 0.05, 0.12), L - 0.55, 0.35)
    elif cid == "wt_look": p(flame(L, r, 0.12), 0, 1.0); p(voice(GROWL, 0.05, L, 0.5, 0.56, r, 1.0) * swell(L, 0.15, L * 0.5), 0, 0.7)
    elif cid == "wt_fly": p(stroke(L, 0.09, 1.35, 0.55), 0, 1.0); p(real(SWOOSH, 0.0, L - 0.1, 0.62, 140, 3600, 0.03) * swell(L - 0.1, (L - 0.1) * 0.8, 0.05, 1.5), 0.1, 0.8)
    elif cid == "wt_scoop": p(stroke(L, 0.1, 0.9), 0, 0.6); p(suck(0.12, r), 0, 0.5); p(splash(L - 0.12, 0.95, 0.78), 0.12, 1.0)
    elif cid == "wt_draw": p(suck(L, r), 0, 1.0); p(voice(GROWL, 0.0, L, 0.5, 0.7, r) * swell(L, L * 0.8, 0.05), 0, 0.5)
    elif cid == "wt_press": p(stroke(L, 0.1, 1.0, 0.6), 0, 0.65); p(splash(L - 0.12, 1.3, 0.6, 1.0), 0.12, 1.0); p(voice(GROWL, 0.0, 0.5, 0.8, 0.6, r) * swell(0.5, 0.02, 0.35), 0.1, 0.55)
    elif cid == "wt_coil": p(slither(L, r, 0.7, 0.6) * swell(L, L * 0.5, L * 0.3), 0, 0.9); p(voice(GROWL, 0.05, L, 0.52, 0.6, r) * swell(L, L * 0.5, L * 0.3), 0, 0.5)
    elif cid == "wt_pay": p(stroke(L, 0.1, 1.2, 0.58), 0, 0.9); p(slither(L - 0.06, r, 0.75, 1.1) * swell(L - 0.06, 0.1, 0.3), 0.06, 1.0); p(flame(L - 0.1, r), 0.1, 0.35)
    elif cid == "wt_yank": p(stroke(L, 0.1, 0.9), 0, 0.6); p(slither(0.16, r, 1.1, 1.4) * swell(0.16, 0.12, 0.03), 0, 0.8); p(hook(L - 0.12, r), 0.12, 1.0)
    elif cid == "wt_swing": p(real(WHOOSH, 0.1, L, 1.0, 60, 2200, 0.03) * swell(L, L * 0.6, L * 0.35), 0, 1.0); p(slither(L, r, 0.9, 0.8) * swell(L, L * 0.4, L * 0.4), 0, 0.5)
    elif cid == "wt_lash": p(stroke(L, 0.09, 1.15, 0.6), 0, 0.7); p(real(SWOOSH, 0.0, 0.14, 1.1, 200, 5000, 0.01) * swell(0.14, 0.12, 0.015, 1.6), 0, 0.8); p(hook(L - 0.13, r, 1.35), 0.13, 1.0); p(kit.shape(real(QUAKE, 0.0, L - 0.13, 0.95, 60, 3800), 0.08, 0.12, 0.002), 0.13, 0.7); p(crumbs(L - 0.2), 0.2, 0.45)
    elif cid == "wt_rise": p(stroke(L, 0.1, 1.3, 0.55), 0, 1.0); p(voice(GROWL, 0.0, L - 0.1, 0.6, 0.8, r) * swell(L - 0.1, 0.12, 0.25), 0.1, 0.5)
    elif cid == "wt_gale": p(stroke(L, 0.1, 1.25, 0.58), 0, 0.9); p(flame(L - 0.08, r, 0.22), 0.08, 0.8); p(real(SWOOSH, 0.0, L - 0.08, 0.6, 90, 3600, 0.02) * swell(L - 0.08, 0.27, L - 0.4, 1.3), 0.08, 0.8); p(shape(splash(L - 0.35, 0.8, 0.8, 1.0), 0.06, 0.1), 0.35, 0.8)
    elif cid == "wt_open": p(stone(L, r, 0.62, 0.8) * swell(L, 0.12, L * 0.5), 0, 1.0); p(pouring(L * 0.75, 6.0) * swell(L * 0.75, 0.15, 0.3), 0, 0.6); p(crumbs(L - 0.1), 0.1, 0.5); p(real(RUMBLE, 1.0, L, 0.62, 45, 800, 0.05) * swell(L, L * 0.85, 0.05, 1.4), 0, 0.8)
    elif cid == "wt_well":                                                                       # it is held back for a breath, then all of it comes up
        p(suck(0.16, r), 0, 0.6); p(stroke(0.6, 0.12, 1.2), 0.02, 0.5); p(splash(L - 0.16, 1.9, 0.52, 1.0), 0.16, 1.1); x = pouring(L - 0.2, 12.0, 0.7); t = np.arange(len(x)) / SR; p(x * np.minimum(1, t / 0.08) * np.exp(-t / 0.36), 0.2, 0.85); p(voice(SOULS, 1.2, L - 0.2, 0.55, 0.45, r, 0.6) * swell(L - 0.2, 0.08, L * 0.6), 0.2, 0.4)
    else: raise KeyError(cid)
    return np.tanh(1.15 * bare(level(o, 0.32), 1.45, 0.85))


if __name__ == "__main__": sys.exit(main("welltaster", "welltaster_cues.json", build, {"wt_press", "wt_lash", "wt_well", "wt_out"}, {"wt_look", "wt_coil", "wt_sink", "wt_swing", "wt_drink", "wt_clap"}))
