#!/usr/bin/env python3
"""Bloodmail's three attacks since 2026-12-27: an empty suit of armour and the thick old blood in it. Plates shift and clap to, the glaive glides in and the two halves fall, blood stretches, slaps and drips. Hardly processed.
  <venv python> -I tools/audio/synth_bloodmail_skills.py <out> [wire <project>]   (tools/audio/literal.py; synth_bloodmail.py keeps its states and its entrance)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from literal import N, add, boom, fade, plate, rise, run, soft, step, take  # noqa: E402,F401


def suit(p=1.0, a=.14): return add((take(760848, a, a + .3 * p, p, 150, 9000, .002, .12), 1), (plate(.8 * p), .7))   # loose plates shift on nothing
def clap(p=1.0): return add((take(591380, 1.46, 1.86, p, 60, 7000, .0005, .15, .09), 1), (take(505669, .70, .95, p * .8, 200, 8000, .0005, .1, .05), .5), (boom(.25, 1.0, .07), .6))   # a plate shuts
def glide(d=.2, p=1.0): return add((take(1476, max(0, .36 - d * p), .36, p, 200, 10000, .04, .02), 1), (take(2604, .45, .45 + d * p, p, 80, 4500, d * .4, .02), .7))   # the glaive comes
def slice_(p=1.0): return add((take(522168, 0., .4, p, 90, 8000, .0006, .12, .10), 1.1), (take(536528, .26, .5, p * .9, 80, 6500, .0006, .1, .07), .9), (boom(.3, .95, .08), .8))   # one thing cut in two
def wet(p=1.0, d=.45): return take(414296, 1.26, 1.26 + d * p, p, 80, 6500, .002, .2, .16)   # it slaps down
def tear(p=1.0, d=.5): return take(530919, .0, d * p, p, 90, 7000, .001, .2, .16)
def pull(d, p=.8): return rise(add((take(664929, 1.9, 1.9 + d * p, p, 120, 4500, .04, .02), 1), (take(530919, .9, .9 + d * p, p * .8, 100, 3500, .04, .02), .8)), .8)   # it stretches
def drip(p=1.0): return take(414296, .28, .5, p, 200, 6000, .002, .08, .05)


def loose_1(t):   # it strides in, the arm goes back; it lets go of the arm
    t(170, step(.9), .5); t(180, suit(1.0), .5); t(520, step(.8), .5); t(560, pull(.36, .9), .55); t(930, tear(1.25, .3), .8); t(935, suit(1.2, .14), .5); t(-1100, glide(.26, 1.0), .9)
def loose_2(t):   # the rope hangs and drips, is torn tight, the arm comes home and shuts into its socket
    t(60, pull(.3, .7), .3); t(180, drip(.9), .25); t(330, drip(1.2), .2); t(430, pull(.24, 1.15), .85); t(-772, glide(.24, .9), 1.0); t(1000, clap(.9), 1.0); t(1010, suit(.9, .14), .5); t(1060, wet(1.1, .3), .4)
def blood_cut(t): t(0, slice_(1.06), 1.25); t(70, wet(1.1), .6); t(420, drip(1.0), .2)
def blood_torn(t): t(0, slice_(.86), 1.3); t(12, tear(.85), 1.0); t(110, wet(.9), .75); t(520, drip(.85), .25)
def blood_spat(t): t(0, wet(1.25, .3), .8); t(260, drip(1.2), .2)

def crack(p=1.0): return add((take(222521, 5.9, 6.7, p, 45, 5000, .002, .3, .2), 1), (take(1703, .03, .7, p, 45, 7000, .001, .3, .18), .9), (take(403, 4.3, 4.9, p, 200, 8000, .02, .4), .4))   # the stone under the chop
def tread(p=.8): return add((take(813056, .42, .95, p, 50, 4000, .003, .2, .16), 1), (step(.7), .5))   # something heavy puts its foot down


def fitting_1(t):   # the plates come away one after another, hang and wait, and go home again when it does not fit
    t(290, step(.9), .45); t(420, suit(.9), .5)
    for i, (ms, p, a) in enumerate(((560, 1.0, .14), (600, 1.12, .54), (640, .9, .94), (690, 1.05, 4.34), (740, .85, .14))): t(ms, suit(p, a if i < 3 else .14), .55); t(ms + 5, tear(1.2, .22), .35)
    t(860, pull(.3, .75), .4); t(-1245, rise(add((take(760848, 3.9, 4.35, 1.1, 150, 9000, .05, .02), 1), (take(2604, .45, .8, 1.0, 100, 4000, .1, .02), .7)), 1.3), .8)
    t(1590, tear(.95, .3), .6); t(1600, suit(1.0), .5)
    for ms, p in ((1870, 1.0), (1900, .9), (1930, 1.08), (1960, .95)): t(ms, clap(p), .42)
    t(2010, suit(.85), .4)
def filled_1(t):   # it pours itself out; what stands up is heavy
    t(330, wet(.75, .5), .55); t(420, pull(.45, .55), .8); t(640, rise(take(398908, 2.7, 3.2, .75, 60, 3500, .1, .1), .8), .55); t(850, tread(.75), .9); t(-1160, glide(.32, .72), 1.05)
def filled_2(t): t(20, tread(.85), .5); t(-320, glide(.26, .78), 1.0); t(560, tread(.75), .6)
def filled_3(t):   # it lifts the glaive and the ropes groan; a breath of nothing; it falls
    t(120, pull(.5, .6), .7); t(330, take(481642, .95, 1.75, .8, 60, 3500, .15, .25), .55); t(860, pull(.34, .8), .6); t(-1330, glide(.24, .62), 1.2); t(1350, crack(.85), 1.15); t(1352, boom(.8, .75, .28), .9); t(1720, wet(.65, .6), .55); t(2150, suit(.9), .4)
def blood_through(t): t(0, clap(.72), 1.35); t(8, clap(.95), .9); t(15, take(536528, .26, .55, .7, 80, 6000, .0006, .12, .08), .9); t(20, boom(.4, .85, .12), 1.0); t(80, wet(1.0, .35), .5); t(200, pull(.2, 1.1), .3)   # shut round him, and it presses
def blood_great(t): t(0, slice_(.74), 1.35); t(4, boom(.45, .8, .14), 1.0); t(80, wet(.95), .5)
def blood_chop(t): t(0, slice_(.62), 1.4); t(10, tear(.7), .9); t(0, boom(.7, .7, .22), 1.1); t(160, wet(.8, .5), .5); t(620, drip(.9), .2)


CLIPS = {"atk_fitting": (fitting_1, None), "atk_filled_1": (filled_1, None), "atk_filled_2": (filled_2, None), "atk_filled_3": (filled_3, None), "atk_loose_1": (loose_1, None), "atk_loose_2": (loose_2, None)}
EVENTS = {"bloodThrough": blood_through, "bloodGreat": blood_great, "bloodChop": blood_chop, "bloodCut": blood_cut, "bloodTorn": blood_torn, "bloodSpat": blood_spat}
if __name__ == "__main__": sys.exit(run(__doc__, "enemy_bloodmail", "bloodmail", "bmv", CLIPS, EVENTS))
