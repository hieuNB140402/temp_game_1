#!/usr/bin/env python3
"""Sounds of the Black Tide Caller (enemy_eclipse_cantor): real water, dark and heavy. It is drawn in, it leans on you, it slaps down hard and roars out; his own voice is a dark choir
in one iron helm that calls over it. Recordings and tools: beast_kit.py (the water: art_src/enemy_cantor/sound, listed in its README.md).

  python3 tools/audio/synth_cantor.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/cantor_cues.json
"""
import sys

import numpy as np
import synth_althea as mix
from beast_kit import N, SR, armour, back, band, bare, bend, bloom, dried, edge, fit, grain, level, main, noise, place, rock, shape, strike, swell, take, throat, under, weight

CHOIR, WHISPER, DEMONIC, GROAN, DEMON = 207809, 234044, 438989, 414136, 515856
VORTEX, PORTAL, SWOOSH, CLANK, THUD, SCREAMS = 567241, 657653, 475135, 616492, 640204, 211872
SPLASH, SLOSH, HANDS, DIVE, DRAIN, RUMBLE, FALLS, SURF, DROPS = 442773, 676380, 637974, 529794, 422655, 885125, 379905, 680525, 607071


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


def roar(L, r, a=2.0, pitch=0.8, lo=70, hi=2600):
    """A mass of moving water: the great falls, slowed, heaving."""
    return level(fit(take(FALLS, a, a + L * pitch + 0.1, pitch, lo, hi, 0.02, 0.05), L) * grain(L, r, 3, 9, 0.45))


def near(L, peak, power=1.8):
    """0 to 1 up to second `peak`, held, gone at the end: something that comes at you."""
    t = np.arange(N(L)) / SR; return np.minimum((t / peak) ** power, 1) * np.clip((L - t) / max(0.03, L - peak), 0, 1) ** 0.8


def roll(L, r, peak, size=1.0, a=2.0):
    """A wave on its way: first only its weight on the stones, then the body of it, at the last the hiss of the lip over your head."""
    o = 1.0 * roar(L, r, a, 0.62 / size ** 0.3, 60, 900) * near(L, peak, 1.1) + 0.9 * roar(L, r, a + 6, 0.85, 250, 3200) * near(L, peak, 2.2) + 0.55 * level(fit(take(SURF, 0.0, 0.2 + L * 0.9, 0.9, 1500, 7500, 0.02, 0.1), L) + 0.05 * band(noise(L, r), 2000, 7000)) * near(L, peak, 4.0)
    return o + 0.5 * size * level(fit(take(RUMBLE, 0.7, 0.7 + L * 0.7, 0.7, 45, 700, 0.05, 0.1), L)) * near(L, peak, 1.4)


def smash(L, r, size=1.0, pitch=0.85):
    """It comes down: one flat hard slap, the mass at once behind it, then it tears into foam and runs off. No bubble: nothing in it falls in pitch."""
    o = np.zeros(N(L)); place(o, shape(take(DIVE, 0.0, 0.5, pitch, 250, 7000, 0.0005), 0.03 * size, 0.05), 0, 1.2); place(o, shape(take(SLOSH, 0.08, 0.6, pitch, 200, 6000, 0.0005), 0.03, 0.05 * size), 0, 1.1)
    place(o, weight(L, 1.1 * size), 0, 0.9)
    body = bloom(roar(L, r, 11.0, pitch * 0.9, 90, 4200), 0.012, 0.10 * size, 0.13 * size); place(o, body, 0.004, 1.3)
    foam = bloom(fit(take(SPLASH, 0.0, min(2.1, L * pitch + 0.1), pitch, 500, 7500, 0.002, 0.2), L), 0.01, 0.12 * size, 0.18 * size); place(o, foam, 0.02, 0.8)
    place(o, level(fit(take(HANDS, 0.45, 0.45 + min(L, 1.2), 1.0, 900, 7500, 0.05, 0.4), L)) * swell(L, 0.12, L * 0.8), 0.05, 0.22)
    return o


def suck(L, r, a=8.4, pitch=0.7):
    """Water drawn away over stone: a drain, a splash run backwards, and no bottom under it."""
    d = level(fit(take(DRAIN, a, a + L * pitch + 0.05, pitch, 120, 4000, 0.04, 0.05), L)); b = level(fit(back(take(SURF, 0.0, L * 0.8, 0.8, 200, 5000, 0.001, 0.1)), L)); return 0.8 * d * grain(L, r, 8, 22, 0.4) + 0.9 * b


def drip(L, pitch=0.8, size=1.0):
    o = np.zeros(N(L)); place(o, shape(take(DROPS, 2.35, 2.9, pitch, 200, 5000, 0.001), 0.03, 0.07 * size), 0, 1.0); return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "bt_lift":   # the swell takes him back, he breathes in
        place(o, suck(L, r, 8.6, 0.8) * swell(L, L * 0.8, 0.05, 1.3), 0, 0.8); place(o, chant(L, r, 2.0, (0.62, 0.7), 0.4, 0.8) * swell(L, L * 0.7, 0.08), 0, 0.6)
    elif cid in ("bt_heave", "bt_heave_big"):   # the staff goes into the pool 70 ms in, and the wave stands up and comes
        z = 1.35 if cid.endswith("big") else 1.0; place(o, take(SWOOSH, 0.04, 0.5, 0.75, 60, 2600, 0.03, 0.1), 0, 0.7); place(o, smash(0.4, r, 0.6 * z, 0.95), 0.07, 0.75); place(o, roll(L - 0.1, r, L - 0.2, z, 1.0 + 4 * z), 0.1, 1.0)
        if z > 1: place(o, throat(DEMON, 0.3, 0.45, r, (0.6, 0.75), 0.8, 60, 2200) * swell(0.45, 0.06, 0.2), 0.03, 0.6)
        o = bare(o, 1.5, 0.8)
    elif cid in ("bt_break", "bt_break_big"):   # 20 ms in: it falls on the hero, or on the stones where he was
        z = 1.35 if cid.endswith("big") else 1.0; place(o, smash(L - 0.02, r, z, 0.95 - 0.12 * (z > 1)), 0.02, 1.0); place(o, rock(L - 0.02, r, 0.5 * z), 0.02, 0.35); o = strike(bare(o, 1.7, 0.8), edge(0.2, 0.5 * z, 0.7), 0.02, 0.45, 0.2)
    elif cid == "bt_spill":   # a thin sheet runs over the stones to the hero's feet
        place(o, level(fit(take(HANDS, 6.0, 6.0 + L * 0.9, 0.9, 300, 6000, 0.05, 0.2), L)) * swell(L, L * 0.55, 0.2), 0, 0.8); place(o, roar(L, r, 16, 0.9, 200, 3000) * swell(L, L * 0.6, 0.2), 0, 0.7)
    elif cid == "bt_ebb":   # it is drawn from under him and up into the dead moon; the voice counts it out
        place(o, suck(L, r) * swell(L, L * 0.75, 0.08, 1.2), 0, 1.0); place(o, chant(L, r, 0.4, (0.55, 0.72), 0.5, 1.0) * swell(L, L * 0.7, 0.1), 0, 0.6); place(o, hollow(L, 0.3, 0.7) * swell(L, L * 0.8, 0.05), 0, 0.5); o = bare(o, 1.6, 0.8)
    elif cid == "bt_behind":   # the sea, behind the hero
        place(o, roll(L, r, L - 0.06, 1.6, 6.0), 0, 1.1); place(o, level(under(L, r, 42, 0.95, 0.6)) * near(L, L - 0.05, 1.6), 0, 0.5); o = bare(o, 1.4, 0.85)
    elif cid == "bt_crash":   # 30 ms in, over his head
        place(o, smash(L - 0.03, r, 1.75, 0.76), 0.03, 1.1); place(o, rock(L - 0.03, r, 0.9), 0.03, 0.45); place(o, weight(L - 0.03, 1.9), 0.03, 0.6); o = strike(bare(o, 1.7, 0.85), edge(0.25, 0.8, 0.66), 0.03, 0.6, 0.25)
    elif cid == "bt_moonrise":   # he calls, the pool gives him up, and the drowned moon comes out of the sea with the water running off it
        place(o, chant(L, r, 0.1, (0.6, 0.74), 0.5, 1.0) * swell(L, 0.35, 0.35), 0, 0.9); place(o, smash(0.6, r, 0.7, 0.8), 0.06, 0.45); place(o, roar(L, r, 18, 0.8, 120, 3600) * swell(L, L * 0.55, 0.35), 0, 0.9); place(o, hollow(L, 0.2, 0.5) * swell(L, 0.6, 0.3), 0, 0.6); o = bare(o, 1.6, 0.8)
    elif cid == "bt_still":   # the sea goes flat: everything runs backwards into nothing, and he listens
        place(o, back(roar(L, r, 3, 0.7, 80, 2600)) * swell(L, 0.03, L * 0.85, 1.8), 0, 0.9); place(o, chant(L, r, 3.2, (0.7, 0.5), 0.2, 0.5) * swell(L, 0.03, L * 0.85, 1.6), 0, 0.6); place(o, level(fit(take(WHISPER, 1.6, 1.6 + L * 0.7, 0.7, 300, 5000, 0.02, 0.2), L)) * swell(L, 0.2, 0.4), 0, 0.4)
    elif cid == "bt_drop":
        place(o, drip(L, 0.72, 1.6), 0, 1.0)
    elif cid == "bt_wall":   # all of it gets up
        place(o, roll(L, r, L - 0.05, 2.0, 8.0), 0, 1.1); place(o, throat(DEMON, 0.2, L, r, (0.45, 0.62), 0.9, 45, 2200, (12, 34)) * near(L, L - 0.08, 1.3), 0, 0.7); place(o, chant(L, r, 1.0, (0.6, 0.9), 0.6, 1.0) * near(L, L - 0.08, 1.3), 0, 0.5); place(o, level(fit(take(SCREAMS, 1.2, 1.2 + L * 0.6, 0.6, 220, 4500, 0.05, 0.05), L)) * near(L, L - 0.05, 2.0), 0, 0.35); o = bare(o, 1.4, 0.85)
    elif cid == "bt_wallfall":   # the largest blow he has, 40 ms in: the slap, the whole sea behind it, and it goes on
        place(o, smash(L - 0.04, r, 2.3, 0.68), 0.04, 1.2); place(o, weight(L - 0.04, 2.4), 0.04, 0.8); place(o, rock(L - 0.04, r, 1.5), 0.04, 0.6); place(o, smash(L - 0.16, r, 1.4, 0.6), 0.16, 0.6); place(o, bloom(roar(L - 0.04, r, 5, 0.6, 50, 1800), 0.02, 0.45, 0.3), 0.04, 0.7); o = strike(bare(o, 1.6, 0.9), edge(0.3, 1.1, 0.62), 0.04, 0.8, 0.3)
    elif cid == "bt_hurt":
        place(o, throat(GROAN, 2.7, L, r, (0.85, 0.6), 0.6, 80, 2600, (18, 46), 2.4) * swell(L, 0.01, L * 0.7), 0, 0.9); place(o, smash(L, r, 0.5, 1.05), 0, 0.45); place(o, armour(0.25, r, 0.8, 0.35), 0, 0.4)
    elif cid == "bt_fall":   # the tide lets go: he drops at 290 ms, rams the staff down at 490 and does not fall
        place(o, throat(GROAN, 3.2, 0.5, r, (0.85, 0.55), 0.6, 80, 2600) * swell(0.5, 0.02, 0.3), 0.0, 0.8); place(o, smash(L - 0.27, r, 0.95, 0.85), 0.27, 0.9); place(o, iron(1.3), 0.45, 1.0); place(o, weight(L - 0.45, 0.9), 0.45, 0.6); place(o, throat(DEMON, 0.3, 0.4, r, (0.6, 0.5), 0.8, 60, 2200, (16, 44)) * swell(0.4, 0.03, 0.25), 0.5, 0.5)
    elif cid == "bt_return":   # it climbs him in two ribbons and lifts him
        place(o, suck(0.55, r, 8.4, 0.85) * swell(0.55, 0.4, 0.1), 0, 0.8); place(o, roar(L, r, 9, 0.95, 200, 4200) * swell(L, 0.35, 0.45), 0.05, 0.9); place(o, chant(L, r, 2.2, (0.58, 0.86), 0.6, 0.9) * swell(L, 0.4, 0.35), 0, 0.7); o = bare(o, 1.6, 0.75)
    elif cid == "bt_taken":   # the water runs up him into the moon, voices in it, louder and lower, and it shuts: 1.42 s in
        E = L - 0.12; e = swell(E, E * 0.9, 0.02, 1.2) * 0.85 + 0.15 * swell(E, 0.1, 0.02)
        place(o, (suck(E, r, 8.0, 0.6) + 0.9 * back(roar(E, r, 12, 0.7, 80, 3400))) * e, 0, 0.9); place(o, chant(E, r, 0.6, (0.75, 0.4), 0.6, 1.0) * e, 0, 0.8); place(o, level(fit(take(SCREAMS, 1.5, 1.5 + E * 0.7, 0.7, 250, 4500, 0.2, 0.1), E)) * e, 0, 0.45); o = bare(o, 1.5, 0.8); place(o, weight(0.12, 1.2), E, 0.8)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("cantor", "cantor_cues.json", build, {"bt_break", "bt_break_big", "bt_crash", "bt_wallfall"}, {"bt_lift", "bt_spill", "bt_drop", "bt_hurt", "bt_still"}))
