#!/usr/bin/env python3
"""The Welltaster's three attacks since 2026-12-27: great leather wings, one stroke at a time; thick well water that is hauled up, thrown and slaps down; a tail that cracks like a whip and bites with its hook; a well
that breaks out of the floor. Whole recordings, hardly processed; no voice.
  <venv python> -I tools/audio/synth_welltaster_skills.py <out> [wire <project>]   (tools/audio/literal.py; synth_welltaster.py keeps his states and his entrance)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from literal import N, add, boom, fade, plate, rise, run, soft, take  # noqa: E402,F401


def wing(p=.8, a=1.0): return add((take(596541, a, a + .42 * p, p, 45, 4500, .01, .15), 1), (take(664929, 1.9, 1.9 + .3 * p, p * .8, 70, 2600, .03, .12), .35))   # one stroke: a great skin fills and claps
def swash(d=.3, p=.7, a=.0): return take(885125, .9 + a, .9 + a + d * p, p * 1.3, 60, 3500, d * .3, d * .3)   # a mass of water on the move
def haul(d=.25, p=.8): return rise(take(637974, .44, .44 + d * p, p * .8, 90, 7000, d * .5, .03), 1.2)   # it is torn up off the stones
def slap(p=.8, tau=.12): return add((take(442773, .14, .6, p, 60, 7000, .001, .3, tau), 1), (take(414296, 1.26, 1.7, p, 80, 6500, .001, .2, tau), .9), (boom(.3, .85, .08), .6))   # thick water goes home
def drip(p=1.0): return take(414296, .28, .5, p, 180, 6000, .002, .08, .05)
def hiss(d=.4, p=.7): return fade(take(395864, 2.6, 2.6 + d * p, p, 300, 6500, .03, .2), 1.3)   # the little fire on it goes out


def sip_1(t):   # one stroke carries him in; his hand ploughs the wet stones and comes up
    t(300, wing(.95), .3); t(820, wing(.72), 1.1); t(-1300, swash(.36, .9), .55); t(-1395, haul(.2, .8), .9); t(1400, wing(.85, .98), .6); t(1700, drip(.95), .25); t(1790, drip(1.2), .2)
def sip_2(t):   # it runs back together in his palm; the next stroke drives it home
    t(80, rise(take(637974, .44, .78, 1.15, 120, 7000, .1, .03), 1.6), .6); t(-560, rise(swash(.34, 1.1), 1.3), .6); t(560, wing(.7), 1.0); t(640, slap(.6, .2), .9); t(1000, take(442773, .9, 1.5, .8, 90, 5000, .05, .3), .3)
def well_scooped(t): t(0, slap(.95, .10), 1.2); t(60, take(442773, .5, 1.1, 1.0, 100, 6500, .01, .3, .2), .5); t(180, hiss(.35, .9), .25); t(330, drip(1.0), .3); t(420, drip(.85), .25)
def well_drunk(t): t(0, slap(.66, .16), 1.35); t(4, boom(.5, .7, .16), 1.0); t(12, take(530919, .0, .4, .8, 90, 5500, .001, .2, .12), .5); t(130, take(442773, .7, 1.4, .8, 80, 5500, .02, .3, .25), .6); t(240, hiss(.45, .8), .3)


def tail(d, p=.8): return add((take(844329, 9.0, 9.0 + d * p, p * 1.1, 200, 6000, .05, .08), .6), (take(664929, 1.9, 1.9 + d * p, p, 90, 4000, .05, .08), .9))   # hide and thorns over stone
def crack(p=.8): return add((take(1511, .0, .3, p, 90, 9000, .0005, .15, .06), 1), (take(529925, .06, .4, p, 90, 8000, .0005, .15, .07), .9))   # the whip
def broke(p=.7, tau=.2): return add((take(524312, 0., 1.1, p, 50, 6500, .0008, .4, tau), 1), (take(109360, 0., .7, p, 60, 6500, .0008, .3, tau * .8), .7), (boom(.5, .7, .18), .9))   # paving gives
def bite(p=.9): return add((take(530919, .0, .4, p, 90, 7000, .001, .2, .10), 1), (take(536528, .26, .5, p, 90, 6500, .0006, .1, .07), .8))   # the hook goes in


def rope_1(t):   # it uncoils, runs out over the stones behind him; a stroke of the wings hauls it tight
    t(150, wing(.95), .3); t(520, tail(.62, .9), .6); t(900, rise(take(1508, .05, .5, .55, 90, 5000, .1, .03), 1.2), .35); t(-1500, rise(tail(.3, 1.25), 1.5), .9); t(1370, wing(.76), .9); t(1500, crack(1.05), .45)
def rope_2(t):   # it goes round over his head and comes down with the whole wing behind it
    t(60, rise(take(1508, .05, .55, .5, 90, 5000, .1, .05), 1.0), .4); t(-600, rise(take(1508, .02, .5, .62, 90, 6500, .1, .01), 1.8), .9); t(480, wing(.72), .8); t(640, crack(.78), 1.1); t(645, broke(.72, .16), 1.1); t(660, slap(.75, .14), .8); t(760, take(703247, .2, .9, .9, 150, 7000, .02, .3), .35)
def rope_hooked(t): t(0, bite(.9), 1.2); t(6, crack(1.2), .7); t(50, slap(1.05, .08), .5)
def rope_lashed(t): t(0, crack(.7), 1.2); t(4, bite(.72), 1.1); t(8, boom(.45, .75, .14), .9)
def gale(p=.7): return add((wing(p, 1.0), 1), (rise(take(379905, 3.0, 3.5, p * 1.4, 150, 5500, .1, .1), .6), .35))
def well_1(t): t(440, wing(.85), .5); t(1190, gale(.72), 1.15); t(-1560, take(2604, .45, .8, .7, 60, 3500, .1, .03), .7); t(1575, take(442773, .5, .9, 1.0, 120, 6500, .01, .2, .12), .35)
def well_2(t): t(90, gale(.66), 1.2); t(-450, take(2604, .45, .8, .62, 60, 3500, .1, .03), .75); t(465, take(442773, .5, 1.0, .9, 120, 6500, .01, .2, .14), .4)
def well_3(t):   # stones grind up out of the floor; far down the water moves, climbs, holds its breath, and breaks out
    t(200, take(844329, 1.4, 2.0, .75, 60, 5000, .06, .15), .8); t(260, take(703247, .3, 1.0, .85, 100, 6000, .05, .3), .45); t(290, drip(.8), .35); t(-1080, rise(add((swash(.62, .62), 1), (take(414296, .9, 1.4, .6, 70, 3000, .2, .05), .5)), 1.5), 1.0); t(1130, wing(.68), .7)
    t(1140, broke(.6, .2), .8); t(1142, slap(.5, .30), 1.3); t(1150, add((take(442773, .0, 1.4, .62, 50, 6000, .002, .7, .5), 1), (take(379905, 3.0, 3.8, .7, 70, 5000, .02, .5, .4), .7)), 1.1); t(1150, boom(.8, .6, .28), 1.1); t(1780, fade(take(637974, .45, 1.2, .8, 120, 6000, .05, .4)), .45); t(1900, hiss(.5, .7), .25); t(2050, drip(.9), .3)
def wind_struck(t): t(0, slap(1.1, .07), 1.0); t(5, take(664929, 2.0, 2.3, .8, 80, 4500, .002, .15, .10), .7); t(40, take(442773, .6, 1.1, 1.1, 150, 6500, .01, .2, .15), .4)
def well_up(t): t(0, slap(.6, .22), 1.2); t(6, boom(.6, .6, .22), 1.2); t(20, take(637974, .50, 1.1, .7, 80, 6000, .001, .3, .2), .8)


CLIPS = {"atk_sip_1": (sip_1, None), "atk_sip_2": (sip_2, None), "atk_rope_1": (rope_1, None), "atk_rope_2": (rope_2, None), "atk_well_1": (well_1, None), "atk_well_2": (well_2, None), "atk_well_3": (well_3, None)}
EVENTS = {"wellScooped": well_scooped, "wellDrunk": well_drunk, "ropeHooked": rope_hooked, "ropeLashed": rope_lashed, "windStruck": wind_struck, "wellUp": well_up}
if __name__ == "__main__": sys.exit(run(__doc__, "enemy_welltaster", "welltaster", "wtv", CLIPS, EVENTS))
