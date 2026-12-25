#!/usr/bin/env python3
"""Sounds of Bloodmail, a normal enemy: a suit of armour nobody ever wore, full of altar blood. It has no throat: what is heard of it is a draught drawn through an empty iron shell and a slow heart that knocks
on the plates from inside. Everything it does has weight and iron in it, and something wet underneath. Its glaive is not a clean blade: heavy air, a shear of thick iron, then flesh. Nothing rings, nothing echoes.
None of the kit's `edge`, `blade` or `haunt`. Tools: beast_kit.py; every recording is CC0 and was in the project already.

  python3 tools/audio/synth_bloodmail.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/bloodmail_cues.json
"""
import sys

import numpy as np
import beast_kit as kit
from beast_kit import N, SR, back, band, bare, bend, fit, grain, level, main, noise, place, shape, swell

THUD, SLAM, CLANK, DROID, HIT, SCRAPE, DRAG = 640204, 841804, 616492, 589621, 434896, 530075, 207843
SWING, WHOOSH, GUT, WET, GROSS, STAB = 215160, 523978, 522168, 521958, 641040, 385966
SPLASH, WAVE, DRAIN, DROPS = 676380, 637974, 422655, 607071
SUCK, GASP, BREATH, BOOM, BONE, ROCK, DEBRIS, PLATES = 453850, 798649, 353147, 825864, 574752, 109360, 703247, 443746


def take(i, a, b, *rest, **k):
    """A cut that would run past the recording's end slides back into it."""
    n = len(kit.recording(i)) / SR; w = min(b - a, n - 0.01); a = max(0.0, min(a, n - w - 0.005)); return kit.take(i, a, a + w, *rest, **k)


def peak(i, before, after, pitch=1.0, lo=90, hi=6000):
    """The loudest blow of a recording, from `before` s ahead of it."""
    x = kit.recording(i); w = N(0.004); e = np.convolve(np.abs(x), np.ones(w) / w, "same"); p = int(np.argmax(e)) / SR; a = max(0.0, p - before * pitch); return take(i, a, a + (before + after) * pitch, pitch, lo, hi, 0.0005, 0.02)


def shell(x, size=1.0, wet=0.75):
    """Heard inside an empty breastplate: five short, dull modes of thick iron. They colour, they do not ring."""
    o = np.zeros(len(x)); f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x); H = np.zeros(len(f))
    for m, q, g in ((148, 5, 1.0), (262, 6, 1.0), (433, 7, 0.9), (715, 7, 0.65), (1180, 6, 0.4)): c = m / size; H += g / (1 + ((f - c) / (c / q)) ** 2)
    o = np.fft.irfft(X * H, len(x)); return (1 - wet) * level(x) + wet * level(o)


def draught(L, r, pitch=(0.8, 0.6), a=0.3, rough=0.5):
    """Its voice: air pulled through the visor into nothing. A last gasp lies in it, the armour gives it a chest."""
    p = max(pitch); x = level(fit(bend(take(SUCK, a, a + L * p + 0.15, 1.0, 90, 5000, 0.02, 0.1), *pitch), L)) + 0.8 * level(fit(bend(take(GASP, 0.1, 0.1 + L * p + 0.15, 1.0, 90, 4200, 0.02, 0.1), *pitch), L))
    return level(np.tanh(2.2 * shell(x, 1.0, 0.8)) * grain(L, r, 9, 30, rough))


def beat(size=1.0):
    """One knock of the heart against the plate."""
    o = np.zeros(N(0.3)); place(o, shape(take(BOOM, 0.0, 0.5, 1.1, 45, 330), 0.03 * size, 0.035 * size, 0.004), 0, 1.0); place(o, shape(take(WET, 0.02, 0.3, 0.6, 90, 900), 0.02, 0.03, 0.003), 0.004, 0.5)
    return np.tanh(2.6 * shell(o, 1.25, 0.5) / 0.3) * 0.5


def iron(size=1.0, pitch=0.7, k=0):
    """Plate on plate: short, thick, dead."""
    o = np.zeros(N(0.35)); place(o, shape(peak((THUD, SLAM, CLANK, HIT)[k % 4], 0.002, 0.3, pitch, 110, 4600), 0.016 * size, 0.026 * size, 0.0005), 0, 1.0); place(o, shape(take(DROID, 0.05 + 0.2 * k, 0.4 + 0.2 * k, pitch, 200, 5000), 0.02 * size, 0.03 * size, 0.001), 0.012, 0.5); return level(shell(o, 1.1 / size ** 0.3, 0.45))


def rattle(L, r, pitch=0.8, a=0.2):
    """The empty suit shaken: loose plates, no body to hold them."""
    return level(shell(fit(take(PLATES, a, a + L * pitch, pitch, 180, 5200, 0.005, 0.1), L), 0.9, 0.5) * grain(L, r, 8, 26, 0.6))


def air(L, at, pitch=0.7, tail=0.07):
    """The glaive's way through the air: a broad heavy stroke, loudest as it lands."""
    t = np.arange(N(L)) / SR; x = level(fit(take(WHOOSH, 0.0, L * pitch + 0.05, pitch, 60, 3200, 0.01, 0.1), L)) + 0.8 * level(fit(take(SWING, 0.02, 0.02 + L * pitch, pitch, 160, 6000, 0.005, 0.1), L)); return level(x) * np.where(t < at, np.minimum(t / at, 1) ** 2.0, np.exp(-np.maximum(t - at, 0) / tail))


def cleave(size=1.0, pitch=0.75):
    """The head bites: a snap of thick iron, sheared, the weight of the shaft right behind."""
    o = np.zeros(N(0.4)); place(o, shape(peak(HIT, 0.001, 0.3, pitch, 700, 8500), 0.012, 0.02 * size, 0.0003), 0, 1.3); place(o, shape(take(SCRAPE, 0.35, 0.7, 0.8 * pitch, 600, 7000), 0.035 * size, 0.04 * size, 0.0006), 0.004, 1.0)
    place(o, shape(peak(SLAM, 0.001, 0.4, 0.8 * pitch, 80, 1800), 0.025 * size, 0.04 * size, 0.001), 0.002, 0.9); place(o, shape(take(BOOM, 0.0, 0.6, 0.9, 50, 480), 0.03 * size, 0.045 * size, 0.003), 0.003, 0.8); return np.tanh(2.4 * o / np.abs(o).max()) * 0.7


def flesh(L, r, size=1.0, pitch=0.8, a=0.05):
    """What it is for: opened, wet, short."""
    o = np.zeros(N(L)); place(o, shape(fit(take(GUT, a, a + L * pitch, pitch, 120, 6000, 0.001, 0.1), L), 0.07 * size, 0.08 * size, 0.001), 0, 1.0); place(o, shape(peak(GROSS, 0.003, 0.35, pitch, 90, 4200), 0.04 * size, 0.05 * size, 0.001), 0, 0.8); place(o, spill(L, r, 1.1, 0.4), 0.02, 0.3 * size); return level(o)


def spill(L, r, pitch=0.7, a=0.0):
    """Thick blood on stone: slapped water, darkened and slowed."""
    return level(band(level(fit(take(SPLASH, a, a + L * pitch, pitch, 90, 2600, 0.003, 0.15), L)) + 0.6 * level(fit(take(WAVE, 0.3 + a, 0.3 + a + L * pitch, pitch, 120, 2400, 0.01, 0.15), L)), 90, 2600))


def gurgle(L, r, pitch=(0.6, 0.8), a=1.0): return level(fit(bend(take(DRAIN, a, a + L * max(pitch) + 0.1, 1.0, 90, 2600, 0.02, 0.1), *pitch), L) * grain(L, r, 7, 24, 0.6))


def stones(L, size=1.0, pitch=0.8): return shape(fit(take(DEBRIS, 0.02, 0.02 + L * pitch, pitch, 150, 5000, 0.002, 0.2), L), 0.06 * size, 0.08 * size, 0.002)


def drag(L, r, pitch=0.7): return level(shell(fit(take(DRAG, 0.3, 0.3 + L * pitch, pitch, 200, 4200, 0.02, 0.1), L), 1.0, 0.4) * grain(L, r, 18, 55, 0.6))


def spear(r, pitch=1.0):
    """One spear out of the floor: stone cracks, something hard and wet goes up past the ear."""
    o = np.zeros(N(0.32)); place(o, shape(take(BONE, 0.1 + 0.3 * pitch, 0.5 + 0.3 * pitch, 0.62 * pitch, 160, 5200, 0.0005), 0.014, 0.024, 0.0005), 0, 1.1); place(o, shape(peak(STAB, 0.002, 0.3, 0.85 * pitch, 200, 6500), 0.02, 0.04, 0.0006), 0.006, 0.9); place(o, shape(take(SCRAPE, 0.55, 0.85, 1.1 * pitch, 900, 7500), 0.02, 0.04, 0.001), 0.004, 0.45); return level(o)


def cordage(L, r, pitch=(0.5, 0.9)):
    """A rope of blood drawn tight: something tough and wet that stretches and does not break."""
    return level(np.tanh(2.0 * level(fit(bend(take(GUT, 0.1, 0.1 + L * max(pitch) + 0.1, 1.0, 120, 3600, 0.02, 0.1), *pitch), L)) * grain(L, r, 22, 60, 0.75) / 3))


def spin(L, r, pitch=0.9):
    """Plates that turn over and over in the air: wind chopped by their flat sides, faster and slower."""
    t = np.arange(N(L)) / SR; w = 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * (5.5 * t + 3.0 * t * t))) ** 2; return level(level(fit(take(WHOOSH, 0.02, 0.02 + L * pitch, pitch, 160, 4200, 0.01, 0.1), L)) * w + 0.35 * rattle(L, r, 1.0, 0.6) * w)


def big(x):
    """The same shell half as large again: everything a fifth lower and thicker."""
    return level(np.tanh(1.8 * shell(x, 1.6, 0.65)) + 0.5 * level(band(x, 45, 260)))


# ---- the attacks: whole recordings, cut and slowed and nothing else, so that iron stays iron ----
SUIT, CLING, METAL, BEND, SWINGS, AXE, CHOP = 760848, 505669, 591380, 556714, 353708, 189218, 536528
GUTS, SPLAT, CREAK, GROWL, ROAR, STEP, HEART, QUAKE, CRACK = 530919, 414296, 664929, 481642, 398908, 813056, 22440, 531862, 222521


def real(i, a, L, pitch=1.0, lo=60, hi=9500): return level(fit(take(i, a, a + L * pitch + 0.02, pitch, lo, hi, 0.0006, 0.03), L))


def plate(n, pitch=1.0):
    """One plate of a real suit let go or locked: five different ones."""
    i, a, h = ((SUIT, 3.92, 0.05), (SUIT, 8.02, 0.06), (SUIT, 8.655, 0.09), (SUIT, 4.89, 0.05), (CLING, 0.7, 0.05))[n]; return shape(real(i, a, 0.3, pitch, 90), h, 0.05, 0.0005)


def slam(pitch=1.0): return shape(real(METAL, 1.437, 0.4, pitch, 50), 0.07, 0.07, 0.0004)
def axe(pitch=1.0): return shape(real(AXE, 1.868, 0.35, pitch, 60), 0.05, 0.06, 0.0004)
def bite(pitch=1.0): return shape(real(CHOP, 0.268, 0.4, pitch, 60), 0.09, 0.08, 0.0006)
def heart(pitch=1.0): return level(band(np.tanh(4.0 * real(HEART, 0.0, 0.42, pitch, 50, 2500) / 0.3), 75, 2500))
def snarl(a, L, pitch): x = real(GROWL, a, L, pitch, 110, 7000); return level(x + 0.8 * level(band(np.tanh(5.0 * x), 350, 3800)))      # its roughness forward: a phone has no bass


def stroke(at, pitch=0.8, peak_at=1.45):
    """The glaive's way through the air: a real swing whose loudest moment (`peak_at` in the recording) falls on second `at`."""
    a = peak_at - at * pitch; L = at + 0.16; x = real(SWINGS, max(0.0, a), L, pitch, 50); t = np.arange(len(x)) / SR; return x * np.minimum(1, np.exp(-(t - at) / 0.06))


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L)); t = np.arange(N(L)) / SR
    if cid == "bm_strain":   # it winds itself up until the shoulder gives: leather and iron drawn out, the heart ahead of it
        place(o, real(CREAK, 0.45, L, 0.72) * swell(L, L * 0.92, 0.02, 1.3), 0, 1.0); place(o, real(BEND, 0.7, L, 0.8, 120, 5000) * swell(L, L * 0.92, 0.02, 1.8), 0, 0.7); place(o, real(SUIT, 5.6, L, 0.85) * swell(L, L * 0.7, 0.05), 0, 0.35); place(o, heart(1.0), 0.06, 0.6); place(o, heart(1.12), 0.42, 0.8)
    elif cid == "bm_loose":   # the arm tears off, 150 ms of air, the head bites
        place(o, shape(real(GUTS, 0.0, 0.3, 0.95), 0.06, 0.05, 0.001), 0, 0.8); place(o, plate(1, 1.0), 0, 0.7); place(o, stroke(0.15, 0.8, 1.45), 0, 0.9); place(o, bite(0.9), 0.15, 1.3); place(o, shape(real(SPLAT, 0.0, 0.3, 0.9), 0.05, 0.07, 0.002), 0.165, 0.4)
    elif cid == "bm_hang":   # the cord is taken in the other hand and comes tight
        place(o, real(CREAK, 3.0, L, 0.85) * swell(L, L * 0.9, 0.015, 1.4), 0, 1.0); place(o, real(GUTS, 0.75, L, 0.6, 100, 4000) * swell(L, L * 0.9, 0.02), 0, 0.5); place(o, heart(1.15), 0.05, 0.6)
    elif cid == "bm_home":   # torn back: 150 ms in it goes through him from behind, 300 ms in the shoulder shuts on it
        place(o, stroke(0.15, 0.95, 0.37), 0, 0.9); place(o, bite(1.0), 0.15, 1.2); place(o, shape(real(GUTS, 0.0, 0.3, 0.85), 0.05, 0.05, 0.001), 0.16, 0.7); place(o, slam(0.85), 0.3, 1.2); place(o, plate(2, 0.9), 0.3, 0.9); place(o, plate(3, 1.05), 0.37, 0.4)
    elif cid == "bm_plant":   # the glaive goes into the floor to its shoulders
        place(o, axe(0.75), 0, 1.2); place(o, shape(real(QUAKE, 0.0, L, 1.3, 60, 4000), 0.03, 0.06, 0.001), 0, 0.7); place(o, plate(1, 0.85), 0.03, 0.6); place(o, real(SUIT, 5.5, 0.35, 1.0) * swell(0.35, 0.02, 0.25), 0.06, 0.3)
    elif cid == "bm_open":   # every lock lets go, one after another; the plates turn through the air
        for k, (q, n, z) in enumerate(((0.0, 2, 0.95), (0.05, 0, 1.0), (0.1, 3, 0.95), (0.15, 1, 1.1), (0.21, 4, 1.0))): place(o, plate(n, z), q, 1.0 - 0.1 * k)
        place(o, shape(real(GUTS, 0.0, 0.3, 0.8), 0.05, 0.06, 0.001), 0.0, 0.5); place(o, real(SUIT, 5.45, L, 1.05) * swell(L, 0.12, 0.3), 0, 0.6); place(o, stroke(0.34, 0.5, 1.45), 0.0, 0.7); place(o, draught(L, r, (0.7, 0.42)) * swell(L, 0.2, 0.2), 0, 0.45)
    elif cid == "bm_shut":   # 100 ms in: the whole suit shuts on him, and grows thorns inwards
        place(o, stroke(0.1, 0.8, 0.37), 0, 0.5); place(o, slam(0.78), 0.1, 1.3); place(o, shape(real(CLING, 0.7, 0.3, 0.8), 0.07, 0.06, 0.0005), 0.105, 0.8); place(o, plate(2, 0.8), 0.112, 1.0); place(o, plate(3, 0.9), 0.135, 0.7); place(o, bite(0.85), 0.13, 0.8); place(o, shape(real(QUAKE, 0.0, 0.5, 1.1, 45, 2500), 0.05, 0.07, 0.001), 0.1, 0.6)
    elif cid == "bm_unfit":   # it does not fit: thrown open, home through the air, locked on from below; the helm last, and a sigh in it
        place(o, shape(real(CLING, 0.7, 0.35, 1.0), 0.06, 0.06, 0.0005), 0, 0.8); place(o, stroke(0.25, 0.6, 1.45), 0.02, 0.5); place(o, real(SUIT, 7.0, 0.4, 1.0) * swell(0.4, 0.2, 0.08), 0.03, 0.4)
        for k, (q, n, z) in enumerate(((0.33, 0, 1.0), (0.38, 4, 0.95), (0.43, 1, 0.9), (0.53, 2, 0.8))): place(o, plate(n, z), q, 0.7 + 0.15 * k)
        place(o, draught(L - 0.5, r, (0.9, 0.5)) * swell(L - 0.5, 0.03, 0.2), 0.5, 0.4)
    elif cid == "bm_pour":   # it throws its head back and lets everything run out of the joints
        place(o, real(SPLAT, 0.95, L, 0.7, 80, 5000) * swell(L, 0.03, 0.2), 0, 1.0); place(o, real(GUTS, 0.3, L, 0.6, 90, 4000) * swell(L, 0.05, 0.25), 0, 0.5); place(o, draught(L, r, (0.95, 0.4)) * swell(L, 0.04, L * 0.6), 0, 0.55); place(o, plate(0, 0.8), 0, 0.4)
    elif cid == "bm_giant":   # something of the same shape stands up out of the pool: a growl inside iron, a foot that shakes the floor
        place(o, snarl(1.0, L, 0.8) * swell(L, 0.16, 0.22), 0, 1.2); place(o, shape(real(SPLAT, 0.0, 0.35, 0.65), 0.08, 0.08, 0.002), 0, 0.7); place(o, shape(real(STEP, 0.56, 0.4, 0.85), 0.1, 0.09, 0.002), 0.3, 1.0); place(o, plate(2, 0.65), 0.33, 0.6); place(o, heart(0.85), 0.03, 0.7)
    elif cid in ("bm_great_1", "bm_great_2"):   # its glaive: 200 ms of a very broad stroke, then a beam of iron
        s = cid[-1] == "2"; place(o, stroke(0.2, 0.72 if s else 0.58, 1.45), 0, 1.1); place(o, stroke(0.2, 0.55 if s else 0.45, 0.37), 0, 0.5); place(o, bite(0.82 if s else 0.68), 0.2, 1.2); place(o, axe(0.72 if s else 0.6), 0.2, 0.9); place(o, shape(real(STEP, 0.7, 0.35, 0.9, 45, 2500), 0.05, 0.07, 0.002), 0.2, 0.6); place(o, shape(real(SPLAT, 0.0, 0.3, 0.8), 0.04, 0.06, 0.002), 0.22, 0.35)
    elif cid == "bm_raise":   # both hands, over the head: it growls, the iron bends, the heart runs, and all of it stops before the blow
        g = swell(L, L * 0.85, 0.05, 1.2); place(o, snarl(0.35, L, 0.95) * g, 0, 1.2); place(o, real(BEND, 0.6, L, 0.7, 120, 4500) * g, 0, 0.45); place(o, real(CREAK, 0.4, L, 0.65) * g, 0, 0.3)
        for k, b in enumerate((0.02, 0.4, 0.7)): place(o, heart(0.95 + 0.14 * k), b, 0.7 + 0.2 * k)
    elif cid == "bm_chop":   # 160 ms in: it roars, the floor is split and what ran under it stands up in thorns
        place(o, real(ROAR, 1.95, 0.75, 0.9, 70, 7000) * swell(0.75, 0.06, 0.45), 0, 0.8); place(o, stroke(0.16, 0.7, 1.45), 0, 1.0); place(o, real(QUAKE, 0.0, L - 0.16, 1.05, 70, 8000) * swell(L - 0.16, 0.001, 0.5), 0.16, 1.3); place(o, bite(0.75), 0.16, 0.9); place(o, axe(0.6), 0.16, 0.9); place(o, slam(0.65), 0.165, 0.5)
        place(o, real(CRACK, 1.95, L - 0.18, 1.0, 120, 8000) * swell(L - 0.18, 0.01, 0.6), 0.18, 0.6)
        for k, q in enumerate((0.03, 0.065, 0.1)): place(o, shape(real(GUTS, 0.02 + 0.7 * (k > 0), 0.16, 1.2 + 0.12 * k), 0.03, 0.03, 0.0005), 0.16 + q, 0.45)
    elif cid == "bm_sink":   # it goes down into its own pool, the pool goes home, the shell takes a breath
        place(o, real(SPLAT, 1.0, 0.6, 0.6, 80, 4500) * swell(0.6, 0.04, 0.3), 0, 0.9); place(o, bend(snarl(2.0, 0.55, 0.85), 1.0, 0.6)[:N(0.6)] * 1.0, 0, 0.6); place(o, real(SUIT, 5.6, L - 0.45, 0.95) * swell(L - 0.45, 0.05, 0.15), 0.45, 0.5); place(o, heart(1.0), 0.5, 0.6)
    elif cid == "bm_cut":   # (event) the blow is settled in the hero
        place(o, bite(1.05), 0, 1.0); place(o, shape(real(SPLAT, 0.0, L, 1.0), 0.07, 0.08, 0.001), 0.005, 0.8)
    elif cid == "bm_through":   # (event) in at the front, out at the back
        place(o, bite(0.85), 0, 1.0); place(o, shape(real(GUTS, 0.0, L, 0.85), 0.16, 0.1, 0.001), 0.01, 1.0); place(o, shape(real(SPLAT, 1.0, L, 0.85), 0.12, 0.12, 0.003), 0.06, 0.6)
    elif cid == "bm_hurt":   # struck like a gong that has been filled with sand
        place(o, iron(1.3, 0.75, 1), 0, 1.0); place(o, rattle(L, r, 1.0, 0.7) * swell(L, 0.01, L * 0.8), 0.01, 0.6); place(o, draught(L, r, (1.1, 0.65)) * swell(L, 0.01, L * 0.7), 0.01, 0.9)
    elif cid == "bm_kneel":   # Break: knocked back, the glaive is driven in (0.42), the knee (0.54), the heart misses and stops
        place(o, iron(1.4, 0.7, 1), 0, 0.9); place(o, draught(0.75, r, (1.05, 0.35)) * swell(0.75, 0.02, 0.45), 0, 1.0); place(o, cleave(0.9, 0.6), 0.42, 0.8); place(o, iron(1.6, 0.5, 0), 0.54, 1.1); place(o, stones(L - 0.54), 0.54, 0.4); place(o, rattle(L - 0.55, r) * swell(L - 0.55, 0.01, 0.25), 0.55, 0.5); place(o, beat(0.8), 0.3, 0.7)
    elif cid == "bm_rise":   # the blood goes home; the heart strikes (0.2) and again (0.42), at 0.5 it tears the glaive out and stands
        place(o, back(gurgle(0.5, r, (0.5, 0.9), 0.6)) * swell(0.5, 0.35, 0.04), 0, 0.7); place(o, beat(1.3), 0.2, 1.2); place(o, beat(1.6), 0.42, 1.4); place(o, cleave(0.9, 0.85), 0.52, 0.6); place(o, rattle(L - 0.5, r) * swell(L - 0.5, 0.05, 0.25), 0.5, 0.6); place(o, draught(L - 0.42, r, (0.6, 1.0)) * swell(L - 0.42, 0.16, 0.25), 0.42, 1.1)
    elif cid == "bm_last":   # one more step (0.55) at the body it wanted; two beats, and the third does not come
        place(o, iron(1.3, 0.72, 1), 0, 1.0); place(o, draught(L, r, (0.95, 0.35)) * swell(L, 0.02, L * 0.6), 0, 1.0); place(o, beat(1.2), 0.3, 1.0); place(o, iron(1.0, 0.6, 0), 0.52, 0.7); place(o, beat(0.9), 0.6, 0.8)
    elif cid == "bm_heap":   # everything lets go at once; the helm comes last, knocks, knocks again, and lies
        place(o, shell(level(fit(take(DROID, 0.0, L * 0.8, 0.8, 90, 5200, 0.002, 0.3), L)), 1.0, 0.4) * np.exp(-np.maximum(t - 0.35, 0) / 0.22), 0.05, 0.9); place(o, spill(0.9, r, 0.6), 0.02, 0.6)
        for k, (q, s, p) in enumerate(((0.12, 1.0, 0.75), (0.21, 1.5, 0.5), (0.29, 1.1, 0.68), (0.36, 1.3, 0.58), (0.62, 1.1, 0.85), (0.8, 0.7, 0.95), (0.9, 0.5, 1.0))): place(o, iron(s, p, k), q, (0.8, 1.1, 0.8, 0.9, 1.0, 0.55, 0.35)[k])
        place(o, stones(0.8, 1.0, 0.7), 0.2, 0.35); place(o, draught(0.7, r, (0.45, 0.25)) * swell(0.7, 0.1, 0.5), max(0.0, L - 0.75), 0.3)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return bare(o, *((1.25, 0.95) if cid in REAL else (2.0 if cid in SOFT else 1.6, 0.75)))


REAL = {f"bm_{n}" for n in "strain loose hang home plant open shut unfit pour giant great_1 great_2 raise chop sink cut through".split()}
SOFT = {"bm_strain", "bm_hang", "bm_pour", "bm_sink", "bm_hurt"}
if __name__ == "__main__": sys.exit(main("bloodmail", "bloodmail_cues.json", build, {"bm_home", "bm_shut", "bm_through", "bm_chop"}, SOFT))
