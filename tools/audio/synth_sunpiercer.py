#!/usr/bin/env python3
"""Sounds of the Sunpiercer, a normal enemy: a drop of the dead sun with ash gathered round it. There is no man in him, so no groan and no words: his voice is a furnace drawing breath through ash, and
charcoal that splits. His weapon is heard before it is seen: a bow of burnt horn that creaks as it bends, a string that snaps like a whip, a shaft that hisses. An arrow goes in with a short dead stab, and
only then the fire opens. None of the kit's `edge`, `blade`, `haunt` or `weight`. Tools: beast_kit.py; every recording is CC0 and was in the project already.

  python3 tools/audio/synth_sunpiercer.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/sunpiercer_cues.json
"""
import sys

import numpy as np
import beast_kit as kit
from beast_kit import N, SR, back, band, bare, bend, fit, grain, level, main, noise, place, shape, swell

WHIP, SWISH, WHOOSH, FAR = 529925, 517877, 267887, 260555
STAB, BONE, STONE, GRIND, SCRAPE = 385966, 574752, 703247, 347149, 530075
FURNACE, BREATH, TORCH, BLOWN, FLASH, COMBUST = 157616, 353147, 249809, 491178, 539972, 412558
VORTEX, SUCK, IMPLODE, BOOM, RISER = 567241, 453850, 693655, 825864, 683667


def take(i, a, b, *rest, **k):
    """A cut that would run past the recording's end slides back into it."""
    n = len(kit.recording(i)) / SR; w = min(b - a, n - 0.01); a = max(0.0, min(a, n - w - 0.005)); return kit.take(i, a, a + w, *rest, **k)


def hiss(L, r, lo=1200, hi=7000, a=20, b=70):
    """Ash running, embers eating: dry, granular, no pitch."""
    return level(band(noise(L, r), lo, hi) * grain(L, r, a, b, 0.95))


def burn(L, r, pitch=0.9, a=2.0):
    """Fire with a body: a torch in the wind and what it eats."""
    return level(level(fit(take(TORCH, a, a + L * pitch + 0.05, pitch, 90, 5200, 0.02, 0.15), L)) + 0.6 * level(fit(take(BLOWN, 2.65, 2.65 + L * pitch, pitch, 250, 7000, 0.02, 0.2), L)) + 0.3 * hiss(L, r))


def furnace(L, r, pitch=(0.62, 0.5), a=0.3):
    """His voice: a furnace door opened and the draught going through ash. A creature's breath gives it a throat, nothing gives it words."""
    f = level(fit(bend(take(FURNACE, a, a + L * max(pitch) + 0.15, 1.0, 60, 3600, 0.02, 0.1), *pitch), L)); b = level(fit(bend(take(BREATH, 0.2, 0.2 + L * max(pitch) + 0.15, 1.0, 120, 4200, 0.02, 0.1), *pitch), L))
    x = f + 0.7 * b; return level(np.tanh(2.6 * level(x)) * grain(L, r, 14, 44, 0.75) + 0.35 * hiss(L, r))


def char(size=1.0, k=0, pitch=0.6):
    """Charcoal splitting: two or three dull, dry cracks."""
    o = np.zeros(N(0.4))
    for i, (t, g) in enumerate(((0, 1.0), (0.028, 0.7), (0.07, 0.5))):
        place(o, shape(take(BONE, 0.1 + 0.23 * (i + k), 0.45 + 0.23 * (i + k), pitch - 0.05 * i, 180, 4200, 0.0005), 0.014 * size, 0.022 * size, 0.0005), t, g)
    return level(o)


def creak(L, r, a=0.75, b=1.15, bite=1.0):
    """Horn and fire bent past what they bear: it slips and catches, tighter and higher the further it goes, and stops when he holds."""
    t = np.arange(N(L)) / SR; u = t / L; w = level(fit(bend(take(GRIND, 0.6, 0.6 + L * b + 0.1, 1.0, 260, 4200, 0.01, 0.03), a, b), L)) + 0.55 * level(fit(bend(take(SCRAPE, 0.15, 0.15 + L * b + 0.1, 0.8, 400, 5200, 0.01, 0.03), a, b), L))
    ph = np.cumsum(16 + 34 * u) / SR; tick = np.exp(-((ph % 1.0) / (16 + 34 * u)) / 0.009)   # each fibre that slips
    return level(w * (0.22 + bite * tick)) * (0.35 + 0.65 * u) * swell(L, 0.02, 0.03)


def snap(size=1.0, pitch=0.8):
    """The string lets go: one crack of a whip, the limbs of the bow knocking home behind it, dry."""
    o = np.zeros(N(0.35)); q = take(WHIP, 0.0, 0.0 + 1.2, pitch, 300, 8000, 0.0003); p = int(np.argmax(np.abs(q))); q = q[max(0, p - N(0.004)):p + N(0.25)]
    place(o, shape(q, 0.012 * size, 0.022 * size, 0.0003), 0, 1.5); place(o, shape(take(BONE, 0.32, 0.6, 0.45, 110, 2200, 0.0006), 0.022 * size, 0.035 * size, 0.0006), 0.004, 1.0); place(o, shape(take(BOOM, 0.0, 0.5, 1.0, 70, 500), 0.02 * size, 0.03 * size, 0.002), 0.003, 0.7)
    return np.tanh(2.2 * o / np.abs(o).max()) * 0.7


def shaft(L, r, at, pitch=1.0, tail=0.05):
    """The arrow in the air: a thin hot hiss that comes on, `at` seconds long, and is gone."""
    t = np.arange(N(L)) / SR; x = level(fit(bend(take(WHOOSH, 0.0, 0.0 + min(1.0, L * 1.6), 1.0, 300, 7500, 0.01, 0.1), 1.25 * pitch, 0.8 * pitch), L)) + 0.8 * level(fit(take(SWISH, 0.05, 0.05 + L, 1.2 * pitch, 180, 5000, 0.01, 0.1), L)) + 0.5 * hiss(L, r, 2200, 9000, 60, 160)
    return level(x) * np.where(t < at, (np.minimum(t / at, 1)) ** 1.9, np.exp(-np.maximum(t - at, 0) / tail))


def stab(size=1.0, pitch=0.8):
    """The head goes in: short and dead, plate and what is under it. No blade, no bang."""
    q = take(STAB, 0.0, 1.0, pitch, 90, 5200, 0.0005); p = int(np.argmax(np.abs(q))); q = q[max(0, p - N(0.006)):p + N(0.3)]; o = np.zeros(N(0.4))
    place(o, shape(q, 0.025 * size, 0.035 * size, 0.0005), 0, 1.4); place(o, shape(take(BONE, 0.7, 1.0, 0.7, 260, 5000, 0.0004), 0.01, 0.018, 0.0004), 0, 1.0); place(o, shape(take(BOOM, 0.0, 0.6, 0.85, 55, 520), 0.03 * size, 0.04 * size, 0.003), 0, 0.9)
    return np.tanh(2.6 * o / np.abs(o).max()) * 0.7


def swallow(L, r, end=0.02, pitch=0.85):
    """The little eclipse in the arrow's head drinks the light: it grows and is shut."""
    x = level(back(fit(take(IMPLODE, 0.35, 0.35 + L * pitch, pitch, 90, 5000), L))) + level(fit(take(SUCK, 0.4, 0.4 + L * pitch, pitch, 160, 6000), L)) + 0.6 * level(back(burn(L, r, 0.8)))
    return level(x) * swell(L, L - end, end, 1.5)


def opened(L, r, size=1.0, pitch=0.8):
    """The fire lets go inside the wound: opens in some 10 ms, tears, gutters out."""
    t = np.arange(N(L)) / SR; f = level(burn(L, r, 0.8 * pitch, 1.75) + 0.8 * level(fit(take(FLASH, 0.02, 0.02 + L * pitch, pitch, 70, 4200, 0.004, 0.2), L))); e = np.minimum(t / 0.012, 1) * np.exp(-np.maximum(t - 0.09 * size, 0) / (0.12 * size)); x = f * e * (1 + 0.35 * np.sin(2 * np.pi * (21 * t - 7 * t ** 2)))
    place(x, shape(take(BOOM, 0.0, 0.9, 0.7, 50, 600), 0.05 * size, 0.07 * size, 0.006), 0, 0.45); return np.tanh(1.7 * x)


def stones(L, size=1.0, pitch=0.85): return shape(fit(take(STONE, 0.02, 0.02 + L * pitch, pitch, 170, 5000, 0.002, 0.2), L), 0.07 * size, 0.08 * size, 0.002)


def heel(size=1.0):
    """A foot of cinder set down hard: a dull knock and grit."""
    o = np.zeros(N(0.4)); place(o, shape(take(BOOM, 0.0, 0.5, 1.15, 60, 420), 0.025 * size, 0.03 * size, 0.002), 0, 1.0); place(o, stones(0.3, 0.5 * size), 0, 0.7); place(o, char(0.7, 2, 0.55), 0, 0.4); return o


def slide(L, r): return level(fit(take(GRIND, 1.6, 1.6 + L * 0.7, 0.7, 150, 3600, 0.01, 0.1), L) * grain(L, r, 20, 60, 0.6)) * swell(L, 0.03, L * 0.7)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "sp_plant":   # the back foot goes out and stands
        place(o, heel(1.0), 0.0, 1.0); place(o, slide(L, r), 0.02, 0.35)
    elif cid == "sp_draw":   # the bow bends, fire runs along the thread; it stops dead where he holds
        place(o, creak(L, r, 0.7, 1.15), 0, 1.0); place(o, burn(L, r, 1.0) * swell(L, L * 0.8, 0.03, 1.6), 0, 0.5); place(o, char(0.6, 1, 0.8), 0.02, 0.4)
    elif cid == "sp_nock":   # the same in a hurry
        place(o, char(0.5, 0, 0.95), 0, 0.5); place(o, creak(L, r, 0.95, 1.45, 1.2), 0, 1.0)
    elif cid == "sp_loose":   # string, then the arrow going away from us
        place(o, snap(1.1, 0.8), 0.0, 1.3); place(o, back(shaft(L, r, L * 0.85)), 0.0, 0.7)
    elif cid == "sp_sky":   # the same, steeper and lighter; it climbs out of hearing
        place(o, snap(0.85, 0.95), 0.0, 1.2); place(o, bend(back(shaft(L * 1.2, r, L)), 0.95, 1.4) * 0.8, 0.0, 0.8)
    elif cid == "sp_bolt":   # it comes, 200 ms in it is in him, and the eclipse in its head opens and drinks
        place(o, shaft(L, r, 0.2), 0, 0.8); place(o, stab(1.0), 0.2, 1.3); place(o, swallow(L - 0.2, r), 0.2, 0.55)
    elif cid == "sp_rain":   # down out of the sky, 300 ms: lower and lower as it nears
        place(o, bend(shaft(0.42, r, 0.40, 1.25), 1.35, 1.0), 0, 0.85); place(o, stab(0.85, 0.95), 0.3, 1.2); place(o, swallow(L - 0.3, r, 0.02, 1.0), 0.3, 0.45)
    elif cid == "sp_burst":   # (event) the blow is settled: fire out of the wound
        place(o, opened(L, r, 1.0, 0.95), 0, 1.0); place(o, char(1.0, 1, 0.7), 0.004, 0.6)
    elif cid == "sp_stone":   # (event) dodged: it splits the flagstone
        place(o, stab(0.8, 1.15), 0, 0.8); place(o, stones(L, 1.1), 0.004, 1.0); place(o, opened(L, r, 0.5, 1.2), 0.01, 0.35)
    elif cid == "sp_spring":   # off both feet, backwards
        place(o, heel(0.8), 0.0, 0.8); place(o, fit(take(SWISH, 0.0, 0.7, 0.85, 90, 3200, 0.02, 0.2), L), 0.0, 0.7); place(o, furnace(0.35, r, (0.7, 0.85)) * swell(0.35, 0.05, 0.2), 0, 0.5)
    elif cid == "sp_land":   # down, low, ploughing back
        place(o, heel(1.3), 0, 1.1); place(o, slide(L, r), 0.02, 0.6)
    elif cid == "sp_thread":   # the thread hangs in the air and burns
        place(o, burn(L, r, 1.25) * swell(L, 0.08, 0.1), 0, 0.5); place(o, hiss(L, r, 2500, 9000, 9, 30) * swell(L, 0.08, 0.1), 0, 0.5)
    elif cid == "sp_haul":   # the fist shuts, 160 ms in he tears it home: the thread cracks taut
        place(o, creak(0.15, r, 0.9, 1.6), 0.0, 0.7); place(o, furnace(L, r, (0.6, 0.85)) * swell(L, 0.16, L * 0.6), 0, 0.7); place(o, snap(1.2, 0.62), 0.16, 1.2); place(o, burn(L - 0.16, r, 1.3) * swell(L - 0.16, 0.01, 0.2), 0.16, 0.6)
    elif cid == "sp_return":   # from behind: a longer pull through the air, 250 ms in it goes in
        place(o, back(level(fit(take(FAR, 0.0, 0.5, 1.1, 120, 5000), 0.25))) * swell(0.25, 0.24, 0.008, 1.6), 0, 0.7); place(o, shaft(L, r, 0.25, 0.8), 0, 0.8); place(o, stab(1.2, 0.68), 0.25, 1.35); place(o, swallow(L - 0.25, r), 0.25, 0.5)
    elif cid == "sp_home":   # the ring takes its arrow back
        place(o, opened(L, r, 0.7, 0.75), 0, 0.8); place(o, char(1.0, 3, 0.5), 0, 0.7); place(o, furnace(L, r, (0.8, 0.55)) * swell(L, 0.02, L * 0.7), 0, 0.7)
    elif cid == "sp_tear":   # he takes hold; 110 ms in it is torn out of his chest: charcoal, fire, and the draught howling through the hole
        place(o, char(1.0, 0, 0.5), 0.0, 0.5); place(o, char(1.6, 2, 0.42), 0.11, 1.2); place(o, burn(L - 0.11, r, 0.85) * swell(L - 0.11, 0.03, 0.2), 0.11, 1.0)
        place(o, furnace(L - 0.08, r, (0.95, 0.6)) * swell(L - 0.08, 0.03, 0.25), 0.08, 1.1)
    elif cid == "sp_eclipse":   # the black sun grows at the tip: the bow groans, everything is drawn in, and stops
        place(o, swallow(L, r, 0.012, 0.65), 0, 1.1); place(o, creak(L, r, 0.5, 0.95, 1.2), 0, 0.8); place(o, back(level(fit(take(VORTEX, 0.3, 0.3 + L * 0.6, 0.6, 60, 1800), L))) * swell(L, L * 0.9, 0.012), 0, 0.7)
    elif cid == "sp_sun":   # string and limbs give everything; 210 ms on, it is in him, and there is no sound left in the world
        place(o, snap(1.7, 0.55), 0.0, 1.5); place(o, shaft(0.3, r, 0.21, 0.6), 0, 0.9); place(o, level(fit(take(BOOM, 0.0, 0.5, 0.7, 60, 700, 0.01, 0.2), 0.21)) * swell(0.21, 0.02, 0.06), 0.0, 0.6); place(o, stab(1.5, 0.55), 0.21, 1.4); place(o, swallow(L - 0.21, r, 0.015, 0.6), 0.21, 0.8)
    elif cid == "sp_day":   # (event) it caves in and the day it swallowed goes out through him
        place(o, opened(L, r, 2.2, 0.6), 0, 1.3); place(o, stones(L, 1.6, 0.6), 0.01, 0.5); place(o, char(1.8, 1, 0.4), 0, 0.9); place(o, hiss(L, r, 900, 7000, 14, 50) * swell(L, 0.15, L * 0.6), 0, 0.35)
    elif cid == "sp_relight":   # sparks come home, the ring catches at 260 ms
        place(o, swallow(0.27, r, 0.03, 1.1), 0, 0.5); place(o, shape(take(COMBUST, 0.36, 0.95, 0.85, 90, 4200), 0.06, 0.09), 0.26, 0.9); place(o, burn(L - 0.26, r, 0.9) * swell(L - 0.26, 0.04, 0.3), 0.26, 0.8)
    elif cid == "sp_hurt":   # fire knocked out of him
        place(o, char(1.2, 1, 0.55), 0, 1.0); place(o, burn(L, r, 1.2) * swell(L, 0.01, L * 0.7), 0, 0.6); place(o, furnace(L, r, (1.0, 0.6)) * swell(L, 0.012, L * 0.7), 0, 0.9)
    elif cid == "sp_gutter":   # Break: he is flung upright, the fire goes down (0.4), the knee hits the stones (0.55), the bow props him
        place(o, furnace(0.7, r, (0.95, 0.42)) * swell(0.7, 0.02, 0.4), 0, 1.0); place(o, level(take(BLOWN, 1.3, 1.95, 0.8, 200, 5000, 0.02, 0.2)), 0.36, 0.5); place(o, heel(1.4), 0.55, 1.1); place(o, stones(L - 0.55), 0.55, 0.6); place(o, char(1.0, 3, 0.5), 0.6, 0.5)
    elif cid == "sp_rise":   # recover: it catches (0.1 + 0.26), he stands
        place(o, swallow(0.36, r, 0.03, 1.0), 0, 0.6); place(o, shape(take(COMBUST, 0.36, 0.95, 0.75, 90, 4200), 0.06, 0.09), 0.35, 1.0); place(o, burn(L - 0.35, r, 0.85) * swell(L - 0.35, 0.05, 0.3), 0.35, 0.8); place(o, furnace(L - 0.3, r, (0.55, 0.8)) * swell(L - 0.3, 0.2, 0.2), 0.3, 0.8)
    elif cid == "sp_death":   # struck, reels, the knee and the bow (0.52); the draught fails
        place(o, char(1.4, 0, 0.5), 0, 0.9); place(o, furnace(L, r, (1.0, 0.38)) * swell(L, 0.015, L * 0.6), 0, 1.0); place(o, heel(1.4), 0.52, 1.0); place(o, stones(L - 0.52), 0.52, 0.5)
    elif cid == "sp_ash":   # nothing holds the ash any more: it runs down, cinders with it; the drop of sun goes up with a thin breath; the last ember of the bow
        t = np.arange(N(L)) / SR; place(o, hiss(L, r, 500, 6000, 12, 45) * np.minimum(t / 0.12, 1) * np.exp(-np.maximum(t - 0.55, 0) / 0.35), 0, 1.0)
        for k in range(8): place(o, char(0.6, k % 4, 0.7 + 0.06 * (k % 3)), 0.12 + 0.11 * k + 0.02 * (k % 2), 0.5 * (1 - k / 11))
        place(o, furnace(0.9, r, (0.5, 0.35)) * swell(0.9, 0.1, 0.6), 0, 0.6); place(o, stones(0.6, 1.2, 0.7), 0.35, 0.4); place(o, burn(0.6, r, 1.3) * swell(0.6, 0.25, 0.3), max(0.0, L - 0.7), 0.25)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return bare(o, 2.1 if cid in SOFT else 1.6, 0.7)


SOFT = {"sp_plant", "sp_draw", "sp_nock", "sp_spring", "sp_land", "sp_thread", "sp_hurt", "sp_relight"}
if __name__ == "__main__": sys.exit(main("sunpiercer", "sunpiercer_cues.json", build, {"sp_bolt", "sp_return", "sp_sun", "sp_day", "sp_loose"}, SOFT))
