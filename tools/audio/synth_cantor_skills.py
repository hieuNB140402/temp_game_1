#!/usr/bin/env python3
"""The Black Tide Caller's three moves since 2026-12-27: the sea itself, hardly processed. Water dragged back over stones, a held breath, a breaker that comes down, foam that hisses away.
  <venv python> -I tools/audio/synth_cantor_skills.py <out> [wire <project>]      (tools/audio/literal.py; synth_cantor.py keeps his states and his entrance)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from literal import N, SR, add, boom, fade, rise, run, soft, step, take  # noqa: F401


def slap(p=.8): return add((take(637974, .5, .8, p, 90, 8000, .001, .12, .08), 1), (take(680525, 0, .5, p, 60, 6000, .002, .2, .14), .6))   # the staff strikes the water
def swell(d, p=.8): return rise(add((take(1194, 1.0, 1.0 + d * p, p, 70, 6000, .05, .02), 1), (take(885125, .7, .7 + d * p, p, 35, 900, .05, .02), .9)), 1.7)   # it gathers and comes on
def drag(d, p=.9): return rise(take(1206, 2.0, 2.0 + d * p, p, 500, 9000, .1, .05), .8)   # shingle, drawn back
def breaker(p=.8, tau=.3, size=1.0): return add((take(529794, .17, 1.1, p, 45, 9000, .001, .4, tau), 1.2), (take(1206, .08, 1.2, p, 60, 8000, .002, .5, tau * 1.2), .9), (take(442773, .12, 1.1, p, 100, 8000, .002, .4, tau), .6), (boom(.7 * size, .75, .17), .9 * size), (take(885125, 1.4, 2.3, p, 30, 600, .004, .4, tau), .7 * size))
def hiss(d=.9, p=1.0): return fade(take(1194, 2.4, 2.4 + d * p, p, 900, 9500, .12, .3), 1.5)   # what is left of it runs off

def choir(d, p=.8): return take(207809, 1.0, 1.0 + d * p, p, 60, 3200, .3, .35)   # very far away


def tide_1(t): t(60, drag(.5), .28); t(620, slap(.8), .8); t(-1115, swell(.44), .6)
def tide_2(t): t(200, slap(.65), .95); t(-745, swell(.46, .7), .7)
def wave_break(t): t(0, breaker(.88, .24, .8), 1.3); t(170, hiss(.8), .3)
def wave_break_big(t): t(0, breaker(.72, .34, 1.2), 1.45); t(220, hiss(1.0, .9), .34)



def under(t):   # it runs out thin, turns, is dragged away over the stones into the moon; nothing; then all of it, from behind
    t(150, take(1194, 5.0, 5.45, .95, 500, 9000, .08, .25), .3); t(560, drag(.62, .92), .75); t(700, rise(take(422655, .3, .95, .8, 60, 3500, .08, .05), 1.2), .6); t(-1490, swell(.5, .62), 1.0); t(1560, breaker(.62, .42, 1.5), 1.6); t(1800, hiss(1.2, .85), .36)



def moon_1(t):   # it comes up out of the sea and the sea runs off it; far away somebody sings; the first wave
    t(60, take(885125, .6, 2.0, .8, 30, 900, .25, .6), .8); t(330, take(1206, 4.0, 5.1, .9, 250, 8000, .12, .7), .62); t(200, choir(1.7, .8), .32); t(945, slap(.8), .7); t(-1465, swell(.42), .55)
def moon_2(t): t(200, slap(.72), .85); t(-560, swell(.32, .76), .6)
def moon_3(t):   # flat calm, one drop, the choir holds its breath; then the whole moon comes down as water
    t(40, choir(.85, .72), .2); t(330, take(607071, 7.3, 7.9, 1.0, 40, 9000, .002, .3), .5); t(800, take(1206, 5.0, 6.0, .7, 150, 7000, .12, .1), .6); t(-1375, swell(.62, .56), 1.15); t(1460, breaker(.52, .55, 1.9), 1.75); t(1480, take(1690, .33, 1.2, .5, 30, 700, .002, .4, .3), 1.0); t(1800, hiss(1.5, .75), .4)


CLIPS = {"atk_cmoon_1": (moon_1, None), "atk_cmoon_2": (moon_2, None), "atk_cmoon_3": (moon_3, 1440), "atk_cunder": (under, 1540), "atk_ctide_1": (tide_1, None), "atk_ctide_2": (tide_2, None)}
EVENTS = {"waveBreak": wave_break, "waveBreakBig": wave_break_big}
if __name__ == "__main__": sys.exit(run(__doc__, "enemy_eclipse_cantor", "eclipse_cantor", "btv", CLIPS, EVENTS, {"btv_cmoon_1a": -5}))
