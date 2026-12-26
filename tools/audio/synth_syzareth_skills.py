#!/usr/bin/env python3
"""Syzareth's seven attacks, the third set (2026-12-27): what is heard is light and air being swallowed. Literal and few: something heavy dragged over stone; the room's own air drawn away,
faster and higher, and shut off; a hand's breadth of nothing; then the place gives way at once: a cloth as thick as a wall is torn, and what stood there falls in. Never a short dry knock
("two pieces of wood"), no steel, no chime. His two throats only where he shows himself.

  <venv python> -I tools/audio/synth_syzareth_skills.py <out> [wire <project>] [only <attack>]      (needs numpy and GStreamer)
Two files a clip (sz_<clip>a up to the blow, b the blow), ms from the clip's own start; HUSH: the music stops (ms from the start, for so long)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import literal as li  # noqa: E402
from beast_kit import N, SR, band, bend, level, take  # noqa: E402
from literal import add, fade, rise, soft  # noqa: E402

VAC, SUCK, IMPL, HOLE, HOLE2, DRAG, GRIND = 1465, 453850, 693655, 568574, 202877, 347149, 347149
RIP, GUT, CARC, ICE, QUAKE = 522168, 530919, 234236, 268862, 222521
DEVIL, CHOIR, DEMON, GROAN = 815464, 207809, 515856, 414136
WORLD, OTHER, BRUTE = 814057, 814046, 275192


def pull(d, p=0.8, top=5200, a=0.4):
    """The air is drawn away: it only grows, rises, and is cut off."""
    n = N(d); t = np.linspace(0, 1, n)
    def g(rec, a, q, lo, hi): x = take(rec, a, a + d * q + 0.05, q, lo, hi, 0.02, 0.01)[:n]; return level(np.pad(x, (0, n - len(x))))
    x = 1.0 * g(IMPL, 0.3, p, 60, 2600)[::-1] + 0.9 * g(SUCK, a, p, 140, top) + 0.7 * g(HOLE, 1.0, p, 40, 1400)
    hiss = level(band(g(VAC, 0.12, min(p, 0.9), 500, 8000)[:n] + 0.8 * g(SUCK, a + 0.1, 1.25, 700, 8000), 700, 7500))
    return level(level(x) * (1 - 0.35 * t) + 1.1 * hiss * t ** 1.5) * t ** 2.2      # it goes up as it goes: at the end only the air is heard


def drag(d=0.24, p=0.5, a=0.3): return soft(take(DRAG, a, a + d * p, p, 60, 1500, 0.03, d * 0.5), 0.3)      # a great weight of nothing over the stones


def crush(x, k): return np.tanh(k * x / (np.abs(x).max() + 1e-9))


def void(d=0.9, size=1.0):
    """The blow itself: the place gives way. A wall of it, there at once and leaned on for a quarter of a second, torn through its middle, and then it falls INTO itself instead of ringing."""
    n = N(d); o = np.zeros(n + N(0.5))
    def lay(x, g, ms=0.0): i = N(ms / 1000) if ms else 0; x = x[:len(o) - i]; o[i:i + len(x)] += x * g
    h = 0.10 + 0.12 * size      # held, then let go
    hold = lambda x: x * np.where(np.arange(len(x)) / SR < h, 1.0, np.exp(-np.maximum(np.arange(len(x)) / SR - h, 0) / (0.10 * size)))
    lay(hold(level(crush(take(1690, 0.33, 0.33 + d * 0.8, 0.8, 34, 1300, 0.003, 0.1), 3.2))), 1.0); lay(hold(level(crush(take(WORLD, 0.05, 0.05 + d * 0.62, 0.62, 40, 2600, 0.003, 0.1), 3.0))), 1.0); lay(hold(level(crush(take(OTHER, 0.05, 0.05 + d * 0.7, 0.7, 120, 5200, 0.003, 0.1), 2.6))), 0.55)
    lay(hold(level(crush(take(BRUTE, 2.0, 2.0 + d * 0.6, 0.6, 60, 2400, 0.003, 0.1), 2.6))), 0.7)
    a = pull(0.30 + 0.12 * size, 0.6, 2600); lay(level(a), 0.42, (h + 0.03) * 1000); return o


def tear(d=0.16, p=0.7, size=1.0):
    """Claws through the picture: one even, thick stroke that runs from bright to dark, then what was cut hangs open."""
    n = N(d + 0.22); t = np.arange(n) / SR; k = np.clip(t / d, 0, 1); x = np.zeros(n)
    for rec, a, q, g in ((RIP, 0.07, 1.0, 1.0), (GUT, 0.70, 0.85, 0.9), (CARC, 0.35, 0.8, 0.6)):
        y = take(rec, a, a + 0.4, q * p / 0.7, 300, 7000, 0.002, 0.05)[:n]; x[:len(y)] += y * g
    w = N(0.014); hi, mid, lo = band(x, 1300, 6500), band(x, 600, 2600), band(x, 160, 1100); y = 0.8 * hi * np.clip(1 - 1.6 * k, 0, 1) + mid * np.clip(1.4 - np.abs(2.2 * k - 1), 0, 1) + 1.6 * lo * k
    e = np.sqrt(np.convolve(y ** 2, np.ones(w) / w, "same")); y = level(y / (e + 0.15 * e.max() + 1e-9)) * np.minimum(1, t / 0.004) * np.where(t < d, 1.0, np.exp(-(t - d) / 0.05)); return y * size


def shut(p=0.7):
    """A slit closes: the air is let back in, small and far below."""
    return add((rise(take(VAC, 0.1, 0.1 + 0.14 * p, p, 90, 2600, 0.01, 0.006), 2.0), 0.8), (np.concatenate([np.zeros(N(0.14)), take(1690, 0.33, 0.6, 0.7, 40, 700, 0.004, 0.15, 0.06)]), 0.9))


def throats(d, a=0.3, p=(0.72, 0.55), g=1.0):
    """Both of him on one breath: the burnt one near, the cold one behind it."""
    return add((bend(take(DEVIL, a, a + d * 0.8, 1.0, 60, 3200, 0.04, d * 0.35), *p), 1.0), (bend(take(CHOIR, 1.2, 1.2 + d * 0.8, 1.0, 120, 2600, 0.06, d * 0.35), *p), 0.6)) * g


def stones(d=0.6, p=0.8, a=4.3): return take(403, a, a + d * p, p, 160, 5000, 0.004, d * 0.5)
def slabs(d=0.7, p=0.8, tau=0.2): return take(2958, 1.45, 1.45 + d * p, p, 90, 4500, 0.003, d * 0.5, tau)


def hunt1(t):
    t(20, throats(0.9, 0.3, (0.6, 0.5)), 0.20)
    for m, a in ((330, 0.3), (610, 0.55), (890, 0.42)): t(m, drag(0.27, 0.5, a), 0.55)
    t(1100, take(WINGS, 0.24, 0.55, 0.55, 50, 2600, 0.04, 0.2), 0.30)
    t(-1705, pull(0.62, 0.8), 0.95)
    t(1738, tear(0.17, 0.72), 1.5); t(1762, void(0.9, 0.9), 1.5)
    t(2150, shut(), 0.6)


def hunt2(t):
    t(-452, pull(0.36, 0.95, 4200, 0.7), 0.80); t(150, take(HOLE2, 0.5, 0.8, 0.8, 40, 900, 0.05, 0.05), 0.35)
    t(470, take(2604, 0.05, 0.55, 0.62, 45, 2200, 0.01, 0.25), 0.90); t(480, throats(0.42, 0.5, (0.85, 0.75)), 0.45)
    t(842, tear(0.16, 0.76), 1.6); t(904, void(1.1, 1.5), 1.9); t(908, slabs(0.9, 0.7, 0.3), 1.0)
    t(-1640, rise(stones(0.32, 0.7), 1.2), 0.5); t(1640, take(1690, 0.33, 0.7, 0.6, 38, 520, 0.006, 0.2, 0.09), 0.55)


def slide(d, p=0.6, a=0.5):
    """His tail running: scales over stone, one long even hiss with a weight in it."""
    n = N(d); x = add((take(DRAG, a, a + d * p, p, 90, 2600, 0.04, d * 0.3), 1.0), (take(207843, 0.42, 0.42 + d * 0.5, 0.5, 500, 5200, 0.05, d * 0.3), 0.5), (take(CARC, 0.2, 0.2 + d * 0.5, 0.5, 150, 2400, 0.05, d * 0.3), 0.5)); return x[:n + N(0.02)]


def stab(size=1.0, p=0.85):
    """A point goes clean through: a very short, tight tear, and the hole behind it gulps."""
    o = np.zeros(N(1.3)); t1 = tear(0.055, p, 1.0); o[:len(t1)] += 1.5 * t1; v = void(0.6, 0.62 * size); i = N(0.03); o[i:i + len(v)] += 1.25 * v
    g = take(530919, 0.70, 1.0, 0.5, 60, 1500, 0.003, 0.1, 0.09); i = N(0.035); o[i:i + len(g)] += 0.9 * level(g); return o


def burst(d=0.5):
    """The floor lets it out."""
    return add((take(1703, 0.03, 0.03 + d * 0.8, 0.8, 60, 5200, 0.003, d * 0.5, 0.12), 1.0), (stones(d, 0.9, 4.5), 0.5))


def creak(d, a=0.3, p=0.55):
    """It draws tight: bone and hide under a load that only grows."""
    n = N(d); x = add((take(215140, a, a + d * p, p, 120, 3400, 0.03, 0.02), 1.0), (take(CARC, 0.3, 0.3 + d * 0.5, 0.5, 120, 2600, 0.03, 0.02), 0.8), (take(DRAG, 0.4, 0.4 + d * 0.4, 0.4, 60, 900, 0.05, 0.02), 0.9)); return rise(x[:n], 1.1)


def through1(t):
    t(120, slide(0.5, 0.75), 0.35); t(150, throats(0.5, 0.4, (0.6, 0.55)), 0.22); t(500, take(2604, 0.05, 0.3, 0.7, 60, 2600, 0.02, 0.1), 0.6)
    t(640, tear(0.07, 0.7), 0.7); t(655, void(0.5, 0.5), 0.75); t(790, slide(0.42, 0.45, 0.9), 0.45)
    t(1200, burst(0.45), 0.75); t(-1610, pull(0.24, 1.0, 5200, 0.7), 0.6); t(1604, stab(1.0), 1.5)


def through2(t):
    t(70, burst(0.38), 0.75); t(-480, pull(0.22, 1.1, 5600, 0.8), 0.6); t(474, stab(1.1, 0.8), 1.5)


def through3(t):
    t(30, slide(0.45, 0.6), 0.5); t(120, creak(0.60), 0.85); t(-790, pull(0.62, 0.9, 5600, 0.5), 0.85)
    t(836, tear(0.24, 0.95)[:: 1], 1.3); t(850, void(1.2, 1.6), 1.9); t(860, slabs(0.9, 0.75, 0.3), 1.0)
    t(-1640, rise(stones(0.36, 0.7), 1.2), 0.45); t(1640, slide(0.4, 0.8), 0.4)


def ribs(size=1.0):
    """His own ribs torn open: bones that give one after another inside wet cloth."""
    o = np.zeros(N(0.75))
    for i, (ms, a) in enumerate(((0, 0.30), (55, 0.62), (100, 1.05), (165, 1.40), (215, 0.80))): x = take(574752, a, a + 0.16, 0.62, 120, 4200, 0.002, 0.08, 0.05); k = N(ms / 1000) if ms else 0; o[k:k + len(x)] += level(x)[:len(o) - k] * (1 - 0.08 * i)
    w = take(GUT, 0.6, 0.95, 0.55, 80, 3200, 0.01, 0.3); o[:len(w)] += 0.9 * level(w)[:len(o)]; return o * size


def yank(size=1.0, p=0.8):
    """The light is ripped off him: a cloth torn away in one long pull that runs off INTO the chest, over a dull heave."""
    n = N(0.62); t = np.arange(n) / SR; x = np.zeros(n)
    for rec, a, q, g in ((RIP, 0.07, 1.0, 1.0), (CARC, 0.35, 0.8, 0.9)): y = level(take(rec, a, a + 0.5, q * p, 260, 7500, 0.002, 0.1))[:n]; x[:len(y)] += g * y
    s = pull(0.36, 1.0, 6500, 0.6); o = np.zeros(n + N(0.2)); o[:n] += x * np.minimum(1, t / 0.003) * np.exp(-np.maximum(t - 0.12, 0) / 0.10); i = N(0.03); o[i:i + len(s)] += 0.9 * s[:len(o) - i]; v = void(0.6, 0.6 * size); o[:len(v)] += 1.05 * v[:len(o)]; return o


def torrent(d=0.55):
    """All of it given back: no blast but a flood, bright and wide, that leans on the ear and is shut off."""
    n = N(d); t = np.arange(n) / SR; o = np.zeros(n)
    for rec, a, q, lo, hi, g in ((157616, 0.35, 0.8, 90, 7000, 1.0), (186932, 0.5, 0.7, 60, 6500, 1.0), (1206, 1.0, 1.1, 300, 8500, 0.8), (DEVIL, 0.3, 0.72, 60, 3800, 0.9)): y = level(take(rec, a, a + d * q + 0.02, q, lo, hi, 0.004, 0.02))[:n]; o[:len(y)] += g * y
    return np.tanh(1.6 * level(o, 0.4)) * np.where(t < d - 0.12, 1.0, np.maximum(0, (d - t) / 0.12)) * np.minimum(1, t / 0.004)


def devour1(t):
    t(80, creak(0.42, 0.5, 0.6), 0.55); t(500, throats(0.45, 0.5, (0.7, 0.6)), 0.4); t(560, ribs(), 0.95); t(570, void(0.4, 0.4), 0.6)
    t(690, pull(0.62, 0.7, 4200)[::-1] * 0.4, 0.4); t(-1500, pull(0.72, 0.85, 5600), 0.75); t(1180, take(WINGS, 0.24, 0.55, 0.7, 60, 3600, 0.02, 0.2), 0.5)
    t(1550, yank(1.0), 1.5)


def devour2(t): t(40, take(WINGS, 0.24, 0.5, 0.8, 60, 3800, 0.02, 0.2), 0.5); t(-352, pull(0.30, 1.1, 6000, 0.6), 0.6); t(414, yank(1.25, 0.72), 1.5)


def devour3(t):
    t(-262, pull(0.24, 0.9, 5200, 0.7), 0.6); t(255, ribs(1.0), 0.8); t(258, void(0.45, 0.6), 1.0)
    for m, g in ((470, 0.35), (640, 0.45), (780, 0.55), (890, 0.7)): t(m, take(490, 0.05, 0.3, 0.6, 34, 420, 0.004, 0.12, 0.07), g)
    t(992, void(1.0, 1.3), 1.35); t(990, torrent(0.60), 1.9); t(1010, slabs(0.8, 0.8, 0.28), 0.8)
    t(1600, take(VAC, 0.1, 0.5, 0.8, 90, 3000, 0.02, 0.25), 0.5); t(1660, take(1690, 0.33, 0.7, 0.6, 38, 520, 0.006, 0.2, 0.09), 0.5)


def leather(d=0.5, p=0.5, a=0.24):
    """A sail of hide as large as a wall takes the air."""
    return add((take(WINGS, a, a + d * p, p, 45, 4200, 0.02, d * 0.4), 1.0), (take(2604, 0.05, 0.05 + d * 0.7, 0.7, 40, 1900, d * 0.25, d * 0.4), 0.9))


def slam(size=1.0):
    """The cover comes down flat: a whole wall of air and stone at once, and the room gives under it."""
    o = np.zeros(N(1.2)); v = void(0.9, 0.95 * size); o[:len(v)] += 1.3 * v[:len(o)]; f = take(WINGS, 0.24, 0.42, 0.42, 60, 5200, 0.002, 0.15, 0.10); o[:len(f)] += 1.1 * level(f)[:len(o)]
    c = slabs(0.6, 0.85, 0.16 * size); o[:len(c)] += 0.7 * level(c)[:len(o)]; return o


def ring(p=1.0, d=0.42):
    """An eclipse lights in the black: no chime, a breath drawn round a rim."""
    x = add((take(CHOIR, 1.3, 1.3 + d * p * 1.1, p * 1.1, 220, 3600, d * 0.3, d * 0.4), 1.0), (take(438989, 0.6, 0.6 + d, 0.9, 500, 6500, d * 0.3, d * 0.4), 0.7), (take(HOLE2, 0.6, 0.6 + d * 0.6, 0.6, 40, 700, d * 0.3, d * 0.4), 0.8)); return level(x)


def jaws(size=1.0):
    """The great skull shuts: bone on bone through something soft, and the weight of the head behind it."""
    o = np.zeros(N(1.3))
    for rec, a, q, lo, hi, tau, g in ((467701, 0.02, 0.55, 60, 4600, 0.12, 1.1), (574752, 0.62, 0.5, 90, 3600, 0.09, 1.0), (GUT, 0.70, 0.6, 80, 3000, 0.12, 0.9)): x = level(take(rec, a, a + 0.34, q, lo, hi, 0.002, 0.12, tau)); o[:len(x)] += g * x[:len(o)]
    v = void(1.0, 1.35 * size); o[:len(v)] += 1.35 * v[:len(o)]; return o


def closing1(t):
    t(120, creak(0.35, 0.3, 0.55), 0.35); t(560, leather(0.55, 0.45), 0.85); t(600, throats(0.6, 0.35, (0.62, 0.55)), 0.35); t(980, creak(0.30, 0.6, 0.5), 0.45)
    t(-1500, rise(leather(0.26, 0.8), 1.2), 0.9); t(1500, slam(1.0), 1.5)


def closing2(t): t(60, drag(0.22, 0.6, 0.3), 0.4); t(-440, rise(leather(0.24, 0.9), 1.2), 0.9); t(434, tear(0.12, 0.62), 0.9); t(440, slam(1.05), 1.4)


def closing3(t):
    t(60, leather(0.40, 0.42), 0.9); t(-600, pull(0.30, 0.9, 5200, 0.5), 0.75); t(594, slam(1.35), 1.7); t(610, take(201, 0.02, 0.5, 0.42, 40, 1300, 0.003, 0.2, 0.16), 0.9)
    t(-1010, pull(0.24, 1.2, 7000, 0.7), 0.45)      # the last thread of light goes out


def closing4(t):
    t(50, ring(0.75), 0.30); t(505, ring(0.9, 0.36), 0.45); t(-1060, pull(0.24, 1.1, 5200, 0.7), 0.7); t(855, ring(1.15, 0.22), 0.6)
    t(1030, throats(0.30, 0.55, (0.95, 0.9)), 0.8); t(1336, jaws(1.0), 1.9)
    t(-1905, rise(take(VAC, 0.1, 0.5, 0.8, 120, 5000, 0.02, 0.02), 1.6), 0.6); t(1905, leather(0.45, 0.7), 0.8); t(1910, take(1690, 0.33, 0.8, 0.7, 40, 800, 0.004, 0.3, 0.12), 0.8)


def rent(size=1.0, p=0.55):
    """The place is pulled open like thick cloth, slowly enough to be heard."""
    return add((tear(0.30, p, 1.0), 1.0), (rise(take(HOLE2, 0.5, 0.95, 0.7, 40, 900, 0.05, 0.05), 0.6), 0.8)) * size


def cloth(d=0.4, p=0.5, a=0.2):
    """Something very large and very thick is stretched by a hand."""
    n = N(d); x = add((take(CARC, a, a + d * p, p, 90, 2600, 0.03, 0.03), 1.0), (take(RIP, 0.05, 0.05 + d * p * 0.7, p * 0.7, 120, 3000, 0.03, 0.03), 0.6), (take(DRAG, 0.4, 0.4 + d * 0.4, 0.4, 50, 900, 0.05, 0.03), 0.9)); return x[:n]


def palm(size=1.0):
    """A palm as large as a cart is laid on the world and pushes: no smack, a floor that gives way under a weight, and creaks on under it."""
    o = np.zeros(N(1.2)); v = void(0.9, 1.0 * size); o[:len(v)] += 1.5 * v[:len(o)]; c = slabs(0.7, 0.62, 0.20 * size); o[:len(c)] += 0.9 * level(c)[:len(o)]; r = take(QUAKE, 0.6, 1.2, 0.8, 50, 1600, 0.004, 0.3, 0.22); o[:len(r)] += 0.9 * level(r)[:len(o)]; return o


def nails(p=0.8, size=1.0):
    """Four nails from one side of the place to the other: four rents close behind one another in one even stroke, and what is behind them sighs shut."""
    o = np.zeros(N(1.0))
    for i in range(4): x = tear(0.17, p * (1.0, 0.88, 1.12, 0.78)[i], 1.0); k = N(0.018 * i) if i else 0; o[k:k + len(x)] += (1.0, 0.8, 0.7, 0.8)[i] * x
    v = void(0.7, 0.75 * size); k = N(0.04); o[k:k + len(v)] += 1.15 * v[:len(o) - k]; return o


def crumple(d=0.34):
    """The whole place is balled up in two hands: stiff cloth, stone and glassless splinters folding over each other, faster and tighter."""
    n = N(d); o = np.zeros(n); r = np.random.default_rng(3)
    for i in range(15): u = (i / 15) ** 0.75; q = 0.6 + 0.5 * u; x = level(take((CARC, RIP, 2958, 400)[i % 4], (0.35, 0.07, 1.5, 0.5)[i % 4] + 0.05 * (i % 3), (0.35, 0.07, 1.5, 0.5)[i % 4] + 0.05 * (i % 3) + 0.12 * q, q, 160, 5200, 0.003, 0.05)); k = int(u * (n - N(0.05))); m = min(len(x), n - k); o[k:k + m] += (0.4 + 0.8 * u) * x[:m]
    return level(o)


def hands1(t):
    t(120, creak(0.32, 0.4, 0.6), 0.35); t(515, rent(1.0, 0.6), 0.95); t(530, void(0.5, 0.45), 0.7); t(560, throats(0.5, 0.4, (0.7, 0.62)), 0.4)
    t(800, cloth(0.42, 0.45), 0.55); t(1180, leather(0.30, 0.6), 0.4); t(-1600, pull(0.22, 0.9, 4600, 0.6), 0.55); t(1594, palm(0.9), 1.5)


def hands2(t): t(40, cloth(0.24, 0.6, 0.5), 0.45); t(-462, pull(0.20, 1.1, 6000, 0.8), 0.6); t(464, nails(0.80), 1.5)
def hands3(t): t(30, cloth(0.18, 0.7, 0.3), 0.4); t(-352, pull(0.16, 1.2, 6500, 0.7), 0.6); t(354, nails(0.68, 1.1), 1.55)
def hands4(t): t(60, cloth(0.34, 0.42, 0.2), 0.6); t(120, throats(0.36, 0.5, (0.8, 0.72)), 0.4); t(-560, pull(0.24, 0.9, 5200, 0.5), 0.75); t(570, palm(1.5), 1.8)


def hands5(t):
    t(30, cloth(0.36, 0.4, 0.4), 0.6); t(140, throats(0.34, 0.55, (0.9, 0.95)), 0.5); t(-640, crumple(0.36), 0.95); t(-600, pull(0.30, 1.0, 6000, 0.6), 0.6)
    t(644, void(1.2, 1.7), 1.9); t(646, slabs(0.9, 0.7, 0.32), 1.0); t(980, rise(cloth(0.14, 0.9, 0.3), 1.0), 0.5); t(1090, take(1690, 0.33, 0.8, 0.7, 40, 700, 0.005, 0.3, 0.12), 0.7); t(1130, shut(), 0.6)


def split(size=1.0):
    """The world is torn from sky to floor: one long rent that runs downwards, stone parting under it, and the two sides grinding past each other."""
    o = np.zeros(N(1.25)); x = tear(0.34, 0.62, 1.0); o[:len(x)] += 1.4 * x; v = void(1.0, 1.1 * size); o[:len(v)] += 1.35 * v[:len(o)]
    g = level(take(GRIND, 0.3, 1.0, 0.75, 50, 2600, 0.05, 0.35)); k = N(0.14); m = min(len(g), len(o) - k); o[k:k + m] += 0.75 * g[:m]; return o


def shift(p=0.75, size=1.0):
    """One claw, one stroke; and with it a whole side of the world drops against the other: the grind of it, then it catches."""
    o = np.zeros(N(1.0)); x = tear(0.13, p, 1.0); o[:len(x)] += 1.5 * x; v = void(0.75, 0.75 * size); k = N(0.03); o[k:k + len(v)] += 1.2 * v[:len(o) - k]
    g = level(take(GRIND, 0.45, 0.75, 0.9 * p / 0.75, 70, 3000, 0.005, 0.12)); k = N(0.07); m = min(len(g), len(o) - k); o[k:k + m] += 0.9 * g[:m]; c = slabs(0.25, 0.7, 0.08); k = N(0.27); m = min(len(c), len(o) - k); o[k:k + m] += 0.7 * level(c)[:m]; return o


def one(rec, d, a, p): return bend(take(rec, a, a + d * 0.8, 1.0, 70, 3400, 0.04, d * 0.35), *p)      # only one of his two throats: he is in two


def halves1(t):
    t(100, creak(0.50, 0.3, 0.55), 0.6); t(260, throats(0.55, 0.3, (0.55, 0.75)), 0.55); t(-815, pull(0.28, 1.0, 5600, 0.6), 0.6); t(818, split(1.0), 1.35)
    t(1130, take(2604, 0.05, 0.4, 0.8, 70, 3600, 0.03, 0.2), 0.5); t(1420, one(CHOIR, 0.30, 1.4, (0.9, 0.8)), 0.45); t(-1800, pull(0.16, 1.2, 6500, 0.7), 0.5); t(1800, shift(0.85), 1.45)


def halves2(t): t(60, one(DEVIL, 0.28, 0.5, (0.8, 0.7)), 0.5); t(-370, pull(0.16, 1.1, 5600, 0.7), 0.5); t(370, shift(0.68, 1.15), 1.5)
def halves3(t): t(50, one(CHOIR, 0.24, 1.5, (1.05, 0.9)), 0.45); t(-330, rise(take(2604, 0.05, 0.3, 0.9, 80, 4600, 0.03, 0.01), 1.4), 0.7); t(330, shift(0.90, 1.1), 1.5)
def halves4(t): t(60, one(DEVIL, 0.26, 0.6, (0.95, 0.75)), 0.55); t(-350, rise(take(2604, 0.05, 0.3, 0.75, 60, 4000, 0.03, 0.01), 1.4), 0.75); t(350, shift(0.62, 1.4), 1.6)


def halves5(t):
    t(20, creak(0.62, 0.3, 0.75), 0.9); t(60, cloth(0.56, 0.5, 0.2), 0.7); t(-700, pull(0.55, 1.0, 6500, 0.4), 0.8); t(500, throats(0.20, 0.5, (0.9, 1.05)), 0.5)
    t(774, void(1.25, 1.8), 2.0); t(772, take(201, 0.02, 0.6, 0.38, 38, 1500, 0.003, 0.25, 0.2), 1.1); t(778, slabs(0.8, 0.7, 0.3), 0.9); t(1060, take(1690, 0.33, 0.8, 0.65, 40, 700, 0.005, 0.3, 0.12), 0.7)


def gulp(i):
    """One of the six: something as large as the sky goes through him, and a piece of the world slides down the hole after it. i 0..5: less of the place is left each time, so it is lower, shorter, emptier."""
    p = (0.85, 0.78, 0.72, 0.68, 0.64, 0.56)[i]; o = np.zeros(N(1.0)); w = take(2604, 0.12, 0.42, 0.62 * p / 0.7, 40, 2600, 0.003, 0.2, 0.12); o[:len(w)] += 1.0 * level(w)[:len(o)]
    x = tear(0.10, p, 1.0); o[:len(x)] += (1.1 - 0.10 * i) * x; v = void(0.75, 0.70 + 0.12 * i); k = N(0.012); o[k:k + len(v)] += 1.35 * v[:len(o) - k]
    g = level(take(GRIND, 0.3 + 0.07 * i, 0.62 + 0.07 * i, p, 60, 2400 - 300 * i, 0.02, 0.18)); k = N(0.09); m = min(len(g), len(o) - k); o[k:k + m] += (0.8 - 0.12 * i) * g[:m]; return o


def drain(d):
    """The air of the place on its way down: one low, turning draught that does not stop."""
    n = N(d); t = np.arange(n) / SR; x = level(np.resize(take(HOLE2, 0.4, 1.4, 0.7, 40, 1100, 0.2, 0.2), n)) + 0.6 * level(np.resize(take(SUCK, 0.3, 1.0, 0.6, 200, 2600, 0.2, 0.2), n)); return level(x * (0.75 + 0.25 * np.sin(2 * np.pi * 2.6 * t)) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.12))


def way(i): return rise(take(2604, 0.05, 0.30, (0.9, 0.85, 0.8, 0.8, 0.75, 0.7)[i], 60, 3800, 0.03, 0.01), 1.3)      # it comes


def syzygy1(t):
    t(330, throats(0.62, 0.3, (0.6, 0.5)), 0.55); t(-1040, pull(0.50, 0.75, 4800, 0.4), 0.75); t(1035, void(0.8, 0.9), 1.2); t(1060, take(GRIND, 0.3, 0.8, 0.6, 50, 1800, 0.05, 0.3), 0.5); t(1180, drain(0.72), 0.32)
    t(-1950, way(0), 0.65); t(1948, gulp(0), 1.45)


def quick(i, at):
    def go(t): t(-at, way(i), 0.6); t(at - 2, gulp(i), 1.45 + 0.05 * i)
    return go


def syzygy6(t): t(-260, pull(0.20, 1.1, 5600, 0.7), 0.6); t(258, gulp(5), 1.75); t(262, take(201, 0.02, 0.5, 0.4, 38, 1300, 0.003, 0.2, 0.16), 0.9)


def syzygy7(t):
    """What is left goes into him; the sun, the moon; nothing; the ring shuts on the hero; nothing; and all of it comes back."""
    t(-520, pull(0.42, 0.8, 5200, 0.5), 0.6); t(690, ring(0.7, 0.62), 0.42); t(1330, ring(1.2, 0.30), 0.50)
    t(-1850, pull(0.17, 1.2, 7000, 0.9), 0.75); off = np.linspace(1, 0, N(0.18)) ** 0.5; t(1848, void(0.5, 0.9)[:N(0.18)] * off, 1.5); t(1850, yank(0.8, 0.9)[:N(0.18)] * off, 0.9)      # shut off with the ring
    t(2098, void(1.3, 1.9), 1.9); t(2092, torrent(0.70), 1.5); t(2110, slabs(1.0, 0.7, 0.34), 1.0); t(2100, take(201, 0.02, 0.7, 0.38, 36, 1500, 0.003, 0.3, 0.24), 1.1)


WINGS = 596541
CLIPS = {"atk_syzygy_1": (syzygy1, 1935), "atk_syzygy_2": (quick(1, 470), 460), "atk_syzygy_3": (quick(2, 390), 380), "atk_syzygy_4": (quick(3, 330), 320), "atk_syzygy_5": (quick(4, 270), 260), "atk_syzygy_6": (syzygy6, 250), "atk_syzygy_7": (syzygy7, 1838),
         "atk_halves_1": (halves1, 1790), "atk_halves_2": (halves2, 360), "atk_halves_3": (halves3, 320), "atk_halves_4": (halves4, 340), "atk_halves_5": (halves5, 762),
         "atk_hands_1": (hands1, 1585), "atk_hands_2": (hands2, 455), "atk_hands_3": (hands3, 345), "atk_hands_4": (hands4, 560), "atk_hands_5": (hands5, 635),
         "atk_closing_1": (closing1, 1490), "atk_closing_2": (closing2, 425), "atk_closing_3": (closing3, 585), "atk_closing_4": (closing4, 1325),
         "atk_devour_1": (devour1, 1540), "atk_devour_2": (devour2, 405), "atk_devour_3": (devour3, 975),
         "atk_through_1": (through1, 1595), "atk_through_2": (through2, 465), "atk_through_3": (through3, 828),
         "atk_hunt_1": (hunt1, 1730), "atk_hunt_2": (hunt2, 830)}
HUSH = {"atk_syzygy_6": [(480, 240)], "atk_syzygy_7": [(0, 2080)], "atk_halves_5": [(480, 290)], "atk_hands_5": [(300, 340)], "atk_closing_3": [(1010, 400)], "atk_closing_4": [(0, 1330)], "atk_devour_3": [(240, 850)], "atk_through_3": [(420, 640)], "atk_hunt_1": [(1180, 700)]}


def wire(project: Path, plan: dict) -> None:
    import shutil
    p = project / "data/audio.json"; a = json.loads(p.read_text()); D = "assets/audio/sfx/enemies/enemy_syzareth/"; E = a["enemies"]["enemy_syzareth"]
    for c, v in plan.items():
        for f, _ in v: shutil.copy(OUT / (f + ".wav"), project / D); a["sounds"]["syzareth_" + f] = {"file": "res://" + D + f + ".wav", "volumeDb": 0, "delayMs": 0, "pitchVariance": 0.03}
        E["clips"][c] = {"layers": [{"key": "syzareth_" + f, "delayMs": max(0, ms - 15)} for f, ms in v] + [{"key": "hush:%d" % d, "delayMs": m} for m, d in HUSH.get(c, [])]}
    p.write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); plan = {}; only = sys.argv[sys.argv.index("only") + 1] if "only" in sys.argv else ""
    for c, (fn, cut) in CLIPS.items():
        if only not in c: continue
        plan[c] = []
        for q, (ms, x) in zip("ab", li.make(fn, cut, li.CURVE, 1.95)): f = "sz_%s%s" % (c.replace("atk_", ""), q); li.write_wav(OUT / (f + ".wav"), x); plan[c].append((f, ms)); print(f, ms, "ms, %.2f s" % (len(x) / SR), "top %.2f" % np.abs(x).max())
    if "wire" in sys.argv: wire(Path(sys.argv[sys.argv.index("wire") + 1]), plan)
