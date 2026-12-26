#!/usr/bin/env python3
"""Veyrath's seven skills, the second set (2026-12-26). The owner on the first: the cuts gave no satisfaction, it was muddy with too many layers, the dead were not frightening, the great blows
had no force. So: every thing sounds like what it is, few layers at a time, and each in its own moment. The scythe goes THROUGH (one even stroke, then the weight drops); wings are leather and
air; claws tear; bone is bone. The dead are far away in a great hollow, heard clearly only on the great beats; before the greatest blow nothing sounds at all.

  <venv python> -I tools/audio/synth_veyrath_skills.py <out> [clip ...] [wire]     (needs numpy and GStreamer; "wire" copies the files in and writes his clips in data/audio.json)
One file a clip (`vn_<clip>`), timed in ms from the clip's own start. Recordings: art_src/enemy_sounds/ and the other folders of beast_kit (CC0), and the Mixkit ones bought in for Aldric and
Althea (not in git: see their READMEs)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import beast_kit as kit  # noqa: E402
from beast_kit import N, SR, band, bend, level, take, write_wav  # noqa: E402

kit.FOLDERS = kit.FOLDERS + [ROOT / "art_src" / f for f in ("hero_aldric/sound/mixkit", "hero_althea/sound/mixkit")]
SCREAMS, CHOIR, BANSHEE, GROAN, WHISPER, CREEP, GHOST, DEMON, LION = 211872, 207809, 420682, 414136, 438989, 234044, 469141, 515856, 469123
WINGS, FLUTTER, VORTEX, AIR, CHAIN, BONE, CRACKS, RATTLE, RIP, GUT = 596541, 651753, 567241, 475135, 871033, 574752, 215140, 202102, 522168, 530919
KNIFE, STAB, CHOP, GRIND = 207843, 385966, 189218, 347149
EARLY = 15


class Track:
    def __init__(t): t.items = []
    def at(t, ms, x, g=1.0):
        if ms < 0: x = x[int(-ms * SR / 1000):]; ms = 0
        t.items.append((int(ms * SR / 1000), x * g))
    def by(t, ms, x, g=1.0): t.at(ms - len(x) * 1000 / SR, x, g)

    def mix(t):
        o = np.zeros(max(i + len(x) for i, x in t.items))
        for i, x in t.items: o[i:i + len(x)] += x
        return o


def add(*xs):
    o = np.zeros(max(len(x) for x, _ in xs))
    for x, g in xs: o[:len(x)] += x * g
    return o


def rise(x, p=1.6): return x * np.linspace(0, 1, len(x)) ** p
def fall(x, p=1.6): return x * np.linspace(1, 0, len(x)) ** p


def hollow(x, tail=1.1, wet=0.85, dark=2600, seed=3):
    """Far off in a great empty place: the voice itself nearly gone, what comes back from the walls of it dark and long."""
    r = np.random.default_rng(seed); n = N(tail); t = np.arange(n) / SR; ir = r.standard_normal(n) * np.exp(-t / (tail / 4.6)) * np.minimum(1, t / 0.03); ir = band(ir, 140, dark)
    m = len(x) + n; k = 1 << (m - 1).bit_length(); y = np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(ir, k), k)[:m]; o = level(y) * wet; o[:len(x)] += level(x) * (1 - wet); return o


# --- the dead -------------------------------------------------------------------------------------------------------------------------------------------------------
def cry(a, d, p=(0.95, 0.6), tail=1.2, rec=SCREAMS, lo=220, hi=4200, seed=3):
    """One of them, far away, falling."""
    return hollow(bend(take(rec, a, a + d * max(p) + 0.05, 1.0, lo, hi, 0.05, 0.25), *p), tail, 0.86, 2800, seed)


def host(d, p=0.62, tail=1.4, seed=5):
    """All of them, a cold chord of open mouths."""
    return hollow(add((take(CHOIR, 1.2, 1.2 + d * p, p, 110, 2600, d * 0.3, d * 0.4), 1.0), (take(GROAN, 0.4, 0.4 + d * 0.8, 0.8, 90, 2200, d * 0.3, d * 0.4), 0.6)), tail, 0.8, 2200, seed)


def breath(d, p=0.8, a=0.9):
    """Whispering drawn IN: it leans on the ear and is cut off."""
    return rise(add((take(CREEP, a, a + d * p, p, 300, 6000, 0.02, 0.012), 1.0), (take(CHOIR, 1.0, 1.0 + d * 0.5, 0.5, 90, 1500, 0.05, 0.012), 0.8)), 2.2)


# --- things ---------------------------------------------------------------------------------------------------------------------------------------------------------
def wing(d=0.5, p=0.62, a=0.24): return add((take(WINGS, a, a + d * p, p, 55, 5000, 0.02, d * 0.4), 1.0), (take(2604, 0.1, 0.1 + d * 0.9, 0.9, 45, 1600, d * 0.2, d * 0.5), 0.8))
def rush(d, p=0.7): return rise(add((take(1476, 0.02, 0.02 + d * p, p, 60, 8000, 0.03, 0.008), 1.0), (take(2604, 0.05, 0.05 + d * p, p, 50, 2600, d * 0.4, 0.008), 0.9)), 1.3)
def boom(d, p=0.8, tau=0.18): return take(1690, 0.33, 0.33 + d * p, p, 34, 1500, 0.002, d * 0.4, tau)
def crash(d, p=0.9, tau=0.2): return add((take(1703, 0.03, 0.03 + d * p, p, 45, 8000, 0.002, d * 0.4, tau), 1.0), (take(2958, 1.45, 1.45 + d * p, p, 110, 6500, 0.002, d * 0.4, tau), 0.6))
def rubble(d, p=0.9, a=4.3): return take(403, a, a + d * p, p, 180, 7000, 0.02, d * 0.7)
def scrape(d, p=0.7): return add((take(2799, 0.05, 0.05 + d * p, p, 200, 7500, 0.01, 0.02), 1.0), (take(GRIND, 0.3, 0.3 + d * 0.7, 0.7, 90, 4000, 0.01, 0.02), 1.0))


def through(size=1.0, p=0.7, length=0.12):
    """The scythe through one thing: an even stroke that runs from bright to dark (0.12 s), then the two halves and the whole weight drop at once."""
    L = 0.75; t = np.arange(N(L)) / SR; k = np.clip(t / length, 0, 1); x = np.zeros(N(L))
    for rec, a, q, g in ((RIP, 0.07, 1.0, 1.0), (GUT, 0.70, 0.85, 0.8), (KNIFE, 0.42, 1.2, 0.5)):
        y = take(rec, a, a + 0.32, q * p / 0.7, 500, 8500, 0.001, 0.05)[:N(L)]; x[:len(y)] += y * g
    w = N(0.012); hi, mid, lo = band(x, 1600, 8500), band(x, 700, 3200), band(x, 220, 1300); y = hi * np.clip(1 - 1.6 * k, 0, 1) + mid * np.clip(1.4 - np.abs(2.2 * k - 1), 0, 1) + 1.4 * lo * k
    e = np.sqrt(np.convolve(y ** 2, np.ones(w) / w, "same")); y = level(y / (e + 0.15 * e.max() + 1e-9)) * np.minimum(1, t / 0.003) * np.where(t < length, 1.0, np.exp(-(t - length) / 0.035)); d = length * 0.62
    o = Track(); o.at(0, y, 1.9); o.at(0, take(2794, 0.06, 0.5, 0.6 * p / 0.7, 160, 5500, 0.0008, 0.15, 0.05), 0.55)                       # a grain of steel at its very front
    o.at(d * 1000, take(CHOP, 0.31, 0.31 + 0.3, 0.6, 50, 2400, 0.002, 0.12, 0.09 * size), 1.3); o.at(d * 1000, take(STAB, 0.225, 0.5, 0.6, 60, 2600, 0.002, 0.1, 0.07 * size), 1.0); o.at(d * 1000, boom(0.5, 0.95, 0.09 * size), 1.35 * size)
    return o.mix()


# --- the skills -----------------------------------------------------------------------------------------------------------------------------------------------------
def atk_scythe_1(t):                                                                  # hauled up behind him, two strokes of the wings, down through the hero into the floor (1360)
    t.at(300, wing(0.55, 0.6), 0.75); t.at(700, wing(0.42, 0.74, 0.3), 0.42)
    t.by(1290, breath(0.5), 0.55); t.by(1354, rush(0.3, 0.6), 0.85)
    t.at(1360, through(1.25, 0.66), 1.35); t.at(1452, crash(0.8, 0.72, 0.17), 1.15); t.at(1452, boom(0.9, 0.62, 0.2), 1.35); t.at(1640, rubble(0.45), 0.13)
    t.at(1560, cry(0.8, 0.9, (0.9, 0.55), 1.3), 0.62)


def atk_scythe_2(t):                                                                  # torn out of the stone and up (360): what comes with it screams
    t.at(110, scrape(0.23, 0.6), 0.7); t.by(356, rush(0.16, 0.8), 0.7)
    t.at(360, through(1.0, 0.84, 0.14), 1.4); t.at(440, take(RIP, 0.0, 0.4, 0.62, 140, 4500, 0.01, 0.2, 0.12), 0.7)
    t.at(430, cry(2.3, 0.95, (0.8, 1.15), 1.6, SCREAMS, 240, 5000, 7), 1.0); t.at(500, cry(0.3, 0.8, (0.7, 0.5), 1.5, BANSHEE, 200, 3600, 9), 0.5)


def snap(k=0, p=0.8, d=0.3, tau=0.08): return add((take(BONE, (0.05, 0.62, 1.3)[k], (0.05, 0.62, 1.3)[k] + d * p, p, 120, 7000, 0.001, 0.08, tau), 1.0), (take(CRACKS, 0.1 + 0.4 * k, 0.1 + 0.4 * k + d * p, p, 90, 6000, 0.001, 0.08, tau), 0.7))
def rend(d=0.34, p=0.85): return add((take(RIP, 0.0, d * p, p, 180, 8000, 0.002, 0.08, 0.11), 1.0), (take(GUT, 0.55, 0.55 + d * p, p, 130, 6000, 0.002, 0.1, 0.12), 0.9))


def atk_rend_1(t):                                                                    # the wings, the empty hand, four talons one after another through him (1360)
    t.at(300, wing(0.55, 0.6), 0.75); t.at(700, wing(0.42, 0.74, 0.3), 0.42)
    t.by(1345, rush(0.26, 0.85), 0.7)
    for i in range(4): t.at(1356 + 17 * i, take(KNIFE, 0.42, 0.42 + 0.16, 1.15 - 0.12 * i, 500, 9000, 0.0008, 0.05, 0.035), 0.55)
    t.at(1360, rend(0.36, 0.8), 1.35); t.at(1366, take(STAB, 0.225, 0.5, 0.7, 60, 3000, 0.002, 0.1, 0.07), 1.0); t.at(1380, boom(0.35, 1.0, 0.08), 0.75)


def atk_rend_2(t):                                                                    # the spike runs under the floor and up through him (480); his soul leaves by the back
    t.by(470, rise(take(3127, 7.4, 7.75, 1.1, 60, 5000, 0.02, 0.01), 1.2), 0.75); t.at(395, crash(0.35, 1.1, 0.07), 0.6)
    t.at(480, take(STAB, 0.2, 0.62, 0.62, 60, 5000, 0.001, 0.12, 0.10), 1.5); t.at(484, snap(0, 0.75, 0.3, 0.09), 0.9); t.at(484, boom(0.5, 0.85, 0.12), 1.15); t.at(520, take(GUT, 0.6, 0.95, 0.7, 100, 4000, 0.01, 0.15, 0.12), 0.7)
    t.at(545, cry(3.2, 0.9, (1.0, 0.62), 1.6, SCREAMS, 240, 4800, 11), 1.05)


def atk_rend_3(t):                                                                    # the tail over his head, a held breath, down (550); the ribs clamp 130 ms later
    t.at(20, take(2604, 0.1, 0.5, 0.8, 50, 2000, 0.1, 0.15), 0.4); t.by(500, rush(0.3, 0.5), 0.95)
    t.at(550, crash(0.9, 0.62, 0.2), 1.35); t.at(550, boom(1.0, 0.55, 0.26), 1.6); t.at(550, take(STAB, 0.225, 0.5, 0.5, 45, 3000, 0.001, 0.1, 0.09), 1.0)
    for i in range(4): t.at(745 + 26 * i, snap(i % 3, 0.55 + 0.06 * i, 0.4, 0.11), 1.0 - 0.12 * i)
    t.at(752, take(CHOP, 0.31, 0.6, 0.45, 50, 2600, 0.001, 0.12, 0.12), 1.4); t.at(752, boom(0.6, 0.8, 0.14), 1.0); t.at(860, rubble(0.5), 0.14); t.at(830, host(0.7, 0.6, 1.5), 0.55)


def storm(d, p=0.6, a=0.2): return add((take(VORTEX, a, a + d * p, p, 45, 5200, d * 0.3, d * 0.35), 1.0), (take(2630, 0.3, 0.3 + d * 0.8, 0.8, 60, 4200, d * 0.3, d * 0.4), 0.7))


def atk_gale_1(t):                                                                    # air drawn in under the wings; one beat (1140), a wall of wind full of voices is on him at 1300
    t.by(1120, rise(storm(0.9, 0.7), 1.8), 0.55); t.at(1130, wing(0.6, 0.45), 1.3); t.at(1130, boom(0.5, 0.8, 0.12), 0.75)
    t.at(1200, take(1493, 0.05, 0.95, 0.75, 70, 7000, 0.10, 0.4), 0.9); t.at(1190, storm(1.0, 0.95, 0.4), 0.85); t.at(1295, boom(0.5, 0.65, 0.16), 1.25); t.at(1240, cry(0.8, 0.8, (1.25, 0.6), 1.3, SCREAMS, 260, 5200, 13), 0.95)


def atk_gale_2(t):                                                                    # the hand closes: the whirl winds up round him (180 to 600), then all of it is hauled away
    t.at(175, storm(0.62, 1.0, 0.1) * np.linspace(0.4, 1, N(0.62))[:len(storm(0.62, 1.0, 0.1))], 0.85); t.by(596, rise(take(1493, 0.05, 0.05 + 0.42 * 1.1, 1.1, 90, 8000, 0.05, 0.01), 1.6), 0.8)
    t.at(600, boom(0.6, 0.7, 0.15), 1.3); t.at(600, rend(0.4, 0.62), 0.75); t.at(606, take(1465, 0.0, 0.7, 0.8, 60, 5000, 0.01, 0.35), 0.8); t.at(640, cry(0.3, 0.7, (0.75, 1.1), 1.2, BANSHEE, 220, 4200, 15), 0.7); t.at(930, wing(0.5, 0.6), 0.6)


def atk_gale_3(t):                                                                    # up; nothing; the dive (700)
    t.at(180, wing(0.45, 0.62, 0.3), 0.7); t.by(690, rush(0.24, 0.62), 1.0)
    t.at(700, through(1.35, 0.62), 1.3); t.at(730, crash(1.0, 0.64, 0.2), 1.25); t.at(730, boom(1.0, 0.56, 0.24), 1.5); t.at(800, storm(0.9, 0.8, 0.5), 0.45); t.at(900, rubble(0.5), 0.13); t.at(960, host(0.7, 0.6, 1.4, 17), 0.42)


def chain(d, a=0.4, p=0.8): return take(CHAIN, a, a + d * p, p, 110, 7500, 0.004, d * 0.35)


def atk_souleye_1(t):                                                                 # the dark opens under the hero; the dead are sucked into the eye; the gaze (1200) goes through him
    t.at(330, add((take(1978, 0.2, 1.1, 0.6, 50, 2600, 0.25, 0.4), 1.0), (take(DEMON, 0.3, 1.0, 0.45, 40, 1200, 0.25, 0.3), 0.6)), 0.5); t.by(1185, breath(0.6, 0.9, 1.2), 0.75); t.at(1202, gaze(0), 1.4)


def gaze(k):
    """The gaze lands: a torn stream of voices thrown out of one point, a deep push through the body."""
    return add((take(2630, 0.25 + 0.1 * k, 0.95 + 0.1 * k, 0.9, 60, 7500, 0.002, 0.35, 0.22), 1.0), (rend(0.4, 0.72), 0.8), (boom(0.5, 0.75, 0.13), 1.1), (cry(1.4 + 1.6 * k, 0.6, (1.2, 0.7), 1.1, SCREAMS, 260, 5200, 21 + k), 0.75))


def atk_souleye_2(t): t.by(400, breath(0.22, 1.0, 2.0), 0.7); t.at(412, gaze(1), 1.4)


def atk_souleye_3(t):                                                                 # the chain leaves the scythe (470) and bites round him (570)
    t.by(465, breath(0.3, 0.7, 1.6), 0.45); t.at(455, chain(0.13, 0.5, 1.15), 0.95); t.by(566, rush(0.1, 0.9), 0.6)
    t.at(570, add((take(2775, 0.0, 0.5, 0.62, 60, 5500, 0.001, 0.2, 0.10), 1.0), (chain(0.5, 1.1, 0.75), 1.0), (boom(0.4, 0.9, 0.09), 0.9)), 1.4); t.at(700, host(0.6, 0.6, 1.2, 23), 0.35)


def atk_souleye_4(t):                                                                 # it is wrenched taut (170 to 560), nothing, and it bursts (600)
    t.at(160, chain(0.4, 0.7, 0.7) * np.linspace(0.3, 1.0, len(chain(0.4, 0.7, 0.7))), 0.9)
    t.at(600, add((take(2980, 0.17, 0.8, 0.5, 45, 5500, 0.0008, 0.25, 0.14), 1.0), (crash(0.8, 0.75, 0.16), 0.8), (boom(0.9, 0.58, 0.22), 1.5), (chain(0.5, 0.2, 1.0), 0.8)), 1.5)
    t.at(690, cry(2.0, 0.9, (1.05, 0.6), 1.6, SCREAMS, 240, 5000, 25), 1.0); t.at(720, cry(0.5, 0.8, (0.7, 0.5), 1.5, BANSHEE, 200, 3600, 27), 0.5)


def freed(k, n):
    """What the cut lets out of him: one more voice every time."""
    return cry((0.8, 2.3, 3.2, 1.4)[k], 0.45 + 0.1 * n, (1.15 - 0.08 * n, 0.65), 1.0, SCREAMS, 260, 5200, 31 + k)


def atk_frenzy_1(t):                                                                  # two strokes of the wings, up from beneath (1250)
    t.at(280, wing(0.5, 0.62), 0.75); t.at(620, wing(0.42, 0.76, 0.3), 0.42); t.by(1244, rush(0.24, 0.72), 0.8); t.at(1250, through(0.85, 0.86, 0.10), 1.4); t.at(1330, freed(0, 1), 0.45)


def atk_frenzy_2(t): t.by(315, rush(0.16, 0.8), 0.75); t.at(320, through(0.95, 0.74, 0.10), 1.4); t.at(400, freed(1, 2), 0.5)


def atk_frenzy_3(t):                                                                  # the spike, straight in (380): no glide, a heavy stab and bone
    t.by(376, rush(0.12, 0.95), 0.8); t.at(380, take(STAB, 0.2, 0.62, 0.66, 60, 5500, 0.0008, 0.12, 0.09), 1.5); t.at(383, snap(1, 0.8, 0.28, 0.08), 0.8); t.at(383, boom(0.45, 0.9, 0.11), 1.2); t.at(400, take(GUT, 0.6, 0.9, 0.75, 110, 4500, 0.01, 0.12, 0.10), 0.7); t.at(450, freed(2, 3), 0.55)


def atk_frenzy_4(t): t.by(316, rush(0.16, 0.76), 0.75); t.at(320, through(1.05, 0.68, 0.11), 1.4); t.at(395, take(RIP, 0.0, 0.32, 0.66, 140, 4500, 0.01, 0.16, 0.11), 0.6); t.at(400, freed(3, 4), 0.65)


def atk_frenzy_5(t):                                                                  # up, a held breath, down through him into the floor (740); the coffin's doors are dragged shut (920), a muffled beat, and it bursts (1260)
    t.at(230, wing(0.45, 0.6, 0.3), 0.7); t.by(700, breath(0.35, 0.7, 1.4), 0.5); t.by(734, rush(0.26, 0.56), 1.0)
    t.at(740, through(1.35, 0.6, 0.12), 1.35); t.at(790, crash(0.6, 0.66, 0.12), 0.8); t.at(780, boom(0.5, 0.62, 0.13), 1.0); t.by(912, take(GRIND, 0.3, 0.42, 0.7, 80, 3500, 0.02, 0.01), 0.6)
    t.at(920, take(201, 0.06, 0.95, 0.62, 45, 5000, 0.001, 0.25, 0.16), 1.7); t.at(920, take(2980, 0.17, 0.7, 0.42, 40, 3200, 0.001, 0.2, 0.13), 1.1); t.at(920, boom(0.8, 0.5, 0.2), 1.6)            # iron on iron, shut
    inside = band(cry(2.0, 0.5, (1.0, 0.9), 0.3, SCREAMS, 220, 4600, 39), 90, 520); t.at(985, inside, 0.8)                                                                                       # heard through the plates
    t.at(1260, take(1687, 0.0, 1.0, 0.72, 50, 5500, 0.001, 0.4, 0.20), 1.25); t.at(1262, boom(0.8, 0.62, 0.2), 1.3); t.at(1300, take(178202, 0.1, 1.2, 0.72, 120, 5000, 0.004, 0.5, 0.4), 0.5)       # it bursts, the plates fall
    t.at(1290, cry(3.2, 1.0, (0.95, 0.55), 1.7, SCREAMS, 230, 4800, 41), 1.0); t.at(1330, host(0.8, 0.6, 1.5, 43), 0.4)


def quake(d, p=0.7): return add((take(3127, 7.2, 7.2 + d * p, p, 40, 2200, d * 0.25, d * 0.3), 1.0), (take(GRIND, 0.3, 0.3 + d * p, p, 60, 1800, d * 0.25, d * 0.3), 0.7))
def bones(k, big=1.0):
    """A thicket of bone driven up through stone: one heavy stab, then snap on snap."""
    return add((take(STAB, 0.2, 0.62, 0.55, 50, 5000, 0.001, 0.12, 0.10), 1.3), (snap(k % 3, 0.62, 0.32, 0.09), 0.9), (crash(0.5, 0.8, 0.11), 0.7), (boom(0.6 * big, 0.72, 0.14 * big), 1.2 * big))


def atk_grave_1(t):                                                                   # the scythe calls (930), the stones grind up out of the floor (1100), the tide of voices is on him at 1400
    t.at(300, wing(0.55, 0.6), 0.7); t.by(930, rush(0.24, 0.62), 0.75); t.at(925, take(KNIFE, 0.42, 0.6, 0.8, 300, 7000, 0.002, 0.08, 0.06), 0.5)
    t.at(1060, quake(0.75, 0.62), 1.0)
    for i, a in enumerate((1110, 1165, 1210, 1280)): t.at(a, take(CHOP, 0.31, 0.5, 0.42 + 0.05 * i, 45, 1500, 0.002, 0.1, 0.06), 0.55)
    t.by(1395, rise(storm(0.45, 0.75), 1.6), 0.9); t.at(1240, cry(0.8, 0.6, (1.2, 0.7), 1.2, SCREAMS, 240, 4600, 51), 0.7); t.at(1400, boom(0.6, 0.62, 0.16), 1.25); t.at(1405, take(2630, 0.3, 1.0, 0.85, 60, 6000, 0.004, 0.35, 0.25), 0.8); t.at(1500, host(0.9, 0.6, 1.6, 53), 0.5)


def atk_grave_2(t):                                                                   # the floor cracks under him (60 to 560), and they come up through it (600)
    t.at(70, quake(0.5, 0.9) * 1.0, 0.65); t.at(210, take(CRACKS, 0.1, 0.4, 0.75, 120, 5000, 0.002, 0.1, 0.08), 0.35); t.at(400, take(CRACKS, 0.5, 0.8, 0.8, 120, 5000, 0.002, 0.1, 0.08), 0.45); t.at(600, bones(0), 1.4); t.at(690, rubble(0.45), 0.13)


def atk_grave_3(t):                                                                   # the scythe comes down (500); three bursts run to him (400, 470, 650), and the buried drag at him
    t.at(110, quake(0.35, 0.9), 0.5); t.at(400, bones(1, 0.6), 0.5); t.at(470, bones(2, 0.7), 0.7); t.by(520, rush(0.18, 0.72), 0.5)
    t.at(650, bones(0, 1.25), 1.5); t.at(655, take(1690, 0.33, 0.9, 0.55, 34, 900, 0.002, 0.3, 0.2), 0.7); t.at(850, rend(0.36, 0.7), 0.8); t.at(760, cry(0.4, 0.8, (0.8, 0.6), 1.3, GROAN, 110, 2600, 57), 1.0); t.at(900, host(0.7, 0.55, 1.3, 59), 0.4)


def atk_grave_4(t):                                                                   # he lands (240); the scythe lets the reaper go (700), its breath rushes at you, and it is through (900)
    t.at(235, boom(0.4, 0.8, 0.09), 0.6); t.at(240, take(CHOP, 0.31, 0.5, 0.5, 45, 1600, 0.002, 0.1, 0.07), 0.5); t.by(700, rush(0.2, 0.7), 0.6)
    t.by(896, rise(add((take(1465, 0.0, 0.42, 0.95, 80, 6000, 0.05, 0.01), 1.0), (take(BANSHEE, 0.5, 0.9, 0.8, 220, 4200, 0.05, 0.01), 0.6)), 1.6), 0.9)
    t.at(900, through(1.3, 0.62, 0.13), 1.45); t.at(985, take(RIP, 0.0, 0.36, 0.6, 130, 4200, 0.01, 0.18, 0.12), 0.7); t.at(980, cry(3.2, 1.0, (0.95, 0.55), 1.7, SCREAMS, 230, 4800, 61), 0.9); t.at(1050, host(0.8, 0.6, 1.5, 63), 0.35)


def heart(p=0.5): return add((take(1690, 0.33, 0.6, p, 30, 260, 0.004, 0.1, 0.07), 1.0), (take(CHOP, 0.31, 0.5, 0.4, 34, 420, 0.004, 0.08, 0.05), 0.7))
def quill(k): return add((take(STAB, 0.22, 0.42, 1.0 + 0.09 * (k % 4), 140, 6000, 0.0008, 0.05, 0.035), 1.0), (take(CHOP, 0.31, 0.42, 0.8 + 0.07 * (k % 3), 70, 2200, 0.001, 0.05, 0.035), 0.6))


def atk_nightfall_1(t):                                                               # the roar, the great wings open (300); two heavy beats (1040, 1300), the breath of the dead drawn into the gem; it is thrown and bursts (1700)
    t.at(120, add((take(DEMON, 0.3, 1.5, 0.62, 40, 2600, 0.12, 0.45), 1.0), (take(LION, 0.2, 1.0, 0.55, 45, 2400, 0.1, 0.4), 0.8)), 0.85); t.at(330, wing(0.75, 0.38), 1.1); t.at(360, boom(0.6, 0.6, 0.15), 0.6)
    for a, g in ((1035, 0.9), (1120, 0.55), (1295, 1.0), (1380, 0.6)): t.at(a, heart(), g)
    t.by(1500, breath(0.55, 0.7, 1.3), 0.7); t.by(1694, cry(0.8, 0.2, (1.4, 1.1), 0.05, SCREAMS, 300, 5200, 71), 0.8)
    t.at(1700, add((take(2630, 0.25, 1.0, 0.7, 50, 6500, 0.002, 0.35, 0.22), 1.0), (boom(0.9, 0.55, 0.22), 1.4), (rend(0.4, 0.6), 0.6)), 1.4); t.at(1730, cry(2.0, 0.9, (1.1, 0.6), 1.5, SCREAMS, 240, 5000, 73), 0.9)


def atk_nightfall_2(t): t.at(90, wing(0.4, 0.6, 0.3), 0.7); t.by(515, rush(0.24, 0.7), 0.85); t.at(520, through(1.05, 0.72, 0.11), 1.4); t.at(600, freed(0, 2), 0.5)


def atk_nightfall_3(t): t.by(494, rush(0.2, 0.74), 0.8); t.at(500, through(1.1, 0.66, 0.11), 1.4); t.at(575, take(RIP, 0.0, 0.34, 0.64, 140, 4500, 0.01, 0.18, 0.11), 0.65); t.at(590, freed(2, 3), 0.55)


def atk_nightfall_4(t):                                                               # up; the wings hurl their quills: a hiss, then one after another into the stone (560 to 760)
    t.at(60, wing(0.45, 0.6, 0.3), 0.7); t.at(470, wing(0.4, 0.85), 0.8); t.by(612, rush(0.26, 1.15), 0.75)
    for i, a in enumerate((575, 596, 612, 620, 628, 641, 655, 672, 690, 716, 748)): t.at(a, quill(i), 0.95 - 0.045 * abs(i - 3))
    t.at(620, boom(0.45, 0.85, 0.11), 1.0); t.at(640, take(GUT, 0.6, 0.9, 0.75, 110, 4200, 0.01, 0.12, 0.10), 0.6)


def atk_nightfall_5(t):                                                               # the hook goes in and up (560) and throws him
    t.by(554, rush(0.24, 0.7), 0.8); t.at(560, through(1.1, 0.7, 0.14), 1.4); t.at(566, take(GUT, 0.6, 0.95, 0.7, 100, 4200, 0.005, 0.12, 0.12), 0.8); t.at(600, wing(0.4, 0.7), 0.6); t.at(620, cry(3.2, 0.7, (0.75, 1.15), 1.3, SCREAMS, 240, 5000, 77), 0.75); t.at(1000, boom(0.35, 0.95, 0.07), 0.45)


def atk_nightfall_6(t):                                                               # two strokes up; one heartbeat in the dark; nothing; the night is torn from the sky to the floor (860) and all of them come out
    t.at(170, wing(0.5, 0.52, 0.3), 0.8); t.at(360, wing(0.45, 0.6), 0.7); t.at(560, heart(0.44), 1.0); t.at(640, heart(0.44), 0.6); t.by(700, breath(0.35, 0.6, 1.2), 0.4); t.by(854, rush(0.16, 0.5), 1.0)
    t.at(860, through(1.5, 0.54, 0.13), 1.35); t.at(872, take(RIP, 0.0, 0.5, 0.42, 70, 4800, 0.004, 0.3, 0.2), 1.2); t.at(905, crash(1.1, 0.56, 0.22), 1.3); t.at(905, boom(1.3, 0.48, 0.32), 1.8)
    t.at(960, cry(2.0, 1.4, (1.0, 0.5), 2.2, SCREAMS, 210, 5000, 81), 1.1); t.at(1010, cry(0.5, 1.2, (0.8, 0.5), 2.0, BANSHEE, 190, 3800, 83), 0.7); t.at(1080, host(1.4, 0.55, 2.0, 85), 0.7); t.at(1150, rubble(0.6), 0.12)


CLIPS = {k: v for k, v in globals().items() if k.startswith("atk_")}


def colour(x):
    n = len(x) + N(0.05); f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)
    return np.fft.irfft(np.fft.rfft(x, n) * np.interp(np.log2(f), np.log2([28, 50, 100, 180, 260, 420, 700, 2500, 6000, 12000]), [0.2, 0.8, 1.2, 1.0, 0.75, 0.75, 1.05, 1.3, 1.15, 0.55]), n)[:len(x)]


def make(n):
    t = Track(); CLIPS[n](t); x = colour(t.mix()); w = np.ones(N(0.05)) / N(0.05); e = np.sqrt(np.convolve(x ** 2, w, "same")).max(); x = np.tanh(x * 0.42 / e * 1.8); x *= 0.89 / np.abs(x).max()
    loud = np.nonzero(np.abs(x) > 0.004)[0]; a = max(0, loud[0] - N(0.002)); x = x[a:loud[-1] + 1]; m = min(len(x) // 3, N(0.2)); x[-m:] *= np.linspace(1, 0, m) ** 2; return round(a * 1000 / SR), x


def wire(out, plan):
    import json, shutil
    p = ROOT / "data/audio.json"; a = json.loads(p.read_text(encoding="utf-8")); H = a["enemies"]["enemy_veyrath"]["clips"]; D = "assets/audio/sfx/enemies/enemy_veyrath/"
    for n, ms in plan.items():
        f = "vn_" + n[4:]; shutil.copy(out / (f + ".wav"), ROOT / D); a["sounds"][f] = {"file": "res://" + D + f + ".wav", "volumeDb": 0.0, "delayMs": 0, "pitchVariance": 0.02}; H[n] = {"layers": [{"key": f, "delayMs": max(0, ms - EARLY)}]}
    p.write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); plan = {}
    for n in [k for k in sys.argv[2:] if k != "wire"] or CLIPS: ms, x = make(n); write_wav(out / ("vn_" + n[4:] + ".wav"), x); plan[n] = ms
    print(plan)
    if "wire" in sys.argv[2:]: wire(out, plan)
