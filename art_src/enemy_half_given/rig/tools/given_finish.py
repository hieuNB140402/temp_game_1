"""Finish It, 3 blows, from his place. He does what they came to do: he turns the altar's knife on his own cut and drives it in. The cut is a door; the point comes out of another one, by the hero. In from before him: it comes at the hero's back.
Down from above: it comes down on his head. Then he tears it out and swings it over, and the whole of it comes through. inside(): the blade always points at the cut, and only what has not gone in is drawn."""
import math

import given_pose as pp
from cut_parts import IN_HIM
from given_pose import clip, plus, pulse, span

HIT_1, HIT_2, HIT_3, G2, G3 = 1.10, 0.38, 0.62, 0.70, 1.00
IN_1, IN_2, OUT_3 = HIT_1 - 0.07, HIT_2 - 0.07, HIT_3 - 0.13               # it goes in, and the point is there a moment later
FEET = {"fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "wl": 1, "wr": 1}
UP = dict(FEET, hip=(1.0, 8.0, 0), tor=-6, head=14, pl=(-12.0, -26.0, 14), sw=8, pr=(8.0, 0.0, -50), padl=10, padr=2, hot=1, front=1)
AIM = dict(FEET, hip=(4.0, 5.0, 5), tor=8, head=-14, pl=(-8.0, -31.0, 74), sw=36, pr=(12.0, -5.0, -78), padl=16, padr=-6, hot=2, heat=5, front=1)
RAM = dict(FEET, hip=(-1.0, 13.0, -8), tor=-14, head=4, pl=(3.0, -13.0, 74), sw=40, pr=(8.0, 6.0, -64), padl=0, padr=6, hot=2, heat=10, front=1)
HALF = dict(FEET, hip=(2.0, 6.0, 2), tor=0, head=-2, pl=(-1.0, -41.0, 92), sw=52, pr=(12.0, -6.0, -80), padl=18, padr=-6, hot=2, heat=7, front=1)
DOWN = dict(FEET, hip=(0.0, 16.0, -8), tor=-14, head=20, pl=(6.0, -23.0, 100), sw=54, pr=(8.0, 8.0, -60), padl=4, padr=6, hot=2, heat=10, front=1)
GRIP = dict(FEET, hip=(1.0, 19.0, -10), tor=-20, head=12, pl=(4.0, -16.0, 90), sw=50, pr=(7.0, 11.0, -60), padl=0, padr=8, hot=2, heat=10, front=1)
TORN = dict(FEET, hip=(4.0, 2.0, 8), tor=14, head=-4, pl=(-6.0, -44.0, 34), sw=26, pr=(10.0, -6.0, -78), padl=20, padr=-6, hot=2, heat=2, front=1)
SWUNG = dict(FEET, hip=(-6.0, 12.0, -16), tor=-30, head=30, pl=(-18.0, 8.0, -50), sw=-44, pr=(14.0, -8.0, -92), padl=-6, padr=6, hot=2, heat=2, front=0)


def inside(iv: list):
    """iv [(from, to, gone in from, gone in to)]: in that time the blade is turned on the cut (eased in over 0.09 s)."""
    def post(t, p):
        for a, b, c, d in iv:
            if not a <= t < b: continue
            g = min(1.0, (t - a) / 0.09); g = g * g * (3 - 2 * g); x, y, w = R.world(p, "sword"); bx, by = R.at(57.5, 55.0); tx, ty = R.pivot["torso"]; X, Y, W = R.world(p, "torso"); dx, dy = pp.rot(bx - tx, by - ty, W); bx, by = X + dx, Y + dy
            want = math.degrees(math.atan2(by - y, bx - x)) + 114.55; p = dict(p); p["sword"] = (0, 0, p["sword"][2] + pp.wrap(want - w) * g)
            if c <= t < d:
                ex, ey = R.at(29.0, 66.0); sx, sy = R.pivot["sword"]; far = (math.dist((x, y), (bx, by)) - math.dist((ex, ey), (sx, sy))) / pp.G; k = min(IN_HIM[1:], key=lambda q: abs(q[1] - far))[0]; hot, _, front = p["_st"]; p["_st"] = (hot, k, front)
        return p
    return post


R = None


def one(r, S) -> dict:
    d = round(HIT_1 + G2 - HIT_2, 4); still = plus(AIM, hip=(1.0, -1.0, 2), tor=4, head=-3, pl=(-1.0, -1.0, 0))
    keys = [(0.0, S), (0.12, dict(plus(S, hip=(0, -2.0, 4), tor=8, pl=(-4.0, -20.0, 28), sw=16), front=1), "i"), (0.22, UP, "o"), (0.40, AIM, "s"), (0.56, plus(AIM, tor=1, pl=(0.4, 0.6, 0)), "l"), (IN_1 - 0.09, still, "s"), (IN_1, RAM, "i"), (IN_1 + 0.08, plus(RAM, hip=(-0.8, 1.8, -2), tor=-4, head=-6), "o"), (d, plus(RAM, hip=(0, 1.0, 0), tor=-2), "s")]
    return clip(r, keys, d, hit=HIT_1, fx={"gape": span(d, (0.44, d)), "spray": pulse(IN_1, d)}, post=inside([(0.31, d + 1, IN_1 - 0.055, d + 1)]))


def two(r, S) -> dict:
    d = round(HIT_2 + G3 - HIT_3, 4)
    keys = [(0.0, plus(RAM, hip=(0, 1.0, 0), tor=-2)), (IN_2 - 0.09, HALF, "s"), (IN_2 - 0.05, plus(HALF, hip=(0.6, -1.0, 1), tor=2, pl=(0, -1.0, 0)), "s"), (IN_2, DOWN, "i"), (IN_2 + 0.08, plus(DOWN, hip=(-0.6, 1.8, -1), tor=-4, head=-6), "o"), (d, GRIP, "s")]
    return clip(r, keys, d, hit=HIT_2, fx={"gape": span(d, (0, d)), "spray": pulse(IN_2, d)}, post=inside([(-1, d + 1, -1, d + 1)]))


def three(r, S) -> dict:
    d = HIT_3 + 0.66
    keys = [(0.0, GRIP), (0.30, plus(GRIP, hip=(0.4, 2.0, -2), tor=-4, head=-4), "s"), (OUT_3 - 0.05, plus(GRIP, hip=(0.6, 0.6, 0), tor=-1), "l"), (OUT_3 + 0.02, plus(AIM, hip=(1.0, -1.0, 2), tor=4, pl=(6.0, -8.0, 0), heat=2), "q"), (OUT_3 + 0.06, TORN, "l"), (HIT_3, SWUNG, "q"),
            (HIT_3 + 0.08, plus(SWUNG, hip=(-0.8, 2.4, -2), tor=-4, hot=2, heat=2), "o"), (HIT_3 + 0.22, plus(SWUNG, hip=(0, 3.0, -1), tor=-4, hot=1, heat=1), "l"), (d - 0.12, plus(S, hip=(0, 3.0, -2), tor=-4, hot=1, heat=0), "s"), (d, dict(S, hot=0), "s")]
    return clip(r, keys, d, hit=HIT_3, fx={"gape": span(d, (0, HIT_3 + 0.1)), "spray": pulse(OUT_3, d)}, post=inside([(-1, OUT_3 + 0.02, -1, OUT_3 + 0.02)]))


def build(r, S) -> dict:
    global R; R = r; return {"atk_finish_1": one(r, S), "atk_finish_2": two(r, S), "atk_finish_3": three(r, S)}


META = {}
