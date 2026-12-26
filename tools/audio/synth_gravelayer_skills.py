#!/usr/bin/env python3
"""The Gravelayer's three attacks since 2026-12-27: stone dragged on stone, great weights set down, slabs that stand up and fall flat, earth that runs in after them. Whole recordings, hardly processed; no voices.
  <venv python> -I tools/audio/synth_gravelayer_skills.py <out> [wire <project>]   (tools/audio/literal.py; synth_gravelayer.py keeps its states and its entrance)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from literal import N, add, boom, fade, rise, run, soft, take  # noqa: E402,F401


def tread(p=.8): return add((take(3127, 1.62, 2.1, p, 50, 6000, .003, .25, .13), 1), (boom(.3, .8, .09), .55))   # a foot of stone
def drag(d, p=.8, a=9.0): return take(844329, a, a + d * p, p, 60, 5000, .05, .08)   # a slab drawn over a slab
def groan(d, p=.75): return add((drag(d, p, 1.9), 1), (take(578491, 5.6, 5.6 + d * p, p, 80, 3500, .08, .1), .6))   # its joints under load
def slam(p=.7, tau=.22): return add((take(524312, 0., 1.1, p, 45, 6500, .0008, .4, tau), 1), (take(109360, 0., .8, p, 60, 7000, .0008, .3, tau * .8), .8), (take(1703, .02, .9, p, 40, 2500, .001, .4, tau), .8), (boom(.6, .7, .2), .9))   # a mass on paving
def slab(p=.8): return add((take(465807, .30, .80, p, 60, 5000, .001, .25, .14), 1), (take(109360, 0., .4, p * 1.1, 90, 6500, .0008, .2, .08), .7))   # one slab falls flat
def rubble(d=.9, p=.8): return fade(take(703247, .12, .12 + d * p, p, 120, 7000, .02, .3), .8)   # what comes down after it
def earth(d=.8, p=.6): return fade(take(1703, 1.1, 1.1 + d * p, p, 120, 3200, .05, .3), .9)   # loose ground running in
def crumbs(p=.9): return take(403, 5.6, 6.3, p, 250, 7500, .02, .35)
def air(d=.3, p=.55): return rise(take(2604, .45, .45 + d * p, p, 50, 2600, d * .5, .02), 1.2)   # what so much stone pushes in front of it


def rest_1(t):   # it shoves off, comes down in front of him, lifts both fists; a breath; they fall and the floor stands up, hangs, and claps down again
    t(120, groan(.3, .9), .4); t(235, tread(.95), .55); t(240, earth(.45, .8), .35); t(640, tread(.72), 1.0); t(650, rubble(.5, .95), .35); t(820, groan(.6, .62), .7); t(-1610, air(.26, .55), .8)
    t(1640, slam(.62, .26), 1.5); t(1655, take(222521, 6.0, 6.6, .9, 60, 5000, .002, .3, .2), .8); t(1720, earth(.9, .55), .8); t(1800, drag(.36, .8), .3); t(2245, slab(.72), .8); t(2275, slab(.9), .55); t(2300, rubble(.8, .75), .4)
def grave_laid(t): t(0, slam(.85, .1), .9); t(8, take(481642, .0, .3, .7, 60, 3000, .001, .15, .08), .5); t(60, crumbs(.95), .3)   # the fists on him



def thud(p=.7, tau=.12): return add((take(1690, .33, .8, p, 40, 900, .001, .2, tau), 1), (take(3127, 1.62, 2.0, p * .85, 40, 2600, .001, .2, tau), .9), (take(1703, .02, .6, p * .8, 60, 1800, .001, .3, tau), .7))   # packed earth, no stone in it
def tamp_1(t):   # one fist: earth is beaten dull and flat
    t(100, groan(.26, .95), .35); t(195, tread(1.0), .5); t(200, earth(.4, .85), .3); t(560, tread(.8), .85); t(570, rubble(.4, 1.0), .3); t(760, groan(.42, .8), .55); t(-1430, air(.2, .65), .7)
    t(1450, thud(.85, .11), 1.4); t(1458, slam(.95, .08), .5); t(1500, earth(.5, .7), .6)
def tamp_2(t):   # the other, with the whole body: the floor under it goes down, and every slab round it jumps and claps to
    t(60, tread(.9), .45); t(90, groan(.4, .7), .65); t(-630, air(.22, .5), .85); t(650, thud(.6, .24), 1.3); t(655, slam(.66, .18), 1.1); t(720, earth(.8, .6), .6)
    for ms, p, g in ((960, 1.0, .5), (1000, 1.2, .4), (1035, .9, .6), (1075, 1.1, .4), (1120, 1.3, .3)): t(ms, slab(p), g)
    t(1130, crumbs(.95), .3)
def stone_1(t):   # fists into the floor, a headstone dragged out of it, turned over his head, and gone
    t(80, groan(.26, .85), .35); t(340, slam(.85, .13), 1.0); t(350, rubble(.5, .95), .4); t(440, drag(.3, .72), 1.0); t(690, tread(.75), .5); t(700, earth(.8, .75), .7); t(760, crumbs(.9), .35); t(930, groan(.38, .62), .7); t(1230, air(.18, .6), .6); t(1300, take(2604, .45, .85, .62, 60, 3500, .02, .15), .9)
def stone_break(t): t(0, slam(.72, .1), 1.2); t(50, take(524312, 0., 1.2, .56, 45, 5500, .0008, .4, .26), 1.3); t(52, boom(.6, .62, .2), .9); t(60, take(222521, 6.0, 6.5, 1.0, 80, 5000, .002, .2, .15), .6); t(370, slab(.62), .8); t(500, slab(.75), .6); t(420, rubble(.8, .8), .45)   # it holds, it parts, two halves come down
def stone_split(t): t(0, take(524312, 0., .5, .95, 90, 7000, .0006, .2, .09), 1.1); t(6, soft(take(522168, 0., .4, .8, 120, 7000, .0006, .12, .1)), .6); t(300, slab(.8), .7); t(330, crumbs(1.0), .3); t(560, slab(.7), .6)
def stone_past(t): t(0, take(2604, .45, .7, .7, 60, 3000, .02, .05), .5); t(130, slam(.66, .2), 1.3); t(180, earth(.7, .65), .6); t(260, rubble(.8, .85), .5); t(420, slab(.75), .45)
def grave_tamped(t): t(0, thud(.95, .09), .9); t(5, take(481642, .0, .3, .8, 60, 3000, .001, .15, .07), .4)


CLIPS = {"atk_rest_1": (rest_1, 1600), "atk_tamp_1": (tamp_1, None), "atk_tamp_2": (tamp_2, None), "atk_stone_1": (stone_1, None)}
EVENTS = {"graveLaid": grave_laid, "graveTamped": grave_tamped, "stoneBreak": stone_break, "stoneSplit": stone_split, "stonePast": stone_past}
if __name__ == "__main__": sys.exit(run(__doc__, "enemy_gravelayer", "gravelayer", "glv", CLIPS, EVENTS))
