#!/usr/bin/env python3
"""Sounds of the Eclipse Cantor: he sings. A dark choir in one iron helm, a whisper under it, a demon's throat an octave below; the last word is always wrong and the voice
slides off its note. His moon is hollow: a black portal breathing, stone when it breaks. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_cantor.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/cantor_cues.json
"""
import sys

import numpy as np
import synth_althea as mix
from beast_kit import N, armour, back, band, bare, bend, blade, bloom, dried, edge, fit, grain, haunt, level, main, place, rock, shape, strike, swell, take, throat, under, weight

CHOIR, WHISPER, SCREAMS, DEMONIC, GROAN, DEMON = 207809, 234044, 211872, 438989, 414136, 515856
QUAKE, ROCK, DEBRIS, FALL, STONE, BONE, GLASS = 222521, 524312, 703247, 109360, 347149, 574752, 802591
VORTEX, PORTAL, SWOOSH, CLANK, THUD = 567241, 657653, 475135, 616492, 640204


def chant(L, r, a=2.0, pitch=(0.8, 0.8), torn=0.35, dark=0.7):
    """His voice on a note: the choir bent into one throat, driven and dry, with a whisper of the words over it. pitch end below its start = he loses the note."""
    a = min(a, 4.1 - L * max(pitch) - 0.1)                                  # the recording is 4.2 s long
    c = fit(bend(take(CHOIR, a, a + L * max(pitch) + 0.1, 1.0, 90, 3200, 0.02, 0.05), *pitch), L)
    c = level(np.tanh(2.6 * level(c)) * grain(L, r, 6, 16, 0.35))
    w = level(fit(take(WHISPER, a % 2.4 + 0.5, a % 2.4 + 0.5 + L * 0.75 + 0.05, 0.75, 250, 5000, 0.02, 0.06), L))
    return c + 0.5 * w + torn * throat(DEMONIC, 0.4, L, r, (pitch[0] * 0.75, pitch[1] * 0.7), 0.6, 90, 2600, (14, 40)) + dark * level(under(L, r, 46, 0.85, 0.7))


def hollow(L, a=0.5, pitch=0.6, hi=2600):
    """The dead moon: a black portal breathing, no note in it."""
    return level(fit(take(PORTAL, a, a + L * pitch + 0.1, pitch, 45, hi, 0.03, 0.12), L)) + 0.6 * level(fit(take(VORTEX, 0.2, 0.2 + L * 0.5 + 0.1, 0.5, 50, hi, 0.03, 0.12), L))


def iron(size=1.0):
    o = np.zeros(N(0.35)); place(o, shape(take(CLANK, 0.1, 0.45, 0.45, 150, 3000), 0.012, 0.028 * size), 0, 0.9); place(o, shape(take(THUD, 0.0, 0.4, 0.7, 60, 2600), 0.02, 0.04 * size), 0, 0.9)
    return o


def shatter(L, r, size=1.0, pitch=0.6):
    """Black stone giving way: a deep crack, then pieces."""
    o = np.zeros(N(L)); place(o, shape(take(QUAKE, 0.1, 0.7, pitch, 70, 4500, 0.0005), 0.05 * size, 0.06 * size, 0.0006), 0, 1.0)
    for t, g, p in ((0.0, 0.9, 0.55), (0.035, 0.6, 0.7), (0.08, 0.45, 0.5)): place(o, shape(take(BONE, 0.05 + t, 0.4 + t, p, 160, 4500), 0.015, 0.03), t, g)
    place(o, fit(take(DEBRIS, 0.05, 0.05 + L, 0.9, 200, 5000, 0.01, 0.15), L), 0.02, 0.35 * size)
    return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "ec_verse":   # three held words, and the fourth slides off
        place(o, chant(0.34, r, 2.0, (0.86, 0.86)) * swell(0.34, 0.04, 0.06), 0, 1.0)
        place(o, chant(L - 0.24, r, 2.4, (0.95, 0.62), 0.8, 0.8) * swell(L - 0.24, 0.02, 0.12), 0.24, 1.1)
    elif cid == "ec_misread":   # the signs go to pieces: dry, small, not glass that rings
        place(o, shape(take(GLASS, 0.02, 0.4, 0.6, 400, 5000), 0.02, 0.05), 0, 0.7)
        place(o, shatter(L, r, 0.5, 0.95), 0, 0.8); o = dried(o, 0.14, 0.06)
    elif cid == "ec_throw":
        place(o, take(SWOOSH, 0.04, 0.6, 0.72, 60, 2600, 0.03, 0.15), 0, 1.0); place(o, hollow(L, 0.8, 0.8) * swell(L, 0.1, 0.18), 0, 0.4); place(o, haunt(L, 0.16, r, 0.85, 0.14, 0.7), 0, 0.8); o = bare(o, 4.0, 0.5)
    elif cid == "ec_moonblade":
        o = blade(L, r, 0.16, 0.85, 0.95, 0.95, 1.6, 0.95, 0.22, 0.9, 0.5 * fit(shatter(0.35, r, 0.6, 0.8), 0.35), 0.1)
    elif cid == "ec_moonblade_big":
        o = blade(L, r, 0.18, 0.72, 1.3, 0.85, 1.7, 1.0, 0.28, 1.0, 0.7 * fit(shatter(0.45, r, 0.9, 0.65), 0.45), 0.13); place(o, weight(L - 0.18, 1.3), 0.18, 0.35)
    elif cid == "ec_open":   # the sky opens over him: nothing strikes, it is only suddenly there
        place(o, hollow(L, 0.4, 0.55) * swell(L, 0.3, 0.25), 0, 0.9); place(o, chant(L, r, 1.0, (0.6, 0.66), 0.4, 0.9) * swell(L, 0.35, 0.25), 0, 0.8); o = bare(o, 1.6, 0.8)
    elif cid == "ec_crack":
        place(o, shatter(L, r, 0.9, 0.55), 0.01, 1.0); place(o, weight(L, 0.8), 0.01, 0.3); o = bare(dried(o, 0.18, 0.08), 2.4, 0.75)
    elif cid == "ec_descent":   # it leans on the air
        place(o, take(SWOOSH, 0.0, 0.5, 0.5, 45, 1800, 0.05, 0.05), 0, 1.0); place(o, level(under(L, r, 44, 0.7, 0.9)) * swell(L, L * 0.85, 0.03, 1.5), 0, 0.7); place(o, haunt(L, L - 0.03, r, 0.5, 0.05, 1.2), 0, 0.6); o = bare(o, 1.9, 0.75)
    elif cid == "ec_moonfall":   # the largest blow he has: the edge first, then the mass, then the stones
        place(o, rock(L - 0.1, r, 1.8), 0.1, 0.8); place(o, weight(L - 0.1, 2.0), 0.1, 1.0); place(o, shatter(L - 0.1, r, 1.4, 0.5), 0.1, 0.8); place(o, shape(take(FALL, 0.0, 0.6, 0.55, 50, 1800), 0.06, 0.09), 0.1, 0.6)
        o = bare(dried(o, 0.46, 0.14), 1.7, 0.8); place(o, haunt(L, 0.1, r, 0.55, 0.34, 1.0), 0, 0.6); o = strike(o, edge(0.3, 1.5, 0.72), 0.1, 1.3, 0.4)
    elif cid == "ec_rise":   # it comes up behind him, and the choir with it
        place(o, hollow(L, 0.2, 0.5) * swell(L, 0.55, 0.2, 1.2), 0, 1.0); place(o, chant(L, r, 0.1, (0.58, 0.7), 0.5, 1.0) * swell(L, 0.5, 0.2), 0, 0.9)
        place(o, level(fit(take(STONE, 0.3, 0.3 + L * 0.5, 0.5, 50, 1600, 0.1, 0.2), L)) * swell(L, 0.2, 0.4), 0, 0.4); o = bare(o, 1.6, 0.8)
    elif cid == "ec_snap":   # 40 ms in: a piece breaks out of the rim and is thrown
        place(o, shatter(L - 0.04, r, 0.8, 0.62), 0.04, 1.0); place(o, take(SWOOSH, 0.04, 0.5, 0.95, 100, 3000, 0.02, 0.12), 0.05, 0.9); place(o, weight(L - 0.04, 0.7), 0.04, 0.4); o = strike(bare(dried(o, 0.24, 0.08), 1.7, 0.8), edge(0.15, 0.5, 0.8), 0.04, 0.6, 0.2)
    elif cid == "ec_shard":
        place(o, shatter(L - 0.1, r, 1.1, 0.7), 0.1, 1.0); place(o, weight(L - 0.1, 1.2), 0.1, 0.8); place(o, armour(0.3, r, 1.0, 0.35), 0.1, 0.5); o = bare(dried(o, 0.3, 0.09), 1.8, 0.75)
        place(o, haunt(L, 0.1, r, 0.8, 0.18, 0.8), 0, 0.6); o = strike(o, edge(0.25, 1.1, 0.88), 0.1, 1.2, 0.4)
    elif cid == "ec_hush":   # the voice goes out of the world: everything is drawn backwards into nothing
        place(o, back(hollow(L, 0.3, 0.7)) * swell(L, 0.05, L * 0.85, 1.4), 0, 0.8); place(o, chant(L, r, 3.2, (0.7, 0.45), 0.2, 0.5) * swell(L, 0.03, L * 0.9, 1.6), 0, 0.8)
        place(o, level(fit(take(WHISPER, 1.6, 1.6 + L * 0.7, 0.7, 300, 5000, 0.02, 0.2), L)) * swell(L, 0.15, 0.4), 0, 0.6)
    elif cid == "ec_staff":   # iron on stone, once
        place(o, iron(1.4), 0.04, 1.0); place(o, weight(L - 0.04, 1.0), 0.04, 0.7); place(o, rock(L - 0.04, r, 0.6), 0.04, 0.4); o = strike(bare(dried(o, 0.14, 0.06), 1.8, 0.8), edge(0.15, 0.6, 0.72), 0.04, 0.9, 0.3)
    elif cid == "ec_pour":   # the darkness comes down 210 ms in and keeps coming
        place(o, take(SWOOSH, 0.0, 0.4, 0.55, 50, 2200, 0.03, 0.04), 0, 0.8); W = L - 0.21
        place(o, bloom(hollow(W, 0.1, 0.8, 4500), 0.02, 0.32, 0.16), 0.21, 1.1); place(o, throat(DEMON, 0.2, W, r, (0.55, 0.42), 0.9, 45, 2200, (14, 40)) * swell(W, 0.03, 0.4), 0.21, 0.8)
        place(o, level(fit(take(SCREAMS, 1.2, 1.2 + W * 0.6, 0.6, 220, 4500, 0.02, 0.2), W)) * swell(W, 0.05, 0.4), 0.21, 0.6); place(o, chant(W, r, 1.0, (0.62, 0.4), 0.6, 0.8) * swell(W, 0.03, 0.45), 0.21, 0.6); place(o, weight(W, 1.9), 0.21, 1.0); place(o, rock(W, r, 1.0), 0.21, 0.4)
        o = strike(bare(o, 1.7, 0.8), edge(0.3, 1.3, 0.74), 0.21, 1.1, 0.4)
    elif cid == "ec_hurt":
        place(o, throat(GROAN, 2.7, L, r, (0.85, 0.6), 0.6, 80, 2600, (18, 46), 2.4) * swell(L, 0.01, L * 0.7), 0, 1.0); place(o, armour(0.25, r, 0.8, 0.35), 0, 0.5)
    elif cid == "ec_brace":   # he is driven back, growls through his teeth, and the staff goes into the stones: he does not fall
        place(o, throat(DEMON, 0.3, 0.5, r, (0.7, 0.55), 0.8, 60, 2200, (16, 44)) * swell(0.5, 0.02, 0.25), 0.02, 0.9); place(o, throat(GROAN, 3.2, 0.5, r, (0.8, 0.55), 0.5, 90, 2600) * swell(0.5, 0.02, 0.3), 0.02, 0.8)
        place(o, iron(1.3), 0.44, 1.0); place(o, weight(L - 0.44, 1.0), 0.44, 0.7); place(o, rock(L - 0.44, r, 0.7), 0.44, 0.4); place(o, chant(L - 0.5, r, 2.6, (0.5, 0.45), 0.4, 0.6) * swell(L - 0.5, 0.1, 0.25), 0.5, 0.35)
    elif cid == "ec_rekindle":
        place(o, chant(L, r, 2.2, (0.6, 0.9), 0.6, 0.9) * swell(L, 0.3, 0.3), 0, 0.9); place(o, bloom(hollow(L - 0.06, 0.2, 0.75), 0.05, 0.3, 0.18), 0.06, 0.7); place(o, iron(1.1), 0.7, 0.8); place(o, weight(0.3, 0.8), 0.7, 0.5); o = bare(o, 1.8, 0.7)
    elif cid == "ec_lastverse":   # the verse once more, slowly; the voice breaks where hers should have come in, and there is nothing
        place(o, throat(GROAN, 3.4, 0.4, r, (0.85, 0.6), 0.6, 80, 2600) * swell(0.4, 0.01, 0.3), 0, 0.8); place(o, iron(1.2), 0.46, 0.9); place(o, weight(0.4, 1.0), 0.46, 0.6)
        place(o, chant(0.62, r, 2.0, (0.72, 0.7), 0.25, 0.6) * swell(0.62, 0.08, 0.1), 0.6, 1.0); place(o, throat(GROAN, 2.7, 0.3, r, (0.6, 0.42), 0.6, 80, 2400) * swell(0.3, 0.03, 0.22), 1.16, 0.5)
    elif cid == "ec_devour":   # drawn in, louder and lower, and cut off as it shuts
        E = L - 0.16; e = swell(E, E * 0.92, 0.02, 1.3) * 0.85 + 0.15 * swell(E, 0.1, 0.02)
        place(o, back(hollow(E, 0.1, 0.6)) * e, 0, 1.0); place(o, chant(E, r, 0.6, (0.75, 0.38), 0.6, 1.0) * e, 0, 0.8); place(o, level(fit(take(SCREAMS, 1.5, 1.5 + E * 0.7, 0.7, 250, 4500, 0.2, 0.1), E)) * e, 0, 0.6)
        o = bare(o, 1.5, 0.8); place(o, dried(iron(1.0), 0.06, 0.05), E, 0.5); place(o, weight(0.16, 1.4), E, 0.9)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("cantor", "cantor_cues.json", build, {"ec_moonblade", "ec_moonblade_big", "ec_moonfall", "ec_shard", "ec_pour", "ec_staff"}, {"ec_throw", "ec_descent", "ec_hurt", "ec_hush"}))
