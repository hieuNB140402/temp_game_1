#!/usr/bin/env python3
"""Azkarn's five attacks since 2026-12-27, literal: coal that cracks, ash that runs down, embers, chain, lamp glass, a blade that goes through one thing and leaves two; and before the greatest blow nothing at all.
  <venv python> -I tools/audio/synth_azkarn_skills.py <out> [clip ...] [wire <project>]
Two files a clip (`azv_<clip>a` leads up to the blow, `b` is the blow). His muffled funeral bell (toll), his old burnt voice (old) and the long even stroke of the blade (glide) come from synth_azkarn.py, which also
keeps his states and his entrance. Recordings: the enemies' and heroes' CC0 folders and the Mixkit ones (not in git, see their READMEs)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import literal as lit  # noqa: E402
import numpy as np  # noqa: E402
import synth_azkarn as sa  # noqa: E402
from beast_kit import N, SR, level, take  # noqa: E402
from literal import add, boom, fade, rise  # noqa: E402

R = np.random.default_rng(90)


def low(x, a=0.3): return level(x) * a
def toll(p=0.62, L=0.6): return low(sa.toll(L, p), 0.42)                          # the clock: a funeral bell held in the hand
def old(L, a=0.2, p=(0.5, 0.44)): return low(sa.old(L, np.random.default_rng(5), a, p, 0.7, 0.8), 0.2) * np.hanning(N(L) + 2)[1:-1][:len(sa.old(L, R, a, p))]
def glide(g=0.15, p=0.85): return low(sa.glide(g + 0.12, p, g), 0.3)              # through him, evenly


def coal(p=0.8, d=0.5, tau=0.12):
    """a great log or a lump of coal splits: one hard crack, then smaller ones"""
    return add((take(3208, 0.09, 0.09 + d * p, p, 90, 9000, 0.0008, d * 0.4, tau), 1.0), (take(215140, 0.215, 0.215 + 0.3 * p, p * 0.8, 200, 8000, 0.0008, 0.12, 0.06), 0.8), (take(222521, 1.0, 1.0 + d * p, p * 0.9, 50, 4000, 0.004, d * 0.4, tau), 0.7))
def bits(d=0.6, p=0.9): return take(403, 4.35, 4.35 + d * p, p, 260, 7000, 0.01, d * 0.7)      # coals come down on stone
def stones(p=0.8): return take(400, 2.52, 2.95, p, 120, 6000, 0.004, 0.2)
def ash(d=0.6, p=0.55): return take(403, 1.55, 1.55 + d * p, p, 500, 4200, 0.08, d * 0.7)      # it runs down, dry and soft
def flare(p=0.8, d=0.5): return take(1349, 1.12, 1.12 + d * p, p, 60, 6000, 0.01, d * 0.7)      # fire takes
def smoulder(d, p=1.0): return take(1331, 1.4, 1.4 + d * p, p, 1400, 9000, 0.05, 0.05)
def air(d=0.25, p=0.7): return rise(take(2604, 0.42 - d * p * 0.9, 0.45, p, 60, 5000, 0.04, 0.015), 1.5)
def suck(d=0.4, p=0.9): return rise(take(1465, 1.38 - d * p, 1.38, p, 60, 3500, 0.05, 0.008), 1.8)
def scrape(d=0.3, p=0.5): return take(207843, 1.86, 1.86 + d * p, p, 180, 5000, 0.03, 0.05)   # the scythe over the stones
def weight(p=0.75, d=0.6, tau=0.17): return add((boom(d, p, tau), 1.0), (take(2794, 0.09, 0.09 + 0.45 * p, p * 0.62, 50, 2400, 0.001, 0.2, tau * 0.8), 0.7), (take(1703, 0.05, 0.05 + d * p, p * 0.8, 40, 1800, 0.003, d * 0.5, tau), 0.7))
def body(p=0.7, tau=0.12): return take(530919, 0.0, 0.45, p, 70, 5200, 0.001, 0.15, tau)


def miss_1(t):                       # the clock strikes twice; where the third should come he is gone (1060), ash stands and runs down; a seam smoulders; it splits (1600)
    t(20, old(0.9), 0.8); t(300, toll(), 1.0); t(680, toll(), 1.0)
    t(-1062, suck(0.30, 1.0), 0.9); t(1062, take(2623, 2.42, 2.75, 1.35, 90, 6000, 0.004, 0.14), 0.8); t(1075, flare(1.2, 0.3), 0.30); t(1150, ash(0.55), 0.55); t(1290, ash(0.35, 0.7), 0.35); t(1120, smoulder(0.42), 0.20)
    t(1588, coal(0.72, 0.6, 0.15), 1.5); t(1598, take(1508, 0.07, 0.4, 0.62, 180, 6000, 0.001, 0.12, 0.06), 0.6); t(1606, weight(0.7), 1.5); t(1630, flare(0.75, 0.5), 0.55); t(1730, coal(1.05, 0.25, 0.06), 0.4); t(1840, bits(0.7), 0.42); t(1980, stones(), 0.35)


def miss_2(t):                       # the scythe is set in the stones (380), he throws himself back: it goes through him (620), and he falls to ash (810); the heap runs up again at home (1040)
    t(330, scrape(0.26), 0.45); t(-598, air(0.3, 0.8), 0.9); t(566, glide(0.17, 0.8), 1.25); t(622, body(0.72), 0.8); t(640, weight(0.62, 0.8, 0.22), 1.9); t(668, coal(0.62, 0.5, 0.12), 0.7); t(780, bits(0.7, 0.85), 0.4); t(830, ash(0.4), 0.45)
    t(-1040, rise(ash(0.24, 0.7)[::-1], 1.6), 0.6); t(1040, toll(0.52, 0.5), 0.75); t(1046, stones(0.6), 0.3)


def pull(L, a=0.6, up=1.4): return low(sa.strain(L, np.random.default_rng(6), a, up), 0.24)      # the threads drawn hard
def snap(p=1.0): return add((take(1511, 0.0, 0.16, p, 150, 9000, 0.0005, 0.06, 0.03), 1.0), (take(1508, 0.09, 0.3, p, 250, 9000, 0.0008, 0.08, 0.04), 0.5))
def slab(p=0.7): return add((take(1703, 0.04, 0.8, p, 40, 5000, 0.001, 0.4, 0.2), 1.0), (take(2958, 1.45, 2.0, p, 90, 6000, 0.002, 0.3, 0.16), 0.7))


def wind_1(t):                       # the scythe goes up; thrown over his head it hooks into him (1600); light is drawn out of him, singing and scorching
    t(20, old(0.9), 0.7); t(575, toll(), 0.9); t(-1575, air(0.42, 0.6), 1.1); t(1560, glide(0.10, 1.0), 0.8); t(1600, body(0.75), 1.1); t(1606, weight(0.8, 0.5, 0.13), 1.15); t(1622, coal(0.95, 0.3, 0.08), 0.5)
    t(1700, rise(pull(0.42, 0.5, 1.5), 0.8), 0.9); t(1680, smoulder(0.5, 0.8), 0.34)


def wind_2(t):                       # a full round of the scythe, the threads creak on to the shaft; then all of them are straight at once (850) and he is plucked open five times
    t(10, low(sa.whirl(0.74, np.random.default_rng(7)), 0.3), 1.1); t(120, pull(0.6, 0.7, 1.3), 0.55); t(200, smoulder(0.5, 0.7), 0.22)
    t(846, snap(0.7), 0.9); t(850, weight(0.8, 0.5, 0.14), 1.3)
    for i, a in enumerate((850, 864, 880, 893, 908)): t(a, take(522168, 0.0, 0.22, 1.05 + 0.12 * (i % 3), 200, 7500, 0.0008, 0.09, 0.05), 0.55)
    t(930, pull(0.5, 1.2, 0.9), 0.5)


def wind_3(t):                       # over the shoulder; it strains, higher; for a moment nothing; then they break one after another (850) and the scythe goes into the stones (925)
    t(10, pull(0.70, 0.6, 1.8), 1.0); t(60, old(0.62, 0.4, (0.5, 0.7)), 0.7); t(150, smoulder(0.52, 0.8), 0.25)
    for i, a in enumerate((848, 853, 859, 867, 874, 886, 899, 912)): t(a, snap(1.25 - 0.09 * i), 0.95 - 0.06 * i)
    t(852, coal(0.7, 0.5, 0.12), 0.9); t(856, body(0.6, 0.16), 0.8); t(900, flare(0.8, 0.45), 0.5); t(922, slab(0.62), 1.6); t(926, weight(0.55, 0.9, 0.26), 2.2); t(1120, bits(0.7, 0.85), 0.4); t(1300, stones(0.7), 0.35)


def held(x, ms): return x[:N(ms / 1000)] * np.minimum(1, np.linspace(9, 0, N(ms / 1000)) ** 0.6)[:len(x[:N(ms / 1000)])]      # a sound whose time is stopped
def relit(p=1.0): return add((flare(1.3 * p, 0.22), 0.7), (smoulder(0.2, 1.1), 0.9))
def stabs(t, at, p=1.0, g=1.0):
    """three long splinters go in, one after another"""
    for i, d in enumerate((0, 13, 27)): t(at + d, add((take(385966, 0.225, 0.42, 0.95 * p + 0.08 * i, 70, 6000, 0.0008, 0.08, 0.05), 1.0), (coal(1.15 * p + 0.1 * i, 0.16, 0.04), 0.5)), (0.95 - 0.12 * i) * g)


def frost_1(t):                      # four cuts, each choked off as it opens (480, 740, 1020, 1380); not a sound; a fist: the hour strikes (2330), and the first goes through him (2500)
    for i, a in enumerate((480, 740, 1020, 1380)): q = (1.0, 1.06, 0.94, 0.72)[i]; t(-(a + 4), air(0.2, 0.9 * q), 0.6); t(a - 10, glide(0.06, 1.1 * q), 0.55); t(a, held(add((coal(0.9 * q, 0.5, 0.2), 1.0), (boom(0.4, q), 0.7)), 135 if i < 3 else 210), 0.9 if i < 3 else 1.3)
    t(2325, toll(0.62, 0.5), 1.0); t(2330, relit(), 0.5); t(-2498, air(0.12, 1.2), 0.9); stabs(t, 2500); t(2502, weight(0.85, 0.45, 0.11), 1.1); t(2580, bits(0.35, 1.0), 0.25)


def frost_2(t): t(325, toll(0.66, 0.45), 0.8); t(330, relit(1.05), 0.45); t(-498, air(0.12, 1.25), 0.9); stabs(t, 500, 1.08); t(502, weight(0.9, 0.45, 0.11), 1.1); t(580, bits(0.35, 1.05), 0.25)
def frost_3(t): t(285, toll(0.7, 0.45), 0.8); t(290, relit(0.95), 0.45); t(-448, air(0.12, 1.1), 0.9); stabs(t, 450, 0.92); t(452, weight(0.8, 0.5, 0.13), 1.25); t(530, bits(0.4, 0.95), 0.28)


def frost_4(t):                      # he gathers all of himself; the bell; nothing; and the whole sky of splinters comes down (1050)
    t(120, old(0.75, 0.4, (0.5, 0.68)), 0.75); t(600, toll(0.5, 0.35), 0.9); t(812, relit(0.7), 0.6); t(-1046, air(0.12, 0.8), 1.2)
    t(1050, slab(0.6), 1.5); t(1053, weight(0.52, 1.0, 0.28), 2.3)
    for i, a in enumerate((1048, 1060, 1071, 1085, 1098, 1116, 1138)): t(a, coal(0.85 + 0.07 * (i % 4), 0.25, 0.06), 0.6 - 0.04 * i)
    t(1354, coal(0.7, 0.4, 0.1), 0.45); t(1370, bits(0.8, 0.85), 0.4); t(1520, stones(0.75), 0.3)


CHAIN = 871033
def chain(d, a=0.4, p=0.8): return take(CHAIN, a, a + d * p, p, 110, 7500, 0.004, d * 0.35)
def cagefall(p=0.9): return add((chain(0.16, 0.4, p * 1.1), 0.6), (take(443746, 0.14, 0.30, p * 0.8, 90, 6000, 0.002, 0.07), 1.0), (boom(0.2, 1.1, 0.06), 0.4))      # the iron comes down on its chain and is shut
def flame(d, p=0.9): return take(1331, 1.4, 1.4 + d * p, p, 90, 5000, 0.08, d * 0.4)            # a small steady fire
def snuff(p=0.8): return take(sa.SNUFF, 0.0, 0.3, p, 120, 5200, 0.004, 0.08)                    # blown out
def breath(d=0.4, p=0.5): return rise(take(157616, 0.3, 0.3 + d * p, p, 90, 3800, 0.06, 0.05), 0.6)


def dark(t, at, blow, p=1.0):        # the lamp is out, he breathes where it hung, the iron runs down as ash
    t(at - 10, snuff(0.8 * p), 0.55); t(at + 60, breath(blow - at < 520 and 0.34 or 0.6, 0.5), 0.3); t(at + 310, ash(0.3, 0.8), 0.22)


def cut(t, at, p=1.0, g=0.12):       # out of the dark: the stroke, evenly through, then what is heavy; and it burns
    t(-(at + 2), air(0.16, 0.9 * p), 0.9); t(at - 6, glide(g, 0.95 * p), 1.0); t(at + 60, weight(0.72 * p, 0.6, 0.15), 1.6); t(at + 66, body(0.8 * p, 0.09), 0.5); t(at + 80, flare(0.95 * p, 0.42), 0.75); t(at + 210, bits(0.35, 1.0), 0.2)


def lamps_1(t):                      # four lights leave him (600..810), a cage comes down over each (1165..1375); the dark takes him (1550); the first lamp dies (2100); he is there (2600)
    t(420, old(0.7), 0.8)
    for i in range(4): t(600 + 70 * i, flare(0.95 + 0.07 * i, 0.42), 0.42); t(1165 + 70 * i, cagefall(1.0 - 0.07 * i), 0.85)
    t(1250, flame(0.8), 0.25); t(1545, suck(0.45, 0.7), 0.55); t(1570, ash(0.4, 0.6), 0.4); dark(t, 2100, 2600); cut(t, 2600)


def lamps_2(t): dark(t, 120, 620, 1.06); cut(t, 620, 1.05)
def lamps_3(t):                      # 620; and while the room goes quite black the last lamp dies (1400)
    dark(t, 120, 620, 0.94); cut(t, 620, 0.93, 0.13); t(1390, snuff(0.7), 1.2); t(1470, toll(0.5, 0.6), 0.6)


def lamps_4(t):                      # a breath, close; two eyes; the scythe out of the stones up through him (620); and the four lights go free
    t(30, breath(0.55, 0.42), 1.0); t(215, old(0.36, 0.5, (0.4, 0.62)), 0.8); t(-612, air(0.10, 0.8), 1.1)
    t(608, scrape(0.10, 0.6), 0.6); t(616, glide(0.13, 0.8), 1.1); t(622, slab(0.7), 1.0); t(690, weight(0.55, 0.95, 0.25), 2.3); t(700, coal(0.7, 0.45, 0.1), 0.6); t(712, flare(0.7, 0.6), 0.8)
    for i in range(4): t(770 + 70 * i, flare(1.05 + 0.08 * i, 0.5), 0.35)
    t(900, bits(0.7, 0.9), 0.35); t(1080, stones(0.8), 0.3)


def heart(s=1.0, L=0.5): return add((low(sa.lub(L, s), 0.42), 1.0), (boom(0.35 * s, 0.62, 0.1), 0.7))


def swing(t, at, p, g):              # the great scythe comes round with the beat: the stroke, the beat itself, its weight; and the second, smaller beat
    t(-(at + 2), air(0.22, 0.62 * p), 1.1); t(at - 6, glide(0.12, 0.72 * p), 0.95); t(at, heart(1.3), 1.5 * g); t(at + 58, weight(0.62 * p, 0.65, 0.17), 1.8 * g); t(at + 64, coal(0.95 * p, 0.3, 0.07), 0.55 * g); t(at + 70, flare(0.7 * p, 0.4), 0.45); t(at + 172, heart(0.8, 0.3), 0.7)


def ninety_1(t):                     # he lets go of the ring (540): it burns through the air, the plates close (1240), it takes fire (1330); the heart (1950, 2420); his shadow's first blow (2900)
    t(380, old(0.6), 0.7); t(540, flare(0.6, 0.9), 1.0); t(600, flame(0.8, 0.8), 0.5)
    for i, a in enumerate((1180, 1235, 1280, 1330, 1395)): t(a, coal(0.62 + 0.05 * (i % 3), 0.3, 0.08), 0.6)
    t(1330, flare(0.45, 1.0), 1.3); t(1335, boom(0.9, 0.55, 0.25), 1.1); t(1400, toll(0.42, 0.9), 0.9); t(1800, ash(0.6, 0.45), 0.3); t(1950, heart(1.0), 0.9); t(2120, heart(0.7, 0.3), 0.45); t(2420, heart(1.1), 1.1); t(2590, heart(0.7, 0.3), 0.5); swing(t, 2900, 1.0, 1.0)


def ninety_2(t): swing(t, 500, 1.10, 1.0)
def ninety_3(t): swing(t, 440, 0.98, 1.05)
def ninety_4(t): swing(t, 380, 1.12, 1.1)
def ninety_5(t):                     # the last of the quick ones; then the heart stops (940): the fire is sucked in
    swing(t, 340, 0.92, 1.25); t(560, ash(0.4, 0.6), 0.3); t(-945, suck(0.24, 0.8), 0.8); t(945, snuff(0.5), 1.0)


def ninety_6(t):                     # nothing at all but one breath; and he comes down through the sun (1750); the bell is let go and rings out
    t(480, air(0.3, 0.45), 0.35); t(1000, breath(0.45, 0.38), 0.5); t(-1744, air(0.13, 0.7), 1.3)
    t(1744, glide(0.12, 0.7), 1.1); t(1750, slab(0.5), 1.7); t(1754, coal(0.5, 0.8, 0.22), 1.3); t(1808, weight(0.44, 1.3, 0.36), 2.8); t(1816, flare(0.42, 1.1), 1.0); t(1822, body(0.5, 0.2), 0.7)
    for i, a in enumerate((2080, 2150, 2205, 2290, 2370)): t(a, coal(0.68 + 0.08 * (i % 3), 0.35, 0.09), 0.5 - 0.05 * i)
    t(2150, stones(0.55), 0.6); t(2230, bits(1.2, 0.75), 0.6); t(1900, low(sa.toll(2.0, 0.5, 0.9, 0.7), 0.42), 0.9)


CLIPS = {"atk_ninety_1": (ninety_1, 2660), "atk_ninety_2": (ninety_2, 260), "atk_ninety_3": (ninety_3, 200), "atk_ninety_4": (ninety_4, 140), "atk_ninety_5": (ninety_5, 100), "atk_ninety_6": (ninety_6, 1590), "atk_lamps_1": (lamps_1, 2480), "atk_lamps_2": (lamps_2, 500), "atk_lamps_3": (lamps_3, 500), "atk_lamps_4": (lamps_4, 505), "atk_frost_1": (frost_1, 2300), "atk_frost_2": (frost_2, 470), "atk_frost_3": (frost_3, 420), "atk_frost_4": (frost_4, 1030), "atk_wind_1": (wind_1, 1500), "atk_wind_2": (wind_2, 800), "atk_wind_3": (wind_3, 780), "atk_miss_1": (miss_1, 1500), "atk_miss_2": (miss_2, 520)}
if __name__ == "__main__":
    pick = [a for a in sys.argv[2:] if a in CLIPS]; sys.argv = [a for a in sys.argv if a not in CLIPS]
    code = lit.run(__doc__, "enemy_azkarn", "azkarn", "azv", {k: v for k, v in CLIPS.items() if not pick or k in pick}, drive=2.1)
    if "wire" in sys.argv and (not pick or "atk_ninety_1" in pick):      # the music is gone from the moment the ring leaves him until the sun is split
        import json; p = Path(sys.argv[sys.argv.index("wire") + 1]) / "data/audio.json"; d = json.loads(p.read_text()); C = d["enemies"]["enemy_azkarn"]["clips"]
        for c, ms, at in (("atk_ninety_1", 4900, 700), ("atk_ninety_4", 3870, 0)): L = C[c]["layers"]; L.insert(0 if at == 0 else 1, {"key": "hush:%d" % ms, "delayMs": at})
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    sys.exit(code)
