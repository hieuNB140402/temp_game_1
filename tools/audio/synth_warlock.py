#!/usr/bin/env python3
"""Sounds of the Lantern Warlock: he never raises his voice. He whispers, and what he whispers to answers. The soul fire hisses and speaks, the imps cackle and shriek,
the demon behind the gate is the largest throat among the normal enemies. The lantern is iron and glass. Since Task 20.182 his fire is the dead themselves: a dark flame with
breath and a far crowd moaning in it, that swells into their scream in the breath; claws tear flesh low and wet, nothing is steel, little over 3 kHz. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_warlock.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/warlock_cues.json
"""
import sys

import numpy as np
import synth_althea as mix
from beast_kit import N, armour, back, bare, blade, bloom, cross, dried, edge, fit, grain, haunt, level, main, place, rock, shape, strike, swell, take, throat, under, weight

WHISPER, SCREAMS, DEMONIC, GROAN = 234044, 211872, 438989, 414136
ROAR, DEMON, BEAST, LAUGH, SHRIEK = 85568, 515856, 469123, 205751, 202100
LANTERN, GLASS, CHAIN, CLANK, BONE, RIP = 411530, 802591, 871033, 616492, 574752, 522168
ROCK, DEBRIS, FALL, FIRE = 524312, 703247, 109360, 157616
CROWD, GUT, CARCASS, THUD, FLAME = 764158, 530919, 234236, 640204, 260555


def tone(x, k=1.7): return np.tanh(k * x) * 0.6


def dead(L, r, a=2.0, pitch=0.6, near=0.5):
    """Those who follow the lantern: a crowd dragged down and heard through a wall, single voices of it nearer, all of them breathing. near 0..1: how clearly they are heard."""
    top = 1100 + 1900 * near
    far = level(fit(take(CROWD, a, a + L * pitch + 0.1, pitch, 170, top, 0.03, 0.1), L)); one = level(fit(take(SCREAMS, 1.2, 1.2 + min(2.4, L * 0.7 + 0.1), 0.62, 200, top + 500, 0.03, 0.1), L))
    man = throat(GROAN, 4.9, L, r, (0.7, 0.58), 0.4, 120, top, (12, 30), 1.8)
    return far + 0.75 * one * (0.55 + 0.45 * grain(L, r, 5, 14, 0.6)) + 0.5 * level(man)


def cold(L, r, a=0.05, pitch=0.7, voices=0.8, near=0.5):
    """His fire: a real flame, dark and dry, with the dead in it."""
    return level(fit(take(FLAME, a, a + min(0.9, L * pitch + 0.1), pitch, 200, 2800, 0.01, 0.12), L)) + 0.6 * level(fit(take(FIRE, 0.1, 0.1 + L * 0.7, 0.7, 120, 2600, 0.02, 0.15), L)) + voices * dead(L, r, 2.0 + a, 0.6, near)


def flesh(L, r, size=1.0, tears=(0.0, 0.045, 0.085)):
    """Talons in him: hide ripped in long strokes, wet, the weight of the thing behind it."""
    o = np.zeros(N(L))
    for i, t in enumerate(tears): place(o, shape(take(RIP if i % 2 else GUT, 0.02 + 0.05 * i, 0.27 + 0.05 * i, 0.8 - 0.05 * i, 240, 3200, 0.003), 0.05, 0.045, 0.003), t, 0.8)
    place(o, shape(take(CARCASS, 20.95, 21.5, 0.68, 180, 2800, 0.004), 0.08 * size, 0.06, 0.004), 0, 0.8); place(o, shape(take(THUD, 0.17, 0.7, 0.68, 55, 1000, 0.003), 0.06 * size, 0.06 * size, 0.003), 0.004, size)
    return o


def murmur(L, r, a=0.5, pitch=0.72, dark=0.6):
    """His voice: two whispers over one another, dragged down, with something breathing beneath."""
    x = level(fit(take(WHISPER, a, a + L * pitch + 0.05, pitch, 180, 5000, 0.02, 0.08), L)) + 0.8 * level(fit(take(DEMONIC, a, a + L * 0.62 + 0.05, 0.62, 120, 3500, 0.02, 0.08), L))
    return x + dark * level(under(L, r, 50, 0.85, 0.8))


def moan(L, r, a=0.1, pitch=(0.8, 0.5), dark=0.8):
    """When he is hurt the whisper cracks and there is a man's groan in it."""
    return throat(GROAN, a, L, r, pitch, 0.5, 90, 2600, (18, 46), 2.0) + 0.45 * murmur(L, r, 0.9, 0.7, 0.0) + dark * level(under(L, r, 50, 0.75, 0.6))


def demon(L, r, a=0.1, pitch=(0.62, 0.5), rough=0.6):
    """The horned one: a dragon's roar and a demon's, an octave down, torn."""
    return throat(ROAR, a, L, r, pitch, rough, 50, 2600, (14, 40)) + 0.7 * throat(BEAST, a, L, r, (pitch[0] * 0.9, pitch[1] * 0.9), rough, 70, 3000, (18, 50)) + 0.8 * level(under(L, r, 40, 0.75, 0.6))


def imp(L, r, pitch=(0.95, 0.8), a=0.0):
    return throat(LAUGH, a, L, r, pitch, 0.5, 220, 4200, (30, 70), 2.0) + 0.5 * throat(SHRIEK, 0.62, L, r, (pitch[0] * 0.8, pitch[1] * 0.8), 0.4, 250, 4500, (30, 80)) + 0.35 * level(under(L, r, 62, 0.8, 0.4))


def soul(L, a=0.1, pitch=0.85):
    """Blue fire: it hisses rather than roars, and there are voices in it."""
    f = level(fit(mix.voidfire(a, a + L * pitch + 0.1, pitch, 0.02, 0.12), L))
    return level(cross(f, take(SCREAMS, 1.0, 3.0, 0.8, 200, 6000), 0.7, 28)) + 0.5 * f


def iron(size=1.0):
    """The lantern's iron, dull."""
    o = np.zeros(N(0.4))
    place(o, shape(take(CLANK, 0.1, 0.45, 0.5, 180, 3200), 0.015, 0.03 * size), 0, 0.9)
    place(o, shape(take(637099, 0.0, 0.4, 0.7, 120, 3000), 0.02, 0.04 * size), 0, 0.8)
    return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "wl_whisper":   # he speaks to the lantern
        place(o, murmur(L, r) * swell(L, 0.1, 0.25), 0)
        place(o, fit(take(LANTERN, 0.2, 0.2 + L, 1.0, 400, 3500, 0.05, 0.2), L), 0, 0.35)
    elif cid == "wl_slam":   # the lantern's foot into the stones: dull iron, stone, and the first of them let out
        place(o, iron(1.4), 0, 0.8); place(o, shape(take(THUD, 0.17, 0.7, 0.75, 60, 1100, 0.003), 0.05, 0.05, 0.003), 0, 1.1); place(o, rock(L, r, 0.9), 0, 0.7)
        o = tone(dried(o, 0.16, 0.08), 1.8); place(o, dead(L - 0.06, r, 3.0, 0.62, 0.4) * swell(L - 0.06, 0.08, 0.25), 0.06, 0.35)
    elif cid == "wl_soulfire":   # it spills out and runs over the floor to him, and they are in it
        place(o, tone(bloom(cold(L, r, 0.05, 0.75, 1.1, 0.6), 0.05, L * 0.5, 0.16), 1.8), 0, 1.0)
    elif cid == "wl_rise":   # the floor gives way, those below cry out, the hand comes up through them
        place(o, rock(L, r, 1.0), 0, 0.7); place(o, level(fit(take(FALL, 0.0, 0.7, 0.55, 60, 1800, 0.03, 0.2), L)), 0, 0.5)
        place(o, demon(L, r, 0.5, (0.5, 0.62), 0.8) * swell(L, 0.2, 0.15), 0, 0.7); place(o, dead(L, r, 4.0, 0.66, 0.7) * swell(L, 0.3, 0.12), 0, 0.7)
        o = tone(o, 1.7)
    elif cid == "wl_crush":   # it closes; the grip bites 120 ms in: bones, wet, and what it wrings out of him screams away
        w = level(fit(take(475135, 0.0, 0.25, 0.6, 90, 1800, 0.02, 0.02), 0.13)); place(o, w * swell(0.13, 0.11, 0.015, 1.6), 0, 0.6); b = np.zeros(N(L - 0.12))
        for t, g, p in ((0.0, 1.0, 0.55), (0.05, 0.7, 0.66), (0.11, 0.5, 0.5)): place(b, shape(take(BONE, 0.33, 0.8, p, 140, 2600, 0.004), 0.03, 0.04, 0.004), t, g)
        place(b, flesh(L - 0.12, r, 1.3, (0.0, 0.05)), 0, 0.9); place(b, weight(L - 0.12, 1.5), 0, 0.8); place(o, tone(dried(b, 0.3, 0.1), 2.0), 0.12, 1.5)
        place(o, tone(dead(L - 0.2, r, 5.0, 0.72, 0.9) * swell(L - 0.2, 0.04, 0.4), 1.6), 0.2, 0.5)
    elif cid == "wl_throw":   # the lantern swung, two gouts of fire thrown out of it
        place(o, take(475135, 0.04, 0.6, 0.85, 110, 2200, 0.02, 0.15), 0, 0.8); place(o, tone(bloom(cold(L - 0.08, r, 0.1, 0.85, 0.5, 0.5), 0.02, 0.09, 0.1), 1.8), 0.08, 1.0)
    elif cid == "wl_imp":   # the small one, quick and spiteful
        place(o, imp(L, r) * swell(L, 0.03, 0.15), 0)
    elif cid == "wl_imp_big":   # the larger one, waiting, then leaping
        place(o, (imp(L, r, (0.7, 0.62), 0.4) + 0.5 * throat(442817, 0.1, L, r, (0.6, 0.7), 0.7, 120, 2600)) * swell(L, 0.06, 0.15), 0)
    elif cid == "wl_claw":   # talons, 150 ms in: it comes down on him, rips three times, and he bleeds cold smoke
        w = level(fit(take(475135, 0.0, 0.3, 0.75, 120, 2000, 0.02, 0.01), 0.16)); place(o, w * swell(0.16, 0.14, 0.02, 1.6), 0, 0.6)
        place(o, tone(dried(flesh(L - 0.15, r, 0.9), 0.24, 0.09), 2.0), 0.15, 1.4); place(o, dead(L - 0.22, r, 6.0, 0.7, 0.3) * swell(L - 0.22, 0.05, 0.25), 0.22, 0.2)
    elif cid == "wl_gate":   # the world torn open behind him, two horns of stone driven up through the floor; the other side is full of them
        place(o, back(level(fit(take(567241, 0.2, 0.7, 0.6, 60, 2400), 0.18))) * swell(0.18, 0.16, 0.01, 2.0), 0, 0.6)
        place(o, rock(L - 0.18, r, 1.6), 0.18, 0.9); place(o, shape(take(RIP, 0.0, 0.8, 0.42, 90, 2600), 0.2, 0.15), 0.18, 0.7); place(o, weight(L - 0.18, 1.8), 0.18, 0.7)
        o = tone(o, 1.8); place(o, tone(dead(L - 0.24, r, 2.2, 0.56, 0.5) * swell(L - 0.24, 0.3, 0.45), 1.6), 0.24, 0.65); place(o, bloom(cold(L - 0.2, r, 0.0, 0.6, 0.0), 0.1, 0.35, 0.2), 0.2, 0.4)
    elif cid == "wl_roar":   # the horned one puts its head through
        place(o, demon(L, r) * swell(L, 0.05, 0.35), 0)
    elif cid == "wl_swing":
        place(o, take(475135, 0.04, 0.6, 0.6, 50, 1800, 0.03, 0.12), 0, 1.0)
        place(o, level(under(L, r, 50, 0.8, 0.8)) * swell(L, 0.12, 0.06), 0, 0.4)
        o = bare(o, 2.0, 0.7)
    elif cid == "wl_quake":   # the open hand on the stones, 100 ms in: him under it, then the floor
        b = np.zeros(N(L - 0.1)); place(b, flesh(L - 0.1, r, 1.3, (0.0,)), 0, 0.6); place(b, shape(take(THUD, 0.17, 0.9, 0.52, 45, 900, 0.003), 0.1, 0.1, 0.003), 0, 1.3); place(b, rock(L - 0.1, r, 1.8), 0.01, 1.0); place(b, weight(L - 0.1, 1.8), 0, 0.8)
        place(b, shape(take(ROCK, 0.0, 0.8, 0.6, 110, 2800, 0.004), 0.14, 0.12, 0.004), 0.05, 0.9); place(b, level(fit(take(DEBRIS, 0.4, 0.9, 0.95, 260, 3000, 0.02, 0.2), 0.5)) * swell(0.5, 0.04, 0.4), 0.16, 0.4)
        place(o, tone(dried(b, 0.5, 0.14), 1.9), 0.1, 1.5)
    elif cid == "wl_inhale":   # they are dragged down into the throat, screaming backwards
        place(o, tone(back(cold(L, r, 0.05, 0.8, 1.3, 0.8)) * swell(L, L * 0.9, 0.03, 1.8), 1.7), 0, 1.0); place(o, demon(L, r, 0.8, (0.45, 0.7), 0.9) * swell(L, L * 0.85, 0.05, 1.3), 0, 0.5)
    elif cid == "wl_breath":   # the breath: all of them at once, a scream that swells as it comes and breaks on him 240 ms in, the fire roaring under it
        e = np.minimum(1.0, 0.35 + np.arange(N(L)) / 44100 / 0.24 * 0.65) * swell(L, 0.01, 0.42)
        place(o, tone(dead(L, r, 2.6, 0.74, 1.0) * e, 1.7), 0, 1.15); place(o, tone(cold(L, r, 0.05, 0.62, 0.0), 1.6) * e, 0, 0.9); place(o, demon(L, r, 0.2, (0.6, 0.48), 0.8) * swell(L, 0.05, 0.4), 0, 0.5)
        place(o, tone(shape(take(THUD, 0.17, 0.9, 0.55, 50, 1000, 0.003), 0.1, 0.09, 0.003), 1.8), 0.24, 1.2); place(o, weight(0.5, 1.4), 0.23, 0.7)
    elif cid == "wl_shut":   # the gate falls to, and cuts them off
        place(o, dead(0.2, r, 5.0, 0.7, 0.7) * swell(0.2, 0.15, 0.02, 1.4), 0, 0.7); place(o, rock(L - 0.18, r, 1.1), 0.18, 0.8); place(o, weight(L - 0.18, 1.2), 0.18, 0.7); place(o, shape(take(THUD, 0.17, 0.7, 0.6, 55, 1000, 0.003), 0.06, 0.06, 0.003), 0.18, 1.0)
        o = tone(dried(o, 0.36, 0.1), 1.8)
    elif cid == "wl_hurt":
        place(o, moan(L, r, 0.2, (1.0, 0.7), 0.4) * swell(L, 0.012, L * 0.7), 0, 1.0)
        place(o, fit(take(LANTERN, 0.3, 0.7, 1.1, 400, 3500, 0.005, 0.15), L), 0.02, 0.5)
    elif cid == "wl_groan":   # Break: he reels, the lantern hits the stones (0.68 s), he hangs on it
        place(o, moan(0.85, r) * swell(0.85, 0.03, 0.45), 0.02, 1.0)
        place(o, iron(1.1), 0.64, 0.8)
        place(o, weight(L - 0.64, 0.8), 0.64, 0.5)
        place(o, murmur(L - 0.7, r, 1.4, 0.6, 0.6) * swell(L - 0.7, 0.08, 0.2), 0.7, 0.45)
    elif cid == "wl_kindle":   # the flame leaps up in the glass, and he with it
        place(o, murmur(L, r, 0.3, 0.8, 0.8) * swell(L, 0.35, 0.25), 0, 0.8)
        place(o, bloom(soul(L - 0.06, 0.1, 0.9), 0.04, 0.3, 0.15), 0.06, 0.8)
        place(o, demon(L - 0.42, r, 0.4, (0.55, 0.6), 0.8) * swell(L - 0.42, 0.06, 0.25), 0.42, 0.5)
    elif cid == "wl_deathcry":   # the one time he is loud: the whisper torn into a cry
        place(o, moan(L, r, 0.1, (1.05, 0.5), 0.8) * swell(L, 0.01, 0.45), 0, 1.0)
        place(o, throat(420682, 0.2, 0.6, r, (0.6, 0.42), 0.6, 150, 3500, (26, 60)) * swell(0.6, 0.02, 0.35), 0.02, 0.7)
    elif cid == "wl_glass":   # it falls, breaks, and what was shut in it is out
        place(o, iron(1.2), 0, 0.8)
        place(o, shape(take(GLASS, 0.0, 0.6, 0.72, 500, 6500), 0.03, 0.08), 0.01, 0.9)
        place(o, weight(0.3, 0.6), 0, 0.4)
        place(o, bloom(soul(L - 0.1, 0.1, 0.95), 0.05, 0.2, 0.15), 0.1, 0.7)
    elif cid == "wl_drag":   # black hands, chains, the fire closing over him; all his whispers leave at once
        place(o, demon(L, r, 0.3, (0.5, 0.4), 0.9) * swell(L, 0.35, 0.6), 0, 0.6)
        place(o, level(fit(take(CHAIN, 0.1, 0.1 + L * 0.6, 0.6, 120, 3200, 0.1, 0.3), L)) * swell(L, 0.2, 0.7), 0, 0.5)
        place(o, bloom(soul(L, 0.0, 0.6), 0.2, L * 0.5, 0.3), 0, 0.8)
        place(o, level(fit(take(SCREAMS, 1.5, 1.5 + L * 0.75, 0.75, 250, 5000, 0.2, 0.5), L)) * swell(L, 0.5, 0.6), 0, 0.7)
        o = bare(o, 1.4, 0.8)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("warlock", "warlock_cues.json", build, {"wl_slam", "wl_crush", "wl_claw", "wl_quake", "wl_gate", "wl_breath"}, {"wl_whisper", "wl_throw", "wl_swing", "wl_inhale", "wl_hurt", "wl_shut"}))
