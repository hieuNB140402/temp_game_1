#!/usr/bin/env python3
"""Sounds of Malvok, the elite: a great beast in rusted iron. A lion's and a bear's chest, an octave down, breathing like a bull before he charges. His cleaver is
heavy, notched, eaten by rust: it drags, it grinds, and when it lands the hard edge is there with a slab of iron behind it. Recordings and tools: beast_kit.py.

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
    return level(fit(take(DRAG, a, a + L * pitch + 0.05, pitch, 180, 4200, 0.04, 0.1), L)) + 0.8 * level(fit(take(GRANITE, a, a + L * 0.8 + 0.05, 0.8, 200, 3600, 0.04, 0.1), L))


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
    elif cid == "cleave_slam":   # everything he has, into the floor, 200 ms in
        b = rock(L - 0.2, r, 1.9)
        place(b, slab(1.4), 0, 0.9)
        place(b, weight(0.6, 1.4), 0, 0.5)
        o = blade(L, r, 0.2, 0.66, 1.9, 0.9, 1.9, 0.95, 0.36, 0.9, b, 0.3)
    elif cid == "cleave_wrench":   # torn out of the stones
        place(o, rust(L, 0.4, 0.75) * swell(L, 0.03, 0.2), 0, 1.0)
        place(o, take(DEBRIS, 0.1, 0.5, 0.9, 200, 3000, 0.02, 0.2), 0.06, 0.5)
        place(o, snarl(L, r, 0.6, (0.7, 0.6), 0.3) * swell(L, 0.05, 0.2), 0, 0.5)
    elif cid == "claw_snarl":
        place(o, snarl(L, r, 0.9, (0.78, 0.95)) * swell(L, L * 0.6, 0.07, 1.3), 0)
    elif cid == "claw_rake":   # four talons and the weight of the arm, 180 ms in
        o = blade(L, r, 0.18, 0.9, 1.3, 1.0, 1.6, 0.9, 0.22, 0.8, 0.9 * fit(shape(take(RIP, 0.0, 0.4, 0.62, 140, 4000), 0.04, 0.06), 0.35), 0.11)
        for t in (0.0, 0.028, 0.055):
            place(o, edge(0.15, 0.4, 1.15), 0.1 + t, 0.4)
    elif cid == "ripper_scrape":   # the notches over the stones
        place(o, rust(L, 0.2, 0.7) * swell(L, L * 0.7, 0.05, 1.3), 0, 1.0)
    elif cid == "ripper_rip":   # torn up out of the floor through him, 200 ms in
        o = blade(L, r, 0.2, 0.82, 1.5, 1.0, 1.75, 1.0, 0.28, 0.9, 0.9 * slab(1.0) + 0.7 * fit(rust(0.4, 0.3, 0.9) * swell(0.4, 0.01, 0.25), 0.5), 0.13)
    elif cid == "dash_crouch":   # low, the point drawn back; breath
        place(o, throat(HUFF, 0.1, L, r, (0.72, 0.8), 0.5, 70, 2800, (12, 30)) * swell(L, 0.15, 0.15), 0, 0.9)
        place(o, snarl(L, r, 0.2, (0.55, 0.72)) * swell(L, L * 0.8, 0.06, 1.4), 0, 0.8)
    elif cid == "dash_feint":   # one foot stamped: it is not coming yet
        place(o, rock(L, r, 0.9), 0, 0.7)
        place(o, weight(L, 1.0), 0, 0.7)
        place(o, snarl(L, r, 1.2, (0.9, 0.7), 0.3) * swell(L, 0.01, 0.2), 0, 0.6)
        o = bare(dried(o, 0.12, 0.07), 1.8, 0.75)
    elif cid == "dash_thrust":   # the whole weight behind the point, 200 ms in
        o = blade(L, r, 0.2, 1.0, 1.5, 1.05, 1.8, 0.95, 0.28, 0.9, slab(1.2), 0.13)
    elif cid == "horn_snort":   # like a bull: out through the nose, a hoof on the stones
        place(o, throat(HUFF, 0.1, L, r, (0.78, 0.66), 0.4, 80, 3400, (12, 30), 2.0) * swell(L, 0.03, 0.2), 0, 1.0)
        place(o, level(fit(take(GRANITE, 0.1, 0.45, 0.8, 200, 3000, 0.03, 0.1), L)), 0, 0.35)
        o = bare(o, 2.6, 0.6)
    elif cid == "horn_gore":   # horn and skull, then thrown up; 160 ms in
        b = slab(1.3)
        place(b, shape(take(BONE, 0.05, 0.4, 0.55, 140, 3500), 0.02, 0.04), 0, 0.9)
        o = blade(L, r, 0.16, 0.8, 1.6, 0.85, 1.25, 0.8, 0.22, 0.6, b, 0.13)
        place(o, snarl(L - 0.16, r, 0.2, (0.9, 0.65), 0.4) * swell(L - 0.16, 0.02, 0.25), 0.16, 0.45)
    elif cid == "stomp_quake":   # the floor goes, 80 ms in
        place(o, rock(L - 0.08, r, 2.0), 0.08, 1.0)
        place(o, weight(L - 0.08, 2.0), 0.08, 1.0)
        place(o, shape(take(FALL, 0.0, 0.6, 0.55, 50, 1800), 0.06, 0.09), 0.08, 0.6)
        o = strike(bare(dried(o, 0.42, 0.13), 1.7, 0.8), edge(0.25, 1.2, 0.75), 0.08, 0.9, 0.3)
    elif cid == "tail_swish":
        place(o, take(475135, 0.04, 0.6, 0.7, 60, 2200, 0.03, 0.14), 0, 1.0)
        place(o, snarl(L, r, 0.5, (0.7, 0.8), 0.4) * swell(L, 0.12, 0.08), 0, 0.5)
        o = bare(o, 1.8, 0.75)
    elif cid == "tail_crack":   # a whip as thick as an arm, 120 ms in
        b = 0.9 * fit(shape(take(WET, 0.0, 0.4, 0.62, 90, 2600), 0.03, 0.05), 0.4)
        o = blade(L, r, 0.12, 1.1, 1.4, 1.1, 1.5, 0.6, 0.18, 0.5, b, 0.12)
        place(o, rock(L - 0.12, r, 0.8), 0.12, 0.35)
    elif cid == "roar_howl":   # the second half of the fight begins
        place(o, chest(L, r, 0.1, (0.62, 0.52), 0.55, 1.0) * swell(L, 0.16, 0.45), 0, 1.0)
        place(o, bellow(L, r, 0.4, (0.62, 0.48)) * swell(L, 0.25, 0.5), 0, 0.7)
    elif cid == "roar_wave":   # the air itself hits him, 100 ms in
        place(o, bloom(take(475135, 0.04, 0.7, 0.45, 40, 1800, 0.02, 0.2), 0.03, 0.15, 0.12), 0, 0.9)
        place(o, weight(L - 0.1, 1.6), 0.1, 1.0)
        place(o, take(DEBRIS, 0.1, 0.6, 0.9, 200, 3500, 0.03, 0.3), 0.1, 0.5)
        o = bare(o, 3.0, 0.55)
        place(o, haunt(L, 0.1, r, 0.6, 0.25, 1.0), 0, 0.6)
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
    sys.exit(main("malvok", "malvok_cues.json", build, {"cleave_slam", "claw_rake", "ripper_rip", "dash_thrust", "horn_gore", "stomp_quake", "tail_crack", "roar_howl", "roar_wave", "death_knee"},
                  {"malvok_growl", "cleave_wind", "cleave_wrench", "claw_snarl", "tail_swish", "hurt_grunt", "rust_bleed", "carapace_glance", "rust_heal_choke"}))
