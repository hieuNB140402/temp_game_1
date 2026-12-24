#!/usr/bin/env python3
"""Sounds of the Lantern Warlock: he never raises his voice. He whispers, and what he whispers to answers. The soul fire hisses and speaks, the imps cackle and shriek,
the demon behind the gate is the largest throat among the normal enemies. The lantern is iron and glass. Recordings and tools: beast_kit.py.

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
    elif cid == "wl_slam":   # the lantern's foot into the stones
        place(o, iron(1.4), 0, 1.0)
        place(o, weight(L, 1.2), 0, 0.8)
        place(o, rock(L, r, 0.9), 0, 0.6)
        o = strike(bare(dried(o, 0.14, 0.08), 1.8, 0.8), edge(0.2, 0.7, 0.8), 0, 0.7, 0.2)
    elif cid == "wl_soulfire":   # it spills out and runs over the floor to him
        place(o, bloom(soul(L), 0.05, L * 0.45, 0.14), 0, 1.0)
        place(o, haunt(L, 0.12, r, 0.8, 0.3, 1.0), 0, 0.6)
    elif cid == "wl_rise":   # the hand comes up through the seal: stone, sinew, a growl from below
        place(o, rock(L, r, 1.0), 0, 0.6)
        place(o, level(fit(take(FALL, 0.0, 0.7, 0.55, 50, 1800, 0.05, 0.2), L)), 0, 0.5)
        place(o, demon(L, r, 0.5, (0.5, 0.62), 0.8) * swell(L, 0.2, 0.15), 0, 0.8)
        place(o, shape(take(BONE, 0.05, 0.5, 0.6, 150, 3500), 0.1, 0.08), 0.08, 0.5)
        o = bare(o, 1.6, 0.8)
    elif cid == "wl_crush":   # it closes; the grip bites 120 ms in
        place(o, armour(L - 0.12, r, 1.5, 0.4), 0.12, 0.8)
        for t, g, p in ((0.0, 1.0, 0.62), (0.05, 0.7, 0.75), (0.11, 0.5, 0.55)):
            place(o, shape(take(BONE, 0.05 + t, 0.4 + t, p, 150, 4000), 0.02, 0.035), 0.12 + t, g)
        place(o, weight(L - 0.12, 1.5), 0.12, 0.8)
        o = bare(dried(o, 0.4, 0.1), 2.0, 0.65)
        place(o, haunt(L, 0.12, r, 0.7, 0.26, 1.1), 0, 0.8)
        o = strike(o, edge(0.25, 1.2, 0.85), 0.12, 1.2, 0.35)
    elif cid == "wl_throw":   # the lantern swung, two gouts of fire thrown out of it
        place(o, take(475135, 0.04, 0.6, 0.95, 100, 3000, 0.02, 0.15), 0, 0.8)
        place(o, bloom(soul(L - 0.08, 0.2, 1.0), 0.02, 0.08, 0.1), 0.08, 0.9)
        place(o, fit(take(LANTERN, 0.2, 0.6, 1.0, 400, 3500, 0.02, 0.15), L), 0, 0.4)
    elif cid == "wl_imp":   # the small one, quick and spiteful
        place(o, imp(L, r) * swell(L, 0.03, 0.15), 0)
    elif cid == "wl_imp_big":   # the larger one, waiting, then leaping
        place(o, (imp(L, r, (0.7, 0.62), 0.4) + 0.5 * throat(442817, 0.1, L, r, (0.6, 0.7), 0.7, 120, 2600)) * swell(L, 0.06, 0.15), 0)
    elif cid == "wl_claw":   # talons: three edges almost as one, 150 ms in
        o = blade(L, r, 0.15, 1.2, 0.8, 1.15, 1.5, 0.85, 0.18, 0.8, 0.8 * fit(shape(take(RIP, 0.0, 0.35, 0.8, 200, 4500), 0.03, 0.05), 0.3), 0.09)
        for t in (0.0, 0.03):
            place(o, edge(0.15, 0.4, 1.3), 0.09 + t, 0.45)
    elif cid == "wl_gate":   # the world torn open behind him, two horns of stone driven up through the floor
        place(o, back(level(fit(take(567241, 0.2, 0.7, 0.6, 50, 3000), 0.18))) * swell(0.18, 0.16, 0.01, 2.0), 0, 0.6)
        place(o, rock(L - 0.18, r, 1.6), 0.18, 0.8)
        place(o, shape(take(RIP, 0.0, 0.8, 0.42, 80, 3500), 0.2, 0.15), 0.18, 0.7)
        place(o, weight(L - 0.18, 1.8), 0.18, 0.7)
        place(o, bloom(soul(L - 0.2, 0.0, 0.6), 0.1, 0.35, 0.2), 0.2, 0.7)
        o = bare(o, 1.7, 0.75)
        place(o, haunt(L, 0.18, r, 0.6, 0.45, 1.4), 0, 0.7)
    elif cid == "wl_roar":   # the horned one puts its head through
        place(o, demon(L, r) * swell(L, 0.05, 0.35), 0)
    elif cid == "wl_swing":
        place(o, take(475135, 0.04, 0.6, 0.6, 50, 1800, 0.03, 0.12), 0, 1.0)
        place(o, level(under(L, r, 50, 0.8, 0.8)) * swell(L, 0.12, 0.06), 0, 0.4)
        o = bare(o, 2.0, 0.7)
    elif cid == "wl_quake":   # the open hand on the stones, 100 ms in
        place(o, rock(L - 0.1, r, 1.7), 0.1, 0.9)
        place(o, weight(L - 0.1, 1.8), 0.1, 0.9)
        place(o, armour(0.5, r, 1.4, 0.4), 0.1, 0.6)
        place(o, shape(take(FALL, 0.0, 0.5, 0.62, 60, 1800), 0.05, 0.07), 0.1, 0.6)
        o = bare(dried(o, 0.4, 0.13), 1.6, 0.8)
        place(o, haunt(L, 0.1, r, 0.6, 0.3, 0.9), 0, 0.6)
        o = strike(o, edge(0.3, 1.4, 0.8), 0.1, 1.2, 0.35)
    elif cid == "wl_inhale":   # the fire drawn down into the throat
        place(o, back(soul(L, 0.1, 0.8)) * swell(L, L * 0.9, 0.03, 1.8), 0, 1.0)
        place(o, demon(L, r, 0.8, (0.45, 0.7), 0.9) * swell(L, L * 0.85, 0.05, 1.3), 0, 0.6)
    elif cid == "wl_breath":   # the breath: it opens in a moment and burns on
        place(o, bloom(level(fit(take(FIRE, 0.1, 0.1 + L * 0.62, 0.62, 60, 5500, 0.02, 0.2), L)), 0.04, L * 0.5, 0.18), 0, 1.0)
        place(o, bloom(soul(L, 0.0, 0.7), 0.05, L * 0.55, 0.18), 0, 0.9)
        place(o, demon(L, r, 0.2, (0.6, 0.48), 0.8) * swell(L, 0.05, 0.4), 0, 0.7)
        place(o, weight(0.5, 1.4), 0.22, 0.6)
        o = strike(bare(o, 1.6, 0.8), edge(0.25, 0.9, 0.8), 0.24, 0.6, 0.15)
    elif cid == "wl_shut":   # the gate falls to
        place(o, back(soul(0.2, 0.1, 0.9)) * swell(0.2, 0.18, 0.01, 1.6), 0, 0.7)
        place(o, rock(L - 0.18, r, 1.1), 0.18, 0.8)
        place(o, weight(L - 0.18, 1.2), 0.18, 0.7)
        o = bare(dried(o, 0.36, 0.1), 1.8, 0.75)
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
