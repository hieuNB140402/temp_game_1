#!/usr/bin/env python3
"""Sounds of the Pyre Eater, a normal enemy: the corpse burner who swallowed the pyres. Two voices. His own is a deep, slow throat. The other is a crowd: the dead he swallowed scream in his belly.
While his mouth is shut they are heard through him, muffled, as through a wall (`belly`); when he opens it they come out with the fire (`souls`). His fire is thick and roars low, it does not hiss.
Stone breaks heavily and long; nothing here is a short dry knock, nothing rings. Tools: beast_kit.py; every recording is CC0 and was in the project already.

  python3 tools/audio/synth_pyre_eater.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/pyre_eater_cues.json
"""
import sys

import numpy as np
import beast_kit as kit
from beast_kit import N, SR, back, band, bare, bend, fit, grain, level, main, place, shape, swell

GROWL, ROAR, CREATURE, GROAN, DYING = 481642, 398908, 354182, 435149, 276577
CROWD, WHISPER, WAIL = 764158, 211872, 414136
BREATH, BURST, RUSH, TORCH, BALL, FLASH = 157616, 186932, 244926, 249809, 431174, 260555
QUAKE, CRACK, DEBRIS, ROCK, COLLAPSE, GRIND = 531862, 222521, 703247, 524312, 712918, 347149
WHOOSH, SWOOSH, SUCK, GULP, WET, STEP, BITE = 523978, 475135, 453850, 422655, 521958, 813056, 467701


def real(i, a, L, pitch=1.0, lo=60, hi=9500):
    """Seconds a.. of a recording at `pitch`, L long; a cut past its end slides back into it."""
    n = len(kit.recording(i)) / SR; w = min(L * pitch + 0.02, n - 0.01); a = max(0.0, min(a, n - w - 0.005)); return level(fit(kit.take(i, a, a + w, pitch, lo, hi, 0.0006, 0.03), L))


def chest(x):
    """Through his body: only what a thick wall lets by, coloured by two broad hollows."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1.0); H = np.interp(np.log2(f), np.log2([80, 160, 380, 650, 1200, 3000]), [0.3, 1.0, 1.0, 0.42, 0.07, 0.0]); H = H * (0.5 + sum(g / (1 + ((f - c) / (c / 3)) ** 2) for c, g in ((210, 1.0), (390, 0.9)))); return level(np.fft.irfft(np.fft.rfft(x) * H, len(x)))


def crowd(L, a=0.6, pitch=0.8):
    """Many people at once: three pieces of a shouting crowd at different speeds, and one near voice that wails over them."""
    return level(real(CROWD, a, L, pitch, 180, 6500) + 0.8 * real(CROWD, a + 3.1, L, pitch * 0.82, 160, 5000) + 0.6 * real(CROWD, a + 5.4, L, pitch * 1.16, 250, 7000) + 0.55 * real(WHISPER, 0.7, L, pitch * 0.8, 300, 6000))


def souls(L, a=0.6, pitch=0.8): x = crowd(L, a, pitch); return level(x + 0.35 * level(band(np.tanh(4.0 * x), 500, 3500)))      # let out: torn by the fire
def belly(L, a=0.6, pitch=0.74): return chest(crowd(L, a, pitch))


def throat(i, a, L, p0, p1, r, rough=0.45):
    """His own voice, bent from one speed to the other, its roughness brought forward for a small speaker."""
    m = max(p0, p1); x = level(fit(bend(real(i, a, L * m + 0.1, 1.0, 45, 6000), p0, p1), L)); return level((x + 0.55 * level(band(np.tanh(4.5 * x), 320, 2600))) * grain(L, r, 14, 38, rough))


def fire(L, r, a=1.75, pitch=0.8, thick=0.7):
    """A thick stream of it: a real breath of fire, a rush under it, all fluttering low."""
    return level(level(real(BREATH, a, L, pitch, 90, 7500)) + thick * real(RUSH, 0.35, L, 0.85, 55, 2600) * grain(L, r, 7, 22, 0.45) + 0.45 * real(BURST, 1.7, L, 0.7, 120, 5000))


def boom(L, size=1.0): return shape(real(QUAKE, 0.0, L, 0.92, 48, 5200), 0.10 * size, 0.13 * size, 0.0015)
def rubble(L, a=0.0, pitch=0.8): return level(real(DEBRIS, a, L, pitch, 140, 6500) + 0.6 * real(COLLAPSE, 0.5 + a, L, pitch, 90, 3500))
def split(L, a=1.4, pitch=1.0): return real(CRACK, a, L, pitch, 80, 7000)


def ignite(L, size=1.0):
    """Fire that stands up at once: a soft low burst, then the roar of it."""
    return level(shape(real(BALL, 0.0, L, 0.72, 50, 5000), 0.09 * size, 0.14 * size, 0.004) + 0.7 * shape(real(FLASH, 0.12, L, 0.9, 50, 4500), 0.16 * size, 0.15 * size, 0.01))


def draw(L, hi=5200):
    """Fire and air going in: the same fire backwards, rising, a hollow wind under it."""
    return level(back(real(BREATH, 1.7, L, 0.95, 120, hi)) * swell(L, L * 0.94, 0.02, 1.7) + 0.8 * real(SUCK, 0.6, L, 0.8, 80, 3000) * swell(L, L * 0.9, 0.03, 1.3))


def air(at, L, pitch=0.7): t = np.arange(N(L)) / SR; return level(real(WHOOSH, max(0.0, 0.72 - at * pitch), L, pitch, 60, 3600)) * np.minimum(1, np.exp(-(t - at) / 0.07))
def gulp(L=0.35): return level(shape(real(GULP, 1.2, L, 0.62, 80, 1800), 0.1, 0.1, 0.01) + 0.8 * shape(real(WET, 0.0, L, 0.6, 70, 1500), 0.06, 0.08, 0.006))
def tread(pitch=0.8): return shape(real(STEP, 0.52, 0.4, pitch, 50, 2600), 0.10, 0.09, 0.004)
def low(x, hi): return level(band(x, 45, hi))


def crash(L, r, at, size=1.0):
    """The whole of him comes down at second `at`: the floor breaks, plates of it stand up, fire is pressed out."""
    o = np.zeros(N(L)); R = L - at; place(o, boom(R, 1.25 * size), at, 1.35); place(o, shape(real(275192, 0.0, R, 0.8, 45, 900), 0.07, 0.10 * size, 0.003), at, 0.6); place(o, split(R) * swell(R, 0.004, R * 0.75), at + 0.01, 0.8); place(o, rubble(R) * swell(R, 0.06, R * 0.7), at + 0.03, 0.75); place(o, ignite(R, size), at + 0.02, 0.8); return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "pe_crouch":      # he sinks into his legs; what is in him is pressed together and complains
        place(o, throat(GROWL, 0.9, L, 0.72, 0.95, r) * swell(L, L * 0.85, 0.05, 1.2), 0, 1.0); place(o, belly(L, 0.8, 0.8) * swell(L, L * 0.9, 0.04, 1.4), 0, 0.8); place(o, real(GRIND, 0.15, L, 0.7, 90, 2600) * swell(L, L * 0.8, 0.08), 0, 0.35)
    elif cid == "pe_jump":      # the stones he stood on go; a rush of fire upwards, away
        place(o, boom(L, 0.8), 0, 1.1); place(o, rubble(L, 0.1, 0.95) * swell(L, 0.01, L * 0.6), 0, 0.5); place(o, ignite(L, 0.8), 0.01, 0.8); place(o, air(0.16, L, 0.95), 0.0, 0.8)
    elif cid == "pe_fall":      # from very far up: the air is pushed ahead of him, the dead scream with him, louder and louder, and he is there
        g = swell(L, L * 0.96, 0.012, 2.4); place(o, fit(bend(real(RUSH, 0.4, L * 1.3, 1.0, 60, 4200), 0.75, 1.25), L) * g, 0, 1.0); place(o, fit(bend(souls(L * 1.25, 1.0, 0.8), 0.8, 1.15), L) * g, 0, 0.75); place(o, air(L - 0.02, L, 0.7) * g, 0, 0.7)
    elif cid == "pe_crash":     # 60 ms in, both fists
        o = crash(L, r, 0.06, 1.1); place(o, throat(ROAR, 2.0, 0.5, 0.95, 0.7, r) * swell(0.5, 0.02, 0.35), 0.05, 0.6)
    elif cid == "pe_seams":     # fire runs along the cracks to the hero
        g = swell(L, L * 0.9, 0.03, 1.2); place(o, fire(L, r, 1.9, 0.7, 1.0) * g, 0, 0.8); place(o, split(L, 2.6, 0.9) * g, 0, 0.6); place(o, belly(L, 1.4, 0.85) * g, 0, 0.7)
    elif cid == "pe_pyres":     # 60 ms in the pyres stand up; he roars and they scream in them
        R = L - 0.06; place(o, ignite(R, 1.5), 0.06, 1.25); place(o, boom(R, 0.7), 0.06, 0.6); place(o, fire(R, r) * swell(R, 0.05, R * 0.75), 0.07, 0.85); place(o, souls(R, 0.7, 0.86) * swell(R, 0.05, R * 0.7), 0.08, 0.85); place(o, throat(CREATURE, 0.25, L, 0.8, 0.6, r) * swell(L, 0.03, L * 0.6), 0.0, 0.8)
    elif cid == "pe_land":      # back on his place: two heavy feet
        place(o, tread(0.75), 0, 1.0); place(o, tread(0.85), 0.045, 0.7); place(o, rubble(L, 0.6, 0.8) * swell(L, 0.02, L * 0.7), 0.01, 0.25)
    elif cid == "pe_draw":      # he draws the embers into his chest; the dead are heard behind the ribs
        place(o, draw(L), 0, 1.0); place(o, belly(L, 0.9, 0.8) * swell(L, L * 0.9, 0.02, 1.4), 0, 0.75); place(o, throat(GROWL, 0.2, L, 0.6, 0.8, r) * swell(L, L * 0.85, 0.04), 0, 0.5)
    elif cid == "pe_stream":    # one long breath through both of the first blows
        t = np.arange(N(L)) / SR; g = swell(L, 0.045, 0.3); g = g * (0.8 + 0.35 * np.exp(-((t - 0.24) / 0.09) ** 2) + 0.45 * np.exp(-((t - 0.99) / 0.12) ** 2)); place(o, fire(L, r, 1.72, 0.62) * g, 0, 1.2); place(o, souls(L, 0.7, 0.8) * g, 0, 0.6); place(o, throat(ROAR, 1.95, L, 0.7, 0.62, r) * g, 0, 0.6); place(o, ignite(0.5, 0.7), 0, 0.5)
    elif cid == "pe_choke":     # he claps a hand over it: at once they are far away again; they push, and push harder
        place(o, shape(real(WET, 0.02, 0.3, 0.62, 80, 1800), 0.05, 0.06, 0.004), 0, 0.8); g = swell(L, L * 0.93, 0.02, 1.0); place(o, belly(L, 1.0, 0.78) * g * grain(L, r, 5, 12, 0.5), 0.02, 1.1); place(o, low(fire(L, r), 700) * g, 0, 0.6); place(o, throat(GROAN, 1.2, L, 0.7, 0.95, r) * g, 0, 0.7)
    elif cid == "pe_burst":     # 80 ms in: he lets go
        R = L - 0.08; g = swell(R, 0.012, R * 0.7); place(o, ignite(R, 1.6), 0.08, 1.2); place(o, boom(R, 0.8), 0.08, 0.6); place(o, fire(R, r, 1.72, 0.7) * g, 0.08, 1.2); place(o, souls(R, 0.6, 0.92) * g, 0.085, 1.15); place(o, souls(R, 2.2, 0.7) * g, 0.1, 0.6); place(o, throat(CREATURE, 0.3, R, 0.85, 0.6, r) * g, 0.07, 0.8)
    elif cid == "pe_shut":      # and catches the rest behind his teeth
        place(o, shape(real(BITE, 0.36, L, 0.6, 70, 2200), 0.05, 0.07, 0.003), 0, 0.8); place(o, belly(L, 2.0, 0.7) * swell(L, 0.02, L * 0.8), 0.03, 0.8); place(o, throat(GROWL, 1.8, L, 0.7, 0.5, r) * swell(L, 0.03, L * 0.7), 0.02, 0.6)
    elif cid == "pe_dig":       # five claws go into the floor and stay there
        place(o, shape(real(QUAKE, 0.02, L, 1.15, 70, 4500), 0.05, 0.07, 0.001), 0, 0.9); place(o, split(L, 1.9, 1.05) * swell(L, 0.004, L * 0.7), 0, 0.8); place(o, throat(GROWL, 1.0, L, 0.9, 0.75, r) * swell(L, 0.05, L * 0.5), 0, 0.5)
    elif cid == "pe_furrow":    # he comes, and the claws plough through stone with him
        g = swell(L, L * 0.85, 0.02, 1.1); place(o, real(GRIND, 0.15, L, 0.62, 80, 4200) * g, 0, 0.7); place(o, split(L, 1.2, 1.25) * g * grain(L, r, 20, 60, 0.6), 0, 0.9); place(o, real(COLLAPSE, 0.6, L, 1.1, 70, 3000) * g, 0, 0.8); place(o, belly(L, 1.6, 0.9) * g, 0, 0.5)
    elif cid == "pe_rip":       # 100 ms in, torn out of the floor through him, glowing coals with it
        R = L - 0.1; place(o, air(0.1, L, 0.8), 0, 1.0); place(o, boom(R, 0.75), 0.1, 0.8); place(o, shape(real(530919, 0.0, R, 0.85, 120, 6000), 0.06, 0.07, 0.001), 0.1, 0.8); place(o, ignite(R, 0.8), 0.1, 0.8); place(o, rubble(R, 0.0, 1.0) * swell(R, 0.005, R * 0.6), 0.1, 0.6); place(o, throat(ROAR, 2.6, L, 1.0, 0.75, r) * swell(L, 0.08, L * 0.6), 0, 0.6)
    elif cid == "pe_smite":     # 120 ms in, the same claw and the whole of him behind it, and the coals fall
        R = L - 0.12; o2 = crash(L, r, 0.12, 0.8); place(o, air(0.12, L, 0.62), 0, 1.0); place(o, o2, 0, 0.9); place(o, throat(CREATURE, 0.3, L, 0.95, 0.65, r) * swell(L, 0.08, L * 0.6), 0, 0.7)
        for k, q in enumerate((0.05, 0.11, 0.2, 0.31)): place(o, shape(real(TORCH, (0.44, 1.2, 2.1, 3.7)[k], 0.3, 0.8 + 0.08 * k, 90, 4500), 0.05, 0.07, 0.006), 0.12 + q, 0.4)
    elif cid == "pe_hurt":      # his jaw is knocked open: for a blink they are out
        e = swell(L, 0.008, L * 0.75); place(o, throat(CREATURE, 0.2, L, 1.05, 0.7, r) * e, 0, 1.0); place(o, souls(L, 1.2, 0.95) * swell(L, 0.01, L * 0.85, 1.6), 0.01, 0.7); place(o, ignite(L, 0.6), 0, 0.55); place(o, shape(real(QUAKE, 0.03, L, 1.2, 60, 1800), 0.04, 0.05, 0.002), 0, 0.5)
    elif cid == "pe_kneel":     # Break: they get out; the knee breaks the stone (0.48); he claps his hand over his mouth and it is a wall again
        cut = 0.60; g = swell(cut, 0.01, 0.05); place(o, souls(cut, 0.6, 0.95) * g, 0, 0.9); place(o, fire(cut, r) * g, 0, 0.5); place(o, throat(CREATURE, 0.2, 0.7, 1.0, 0.6, r) * swell(0.7, 0.01, 0.4), 0, 0.9); R = L - 0.48; place(o, boom(R, 0.7), 0.48, 0.9); place(o, rubble(R, 0.3) * swell(R, 0.02, R * 0.7), 0.48, 0.3)
        R = L - cut; place(o, belly(R, 1.2, 0.74) * swell(R, 0.02, R * 0.8), cut, 1.0); place(o, throat(GROAN, 1.4, R, 0.7, 0.5, r) * swell(R, 0.03, R * 0.6), cut, 0.6)
    elif cid == "pe_swallow":   # he swallows it: it goes down (0.30); then he stands and is all fire (0.62)
        place(o, belly(0.36, 0.8, 0.85) * swell(0.36, 0.25, 0.02), 0, 0.8); place(o, gulp(0.4), 0.28, 1.2); place(o, bend(belly(0.5, 1.8, 0.8), 1.0, 0.55)[:N(0.45)] * swell(0.45, 0.03, 0.35)[:N(0.45)], 0.36, 0.6); R = L - 0.58; place(o, throat(ROAR, 1.95, R, 0.75, 0.95, r) * swell(R, 0.08, R * 0.6), 0.58, 1.1); place(o, ignite(R, 1.1), 0.62, 0.7)
    elif cid == "pe_last":      # the last blow; twice more he holds them, and his own throat gives out
        place(o, throat(CREATURE, 0.2, 0.55, 0.95, 0.6, r) * swell(0.55, 0.01, 0.4), 0, 1.0); place(o, souls(0.36, 1.2, 0.95) * swell(0.36, 0.01, 0.05), 0, 0.8); R = L - 0.36; place(o, belly(R, 0.9, 0.8) * swell(R, R * 0.8, 0.03, 1.2) * grain(R, r, 4, 10, 0.4), 0.36, 1.0); place(o, throat(GROAN, 0.9, R, 0.65, 0.5, r) * swell(R, 0.1, R * 0.6), 0.36, 0.6)
    elif cid == "pe_free":      # he opens his mouth and lets them go: a great fire upwards, and the screams turn into breath as they rise
        place(o, ignite(1.0, 1.6), 0, 0.9); place(o, fire(1.5, r, 1.72, 0.6) * swell(1.5, 0.12, 0.9), 0, 0.9); a = souls(L, 0.6, 0.78) * swell(L, 0.08, L * 0.75); place(o, a, 0, 1.1); place(o, level(real(WHISPER, 0.3, L, 0.55, 500, 7000)) * swell(L, L * 0.5, L * 0.45), 0, 0.5); place(o, level(real(SUCK, 0.5, L, 0.6, 80, 2200)) * swell(L, L * 0.5, L * 0.45), 0, 0.35)
    elif cid == "pe_ash":       # what is left lets go of itself
        place(o, throat(DYING, 3.4, 0.8, 0.6, 0.4, r, 0.3) * swell(0.8, 0.1, 0.6), 0, 0.5); place(o, rubble(L, 0.3, 0.6) * swell(L, 0.15, L * 0.75), 0.05, 0.8); place(o, low(real(COLLAPSE, 0.2, L, 0.6, 50, 1500), 900) * swell(L, 0.1, L * 0.7), 0, 0.5)
    elif cid == "pe_meteor":    # the entrance: out of the sky (0.30), and what fell with him burns on
        g = swell(0.30, 0.28, 0.012, 1.8); place(o, fire(0.30, r, 1.72, 1.0) * g, 0, 0.9); place(o, souls(0.30, 1.0, 1.05) * g, 0, 0.6); place(o, crash(L, r, 0.30, 1.35), 0, 1.0); R = L - 0.38; place(o, fire(R, r) * swell(R, 0.05, R * 0.6), 0.38, 0.35)
    elif cid == "pe_drink":     # all of it back, and they are in him again
        place(o, draw(L - 0.42), 0, 1.0); place(o, souls(L - 0.42, 0.7, 0.85) * swell(L - 0.42, 0.2, 0.03), 0, 0.7); s = L - 0.42; place(o, shape(real(BITE, 0.36, 0.4, 0.55, 60, 2000), 0.06, 0.08, 0.003), s, 0.9); place(o, gulp(0.4), s + 0.02, 0.8); place(o, belly(0.42, 2.0, 0.72) * swell(0.42, 0.02, 0.32), s, 0.9); place(o, throat(GROWL, 1.6, 0.42, 0.8, 0.55, r) * swell(0.42, 0.03, 0.3), s, 0.7)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return bare(o, 1.7 if cid in SOFT else 1.4, 0.85)


SOFT = {"pe_crouch", "pe_choke", "pe_shut", "pe_land", "pe_ash", "pe_draw", "pe_seams"}
LOUD = {"pe_crash", "pe_pyres", "pe_burst", "pe_smite", "pe_meteor"}
if __name__ == "__main__": sys.exit(main("pyre_eater", "pyre_eater_cues.json", build, LOUD, SOFT))
