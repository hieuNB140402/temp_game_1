#!/usr/bin/env python3
"""Sounds of the Eclipsed Knight, a normal enemy: a suit of plate with nobody left in it. His voice is a dying man's breath and a groan inside an empty helm, with the dead
sun humming under it; his fire is a torch's, thick and tearing; what he cuts with is a heavy, chipped sword. The eclipse itself is air drawn away, never a bang.
The owner wanted his blows unlike every other enemy's (2026-12-24): none of the kit's `edge`, `blade`, `haunt` or `weight` here. No wind before a blow: the air is emptied, a blink of nothing, then
chipped iron bites, a torch roars up out of the cut, and the sun's low choir speaks once. Tools: beast_kit.py.

  python3 tools/audio/synth_eclipsed.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/eclipsed_cues.json
"""
import sys

import numpy as np
from beast_kit import N, SR, back, band, bare, bend, bloom, dried, fit, grain, level, main, noise, place, shape, strike, swell, take, throat, torn

DYING, GASP, GROAN, HUM = 276577, 798649, 594010, 873035
TORCH, WHOOSH, COMBUST, BLOWN = 249809, 244926, 412558, 491178
DRAG, CONCRETE, SWING = 207843, 166118, 215160
SUIT, CRASH = 443746, 178202
SUCK, IMPLODE, BOOM, DEBRIS = 453850, 693655, 825864, 703247


def helm(x, L):
    """Spoken inside an empty helm: narrow, close, hollow; two short boxes of iron, too short to be an echo."""
    x = band(fit(x, L), 130, 2600); o = x.copy()
    for ms, g in ((3.1, 0.55), (5.3, -0.4)): k = N(ms / 1000); o[k:] += g * x[:-k]
    return level(o)


def voice(L, r, a=0.6, pitch=(0.8, 0.62), man=1.0, rough=0.6):
    """The breath of a man long dead, his groan somewhere in it, the sun's hum beneath."""
    v = throat(DYING, a, L, r, pitch, rough, 90, 2400, (14, 40), 3.0)
    v = v + 0.9 * man * level(fit(bend(take(GROAN, 0.02, 0.9, 1.0, 150, 2600, 0.01, 0.2), pitch[0], pitch[1]), L)) + 0.5 * level(fit(take(GASP, 1.75, 1.75 + L * pitch[0], pitch[0], 300, 4000, 0.02, 0.2), L))
    return helm(torn(v, L, r, 0.5, 0.3, 0.45, 0.3, 0.55), L) + 0.35 * hum(L, r)


def hum(L, r, pitch=0.8, a=0.4):
    """The dead sun: many throats on one low note, torn so that a phone still carries it."""
    x = fit(take(HUM, a, a + L * pitch + 0.1, pitch, 60, 1200, 0.03, 0.1), L)
    return level(np.tanh(4.0 * level(x)) * grain(L, r, 6, 18, 0.35))


def fire(L, r, pitch=0.8, a=2.0):
    """A torch swung hard: a tearing roar, with the crackle of what it eats."""
    x = level(fit(take(TORCH, a, a + L * pitch + 0.05, pitch, 90, 5200, 0.02, 0.15), L)) + 0.7 * level(fit(take(BLOWN, 2.65, 2.65 + L * pitch, pitch, 250, 7000, 0.02, 0.2), L))
    return level(x + 0.5 * level(fit(take(WHOOSH, 0.2, 0.2 + L * pitch, pitch, 60, 3000, 0.02, 0.2), L)) + 0.3 * band(noise(L, r), 900, 5000) * grain(L, r, 25, 90, 0.95))


def suit(size=1.0, a=0.35):
    """Empty plate: it moves loose, with nothing inside to dull it."""
    o = np.zeros(N(0.6))
    place(o, shape(take(CRASH, 0.0, 0.5, 0.62, 140, 3600), 0.035, 0.05 * size), 0, 1.0)
    place(o, shape(take(SUIT, a, a + 0.3, 0.6, 700, 6500), 0.03, 0.05), 0.01, 0.6)
    place(o, shape(take(CRASH, 1.9, 2.3, 0.7, 200, 3000), 0.02, 0.04 * size), 0.06, 0.4)
    return o


def drawn(L, r, end=0.03, pitch=0.8, sun=0.8):
    """Air and light pulled away into the black: it only grows, and is shut off."""
    x = level(back(fit(take(IMPLODE, 0.4, 0.4 + L * pitch, pitch, 80, 4500), L))) + 1.1 * level(fit(take(SUCK, 0.4, 0.4 + L * pitch, pitch, 160, 6000), L))
    x = x + sun * hum(L, r, 0.7) + 0.6 * level(back(fire(L, r, 0.7)))
    return level(x) * swell(L, L - end, end, 1.7)


def scrape(L, r, pitch=0.7):
    x = level(fit(take(DRAG, 1.45, 1.45 + min(0.5, L) * pitch, pitch, 500, 8000), L)) + level(fit(take(CONCRETE, 2.45, 2.45 + L * pitch, pitch, 160, 4200, 0.03, 0.1), L))
    return level(x * grain(L, r, 20, 60, 0.7))


def bite(size=1.0, pitch=1.0):
    """The chipped edge: three teeth of iron catching one after the other within 40 ms, dull and dry, no ring and no swish."""
    o = np.zeros(N(0.4))
    for k, (t, g) in enumerate(((0.0, 1.0), (0.016, 0.7), (0.037, 0.55))):
        place(o, shape(take(DRAG, 0.62 + 0.02 * k, 0.95, (0.5 - 0.05 * k) * pitch, 500, 7000, 0.0003), 0.012 * size, 0.02 * size, 0.0003), t, 1.5 * g)
        place(o, shape(take(CRASH, 0.02 + 0.13 * k, 0.5 + 0.13 * k, (0.5 + 0.07 * k) * pitch, 260, 5200, 0.0003), 0.016 * size, 0.026 * size, 0.0004), t, 1.3 * g)
    place(o, shape(take(CONCRETE, 2.62, 2.95, 0.62 * pitch, 200, 4200, 0.0005), 0.03, 0.04 * size, 0.0005), 0, 0.9)
    return np.tanh(3.0 * o / np.abs(o).max()) * 0.6


def mass(L, size=1.0):
    """What is behind the iron: a wall coming down, no explosion and no drum; driven, so that a phone still says it."""
    x = shape(take(DEBRIS, 0.0, 1.0, 0.5, 45, 700), 0.06 * size, 0.06 * size, 0.003)
    y = shape(take(BOOM, 0.0, 0.8, 0.62, 45, 500), 0.05 * size, 0.05 * size, 0.004)
    o = np.zeros(N(L)); place(o, x / np.abs(x).max(), 0, 1.0); place(o, y / np.abs(y).max(), 0, 0.7)
    return np.tanh(2.6 * o) * 0.6


def slabs(L, size=1.0):
    """The stones he cuts out of the floor."""
    return shape(fit(take(DEBRIS, 0.02, 0.02 + L * 0.75, 0.75, 160, 4600, 0.002, 0.2), L), 0.1 * size, 0.1 * size, 0.002)


def choir(L, r, pitch=0.8, hold=0.12, tau=0.16):
    """The sun speaks once, with the blow."""
    return level(bloom(hum(L, r, pitch) + 0.6 * hum(L, r, pitch * 1.5, 3.0), 0.012, hold, tau))


def sword(L, r, at, size, pitch, body, burn=1.0, sing=0.8, gap=0.035):
    """His blow. Up to `at` the air is emptied; `gap` seconds of nothing; iron, mass, the torch roaring out of the cut, the choir under it."""
    o = np.zeros(N(L)); n = L - at
    x = np.zeros(N(n)); place(x, body, 0, 0.8); place(x, suit(size), 0.01, 0.5); place(x, mass(min(n, 0.6), size), 0.006, 0.9)
    f = level(fire(n, r, 0.62 * pitch, 1.75)) * np.exp(-np.maximum(np.arange(N(n)) / SR - 0.1 * size, 0) / (0.13 * size)) * np.minimum(np.arange(N(n)) / SR / 0.035, 1)
    place(x, f, 0, 1.25 * burn)
    place(x, choir(n, r, 0.62 * pitch, 0.07 * size, 0.13 * size), 0, sing)
    x = strike(bare(x, 1.5, 0.9), bite(size, pitch), 0.0, 1.8, 0.55)
    place(o, drawn(at - gap, r, 0.008, 1.0, 0.7), 0, 0.42)
    place(o, np.tanh(1.5 * x / np.abs(x).max()), at, 1.0)
    return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "ek_gather":   # he sinks; the plate settles, the helm fills with breath
        place(o, suit(0.6), 0.02, 0.5)
        place(o, voice(L, r, 0.4, (0.62, 0.8), 0.5) * swell(L, L * 0.75, 0.08, 1.3), 0, 0.9)
    elif cid == "ek_leap":   # off the stones, the fire torn along
        place(o, shape(take(CONCRETE, 2.6, 2.9, 0.8, 120, 3200), 0.03, 0.05), 0, 0.7)
        place(o, suit(0.7), 0.0, 0.5)
        place(o, fire(L, r, 0.9) * swell(L, 0.12, 0.25), 0, 0.8)
        place(o, voice(0.35, r, 1.2, (0.95, 0.75)) * swell(0.35, 0.03, 0.2), 0, 0.7)
    elif cid == "ek_cut":   # out of the air, down through him; 200 ms in
        o = sword(L, r, 0.2, 1.2, 0.95, 0.4 * slabs(L - 0.2, 0.8))
    elif cid == "ek_coil":   # he hangs on the planted sword and draws the claw back: plate grinding, the breath going in
        place(o, scrape(L, r, 0.55) * swell(L, L * 0.6, 0.08), 0, 0.45); place(o, suit(0.7, 0.8), 0.06, 0.5)
        place(o, voice(L, r, 1.6, (0.62, 0.85), 0.6) * swell(L, L * 0.85, 0.04, 1.4), 0, 0.9)
    elif cid == "ek_pierce":   # the claw goes in through plate and bone; 180 ms in; it is wrenched out again 200 ms later
        n = L - 0.18; x = np.zeros(N(n))
        for k in range(5):   # five nails in one burst, dull: plate giving, then what is under it
            place(x, shape(take(CRASH, 0.07 * k, 0.4 + 0.07 * k, 0.8 - 0.07 * k, 220, 4200, 0.0004), 0.018, 0.03, 0.0005), 0.007 * k, 1.0 - 0.1 * k)
            place(x, shape(take(DEBRIS, 0.05 + 0.09 * k, 0.4 + 0.09 * k, 1.1 - 0.08 * k, 300, 3800, 0.0006), 0.012, 0.022, 0.0006), 0.01 + 0.011 * k, 0.9)
        place(x, mass(min(n, 0.6), 1.25), 0.0, 1.1); place(x, choir(n, r, 0.5, 0.12, 0.16), 0, 0.8)
        place(x, voice(0.5, r, 2.2, (0.66, 0.42), 0.5) * swell(0.5, 0.05, 0.3), 0.02, 0.45)
        place(x, shape(fit(bend(take(DRAG, 1.42, 1.9, 0.6, 260, 4200, 0.004, 0.05), 0.6, 1.0), 0.2), 0.07, 0.07, 0.01), 0.19, 0.7)   # torn out
        x = strike(bare(x, 1.6, 0.85), bite(1.1, 0.8), 0.0, 1.2, 0.5)
        place(o, drawn(0.15, r, 0.008, 1.0, 0.7), 0, 0.45); place(o, np.tanh(1.5 * x / np.abs(x).max()), 0.18, 1.0)
    elif cid == "ek_land":   # home again
        place(o, suit(0.9), 0, 0.8); place(o, mass(L, 0.7), 0, 0.5)
        o = bare(o, 2.0, 0.7)
    elif cid == "ek_swallow":   # the light goes into the palm
        place(o, drawn(L, r, 0.03, 0.9), 0)
    elif cid == "ek_plant":   # he lands on the sword: the point bites the stones and stands
        place(o, bite(0.9, 0.8), 0, 0.8); place(o, scrape(0.12, r, 0.6) * swell(0.12, 0.004, 0.09), 0.0, 0.7); place(o, slabs(L, 0.7), 0.01, 0.6); place(o, mass(L, 0.8), 0.0, 0.6); place(o, suit(0.8), 0.02, 0.5); o = bare(o, 1.8, 0.75)
    elif cid == "ek_rend":   # four black talons; 150 ms in
        x = np.zeros(N(L - 0.15))
        for k in range(4):   # four nails dragged down through plate, one after the other: a ragged, falling tear, most of it dry and high
            nail = level(fit(bend(take(DRAG, 1.42, 1.98, 1.0, 700, 9500, 0.0005, 0.03), 0.95 - 0.1 * k, 0.5 - 0.05 * k), 0.26)) * grain(0.26, r, 30, 95, 0.9)
            place(x, shape(nail, 0.09, 0.06, 0.0006), 0.045 * k, 1.2 - 0.15 * k)
            place(x, shape(take(CRASH, 0.1 * k, 0.45 + 0.1 * k, 1.0 - 0.1 * k, 500, 7000, 0.0005), 0.014, 0.02, 0.0005), 0.045 * k, 0.9)
        place(x, mass(0.5, 0.8), 0.0, 0.35)
        place(x, choir(L - 0.15, r, 0.55, 0.2, 0.2), 0, 0.7)
        place(x, voice(0.6, r, 2.2, (0.7, 0.42), 0.4) * swell(0.6, 0.1, 0.35), 0.04, 0.5)
        x = bare(x, 1.6, 0.8); place(o, np.tanh(1.4 * x / np.abs(x).max()), 0.15, 1.0)
    elif cid == "ek_draw":   # the sword torn out of the stones and drawn back to his hip
        place(o, scrape(0.25, r, 0.95) * swell(0.25, 0.02, 0.14), 0.02, 0.9); place(o, slabs(0.25, 0.6), 0.03, 0.4)
        place(o, voice(L, r, 0.9, (0.65, 0.9), 0.7) * swell(L, L * 0.85, 0.04, 1.5), 0, 0.8)
    elif cid == "ek_thrust":   # clean through; 180 ms in
        o = sword(L, r, 0.18, 1.0, 1.25, 1.0 * fit(shape(take(CRASH, 0.2, 0.7, 0.95, 300, 5200), 0.03, 0.05), 0.4), 1.0, 0.7)
    elif cid == "ek_sun":   # the claw on the sun: it swells, and the choir in it rises
        place(o, drawn(L, r, 0.05, 0.6, 1.6), 0, 1.0)
        place(o, voice(L, r, 0.5, (0.5, 0.7), 0.6) * swell(L, L * 0.8, 0.1, 1.2), 0, 0.6)
    elif cid == "ek_throw":   # a piece of its rim flung; 60 ms in
        place(o, level(fire(L, r, 1.0, 1.9)) * swell(L, 0.06, 0.3, 0.8), 0, 1.0)
        place(o, shape(take(COMBUST, 0.35, 0.9, 0.8, 80, 3200), 0.05, 0.08), 0.04, 0.8)
        place(o, choir(L - 0.05, r, 1.0, 0.1, 0.12), 0.05, 0.6)
        o = bare(o, 1.7, 0.8)
    elif cid == "ek_burst":   # it breaks on him, 40 ms in: only fire, it clings and gutters; no bang
        n = L - 0.04; t = np.arange(N(n)) / SR
        f = level(fire(n, r, 0.95, 1.9)) * np.exp(-np.maximum(t - 0.05, 0) / 0.13) * (1 + 0.6 * np.sin(2 * np.pi * (23 * t - 9 * t ** 2)))   # the flutter of a flame torn apart
        place(o, f, 0.04, 1.3); place(o, choir(n, r, 1.25, 0.05, 0.16), 0.04, 0.8)
        place(o, mass(n, 0.7), 0.04, 0.3); place(o, bite(0.6, 1.7), 0.04, 0.5)
        o = bare(o, 1.8, 0.8)
    elif cid == "ek_pour":   # the sun goes down into the sword, and the blade takes: at 270 ms
        place(o, drawn(0.27, r, 0.02, 1.0, 1.4), 0, 0.9)
        place(o, shape(take(COMBUST, 0.35, 1.0, 0.6, 70, 3600), 0.06, 0.1), 0.27, 1.0)
        place(o, level(fire(L - 0.27, r, 0.6)) * swell(L - 0.27, 0.03, 0.3), 0.27, 0.8)
        place(o, hum(L - 0.27, r, 1.1) * swell(L - 0.27, 0.05, 0.3), 0.27, 0.7)
        o = bare(o, 1.6, 0.85)
    elif cid == "ek_fall":   # the night brought down. All sound is drawn away, a tenth of a second of nothing, then the blow; 400 ms in
        t = 0.4
        place(o, drawn(t - 0.1, r, 0.012, 0.9, 1.4), 0, 0.55)
        n = L - t; q = np.arange(N(n)) / SR
        x = 1.0 * mass(n, 1.9); place(x, slabs(n, 1.6), 0.02, 0.5); place(x, suit(1.4), 0, 0.6)
        roar = level(fire(n, r, 0.5, 1.7)) * np.minimum(q / 0.06, 1) * np.exp(-np.maximum(q - 0.4, 0) / 0.24)
        many = level(hum(n, r, 0.5) + 0.8 * hum(n, r, 0.707, 2.0) + 0.6 * hum(n, r, 1.0, 4.0)) * np.minimum(q / 0.015, 1) * np.exp(-np.maximum(q - 0.55, 0) / 0.28)   # the whole choir, a bitter interval
        place(x, roar, 0, 1.5); place(x, many, 0, 1.5)
        x = strike(bare(x, 1.7, 0.8), bite(1.7, 0.75), 0.0, 1.9, 0.6)
        place(o, np.tanh(1.5 * x / np.abs(x).max()), t, 1.0)
    elif cid == "ek_return":   # the sun climbs back onto the collar
        place(o, hum(L, r, 0.95) * swell(L, 0.12, 0.3), 0, 0.8)
        place(o, shape(take(COMBUST, 0.38, 0.9, 1.0, 120, 4200), 0.04, 0.07), 0.08, 0.7)
        place(o, fire(L, r, 1.0) * swell(L, 0.12, 0.3), 0, 0.5)
    elif cid == "ek_hurt":
        place(o, suit(0.9), 0, 0.8)
        place(o, voice(L, r, 1.9, (1.0, 0.7)) * swell(L, 0.012, L * 0.7), 0, 0.9)
    elif cid == "ek_groan":   # Break: flung upright, the sword bites (0.52), the knee follows (0.62), the sun gutters
        place(o, voice(0.75, r, 0.6, (0.85, 0.5), 1.2) * swell(0.75, 0.02, 0.45), 0, 1.0)
        place(o, suit(1.2), 0.5, 0.8); place(o, scrape(0.18, r, 0.8) * swell(0.18, 0.01, 0.12), 0.5, 0.6)
        place(o, slabs(L - 0.6), 0.6, 0.6); place(o, mass(L - 0.6, 1.1), 0.6, 0.8)
        place(o, take(BLOWN, 1.3, 1.9, 0.8, 200, 5000, 0.02, 0.2), 0.66, 0.4)
        o = bare(o, 1.9, 0.7)
    elif cid == "ek_rise":   # light goes into the collar, the sun catches (0.1), the blade comes out of the stone (0.44), its point comes down on the stones (0.7)
        place(o, shape(take(COMBUST, 0.38, 0.9, 1.0, 120, 4200), 0.05, 0.08), 0.08, 0.7); place(o, slabs(0.4, 0.8), 0.43, 0.5); place(o, bite(0.6, 0.9), 0.68, 0.45); place(o, mass(L - 0.68, 0.6), 0.68, 0.4)
        place(o, voice(0.7, r, 0.8, (0.6, 0.85)) * swell(0.7, 0.45, 0.15), 0, 0.9)
        place(o, scrape(0.25, r, 0.95) * swell(0.25, 0.03, 0.12), 0.38, 0.8); place(o, suit(0.7), 0.47, 0.5)
        place(o, fire(L - 0.45, r, 0.9) * swell(L - 0.45, 0.05, 0.25), 0.45, 0.5)
    elif cid == "ek_death":   # the cry, then the sword and the knee (0.42, 0.49)
        place(o, voice(1.0, r, 0.5, (0.95, 0.45), 1.3) * swell(1.0, 0.015, 0.6), 0, 1.0)
        place(o, bite(0.9, 0.8), 0.42, 0.6); place(o, suit(1.3), 0.42, 0.8); place(o, slabs(L - 0.49), 0.49, 0.6); place(o, mass(L - 0.49, 1.1), 0.49, 0.8)
        o = bare(o, 1.7, 0.75)
    elif cid == "ek_out":   # the eclipse swells over him and begins to pull
        place(o, drawn(L, r, 0.02, 0.62, 1.8), 0, 1.0); place(o, voice(L, r, 0.6, (0.8, 1.0), 1.2) * swell(L, L * 0.8, 0.05, 1.2), 0, 0.6)
    elif cid == "ek_eaten":   # plate wound into the hole: it is bent thinner and thinner, higher and higher, the sword last (0.4); it shuts, a bead of fire snaps; what is left is a man's last breath
        t = 0.67
        for k in range(7): u = k / 7; place(o, shape(take(CRASH, 0.2 * k, 0.5 + 0.2 * k, 0.55 + 0.95 * u, 200, 5200, 0.002), 0.05, 0.05, 0.004), t * 0.86 * u ** 0.75, 0.7 - 0.35 * u)
        place(o, level(fit(bend(take(CONCRETE, 2.45, 2.95, 1.0, 200, 5200, 0.02, 0.05), 0.5, 1.5), t)) * grain(t, r, 14, 60, 0.8) * swell(t, t * 0.8, 0.03, 1.1), 0, 0.7)
        place(o, scrape(0.2, r, 1.0) * swell(0.2, 0.08, 0.06), t * 0.62, 0.7)
        place(o, drawn(t, r, 0.01, 0.9, 1.5), 0, 1.1)
        place(o, shape(take(COMBUST, 0.38, 0.8, 1.4, 300, 6000), 0.015, 0.03), t + 0.06, 0.5)
        place(o, take(GASP, 0.62, 1.5, 0.9, 200, 5000, 0.03, 0.3), t + 0.14, 0.75)
        o = bare(o, 1.6, 0.8)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    if cid in ("ek_gather", "ek_coil", "ek_draw", "ek_swallow", "ek_sun", "ek_return", "ek_leap", "ek_hurt"): o = bare(o, 2.4, 0.6)   # low and soft ones: opened up for a phone
    return o


if __name__ == "__main__":
    sys.exit(main("eclipsed", "eclipsed_cues.json", build, {"ek_cut", "ek_pierce", "ek_rend", "ek_thrust", "ek_burst", "ek_fall"},
                  {"ek_gather", "ek_leap", "ek_coil", "ek_land", "ek_draw", "ek_return", "ek_hurt"}))
