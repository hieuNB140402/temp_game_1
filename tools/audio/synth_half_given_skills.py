#!/usr/bin/env python3
"""The Half-Given's three attacks since 2026-12-27: a great knife without a ring to it, paving that gives, flesh torn and sinews that snap, clotted blood that stands up and cracks. Hardly processed, no growl laid over a blow.
  <venv python> -I tools/audio/synth_half_given_skills.py <out> [wire <project>]   (tools/audio/literal.py; synth_half_given.py keeps his states and his entrance)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from literal import N, add, boom, fade, plate, rise, run, soft, step, take  # noqa: E402,F401


def gasp(p=.85, d=.4): return take(798649, .5, .5 + d * p, p, 100, 5000, .04, .12)   # his breath, short
def air(d=.24, p=.8): return add((take(1476, max(0, .36 - d * p), .36, p, 120, 8000, .04, .02), .7), (take(2604, .45, .45 + d * p, p, 60, 3800, d * .4, .02), 1))   # so much iron through the air
def hew(p=.7): return add((take(524312, 0., 1.1, p, 50, 6500, .0008, .4, .2), 1), (take(536528, .26, .5, p, 70, 6000, .0006, .1, .06), 1), (take(109360, 0., .7, p, 60, 6000, .0008, .3, .16), .7), (boom(.5, .7, .16), .9))   # it stands in the stone
def part(p=.8): return add((take(522168, 0., .4, p, 80, 7000, .0006, .12, .10), 1), (take(536528, .26, .5, p * .9, 70, 6000, .0006, .1, .07), .9), (boom(.3, .85, .08), .8))   # one thing cut in two
def tear(p=.8, d=.6): return take(530919, .0, d * p, p, 80, 6500, .001, .2, .16)   # flesh
def snap(p=1.0): return add((take(1511, .0, .12, p * 1.1, 200, 9000, .0005, .05, .02), .7), (take(530919, .02, .14, p * 1.5, 200, 8000, .0005, .06, .03), 1))   # a sinew goes
def wet(p=1.0, d=.4): return take(414296, 1.26, 1.26 + d * p, p, 80, 6000, .002, .2, .14)
def grit(p=.9, d=.8): return take(703247, .2, .2 + d * p, p, 150, 7000, .02, .3)
def drag(d, p=.8): return add((take(844329, 9.0, 9.0 + d * p, p, 120, 6000, .04, .03), 1), (take(664929, 1.9, 1.9 + d * p, p, 90, 4000, .04, .03), .6))   # the edge comes out of the stone


def loose_1(t):   # a breath, he throws himself up; nothing; the knife comes down through all of it
    t(60, gasp(.8), .5); t(490, step(.7), .9); t(500, grit(1.0, .3), .4); t(-1080, air(.34, .62), 1.05); t(1100, hew(.68), 1.15); t(1190, grit(.85, .9), .5)
def loose_2(t):   # it sticks; he tears it loose and it goes up through him again
    t(30, gasp(1.0, .22), .35); t(-315, rise(drag(.26, .8), 1.4), .9); t(318, take(524312, 0., .4, .95, 80, 6500, .0008, .15, .08), .7); t(-405, air(.12, .95), .8); t(430, air(.28, .75), .5); t(960, step(.75), .7)
def flesh_cloven(t): t(0, part(.78), 1.25); t(8, tear(.72), 1.05); t(130, snap(.9), .5); t(205, snap(1.1), .45); t(290, snap(.8), .5); t(330, wet(.9), .4)
def flesh_ripped(t): t(0, part(.95), 1.1); t(6, tear(.95), 1.15); t(120, snap(1.15), .5); t(220, snap(.95), .5); t(340, wet(1.1, .3), .35)


def stretch(d, p=.8): return rise(add((take(664929, 1.9, 1.9 + d * p, p, 120, 4500, .04, .02), 1), (take(530919, .9, .9 + d * p, p * .8, 100, 3500, .04, .02), .8)), .9)   # skin under strain
def stands(p=.85): return add((take(385966, .0, .4, p, 80, 6500, .001, .12, .08), 1), (take(536528, .26, .5, p, 70, 6000, .0006, .1, .06), .9), (take(109360, 0., .5, p * 1.2, 150, 7000, .0008, .15, .08), .5))   # hardened blood shoots up out of the stone
def breaks(p=1.1): return add((take(524312, 0., .7, p, 160, 8000, .001, .25, .12), .9), (take(703247, .2, .9, p * 1.2, 200, 8000, .01, .3), .7))   # it cracks and falls to pieces


def blood_1(t):   # he opens his own cut with the edge, throws what is on it; it lies there, works, and gets up
    t(200, gasp(.8), .4); t(330, tear(.75, .5), .8); t(-800, air(.26, .8), .8); t(800, wet(1.05, .4), .6)
    for ms, p in ((1010, 1.2), (1060, .95), (1115, 1.1), (1180, .85)): t(ms, wet(p, .25), .45)
    t(-1440, stretch(.24, .8), .7); t(1446, stands(.95), 1.0); t(1760, breaks(1.2), .55)
def blood_2(t): t(-285, stretch(.22, .75), .7); t(288, stands(.85), 1.05); t(600, breaks(1.1), .55)
def blood_3(t): t(40, gasp(.72, .5), .5); t(-500, stretch(.40, .55), 1.0); t(524, stands(.66), 1.2); t(528, boom(.6, .65, .2), 1.0); t(530, hew(.8), .6); t(960, breaks(.85), .8); t(1120, breaks(1.0), .4)
def blood_pierced(t): t(0, part(1.05), 1.0); t(6, tear(1.05, .4), 1.0); t(150, snap(1.1), .45); t(230, wet(1.1, .3), .35)
def blood_impaled(t): t(0, part(.72), 1.25); t(6, tear(.66), 1.15); t(10, boom(.4, .7, .14), .8); t(180, snap(.9), .45); t(270, snap(1.05), .4); t(380, wet(.85), .4)
def finish_1(t):   # a scratch in the air; he turns the knife on himself and leans on it, and it comes out over there
    t(150, air(.3, .9), .45); t(640, take(844329, 9.0, 9.3, 1.3, 400, 7000, .03, .12), .35); t(700, stretch(.30, 1.0), .4); t(960, gasp(.7, .3), .35); t(1030, tear(.82, .6), 1.0); t(1040, part(.85), .7); t(1300, stretch(.18, .9), .5); t(1430, snap(.95), .4)
def finish_2(t): t(20, tear(1.0, .3), .55); t(-305, stretch(.22, 1.0), .5); t(-352, air(.12, .8), .8); t(325, tear(.75, .6), 1.0); t(335, part(.8), .75); t(600, stretch(.16, .9), .5); t(700, snap(1.05), .4)
def finish_3(t):   # he tears it out of himself, swings; the way opens as tall as he is and all of the blade comes through
    t(40, tear(.68, .7), .8); t(200, gasp(.65, .5), .45); t(330, tear(.6, .6), .7); t(-615, air(.32, .58), 1.25); t(618, boom(.5, .7, .16), .7); t(830, stretch(.22, .7), .6)
    for ms, p in ((900, .9), (960, 1.1), (1010, .8), (1090, 1.0)): t(ms, snap(p), .45)
    t(1140, wet(.8, .5), .5)
def knife_through(t): t(0, part(.9), 1.15); t(6, tear(.9, .5), 1.0); t(220, wet(1.1, .3), .35)
def knife_fallen(t): t(0, part(.78), 1.2); t(5, tear(.8, .5), 1.0); t(8, boom(.35, .8, .1), .7); t(240, wet(1.0, .3), .35)
def knife_severed(t): t(0, part(.62), 1.4); t(8, tear(.6, .7), 1.2); t(4, boom(.55, .65, .18), 1.1); t(170, snap(.85), .5); t(260, snap(1.0), .45); t(350, snap(.75), .45); t(430, wet(.75, .5), .5)


CLIPS = {"atk_loose_1": (loose_1, None), "atk_loose_2": (loose_2, None), "atk_blood_1": (blood_1, None), "atk_blood_2": (blood_2, None), "atk_blood_3": (blood_3, None), "atk_finish_1": (finish_1, None), "atk_finish_2": (finish_2, None), "atk_finish_3": (finish_3, None)}
EVENTS = {"fleshCloven": flesh_cloven, "fleshRipped": flesh_ripped, "bloodPierced": blood_pierced, "bloodImpaled": blood_impaled, "knifeThrough": knife_through, "knifeFallen": knife_fallen, "knifeSevered": knife_severed}
if __name__ == "__main__": sys.exit(run(__doc__, "enemy_half_given", "half_given", "hgv", CLIPS, EVENTS))
