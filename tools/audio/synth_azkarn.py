#!/usr/bin/env python3
"""Sounds of Azkarn, Keeper of the Dead Hour, the boss of 4-5. He is a clock that will not go on. His mark is the hour: a funeral bell far under the ground, choked by a hand before it can ring.
His throat is an old man's, burnt dry, with a slow fire in it. His scythe is hot iron dragged through stone and fire, never clean steel; his ring is a wheel of thick flame. No ringing, no ticking,
no knock of wood: a blow is a mass that opens over some 10 ms and is let go. Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_azkarn.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/azkarn_cues.json
"""
import sys

import numpy as np
from beast_kit import N, SR, back, band, bare, bloom, edge, fit, grain, level, main, noise, place, shape, swell, take, throat, tilt, torn, under, weight

BELL, TOLL, LOWBELL, TURN = 530914, 595492, 62964, 714571
GROAN, OLD, DYING, GASP, ROAR = 414136, 594010, 276577, 798649, 85568
WHOOSH, FIREBALL, BURST, TORCH, SNUFF, WALL, BREATH = 244926, 267887, 539972, 249809, 491178, 186932, 157616
KNIFE, SHARDS, GRIND, QUAKE, DEBRIS, RIP, GUT = 207843, 202877, 347149, 222521, 703247, 522168, 530919
AIR, SUCK, IMPLODE, BOOM, OTHER, BOLT, HOLE, MIRROR = 475135, 453850, 693655, 825864, 814046, 840628, 568574, 701710
AXE, CHOP, STAB, FLESH, CARCASS, ICE, PANE, WHIP, DEEP, ENERGY = 147290, 189218, 385966, 530919, 234236, 268862, 721363, 529925, 441593, 886841
t_ = lambda L: np.arange(N(L)) / SR


def bit(rec, a, L, pitch=1.0, lo=40, hi=8000, attack=0.006, hold=None, tau=0.1):
    """L seconds of a recording from second a, levelled; with `hold`, held and then let go."""
    x = fit(take(rec, a, a + L * pitch + 0.03, pitch, lo, hi, attack, 0.03), L)
    return level(shape(x, hold, tau, attack) if hold is not None else x)


def toll(L=0.6, pitch=0.62, hold=0.10, tau=0.10, size=1.0):
    """The hour: the bell slowed to the floor of its voice, a breath of fire on it, and a hand laid on the bronze. The front is rounded, so nothing knocks."""
    a = bit(BELL, 0.09, L, pitch, 45, 1500, 0.012, hold, tau) + 0.55 * bit(TOLL, 0.05, L, pitch * 0.72, 60, 1900, 0.014, hold * 0.8, tau) + 0.4 * bit(LOWBELL, 0.05, L, pitch * 0.5, 60, 1300, 0.02, hold, tau * 1.1)
    b = 0.7 * bit(BOOM, 0.0, L, 0.8, 38, 420, 0.012, 0.05 * size, 0.09 * size) + 0.25 * bit(BURST, 0.0, L, 0.6, 200, 3500, 0.01, 0.03, 0.06)
    return np.tanh(1.7 * (a + b)) * 0.6


def fire(L, a=1.0, pitch=0.62, hi=5200):
    x = bit(WALL, a, L, pitch, 70, hi, 0.02) + 0.8 * bit(BREATH, 0.2 + 0.3 * a, L, pitch, 100, hi, 0.02) + 0.5 * bit(TORCH, 1.0, L, 0.7, 60, 2600, 0.02)
    return level(x)


def iron(L, a=0.42, pitch=0.42):
    """Hot iron through stone: a knife's long drag slowed until it groans, grit in it."""
    return level(bit(KNIFE, a, L, pitch, 260, 6500, 0.006) + 0.8 * bit(GRIND, 0.3, L, 0.6, 130, 4200, 0.01) + 0.35 * bit(SHARDS, 0.4, L, 0.5, 300, 4200, 0.01))


def old(L, r, a=0.0, pitch=(0.62, 0.5), burn=0.5, deep=1.0):
    """His throat: a dead scholar's groan, burnt; a dragon's last breath under it, and fire where the voice should be wet."""
    p, q = pitch; x = level(throat(GROAN, 2.7 + a, L, r, (p, q), 0.45, 70, 2800, (14, 40), 2.6)) + 0.8 * level(throat(DYING, 0.4 + a, L, r, (p * 1.1, q), 0.6, 50, 2400, (12, 30), 2.8)) + 0.5 * level(throat(OLD, 0.0, L, r, (p * 0.8, q * 0.7), 0.4, 80, 2600, (18, 44), 2.4))
    x = level(x) + deep * 0.7 * level(under(L, r, 36, 0.8, 0.5)) + burn * 0.5 * level(band(noise(L, r), 700, 4200) * grain(L, r, 30, 110, 0.97))
    return np.tanh(1.5 * level(x, 0.4)) * 0.9


def mass(L, size=1.0): return np.tanh(2.4 * (bit(BOOM, 0.0, L, 0.62, 36, 700, 0.008, 0.10 * size, 0.12 * size) + 0.8 * bit(OTHER, 0.0, L, 0.62, 50, 1500, 0.01, 0.08 * size, 0.12 * size))) * 0.6


def front(size=1.0, pitch=1.0):
    """What is heard first of a blow: fire torn open, 60 ms wide, that falls."""
    L = 0.36; return np.tanh(2.2 * (bit(BURST, 0.0, L, 0.72 * pitch, 160, 9000, 0.004, 0.04 * size, 0.06 * size) + 0.8 * bit(BOLT, 0.45, L, 0.7 * pitch, 200, 8500, 0.006, 0.035 * size, 0.055 * size) + 0.7 * bit(RIP, 0.0, L, 0.5 * pitch, 180, 7000, 0.005, 0.05 * size, 0.06 * size))) * 0.55


def drawn(L, end=0.012, pitch=0.7):
    x = level(back(bit(IMPLODE, 0.3, L, pitch, 70, 4200))) + bit(SUCK, 0.4, L, pitch, 150, 5500) + 0.6 * level(back(fire(L, 0.6)))
    return level(x) * swell(L, max(0.02, L - end), end, 1.9)


def swing(at, r, pitch=0.8, power=2.0):
    """The scythe on its way: wind and flame that lean on the ear and are gone the moment it bites."""
    x = 0.8 * bit(AIR, 0.0, at, pitch, 110, 4200, 0.01) + bit(WHOOSH, 0.05, at, 1.0 * pitch, 90, 5200, 0.01) + 0.5 * bit(FIREBALL, 0.0, at, pitch, 90, 5000, 0.01)
    return level(x) * swell(at, at * 0.94, 0.012, power)


def cut(L, r, at, size=1.0, body=None, pitch=1.0, lead=1.0, ghost=0.4, tail=0.12):
    """A blow of his: the swing, a blink, then fire tears, the mass leans in, `body` is what it goes through; dry after some 0.3 s."""
    o = np.zeros(N(L)); place(o, swing(at - 0.006, r, 0.8 * pitch), 0, lead); B = L - at; b = np.zeros(N(B)); place(b, mass(B, size), 0.0, 1.1); place(b, front(0.8 + 0.3 * size, pitch), 0.0, 1.5)
    if body is not None: place(b, fit(body, B), 0.0, 1.0)
    place(b, bloom(old(B, r, 0.4, (0.7, 0.45)), 0.03, 0.08, tail), 0.02, ghost); place(o, b, at)
    return np.tanh(1.5 * o / max(1e-6, float(np.abs(o).max())))


def shear(L=0.09, pitch=1.0):
    """The very edge going through: air parted in 20 ms, falling, bright and dry."""
    x = bit(KNIFE, 0.42, L, 1.5 * pitch, 1500, 11000, 0.0006) + 0.7 * bit(AIR, 0.10, L, 1.9 * pitch, 1800, 10000, 0.0006); return level(x) * np.exp(-t_(L) / (0.022 / pitch))


def heavy(L, size=1.0, pitch=1.0):
    """The whole scythe behind it: a deep push of 0.2 to 0.35 s, driven so that a phone speaks it too."""
    a = level(weight(L, 1.5 * size, 0.07, 0.07)); b = level(bit(DEEP, 0.0, L, 0.8 * pitch, 40, 900, 0.004, 0.09 * size, 0.08 * size)); return np.tanh(2.6 * (a + 0.8 * b + 0.5 * mass(L, size))) * 0.6


# What each of his five moves cuts with: (pitch of the edge, how the steel's own body sounds, size)
def flavour(kind, L, r):
    k = min(L, 0.5); g = lambda x: fit(x, L)
    if kind == "razor": return 1.18, g(level(fit(shear(0.16, 0.55), k)) + 0.7 * bit(RIP, 0.0, k, 1.15, 700, 9000, 0.001, 0.05, 0.05)), 0.8                                   # thin: cloth and light laid open in one line
    if kind == "hook": return 0.92, g(1.1 * bit(STAB, 0.0, k, 0.8, 120, 7000, 0.001, 0.06, 0.06) + 0.9 * bit(FLESH, 0.0, k, 0.8, 140, 5500, 0.002, 0.10, 0.08)), 1.1          # it goes in, and holds
    if kind == "ice": return 1.32, g(1.1 * bit(ICE, 1.0, k, 1.0, 500, 10000, 0.001, 0.06, 0.07) + 0.9 * bit(PANE, 0.0, k, 0.75, 900, 9000, 0.001, 0.05, 0.06)), 0.9          # a cut that had gone cold: brittle
    if kind == "iron": return 0.74, g(1.1 * bit(CHOP, 0.0, k, 0.7, 120, 6500, 0.001, 0.07, 0.07) + 0.9 * iron(k, 0.42, 0.6) * swell(k, 0.003, k * 0.6)), 1.4                       # the bare scythe out of the dark
    if kind == "giant": return 0.56, g(1.0 * bit(AXE, 0.0, k, 0.5, 90, 5200, 0.002, 0.10, 0.09) + 1.0 * bit(BOLT, 0.45, k, 0.42, 80, 5200, 0.003, 0.08, 0.08)), 2.0                 # as large as the arena
    raise KeyError(kind)


def dull(x, f=3400.0, keep=0.22):
    """Takes the glare off: above f it falls away to `keep`, so the edge stays hard but does not sting."""
    w = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) * np.interp(np.log2(np.maximum(w, 1.0)), np.log2([f * 0.6, f, f * 2.0, 16000]), [1.0, 0.75, keep, keep * 0.4]), len(x))


def glide(L, pitch=1.0, length=0.11):
    """The blade passing THROUGH: one smooth stroke that starts at once and runs down from bright to dark, as a sharp knife through something firm. No clash, no grain."""
    x = level(bit(RIP, 0.07, L, 1.1 * pitch, 700, 7500, 0.002)) + 0.8 * level(bit(FLESH, 0.70, L, 0.9 * pitch, 900, 7500, 0.002)) + 0.5 * level(bit(AIR, 0.10, L, 1.7 * pitch, 900, 7000, 0.002))
    t = t_(L); k = np.clip(t / length, 0, 1); top = dull(x, 4200 * pitch ** 0.5, 0.18); mid = dull(x, 1900 * pitch ** 0.5, 0.06); low = dull(x, 900 * pitch ** 0.5, 0.03)
    y = top * np.clip(1 - 2 * k, 0, 1) + mid * (1 - np.abs(2 * k - 1)) + 1.3 * low * np.clip(2 * k - 1, 0, 1)
    w = N(0.012); env = np.sqrt(np.convolve(y ** 2, np.ones(w) / w, "same")); y = y / (env + 0.12 * env.max() + 1e-9)   # evened out: nothing in it catches
    return level(y) * np.minimum(1.0, t / 0.004) * np.where(t < length, 1 - 0.55 * k, 0.45 * np.exp(-(t - length) / 0.045))


def halves(L, size=1.0, pitch=1.0):
    """What was one thing is two: the short full `thup` of the blade coming out on the other side, then the halves slipping apart."""
    x = 1.0 * level(bit(STAB, 0.225, L, 0.72 * pitch, 70, 2600, 0.003, 0.05 * size, 0.05 * size)) + 0.8 * level(bit(CHOP, 0.31, L, 0.72 * pitch, 60, 2200, 0.003, 0.06 * size, 0.06 * size))
    y = bit(FLESH, 0.10, L, 0.62 * pitch, 140, 2600, 0.03) * np.exp(-np.maximum(t_(L) - 0.05, 0) / (0.07 * size)); return x + 0.35 * level(y)


def hew(L, r, at, kind, size=1.0, body=None, lead=1.0, tail=0.12, ghost=0.2):
    """A cut that goes clean through: the swing leans into it without a gap, the blade glides (some 0.1 s), and only as it leaves do the two halves and the whole weight of the scythe drop."""
    pitch, own, s = flavour(kind, L - at, r); s *= size; B = L - at; o = np.zeros(N(L)); b = np.zeros(N(B)); t = t_(B); g = 0.135 + 0.045 * min(s, 2.4) / 2.4; d = 0.062 + 0.014 * min(s, 2.4)
    place(o, swing(at + 0.004, r, 0.62 + 0.34 * pitch, 2.6), 0, 0.9 * lead); p = 0.75 + 0.3 * (pitch - 0.56)
    place(b, heavy(B - d, 0.95 * s), d, 1.25); place(b, halves(B - d, 0.65 + 0.22 * s, p), d, 1.75)
    if body is not None: place(b, fit(body, B) * np.clip((t - d - 0.03) / 0.08, 0, 1), 0.0, 0.22)
    place(b, bloom(old(B, r, 0.4, (0.7, 0.45)), 0.05, 0.08, tail), 0.05, ghost); b *= 1 - 0.6 * np.exp(-((t - 0.03) / 0.03) ** 2)
    place(b, glide(B, p, g) * (1 - 0.35 * np.clip((t - d) / 0.01, 0, 1)), 0.0, 1.8); place(b, dull(own, 2800, 0.12), 0.0, 0.26); place(b, dull(edge(min(B, 0.3), 0.6, 0.95), 2600, 0.12), 0.0, 0.14)
    place(o, b, at); return np.tanh(1.25 * o / max(1e-6, float(np.abs(o).max())))


def rubble(L, size=1.0): return shape(fit(take(DEBRIS, 0.05, 0.05 + L * 0.5, 0.5, 90, 2600, 0.03, 0.25), L), 0.14 * size, 0.18 * size, 0.03)
def crack(L, size=1.0): return np.tanh(1.8 * (bit(BOLT, 0.45, L, 0.45, 60, 5000, 0.006, 0.10 * size, 0.12 * size) + 0.7 * bit(QUAKE, 0.3, L, 0.5, 100, 3800, 0.02, 0.10 * size, 0.12 * size))) * 0.5
def rent(L, pitch=0.5, hold=0.09): return level(bit(RIP, 0.0, L, pitch, 120, 5200, 0.004, hold, 0.08) + 0.7 * bit(GUT, 0.0, L, pitch, 120, 4500, 0.006, hold, 0.08))


def wheel(L, r, rate=(9, 16), a=1.2):
    """The ring at speed: thick flame that comes round and round, grinding where it touches."""
    t = t_(L); ph = np.cumsum(np.linspace(rate[0], rate[1], N(L))) / SR; g = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * ph)) ** 2
    return level(fire(L, a, 0.7) * g + 0.55 * iron(L, 1.5, 0.5) * (1.25 - g) + 0.4 * bit(WHOOSH, 0.3, L, 0.7, 40, 900, 0.02) * g)


def strain(L, r, a=0.5, up=1.3):
    """Light under tension: fibres that creak and burn, thicker and higher as it tightens; hoarse, never a string's note."""
    t = np.linspace(0, 1, N(L)); g = level(bit(RIP, a * 0.2, L, 0.24 * up, 140, 3600, 0.02)); w = grain(L, r, 26, 26 + 50 * up, 0.95); return level(g * w * (0.4 + 0.6 * t) + 0.5 * iron(L, 3.0, 0.3 * up) * w + 0.35 * fire(L, a, 0.6 * up))


def whirl(L, r):
    """The scythe goes round him once: wind that comes by twice, lower, then close."""
    t = t_(L) / L; g = np.exp(-((t - 0.28) / 0.13) ** 2) * 0.7 + np.exp(-((t - 0.80) / 0.15) ** 2); return level((bit(WHOOSH, 0.05, L, 0.8, 80, 4200, 0.02) + 0.7 * bit(AIR, 0.0, L, 0.6, 90, 3600, 0.02) + 0.5 * fire(L, 0.4, 0.6)) * g)


def lub(L, size=1.0):
    """A beat of the heart that keeps the hour: only the push of it, soft in front, no skin of a drum."""
    return np.tanh(2.0 * (bit(BOOM, 0.0, L, 0.42, 32, 210, 0.022, 0.05 * size, 0.07 * size) + 0.35 * bit(HOLE, 0.5, L, 0.6, 50, 500, 0.02, 0.05, 0.06))) * 0.55


def build(cid: str, L: float, r: np.random.Generator) -> np.ndarray:
    o = np.zeros(N(L)); full = lambda x, g=1.0, at=0.0: place(o, x, at, g)
    # --- his states
    if cid == "az_wake": full(old(L, r, 0.2, (0.5, 0.44), 0.8, 0.8) * swell(L, L * 0.45, L * 0.5), 0.9); full(fire(L, 0.8, 0.5) * swell(L, L * 0.6, L * 0.35), 0.4)
    elif cid == "az_hurt": full(torn(old(L, r, 0.3, (0.85, 0.55)), L, r, 0.6, 0.3, 0.9, 0.15, 0.45) * swell(L, 0.01, L * 0.7), 1.0); full(front(0.7, 0.9), 0.8); full(mass(L, 0.6), 0.5)
    elif cid == "az_stagger":      # the hand slips off the clock: the held hours run out one over the other, faster, as he hangs
        full(torn(old(0.8, r, 0.0, (0.8, 0.42)), 0.8, r, 0.4, 0.3, 1.0, 0.2, 0.45) * swell(0.8, 0.015, 0.5), 1.1); full(front(1.0, 0.8), 1.0); full(mass(0.7, 1.4), 1.0)
        full(wheel(L - 0.3, r, (5, 22)) * swell(L - 0.3, 0.3, 0.35), 0.7, 0.3); [full(toll(0.4, 0.62 + 0.03 * i, 0.05, 0.06), 0.55 - 0.04 * i, 0.34 + 0.52 * (1 - 0.82 ** i) / 0.6) for i in range(6)]
    elif cid == "az_rise": full(back(wheel(0.42, r, (18, 5))) * swell(0.42, 0.38, 0.01, 1.5), 0.8); full(toll(L - 0.42, 0.56, 0.14, 0.12, 1.3), 1.4, 0.42); full(old(L - 0.36, r, 0.5, (0.55, 0.7)) * swell(L - 0.36, 0.1, 0.35), 0.9, 0.36)
    elif cid == "az_death":        # the ring burns down like a fuse, the hours toll slower, the real sun opens in him, and at last the hour is let go
        full(fire(2.5, 0.4, 0.55) * swell(2.5, 0.1, 1.3), 0.45); [full(toll(0.9, 0.62 - 0.035 * i, 0.12 + 0.02 * i, 0.12 + 0.03 * i, 1.0 + 0.1 * i), 1.0, t) for i, t in enumerate((0.06, 0.62, 1.26, 2.0))]
        full(old(1.5, r, 0.1, (0.66, 0.4), 0.7) * swell(1.5, 0.05, 0.9), 0.9, 0.12); full(drawn(0.62, 0.01, 0.55), 0.9, 1.92); full(mass(1.2, 2.2), 1.2, 2.56); full(fire(1.4, 0.2, 0.5) * swell(1.4, 0.02, 1.2, 1.4), 0.9, 2.56); full(front(1.3, 0.7), 1.2, 2.55)
        full(bit(BELL, 0.09, L - 2.6, 0.5, 45, 1200, 0.03) * np.exp(-t_(L - 2.6) / 0.5), 1.0, 2.6); full(old(1.0, r, 0.8, (0.5, 0.36), 0.9, 0.3) * swell(1.0, 0.3, 0.6), 0.45, 2.8)
    # --- the hours
    elif cid == "toll": full(toll(L), 1.0)
    elif cid == "toll_low": full(toll(L, 0.5, 0.14, 0.13, 1.4), 1.0)
    elif cid == "toll_quick": full(toll(L, 0.68, 0.05, 0.06, 0.8), 1.0)
    # --- 1 A Missed Beat
    elif cid == "miss_gone": full(drawn(0.16, 0.006, 0.9), 0.9); full(mass(0.4, 0.7), 0.9, 0.15); full(rubble(L - 0.18, 0.5), 0.6, 0.17); full(bit(HOLE, 0.5, L - 0.16, 0.7, 60, 2200, 0.02) * swell(L - 0.16, 0.05, 0.3), 0.5, 0.16)
    elif cid == "miss_open": b = 1.2 * rent(0.6, 0.42, 0.12); place(b, crack(0.6, 1.0), 0, 0.7); place(b, iron(0.45, 0.42, 0.4) * swell(0.45, 0.006, 0.38), 0.01, 0.8); o = hew(L, r, 0.08, "razor", 1.3, b); place(o, toll(0.6, 0.5, 0.12, 0.12, 1.2), 0.09, 0.7)
    elif cid == "miss_rip": b = 1.1 * rent(0.6, 0.45, 0.12); place(b, iron(0.4, 3.2, 0.4) * swell(0.4, 0.005, 0.36), 0, 0.8); o = hew(L, r, 0.30, "razor", 1.7, b); place(o, iron(0.18, 1.5, 0.5) * swell(0.18, 0.17, 0.008, 1.5), 0.12, 0.9); place(o, back(old(0.5, r, 0.6, (0.6, 0.45))) * swell(0.5, 0.46, 0.02, 1.4), 0.40, 0.4)
    elif cid == "miss_home": full(back(rubble(0.24, 0.8)) * swell(0.24, 0.22, 0.01, 1.4), 0.9); full(mass(L - 0.23, 0.6), 0.7, 0.23); full(fire(L - 0.23, 0.5, 0.6) * swell(L - 0.23, 0.01, 0.2), 0.4, 0.23)
    # --- 2 Winding the Light
    elif cid == "wind_throw": b = 1.0 * rent(0.5, 0.52, 0.08); place(b, iron(0.4, 0.42, 0.5) * swell(0.4, 0.006, 0.34), 0, 0.9); o = hew(L, r, 0.30, "hook", 1.1, b); place(o, strain(0.6, r, 0.5, 0.9) * swell(0.6, 0.25, 0.25), 0.42, 0.8)
    elif cid == "wind_yank": full(whirl(0.74, r), 1.0); full(strain(0.74, r, 0.7, 1.3) * swell(0.74, 0.68, 0.02, 1.4), 0.7); B = L - 0.75; full(hew(B, r, 0.03, "hook", 1.2), 1.0, 0.72); full(rent(min(B, 0.5), 0.38, 0.12), 0.9, 0.75); full(strain(B, r, 1.2, 0.8) * swell(B, 0.01, B * 0.8), 0.6, 0.76)
    elif cid == "wind_load": full(strain(L, r, 0.6, 1.7) * swell(L, L * 0.93, 0.02, 1.5), 1.0); full(old(L, r, 0.4, (0.5, 0.72), 0.7) * swell(L, L * 0.85, 0.05, 1.3), 0.8)
    elif cid == "wind_snap":
        b = 1.3 * rent(0.8, 0.34, 0.16); place(b, crack(0.8, 1.5), 0.03, 0.9); b = fit(b, 1.3); place(b, rubble(0.9, 1.2), 0.10, 0.6); place(b, fire(0.9, 0.2, 0.6) * swell(0.9, 0.01, 0.8), 0, 0.6); o = hew(L, r, 0.10, "hook", 1.8, b); place(o, whirl(0.3, r) * swell(0.3, 0.02, 0.25), 0.10, 0.7)
    # --- 3 The Frozen Hour
    elif cid == "frost_lay":       # a cut that is stopped: it tears, and is held; what is left goes cold, inwards
        full(swing(0.10, r, 1.0), 1.0); full(glide(0.3, 1.05, 0.15), 1.7, 0.10); full(dull(edge(0.2, 0.6, 0.95), 2600, 0.12), 0.14, 0.10); full(heavy(0.22, 0.6), 0.7, 0.10); full(front(0.5, 1.05), 0.5, 0.10); full(iron(0.2, 0.42, 0.6) * swell(0.2, 0.006, 0.17), 0.7, 0.10); full(back(rubble(L - 0.26, 0.6)) * swell(L - 0.26, L - 0.32, 0.02, 1.6), 0.5, 0.26)
    elif cid == "frost_still": full(drawn(0.5, 0.01, 0.5), 1.0); full(toll(L - 0.5, 0.42, 0.12, 0.10, 1.4), 1.1, 0.5)
    elif cid == "frost_fall": full(bit(FIREBALL, 0.0, 0.24, 0.9, 110, 6000, 0.004) * swell(0.24, 0.20, 0.01, 1.2), 0.8); b = 0.9 * rent(0.45, 0.6, 0.06); place(b, iron(0.3, 3.2, 0.6) * swell(0.3, 0.005, 0.26), 0, 0.7); x = hew(L, r, 0.24, "ice", 1.0, b); place(o, x, 0, 1.0); full(toll(0.35, 0.68, 0.05, 0.06, 0.8), 0.5, 0.05)
    elif cid == "frost_crash": b = crack(0.9, 1.7); place(b, rubble(0.9, 1.4), 0.02, 0.8); b = fit(b, 1.2); place(b, rent(0.6, 0.36, 0.13), 0, 0.9); place(b, fire(0.9, 0.1, 0.55) * swell(0.9, 0.015, 0.75), 0.03, 0.6); o = hew(L, r, 0.36, "ice", 2.4, b); place(o, toll(0.9, 0.46, 0.16, 0.16, 1.6), 0.37, 0.9)
    # --- 4 The Lamps
    elif cid == "lamp_give":
        full(old(0.7, r, 0.2, (0.5, 0.62), 0.8) * swell(0.7, 0.2, 0.4), 0.7)
        for i in range(4): full(level(bit(FIREBALL, 0.0, 0.5, 0.7 + 0.06 * i, 110, 4500, 0.02) * swell(0.5, 0.22, 0.25)), 0.6, 0.02 + 0.07 * i); full(toll(0.3, 0.60 - 0.03 * i, 0.05, 0.05, 0.7), 0.55, 0.56 + 0.07 * i)
        full(fire(0.6, 0.8, 0.5) * swell(0.6, 0.15, 0.4), 0.3, 0.7)
    elif cid == "lamp_melt": full(back(fire(L, 0.6, 0.45)) * swell(L, L * 0.5, L * 0.45), 0.8); full(old(L, r, 0.6, (0.46, 0.34), 0.9) * swell(L, L * 0.4, L * 0.5), 0.8)
    elif cid == "lamp_out": full(bit(SNUFF, 0.0, 0.3, 0.8, 120, 5200, 0.004, 0.05, 0.08), 1.0); full(drawn(0.22, 0.008, 0.9), 0.6); full(mass(0.4, 0.6), 0.7, 0.21); full(old(L - 0.16, r, 0.9, (0.44, 0.4), 1.0, 0.4) * swell(L - 0.16, 0.1, 0.2), 0.45, 0.16)
    elif cid == "lamp_reach": b = 1.0 * iron(0.45, 0.42, 0.45) * swell(0.45, 0.006, 0.38); place(b, rent(0.5, 0.48, 0.09), 0, 1.0); o = hew(L, r, 0.34, "iron", 1.0, b)
    elif cid == "lamp_loom": full(old(L, r, 0.1, (0.42, 0.5), 0.9, 1.2) * swell(L, L * 0.8, 0.06, 1.5), 1.0); full(fire(L, 0.3, 0.45) * swell(L, L * 0.9, 0.03, 1.6), 0.6)
    elif cid == "lamp_reap":       # from the stones up through him; then the hand is off the bell: four lights get away
        b = 1.1 * iron(0.6, 0.42, 0.4) * swell(0.6, 0.006, 0.5); place(b, rent(0.6, 0.38, 0.13), 0, 1.0); b = fit(b, 1.4); place(b, crack(0.8, 1.4), 0, 0.8); place(b, rubble(0.8, 1.1), 0.05, 0.5); o = hew(L, r, 0.30, "iron", 1.5, b)
        for i in range(4): place(o, level(bit(FIREBALL, 0.0, 0.7, 0.62 + 0.07 * i, 140, 5200, 0.03) * swell(0.7, 0.12, 0.5)), 0.36 + 0.05 * i, 0.4)
        place(o, bit(BELL, 0.09, L - 0.34, 0.5, 45, 1200, 0.02) * np.exp(-t_(L - 0.34) / 0.38), 0.34, 0.9)
    # --- 5 The Ninetieth Beat
    elif cid == "ring_let":        # it leaves him, turns, and is the sky; the light of the room goes into it
        full(toll(0.6, 0.56, 0.12, 0.12, 1.2), 1.0, 0.06); full(front(0.7, 0.8), 0.7, 0.05); full(wheel(1.0, r, (6, 26)) * swell(1.0, 0.85, 0.05, 1.3), 0.8, 0.06); full(drawn(0.6, 0.01, 0.45), 1.0, 0.44); full(mass(0.9, 2.4), 1.3, 1.04); full(fire(L - 1.04, 0.1, 0.42) * swell(L - 1.04, 0.05, L - 1.2, 1.3), 0.9, 1.04); full(old(0.9, r, 0.0, (0.4, 0.34), 0.6, 1.4) * swell(0.9, 0.3, 0.5), 0.8, 1.1)
    elif cid == "heart": full(lub(0.30, 1.0), 1.0); full(lub(L - 0.20, 0.7), 0.7, 0.20)
    elif cid in ("beat_fall", "beat_back"):      # the swing of the great weight; the beat itself is the blow
        v = cid == "beat_fall"; b = (0.9 if v else 1.0) * iron(0.5, 0.42 if v else 3.2, 0.36) * swell(0.5, 0.006, 0.42); place(b, rent(0.5, 0.40 if v else 0.46, 0.09), 0, 0.9); o = hew(L, r, 0.30, "giant", 1.0, b); place(o, lub(0.5, 1.5), 0.29, 1.3); place(o, lub(0.28, 0.8), 0.04, 0.7)
    elif cid == "heart_stop": full(lub(0.32, 1.2), 1.0); full(back(fire(0.5, 0.2, 0.5)) * swell(0.5, 0.03, 0.42), 0.8, 0.02); full(drawn(0.42, 0.01, 0.42), 0.8, 0.10); full(bit(HOLE, 0.5, L - 0.5, 0.6, 50, 1400, 0.05) * swell(L - 0.5, 0.1, L - 0.7), 0.22, 0.5)
    elif cid == "eclipse_split":   # one stroke through all of it: day falls in, the black glass of the sun comes down, and the bell, let go once
        full(swing(0.145, r, 0.7, 2.2), 1.2); H = 0.17; full(hew(1.0, r, 0.02, "giant", 1.6), 2.2, H - 0.02); full(front(1.7, 0.7), 1.7, H); full(mass(1.1, 2.6), 1.4, H + .005); full(crack(1.0, 1.9), 1.0, H); full(iron(0.6, 0.42, 0.4) * swell(0.6, 0.006, 0.5), 0.9, H); full(rent(0.7, 0.34, 0.16), 0.8, H); full(fire(L - H - .01, 0.0, 0.55) * swell(L - H - .01, 0.02, 1.3), 0.7, H + .01)
        full(shape(take(MIRROR, 0.0, 1.0, 0.45, 250, 3800, 0.02), 0.2, 0.2), 0.45, H + .30); full(torn(old(1.2, r, 0.0, (0.75, 0.4)), 1.2, r, 0.4, 0.3, 1.2, 0.2, 0.45) * swell(1.2, 0.02, 0.9), 0.8, H + .03); full(bit(BELL, 0.09, L - H - .03, 0.46, 45, 1100, 0.012) * np.exp(-t_(L - H - .03) / 0.42), 1.2, H + .03); full(rubble(1.0, 1.4), 0.5, H + .30)
    else: raise KeyError(cid)
    return bare(o, *OPEN.get(cid, (1.45, 0.9)))


OPEN = {"az_wake": (1.8, 0.7), "toll": (1.7, 0.85), "toll_quick": (1.8, 0.8), "toll_low": (1.7, 0.85), "lamp_melt": (1.7, 0.75), "wind_load": (1.6, 0.8), "heart": (1.6, 1.0), "lamp_loom": (1.6, 0.85)}
LOUD = {"az_death", "miss_rip", "wind_snap", "frost_crash", "lamp_reap", "ring_let", "eclipse_split"}
SOFT = {"az_wake", "toll", "toll_quick", "lamp_melt", "lamp_out", "heart", "heart_stop", "miss_home", "frost_lay"}
if __name__ == "__main__": sys.exit(main("azkarn", "azkarn_cues.json", build, LOUD, SOFT))
