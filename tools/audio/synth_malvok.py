#!/usr/bin/env python3
"""Sounds of Malvok, the elite: a great beast in rusted iron. A lion's and a bear's chest, an octave down, breathing like a bull before he charges. His cleaver is
heavy, notched, eaten by rust: it drags, it grinds. Since Task 20.182 nothing of it is a bright edge: thick blunt iron goes into meat and bone, chains and a bunch of old keys knock dully behind it,
molten iron hisses for a moment, stone breaks; the voice is fuller. Little over 3 kHz, no ringing. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_malvok.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/malvok_cues.json
"""
import sys

import numpy as np
import synth_althea as mix
from beast_kit import N, armour, back, bare, blade, bloom, cross, dried, edge, fit, grain, haunt, level, main, place, rock, shape, strike, swell, take, throat, torn, under, weight

LION, BEAST, GROWL, BEAR, SNARL, HUFF, GROAN = 469123, 170454, 368255, 479825, 342204, 867549, 435149
IRON, DRAG, GRANITE, RIP, WET, BONE = 589621, 871033, 347149, 522168, 521958, 574752
FALL, DEBRIS = 109360, 703247
THUD, SLAM, DOOR, KEYS, CHAINDROP, LINKS, HISS, GUT, CARCASS = 640204, 591380, 814881, 191511, 167917, 536737, 395864, 530919, 234236


def tone(x, k=1.7): return np.tanh(k * x) * 0.6


def links(L, r, n=5, over=0.16, pitch=0.62, size=1.0):
    """Chain and keys: a handful of dull knocks of heavy links, each its own, close on one another and dying away."""
    o = np.zeros(N(L))
    for i in range(n):
        t = over * (i / max(1, n - 1)) ** 1.3 + float(r.uniform(0, 0.012)); p = pitch * float(r.uniform(0.85, 1.2)); rec, a = ((CHAINDROP, 0.53), (KEYS, 34.31), (LINKS, 0.17), (DRAG, 0.55), (KEYS, 40.75), (CHAINDROP, 0.19), (LINKS, 0.47), (KEYS, 7.85), (KEYS, 0.67))[i % 9]
        if t < L - 0.06: place(o, shape(take(rec, a, a + 0.4, p, 190, 2700, 0.003), 0.022 * size, 0.032 * size, 0.003), t, 0.95 - 0.1 * i)
    return o


def hiss(L):
    """Red iron in something wet."""
    x = level(fit(take(HISS, 27.4, 27.4 + L * 0.7 + 0.05, 0.7, 500, 3000, 0.02, 0.1), L)); return x * np.exp(-np.arange(N(L)) / 44100 / 0.14)


def chop(L, r, size=1.0, wet=0.8):
    """The blunt blade in him: a thud, meat, bone, the plate behind it."""
    o = np.zeros(N(L)); place(o, shape(take(THUD, 0.17, 0.9, 0.62, 55, 1000, 0.003), 0.08 * size, 0.08 * size, 0.003), 0, 1.15 * size); place(o, shape(take(CARCASS, 20.95, 21.5, 0.62, 170, 2600, 0.004), 0.08 * size, 0.06, 0.004), 0.002, wet)
    place(o, shape(take(BONE, 0.33, 0.8, 0.55, 140, 2500, 0.004), 0.03, 0.05, 0.004), 0.006, 0.6); place(o, shape(take(SLAM, 1.455, 2.155, 0.55, 110, 2300, 0.004), 0.045, 0.06 * size, 0.004), 0.004, 0.75); place(o, weight(min(L, 0.6), 1.3 * size), 0, 0.55); return o


def rush(at, pitch=0.62):
    x = level(fit(take(475135, 0.0, at + 0.05, pitch, 90, 1800, 0.02, 0.01), at + 0.01)); return x * swell(at + 0.01, at * 0.92, 0.02, 1.7)


def tear(L, r, tears=(0.0, 0.05, 0.095)):
    o = np.zeros(N(L))
    for i, t in enumerate(tears): place(o, shape(take(RIP if i % 2 == 0 else GUT, 0.02 + 0.05 * i, 0.3 + 0.05 * i, 0.68 - 0.03 * i, 200, 3000, 0.003), 0.055, 0.05, 0.003), t, 0.85)
    return o


def chest(L, r, a=0.1, pitch=(0.72, 0.56), rough=0.6, dark=0.8):
    """The big voice: lion and bear, the same lion an octave under itself, and the demon that wears him."""
    p, q = pitch[0] * 0.84, pitch[1] * 0.84
    v = throat(LION, a, L, r, (p, q), rough, 50, 2400, (14, 38)) + 0.8 * throat(LION, a, L, r, (p * 0.5, q * 0.5), rough, 45, 1300, (10, 26), 3.4) + 0.7 * throat(BEAR, a, L, r, (p, q), rough, 60, 2600, (16, 44))
    return torn(v, L, r) + 0.6 * dark * level(under(L, r, 40, 0.75, 0.6))


def snarl(L, r, a=0.1, pitch=(0.75, 0.66), dark=0.6):
    """Shorter, through the teeth, with the same thing behind it."""
    p, q = pitch[0] * 0.84, pitch[1] * 0.84
    v = throat(SNARL, a, L, r, (p, q), 0.8, 70, 2800, (20, 52)) + 0.8 * throat(BEAST, a, L, r, (p * 0.6, q * 0.6), 0.7, 50, 1800, (14, 40), 3.2)
    return torn(v, L, r, 1.0, 0.35, 0.8, 0.2, 0.55) + 0.8 * dark * level(under(L, r, 44, 0.85, 0.5))


def bellow(L, r, a=0.1, pitch=(0.75, 0.5)):
    """Pain: the groan, as large and as wrong as the rest of him."""
    v = throat(GROAN, a, L, r, pitch, 0.6, 50, 2400, (12, 34)) + 0.8 * throat(GROAN, a, L, r, (pitch[0] * 0.55, pitch[1] * 0.55), 0.6, 45, 1300, (10, 26), 3.2)
    return torn(v, L, r, 0.6, 0.3, 1.0, 0.3, 0.45)


def rust(L, a=0.1, pitch=0.6):
    """The notched blade dragged over stone."""
    return level(fit(take(DRAG, a, a + L * pitch + 0.05, pitch * 0.85, 150, 2300, 0.04, 0.1), L)) + 0.8 * level(fit(take(GRANITE, a, a + L * 0.7 + 0.05, 0.66, 160, 2300, 0.04, 0.1), L))


def slab(size=1.0):
    """The iron behind the edge: a thick dull plate."""
    o = np.zeros(N(0.5))
    place(o, shape(take(IRON, 0.05, 0.5, 0.52, 80, 2200), 0.03, 0.045 * size), 0, 1.0)
    place(o, shape(take(WET, 0.0, 0.4, 0.7, 120, 2800), 0.02, 0.04), 0, 0.4)
    return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "cleave_heft":   # he lowers himself and comes on, the cleaver dragging behind
        place(o, chest(0.6, r, 0.3, (0.55, 0.6)) * swell(0.6, 0.1, 0.25), 0, 1.0)
        place(o, rust(L) * grain(L, r, 6, 16, 0.6) * swell(L, 0.25, 0.3), 0, 0.5)
    elif cid == "malvok_growl":   # the shorter opening of the quick moves
        place(o, snarl(L, r, 0.3, (0.6, 0.68)) * swell(L, 0.06, 0.2), 0)
    elif cid == "cleave_wind":   # hauled up over his head, a grunt with it
        place(o, chest(L, r, 0.8, (0.6, 0.78), 0.7) * swell(L, L * 0.65, 0.08, 1.4), 0, 0.8)
        place(o, take(475135, 0.04, 0.6, 0.6, 50, 1600, 0.06, 0.15), 0.05, 0.7)
        o = bare(o, 1.6, 0.8)
    elif cid == "cleave_slam":   # everything he has, 200 ms in: a gulp of air, the plate through him and on into the floor; stone, then the keys that jump out of it, and iron that hisses
        place(o, rush(0.2, 0.55), 0, 0.7); b = np.zeros(N(L - 0.2)); place(b, chop(L - 0.2, r, 1.35), 0, 1.0); place(b, rock(L - 0.2, r, 1.7), 0.012, 0.8); place(b, shape(take(DOOR, 1.44, 2.39, 0.6, 60, 1700, 0.004), 0.1, 0.1, 0.004), 0.01, 0.6)
        place(b, links(L - 0.3, r, 6, 0.2, 0.62), 0.09, 0.55); place(b, hiss(0.5), 0.06, 0.3); place(b, level(fit(take(DEBRIS, 0.4, 0.9, 0.9, 240, 2800, 0.02, 0.2), 0.5)) * swell(0.5, 0.05, 0.4), 0.16, 0.35); place(o, tone(dried(b, 0.6, 0.14), 1.9), 0.2, 1.5)
    elif cid == "cleave_wrench":   # torn out of the stones
        place(o, rust(L, 0.4, 0.75) * swell(L, 0.03, 0.2), 0, 1.0)
        place(o, take(DEBRIS, 0.1, 0.5, 0.9, 200, 3000, 0.02, 0.2), 0.06, 0.5)
        place(o, snarl(L, r, 0.6, (0.7, 0.6), 0.3) * swell(L, 0.05, 0.2), 0, 0.5)
    elif cid == "claw_snarl":
        place(o, snarl(L, r, 0.9, (0.78, 0.95)) * swell(L, L * 0.6, 0.07, 1.3), 0)
    elif cid == "claw_rake":   # four hot talons and the weight of the arm, 180 ms in: hide torn in long strokes
        place(o, rush(0.18, 0.72), 0, 0.6); b = np.zeros(N(L - 0.18)); place(b, tear(L - 0.18, r), 0, 1.0); place(b, chop(L - 0.18, r, 0.75, 0.9), 0, 0.6); place(b, hiss(0.35), 0.05, 0.25); place(o, tone(dried(b, 0.3, 0.1), 2.0), 0.18, 1.45)
    elif cid == "ripper_scrape":   # the notches over the stones
        place(o, rust(L, 0.2, 0.7) * swell(L, L * 0.7, 0.05, 1.3), 0, 1.0)
    elif cid == "ripper_rip":   # torn up out of the floor through him, 200 ms in; a chain comes with it and snaps (0.31 s)
        place(o, rust(0.2, 0.3, 0.7) * swell(0.2, 0.17, 0.02, 1.5), 0, 0.5); b = np.zeros(N(L - 0.2)); place(b, chop(L - 0.2, r, 1.0), 0, 0.9); place(b, tear(L - 0.2, r, (0.0, 0.06)), 0, 0.7); place(b, links(L - 0.22, r, 5, 0.09, 0.7), 0.015, 0.6)
        place(b, shape(take(SLAM, 1.455, 1.955, 0.8, 200, 2600, 0.003), 0.02, 0.04, 0.003), 0.11, 0.6); place(b, links(L - 0.36, r, 6, 0.22, 0.75, 0.8), 0.14, 0.5); place(o, tone(dried(b, 0.42, 0.12), 1.9), 0.2, 1.45)
    elif cid == "dash_crouch":   # low, the point drawn back; breath
        place(o, throat(HUFF, 0.1, L, r, (0.72, 0.8), 0.5, 70, 2800, (12, 30)) * swell(L, 0.15, 0.15), 0, 0.9)
        place(o, snarl(L, r, 0.2, (0.55, 0.72)) * swell(L, L * 0.8, 0.06, 1.4), 0, 0.8)
    elif cid == "dash_feint":   # one foot stamped: it is not coming yet
        place(o, rock(L, r, 0.9), 0, 0.7)
        place(o, weight(L, 1.0), 0, 0.7)
        place(o, snarl(L, r, 1.2, (0.9, 0.7), 0.3) * swell(L, 0.01, 0.2), 0, 0.6)
        o = bare(dried(o, 0.12, 0.07), 1.8, 0.75)
    elif cid == "dash_thrust":   # the whole weight behind the point, 200 ms in; it holds for a beat, the great key turns (0.34 to 0.42 s) and the lock falls
        place(o, rush(0.2, 0.7), 0, 0.85); b = np.zeros(N(L - 0.2)); place(b, chop(L - 0.2, r, 1.1), 0, 1.0); place(b, rust(0.1, 0.55, 0.7) * swell(0.1, 0.07, 0.02), 0.125, 0.6)
        place(b, shape(take(DOOR, 1.44, 2.09, 0.72, 90, 2300, 0.003), 0.045, 0.06, 0.003), 0.215, 0.95); place(b, links(L - 0.45, r, 3, 0.06, 0.8, 0.8), 0.22, 0.35); place(o, tone(dried(b, 0.42, 0.12), 1.9), 0.2, 1.45)
    elif cid == "horn_snort":   # like a bull: out through the nose, a hoof on the stones
        place(o, throat(HUFF, 0.1, L, r, (0.78, 0.66), 0.4, 80, 3400, (12, 30), 2.0) * swell(L, 0.03, 0.2), 0, 1.0)
        place(o, level(fit(take(GRANITE, 0.1, 0.45, 0.8, 200, 3000, 0.03, 0.1), L)), 0, 0.35)
        o = bare(o, 2.6, 0.6)
    elif cid == "horn_gore":   # horn and skull, 160 ms in, then thrown up: his keys fly out of the other side
        place(o, rush(0.16, 0.6), 0, 0.7); b = np.zeros(N(L - 0.16)); place(b, chop(L - 0.16, r, 1.15, 1.0), 0, 1.0); place(b, shape(take(BONE, 0.33, 0.8, 0.45, 110, 2200, 0.004), 0.05, 0.06, 0.004), 0.01, 0.8); place(b, links(L - 0.22, r, 6, 0.24, 0.78, 0.8), 0.06, 0.5)
        place(o, tone(dried(b, 0.4, 0.12), 1.9), 0.16, 1.4); place(o, snarl(L - 0.16, r, 0.2, (0.9, 0.65), 0.4) * swell(L - 0.16, 0.02, 0.25), 0.16, 0.4)
    elif cid == "stomp_quake":   # the floor goes, 80 ms in, and the chains come up out of it, run, and are pulled tight (0.15 s after)
        b = np.zeros(N(L - 0.08)); place(b, rock(L - 0.08, r, 2.0), 0, 1.0); place(b, weight(L - 0.08, 2.0), 0, 0.9); place(b, shape(take(THUD, 0.17, 0.9, 0.48, 45, 900, 0.003), 0.12, 0.12, 0.003), 0, 1.3); place(b, shape(take(FALL, 0.0, 0.6, 0.55, 60, 1800), 0.06, 0.09), 0.01, 0.6)
        place(b, level(fit(take(DRAG, 0.2, 0.45, 0.7, 190, 2600, 0.01, 0.03), 0.2)) * swell(0.2, 0.1, 0.03), 0.02, 0.6); place(b, shape(take(SLAM, 1.455, 2.055, 0.62, 130, 2400, 0.003), 0.04, 0.06, 0.003), 0.15, 0.8); place(b, links(L - 0.3, r, 6, 0.24, 0.62), 0.17, 0.5)
        place(o, tone(dried(b, 0.5, 0.14), 1.9), 0.08, 1.5)
    elif cid == "tail_swish":
        place(o, take(475135, 0.04, 0.6, 0.7, 60, 2200, 0.03, 0.14), 0, 1.0)
        place(o, snarl(L, r, 0.5, (0.7, 0.8), 0.4) * swell(L, 0.12, 0.08), 0, 0.5)
        o = bare(o, 1.8, 0.75)
    elif cid == "tail_crack":   # the chain runs out of the tail and a lock the size of a fist meets him, 120 ms in; it wraps
        place(o, level(fit(take(DRAG, 0.5, 0.65, 0.85, 200, 2600, 0.01, 0.01), 0.13)) * swell(0.13, 0.11, 0.012, 1.4), 0, 0.7); place(o, rush(0.12, 0.8), 0, 0.6); b = np.zeros(N(L - 0.12)); place(b, chop(L - 0.12, r, 0.9), 0, 1.0); place(b, links(L - 0.14, r, 6, 0.13, 0.66), 0.012, 0.75)
        place(o, tone(dried(b, 0.32, 0.11), 1.9), 0.12, 1.45)
    elif cid == "roar_howl":   # the second half of the fight begins: as loud as he can, so that he need not answer
        place(o, chest(L, r, 0.1, (0.62, 0.5), 0.55, 1.0) * swell(L, 0.12, 0.45), 0, 1.0); place(o, chest(L - 0.05, r, 0.6, (0.44, 0.36), 0.8, 1.0) * swell(L - 0.05, 0.2, 0.5), 0.05, 0.8); place(o, bellow(L, r, 0.4, (0.62, 0.48)) * swell(L, 0.25, 0.5), 0, 0.7)
        o = tone(o, 1.6)
    elif cid == "enter_roar":   # he is whole again and says so: the breath is drawn in, then it breaks out as the jaw opens (0.12 s in) and holds while it stays open
        A, B = 0.12, 0.95; t = np.arange(N(B)) / 44100
        env = np.interp(t, (0, 0.018, 0.09, 0.3, 0.42, 0.7, B), (0, 1.0, 0.85, 1.0, 0.72, 0.24, 0)) * (1 + 0.14 * np.sin(2 * np.pi * 10.0 * t))   # it shakes as his head does
        place(o, back(level(fit(take(HUFF, 0.1, 0.34, 0.7, 90, 2400), A))) * swell(A, A * 0.9, 0.01, 1.6), 0, 0.45)
        place(o, chest(B, r, 0.12, (0.86, 0.6), 0.5, 1.0) * env, A, 1.0); place(o, bellow(B, r, 0.4, (0.78, 0.55)) * env, A, 0.65); place(o, snarl(B, r, 0.15, (1.0, 0.8), 0.3) * env, A, 0.6)
        place(o, weight(0.5, 1.5), A, 0.6); place(o, links(L - A, r, 9, 0.5, 0.66, 1.0), A + 0.02, 0.4)                    # the keys and chains on him jump with it
        o = bare(tone(o, 1.7), 1.7, 0.85)
    elif cid == "roar_wave":   # everything loose on him is driven at the hero: chains, keys, rust; it strikes 100 ms in and rattles past
        place(o, level(fit(take(DRAG, 0.1, 0.1 + L * 0.7, 0.7, 180, 2500, 0.03, 0.2), L)) * swell(L, 0.1, 0.35), 0, 0.6); place(o, bloom(take(475135, 0.04, 0.7, 0.45, 60, 1800, 0.02, 0.2), 0.03, 0.15, 0.12), 0, 0.8)
        place(o, shape(take(THUD, 0.17, 0.9, 0.6, 55, 1000, 0.003), 0.07, 0.07, 0.003), 0.1, 1.0); place(o, weight(L - 0.1, 1.5), 0.1, 0.7); place(o, links(L - 0.1, r, 9, 0.34, 0.72, 0.9), 0.1, 0.75); place(o, level(fit(take(DEBRIS, 0.3, 0.8, 0.95, 220, 2800, 0.02, 0.2), L - 0.1)) * swell(L - 0.1, 0.03, 0.35), 0.1, 0.35)
        o = tone(o, 1.8)
    elif cid == "hurt_grunt":
        place(o, snarl(L, r, 1.4, (0.9, 0.62), 0.4) * swell(L, 0.01, L * 0.7), 0, 1.0)
        place(o, slab(0.7), 0, 0.35)
    elif cid == "stagger_groan":   # Break: the chest empties, a knee goes down
        place(o, bellow(0.95, r, 0.1, (0.74, 0.5)) * swell(0.95, 0.04, 0.5), 0.02, 1.0)
        place(o, chest(0.7, r, 0.5, (0.65, 0.42), 0.7) * swell(0.7, 0.02, 0.45), 0.02, 0.7)
        place(o, weight(L - 0.64, 1.3), 0.64, 0.8)
        place(o, slab(1.0), 0.64, 0.7)
        place(o, rock(L - 0.64, r, 1.0), 0.64, 0.4)
        o = bare(o, 1.4, 0.8)
    elif cid == "rise_growl":   # up on the cleaver, and he tells the hero so (0.5 s)
        place(o, throat(HUFF, 0.1, 0.5, r, (0.6, 0.72), 0.5, 70, 2600, (12, 30)) * swell(0.5, 0.25, 0.12), 0, 0.8)
        place(o, chest(L - 0.45, r, 0.2, (0.72, 0.55)) * swell(L - 0.45, 0.04, 0.3), 0.45, 1.0)
    elif cid == "death_groan":   # the roar with nothing left under it
        place(o, chest(0.95, r, 0.1, (0.8, 0.42), 0.7, 0.9) * swell(0.95, 0.02, 0.55), 0, 1.0)
        place(o, bellow(L - 0.55, r, 0.3, (0.56, 0.36)) * swell(L - 0.55, 0.15, 0.45), 0.55, 0.8)
    elif cid == "death_knee":
        place(o, weight(L, 1.4), 0, 0.9)
        place(o, slab(1.3), 0, 0.9)
        place(o, rock(L, r, 1.1), 0, 0.5)
        o = bare(dried(o, 0.2, 0.09), 3.0, 0.6)
    elif cid == "death_ash":   # the iron falls in on itself, what drove him goes
        place(o, rust(L, 0.1, 0.5) * swell(L, 0.15, 0.8), 0, 0.5)
        place(o, bloom(level(fit(mix.voidfire(0.0, L * 0.6 + 0.1, 0.6, 0.05, 0.3), L)), 0.15, L * 0.4, 0.3), 0, 0.8)
        place(o, chest(L, r, 0.6, (0.42, 0.34), 1.0, 1.0) * swell(L, 0.2, 0.7), 0, 0.6)
        o = bare(o, 1.5, 0.8)
        place(o, haunt(L, 0.4, r, 0.55, 0.45, 1.3), 0, 0.5)
    elif cid == "rust_bleed":   # a wet nick
        place(o, shape(take(RIP, 0.0, 0.3, 0.8, 250, 4500), 0.02, 0.04), 0, 0.9)
        place(o, shape(take(WET, 0.0, 0.3, 0.8, 120, 2600), 0.02, 0.05), 0.02, 0.8)
    elif cid == "rust_burst":   # the third one bursts, rust grips him
        place(o, shape(take(641040, 0.0, 0.5, 0.65, 80, 3200), 0.04, 0.07), 0, 1.0)
        place(o, weight(L, 0.9), 0, 0.5)
        place(o, rust(L - 0.08, 0.3, 0.65) * swell(L - 0.08, 0.02, 0.4), 0.08, 0.6)
        o = strike(o, edge(0.2, 0.7, 0.9), 0, 0.7, 0.2)
    elif cid == "rust_heal_choke":   # the healing chokes on it
        place(o, back(rust(L, 0.2, 0.8)) * swell(L, L * 0.7, 0.06, 1.5), 0, 0.8)
        place(o, level(under(L, r, 52, 0.7, 0.9)) * swell(L, 0.1, 0.15), 0, 0.5)
    elif cid == "carapace_ignite":   # the spines catch fire
        f = level(fit(mix.voidfire(0.1, L * 0.8 + 0.2, 0.8, 0.02, 0.12), L))
        place(o, bloom(cross(f, take(LION, 0.2, 1.2, 0.7, 80, 2600), 0.5, 26), 0.04, 0.18, 0.12), 0, 1.0)
        place(o, snarl(L, r, 0.4, (0.6, 0.75), 0.5) * swell(L, 0.1, 0.2), 0, 0.5)
    elif cid == "carapace_glance":   # the blade slides off a spine
        place(o, slab(0.9), 0, 0.7)
        place(o, shape(take(BONE, 0.05, 0.4, 0.6, 160, 3500), 0.02, 0.035), 0, 0.6)
        o = strike(dried(o, 0.1, 0.06), edge(0.2, 0.6, 0.95), 0, 0.8, 0.2)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("malvok", "malvok_cues.json", build, {"cleave_slam", "claw_rake", "ripper_rip", "dash_thrust", "horn_gore", "stomp_quake", "tail_crack", "roar_howl", "roar_wave", "enter_roar", "death_knee"},
                  {"malvok_growl", "cleave_wind", "cleave_wrench", "claw_snarl", "tail_swish", "hurt_grunt", "rust_bleed", "carapace_glance", "rust_heal_choke"}))
