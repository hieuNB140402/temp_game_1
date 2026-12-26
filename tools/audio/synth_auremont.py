#!/usr/bin/env python3
"""Sounds of King Auremont, The Sleepless King, phase 3 of 5-5. None of the other enemies' blows here (air, tear, boom): a king has a cathedral, so an ORGAN and a WAR HORN give his orders,
and every move is made of one thing of its own (the owner, 2026-12-26: unlike the other enemies):
  Royal Decree         the horn, and a mass of iron as large as a ship that settles
  The Hand             iron at white heat put into water: a sear and a gush of steam
  Tribute              a castle gate, its bars and its slam; gold coins pouring away from the hero
  The Ash Throne       stone slabs; each tap of his finger is a slab let fall and one note of the organ, lower every time; a geyser stands up
  Two Nights           the sun is the horn, the moon the ice of a lake that breaks from shore to shore
  The Sun Never Sets   a volcano; the lash is dry lightning; the eclipse an organ whose bellows run out
His throat is hardly heard. The real dawn is the one soft thing: the organ, for once at peace, and far voices breathing out.
Recordings: art_src/enemy_auremont/sound/README.md; tools: beast_kit.py, some of synth_azkarn.py's and synth_syzareth.py's.

  python3 tools/audio/synth_auremont.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/auremont_cues.json
"""
import sys

import numpy as np
from beast_kit import N, SR, back, band, fit, grain, level, main, place, recording, shape, swell, take, throat
from synth_azkarn import bit, dull, lub, rubble, t_
from synth_syzareth import coldstone, roar, voice

FURNACE, FLAME, COMBUST, TORCH, SNUFF, EMBER = 186932, 431174, 412558, 249809, 491178, 157616
METAL, CRASH, HARNESS, SCRAPE, PLATE = 166118, 178202, 443746, 530075, 332058
STONE, GRIND, QUAKE, FALLS, COLLAPSE, BLOCKS = 513694, 347149, 222521, 703247, 712918, 109360
BOOM, OTHER, WORLD, DEEP, BOLT = 825864, 814046, 814057, 441593, 840628
SUCK, IMPLODE, WIND, WHOOSH, WHIP, AIR = 453850, 693655, 567241, 244926, 529925, 475135
MAN, GROAN, GASP, CHOIR, CLOTH, ENERGY = 594010, 414136, 798649, 207809, 596541, 886841
CLUSTER, CHURCH, SHIP, DOOR, SHUT, GATE = 622421, 442541, 653294, 814881, 475313, 336888      # the king's own (art_src/enemy_auremont/sound)
HORN, WARHORN, BASSES, BRAAM, IMPACT = 345830, 679472, 414121, 647712, 592041
SEAR, GUSH, QUENCH, COINS, PURSE, GEYSER = 90143, 675574, 395864, 363089, 733333, 222642
SLAM, TOMB, SLAB, LAKE, STRUCK, FREEZE = 465807, 578491, 844329, 737896, 426852, 613571
YASUR, DRY, CLOSE, CRACK, CHAIN = 176589, 721072, 574412, 347853, 191511
mixd = lambda *p: sum(g * x for g, x in p)


def furnace(L, a=1.0, pitch=0.42, hi=2600):
    """The sun near by: a great fire heard through iron, breathing slowly."""
    t = t_(L); x = bit(FURNACE, a, L, pitch, 45, hi, 0.03) + 0.7 * bit(EMBER, 0.2 + 0.2 * a, L, pitch * 0.9, 60, hi, 0.03) + 0.5 * level(np.tanh(3 * bit(BOOM, 0.05, L, 0.25, 34, 220, 0.05)))
    return level(x) * (0.78 + 0.22 * np.sin(2 * np.pi * 2.3 * t + a))


def flare(L, pitch=0.62, hold=0.08, tau=0.12, hi=7000):
    """Fire that is let out: thick, open within 20 ms, falling."""
    return level(bit(COMBUST, 0.02, L, pitch, 90, hi, 0.012, hold, tau) + 0.9 * bit(FLAME, 0.0, L, pitch, 90, hi, 0.012, hold, tau) + 0.5 * bit(FURNACE, 1.4, L, pitch, 200, hi, 0.012, hold, tau))


def heft(L, size=1.0):
    """The mass of it, leaned in, driven so that a phone speaks it."""
    x = bit(WORLD, 0.05, L, 0.55, 34, 800, 0.012, 0.13 * size, 0.13 * size) + 0.8 * bit(DEEP, 0.0, L, 0.6, 38, 900, 0.010, 0.11 * size, 0.11 * size) + 0.7 * bit(OTHER, 0.0, L, 0.5, 50, 1200, 0.014, 0.10 * size, 0.13 * size)
    return np.tanh(2.6 * x) * 0.6


def tear(L, pitch=0.6, hold=0.05, tau=0.06):
    """The front of a blow: the air burns through, some 60 ms wide."""
    return np.tanh(2.0 * (bit(BOLT, 0.45, L, pitch, 220, 8000, 0.005, hold, tau) + 0.7 * bit(COMBUST, 0.0, L, pitch * 1.25, 400, 9000, 0.004, hold, tau))) * 0.5


def organ(L, pitch=0.5, a=1.7, up=0.012, hold=None, tau=0.09, hi=5200, slide=None):
    """Keys pressed all at once on a massive church organ, brought down until it growls; choked, so nothing hangs in the nave. slide: (from, to), its bellows filling or running out."""
    if slide is None: x = bit(CLUSTER, a, L, pitch, 45, hi, up)
    else:
        n = N(L); sp = np.linspace(slide[0], slide[1], n); q = np.cumsum(sp); src = take(CLUSTER, a, a + q[-1] / SR + 0.1, 1.0, 45, hi, 0.004, 0.02); x = level(np.interp(np.minimum(q, len(src) - 2), np.arange(len(src)), src))
    return x * envelope(L, up, hold, tau)


def envelope(L, up, hold, tau): t = t_(L); return np.minimum(1.0, t / up) * (1.0 if hold is None else np.where(t < hold, 1.0, np.exp(-(t - hold) / tau)))
def chord(L, a=19.5, pitch=1.0, up=0.5, down=0.6): return bit(CHURCH, a, L, pitch, 60, 4600, 0.05) * swell(L, up, down, 1.2)      # a hymn's own chord, held


def horn(L, pitch=0.8, up=0.03, hold=None, tau=0.10, a=0.3, deep=1.0):
    """The war horn: one breath of it, hoarse; under it the contrabasses of a ship's horn."""
    return (level(bit(HORN, 2.0 + a, L, pitch, 90, 5200, 0.01)) + deep * level(bit(BASSES, 0.28 + 0.2 * a, L, 0.9 * pitch, 40, 1800, 0.01)) + 0.5 * level(bit(WARHORN, 15.0 + a, L, pitch, 60, 4200, 0.01))) * envelope(L, up, hold, tau) * 0.6


def hull(L, size=1.0, pitch=0.8):
    """A mass of iron as large as a ship comes to rest: not a bang, a long shove, with its plates groaning."""
    return np.tanh(2.0 * (bit(SHIP, 0.0, L, pitch, 32, 2600, 0.008, 0.16 * size, 0.16 * size) + 0.5 * dull(bit(DOOR, 1.35, L, 0.8 * pitch, 60, 4200, 0.006, 0.12 * size, 0.14 * size), 2600, 0.2))) * 0.6


def steam(L, pitch=0.75, hold=0.10, tau=0.12, big=0.0):
    """White-hot iron goes into water: the sear, there at once, then the gush."""
    return level(bit(SEAR, 0.0, L, pitch, 500, 11000, 0.002, hold, tau) + (0.5 + big) * bit(GUSH, 1.6, L, 0.8 * pitch, 300, 8000, 0.02, hold * (1.5 + big), tau * (1.4 + big)) + 0.5 * bit(QUENCH, 27.2, L, pitch, 150, 6000, 0.004, hold, tau))


def sear(L, at, size=1.0, pitch=0.8):
    """The hand with the sun in it: a hiss that nears, then flesh of iron, steam and a shut furnace door."""
    o = np.zeros(N(L)); place(o, bit(GUSH, 0.6, at, 1.1 * pitch, 900, 9000, 0.01) * swell(at, at * 0.96, 0.006, 2.4), 0, 0.5); B = L - at
    place(o, np.tanh(2.0 * bit(SHUT, 0.12, B, 0.62 * pitch, 40, 5000, 0.004, 0.06 * size, 0.07 * size)) * 0.6, at, 1.5); place(o, steam(B, pitch, 0.06 * size, 0.09 * size, 0.3 * size), at, 0.75); place(o, hull(B, 0.5 * size, 1.0), at, 0.9); return o


def gate(L, size=1.0, pitch=0.7):
    """The gate comes down: its bars go into their stone, and everything it is made of shakes once."""
    o = np.zeros(N(L)); place(o, bit(GATE, 7.05, L, pitch, 60, 6500, 0.002, 0.09 * size, 0.10 * size), 0, 1.0); place(o, np.tanh(2 * bit(SHUT, 0.12, L, 0.5 * pitch / 0.7, 40, 3600, 0.004, 0.08 * size, 0.09 * size)) * 0.6, 0.004, 1.2); place(o, bit(DOOR, 1.38, L, 0.75, 40, 2600, 0.006, 0.10 * size, 0.12 * size), 0.01, 0.8)
    return np.tanh(1.4 * o) * 0.6


def bars(L, a=0.4, pitch=0.6): return dull(bit(GATE, a, L, pitch, 120, 5200, 0.02), 3400, 0.3)      # it runs in its rails
def coins(L, pitch=0.62, a=4.2, down=0.4): return bit(COINS, a, L, pitch, 900, 9500, 0.01) * swell(L, 0.03, min(down, L * 0.8))
def ice(L, which=0, pitch=0.7, hold=0.16, tau=0.16):
    """The lake breaks: a crack that runs away under the whole of it, high first, then deep."""
    r, a = ((LAKE, 23.3), (STRUCK, 14.4), (FREEZE, 34.8), (LAKE, 8.6))[which % 4]; return level(bit(r, a, L, pitch, 45, 9000, 0.002, hold, tau) + 0.6 * bit(STRUCK, 14.4 if which else 9.8, L, 1.3 * pitch, 400, 9000, 0.001, 0.05, 0.08))
def slab(L, size=1.0, pitch=0.7): return np.tanh(1.8 * (bit(SLAM, 0.03, L, pitch, 34, 3200, 0.004, 0.10 * size, 0.10 * size) + 0.5 * bit(TOMB, 6.35, L, pitch, 60, 4200, 0.006, 0.10 * size, 0.10 * size))) * 0.6
def drag(L, a=5.4, pitch=0.6): return level(bit(SLAB, a, L, pitch, 50, 4200, 0.04) + 0.5 * bit(TOMB, 4.6, L, pitch, 60, 3000, 0.04))
def spout(L, size=1.0, pitch=0.8): return bit(GEYSER, 0.45, L, pitch, 70, 6500, 0.03, 0.22 * size, 0.18 * size) + 0.5 * steam(L, 0.7, 0.12 * size, 0.16 * size, 0.4)
def bolt(L, which=0, pitch=0.8, hold=0.07, tau=0.09): r, a = ((DRY, None), (CLOSE, None), (CRACK, None))[which % 3]; return bit(r, onset(r), L, pitch, 60, 11000, 0.0008, hold, tau)
def volcano(L, a=29.0, pitch=0.7): return bit(YASUR, a, L, pitch, 36, 3800, 0.03)


def onset(rec) -> float:
    """Second at which a recording's loudest crack begins."""
    if rec not in _ON: x = np.abs(recording(rec)); w = N(0.01); e = np.convolve(x, np.ones(w) / w, "same"); p = int(e.argmax()); q = e[max(0, p - N(0.4)):p]; k = np.nonzero(q < 0.25 * e[p])[0]; _ON[rec] = max(0.0, (max(0, p - N(0.4)) + (k[-1] if len(k) else 0)) / SR - 0.004)
    return _ON[rec]


_ON: dict = {}


def plates(L, a=0.0, pitch=0.62, lo=90, hi=4200):
    """Heavy plate that slides and settles; dulled, so nothing of it rings."""
    return dull(level(bit(HARNESS, 0.5 + a, L, pitch, lo, hi, 0.008) + 0.7 * bit(SCRAPE, 0.1 + a, L, pitch * 0.9, 200, hi, 0.01)), 2400, 0.12)


def clamp(L, size=1.0):
    """Iron fingers the size of a man shut: the plates go home one over the other, and the weight of the hand behind them."""
    o = np.zeros(N(L)); [place(o, dull(bit(rec, s, L - d, p, 80, 4200, 0.004, 0.05 * size, 0.06 * size), 2000, 0.08), d, g) for rec, s, p, d, g in ((METAL, 0.05, 0.5, 0.0, 1.0), (CRASH, 0.1, 0.42, 0.012, 0.8), (PLATE, 0.02, 0.45, 0.03, 0.6), (METAL, 0.3, 0.4, 0.05, 0.6))]
    place(o, heft(L, 0.8 * size), 0.004, 1.2); place(o, bit(GRIND, 0.4, min(L, 0.4), 0.45, 110, 2600, 0.01, 0.10, 0.08), 0.02, 0.5); return np.tanh(1.5 * o) * 0.6


def crackle(L, r, pitch=0.6, hi=5200): return dull(level(bit(EMBER, 0.6, L, pitch, 300, hi, 0.02) * grain(L, r, 25, 90, 0.95) + 0.5 * bit(TORCH, 0.8, L, 0.8, 200, hi, 0.02)), 3400, 0.25)
def stone(L, a=0.3, pitch=0.5, size=1.0): return np.tanh(1.7 * (bit(QUAKE, a, L, pitch, 70, 3400, 0.012, 0.11 * size, 0.12 * size) + 0.8 * bit(STONE, 0.02, L, pitch, 70, 3000, 0.010, 0.09 * size, 0.10 * size) + 0.6 * bit(BLOCKS, 0.1, L, pitch, 60, 2400, 0.012, 0.12 * size, 0.14 * size))) * 0.5
def pulled(L, end=0.012, pitch=0.6): return level(level(back(bit(IMPLODE, 0.3, L, pitch, 60, 3800))) + bit(SUCK, 0.4, L, pitch, 130, 4600) + 0.7 * level(back(furnace(L, 0.7, 0.6, 4000)))) * swell(L, max(0.02, L - end), end, 1.9)


def breath(L, r, a=0.0, pitch=(0.80, 0.72), press=0.0, warm=0.4):
    """The man inside: low, hoarse, not loud. press: how much he strains."""
    p, q = pitch; x = level(throat(MAN, a, L, r, (p, q), 0.25, 70, 2600, (18, 44), 1.6 + 1.6 * press)) + 0.45 * level(throat(GROAN, 2.7 + a, L, r, (p * 0.85, q * 0.85), 0.3, 70, 2200, (14, 40), 2.0)) + 0.5 * level(fit(take(GASP, 0.2 + a, 0.2 + a + L * 0.9, 0.9, 200, 4200, 0.02, 0.05), L))
    return level(level(x) + warm * furnace(L, 0.4, 0.4, 1200))


def daylight(L, r, up=1.2, down=1.5, full=1.0):
    """It is day: far people breathing out on one open chord, wind over grass that is not there yet, no fire in it."""
    o = np.zeros(N(L)); t = t_(L)
    for p, g, ph in ((0.375, 0.8, 2.2), (0.5, 1.0, 5.0), (0.75, 0.9, 0.0), (1.0, 0.45, 1.7), (1.5, 0.22, 4.4)):      # the fifth and the octave over it: nothing dark
        n = np.arange(N(L)) / SR; src = take(CHOIR, 0.6, 0.6 + min(4.5, L * p + 0.2), 1.0, 120, 4200, 0.3, 0.4); idx = np.mod(n * p + 0.004 * np.sin(2 * np.pi * 0.4 * n + ph), len(src) / SR - 0.01) * SR; o += g * level(np.interp(idx, np.arange(len(src)), src)) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.31 * t + ph))
    w = level(bit(WIND, 0.5, L, 0.5, 200, 2600, 0.4)); return (level(o) * full + 0.35 * w) * swell(L, up, down, 1.3)


def speak(x, k=2.0, low=1.0):
    """Opens it for a phone: what lies over 1.2 kHz k times as strong, the body as it is."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1.0); return np.fft.irfft(np.fft.rfft(x) * np.interp(np.log2(f), np.log2([45, 120, 420, 800, 1600, 3200, 7000, 13000]), [low, low, 1.0, 0.95, k * 0.9, k * 1.35, k * 1.2, k * 0.6]), len(x))


def build(cid: str, L: float, r: np.random.Generator) -> np.ndarray:
    o = np.zeros(N(L)); full = lambda x, g=1.0, at=0.0: place(o, x, at, g)
    # --- his states
    if cid == "wake": full(plates(L, 0.2, 0.55) * swell(L, 0.08, 0.4), 0.6); full(bit(CLOTH, 0.24, L, 0.45, 50, 1800, 0.05) * swell(L, 0.2, 0.4), 0.6); full(organ(L, 0.36, 2.0, 0.25, 0.35, 0.12, 900), 0.7)
    elif cid == "hurt": full(np.tanh(2 * bit(SHUT, 0.12, L, 0.8, 60, 6000, 0.002, 0.04, 0.05)) * 0.6, 1.2); full(organ(L, 0.62, 11.3, 0.006, 0.07, 0.06), 0.5); full(breath(L - 0.02, r, 0.3, (0.95, 0.72), 0.8, 0.0) * swell(L - 0.02, 0.012, 0.32), 0.8, 0.02)
    elif cid == "stagger":      # the bellows lose their wind under his step; at 0.6 s his knee is on the stone and the organ goes out
        full(gate(0.6, 0.7), 0.9); full(organ(0.72, 0.6, 1.7, 0.01, slide=(0.75, 0.34)) * swell(0.72, 0.01, 0.12), 1.1); full(breath(0.7, r, 0.2, (1.0, 0.66), 1.0, 0.0) * swell(0.7, 0.015, 0.45), 0.7, 0.02); full(slab(L - 0.61, 1.3, 0.8), 1.5, 0.61); full(hull(L - 0.61, 0.9), 0.9, 0.61); full(plates(L - 0.7, 0.6, 0.55) * swell(L - 0.7, 0.05, 0.4), 0.4, 0.7)
    elif cid == "rise": full(organ(0.85, 0.5, 1.7, 0.3, slide=(0.30, 0.62)) * swell(0.85, 0.6, 0.06, 1.3), 1.0); full(plates(0.7, 0.4, 0.55) * swell(0.7, 0.45, 0.2), 0.6); full(horn(L - 0.62, 0.62, 0.03, 0.22, 0.1), 0.9, 0.62); full(hull(L - 0.62, 0.6), 0.7, 0.62)
    # --- 1 Royal Decree: the horn and the iron mass
    elif cid == "take": full(horn(L, 0.5, 0.35, None, a=0.6) * swell(L, L * 0.5, 0.25), 1.0); full(volcano(L, 27.0, 0.6) * swell(L, L * 0.8, 0.08, 1.6), 0.5)
    elif cid == "press": at = 0.13; full(bit(DOOR, 1.0, at, 0.6, 60, 2600) * swell(at, at * 0.9, 0.01, 1.8), 0.5); full(hull(L - at, 1.2), 1.5, at); full(horn(L - at, 0.62, 0.012, 0.20, 0.09, 0.2), 1.0, at); full(rubble(L - 0.3, 0.8), 0.4, 0.3)
    elif cid == "lift": full(horn(L, 0.5, 0.5, None, a=0.1) * swell(L, L * 0.75, 0.03, 1.4), 0.8); full(drag(L, 6.0, 0.45) * swell(L, L * 0.8, 0.03, 1.4), 0.6); full(bit(DOOR, 0.6, L, 0.5, 50, 2200, 0.05) * swell(L, L * 0.8, 0.03), 0.5)
    elif cid == "fall": at = 0.3; full(horn(at, 1.0, 0.02, None, a=0.5) * swell(at, at * 0.9, 0.012, 1.8), 0.8); B = L - at; full(hull(B, 2.0, 0.62), 1.7, at); full(horn(B, 0.42, 0.012, 0.5, 0.18, 0.4, 1.4), 1.1, at); full(spout(B, 1.7, 0.6), 0.6, at + 0.05); full(rubble(B - 0.2, 1.8), 0.6, at + 0.2)
    # --- 2 The Hand That Holds the Sun: white-hot iron
    elif cid == "light": full(bit(QUENCH, 1.0, L, 0.8, 120, 5000, 0.05) * swell(L, 0.3, 0.3), 0.7); full(steam(L, 0.6, 0.03, 0.06), 0.35); full(furnace(L, 1.2, 0.6, 3600) * swell(L, 0.2, 0.3), 0.7)
    elif cid == "palm": full(sear(L, 0.16, 0.9, 0.85), 1.0)
    elif cid == "down": full(sear(L, 0.22, 1.4, 0.68), 1.0)
    elif cid == "clench": full(bit(QUENCH, 26.0, L, 0.6, 300, 7000, 0.05) * grain(L, r, 20, 80, 0.8) * swell(L, L * 0.85, 0.012, 1.4), 0.8); full(bars(L, 0.4, 0.42) * swell(L, L * 0.8, 0.012, 1.2), 0.6); full(pulled(L, 0.012, 0.6), 0.7)
    elif cid == "through": full(sear(L, 0.12, 2.4, 0.56), 1.0); full(hull(L - 0.12, 1.6, 0.66), 1.1, 0.12); full(spout(L - 0.2, 1.8, 0.75), 0.5, 0.2)
    # --- 3 Tribute: the gate and the gold
    elif cid == "ask": full(bit(PURSE, 0.2, L, 0.6, 700, 8000, 0.01, 0.12, 0.12), 0.35); full(plates(L, 0.9, 0.6) * swell(L, 0.15, 0.35), 0.5); full(organ(L, 0.4, 11.3, 0.1, 0.3, 0.1, 1400), 0.6)
    elif cid in ("hand", "snatch"): at, q = (0.85, 1.35) if cid == "hand" else (0.32, 1.0); full(bars(at, 0.5, 0.5 if at > 0.5 else 0.9) * swell(at, at * 0.85, 0.01, 1.3), 1.0); full(bit(CHAIN, onset(CHAIN) + 0.1, at, 0.55, 100, 5200, 0.02) * swell(at, at * 0.9, 0.01, 1.3), 0.6); full(gate(L - at, q, 0.72 if q > 1.2 else 0.84), 1.6, at); full(hull(L - at, 0.7 * q), 0.6, at)
    elif cid == "pit": full(slab(0.8, 1.2, 0.6), 1.1); full(drag(0.9, 5.4, 0.55) * swell(0.9, 0.1, 0.4), 0.6, 0.05); full(bit(CHAIN, onset(CHAIN), L - 0.15, 0.45, 80, 4600, 0.03) * swell(L - 0.15, 0.6, 0.2), 0.8, 0.15); full(bars(L - 0.2, 1.0, 0.45) * swell(L - 0.2, 0.6, 0.15), 0.6, 0.2)
    elif cid == "crush": full(gate(L - 0.14, 2.2, 0.5), 1.7, 0.14); full(hull(L - 0.14, 1.6, 0.66), 1.1, 0.14); full(organ(L - 0.14, 0.34, 1.7, 0.01, 0.35, 0.16), 0.7, 0.14); full(coins(L - 0.2, 0.55, 4.3, 0.7), 0.3, 0.2)
    elif cid == "drain": full(coins(L, 0.7, 4.1, 0.55), 0.8); full(coins(L * 0.8, 0.5, 6.6, 0.5), 0.6, 0.12); full(organ(L, 0.7, 11.3, 0.35, slide=(0.55, 0.85)) * swell(L, 0.6, 0.3), 0.35)
    # --- 4 The Ash Throne: slabs, and a note of the organ for each tap
    elif cid == "throne": full(drag(1.15, 5.2, 0.5) * swell(1.15, 0.15, 0.1), 0.9); [full(slab(0.5, 0.5 + 0.12 * i, 0.95 - 0.08 * i), 0.6 + 0.1 * i, d) for i, d in enumerate((0.02, 0.24, 0.42, 0.60, 0.80))]; full(slab(L - 1.05, 1.6, 0.6), 1.5, 1.05); full(organ(L - 1.05, 0.42, 1.7, 0.02, 0.38, 0.14), 1.0, 1.05)
    elif cid.startswith("tap"):     # the slab and the note together; the crack runs; at 0.18 s it stands up out of the floor
        k, p = {"tap": (1.0, 0.60), "tap_two": (1.0, 0.535), "tap_three": (1.15, 0.45), "tap_big": (2.0, 0.34)}[cid]; full(slab(L, 0.7 * k, 0.95), 1.3); full(organ(L, p, 1.7, 0.008, 0.26 * k, 0.11 * k), 1.1); full(bit(SLAB, 6.0, 0.17, 1.4, 200, 6000) * swell(0.17, 0.15, 0.01, 1.4), 0.5, 0.02); full(spout(L - 0.17, 0.9 * k, 0.95 if k < 1.5 else 0.7), 0.95, 0.17); full(hull(L - 0.17, 0.7 * k), 0.8, 0.17)
        if k > 1.5: full(rubble(L - 0.5, 1.3), 0.5, 0.5)
    elif cid == "shatter": full(slab(0.6, 0.9, 0.9), 1.0); full(drag(0.6, 5.8, 0.8) * swell(0.6, 0.45, 0.02, 1.3), 0.9, 0.02); full(organ(0.62, 0.5, 1.7, 0.05, slide=(0.36, 0.72)) * swell(0.62, 0.55, 0.01, 1.4), 0.8); B = L - 0.62; full(slab(B, 2.2, 0.55), 1.6, 0.62); full(slab(B - 0.09, 1.4, 0.8), 0.9, 0.71); full(hull(B, 1.8, 0.7), 1.2, 0.62); full(rubble(B - 0.1, 2.0), 0.9, 0.72); full(bit(COLLAPSE, 0.2, B, 0.55, 60, 2600, 0.03, 0.35, 0.3), 0.6, 0.66)
    # --- 5 Two Nights: the horn against the ice
    elif cid == "weigh": full(horn(L, 0.55, 0.25, None, a=0.2, deep=0.6) * swell(L, 0.4, 0.5), 0.8); full(bit(FREEZE, 34.6, L - 0.3, 0.5, 60, 6000, 0.05) * swell(L - 0.3, 0.3, 0.4), 0.7, 0.3); full(ice(L - 0.55, 3, 0.6, 0.1, 0.15), 0.4, 0.55)
    elif cid == "sun_blow": at = 0.24; full(horn(at, 0.85, 0.03, None, a=0.5, deep=0.4) * swell(at, at * 0.92, 0.01, 1.7), 0.6); full(horn(L - at, 0.75, 0.006, 0.16, 0.07, 0.2), 1.3, at); full(hull(L - at, 0.9, 0.95), 1.2, at); full(steam(L - at, 0.8, 0.05, 0.08), 0.35, at)
    elif cid.startswith("moon"): w = {"moon_blow": 1, "moon_two": 2, "moon_three": 0}[cid]; at = 0.17; full(bit(STRUCK, 9.9, at, 1.6, 600, 9000, 0.01) * swell(at, at * 0.95, 0.008, 1.8), 0.4); full(ice(L - at, w, 0.72, 0.18, 0.15), 1.4, at); full(slab(L - at, 0.8, 1.1), 0.8, at); full(hull(L - at, 0.6, 1.0), 0.6, at)
    elif cid == "spin":
        t = t_(L); ph = np.cumsum(np.linspace(2.2, 9.0, N(L))) / SR; g = 0.5 + 0.5 * np.sin(2 * np.pi * ph); full((horn(L, 0.6, 0.02, None) * 1.6 * g ** 2 + 0.9 * bit(LAKE, 22.9, L, 0.6, 80, 7000, 0.02) * (1 - g) ** 2 + 0.5 * organ(L, 0.4, 1.7, 0.1, slide=(0.32, 0.6))) * swell(L, L * 0.85, 0.02, 1.4), 1.0)
    elif cid == "close": full(horn(0.31, 0.9, 0.02, None, a=0.5) * swell(0.31, 0.28, 0.01, 1.7), 0.7); full(bit(LAKE, 23.0, 0.31, 0.9, 200, 8000) * swell(0.31, 0.28, 0.01, 1.7), 0.6); B = L - 0.32; full(ice(B, 0, 0.5, 0.35, 0.22), 1.2, 0.32); full(horn(B, 0.42, 0.008, 0.42, 0.16, 0.3, 1.3), 1.2, 0.32); full(hull(B, 1.9, 0.62), 1.4, 0.32); full(rubble(B - 0.3, 1.0), 0.35, 0.62)
    # --- 6 The Sun That Never Sets: volcano, lightning, an organ without air
    elif cid == "sunrise": full(volcano(L, 29.6, 0.6) * swell(L, 0.05, 0.5), 1.0); full(slab(0.8, 1.5, 0.6), 1.0, 0.03); full(rubble(1.2, 1.6), 0.6, 0.1); full(chord(L, 18.5, 0.75, 1.5, 0.35), 0.7); full(organ(L, 0.4, 1.7, 0.8, slide=(0.28, 0.5)) * swell(L, 1.7, 0.3, 1.5), 0.6)
    elif cid.startswith("lash"):
        if cid == "lash_three": [full(bolt(L - 0.24 - d, i, 0.85 - 0.12 * i, 0.12, 0.13), g, 0.24 + d) for i, d, g in ((0, 0.0, 1.0), (2, 0.045, 0.8), (1, 0.09, 1.1))]; full(bolt(L - 0.24, 1, 1.3, 0.06, 0.08), 0.8, 0.24); full(hull(L - 0.24, 1.2), 0.5, 0.24)
        else: w, p = {"lash": (0, 0.95), "lash_two": (2, 0.88), "lash_hard": (1, 0.8)}[cid]; full(bolt(L - 0.24, w, p), 1.5, 0.24); full(bolt(L - 0.24, w, 1.5 * p, 0.04, 0.06), 0.8, 0.24); full(hull(L - 0.24, 0.6, 1.0), 0.35, 0.24)
        full(bit(YASUR, 30.2, 0.24, 1.3, 300, 7000, 0.02) * swell(0.24, 0.22, 0.008, 2.0), 0.5)
    elif cid == "eclipsed": full(organ(0.62, 0.5, 1.7, 0.01, slide=(0.62, 0.16)) * swell(0.62, 0.02, 0.25), 1.2); full(chord(0.5, 19.5, 0.75, 0.02, 0.4), 0.4); full(gate(L - 0.5, 0.7, 0.6), 0.8, 0.5)
    elif cid == "dark_lash": at = 0.2; full(back(organ(at, 0.45, 1.7, 0.01, 0.02, 0.06)), 0.8); full(bit(BRAAM, 0.02, L - at, 1.15, 34, 4200, 0.006, 0.12, 0.09), 1.2, at); full(organ(L - at, 0.3, 11.2, 0.006, 0.11, 0.08), 0.9, at); full(hull(L - at, 0.7), 0.7, at)
    elif cid == "draw": full(organ(L, 0.5, 1.7, 0.2, slide=(0.2, 0.7)) * swell(L, L * 0.9, 0.012, 1.3), 1.1); full(volcano(L, 28.0, 0.5) * swell(L, L * 0.85, 0.012, 1.6), 0.6); full(bars(L, 0.5, 0.4) * swell(L, L * 0.85, 0.012, 1.3), 0.4)
    elif cid == "end_all": at = 0.3; full(back(organ(at, 0.5, 1.7, 0.01, 0.05, 0.1)), 0.7); B = L - at; full(bolt(B, 1, 0.6, 0.3, 0.25), 1.2, at); full(hull(B, 2.6, 0.55), 1.8, at); full(organ(B, 0.26, 1.7, 0.008, 1.0, 0.3), 1.2, at); full(bit(BRAAM, 0.02, B, 0.8, 32, 4200, 0.006, 0.7, 0.35), 0.8, at); full(volcano(B, 30.0, 0.6) * swell(B, 0.1, 1.1), 0.7, at); full(rubble(B - 0.5, 2.4), 0.6, at + 0.5)
    # --- his end: the organ runs out of air, and then plays one chord as an organ should
    elif cid == "end_kneel": full(gate(0.6, 0.8), 1.0); full(organ(0.62, 0.6, 1.7, 0.01, slide=(0.7, 0.3)) * swell(0.62, 0.01, 0.12), 1.0); full(breath(0.5, r, 0.2, (0.95, 0.7), 1.0, 0.0) * swell(0.5, 0.015, 0.35), 0.8, 0.03); full(slab(L - 0.5, 1.2, 0.8), 1.4, 0.5); full(hull(L - 0.5, 0.8), 0.8, 0.5)
    elif cid == "end_leak": [full(bit(CHURCH, 19.0 + 1.3 * i, L - d, 1.0 + 0.125 * i, 300, 7000, 0.03) * swell(L - d, 0.06, 0.02), 0.28 + 0.05 * i, d) for i, d in enumerate((0.0, 0.14, 0.27, 0.38, 0.47, 0.57))]; full(steam(L, 1.0, 0.3, 0.3) * swell(L, L * 0.8, 0.02, 1.4), 0.3); full(breath(L, r, 0.4, (0.7, 0.92), 1.0, 0.0) * swell(L, L * 0.8, 0.03, 1.4), 0.6)
    elif cid == "end_free": full(hull(L, 1.0), 1.0); full(chord(L, 19.5, 1.0, 0.03, 1.0), 1.1); full(spout(L, 1.6, 1.0), 0.6); full(daylight(L - 0.3, r, 0.8, 0.35, 1.0), 0.4, 0.3)
    elif cid == "end_moon": full(ice(1.0, 3, 0.5, 0.3, 0.3), 0.6); full(bit(FREEZE, 34.4, L, 0.6, 200, 7000, 0.1) * swell(L, 0.5, 0.8), 0.5); full(dull(bit(FALLS, 0.1, L - 0.7, 0.9, 500, 6000, 0.05) * swell(L - 0.7, 0.2, 0.5), 3600, 0.4), 0.4, 0.7)
    elif cid == "end_dawn": full(daylight(L, r, 2.4, 2.4, 1.0), 0.8); full(chord(L, 16.0, 0.75, 1.6, 2.6), 0.8); full(chord(L, 22.0, 0.375, 1.6, 2.6), 0.5)
    elif cid == "end_ash": full(crackle(L, r, 0.7) * swell(L, 0.2, 0.7), 0.9); full(plates(L, 0.4, 0.45) * swell(L, 0.3, 0.9) * grain(L, r, 6, 24, 0.9), 0.5); full(bit(WIND, 0.6, L, 0.6, 200, 3200, 0.2) * swell(L, 0.7, 0.7), 0.5)
    elif cid == "end_sigh": full(level(fit(take(GASP, 0.2, 0.2 + L * 0.85, 0.85, 180, 4200, 0.06, 0.2), L) + 0.5 * throat(MAN, 0.0, L, r, (0.92, 0.78), 0.1, 90, 1800, (18, 44), 1.2)) * swell(L, 0.18, 0.75, 1.2), 1.0)
    elif cid == "end_wind": full(bit(WIND, 0.4, L, 0.55, 220, 3400, 0.3) * swell(L, 0.5, 1.0), 0.9); full(dull(crackle(L, r, 1.0, 7000), 4000, 0.4) * swell(L, 0.4, 0.9), 0.35)
    # --- the reveal
    elif cid == "rv_torn": full(roar(0.95, r, 0.2, (0.8, 0.42), 1.0, 1.0, 0.02, 0.5), 0.7); full(pulled(0.55, 0.012, 0.6), 0.6, 0.28); full(hull(L - 0.84, 1.8, 0.66), 1.5, 0.84); full(volcano(L - 0.84, 30.0, 0.8) * swell(L - 0.84, 0.01, 0.6), 1.0, 0.84); full(voice(0.8, r, 0.4, (0.9, 0.4), 0.8, 1.0) * swell(0.8, 0.02, 0.5), 0.5, 0.84)
    elif cid == "rv_burn": full(volcano(L, 31.5, 0.8) * swell(L, 0.15, 0.9), 0.8); full(crackle(L, r) * swell(L, 0.2, 0.9), 0.8); full(voice(0.9, r, 0.8, (0.62, 0.36), 0.8, 1.0) * swell(0.9, 0.05, 0.7), 0.4)
    elif cid == "rv_dawn": full(daylight(L, r, 0.9, 0.5, 1.0), 0.8); full(chord(L, 16.0, 0.75, 0.8, 0.5), 0.8)
    elif cid == "rv_knock": full(slab(L, 0.6, 0.62), 1.2); full(lub(L, 1.2), 0.9); full(rubble(L - 0.08, 0.4), 0.3, 0.08)
    elif cid == "rv_fist": full(gate(L, 1.2, 0.8), 1.2); full(slab(L, 1.0, 1.0), 1.0); full(rubble(L - 0.1, 0.9), 0.6, 0.1); full(bars(0.4, 0.6, 0.8) * swell(0.4, 0.1, 0.2), 0.5, 0.22)
    elif cid == "rv_grip": full(gate(0.4, 0.5, 0.9), 0.8); full(back(chord(L, 19.5, 0.75, 0.02, 0.5)), 0.5); full(bit(QUENCH, 26.0, L, 0.7, 300, 7000, 0.05) * swell(L, L * 0.85, 0.008, 1.4), 0.8); full(pulled(L, 0.008, 0.8), 0.7)
    elif cid == "rv_beat": full(lub(L, 1.5), 1.3); full(organ(L, 0.25, 1.7, 0.03, 0.12, 0.1, 700), 0.8)
    elif cid == "rv_shell": full(slab(1.0, 1.6, 0.7), 1.2); full(hull(1.2, 1.5, 0.7), 1.1); full(rubble(1.4, 1.5), 0.8, 0.1); full(organ(L - 0.02, 0.34, 1.7, 0.015, 1.1, 0.3), 1.1, 0.02); full(horn(L - 0.02, 0.42, 0.05, 1.0, 0.3), 0.8, 0.02); full(breath(1.0, r, 0.1, (0.62, 0.6), 0.2, 0.0) * swell(1.0, 0.4, 0.45), 0.5, 1.1)
    else: raise KeyError(cid)
    k, low = OPEN.get(cid, (1.35, 1.0)); return speak(o / max(1e-6, float(np.abs(o).max())), k, low)


OPEN = {"wake": (1.6, 0.8), "take": (1.6, 0.9), "lift": (1.6, 0.9), "rv_knock": (1.6, 1.0), "rv_beat": (1.6, 1.0), "drain": (0.8, 1.0), "palm": (0.9, 1.0), "down": (0.9, 1.0), "through": (0.95, 1.0), "end_dawn": (1.2, 0.9), "rv_dawn": (1.2, 0.9)}
LOUD = {"fall", "through", "crush", "shatter", "close", "end_all", "tap_big", "lash_three", "rv_torn", "rv_fist", "rv_shell"}
SOFT = {"wake", "ask", "light", "weigh", "end_moon", "end_ash", "end_wind", "end_sigh", "rv_beat", "rv_knock"}
if __name__ == "__main__": sys.exit(main("auremont", "auremont_cues.json", build, LOUD, SOFT))
