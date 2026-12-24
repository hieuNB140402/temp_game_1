#!/usr/bin/env python3
"""Sounds of Vaelor, the dragon knight, the elite's equal of Malvok: where the beast is ragged, he is one long column of breath. A dragon's roar with another an octave
under it, kept behind the visor until the Dragon Roar. His greatsword is good steel, the largest edge but the boss's, with lava following it out of the floor; what he
drives into the ground comes up as rock and void. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_vaelor.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/vaelor_cues.json
"""
import sys

import numpy as np
import synth_althea as mix
from beast_kit import N, back, band, bare, blade, bloom, cross, dried, edge, fit, haunt, level, main, place, rock, shape, strike, swell, take, throat, torn, under, weight

DRAGON, WYRM, GROAN = 85568, 559953, 435149
IRON, CLANK, GRANITE, RIP, WET, BONE = 589621, 616492, 347149, 522168, 521958, 574752
FALL, DEBRIS, QUAKE, FIRE = 109360, 703247, 222521, 157616


def dragon(L, r, a=0.1, pitch=(0.66, 0.54), rough=0.4, dark=0.8):
    """One long column of breath: the dragon, the same an octave under itself, a growl along its edge."""
    p, q = pitch
    v = throat(DRAGON, a, L, r, (p, q), rough, 50, 2400, (12, 32)) + 0.85 * throat(DRAGON, a, L, r, (p * 0.52, q * 0.52), rough, 45, 1300, (9, 22), 3.2) + 0.7 * throat(WYRM, a, L, r, (p, q), 0.6, 60, 2400, (18, 46))
    return torn(v, L, r, 0.7, 0.26, 0.8, 0.22, 0.45) + 0.6 * dark * level(under(L, r, 38, 0.75, 0.7))


def rumble(L, r, a=0.3, pitch=(0.55, 0.62)):
    """Behind the visor: he growls without opening his mouth."""
    v = throat(WYRM, a, L, r, pitch, 0.8, 50, 1600, (16, 40)) + 0.7 * throat(DRAGON, a, L, r, (pitch[0] * 0.55, pitch[1] * 0.55), 0.7, 45, 1000, (10, 26))
    return bare(torn(v, L, r, 0.3, 0.3, 0.6, 0.25, 0.45) + 0.5 * level(under(L, r, 42, 0.85, 0.6)), 2.6, 0.65)


def plate(size=1.0):
    """Black plate and a yard of steel: dull, close."""
    o = np.zeros(N(0.5))
    place(o, shape(take(IRON, 0.05, 0.5, 0.62, 100, 2600), 0.025, 0.04 * size), 0, 1.0)
    place(o, shape(take(CLANK, 0.1, 0.45, 0.42, 120, 2400), 0.015, 0.03 * size), 0, 0.6)
    return o


def lava(L, a=0.1, pitch=0.6):
    """It wells up: thick fire, cracking as it cools."""
    f = level(fit(mix.voidfire(a, a + L * pitch + 0.1, pitch, 0.02, 0.15), L)) + 0.6 * level(fit(take(FIRE, 0.1, 0.1 + L * 0.6, 0.6, 60, 4200, 0.02, 0.2), L))
    return f + 0.35 * level(fit(take(DEBRIS, 0.1, 0.1 + L * 1.1, 1.1, 700, 6000, 0.02, L * 0.6), L))


def scrape(L, a=0.1, pitch=0.8):
    """The point ploughing through stone."""
    return level(fit(take(GRANITE, a, a + L * pitch + 0.05, pitch, 160, 3600, 0.04, 0.1), L)) + 0.35 * level(fit(take(QUAKE, a, a + L * 0.9 + 0.05, 0.9, 200, 3800, 0.04, 0.1), L))


def spikes(L, r, at, size, count):
    """Stone driven up under him, one spike hard upon the other; the first at second `at`."""
    o = np.zeros(N(L))
    place(o, rock(L - at, r, size), at, 0.9)
    place(o, weight(L - at, size), at, 0.8)
    for i in range(count):
        t = at + 0.035 * i
        place(o, shape(take(QUAKE, 0.05 + 0.2 * i, 0.45 + 0.2 * i, float(r.uniform(0.6, 0.85)), 120, 4200), 0.02, 0.04), t, 0.8 - 0.1 * i)
        place(o, shape(take(BONE, 0.05, 0.35, 0.5, 160, 3200), 0.012, 0.025), t, 0.4)
    o = bare(dried(o, at + 0.26 + 0.06 * size, 0.12), 1.5, 0.85)
    place(o, haunt(L, at, r, 0.62, 0.3, 1.1), 0, 0.9)
    return strike(o, edge(0.3, 1.1 * size ** 0.5, 0.85), at, 1.3, 0.35)


def greatsword(L, r, at, air, size, pitch, body, fire=0.8, hold=0.2):
    """His blow: the wind of a very large blade and the voices in it, the hard edge, then the mass that comes behind, and lava bursting and hissing along the cut."""
    b = np.zeros(max(len(body), N(L - at)))
    place(b, body, 0, 1.1)
    place(b, plate(1.6 * size), 0, 0.7)
    place(b, weight(min(L - at, 0.6), 1.5 * size), 0.012, 1.1)                                                # the mass, a breath after the edge
    place(b, shape(take(FALL, 0.0, 0.5, 0.55, 45, 900), 0.05, 0.09), 0.012, 0.7)
    o = blade(L, r, at, air, size, pitch, 2.5, 0.0, 0.3, 0.8, b[: N(L - at)], hold)
    x = lava(L - at - 0.03, 0.05, 0.62)
    hiss = level(band(take(FIRE, 0.1, 0.1 + (L - at) * 0.9, 0.9, 200, 9000, 0.01, 0.2), 1500, 7000))
    place(o, bloom(x, 0.03, 0.14 + 0.08 * size, 0.16), at + 0.03, fire)
    place(o, bloom(hiss, 0.05, 0.12, 0.2), at + 0.05, 0.3 * fire)
    place(o, level(fit(take(475135, 0.04, 0.6, 0.5, 40, 1200, 0.03, 0.1), at + 0.08)) * swell(at + 0.08, at, 0.06, 1.2), 0, 0.6)   # the air shoved ahead of it
    h = haunt(L, at, r, 0.72 * air, 0.42, 1.9)
    place(o, h, 0, 1.7)
    o = bare(o, 1.35, 1.15)
    return np.tanh(1.25 * o / max(1e-6, float(np.abs(o).max())) * 1.2)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "cleave_lower":   # the point bites into the stones
        place(o, plate(0.8), 0, 0.7)
        place(o, rumble(L, r) * swell(L, 0.1, 0.2), 0, 0.9)
    elif cid == "cleave_plough":   # dragged behind him over two strides
        place(o, scrape(L) * swell(L, 0.2, 0.2), 0, 0.8)
        place(o, lava(L, 0.2) * swell(L, 0.4, 0.2), 0, 0.35)
    elif cid == "cleave_glint":   # he holds; the breath is held with him
        place(o, back(lava(L, 0.1, 0.9)) * swell(L, L * 0.8, 0.05, 1.6), 0, 0.7)
        place(o, rumble(L, r, 0.8, (0.6, 0.8)) * swell(L, L * 0.75, 0.06, 1.4), 0, 0.9)
    elif cid == "cleave_impact":   # torn out of the floor through him, the lava after it; 200 ms in
        b = rock(L - 0.2, r, 1.6)
        place(b, plate(1.3), 0, 0.8)
        o = greatsword(L, r, 0.2, 0.7, 1.7, 0.98, b, 1.0, 0.3)
    elif cid == "flurry_raise":
        place(o, rumble(L, r, 0.5, (0.6, 0.78)) * swell(L, L * 0.75, 0.08, 1.3), 0, 0.9)
        place(o, plate(0.6), 0.04, 0.4)
    elif cid == "flurry_cut1":   # up through the chest, 150 ms in
        o = greatsword(L, r, 0.15, 1.0, 1.1, 1.08, plate(0.8), 0.8, 0.15)
    elif cid == "flurry_cut2":   # down into the floor, 150 ms in
        b = rock(L - 0.15, r, 1.1) * 0.8
        place(b, plate(1.1), 0, 0.8)
        o = greatsword(L, r, 0.15, 0.82, 1.35, 0.96, b, 0.85, 0.2)
    elif cid == "flurry_coil":   # the empty hand comes up, void in the talons
        place(o, back(level(fit(take(567241, 0.2, 0.2 + L * 0.7, 0.7, 60, 3500), L))) * swell(L, L * 0.85, 0.05, 1.5), 0, 0.8)
        place(o, rumble(L, r, 1.0, (0.7, 0.85)) * swell(L, L * 0.7, 0.08), 0, 0.6)
    elif cid == "flurry_claw":   # talons and torn plate, 150 ms in
        o = greatsword(L, r, 0.15, 0.92, 1.1, 1.05, 1.3 * fit(shape(take(RIP, 0.0, 0.4, 0.62, 140, 4000), 0.04, 0.06), 0.35), 0.25, 0.15)
        for t in (0.0, 0.028, 0.055):
            place(o, edge(0.15, 0.4, 1.2), 0.07 + t, 0.4)
    elif cid == "flurry_draw":   # he leaps back, the point is levelled
        place(o, take(475135, 0.04, 0.6, 0.8, 60, 2200, 0.03, 0.2), 0, 0.7)
        place(o, plate(1.0), 0.27, 0.5)
        place(o, rumble(L, r, 0.2, (0.6, 0.85)) * swell(L, L * 0.85, 0.05, 1.5), 0, 0.9)
    elif cid == "flurry_thrust":   # clean through and out the other side, 200 ms in
        o = greatsword(L, r, 0.2, 0.9, 1.5, 1.05, plate(1.3), 0.95, 0.2)
    elif cid == "flurry_bleed":
        place(o, shape(take(RIP, 0.0, 0.3, 0.75, 220, 4200), 0.02, 0.04), 0, 0.8)
        place(o, shape(take(WET, 0.0, 0.3, 0.75, 110, 2600), 0.02, 0.06), 0.02, 0.9)
    elif cid == "rift_raise":   # the sword goes up; the air goes with it
        place(o, take(475135, 0.04, 0.6, 0.65, 50, 1800, 0.05, 0.2), 0, 0.8)
        place(o, rumble(L, r, 0.4, (0.55, 0.7)) * swell(L, 0.2, 0.15), 0, 0.9)
        o = bare(o, 1.4, 0.85)
    elif cid == "rift_charge":   # the blade glows
        place(o, back(lava(L, 0.2, 0.8)) * swell(L, L * 0.85, 0.04, 1.6), 0, 1.0)
        place(o, haunt(L, L - 0.05, r, 0.8, 0.08, 0.8), 0, 0.5)
    elif cid in ("rift_slam", "rift_drive"):   # driven into the floor to the guard, 60 ms in
        k = 1.4 if cid == "rift_slam" else 1.0
        place(o, plate(1.3 * k), 0.06, 0.9)
        place(o, rock(L - 0.06, r, 1.2 * k), 0.06, 0.8)
        place(o, weight(L - 0.06, 1.2 * k), 0.06, 0.8)
        o = strike(bare(dried(o, 0.3 * k, 0.1), 1.5, 0.85), edge(0.25, 1.1 * k, 0.95), 0.06, 1.3, 0.3)
    elif cid == "rift_crack":   # the crack runs along the floor to him, splitting as it goes
        x = level(fit(take(QUAKE, 0.1, 0.1 + L, 1.0, 120, 4200, 0.03, 0.15), L)) + 0.7 * scrape(L, 0.5, 0.95)
        place(o, x * swell(L, L * 0.6, 0.12, 0.8), 0, 0.8)
        place(o, level(under(L, r, 44, 1.3, 0.7)) * swell(L, L * 0.7, 0.1), 0, 0.6)
        place(o, haunt(L, L - 0.12, r, 0.7, 0.1, 1.0), 0, 0.5)
    elif cid == "rift_spike":   # 60 ms in
        o = spikes(L, r, 0.06, 1.3, 3)
    elif cid == "rift_spike_big":
        o = spikes(L, r, 0.06, 2.0, 5)
        place(o, bloom(lava(L - 0.1), 0.05, 0.3, 0.18), 0.1, 0.45)
    elif cid == "rift_wrench":
        place(o, scrape(L, 0.4, 0.9) * swell(L, 0.06, 0.25), 0, 0.9)
        place(o, plate(0.8), 0.1, 0.5)
        place(o, rumble(L, r, 0.9, (0.65, 0.55)) * swell(L, 0.08, 0.2), 0, 0.5)
    elif cid == "roar_breath":   # the chest fills; the runes kindle
        place(o, back(level(fit(take(532156, 0.1, 0.1 + L * 0.6, 0.6, 80, 3500), L))) * swell(L, L * 0.88, 0.04, 1.4), 0, 1.0)
        place(o, rumble(L, r, 0.2, (0.45, 0.62)) * swell(L, L * 0.8, 0.06, 1.2), 0, 0.7)
    elif cid == "roar_roar":   # the visor opens
        place(o, dragon(L, r, 0.05, (0.68, 0.56)) * swell(L, 0.05, 0.45), 0)
    elif cid == "roar_bark":   # again, shorter
        place(o, dragon(L, r, 0.35, (0.74, 0.58)) * swell(L, 0.03, 0.3), 0)
    elif cid == "roar_bark_last":   # the last is the largest
        place(o, dragon(L, r, 0.1, (0.62, 0.46), 0.5) * swell(L, 0.03, 0.55), 0)
        place(o, bloom(lava(L), 0.05, 0.4, 0.25), 0, 0.3)
    elif cid == "roar_ring":   # the ring of it reaches him 460 to 520 ms after it leaves the mouth
        place(o, level(fit(take(475135, 0.04, 0.6, 0.5, 40, 2000, 0.1, 0.2), L)) * swell(L, 0.42, 0.15, 1.3), 0, 0.8)
        place(o, weight(L - 0.48, 1.0), 0.48, 0.9)
        o = bare(o, 4.0, 0.5)
        place(o, haunt(L, 0.48, r, 0.65, 0.16, 1.2), 0, 0.7)
    elif cid == "roar_glitch":   # it goes through him
        place(o, shape(take(WET, 0.0, 0.3, 0.6, 90, 2600), 0.02, 0.04), 0, 0.9)
        place(o, weight(L, 0.8), 0, 0.6)
        o = strike(o, edge(0.2, 0.6, 0.8), 0, 0.6, 0.2)
    elif cid == "roar_daze":   # his ears close: low, swimming, whispering
        place(o, level(under(L, r, 56, 0.6, 0.5)) * swell(L, 0.04, 0.4), 0, 0.8)
        place(o, haunt(L, 0.15, r, 0.6, 0.3, 0.9), 0, 0.9)
        place(o, weight(L, 0.7), 0, 0.5)
    elif cid == "roar_settle":
        place(o, rumble(L, r, 0.6, (0.62, 0.42)) * swell(L, 0.08, 0.5), 0)
    elif cid == "vael_hurt":
        place(o, plate(0.9), 0, 0.7)
        place(o, rumble(L, r, 1.4, (0.95, 0.65)) * swell(L, 0.01, L * 0.7), 0, 0.9)
    elif cid == "vael_groan":   # Break: flung upright, the sword bites (0.52 s), the knee follows (0.62 s)
        place(o, dragon(0.8, r, 0.6, (0.72, 0.44), 0.6) * swell(0.8, 0.03, 0.45), 0.02, 0.9)
        place(o, plate(1.3), 0.5, 0.8)
        place(o, rock(L - 0.6, r, 1.1), 0.6, 0.6)
        place(o, weight(L - 0.6, 1.3), 0.6, 0.9)
        place(o, rumble(L - 0.62, r, 0.4, (0.5, 0.42)) * swell(L - 0.62, 0.1, 0.25), 0.62, 0.5)
        o = bare(o, 2.0, 0.65)
    elif cid == "vael_rise":   # the runes light, he heaves up, the blade comes out of the stone (0.46 s)
        place(o, rumble(0.55, r, 0.2, (0.45, 0.65)) * swell(0.55, 0.35, 0.1), 0, 0.8)
        place(o, scrape(0.3, 0.4, 0.9) * swell(0.3, 0.04, 0.15), 0.4, 0.7)
        place(o, plate(0.8), 0.46, 0.5)
        place(o, dragon(L - 0.44, r, 0.3, (0.7, 0.6)) * swell(L - 0.44, 0.03, 0.3), 0.44, 0.8)
    elif cid == "vael_death":   # thrown back; the roar begins and cannot be finished
        place(o, dragon(0.85, r, 0.1, (0.78, 0.42), 0.6) * swell(0.85, 0.02, 0.5), 0, 1.0)
        place(o, rumble(L - 0.75, r, 0.3, (0.45, 0.6)) * swell(L - 0.75, 0.35, 0.3), 0.75, 0.6)
    elif cid == "vael_knee":
        place(o, plate(1.4), 0, 0.9)
        place(o, weight(L, 1.4), 0, 0.9)
        place(o, rock(L, r, 1.1), 0.02, 0.5)
        o = bare(dried(o, 0.22, 0.09), 3.0, 0.6)
    elif cid == "vael_ash":   # the arm gives (plate on plate), then the lava that lived in him has him
        place(o, plate(1.1), 0, 0.8)
        place(o, weight(0.4, 1.0), 0, 0.7)
        place(o, dragon(0.8, r, 0.8, (0.46, 0.34), 0.8, 1.0) * swell(0.8, 0.12, 0.5), 0.04, 0.5)
        place(o, bloom(lava(L - 0.25, 0.0, 0.5), 0.2, L * 0.4, 0.3), 0.25, 0.9)
        o = bare(o, 2.2, 0.65)
        place(o, haunt(L, 0.7, r, 0.55, 0.45, 1.3), 0, 0.5)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("vaelor", "vaelor_cues.json", build, {"cleave_impact", "flurry_cut1", "flurry_cut2", "flurry_claw", "flurry_thrust", "rift_slam", "rift_spike", "rift_spike_big", "roar_roar", "roar_bark", "roar_bark_last", "vael_knee"},
                  {"cleave_lower", "cleave_glint", "flurry_raise", "flurry_coil", "flurry_draw", "flurry_bleed", "rift_raise", "rift_wrench", "roar_breath", "roar_glitch", "roar_daze", "roar_settle", "vael_hurt"}))
