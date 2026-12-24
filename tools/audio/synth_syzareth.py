#!/usr/bin/env python3
"""Sounds of Syzareth, the Joined Eclipse, the last boss: one being that came through two doors. Two throats speak at once, one burning (a dragon's breath), one cold (wind in a hollow,
people far down in it), and whatever he does is first drawn IN: the air goes, a blink of nothing, then it comes. His nails are black stone: a crack like a whip, then four furrows torn one
after another. The sun is thick tearing fire; the moon is a slab of cold stone that grinds and splits, shut off dry, never a chime. None of the kit's `edge`, `blade`, `haunt` here: he
must not sound like the others. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_syzareth.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/syzareth_cues.json
"""
import sys

import numpy as np
from beast_kit import N, SR, back, band, bare, bloom, cross, dried, fit, grain, level, main, noise, place, shape, swell, take, throat, tilt, torn, under

IRE, ROAR, BREATH, SAURIAN, DEMON = 532156, 85568, 157616, 559953, 515856
CHOIR, SCREAMS, WHISPER, DRONE = 207809, 211872, 438989, 873035
SUCK, IMPLODE, PORTAL, GATES, RISER = 453850, 693655, 657653, 528264, 683667
WHIP, GRIND, GLASS, CONCRETE, RIP, STONE = 529925, 347149, 802591, 321477, 522168, 513694
FIREBALL, WALL, COMBUST = 431174, 186932, 412558
WORLD, OTHER, BRUTE, BRAM, EMP, BOLT = 814057, 814046, 275192, 697057, 881278, 840628      # the void
FLESH, CARCASS, ICE, BITE, PANE, MIRROR = 530919, 234236, 268862, 467701, 721363, 701710
DEVIL, CREATURE, SPELL, HOLE, SPECTRE, GLOOM, SWELLS = 815464, 354182, 527636, 568574, 856169, 447150, 850424
GUT, BONES, CREAK, SCRAPE = 521958, 574752, 215140, 530075
FALL, COLLAPSE, QUAKE, DEBRIS, BOOM = 109360, 712918, 222521, 703247, 825864
WINGS, AIR = 596541, 475135
OUT = lambda t, tau: np.exp(-np.maximum(t, 0) / tau)


def t_(L): return np.arange(N(L)) / SR


def voice(L, r, a=0.3, pitch=(0.72, 0.52), hot=1.0, cold=1.0, rough=0.6):
    """Both throats on one breath, a fifth apart, and the thing under them."""
    p, q = pitch
    h = throat(IRE, a, L, r, (p, q), rough, 70, 3000, (16, 46), 3.0) + 0.7 * throat(SAURIAN, a, L, r, (p * 0.9, q * 0.9), rough, 60, 2000, (12, 34), 2.6)
    c = throat(CHOIR, 1.0 + a, L, r, (p * 1.0, q * 1.02), 0.35, 120, 3400, (8, 20), 1.8) + 0.6 * throat(SCREAMS, 1.0 + a, L, r, (p * 0.9, q * 0.8), 0.45, 200, 3600, (10, 28), 1.8)
    low = throat(DEMON, 0.25, L, r, (p * 0.6, q * 0.62), 0.8, 45, 1500, (10, 28), 3.0) + 0.6 * level(under(L, r, 34, 0.75, 0.7))
    x = hot * level(h) + 0.85 * cold * level(c) + 0.95 * level(low)
    x = x + 0.25 * level(band(np.tanh(6.0 * level(h)), 900, 3800) * grain(L, r, 45, 120, 0.95))
    return np.tanh(1.5 * level(x, 0.4)) * 0.9


def inward(L, r, end=0.03, pitch=0.7, fire=0.5):
    """The air and the light go into him; it only grows, and is shut off."""
    x = level(back(fit(take(IMPLODE, 0.3, 0.3 + L * pitch, pitch, 70, 4200), L))) + level(fit(take(SUCK, 0.4, 0.4 + L * pitch, pitch, 150, 5500), L))
    x = x + 0.7 * level(back(voice(L, r, 0.8, (0.6, 0.5), fire, 1.0)))
    return level(x) * swell(L, max(0.02, L - end), end, 1.8)


def pick(rec, a, L, pitch=1.0, lo=40, hi=8000, attack=0.003, hold=None, tau=0.1):
    """L seconds of a recording from second a, levelled; with `hold`, held and then let go."""
    x = fit(take(rec, a, a + L * pitch + 0.03, pitch, lo, hi, attack, 0.04), L)
    return level(shape(x, hold, tau, attack) if hold is not None else x)


def mass(L, size=1.0):
    """The weight of a blow: a world's end heard through a wall, long enough to lean on (never a knock), driven until a phone speaks it."""
    a = pick(WORLD, 0.05, L, 0.62, 34, 900, 0.006, 0.13 * size, 0.12 * size) + 0.9 * pick(BRUTE, 2.0, L, 0.6, 40, 1400, 0.006, 0.10 * size, 0.12 * size)
    return np.tanh(2.6 * a) * 0.6


def snap(size=1.0, pitch=0.62):
    """The front of a blow: space gives way. A torn burst of discharge, some 70 ms wide, that opens downwards: no click, no knock."""
    L = 0.42; p = pitch / 0.62
    a = pick(EMP, 0.0, L, 0.8 * p, 110, 9000, 0.004, 0.05 * size, 0.07 * size); b = pick(BOLT, 0.45, L, 0.75 * p, 180, 9000, 0.005, 0.045 * size, 0.06 * size); c = pick(BRAM, 0.36, L, 0.85 * p, 120, 5000, 0.006, 0.06 * size, 0.08 * size)
    return np.tanh(2.2 * (0.9 * a + 0.8 * b + 0.8 * c)) * 0.55


def furrows(L, r, n=4, gap=0.03, pitch=0.6):
    """What the nails do: not scratches but one long wet tear in something thick, that catches n times."""
    o = np.zeros(N(L)); q = pitch / 0.6
    for i in range(n): place(o, pick(FLESH, 0.0 + 0.05 * i, min(L, 0.34), (0.66 - 0.05 * i) * q, 130, 6500, 0.004, 0.06, 0.06), i * gap, 1.0 - 0.1 * i)
    place(o, pick(CARCASS, (2.2, 6.9, 19.05, 21.65)[n % 4], min(L, 0.4), 0.7 * q, 200, 6000, 0.006, 0.08, 0.08), 0.01, 0.7); place(o, pick(RIP, 0.0, min(L, 0.4), 0.5 * q, 150, 5000, 0.003, 0.08, 0.08), 0.004, 0.7)
    return np.tanh(1.8 * o) * 0.5


def implode(L, r, size=1.0):
    """And then it is sucked back in: the burst again, backwards and smaller, into nothing."""
    x = back(pick(OTHER, 0.0, L, 0.8, 60, 3500, 0.01)) + 0.8 * level(back(fit(take(IMPLODE, 0.3, 0.3 + L * 0.8, 0.8, 80, 4200), L)))
    return level(x) * swell(L, L * 0.9, 0.012, 1.7) * size


def blow(L, r, at, size=1.0, body=None, pull=0.9, pitch=0.62, ghost=0.5, front=1.7):
    """Drawn in up to `at`, a blink of nothing, then the void bursts: discharge, weight and what it tears come as one mass, and it is sucked back into itself."""
    o = np.zeros(N(L)); place(o, inward(at - 0.012, r, 0.012, 0.8), 0, pull * 0.6)
    B = L - at; b = np.zeros(N(B)); place(b, mass(B, size), 0.0, 1.15)
    if body is not None: place(b, body, 0.0, 1.05)
    place(b, snap(0.8 + 0.3 * size, pitch), 0, 0.62 * front); place(b, bloom(voice(B, r, 0.5, (0.8, 0.5), 0.7, 1.0), 0.03, 0.09, 0.13), 0, ghost * 0.6)
    w = min(0.34, B * 0.4); t0 = min(0.16 + 0.10 * size, B - w - 0.02); place(b, implode(w, r), t0, 0.42)
    place(o, b, at)
    return bare(np.tanh(1.5 * o / max(1e-6, float(np.abs(o).max()))), 1.35, 0.95)


def sunfire(L, r, a=0.0, pitch=0.62):
    """Thick fire that tears: a dragon's breath burning."""
    x = level(fit(take(WALL, 1.0 + a, 1.0 + a + L * pitch + 0.05, pitch, 70, 5200, 0.02, 0.15), L)) + 0.9 * level(fit(take(BREATH, 0.2 + a, 0.2 + a + L * pitch, pitch, 100, 5000, 0.02, 0.2), L))
    return level(x + 0.35 * band(noise(L, r), 900, 5200) * grain(L, r, 25, 90, 0.95))


def coldstone(L, r, a=0.1, pitch=0.5):
    """The moon: a slab dragged over a slab under a hollow wind, splinters in it, nothing that rings."""
    x = level(fit(take(GRIND, a, a + L * pitch + 0.05, pitch, 120, 4200, 0.02, 0.08), L)) + 0.45 * level(fit(take(GLASS, 0.2 + a, 0.2 + a + L * 0.5, 0.5, 400, 4500, 0.02, 0.1), L)) * grain(L, r, 18, 50, 0.9)
    return level(x + 0.8 * level(fit(take(SUCK, 0.4 + a, 0.4 + a + L * 0.6, 0.6, 120, 3800, 0.03, 0.1), L)))


def split(L, size=1.0):
    """Something huge gives: a bolt slowed until it is a landslide, the floor of another place under it."""
    a = pick(BOLT, 0.45, L, 0.45, 60, 5000, 0.004, 0.11 * size, 0.12 * size); b = pick(OTHER, 0.0, L, 0.7, 60, 2600, 0.008, 0.12 * size, 0.14 * size); c = pick(QUAKE, 0.3, L, 0.5, 120, 3800, 0.02, 0.10 * size, 0.12 * size)
    return np.tanh(1.8 * (a + 0.8 * b + 0.45 * c)) * 0.5


def rubble(L, size=1.0):
    return 0.8 * shape(fit(take(DEBRIS, 0.05, 0.05 + L * 0.5, 0.5, 90, 2600, 0.03, 0.25), L), 0.14 * size, 0.18 * size, 0.03)


def beat(L, size=1.0, pitch=0.42):
    o = np.zeros(N(L)); place(o, level(fit(take(WINGS, 0.24, 0.24 + L * pitch, pitch, 60, 3600, 0.02, 0.1), L)) * swell(L, L * 0.2, L * 0.65), 0, 1.0)
    place(o, take(AIR, 0.04, 0.7, 0.42, 40, 1500, 0.04, 0.2), 0, 0.9 * size); place(o, mass(L * 0.85, 0.8 * size), L * 0.12, 0.3 * size)
    return bare(o, 2.2, 0.6)


def pulse(L, r, times, size=1.0):
    """The heart of the thing: only felt, two soft shoves of air."""
    o = np.zeros(N(L))
    for t in times: place(o, bloom(under(0.5, r, 40, 0.8, 0.4), 0.03, 0.05, 0.08), t, 1.0 * size)
    return bare(o, 1.8, 0.8)


def roar(L, r, a=0.1, pitch=(0.9, 0.5), hot=1.0, cold=1.0, up=0.015, down=0.8, demon=1.1):
    """Both throats wide open, close and thick: torn, a demon an octave under them, a wide chest."""
    p, q = pitch; x = 0.6 * level(voice(L, r, a, pitch, hot, cold, 0.6)) + 0.9 * level(throat(CREATURE, 0.0, L, r, (p * 0.85, q * 0.85), 0.35, 50, 3200, (12, 34), 2.4)) + 0.8 * level(throat(DEVIL, 5.7, L, r, (p, q), 0.3, 60, 3600, (12, 34), 2.2))
    return torn(x, L, r, 0.4, 0.3, demon, 0.3, 0.45) * swell(L, up, min(down, L * 0.8))


def rush(L, r, pitch=0.8, dark=0.7):
    """Something too large comes at the ear: the dark swells, his breath in it, and is shut off."""
    x = level(fit(take(SWELLS, max(0.0, 0.62 - L), 0.64, 1.0, 90, 5000, 0.01, 0.01), L)) + 0.8 * level(fit(take(PORTAL, 0.6, 0.6 + L * pitch, pitch, 70, 3600, 0.02, 0.01), L)) + 0.6 * pick(HOLE, 0.5, L, 1.3 * pitch, 80, 3500) + dark * voice(L, r, 0.4, (0.55, 0.85))
    return level(x) * swell(L, L * 0.96, 0.012, 1.8)


def drag(L, r, a=0.2):
    """A wet weight pulls itself over stone."""
    x = level(fit(take(GRIND, a, a + L * 0.45, 0.45, 110, 3000, 0.03, 0.06), L)) + 0.7 * level(fit(take(RIP, 0.05, 0.05 + L * 0.35, 0.35, 90, 2600, 0.03, 0.06), L)) + 0.6 * level(back(fit(take(SUCK, 0.4, 0.4 + L * 0.5, 0.5, 120, 2800), L)))
    return level(x) * swell(L, L * 0.3, L * 0.5)


def cracks(L, r, times, pitch=0.75, lo=350):
    """It is about to give: short wet tears and ice under strain, each some 40 ms, no two alike; nothing that ticks."""
    o = np.zeros(N(L))
    for i, t in enumerate(times):
        rec, a = ((ICE, 10.24), (FLESH, 0.74), (ICE, 24.64), (CARCASS, 57.18), (ICE, 19.28), (FLESH, 0.02))[i % 6]
        x = pick(rec, a, min(0.16, L - t - 0.001), pitch * float(r.uniform(0.6, 0.85)), 160, 5200, 0.006, 0.03, 0.035); place(o, x / (np.abs(x).max() + 1e-9), t, float(r.uniform(0.6, 1.0)) * 0.7)
    return o


def hide(L, r, pitch=0.42):
    """A great skin: leather drawn over bone, a sail that fills."""
    return level(level(fit(take(WINGS, 0.24, 0.24 + L * pitch, pitch, 70, 3800, 0.02, 0.05), L)) + 0.6 * level(fit(take(RIP, 0.0, L * 0.3, 0.3, 120, 3000, 0.02, 0.05), L)) * grain(L, r, 14, 40, 0.8))


def shatter(L, r):
    """The dark breaks: a sheet of glass as large as the room under a hammer, the mirror behind it, lowered until it is heavy; the pieces rain and stop."""
    o = np.zeros(N(L)); place(o, snap(1.3, 0.5), 0, 0.9); place(o, mass(min(L, 0.7), 1.3), 0, 0.9)
    place(o, pick(PANE, 5.72, min(L, 1.0), 0.66, 260, 7000, 0.002), 0, 1.5); place(o, pick(PANE, 5.72, min(L, 1.1), 0.45, 160, 4000, 0.003), 0.012, 0.8); place(o, pick(MIRROR, 0.86, min(L - 0.05, 1.1), 0.7, 200, 5000, 0.003), 0.04, 0.9)
    return o * swell(L, 0.001, min(0.5, L * 0.4))


def side(kind, L, r):
    """One half of him, when it has only one throat left."""
    if kind == "gold": return level(throat(IRE, 0.3, L, r, (0.75, 0.5), 0.7, 60, 3000, (16, 46), 3.0) + 0.6 * throat(DEMON, 0.25, L, r, (0.45, 0.4), 0.8, 45, 1500, (10, 28), 3.0))
    return level(throat(CHOIR, 1.3, L, r, (0.9, 0.62), 0.4, 120, 3600, (8, 20), 1.8) + 0.9 * throat(SCREAMS, 1.3, L, r, (0.75, 0.5), 0.5, 200, 4000, (10, 28), 1.8) + 0.5 * throat(DEMON, 0.4, L, r, (0.55, 0.5), 0.8, 60, 1500, (10, 28), 3.0))


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L)); full = lambda x, g=1.0, at=0.0: place(o, x, at, g)
    if cid == "sy_wake": full(inward(L * 0.72, r, 0.1, 0.6, 0.3), 0.9); full(level(fit(take(WHISPER, 0.5, 0.5 + L * 0.6, 0.6, 160, 4200, 0.05, 0.2), L)) * swell(L, L * 0.6, L * 0.35), 0.4)
    elif cid == "sy_hurt": full(roar(L, r, 0.5, (1.0, 0.62), 1.0, 1.0, 0.006, 0.4)); full(shape(take(RIP, 0.0, 0.5, 0.5, 150, 4500, 0.001), 0.04, 0.06), 0.7); full(cracks(0.2, r, (0.0, 0.03)), 0.6)
    elif cid == "sy_stagger":
        full(roar(0.62, r, 0.2, (0.95, 0.5), 1.0, 1.0, 0.012, 0.35), 0.9); full(split(0.6, 1.1), 0.6); full(coldstone(0.4, r) * swell(0.4, 0.1, 0.2), 0.3, 0.12); full(snap(1.0, 0.5), 0.8, 0.59); full(mass(L - 0.6, 1.8), 1.1, 0.595); full(rubble(L - 0.62), 0.5, 0.62)
        full(voice(L - 0.65, r, 0.9, (0.55, 0.42)) * swell(L - 0.65, 0.08, 0.5), 0.5, 0.65)
    elif cid == "sy_rise": full(inward(0.4, r, 0.02), 0.8); full(beat(0.65, 1.5), 1.0, 0.38); full(roar(L - 0.42, r, 0.4, (0.72, 0.6), 1.0, 1.0, 0.03, 0.4), 1.0, 0.42)
    elif cid == "sy_death":
        full(roar(0.5, r, 0.5, (1.0, 0.6), 1.0, 1.0, 0.008, 0.3), 0.8); full(split(0.6, 1.0), 0.5); full(voice(0.45, r, 0.8, (0.6, 0.66)) * swell(0.45, 0.35, 0.05), 0.5, 0.5); full(roar(1.15, r, 0.1, (0.98, 0.42), 1.0, 1.1, 0.02, 0.4, 1.3), 1.1, 0.94)
        full(inward(1.3, r, 0.015, 0.55, 1.0), 1.6, 0.78); full(snap(1.3, 0.48), 0.9, 2.08); full(mass(0.7, 1.7), 1.1, 2.085); full(pulse(0.7, r, (0.0, 0.3)), 0.7, 2.25); full(coldstone(0.85, r, 0.1, 0.42) * swell(0.85, 0.25, 0.4), 0.5, 2.15); full(sunfire(0.9, r, 0.0, 0.6) * swell(0.9, 0.35, 0.5), 0.45, 2.22)
        full(level(fit(take(CHOIR, 2.0, 2.0 + (L - 2.8) * 0.9, 0.9, 160, 3600, 0.3, 0.5), L - 2.8)) * swell(L - 2.8, 0.45, 0.75), 0.35, 2.8); full(level(fit(take(AIR, 0.0, 0.9, 0.6, 150, 3500, 0.2, 0.3), L - 2.9)) * swell(L - 2.9, 0.3, 0.6), 0.3, 2.9)
    elif cid == "sy_awaken":        # the air tears (0.42), he folds and is drawn in, it shuts (1.84) on nothing; cracks (2.1), and it opens (2.7); a foot (3.45)
        full(voice(0.45, r, 0.8, (0.6, 0.7)) * swell(0.45, 0.3, 0.08), 0.6); full(shape(take(RIP, 0.0, 0.8, 0.32, 110, 3600, 0.002), 0.18, 0.12), 1.0, 0.42); full(snap(1.0, 0.46), 0.8, 0.42); full(hide(0.4, r) * swell(0.4, 0.05, 0.3), 0.8, 0.52)
        full(inward(1.2, r, 0.01, 0.5, 0.8), 1.4, 0.62); full(snap(0.9, 0.5), 0.7, 1.84); full(mass(0.35, 0.9), 0.6, 1.845)
        full(cracks(0.6, r, (0.02, 0.16, 0.25, 0.33, 0.39, 0.44, 0.48, 0.52), 0.6), 0.8, 2.08); full(back(rubble(0.5)) * swell(0.5, 0.48, 0.01, 1.8), 0.5, 2.18)
        full(snap(1.9, 0.44), 1.8, 2.7); full(mass(0.9, 2.4), 1.4, 2.706); full(split(0.9, 1.9), 0.9, 2.704); full(shatter(0.9, r), 0.5, 2.704); full(sunfire(1.0, r) * swell(1.0, 0.03, 0.8), 0.5, 2.72)
        full(roar(1.7, r, 0.1, (0.92, 0.5), 1.1, 1.2, 0.05, 0.8, 1.4), 1.4, 2.95); full(snap(1.0, 0.5), 0.8, 3.44); full(mass(0.8, 1.9), 1.2, 3.445); full(rubble(0.9, 1.3), 0.6, 3.46)
    # --- 1 Hunting Shadow
    elif cid == "hunt_crawl": full(drag(0.3, r, 0.2), 0.8, 0.12); full(drag(0.36, r, 0.5), 1.0, 0.42); full(voice(L, r, 0.9, (0.46, 0.5), 0.5, 1.1, 0.9) * swell(L, 0.6, 0.15), 0.45); full(cracks(L, r, (0.22, 0.5, 0.57), 0.9), 0.3)
    elif cid == "hunt_pounce": o = blow(L, r, 0.5, 1.2, 0.9 * furrows(0.6, r) + 0.6 * fit(roar(0.6, r, 0.6, (0.7, 0.5), 0.5, 1.3), 0.6), 1.3, 0.6, 0.7)
    elif cid == "hunt_sink": full(back(shape(take(GUT, 0.0, 0.8, 0.4, 70, 2400, 0.002), 0.12, 0.12)), 0.9); full(inward(L, r, 0.01, 0.5, 0.2), 0.8)
    elif cid == "hunt_surge":
        b = furrows(0.8, r, 6, 0.018, 0.52); place(b, split(0.9, 1.9), 0.004, 0.9); place(b, roar(0.9, r, 0.2, (0.85, 0.5)), 0.03, 0.6); o = blow(L, r, 0.44, 1.9, b, 0.3, 0.5, 0.4, 1.8)
        place(o, mass(0.4, 1.2), 0.0, 0.7); place(o, shape(take(GUT, 0.0, 0.8, 0.45, 80, 3000, 0.002), 0.08, 0.1), 0.0, 0.7); place(o, beat(0.42, 1.3) * swell(0.42, 0.05, 0.04), 0.02, 0.7); place(o, rubble(L - 0.46, 1.3), 0.46, 0.5)
    # --- 2 Tail Through the Dark
    elif cid == "tail_drive":
        full(level(fit(take(AIR, 0.0, 0.2, 0.8, 120, 4000, 0.01, 0.01), 0.1)) * swell(0.1, 0.095, 0.004, 1.8), 0.7); full(snap(1.0, 0.52), 1.4, 0.1); full(mass(0.6, 1.3), 1.0, 0.105); full(split(0.5, 1.0), 0.7, 0.103)
        g = level(fit(take(QUAKE, 0.3, 0.3 + (L - 0.2) * 0.6, 0.6, 60, 2600, 0.03, 0.05), L - 0.2)) + 0.8 * level(fit(take(GRIND, 0.3, 0.3 + (L - 0.2) * 0.55, 0.55, 90, 2800, 0.03, 0.05), L - 0.2)); full(level(g) * swell(L - 0.2, 0.6, 0.08, 1.3), 0.8, 0.2)
    elif cid == "tail_lash":
        b = 1.0 * furrows(0.45, r, 2, 0.028, 0.6); place(b, bloom(sunfire(0.4, r, 0.3), 0.02, 0.07, 0.08), 0, 0.5); o = blow(L, r, 0.34, 1.25, b, 0.2, 0.54, 0.4, 2.1)
        place(o, split(0.3, 0.9), 0.0, 0.7); place(o, snap(0.7, 0.55), 0.0, 0.6); w = level(fit(take(AIR, 0.0, 0.5, 0.7, 130, 4500, 0.01, 0.03), 0.22)) * swell(0.22, 0.212, 0.006, 2.2); place(o, w, 0.12, 0.9)
    elif cid == "tail_coil": full(hide(L, r, 0.36) * swell(L, L * 0.7, 0.02, 1.2), 0.8); full(level(fit(take(GRIND, 0.6, 0.6 + L * 0.5, 0.5, 120, 3400, 0.03, 0.02), L)) * swell(L, L * 0.9, 0.02, 1.5) * grain(L, r, 8, 22, 0.8), 0.9); full(inward(L, r, 0.03, 0.6), 0.8)
    elif cid == "tail_spear": b = split(0.9, 1.8); place(b, shape(take(GUT, 0.0, 0.8, 0.6, 120, 4000, 0.001), 0.06, 0.08), 0, 0.7); place(b, bloom(sunfire(0.9, r, 0.2, 0.55), 0.02, 0.2, 0.22), 0.01, 0.7); place(b, roar(0.9, r, 0.3, (0.9, 0.55)), 0.04, 0.7); o = blow(L, r, 0.1, 2.0, b, 0.6, 0.48, 0.5, 1.8); place(o, rubble(L - 0.14, 1.2), 0.14, 0.5)
    # --- 3 Devour the Light
    elif cid == "ribs_open":
        full(hide(0.36, r, 0.3) * swell(0.36, 0.34, 0.01, 1.5), 0.8); full(voice(0.4, r, 0.7, (0.6, 0.8)) * swell(0.4, 0.36, 0.02, 1.4), 0.7); full(cracks(0.6, r, (0.14, 0.24, 0.31, 0.36, 0.385, 0.41, 0.44, 0.48), 0.62, 250), 1.3)
        full(snap(1.1, 0.5), 1.0, 0.36); full(shape(take(RIP, 0.0, 0.7, 0.42, 110, 4200, 0.001), 0.10, 0.10), 1.2, 0.36); full(mass(0.5, 1.2), 0.8, 0.365); full(roar(L - 0.4, r, 0.3, (0.8, 0.55), 1.0, 1.0, 0.04, 0.4), 0.6, 0.4); full(inward(L - 0.45, r, 0.04, 0.55), 0.6, 0.45)
    elif cid == "light_rip":
        b = np.zeros(N(L - 0.34)); place(b, shape(take(RIP, 0.0, 0.7, 0.55, 180, 5500, 0.0006), 0.08, 0.09), 0, 1.1); place(b, shape(take(GUT, 0.0, 0.7, 0.55, 100, 3800, 0.001), 0.05, 0.06), 0, 0.7); place(b, level(fit(take(SCREAMS, 1.4, 1.4 + 0.5, 0.8, 300, 5000, 0.01, 0.2), 0.5)) * swell(0.5, 0.02, 0.4), 0.02, 0.45)
        o = blow(L, r, 0.34, 1.2, b, 0.6, 0.6, 0.4, 1.7); place(o, rush(0.32, r, 0.9), 0, 0.9); place(o, inward(0.4, r, 0.02, 0.8, 0.8), 0.42, 0.6)
    elif cid == "ribs_shut": full(cracks(0.2, r, (0.0, 0.03, 0.055, 0.075), 0.6, 250), 1.1, 0.01); full(snap(1.0, 0.48), 1.0, 0.04); full(mass(0.4, 1.2), 1.0, 0.045); full(pulse(L, r, (0.24, 0.46)), 0.8); full(back(sunfire(0.44, r, 0.1, 0.5)) * swell(0.44, 0.42, 0.012, 2.2), 0.55, 0.26)
    elif cid == "light_roar":
        full(snap(1.7, 0.44), 1.5, 0.06); full(mass(1.0, 2.4), 1.3, 0.065); full(roar(L - 0.06, r, 0.1, (0.95, 0.42), 1.3, 1.3, 0.02, 1.2, 1.5), 1.7, 0.06); full(sunfire(L - 0.1, r, 0.0, 0.55) * swell(L - 0.1, 0.04, 1.3), 0.7, 0.08)
        full(level(fit(take(GATES, 0.5, 0.5 + (L - 0.1) * 0.7, 0.7, 60, 3500, 0.02, 0.4), L - 0.1)) * swell(L - 0.1, 0.05, 1.2), 0.5, 0.08); full(rubble(1.0, 1.4), 0.5, 0.1)
    # --- 4 The Closing Night
    elif cid == "wings_grow": full(hide(L, r, 0.33) * swell(L, L * 0.85, 0.03, 1.2), 1.0); full(cracks(L, r, (0.16, 0.34, 0.47, 0.57, 0.64), 0.55, 200), 0.6); full(inward(L, r, 0.04, 0.55), 0.7)
    elif cid == "wing_wall": b = 1.1 * fit(shape(take(RIP, 0.0, 0.6, 0.4, 120, 4200, 0.001), 0.07, 0.08), 0.6); place(b, hide(0.45, r) * swell(0.45, 0.004, 0.4), 0, 0.9); place(b, rubble(0.5, 0.7), 0.02, 0.4); o = blow(L, r, 0.2, 1.5, b, 0.3, 0.48, 0.35, 1.7); place(o, rush(0.2, r, 0.7, 0.4), 0, 1.0); place(o, beat(0.2, 1.2), 0, 0.4)
    elif cid == "wings_clap":
        b = 1.0 * fit(shape(take(RIP, 0.0, 0.6, 0.36, 110, 4000, 0.001), 0.08, 0.09), 0.7); place(b, hide(0.4, r) * swell(0.4, 0.004, 0.35), 0, 1.0); place(b, split(0.6, 1.2), 0.0, 0.5); o = blow(L, r, 0.24, 2.0, b, 0.4, 0.45, 0.3, 1.7); place(o, rush(0.24, r, 0.7), 0, 1.0)
        o *= np.where(t_(L) < 0.5, 1.0, OUT(t_(L) - 0.5, 0.045)); place(o, inward(0.3, r, 0.006, 0.6, 0.2), 0.34, 0.6)
    elif cid == "eyes_near":        # three times nearer: a breath, and somebody whispering at the ear
        for i, t in enumerate((0.0, 0.33, 0.64)):
            g = (0.45, 0.7, 1.0)[i]; w = level(fit(take(WHISPER, 0.5 + 0.9 * i, 1.1 + 0.9 * i, 0.72 + 0.06 * i, 200, 3000 + 1600 * i, 0.03, 0.05), 0.34)); full(w * swell(0.34, 0.12, 0.16), 0.9 * g, t); full(voice(0.32, r, 0.8 + 0.2 * i, (0.42, 0.40), 0.7, 0.8, 0.95) * swell(0.32, 0.1, 0.16), 0.9 * g, t); full(cracks(0.2, r, (0.02, 0.05), 0.9, 500), 0.25 * g, t + 0.1)
        full(pulse(L, r, (0.12, 0.45, 0.76)), 0.6)
    elif cid == "jaws":
        b = cracks(0.5, r, (0.0, 0.012, 0.03, 0.055, 0.09, 0.14), 0.55, 220); place(b, shape(take(GUT, 0.0, 0.8, 0.5, 90, 3600, 0.001), 0.07, 0.08), 0, 0.9); b = fit(b, 1.0); place(b, split(0.9, 1.6), 0.003, 0.7); o = blow(L, r, 0.26, 2.2, b, 0.2, 0.44, 0.4, 1.9)
        place(o, roar(0.26, r, 0.1, (0.6, 0.95), 1.0, 1.0, 0.2, 0.012, 1.4), 0, 1.1); place(o, roar(L - 0.42, r, 0.4, (0.7, 0.42), 1.0, 1.0, 0.05, 0.8), 0.4, 0.55); place(o, beat(0.6, 1.4), 0.84, 0.5)
    # --- 5 The Two Hands
    elif cid == "hands_in": full(snap(0.9, 0.48), 1.0, 0.1); full(shape(take(RIP, 0.0, 0.8, 0.34, 110, 4000, 0.001), 0.14, 0.14), 1.2, 0.1); full(mass(0.5, 1.2), 0.8, 0.105); full(level(fit(take(PORTAL, 0.4, 0.4 + 0.8 * 0.7, 0.7, 60, 3000, 0.02, 0.1), L - 0.15)) * swell(L - 0.15, 0.25, 0.4), 0.9, 0.15); full(roar(L - 0.2, r, 0.5, (0.62, 0.5), 1.0, 1.0, 0.15, 0.4), 0.55, 0.2)
    elif cid in ("palm_gold", "palm_gold_big"):
        big = cid.endswith("big"); at = 0.34 if big else 0.3; b = split(0.8, 1.7 if big else 1.2); place(b, bloom(sunfire(0.8, r, 0.1, 0.6), 0.02, 0.2 if big else 0.12, 0.16), 0, 1.0); place(b, rubble(0.8, 1.3 if big else 0.8), 0.02, 0.5); o = blow(L, r, at, 2.3 if big else 1.7, b, 0.2, 0.48 if big else 0.54, 0.3, 1.5)
        place(o, rush(at, r, 0.6, 0.3), 0, 0.9); place(o, sunfire(at, r, 0.4, 0.7) * swell(at, at * 0.95, 0.01, 1.6), 0, 0.6)
    elif cid == "rake_silver": b = 0.9 * furrows(0.6, r, 4, 0.026, 0.66); place(b, split(0.5, 0.8), 0, 0.5); o = blow(L, r, 0.26, 1.3, b, 0.3, 0.72, 0.6, 1.9); place(o, level(coldstone(0.26, r, 0.1, 0.8) + 0.8 * level(fit(take(SUCK, 0.4, 0.7, 0.95, 250, 6000, 0.01, 0.01), 0.26))) * swell(0.26, 0.25, 0.008, 1.9), 0, 1.0)
    elif cid == "hands_clap":
        b = split(1.2, 2.2); place(b, bloom(sunfire(1.0, r, 0.0, 0.55), 0.02, 0.25, 0.22), 0, 0.8); place(b, coldstone(0.6, r) * swell(0.6, 0.01, 0.5), 0, 0.5); place(b, roar(1.2, r, 0.2, (0.85, 0.5), 1.0, 1.2, 0.03, 0.8), 0.06, 0.7); o = blow(L, r, 0.36, 2.6, b, 0.5, 0.44, 0.4, 1.8); place(o, rush(0.36, r, 0.65), 0, 1.0); place(o, rubble(L - 0.4, 1.5), 0.4, 0.5)
    # --- 6 Two Halves
    elif cid == "rend_self":
        at = 0.74; full(cracks(at, r, (0.10, 0.27, 0.40, 0.5, 0.57, 0.63, 0.67, 0.71), 0.58, 220), 0.9); full(hide(at, r, 0.3) * swell(at, at * 0.97, 0.01, 1.6), 0.9); full(roar(at, r, 0.6, (0.55, 0.9), 1.0, 1.0, at * 0.95, 0.012), 0.8)
        full(snap(1.6, 0.46), 1.6, at); full(shape(take(RIP, 0.0, 0.9, 0.38, 100, 4800, 0.0008), 0.16, 0.14), 1.5, at); full(mass(0.8, 1.8), 1.1, at + 0.005); full(side("gold", L - at, r) * swell(L - at, 0.01, 0.75), 1.0, at); full(side("silver", L - at - 0.09, r) * swell(L - at - 0.09, 0.02, 0.7), 1.0, at + 0.09)
    elif cid in ("half_silver", "half_gold"):
        k = cid[5:]; g = k == "gold"; b = (0.8 if g else 0.9) * furrows(0.6, r, 3, 0.022, 0.56 if g else 0.72); place(b, bloom(sunfire(0.6, r, 0.1, 0.7), 0.012, 0.11, 0.1) if g else split(0.5, 0.9), 0, 1.1 if g else 0.8); o = blow(L, r, 0.18, 1.4 if g else 1.1, b, 0.2, 0.56 if g else 0.74, 0.1, 1.8); v = side(k, L, r); place(o, v * np.where(t_(L) < 0.18, (t_(L) / 0.18) ** 1.5, OUT(t_(L) - 0.3, 0.16)), 0, 0.85)
    elif cid == "halves_strain": full(hide(L, r, 0.3) * swell(L, L * 0.95, 0.012, 1.5), 0.8); full(level(fit(take(SCRAPE, 0.4, 0.4 + L * 0.35, 0.35, 120, 2600, 0.02, 0.01), L)) * grain(L, r, 20, 60, 0.9) * swell(L, L * 0.96, 0.01, 1.8), 0.6); full(side("gold", L, r) * swell(L, L * 0.9, 0.012, 1.4), 0.6); full(side("silver", L, r) * swell(L, L * 0.9, 0.012, 1.4), 0.6); full(inward(L, r, 0.012, 0.6), 0.9)
    elif cid == "halves_shut": full(snap(1.7, 0.44), 1.7, 0.06); full(mass(0.9, 2.4), 1.3, 0.066); full(split(1.0, 1.9), 0.9, 0.064); full(shape(take(GUT, 0.0, 0.8, 0.45, 80, 3400, 0.001), 0.08, 0.1), 0.8, 0.062); full(roar(L - 0.1, r, 0.1, (0.9, 0.46), 1.2, 1.2, 0.03, 1.1, 1.4), 1.2, 0.09); full(rubble(1.0, 1.4), 0.5, 0.1)
    # --- 7 Syzygy
    elif cid == "light_pull":
        at = 0.72; full(inward(at, r, 0.008, 0.5, 1.0), 1.4); full(level(fit(take(RISER, 1.2, 2.0, 0.75, 80, 3500), at)) * swell(at, at * 0.98, 0.008, 2.2), 0.6); full(roar(at, r, 0.5, (0.5, 0.75), 1.0, 1.0, at * 0.9, 0.01), 0.6)
        full(snap(1.4, 0.44), 1.3, at); full(mass(L - at, 2.4), 1.4, at + 0.005); full(level(fit(take(DRONE, 0.4, 0.4 + (L - at) * 0.6, 0.6, 55, 1500, 0.02, 0.3), L - at)) * swell(L - at, 0.03, 0.6), 0.8, at)
    elif cid.startswith("dusk_"):   # a likeness of him as large as the room goes through the hero: heard before it is seen
        k = "abcd".index(cid[-1]); at = (0.24, 0.2, 0.16, 0.2)[k]; B = L - at; b = np.zeros(N(B)); place(b, furrows(min(B, 0.5), r, 3 + (k == 3) * 2, 0.02, 0.56 + 0.05 * k), 0, 0.8); place(b, level(fit(take(SCREAMS, 1.2 + 0.4 * k, 1.2 + 0.4 * k + B * 0.7, 0.7, 250, 4500, 0.005, 0.1), B)) * OUT(t_(B), 0.12), 0, 0.5); place(b, split(B, 0.9 + 0.5 * (k == 3)), 0, 0.6)
        o = blow(L, r, at, (1.4, 1.4, 1.5, 2.1)[k], b, 0.2, (0.54, 0.6, 0.66, 0.5)[k], 0.4, 1.8); place(o, rush(at, r, 0.75 + 0.1 * k), 0, 1.1)
        if k == 3: place(o, roar(B, r, 0.3, (0.85, 0.55), 1.0, 1.0, 0.02, 0.6), at, 0.6)
    elif cid == "self_gone": full(inward(L - 0.03, r, 0.006, 0.6, 1.0), 1.5); full(back(roar(L - 0.03, r, 0.2, (0.8, 0.5), 1.0, 1.0, 0.01, 0.4)) * swell(L - 0.03, L * 0.9, 0.006, 1.3), 0.8); full(snap(0.6, 0.5), 0.4, L - 0.04)
    elif cid == "eclipse_join":     # in the silence: a sun burns, the moon grinds over it, its light is choked, and at 0.70 it is whole
        full(sunfire(0.72, r, 0.0, 0.5) * swell(0.72, 0.16, 0.45), 0.8, 0.0); full(coldstone(0.70, r, 0.1, 0.4) * swell(0.70, 0.62, 0.02, 1.3), 1.0, 0.0); full(inward(0.70, r, 0.012, 0.5, 0.3), 0.9)
        full(pick(BRAM, 0.36, L - 0.70, 0.55, 60, 2600, 0.02) * swell(L - 0.70, 0.03, 0.12), 1.1, 0.70); full(pick(HOLE, 0.5, L - 0.70, 0.7, 60, 3000) * swell(L - 0.70, 0.05, 0.03), 0.8, 0.70); full(voice(L - 0.55, r, 0.7, (0.45, 0.55)) * swell(L - 0.55, 0.4, 0.02, 1.5), 0.6, 0.55); full(pulse(L, r, (0.3, 0.62, 0.86)), 0.8)
    elif cid == "erase":            # everything at once; then it is taken away, not faded
        full(snap(1.9, 0.42), 1.7, 0.03); full(mass(1.0, 2.8), 1.5, 0.036); full(split(0.9, 2.0), 0.8, 0.034); full(roar(L - 0.05, r, 0.1, (0.85, 0.36), 1.2, 1.5, 0.02, 0.5, 1.6), 1.6, 0.05); full(level(fit(take(GATES, 0.5, 0.5 + (L - 0.05) * 0.7, 0.7, 60, 3500, 0.02, 0.3), L - 0.05)), 0.7, 0.05)
        full(level(back(fit(take(IMPLODE, 0.3, 1.2, 0.7, 70, 4200), 0.6))), 0.6, 0.1); o *= np.where(t_(L) < 0.55, 1.0, OUT(t_(L) - 0.55, 0.09))
    elif cid == "dark_breaks":
        full(cracks(0.25, r, (0.0,), 0.6, 250), 1.5, 0.02); full(snap(0.7, 0.55), 0.7, 0.02); full(cracks(0.5, r, tuple(0.24 + 0.022 * i + 0.006 * (i % 3) for i in range(9)), 0.7, 300), 0.9); full(shape(take(PANE, 5.8, 6.3, 0.6, 400, 5000, 0.01), 0.08, 0.06), 0.5, 0.24); full(shatter(L - 0.52, r), 1.5, 0.52)
        full(level(fit(take(AIR, 0.0, 0.6, 0.55, 120, 3500, 0.02, 0.2), 0.8)) * swell(0.8, 0.1, 0.6), 0.4, 0.55)
    else: raise KeyError(cid)
    if cid in DRY: o = dried(o, DRY[cid], 0.12)
    return bare(o, *OPEN[cid]) if cid in OPEN else o


DRY = {"sy_hurt": 0.32}
OPEN = {"sy_wake": (1.8, 0.7), "hunt_crawl": (2.0, 0.7), "eyes_near": (1.9, 0.7), "eclipse_join": (1.6, 0.8), "sy_stagger": (1.6, 0.8), "sy_awaken": (1.4, 0.9), "sy_death": (1.4, 0.9), "light_roar": (1.4, 0.9), "erase": (1.4, 0.9), "halves_shut": (1.4, 0.9), "light_pull": (1.5, 0.8), "ribs_shut": (1.6, 0.8), "hands_in": (1.5, 0.8), "ribs_open": (1.4, 0.8), "rend_self": (1.3, 0.8), "wings_grow": (1.7, 0.7), "tail_drive": (1.4, 0.8), "tail_coil": (1.6, 0.7), "halves_strain": (1.4, 0.8), "sy_rise": (1.5, 0.8)}
LOUD = {"hunt_surge", "tail_spear", "light_roar", "wings_clap", "jaws", "palm_gold_big", "hands_clap", "rend_self", "halves_shut", "dusk_d", "erase", "dark_breaks", "sy_awaken", "sy_death", "light_pull"}
SOFT = {"sy_wake", "hunt_crawl", "hunt_sink", "tail_coil", "wings_grow", "eyes_near"}
if __name__ == "__main__": sys.exit(main("syzareth", "syzareth_cues.json", build, LOUD, SOFT))
