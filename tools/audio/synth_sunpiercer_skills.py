#!/usr/bin/env python3
"""The Sunpiercer's three attacks since 2026-12-27: a bow that sounds like a bow. Leather and horn strain, the string cracks, the shaft whistles by, it goes in with a short thud through plate, and only then the coal splits
and patters on the stone. Hardly processed.   <venv python> -I tools/audio/synth_sunpiercer_skills.py <out> [wire <project>]   (tools/audio/literal.py; synth_sunpiercer.py keeps his states and his entrance)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from literal import N, add, boom, fade, rise, run, soft, step, take  # noqa: E402,F401


def strain(d, p=1.0): return rise(add((take(664929, 1.9, 1.9 + d * p, p, 160, 6000, .03, .02), 1), (take(347149, .18, .18 + min(.36, d * .5) * p, p * .8, 250, 5000, .03, .1), .3)), .7)   # the bow bends
def nock(p=1.0): return take(2858, .0, .16, p, 400, 7000, .001, .06, .03)   # the shaft clicks on the string
def string(p=1.0): return add((take(529925, .06, .34, p, 250, 9000, .0004, .1, .045), 1.1), (take(1511, 0, .22, p * .8, 120, 6000, .0004, .08, .04), .7), (boom(.16, 1.5, .045), .55))   # it cracks, the limbs knock home
def shaft(d=.24, p=1.0): return add((take(1487, .02, .02 + min(.24, d * p), p, 900, 11000, .02, .05), .8), (take(2604, .55, .55 + d * p, p * 1.6, 500, 7000, .05, .06), .5))   # the air it splits
def thud(p=1.0): return add((take(385966, .22, .46, p * .8, 60, 7000, .0006, .1, .05), 1.2), (take(2761, 0, .3, p * .9, 120, 6500, .0006, .12, .06), .8), (boom(.24, .95, .07), .9))   # through plate, into him
def split(p=.9): return add((take(268862, .52, .86, p, 200, 8000, .0006, .15, .07), .9), (take(3208, .1, .55, p, 150, 7000, .001, .2, .1), .7), (boom(.3, 1.1, .08), .6), (take(1349, 1.22, 1.75, p, 200, 6500, .004, .25, .14), .7))   # the coal bursts
def patter(p=1.0): return fade(take(400, 2.60, 3.15, p, 500, 9000, .004, .2), .8)   # what falls on the stone


def shot(t): t(300, step(1.0), .22); t(440, nock(), .3); t(460, strain(.45), .6); t(918, string(), 1.15); t(940, shaft(), .5)
def arrow_burst(t): t(0, thud(), 1.35); t(245, split(), .85); t(560, patter(), .3)

def cord(d, p=1.0): return add((take(249809, 3.0, 3.0 + d * p, p, 200, 6500, .05, .15), .8), (rise(take(664929, 1.9, 1.9 + d * p, p, 300, 5000, .05, .1), .3), .5))   # it burns and creaks as it hangs
def rip(p=1.0): return take(522168, .02, .42, p, 90, 7500, .001, .15, .09)
def through(t): t(0, thud(1.12), 1.15); t(30, rip(1.1), .7); t(60, shaft(.2, .9), .4); t(190, patter(1.1), .2)
def arrow_drawn(t): t(0, thud(.8), 1.4); t(10, rip(.8), 1.1); t(60, split(1.05), .5); t(330, patter(), .28)
def home_1(t): t(250, step(1.2), .2); t(440, nock(), .3); t(460, strain(.45), .6); t(918, string(), 1.15); t(940, shaft(), .5); t(1010, cord(.62), .38)
def home_2(t):   # he tears at it: the cord cracks straight; it comes, faster; into him (the event); the ring takes it
    t(40, cord(.2, 1.1), .35); t(165, string(.72), 1.2); t(185, strain(.36, .8), .55); t(-655, rise(add((take(2604, .5, .98, 1.35, 250, 7500, .05, .01), 1), (take(1326, .35, .75, 1.0, 200, 7000, .05, .01), .6)), 1.8), .8); t(828, add((take(1349, 1.22, 1.7, .8, 90, 4500, .002, .25, .12), 1), (boom(.3, .9, .09), .8)), .75)

def drop(p=1.0): return add((rise(take(1487, .0, .24, p * .8, 700, 10000, .06, .01), 1.6), .9), (rise(take(2604, .5, .86, p * 1.5, 400, 7000, .06, .01), 1.6), .7))   # it comes straight down
def sky_1(t):   # fire runs round the dead sun; three shafts go up into it, three come down
    t(60, rise(take(3024, .1, 1.0, .8, 60, 3500, .3, .3), .6), .55); t(330, step(1.1), .2)
    for ms, a, b in ((620, 300, 1.0), (900, 770, 1.06), (1240, 1080, .95)): t(a, nock(b), .28); t(a + 30, strain((ms - a - 40) / 1000, 1.1 * b), .5); t(ms, string(b), 1.05); t(ms + 20, shaft(.2, b), .45)
    for ms, b in ((1700, 1.0), (2150, 1.08), (2750, .94)): t(-ms, drop(b), .8)
def sky_2(t):   # the bow bends for the last time, the sun groans above; he lets go and it falls
    t(40, nock(.8), .3); t(80, strain(.72, .72), .75); t(120, rise(take(222521, 2.6, 3.4, .9, 40, 900, .2, .08), 1.2), .7); t(860, string(.8), 1.3); t(-1095, rise(add((take(3024, .1, .42, 1.2, 80, 6000, .05, .01), 1), (take(2604, .5, .86, 1.0, 200, 5000, .05, .01), .6)), 1.3), .95)
def sun_burst(t):   # the crust breaks on the stone, the fire inside roars once, slabs come down
    t(0, add((take(814046, .02, 1.5, .8, 35, 3500, .001, .8, .42), 1), (take(3208, .1, .8, .7, 120, 6000, .001, .3, .2), .8)), 1.35); t(10, boom(1.1, .7, .4), 1.1); t(50, take(1349, 1.2, 2.4, .75, 90, 5000, .02, .6, .4), .6); t(330, take(2958, .7, 2.0, .9, 150, 5500, .08, .9, .5), .42); t(720, patter(.8), .32); t(980, patter(1.1), .2)
def arrow_stone(t): t(0, add((take(2761, 0, .25, 1.2, 250, 8000, .0006, .1, .04), .8), (step(1.3), .7)), 1.0); t(245, split(1.1), .45); t(480, patter(1.1), .22)


CLIPS = {"atk_ssky_1": (sky_1, None), "atk_ssky_2": (sky_2, None), "atk_shome_1": (home_1, None), "atk_shome_2": (home_2, None), "atk_sshot": (shot, None)}
EVENTS = {"arrowStone": arrow_stone, "sunBurst": sun_burst, "arrowThrough": through, "arrowDrawn": arrow_drawn, "arrowBurst": arrow_burst}
if __name__ == "__main__": sys.exit(run(__doc__, "enemy_sunpiercer", "sunpiercer", "spv", CLIPS, EVENTS))
