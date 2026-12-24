#!/usr/bin/env python3
"""Sounds of Veyrath, the Abyssal Reaper, the last boss. He has no voice of his own: what speaks is everyone he has taken, a choir, screams and groans of many sizes
at once, with one thing far below them. His scythe is the heaviest blow in the game and every cut lets some of them out. Black wind, bone, chains; nothing rings.
Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_veyrath.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/veyrath_cues.json
"""
import sys

import numpy as np
import synth_althea as mix
from beast_kit import N, armour, back, band, bare, blade, bloom, cross, dried, edge, fit, grain, haunt, level, main, place, rock, shape, strike, swell, take, throat, torn, under, weight

SCREAMS, CHOIR, BANSHEE, GROAN, WHISPER, CREEP = 211872, 207809, 420682, 414136, 438989, 234044
DEMON, LION = 515856, 469123
WINGS, FLUTTER, VORTEX, AIR = 596541, 651753, 567241, 475135
CHAIN, IRON, BONE, CRACKS, RATTLE, RIP, WET, GROSS = 871033, 589621, 574752, 215140, 202102, 522168, 521958, 641040
FALL, DEBRIS, QUAKE, GRANITE = 109360, 703247, 222521, 347149


def souls(L, r, a=0.3, pitch=(0.72, 0.58), many=1.0, deep=1.0):
    """Everyone he has taken, at once: each starts a breath apart and sinks at its own pace."""
    p, q = pitch
    o = np.zeros(N(L))
    for k, (rec, start, m, g) in enumerate(((CHOIR, 1.0 + a, 0.62, 0.9), (SCREAMS, 0.8 + a, 0.85, 0.8), (BANSHEE, a, 0.62, 0.6), (GROAN, a, 0.95, 0.9), (SCREAMS, 2.4 + a, 0.55, 0.7))):
        t = 0.025 * k * many
        place(o, throat(rec, start, L - t, r, (p * m, q * m * float(r.uniform(0.9, 1.08))), 0.45, 80, 3200, (12, 40), 1.8), t, g)
    o = o + 0.9 * deep * throat(DEMON, 0.2, L, r, (p * 0.62, q * 0.6), 0.7, 45, 1700, (10, 28), 3.0) + 0.6 * deep * level(under(L, r, 36, 0.75, 0.7))
    return torn(o, L, r, 0.5, 0.22, 0.6, 0.4, 0.42)


def murmur(L, r, a=0.5, pitch=0.62):
    """The same crowd, whispering."""
    x = level(fit(take(WHISPER, a, a + L * pitch + 0.05, pitch, 140, 4500, 0.03, 0.1), L)) + 0.8 * level(fit(take(CREEP, a, a + L * pitch * 0.9 + 0.05, pitch * 0.9, 160, 4500, 0.03, 0.1), L))
    return x + 0.5 * level(fit(take(CHOIR, 1.5 + a, 1.5 + a + L * 0.4 + 0.05, 0.4, 60, 1800, 0.05, 0.1), L)) + 0.6 * level(under(L, r, 40, 0.8, 0.8))


def smoke(L, a=0.1, pitch=0.55):
    """Miasma: a fire with no light in it."""
    f = level(fit(mix.voidfire(a, a + L * pitch + 0.1, pitch, 0.03, 0.15), L))
    return level(cross(f, take(CHOIR, 1.0, 3.0, 0.5, 80, 3500), 0.5, 26)) + 0.5 * f


def wing(L, size=1.0, pitch=0.5, a=0.24):
    """One stroke of a wing as large as a sail."""
    o = np.zeros(N(L))
    place(o, level(fit(take(WINGS, a, a + L * pitch, pitch, 60, 3800, 0.02, 0.1), L)) * swell(L, L * 0.25, L * 0.6), 0, 1.0)
    place(o, take(AIR, 0.04, 0.7, 0.5, 40, 1500, 0.05, 0.2), 0, 0.9 * size)
    place(o, weight(L * 0.8, 0.7 * size), L * 0.15, 0.3 * size)
    return bare(o, 2.4, 0.6)


def gale(L, a=0.2, pitch=0.6):
    """Black wind, howling in many throats."""
    w = level(fit(take(VORTEX, a, a + L * pitch + 0.05, pitch, 50, 3800, 0.05, 0.15), L))
    return w + 0.6 * level(cross(w, take(SCREAMS, 1.0, 3.0, 0.6, 150, 4500), 0.6, 26)) + 0.5 * level(fit(take(AIR, 0.04, 0.7, 0.42, 40, 1600, 0.05, 0.2), L))


def bones(L, r, count=3, gap=0.04):
    o = np.zeros(N(L))
    for i in range(count):
        place(o, shape(take(BONE, 0.05 + 0.15 * i, 0.45 + 0.15 * i, float(r.uniform(0.48, 0.66)), 130, 3800), 0.018, 0.035), i * gap, 1.0 - 0.12 * i)
        place(o, shape(take(CRACKS, 0.05 + 0.2 * i, 0.4 + 0.2 * i, float(r.uniform(0.6, 0.8)), 150, 4200), 0.015, 0.03), i * gap + 0.01, 0.6)
    return o


def reap(L, r, at, air=0.7, size=1.8, pitch=0.92, body=None, let=0.8, hold=0.22, steel=2.4):
    """The scythe: a long black wind with voices in it, the hard edge, a mass behind it that no other enemy has, and the souls it lets out of him."""
    b = np.zeros(N(L - at))
    if body is not None:
        place(b, body, 0, 1.0)
    place(b, shape(take(IRON, 0.05, 0.5, 0.46, 70, 2000), 0.03, 0.05 * size), 0, 0.9)
    place(b, weight(min(L - at, 0.65), 1.4 * size), 0.012, 1.0)
    place(b, shape(take(FALL, 0.0, 0.5, 0.5, 40, 900), 0.05, 0.1), 0.012, 0.7)
    o = blade(L, r, at, air, size, pitch, steel, 0.0, 0.3, 0.8, b[: N(L - at)], hold)
    place(o, level(fit(take(AIR, 0.04, 0.7, 0.42, 40, 1200, 0.03, 0.1), at + 0.08)) * swell(at + 0.08, at, 0.06, 1.2), 0, 0.7)
    place(o, bloom(smoke(L - at - 0.02), 0.04, 0.16, 0.16), at + 0.02, 0.5)
    place(o, bloom(souls(L - at - 0.03, r, 0.4, (0.95, 0.6), 0.6, 0.6), 0.04, 0.12 + 0.05 * size, 0.18), at + 0.03, 0.55 * let)
    place(o, haunt(L, at, r, 0.62 * air + 0.15, 0.42, 1.6), 0, 1.4)
    o = bare(o, 1.35, 1.1)
    return np.tanh(1.5 * o / max(1e-6, float(np.abs(o).max())))


def drain(L, r):
    """A soul pulled out: it runs backwards."""
    return back(level(fit(take(SCREAMS, 1.2, 1.2 + L * 0.8, 0.8, 200, 4500, 0.05, 0.2), L))) * swell(L, L * 0.8, 0.06, 1.4)


def chains(L, a=0.1, pitch=0.62):
    return level(fit(take(CHAIN, a, a + L * pitch + 0.05, pitch, 110, 3600, 0.02, 0.1), L))


# what would drown in the sub bass on a phone is opened up: cue -> (the middle, the bottom)
OPEN = {"gale_takeoff": (2.4, 0.5), "grave_land": (2.6, 0.55), "grave_mist": (3.0, 0.6), "grave_tell": (3.6, 0.5), "souleye_beam": (2.4, 0.65), "souleye_heal_block": (3.5, 0.5), "vey_fall": (2.2, 0.6), "nightfall_heart": (2.4, 0.8),
        "stagger_groan": (2.0, 0.75), "scythe_draw": (1.6, 0.8), "nightfall_fear": (2.2, 0.6), "rend_daze": (1.8, 0.7), "rend_rise": (1.6, 0.7), "nightfall_gem": (1.7, 0.8), "miasma_mark": (2.0, 0.6), "rend_burst": (2.0, 0.7)}


def build(cid: str, L: float, r) -> np.ndarray:
    o = recipe(cid, L, r)
    return bare(o, *OPEN[cid]) if cid in OPEN else o


def recipe(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    # --- him
    if cid == "vey_wake":   # they stir when he moves
        place(o, murmur(L, r, 0.4) * swell(L, 0.12, 0.25), 0)
    elif cid == "vey_hurt":
        place(o, souls(L, r, 0.6, (1.0, 0.7), 0.3, 0.6) * swell(L, 0.01, L * 0.7), 0, 1.0)
        place(o, bones(L, r, 2), 0, 0.5)
    elif cid == "stagger_groan":   # Break: they all cry out, the scythe bites, a knee goes down (0.62 s)
        place(o, souls(0.95, r, 0.2, (0.85, 0.45)) * swell(0.95, 0.03, 0.5), 0.02, 1.0)
        place(o, rock(L - 0.6, r, 1.2), 0.6, 0.6)
        place(o, weight(L - 0.6, 1.5), 0.6, 0.8)
        place(o, bones(L - 0.62, r, 2), 0.62, 0.6)
    elif cid == "vey_rise":   # the wings beat him upright, and the crowd rises with him (0.4 s)
        place(o, murmur(0.5, r, 0.8, 0.7) * swell(0.5, 0.35, 0.1), 0, 0.8)
        place(o, wing(0.5, 1.3), 0.26, 0.8)
        place(o, souls(L - 0.4, r, 0.5, (0.78, 0.62)) * swell(L - 0.4, 0.04, 0.35), 0.4, 1.0)
    elif cid == "death_wail":   # every one of them, and then fewer, and fewer
        place(o, souls(L, r, 0.1, (0.95, 0.4), 2.0) * swell(L, 0.03, 0.9), 0, 1.0)
        place(o, souls(L - 0.7, r, 1.2, (0.55, 0.35), 3.0) * swell(L - 0.7, 0.2, 0.6), 0.7, 0.6)
    elif cid == "vey_fall":   # knee, then the wings and the bones of him
        place(o, weight(L, 1.6), 0, 0.9)
        place(o, rock(L, r, 1.2), 0, 0.5)
        place(o, bones(L, r, 4, 0.05), 0, 0.8)
        place(o, level(fit(take(FLUTTER, 1.2, 1.7, 0.5, 90, 3000, 0.02, 0.2), L)) * swell(L, 0.05, 0.3), 0.03, 0.4)
        o = bare(dried(o, 0.3, 0.11), 1.8, 0.75)
    elif cid == "death_ash":   # they are let go
        place(o, smoke(L, 0.0, 0.5) * swell(L, 0.2, 0.8), 0, 0.8)
        place(o, level(fit(take(CHOIR, 2.0, 2.0 + L * 0.7, 0.7, 120, 4000, 0.2, 0.5), L)) * swell(L, 0.5, 0.7), 0, 0.8)
        place(o, level(fit(take(SCREAMS, 1.5, 1.5 + L * 0.6, 0.6, 250, 4500, 0.2, 0.5), L)) * swell(L, 0.4, 0.8), 0, 0.4)
        place(o, level(fit(take(RATTLE, 0.05, 0.05 + L * 0.55, 0.55, 180, 3200, 0.02, 0.4), L)) * swell(L, 0.05, 0.6), 0.05, 0.4)
        o = bare(o, 1.5, 0.8)
    # --- 1 Twin Black Scythes
    elif cid == "scythe_draw":   # hauled up over the head, the crowd breathing in
        place(o, murmur(L, r, 0.9, 0.7) * swell(L, L * 0.75, 0.08, 1.4), 0, 0.9)
        place(o, take(AIR, 0.04, 0.6, 0.55, 45, 1700, 0.06, 0.18), 0.04, 0.8)
    elif cid == "scythe_cut":   # down through him into the floor, 200 ms in
        o = reap(L, r, 0.2, 0.68, 1.7, 0.92, 0.9 * rock(L - 0.2, r, 1.5), 0.6, 0.28)
    elif cid == "scythe_hook":   # torn back up; what comes out of him is not his
        o = reap(L, r, 0.2, 0.78, 1.6, 0.98, bones(0.4, r, 2), 1.2, 0.2)
    elif cid == "miasma_mark":
        place(o, bloom(smoke(L), 0.04, 0.14, 0.14), 0, 1.0)
        place(o, murmur(L, r, 1.4, 0.55) * swell(L, 0.05, 0.3), 0, 0.5)
    # --- 2 Death Claw and Tail Spike
    elif cid == "rend_coil":
        place(o, murmur(L, r, 0.2, 0.75) * swell(L, L * 0.75, 0.08, 1.4), 0, 0.9)
        place(o, bones(0.3, r, 3, 0.06), 0.12, 0.3)
    elif cid == "rend_claw":   # 180 ms in
        o = reap(L, r, 0.18, 0.88, 1.3, 1.02, 1.3 * fit(shape(take(RIP, 0.0, 0.4, 0.55, 120, 3800), 0.05, 0.07), 0.4), 0.7, 0.16, 2.0)
        for t in (0.0, 0.03, 0.06):
            place(o, edge(0.15, 0.4, 1.1), 0.09 + t, 0.18)
    elif cid == "rend_spin":   # the tail along the floor and up, 150 ms in
        b = 1.1 * bones(0.4, r, 2)
        place(b, fit(shape(take(WET, 0.0, 0.4, 0.55, 80, 2600), 0.03, 0.05), 0.4), 0, 0.8)
        o = reap(L, r, 0.15, 0.95, 1.4, 1.0, b, 0.6, 0.18, 2.0)
        place(o, level(fit(take(GRANITE, 0.1, 0.3, 0.9, 200, 3500, 0.02, 0.04), 0.16)) * swell(0.16, 0.14, 0.01), 0, 0.2)
    elif cid == "rend_rise":
        place(o, take(AIR, 0.04, 0.6, 0.6, 50, 1900, 0.06, 0.18), 0, 0.8)
        place(o, level(fit(take(RATTLE, 0.05, 0.05 + L * 0.7, 0.7, 200, 3400, 0.05, 0.1), L)) * swell(L, L * 0.7, 0.08), 0, 0.5)
        place(o, murmur(L, r, 1.1, 0.7) * swell(L, L * 0.75, 0.07), 0, 0.6)
    elif cid == "rend_slam":   # the tail comes over, the ribs of something shut round him; 150 ms in
        b = 0.9 * rock(L - 0.15, r, 1.8)
        place(b, bones(L - 0.15, r, 6, 0.045), 0.03, 1.0)
        o = reap(L, r, 0.15, 0.62, 1.9, 0.88, b, 0.8, 0.36)
    elif cid == "rend_bleed":
        place(o, shape(take(RIP, 0.0, 0.3, 0.7, 200, 4000), 0.02, 0.04), 0, 0.8)
        place(o, shape(take(WET, 0.0, 0.3, 0.7, 100, 2600), 0.02, 0.06), 0.02, 0.9)
    elif cid == "rend_daze":
        place(o, level(under(L, r, 54, 0.6, 0.5)) * swell(L, 0.04, 0.4), 0, 0.8)
        place(o, haunt(L, 0.15, r, 0.55, 0.3, 1.0), 0, 0.9)
        place(o, weight(L, 0.8), 0, 0.5)
    elif cid == "rend_burst":
        place(o, shape(take(GROSS, 0.0, 0.5, 0.6, 80, 3200), 0.04, 0.08), 0, 1.0)
        place(o, weight(L, 1.0), 0, 0.5)
        o = strike(o, edge(0.2, 0.7, 0.9), 0, 0.6, 0.2)
    elif cid == "rend_armor":   # plate split
        place(o, armour(L, r, 1.5, 0.4), 0, 1.0)
        place(o, shape(take(IRON, 0.05, 0.5, 0.6, 100, 2800), 0.03, 0.05), 0, 0.8)
        o = strike(dried(o, 0.2, 0.09), edge(0.2, 0.9, 0.85), 0, 0.8, 0.2)
    # --- 3 Black Gale Wings
    elif cid == "gale_spread":   # the air gathers under him
        place(o, back(gale(L)) * swell(L, L * 0.85, 0.06, 1.5), 0, 1.0)
        place(o, murmur(L, r, 0.7, 0.65) * swell(L, L * 0.8, 0.06), 0, 0.5)
    elif cid == "gale_gust":   # one stroke: a wall of it, on him 160 ms in
        place(o, wing(0.6, 1.8, 0.5), 0, 0.8)
        place(o, bloom(gale(L - 0.06, 0.4), 0.09, 0.25, 0.18), 0.06, 1.0)
        place(o, weight(L - 0.16, 1.4), 0.16, 0.8)
        place(o, take(DEBRIS, 0.1, 0.6, 0.9, 200, 3500, 0.03, 0.3), 0.16, 0.4)
        o = strike(bare(o, 1.4, 0.8), edge(0.2, 0.8, 0.75), 0.16, 0.5, 0.15)
    elif cid == "gale_vortex":   # it stands up round him, turning, and is torn away 420 ms in
        g = gale(L, 0.1, 0.72)
        t = np.arange(len(g)) / 44100
        turn = 0.65 + 0.35 * np.sin(2 * np.pi * (3.0 * t + 3.2 * t * t))
        place(o, g * turn * swell(L, 0.36, 0.3), 0, 1.0)
        place(o, weight(L - 0.42, 1.6), 0.42, 0.9)
        place(o, bloom(souls(L - 0.42, r, 0.7, (0.9, 0.6), 0.5, 0.6), 0.03, 0.14, 0.14), 0.42, 0.6)
        o = strike(bare(o, 1.4, 0.8), edge(0.25, 1.1, 0.85), 0.42, 0.9, 0.3)
    elif cid == "gale_takeoff":   # the stroke that lifts him; every glide begins with it
        o = wing(L, 1.3, 0.55, 0.9)
    elif cid == "gale_impact":   # out of the air, down through him into the stones, the wind bursting outward; 200 ms in
        o = reap(L, r, 0.2, 0.7, 1.9, 0.9, rock(L - 0.2, r, 1.7), 0.6, 0.3)
        place(o, bloom(gale(L - 0.24, 0.5), 0.05, 0.25, 0.18), 0.24, 0.35)
    elif cid == "gale_blind":   # ash over the eyes
        place(o, level(fit(take(FLUTTER, 1.1, 1.1 + L * 0.7, 0.7, 150, 3500, 0.04, 0.2), L)) * swell(L, 0.05, 0.3), 0, 0.6)
        place(o, haunt(L, 0.08, r, 0.55, 0.25, 0.8), 0, 0.9)
    elif cid == "gale_torn":   # a blessing ripped off
        place(o, shape(take(RIP, 0.0, 0.5, 0.65, 150, 4500), 0.06, 0.08), 0, 1.0)
        place(o, drain(L, r), 0, 0.5)
    # --- 4 Soul-Devouring Eye
    elif cid == "souleye_charge":   # souls dragged into the eye
        place(o, back(souls(L, r, 0.4, (0.6, 0.85), 1.0, 0.6)) * swell(L, L * 0.85, 0.05, 1.6), 0, 1.0)
        place(o, back(smoke(L)) * swell(L, L * 0.85, 0.05, 1.6), 0, 0.5)
    elif cid == "souleye_beam":   # it opens on him, 60 ms in: what it hits is torn out behind him
        place(o, bloom(souls(L - 0.02, r, 0.5, (1.0, 0.62), 0.3, 0.8), 0.03, 0.14, 0.13), 0.02, 0.9)
        place(o, bloom(smoke(L - 0.02), 0.03, 0.14, 0.13), 0.02, 0.6)
        place(o, weight(L - 0.06, 1.3), 0.06, 0.8)
        o = strike(o, edge(0.25, 1.1, 0.95), 0.06, 1.1, 0.35)
    elif cid == "souleye_gem":   # the stone on the scythe wakes: no chime, a breath
        place(o, murmur(L, r, 0.3, 0.8) * swell(L, L * 0.75, 0.08, 1.5), 0, 0.9)
        place(o, back(smoke(L, 0.2, 0.8)) * swell(L, L * 0.85, 0.05, 1.7), 0, 0.6)
    elif cid == "souleye_chain_throw":   # black iron paid out, round him at 140 ms
        place(o, chains(L, 0.1, 0.8) * swell(L, 0.06, 0.3), 0, 0.9)
        place(o, take(AIR, 0.04, 0.6, 0.85, 80, 2600, 0.02, 0.12), 0, 0.8)
        for t in (0.0, 0.05, 0.11):
            place(o, shape(take(IRON, 0.05, 0.4, 0.6, 100, 2600), 0.018, 0.03), 0.14 + t, 0.7)
        place(o, weight(L - 0.14, 1.0), 0.14, 0.6)
        o = strike(o, edge(0.2, 0.8, 0.95), 0.14, 0.9, 0.25)
    elif cid == "souleye_bind":
        place(o, chains(L, 0.6, 0.55) * swell(L, 0.03, 0.3), 0, 0.9)
        place(o, armour(L, r, 1.0, 0.4), 0, 0.5)
        place(o, murmur(L, r, 0.6, 0.55) * swell(L, 0.1, 0.25), 0, 0.4)
    elif cid == "souleye_break":   # the chain finds nothing, falls, and comes to pieces
        place(o, chains(L, 1.0, 0.75) * swell(L, 0.01, 0.35), 0, 0.8)
        for t in (0.0, 0.07, 0.12, 0.2):
            place(o, shape(take(IRON, 0.05, 0.4, float(r.uniform(0.6, 0.85)), 120, 3000), 0.015, 0.03), t, 0.7)
        place(o, souls(L, r, 1.0, (0.7, 0.5), 0.5, 0.4) * swell(L, 0.02, 0.35), 0, 0.3)
    elif cid == "souleye_drain":
        place(o, drain(L, r), 0, 0.9)
        place(o, level(under(L, r, 44, 1.3, 0.9)) * swell(L, L * 0.6, 0.15), 0, 0.6)
    elif cid == "souleye_burst":   # the chain comes taut, then all of it goes at once; 120 ms in
        place(o, chains(0.14, 0.3, 1.0) * swell(0.14, 0.12, 0.01), 0, 0.7)
        b = np.zeros(N(L - 0.12))
        place(b, bloom(smoke(L - 0.12, 0.0, 0.5), 0.03, 0.25, 0.2), 0, 0.9)
        place(b, weight(L - 0.12, 2.0), 0, 1.0)
        place(b, shape(take(GROSS, 0.0, 0.5, 0.5, 60, 2600), 0.04, 0.08), 0, 0.7)
        place(b, shape(take(IRON, 0.05, 0.5, 0.46, 70, 2200), 0.03, 0.06), 0, 0.8)
        place(b, bloom(souls(L - 0.12, r, 0.2, (1.0, 0.5), 1.0, 0.8), 0.05, 0.4, 0.2), 0, 0.8)
        place(o, b, 0.12, 1.0)
        o = strike(bare(o, 1.4, 0.85), edge(0.3, 1.5, 0.85), 0.12, 1.5, 0.4)
    elif cid == "souleye_heal_block":
        place(o, back(smoke(L)) * swell(L, L * 0.6, 0.08), 0, 0.9)
        place(o, weight(L * 0.5, 0.8), L * 0.6, 0.6)
    elif cid == "souleye_weaken":
        place(o, murmur(L, r, 0.9, 0.5) * swell(L, 0.05, 0.3), 0, 0.9)
        place(o, level(under(L, r, 60, 0.55, 0.6)) * swell(L, 0.03, 0.3), 0, 0.6)
    # --- 5 Vengeful Frenzy
    elif cid == "frenzy_twirl":
        place(o, take(AIR, 0.04, 0.6, 0.75, 70, 2400, 0.04, 0.15), 0.05, 0.9)
        place(o, souls(L, r, 0.9, (0.6, 0.85), 0.4, 0.7) * swell(L, L * 0.75, 0.06, 1.5), 0, 0.8)
    elif cid in ("frenzy_thrust", "frenzy_hook", "frenzy_spin", "frenzy_hip"):   # four cuts, each lets more of them out; 120 ms in
        k = ("frenzy_thrust", "frenzy_hook", "frenzy_spin", "frenzy_hip").index(cid)
        o = reap(L, r, 0.12, (0.95, 0.85, 1.1, 0.9)[k], 1.15 + 0.12 * k, (1.08, 0.98, 1.14, 1.0)[k], bones(0.3, r, 1 + k // 2), 0.5 + 0.3 * k, 0.13, 2.4)
    elif cid == "frenzy_leap":   # up, and for a moment there is nothing but them
        place(o, wing(L, 1.4, 0.55), 0, 0.8)
        place(o, souls(L, r, 0.6, (0.62, 0.9), 0.6) * swell(L, L * 0.85, 0.04, 1.5), 0, 0.8)
    elif cid == "frenzy_cleave":   # the skull comes up and bites; 200 ms in
        b = rock(L - 0.2, r, 1.9)
        place(b, bones(L - 0.2, r, 5, 0.04), 0.1, 1.0)
        o = reap(L, r, 0.2, 0.6, 2.1, 0.86, b, 1.3, 0.36)
    elif cid == "frenzy_shield":   # ribs and skulls close round him
        place(o, bones(L, r, 7, 0.07), 0, 0.8)
        place(o, murmur(L, r, 0.4, 0.55) * swell(L, 0.3, 0.3), 0, 0.7)
    elif cid == "frenzy_absorb":
        place(o, bones(L, r, 2, 0.03), 0, 1.0)
        place(o, weight(L, 0.8), 0, 0.5)
        o = strike(o, edge(0.15, 0.5, 0.8), 0, 0.5, 0.2)
    elif cid == "frenzy_break":
        place(o, bones(L, r, 8, 0.045), 0, 1.0)
        place(o, weight(L, 1.3), 0, 0.6)
        place(o, souls(L, r, 0.8, (0.9, 0.5), 0.6, 0.6) * swell(L, 0.02, 0.4), 0, 0.5)
        o = strike(o, edge(0.25, 1.0, 0.85), 0, 0.8, 0.25)
    elif cid == "frenzy_rend":
        place(o, shape(take(RIP, 0.0, 0.4, 0.6, 140, 4200), 0.04, 0.06), 0, 1.0)
        place(o, armour(L, r, 1.0, 0.35), 0, 0.6)
    # --- 6 Graveyard Miasma Rain
    elif cid == "grave_rise":
        place(o, wing(0.5, 1.3), 0, 0.7)
        place(o, murmur(L, r, 0.2, 0.55) * swell(L, L * 0.75, 0.08, 1.2), 0, 1.0)
    elif cid == "grave_mist":   # the air cut open; it rolls to him and over him 420 ms in
        place(o, blade(0.7, r, 0.02, 0.75, 1.0, 1.0, 1.3, 0.4, 0.2, 0.8, None, 0.1), 0, 0.6)
        place(o, smoke(L, 0.0, 0.5) * swell(L, 0.42, 0.35, 1.2), 0, 1.0)
        place(o, souls(L, r, 0.3, (0.6, 0.55), 2.0) * swell(L, 0.42, 0.35, 1.4), 0, 0.8)
        place(o, weight(L - 0.42, 1.2), 0.42, 0.6)
    elif cid == "grave_tell":   # the earth under him gives: dig, or be dug
        x = level(fit(take(QUAKE, 0.4, 0.4 + L * 0.8, 0.8, 90, 3500, 0.05, 0.12), L)) + 0.6 * level(fit(take(GRANITE, 0.2, 0.2 + L * 0.7, 0.7, 120, 3000, 0.05, 0.1), L))
        place(o, x * swell(L, L * 0.75, 0.08), 0, 0.8)
        place(o, level(fit(take(RATTLE, 0.05, 0.05 + L * 0.6, 0.6, 180, 3200, 0.05, 0.1), L)) * swell(L, L * 0.75, 0.08), 0, 0.4)
    elif cid in ("grave_spike", "grave_spikes_big"):   # bone out of the ground, 60 ms in; the second time a hand comes with it and shuts
        big = cid == "grave_spikes_big"
        place(o, rock(L - 0.06, r, 1.7 if big else 1.2), 0.06, 0.7)
        place(o, weight(L - 0.06, 1.9 if big else 1.3), 0.06, 0.9)
        place(o, bones(L - 0.06, r, 7 if big else 4, 0.04), 0.06, 1.2)
        place(o, bloom(smoke(L - 0.06), 0.04, 0.16, 0.14), 0.06, 0.4)
        if big:
            place(o, bloom(souls(L - 0.1, r, 0.6, (0.95, 0.55), 0.6, 0.8), 0.05, 0.25, 0.16), 0.1, 0.6)
        o = bare(dried(o, 0.5 if big else 0.3, 0.12), 1.4, 0.85)
        place(o, haunt(L, 0.06, r, 0.6, 0.35, 1.3), 0, 0.9)
        o = strike(o, edge(0.3, 1.5 if big else 1.1, 0.85), 0.06, 1.4, 0.35)
    elif cid == "grave_buffs":
        place(o, drain(L, r), 0, 0.8)
        place(o, murmur(L, r, 1.2, 0.5) * swell(L, 0.1, 0.35), 0, 0.6)
    elif cid == "grave_land":
        place(o, weight(L, 1.1), 0, 0.8)
        place(o, rock(L, r, 0.8), 0, 0.5)
        place(o, wing(L, 0.8, 0.7), 0, 0.4)
        o = bare(dried(o, 0.12, 0.08), 1.6, 0.8)
    elif cid == "grave_sweep":   # Death itself goes through him, 200 ms in
        o = reap(L, r, 0.2, 0.6, 1.9, 0.9, bones(0.5, r, 3), 1.7, 0.26)
        place(o, back(souls(0.22, r, 0.5, (0.8, 1.0), 0.2, 0.6)) * swell(0.22, 0.2, 0.01, 1.6), 0, 0.4)
    # --- 7 Torn-Wing Nightfall
    elif cid == "nightfall_roar":   # the sky goes out
        place(o, souls(L, r, 0.0, (0.7, 0.48), 2.0, 1.3) * swell(L, 0.12, 0.5), 0, 1.0)
        place(o, throat(LION, 0.1, L, r, (0.42, 0.34), 0.5, 45, 1500, (9, 22), 3.2) * swell(L, 0.1, 0.5), 0, 0.8)
    elif cid == "nightfall_heart":   # two beats of something very large
        for t, g in ((0.0, 0.9), (0.26, 1.0)):
            place(o, weight(0.3, 1.5), t, g)
            place(o, shape(take(WET, 0.0, 0.3, 0.42, 45, 900), 0.03, 0.05), t, 0.7 * g)
        place(o, murmur(L, r, 0.2, 0.5) * swell(L, 0.3, 0.15), 0, 0.3)
        o = bare(o, 2.6, 0.8)
    elif cid == "nightfall_gem":   # a small sun thrown; it goes out on him, twice, 220 ms in
        place(o, back(smoke(0.22, 0.1, 0.7)) * swell(0.22, 0.2, 0.01, 1.5), 0, 0.7)
        for t, g in ((0.22, 1.0), (0.32, 0.7)):
            place(o, bloom(smoke(L - t, 0.0, 0.5), 0.03, 0.2, 0.16), t, 0.9 * g)
            place(o, weight(L - t, 1.7), t, 0.9 * g)
            place(o, shape(take(FALL, 0.0, 0.5, 0.5, 45, 1500), 0.05, 0.08), t, 0.6 * g)
        place(o, bloom(souls(L - 0.24, r, 0.3, (0.95, 0.55), 0.8, 0.7), 0.05, 0.25, 0.18), 0.24, 0.6)
        o = strike(bare(o, 1.5, 0.8), edge(0.3, 1.4, 0.8), 0.22, 1.2, 0.35)
    elif cid == "nightfall_glide":
        place(o, wing(L, 1.0, 0.7), 0, 0.8)
        place(o, murmur(L, r, 0.7, 0.8) * swell(L, L * 0.7, 0.06), 0, 0.7)
    elif cid == "nightfall_cut":   # 180 ms in
        o = reap(L, r, 0.18, 0.85, 1.6, 0.98, bones(0.3, r, 1), 0.9, 0.18)
    elif cid == "nightfall_xcut":   # back across it, higher
        o = reap(L, r, 0.18, 0.95, 1.6, 1.06, bones(0.3, r, 2), 1.2, 0.18)
    elif cid == "nightfall_wings":   # one stroke, and the plumes stand in the floor and in him; 550 ms in
        place(o, wing(0.6, 1.8, 0.5), 0.12, 0.9)
        place(o, bloom(gale(0.5, 0.3), 0.08, 0.2, 0.12), 0.3, 0.6)
        place(o, weight(L - 0.55, 1.1), 0.55, 0.7)
        for i in range(7):
            t = 0.55 - 0.03 * (6 - i)
            o = strike(o, edge(0.2 if i < 6 else 0.28, 0.45 if i < 6 else 1.2, float(r.uniform(0.85, 1.1))), t, (0.35 + 0.06 * i) if i < 6 else 1.3, 0.08 if i < 6 else 0.35)
        place(o, haunt(L, 0.55, r, 0.8, 0.2, 1.0), 0, 0.6)
    elif cid == "nightfall_hook":   # hooked and thrown up, 180 ms in
        b = 1.0 * bones(0.4, r, 2)
        place(b, fit(shape(take(RIP, 0.0, 0.5, 0.5, 100, 3500), 0.06, 0.08), 0.4), 0, 0.9)
        o = reap(L, r, 0.18, 0.8, 1.7, 0.95, b, 1.4, 0.22)
    elif cid == "nightfall_rise":   # up in front of the black sun; everything is drawn towards him
        place(o, wing(0.5, 1.5), 0, 0.6)
        place(o, back(souls(L, r, 0.2, (0.55, 0.95), 1.5)) * swell(L, L * 0.9, 0.04, 1.6), 0, 1.0)
        place(o, back(gale(L, 0.2, 0.7)) * swell(L, L * 0.9, 0.04, 1.6), 0, 0.5)
    elif cid == "nightfall_sky":   # the sun split, the sky torn, all of them at once; 200 ms in. The largest sound in the game
        b = rock(1.1, r, 2.3)
        place(b, weight(0.9, 2.4), 0.02, 1.0)
        place(b, shape(take(RIP, 0.0, 0.9, 0.34, 60, 3500), 0.25, 0.2), 0.05, 0.9)
        place(b, bones(0.9, r, 6, 0.06), 0.1, 0.7)
        o = reap(L, r, 0.2, 0.52, 2.4, 0.82, fit(b, L - 0.2), 1.8, 0.5)
        place(o, bloom(souls(L - 0.3, r, 0.1, (0.9, 0.42), 2.0, 1.2), 0.1, 0.6, 0.35), 0.3, 0.5)
    elif cid == "nightfall_drain":
        place(o, drain(L, r), 0)
    elif cid == "nightfall_fear":   # they speak to him by name
        place(o, murmur(L, r, 0.1, 0.5) * swell(L, 0.15, 0.4), 0, 1.0)
        place(o, level(under(L, r, 40, 0.7, 1.0)) * swell(L, 0.1, 0.4), 0, 0.7)
        place(o, weight(0.3, 1.0), 0, 0.5)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


LOUD = {"scythe_cut", "scythe_hook", "rend_claw", "rend_spin", "rend_slam", "gale_gust", "gale_vortex", "gale_impact", "souleye_beam", "souleye_burst", "frenzy_thrust", "frenzy_hook", "frenzy_spin", "frenzy_hip",
        "frenzy_cleave", "grave_mist", "grave_spike", "grave_spikes_big", "grave_sweep", "nightfall_roar", "nightfall_gem", "nightfall_cut", "nightfall_xcut", "nightfall_wings", "nightfall_hook", "nightfall_sky", "death_wail"}
SOFT = {"vey_wake", "vey_hurt", "scythe_draw", "rend_coil", "rend_rise", "gale_spread", "gale_takeoff", "souleye_gem", "souleye_charge", "miasma_mark", "rend_bleed", "rend_daze", "gale_blind", "gale_torn", "souleye_heal_block",
        "souleye_weaken", "souleye_drain", "frenzy_twirl", "frenzy_absorb", "frenzy_rend", "grave_rise", "grave_tell", "grave_buffs", "grave_land", "nightfall_glide", "nightfall_drain", "nightfall_fear"}

if __name__ == "__main__":
    sys.exit(main("veyrath", "veyrath_cues.json", build, LOUD, SOFT))
