#!/usr/bin/env python3
"""King Auremont's six attacks since 2026-12-27: molten gold. A great mass of metal that groans as it moves, thick gold that pours and slaps, sizzles on armour and on stone, and gold that has set and breaks:
dull, dense, heavy pieces, never a bright clink. Few layers, hardly processed; nothing at all before his great blows.
  <venv python> -I tools/audio/synth_auremont_skills.py <out> [wire <project>]   (tools/audio/literal.py; synth_auremont.py keeps his states and his scenes)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from literal import N, add, boom, fade, rise, run, soft, take  # noqa: E402,F401

HUSH = {"atk_decree_3": [("hush:1000", 600)], "atk_grasp_4": [("hush:1000", 500)], "atk_tribute_4": [("hush:1000", 850)], "atk_throne_5": [("hush:1000", 0)], "atk_nights_6": [("hush:1000", 0)], "atk_noon_5": [("hush:1400", 0)], "atk_noon_9": [("hush:1400", 330)]}


def late(fn, d): return lambda t: fn(lambda ms, x, g=1.0: t(ms - d if ms < 0 else ms + d, x, g))   # the same, d ms further into the clip
def groan(a, d, p=.62): return take(556714, a, a + d * p, p, 45, 2600, .12, .25)   # so much metal does not like to be moved
def mass(d, p=.6): return take(885125, 1.9, 1.9 + d * p, p, 34, 420, .2, .3)   # what it weighs, in the air
def slap(p=.62): return add((take(442773, .02, .75, p, 60, 3400, .001, .35, .20), 1), (take(641040, .0, .5, p, 60, 3000, .001, .2, .12), .9))   # thick gold comes down flat
def pour(d, p=.55): return take(442773, .25, .25 + d * p, p, 90, 2600, .03, d * .5)
def sizzle(d, p=.8): return fade(add((take(395864, 19.6, 19.6 + d * p, p, 500, 7000, .004, d * .6), 1), (take(90143, .0, min(1.2, d * p), p, 400, 6000, .004, d * .6), .6)), 1.2)
def ore(a, d, p=.5): return take(363089, a, a + d * p, p, 90, 4200, .002, d * .4)   # pieces of gold, large ones
def sack(p=.5): return take(733333, 1.9, 2.75, p, 60, 3200, .001, .5, .3)
def crack(p=.55): return take(268862, .52, .86, p, 90, 4200, .0006, .15, .1)
def iron(p=.6): return take(841804, .0, .5, p, 50, 2200, .001, .3, .14)   # a dull blow in the middle of the mass


def decree_1(t): t(180, mass(1.3), .8); t(240, groan(1.0, 1.1, .6), .7); t(-1490, rise(pour(.2, .8), 1.6), .5); t(1500, slap(.66), 1.15); t(1500, boom(.4, .8, .12), .8); t(1505, iron(.7), .4); t(1640, pour(.7), .45)
def decree_2(t): t(20, groan(2.2, .5, .66), .55); t(-440, rise(pour(.2, .8), 1.6), .5); t(450, slap(.56), 1.3); t(450, boom(.45, .7, .15), 1.0); t(455, iron(.6), .5); t(600, pour(.8, .5), .5)
def decree_3(t):   # he takes it up as high as he can; nothing; all of it, at once
    t(0, groan(2.6, .75, .5), .8); t(0, rise(mass(.65), .6), .7); t(-1392, rise(add((take(814881, 1.9, 2.4, 1.4, 60, 2200, .1, .01), 1), (pour(.3, .7), .5)), 2.2), .55)
    t(1400, add((take(814046, .02, 1.6, .72, 32, 2600, .001, .9, .5), 1), (take(465807, 0, .7, .6, 45, 2600, .0006, .4, .2), 1.0), (iron(.45), .8)), 1.6); t(1402, slap(.46), 1.2); t(1500, pour(.9, .42), .6)
    t(1720, crack(.6), .35); t(1900, groan(3.4, .3, .8), .3); t(2055, crack(.42), .8); t(2065, sack(.46), .9); t(2130, ore(6.5, .75, .46), .8); t(2230, iron(.8), .3); t(2360, sack(.6), .45)
def gold_on(t): t(0, sizzle(.75), .9); t(20, sack(.7), .35); t(120, pour(.4, .9), .3)   # it is on him
def gold_coat(t): t(0, sizzle(1.1, .7), 1.0); t(60, pour(.5, .8), .4)



def fling(d=.3, p=.8): return add((take(442773, .3, .3 + d * p, p, 300, 5000, .05, .1), .8), (take(475135, .1, .1 + d * p * .9, p * .9, 200, 4000, .06, .08), .5))   # a rope of it through the air
def smack(p=.8): return add((take(521958, .64, 1.0, p, 80, 4200, .001, .2, .1), 1), (take(641040, 0, .4, p, 70, 3600, .001, .16, .09), .9), (boom(.25, 1.0, .07), .7))   # a wet hand of metal on him
def grasp_1(t): t(350, groan(.9, .5, .9), .4); t(430, pour(.9, .75), .4); t(-1490, rise(fling(.36), 1.5), .8); t(1500, smack(.82), 1.25); t(1500, iron(.8), .35); t(1640, pour(.45, .7), .35)
def grasp_2(t): t(-195, rise(fling(.22, 1.0), 1.4), .7); t(200, smack(1.0), 1.15); t(215, fling(.35, .7), .6)
def grasp_3(t): t(20, groan(2.2, .2, 1.0), .3); t(-245, rise(fling(.25, .8), 1.5), .8); t(250, slap(.66), 1.35); t(252, iron(.62), .6); t(360, pour(.5, .6), .45)
def grasp_4(t):   # the gold on the floor gets up and goes home; the fist shuts on it; nothing; through him
    t(260, rise(add((take(363089, 5.4, 5.4 + .85 * .62, .62, 120, 3000, .15, .02), .8), (mass(.8, .8), .9)), 1.3), .8); t(300, rise(groan(3.0, .8, .55), 1.2), .9); t(-1335, rise(pour(.18, 1.0), 1.5), .5)
    t(1350, add((take(441593, .28, 1.6, .85, 34, 2800, .001, .7, .38), 1), (smack(.62), 1.0), (iron(.5), .8)), 1.6); t(1365, take(556714, 1.3, 1.75, 1.0, 90, 4200, .002, .2, .12), .8); t(1470, pour(.6, .5), .45)
def gold_through(t): t(0, sizzle(.8, .75), .7); t(10, take(268862, .52, .8, .8, 120, 4500, .001, .12, .08), .6); t(430, crack(.5), .9); t(440, sack(.52), .8); t(520, ore(6.6, .5, .5), .7)   # it stands out of his back, and comes down



def grip(p=.6): return add((slap(p + .05), 1.0), (iron(p), .8), (take(841804, .0, .45, p * .8, 45, 1800, .001, .28, .12), .7), (boom(.3, .9, .1), .7))   # four fingers of cast gold shut on him
def tribute_1(t): t(60, mass(1.0), .7); t(640, rise(add((pour(.35, .75), 1), (groan(1.0, .35, .75), .8)), 1.4), .8); t(1010, groan(2.2, .55, .7), .35); t(-1590, rise(groan(3.0, .22, 1.0), 1.4), .5); t(1600, grip(.66), 1.35); t(1700, groan(1.3, .4, .6), .55)
def tribute_2(t): t(0, rise(pour(.3, .7), 1.4), .5); t(-495, rise(mass(.25, 1.0), 1.5), .8); t(500, grip(.58), 1.35); t(600, groan(2.6, .3, .7), .5)
def tribute_3(t): t(0, rise(pour(.25, .9), 1.4), .5); t(-345, rise(mass(.22, 1.0), 1.5), .8); t(350, grip(.74), 1.35); t(440, groan(1.8, .3, .8), .5)
def tribute_4(t):   # it comes up out of a pool, all round him; it waits; it shuts and wrings him
    t(60, rise(add((take(363089, 5.4, 6.1, .55, 60, 2400, .1, .2), .8), (pour(.7, .5), .9), (mass(.8, .7), .8)), 1.2), .9); t(520, groan(1.0, .5, .6), .45)
    t(1350, add((take(814046, .02, 1.2, .8, 34, 2600, .001, .6, .34), 1), (grip(.46), 1.1), (iron(.4), .8)), 1.6); t(1450, groan(2.6, .5, .5), .75); t(1650, groan(1.3, .3, .55), .55)
def gold_owed(t): t(120, rise(fling(.3, .7), 1.2), .5); t(200, pour(.5, .85), .6); t(480, iron(1.0), .3)   # what he owes runs across and is swallowed



def tap(p=.6): return add((take(841804, .0, .22, p, 60, 2400, .001, .16, .09), 1), (crack(p), .5))   # one finger on the arm of the chair
def runs(d=.14): return add((take(268862, .52, .52 + d * .7, .7, 90, 4500, .002, .05), .6), (pour(d + .1, .95), .8))   # it comes through the floor to him
def spout(p=.7): return add((take(465807, 0, .55, p, 50, 2800, .001, .25, .14), .9), (slap(p), 1.0), (take(442773, .1, .8, p * .9, 110, 4200, .004, .4, .2), .9))   # and stands up under him, heavy
def throne_1(t):   # the whole chair shoulders its way up out of the ground, and sets
    t(560, rise(mass(.5, .7), .8), .9); t(620, add((take(814046, .02, 1.0, .62, 34, 1800, .02, .6, .4), .8), (sack(.42), .8)), 1.0); t(640, ore(5.4, 1.0, .5), .9); t(700, groan(1.0, .8, .5), .8); t(1180, iron(.42), 1.0); t(1200, sack(.6), .5)
    t(2560, tap(), .8); t(2565, runs(), .7); t(2700, spout(.72), 1.35); t(2860, pour(.4, .7), .35)
def throne_2(t): t(150, tap(.66), .8); t(155, runs(), .7); t(290, spout(.80), 1.35); t(450, pour(.4, .8), .35)
def throne_3(t): t(490, tap(.55), .8); t(495, runs(), .7); t(630, spout(.62), 1.4); t(790, pour(.5, .65), .4)
def throne_4(t): t(60, rise(groan(2.6, 1.0, .6), 1.2), .5); t(1340, add((iron(.45), 1), (crack(.5), .6)), 1.1); t(1345, runs(), .8); t(1480, add((take(814046, .02, 1.2, .8, 34, 2800, .001, .6, .34), 1), (spout(.5), 1.1)), 1.6); t(1680, pour(.7, .55), .5)
def throne_5(t):   # he takes hold of the chair and all of it comes with him
    t(480, add((take(268862, .52, .9, .45, 60, 3800, .001, .2, .12), 1), (groan(3.0, .45, .55), .9)), 1.0); t(560, ore(6.0, .4, .55), .8); t(-1042, rise(mass(.3, .9), 2.0), 1.0)
    t(1050, add((take(814046, .02, 1.5, .72, 32, 2800, .001, .9, .5), 1), (sack(.42), 1.0), (iron(.4), .9)), 1.6); t(1060, slap(.5), 1.0); t(1130, ore(6.5, .8, .5), .9); t(1300, sack(.55), .6); t(1480, ore(6.9, .5, .7), .5); t(1500, pour(.6, .6), .35)



def through(p=.8): return add((smack(p), 1.0), (iron(p * .9), .5), (fling(.22, p), .6))   # a globe of it goes right through him
def white(p=1.05): return add((smack(p), 1.0), (take(733333, 1.9, 2.3, 1.0, 200, 5200, .001, .22, .14), .7), (boom(.25, .9, .1), .6))   # the silver one: harder, clearer, no ring
def nights_1(t): t(380, rise(add((pour(.45, .8), 1), (groan(1.0, .5, .9), .7)), 1.3), .8); t(830, rise(add((pour(.4, 1.15), 1), (groan(2.2, .4, 1.15), .7)), 1.3), .7); t(1300, groan(1.3, .5, .7), .35); t(-1940, rise(fling(.24, .75), 1.8), .9); t(1950, through(.72), 1.35); t(2080, pour(.4, .7), .35)
def nights_2(t): t(-410, rise(fling(.34, 1.05), 1.8), .8); t(420, white(1.0), 1.35); t(540, pour(.35, 1.1), .35)
def nights_3(t): t(-590, rise(fling(.24, .8), 1.8), .8); t(600, through(.82), 1.35); t(700, pour(.35, .8), .3)
def nights_4(t): t(-212, rise(fling(.18, 1.1), 1.8), .8); t(220, white(.92), 1.4); t(330, pour(.4, 1.0), .4)
def nights_5(t):   # round and round him, faster and faster, then the silver one once more
    for i, ms in enumerate((130, 420, 660, 850, 1000)): t(ms, rise(fling(.26 - .03 * i, .7 + .08 * i if i % 2 == 0 else 1.0 + .06 * i), .9), .45 + .09 * i)
    t(200, rise(groan(3.0, .9, .7), 1.4), .45); t(1320, white(.82), 1.5); t(1430, pour(.35, 1.0), .35)
def nights_6(t):   # he claps his hands: the two shut on him, run into one, set, crack and come down
    t(-483, rise(add((fling(.2, .7), 1), (mass(.4, .9), .8)), 2.0), .7)
    t(490, add((take(814046, .02, 1.5, .76, 32, 2800, .001, .8, .45), 1), (through(.5), 1.0), (white(.62), .9), (iron(.4), .9), (boom(.6, .7, .2), 1.0)), 1.9); t(600, sizzle(.5, .7), .5); t(760, groan(3.4, .3, .7), .5)
def gold_shell(t): t(0, sizzle(.9, .7), .5); t(355, crack(.42), 1.0); t(365, sack(.46), 1.0); t(420, ore(6.5, .7, .48), .9); t(540, iron(.75), .35); t(640, sack(.6), .45)   # what has set round him cracks and comes down



def rope(d=.26, p=.7): return rise(add((fling(d, p), 1), (pour(d, p), .5)), 1.6)
def dark(p=.6): return add((slap(p), 1.0), (iron(p * .8), .9), (crack(p * .9), .55), (boom(.3, .8, .1), .7))   # the same out of the black sun: colder, harder, nearly stone
def noon_1(t):   # the floor gives, and all the gold there is climbs out of it
    t(330, crack(.45), .8); t(350, add((take(814046, .02, 1.2, .55, 32, 1700, .02, .8, .5), .8), (sack(.4), .7)), .9); t(420, pour(2.0, .45), .8); t(700, rise(mass(1.9, .5), .7), 1.0); t(1100, groan(1.0, 1.5, .45), .6); t(2100, pour(.6, .7), .35)
    t(-2995, rope(.28, .72), .9); t(3000, slap(.60), 1.3); t(3000, iron(.7), .4); t(3130, pour(.45, .6), .4)
def noon_2(t): t(-345, rope(.26, .85), .9); t(350, slap(.70), 1.3); t(355, iron(.8), .35); t(470, pour(.4, .75), .35)
def noon_3(t): t(-495, rope(.28, .62), 1.0); t(500, slap(.52), 1.4); t(502, iron(.6), .5); t(640, pour(.5, .55), .4)
def noon_4(t):   # he throws himself open: three at once
    t(120, groan(1.3, .5, .55), .4); t(-690, rope(.3, .55), 1.0); t(-690, rope(.26, .85), .6); t(700, add((take(814046, .02, 1.1, .82, 34, 2800, .001, .6, .34), .9), (slap(.45), 1.1), (iron(.5), .7)), 1.5); t(860, pour(.8, .5), .5)
    t(1130, sizzle(1.3, .55), .55); t(1200, groan(2.6, 1.0, .42), .75); t(1500, crack(.42), .5); t(1750, crack(.36), .6)   # the fist: it sets, black
def noon_5(t): t(20, iron(.36), .9); t(30, groan(3.4, .7, .4), .5); t(-1395, rope(.24, .5), .9); t(1400, dark(.60), 1.35); t(1500, ore(6.0, .3, .6), .45)
def noon_6(t): t(-275, rope(.24, .6), .8); t(280, dark(.70), 1.35)
def noon_7(t): t(-215, rope(.2, .55), .8); t(220, dark(.62), 1.4)
def noon_8(t): t(-195, rope(.18, .5), .8); t(200, dark(.50), 1.5); t(330, ore(6.0, .4, .5), .5)
def noon_9(t):   # everything that lies about goes up into it; he takes hold of it, strains, and hauls it down; nothing; all of it
    t(380, rise(add((take(363089, 5.4, 6.0, .6, 100, 3000, .15, .02), .7), (pour(.8, .7), .6), (mass(.9, .6), .9)), 1.2), .9); t(620, groan(1.0, .75, .36), .95); t(900, groan(2.6, .45, .5), .7)
    t(1730, add((take(814046, .02, 2.0, .60, 30, 2800, .001, 1.3, .7), 1.1), (take(465807, 0, .9, .5, 38, 2600, .0006, .5, .25), 1.1), (iron(.32), 1.0), (sack(.36), .9), (boom(.8, .6, .3), .9)), 2.0); t(1735, slap(.40), 1.3); t(1790, crack(.40), .8); t(1880, ore(6.5, .8, .42), .7); t(1900, pour(1.0, .42), .7)
    t(2150, rise(add((pour(.9, .7), 1), (fling(.8, .5), .5)), .9), .7); t(2980, iron(.45), .55)   # and it goes home into his chest


CLIPS = {"atk_decree_1": (decree_1, 1380), "atk_decree_2": (decree_2, 330), "atk_decree_3": (decree_3, 1180),
         "atk_grasp_1": (late(grasp_1, 100), 1580), "atk_grasp_2": (late(grasp_2, 100), None), "atk_grasp_3": (late(grasp_3, 150), None), "atk_grasp_4": (late(grasp_4, 50), 1390),
         "atk_tribute_1": (tribute_1, 1580), "atk_tribute_2": (tribute_2, None), "atk_tribute_3": (tribute_3, None), "atk_tribute_4": (tribute_4, 1340),
         "atk_throne_1": (throne_1, 2540), "atk_throne_2": (throne_2, None), "atk_throne_3": (throne_3, None), "atk_throne_4": (throne_4, 1330), "atk_throne_5": (throne_5, 1040),
         "atk_nights_1": (nights_1, 1930), "atk_nights_2": (nights_2, None), "atk_nights_3": (nights_3, None), "atk_nights_4": (nights_4, None), "atk_nights_5": (nights_5, 1310), "atk_nights_6": (nights_6, 480),
         "atk_noon_1": (noon_1, 2700), "atk_noon_2": (noon_2, None), "atk_noon_3": (noon_3, None), "atk_noon_4": (noon_4, None), "atk_noon_5": (noon_5, 1130), "atk_noon_6": (noon_6, None), "atk_noon_7": (noon_7, None), "atk_noon_8": (noon_8, None), "atk_noon_9": (noon_9, 1720)}
EVENTS = {"goldOn": gold_on, "goldCoat": gold_coat, "goldThrough": gold_through, "tributeDrain": gold_owed, "goldShell": gold_shell}
if __name__ == "__main__":
    r = run(__doc__, "enemy_auremont", "auremont", "aug", CLIPS, EVENTS, volume={"aug_goldon": -9, "aug_goldcoat": -7, "aug_decree_1a": -3, "aug_decree_1b": -3.5, "aug_decree_2a": -3, "aug_decree_2b": -3, "aug_grasp_1a": -4, "aug_grasp_1b": -1.5, "aug_grasp_2a": -4, "aug_grasp_3a": -2.5, "aug_grasp_4a": -3, "aug_goldthrough": -4, "aug_tributedrain": -7, "aug_goldshell": -4, "aug_tribute_1a": -4, "aug_tribute_1b": -2, "aug_tribute_2a": -2.5, "aug_tribute_3a": -2.5, "aug_tribute_4a": -4, "aug_throne_1a": -3, "aug_throne_1b": -2.5, "aug_throne_2a": -2.5, "aug_throne_3a": -2.5, "aug_throne_4a": -8, "aug_throne_4b": -1.5, "aug_throne_5a": -4, "aug_nights_1a": -6, "aug_nights_1b": -3.5, "aug_nights_2a": -4.5, "aug_nights_3a": -4, "aug_nights_4a": -4, "aug_nights_5a": 2, "aug_nights_5b": -3.5, "aug_nights_6a": -5, "aug_noon_1a": -3, "aug_noon_1b": -4, "aug_noon_2a": -4, "aug_noon_3a": -3.5, "aug_noon_4a": -2.5, "aug_noon_5a": -5, "aug_noon_5b": -3.5, "aug_noon_6a": -4, "aug_noon_7a": -4, "aug_noon_8a": -3, "aug_noon_9a": -3}, drive=1.8)
    if r == 0 and "wire" in sys.argv:      # the silence before a great blow stays a layer of the clip
        p = Path(sys.argv[sys.argv.index("wire") + 1]) / "data/audio.json"; a = json.loads(p.read_text())
        for c, h in HUSH.items(): L = a["enemies"]["enemy_auremont"]["clips"][c]["layers"]; L[1:1] = [{"key": k, "delayMs": ms} for k, ms in h]
        p.write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n")
    sys.exit(r)
