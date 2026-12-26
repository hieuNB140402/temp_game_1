#!/usr/bin/env python3
"""The Eclipsed Knight's three attacks since 2026-12-27: every thing sounds like what it is, hardly processed. Heavy old iron, stone, a claw that goes through a body, fire.
  <venv python> -I tools/audio/synth_eclipsed_skills.py <out> [wire <project>]
Two files a clip: what leads up to the blow and the blow (`_a`, `_b`). Recordings: the enemies' and heroes' CC0 folders and the Mixkit ones (not in git, see their READMEs).
synth_eclipsed.py keeps his states and his entrance."""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import beast_kit as bk  # noqa: E402
from beast_kit import N, SR, take, write_wav  # noqa: E402

bk.FOLDERS += [ROOT / "art_src" / h / "sound/mixkit" for h in ("hero_aldric", "hero_althea")]


def add(*xs):
    o = np.zeros(max(len(x) for x, _ in xs))
    for x, g in xs: o[:len(x)] += x * g
    return o


def rise(x, p=1.4): return x * np.linspace(0, 1, len(x)) ** p
def plate(p=.8, a=.14): return take(443746, a, a + .22 * p, p, 90, 9000, .004, .08)   # empty armour shifts
def swing(d=.3, p=.62):
    """a very long, heavy blade: air, faster and faster"""
    return rise(add((take(1476, max(0, .36 - d * p), .36, p, 60, 8000, .03, .02), 1), (take(2604, .1, .1 + d * p, p, 60, 2600, d * .5, .02), .7)), 1.1)
def iron(p=.72, tau=.17):
    """a blunt old greatsword through plate: the bite, then its mass; it does not ring"""
    return add((take(2795, .09, .8, p, 50, 9000, .0005, .2, tau), 1), (take(2166, .1, .5, p * .9, 200, 9000, .0005, .12, tau * .5), .6), (take(178202, .1, .6, p, 60, 5000, .001, .2, tau * .8), .55))
def boom(d=.45, p=.9, tau=.13): return take(1690, .33, .33 + d * p, p, 40, 1500, .002, d * .4, tau)
def slab(d=.6, p=.85, tau=.2): return add((take(1703, .03, .03 + d * p, p, 45, 8000, .002, d * .4, tau), 1), (take(2958, 1.45, 1.45 + d * p, p, 120, 8000, .002, d * .4, tau), .6))
def rubble(d=.5, p=.9): return take(403, 4.3, 4.3 + d * p, p, 200, 8000, .02, d * .7)
def grind(d=.3, p=.6): return take(2799, .08, .08 + d * p, p, 200, 7000, .03, .06)   # steel on stone
def flesh(p=.7, tau=.16):
    """the claw goes in: a wet rip through leather and meat, a rib"""
    return add((take(522168, 0., .55, p, 70, 9000, .0005, .15, tau), 1), (take(641040, .0, .5, p, 60, 6000, .0005, .15, tau), .9), (take(574752, .36, .56, p * .9, 200, 8000, .001, .06), .5))


def van_1(t):
    t(60, plate(.75), .45); t(330, plate(.62, .9), .3)
    t(600, take(3127, 7.55, 7.8, .8, 60, 4000, .002, .1, .09), .6); t(610, plate(.85, .52), .5)
    t(-1158, swing(.36), 1.0)
    t(1150, iron(), 1.5); t(1152, boom(), 1.0); t(1185, slab(.8), 1.1); t(1330, rubble(.5), .16)


def van_2(t):
    t(50, grind(.3), .4); t(90, plate(.7), .35)
    t(-572, rise(take(1487, .04, .2, .62, 80, 7000, .02, .01), 1.2), .7)
    t(562, take(2761, 0, .3, .72, 60, 8000, .0005, .12, .1), 1.0); t(568, flesh(), 1.5); t(568, boom(.5, .75, .14), 1.0)
    t(745, take(522168, .02, .32, .95, 300, 9000, .02, .1), .55)
    t(1000, plate(.7), .5); t(1005, take(3127, 7.55, 7.8, .7, 50, 3500, .002, .1, .09), .6)


def drink(d=.38):
    """light going into a hole: air drawn in, faster, cut off dead"""
    return rise(add((take(1465, 1.62 - d * .9, 1.62, .9, 70, 7000, .05, .006), 1), (take(453850, .62 - d * .7 if d < .8 else 0, .62, .7, 60, 3000, .05, .006), .8), (take(249809, 2.2 - d * .8, 2.2, .8, 80, 5000, .05, .006), .5)), 1.6)
def nail(p, tau): return add((take(522168, 0., .5, p, 80, 5500, .0005, .12, tau), 1), (take(207843, 1.86, 2.1, p * .75, 300, 5000, .001, .1, tau * .8), .35))


def soft(x, k=.5):
    """the glare above 2.5 kHz taken down to k"""
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) * np.interp(f, [1800, 3500], [1, k]), len(x))


def claw_1(t):
    t(60, plate(.72), .4); t(480, take(3127, 7.55, 7.8, .8, 60, 4000, .002, .1, .09), .6); t(490, plate(.85, .52), .5)
    t(850, take(2776, .06, .4, .7, 80, 8000, .0005, .1, .09), .7); t(852, take(3127, 7.55, 7.9, .75, 50, 4500, .001, .15, .12), .8)
    t(-1085, drink(.42), 1.15)
    t(-1200, rise(take(1487, .04, .2, .7, 80, 6000, .02, .01), 1.2), .5)
    t(1196, soft(nail(.82, .12)), 1.0); t(1222, soft(nail(.7, .14)), 1.2); t(1250, soft(nail(.6, .16)), 1.0); t(1200, soft(take(641040, .0, .5, .62, 60, 6000, .0005, .15, .16)), 1.1); t(1200, boom(.45, .8, .12), 1.25); t(1202, take(2761, 0, .3, .66, 60, 7000, .0005, .12, .08), .6)
    t(1255, soft(slab(.7, .95, .16)), .8); t(1380, rubble(.45), .18)


def claw_2(t):
    t(70, grind(.32, .72), .75); t(110, plate(.7), .4)
    t(-672, swing(.24, .85), .7)
    t(664, take(2761, 0, .4, .82, 60, 9000, .0005, .15, .12), 1.4); t(666, take(2765, .09, .5, .72, 60, 9000, .0005, .15, .14), .9); t(676, flesh(.8, .12), .8); t(666, boom(.5, .8, .13), 1.0)
    t(880, take(207843, 1.8, 2.1, .7, 200, 6500, .05, .1), .4)
    t(1100, plate(.7), .5); t(1105, take(3127, 7.55, 7.8, .7, 50, 3500, .002, .1, .09), .6)


def hurl(p=.8): return add((take(1326, 0, .42 * p, p, 160, 8000, .01, .12), 1), (take(260555, 0, .5, p, 80, 7000, .02, .15), .5))   # a sheet of fire torn off and thrown
def blaze(p=.8, tau=.16): return add((take(1338, .16, .8, p, 50, 7000, .001, .25, tau), 1), (take(539972, 0, .5, p, 80, 6000, .002, .2, tau), .6), (boom(.4, .95, .1), .45), (take(1349, 1.26, 1.6, 1.0, 500, 9000, .0008, .15, .1), .8), (take(267887, 0, .4, .9, 300, 8000, .001, .15, .12), .4))   # it breaks on him
def burning(d, p=.8, a=.6): return take(1331, a, a + d * p, p, 60, 5500, .08, d * .5)


def fall_1(t):
    t(60, plate(.7), .35)
    t(-1085, drink(.75), .6); t(420, burning(.7, .7), .2)
    t(1090, hurl(.78), .55); t(1404, blaze(.8), 1.4)


def fall_2(t):
    t(40, plate(.78), .35); t(238, hurl(.72), .6); t(552, blaze(.72, .18), 1.4)


def fall_3(t):
    t(-415, drink(.3), .7); t(405, take(1349, 1.16, 1.75, .8, 60, 7000, .004, .3), .75); t(420, burning(.7, .85, 1.2), .3)
    t(560, plate(.7), .45); t(640, take(3127, 7.55, 7.85, .7, 50, 4000, .002, .12, .11), .8)
    t(-1150, swing(.42, .55), 1.0)
    t(1156, iron(.62, .2), 1.3); t(1158, take(1687, 0, .8, .7, 36, 2200, .0005, .35, .26), 1.3); t(1160, slab(1.2, .68, .32), 1.4); t(1160, boom(.9, .6, .28), 1.3); t(1166, blaze(.6, .24), .8)
    t(1240, burning(.8, .7, .5), .4); t(1700, rise(take(1465, 1.3, 1.62, 1.1, 200, 7000, .05, .01), 1.5), .4); t(1420, rubble(.7, .85), .2)
    t(1800, plate(.7), .45); t(1805, take(3127, 7.55, 7.8, .7, 50, 3500, .002, .1, .09), .5)


CLIPS = {"atk_eclipse_1": (fall_1, 1400), "atk_eclipse_2": (fall_2, 545), "atk_eclipse_3": (fall_3, 1150), "atk_claw_1": (claw_1, 1190), "atk_claw_2": (claw_2, 640), "atk_vanguard_1": (van_1, 1130), "atk_vanguard_2": (van_2, 540)}   # clip: what sounds, the ms at which the second file begins


def colour(x):
    n = len(x) + N(.05); f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)
    return np.fft.irfft(np.fft.rfft(x, n) * np.interp(np.log2(f), np.log2([30, 55, 100, 170, 240, 420, 700, 2500, 6000, 12000]), [.2, .7, 1.05, 1.0, .8, .78, 1.1, 1.2, .85, .45]), n)[:len(x)]


def make(fn, cut):
    P = [{}, {}]; items = []
    def t(ms, x, g=1.0):
        if ms < 0: ms = -ms - len(x) * 1000 / SR; k = 0
        else: k = int(ms >= cut)
        items.append((k, ms, x * g))
    fn(t); L = max(int(m * SR / 1000) + len(x) for _, m, x in items); W = [np.zeros(L), np.zeros(L)]
    for k, m, x in items: i = int(m * SR / 1000); W[k][i:i + len(x)] += x
    w = colour(W[0] + W[1]); e = np.sqrt(np.convolve(w ** 2, np.ones(N(.05)) / N(.05), "same")).max(); out = []
    for k in (0, 1):
        a = min(int(m * SR / 1000) for q, m, _ in items if q == k); o = np.tanh(colour(W[k][a:]) * (.42 / e) * 1.95); o *= min(1, .89 / np.abs(o).max()); loud = np.nonzero(np.abs(o) > .004)[0]; o = o[:loud[-1] + 1]; m = min(len(o) // 3, N(.1)); o[-m:] *= np.linspace(1, 0, m) ** 2; out.append((round(a * 1000 / SR), o))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); plan = {}
    for clip, (fn, cut) in CLIPS.items():
        plan[clip] = []
        for q, (ms, x) in zip("ab", make(fn, cut)): f = "ekv_" + clip[4:] + q; write_wav(out / (f + ".wav"), x); plan[clip].append((f, ms))
    print(plan)
    if "wire" in sys.argv:
        pr = Path(sys.argv[sys.argv.index("wire") + 1]); p = pr / "data/audio.json"; a = json.loads(p.read_text()); D = "assets/audio/sfx/enemies/enemy_eclipsed_knight/"; C = a["enemies"]["enemy_eclipsed_knight"]["clips"]
        for clip, seg in plan.items():
            for f, _ in seg: shutil.copy(out / (f + ".wav"), pr / D); a["sounds"]["eclipsed_knight_" + f] = {"file": "res://" + D + f + ".wav", "volumeDb": 0, "delayMs": 0, "pitchVariance": .03}
            C[clip] = {"layers": [{"key": "eclipsed_knight_" + f, "delayMs": max(0, ms - 15)} for f, ms in seg]}
        p.write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n")
