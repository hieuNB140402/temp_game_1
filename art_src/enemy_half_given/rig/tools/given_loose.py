"""Broken Loose, 2 blows. Out of the crouch he leaps, high, the sword thrown back over his head, and comes down on the hero with all his weight behind the edge; it goes through him into the stone. He wrenches it out the way it went in,
and it comes up through him a second time; the swing carries him back to his place. The leap itself is lift(): a thrown body, not an ease. MARCH: when he is how far across."""
import math

import given_pose as pp
from given_pose import clip, plus

UP_AT, HIT_1, HIT_2, GAP, HIGH = 0.50, 1.10, 0.40, 0.70, 64.0              # HIGH in his own pixels
SINK = {"hip": (4.0, 18.0, -12), "tor": -30, "head": 24, "wl": 1, "pl": (8.0, 15.0, -34), "sw": -40, "ar": (0, 0, 0), "fl": (-10.0, 0, 0), "fr": (13.0, 0, 0), "kr": -1, "padl": 2, "padr": 10, "hot": 1}
RISE = {"fly": 1.0, "hip": (-3.0, -2.0, -8), "tor": -2, "head": 12, "wl": 1, "pl": (12.0, -28.0, 6), "sw": 6, "ar": (0, 0, 0), "fl": (4.0, 0, 0), "fr": (10.0, 0, 0), "kr": -1, "padl": 12, "padr": 4, "hot": 1}
HANG = {"fly": 1.0, "hip": (1.0, 0.0, 8), "tor": 14, "head": 0, "wl": 1, "pl": (22.0, -47.0, 52), "sw": 34, "ar": (0, 0, 0), "fl": (2.0, -21, 0), "fr": (14.0, -17, 0), "kr": -1, "padl": 18, "padr": 14, "hot": 2}
FALL = {"fly": 0.6, "hip": (-2.0, 0.0, -6), "tor": -2, "head": 14, "wl": 1, "pl": (20.0, -46.0, 44), "sw": 28, "ar": (0, 0, 0), "fl": (-5.0, -13, 0), "fr": (11.0, -11, 0), "kr": -1, "padl": 16, "padr": 12, "hot": 2}
HEW = {"hip": (-7.0, 16.0, -18), "tor": -34, "head": 32, "wl": 1, "pl": (-4.0, 18.0, -50), "sw": -46, "ar": (0, 0, 0), "fl": (-12.0, 0, 0), "fr": (12.0, 0, 0), "kr": -1, "padl": -8, "padr": 14, "hot": 2}
DEEP = plus(HEW, hip=(-1.0, 4.0, -2), tor=-4, head=-8, pl=(1.0, 1.0, 2), sw=2, padl=-4, padr=4, hot=2)
WIND = plus(HEW, hip=(3.0, 5.0, -2), tor=-6, head=-2, pl=(4.0, 2.0, -2), sw=-2, padr=4, hot=2)
RIP = {"hip": (0.0, 2.0, 2), "tor": -4, "head": 16, "wl": 1, "pl": (0.0, -20.0, -26), "sw": -20, "ar": (0, 0, 0), "fl": (-11.0, 0, 0), "fr": (12.0, 0, 0), "kr": -1, "padl": 12, "padr": 10, "hot": 2}
HIGHEST = {"hip": (4.0, 3.0, 12), "tor": 14, "head": 6, "wl": 1, "pl": (23.0, -46.0, 42), "sw": 28, "ar": (0, 0, 0), "fl": (-10.0, 0, 0), "fr": (11.0, 0, 0), "kr": -1, "padl": 18, "padr": 14, "hot": 1}
MARCH = {1: [(UP_AT - HIT_1, 0.0), (0.0, 1.0)], "home": (0.34, 0.58)}


def lift(t0: float, t1: float, high: float, r, held: list):
    """Between t0 and t1 the whole of him is in the air, on the way a thrown thing takes. held [(t, 0..1), ...]: how far the claw has hold of the hilt below the other hand; it goes where the hilt goes."""
    _, _, _, A, E, W = pp.ARMS["r"]; w0 = r.at(*W)
    def post(t, p):
        g = held[0][1]
        for (a, x), (b, y) in zip(held, held[1:]):
            if t >= a: q = min(1.0, (t - a) / (b - a)); g = x + (y - x) * q * q * (3 - 2 * q)
        if g > 0:
            x, y, a = r.world(p, "sword"); dx, dy = pp.rot(12.0, 26.0, a); q = dict(p); k = {"wr": 1.0, "pr": ((x + dx - w0[0]) / pp.G, (y + dy - w0[1]) / pp.G, a + 88.0), "ar": (0.0, 0.0, 0.0), "br": 1.0}; pp._arm(r, k, q, "r")
            for n in ("arm_r", "forearm_r", "hand_r"): p[n] = (p[n][0] + (q[n][0] - p[n][0]) * g, p[n][1] + (q[n][1] - p[n][1]) * g, p[n][2] + pp.wrap(q[n][2] - p[n][2]) * g)
        u = (t - t0) / (t1 - t0)
        if 0 < u < 1: x, y, a = p["hip"]; p["hip"] = (x, y - pp.G * high * 4 * u * (1 - u), a)
        return p
    return post


def one(r, S) -> dict:
    d = round(HIT_1 + GAP - HIT_2, 4); f = lambda q: UP_AT + (HIT_1 - UP_AT) * q
    keys = [(0.0, S), (0.26, SINK, "s"), (0.42, plus(SINK, hip=(0.6, 2.2, -2), tor=-4, head=3, hot=1), "s"), (UP_AT + 0.02, RISE, "q"), (f(0.24), plus(RISE, hip=(0, 0, 2), tor=3, hot=1), "l"), (f(0.56), HANG, "s"), (f(0.70), plus(HANG, tor=2, head=2, hot=2), "s"), (HIT_1 - 0.075, FALL, "i"), (HIT_1, HEW, "q"),
            (HIT_1 + 0.07, DEEP, "o"), (HIT_1 + 0.2, plus(DEEP, hip=(0, -1.0, 1), tor=1.4, hot=1), "s"), (d, plus(DEEP, hip=(0.4, -0.6, 0.6), tor=0.8, head=4, hot=1), "s")]
    return clip(r, keys, d, hit=HIT_1, post=lift(UP_AT, HIT_1 - 0.01, HIGH, r, [(0.08, 0.0), (0.27, 1.0)]))


def two(r, S) -> dict:
    a, b = (HIT_2 + q for q in MARCH["home"]); d = b + 0.42
    hop = {"fly": 0.6, "hip": (2.0, 2.0, 4), "tor": -8, "head": 14, "wl": 1, "pl": (-3.0, -8.0, -14), "sw": -20, "wr": 1, "pr": (8.0, -4.0, -40), "fl": (-3.0, 0, 0), "fr": (9.0, 0, 0), "kr": -1, "padl": 8, "padr": -4, "hot": 1}
    land = plus(S, hip=(2.0, 7.0, -4), tor=-9, head=5, pl=(1.0, 4.0, 1), pr=(3.0, 8.0, 12), hot=1)
    keys = [(0.0, plus(DEEP, hip=(0.4, -0.6, 0.6), tor=0.8, head=4, hot=1)), (0.18, WIND, "s"), (HIT_2 - 0.09, plus(WIND, hip=(0.6, 1.0, -1), tor=-1.5, hot=2), "l"), (HIT_2, RIP, "q"), (HIT_2 + 0.09, HIGHEST, "o"), (HIT_2 + 0.2, plus(HIGHEST, hip=(0.6, 0.8, 1), tor=1, hot=1), "s"), (a - 0.03, plus(HIGHEST, hip=(0, 9.0, -6), tor=-14, pl=(-6.0, 18.0, -20), sw=-14, hot=1), "s"),
            (a + 0.08, hop, "o"), (b - 0.02, plus(hop, hip=(0, 1.0, -2), hot=1), "l"), (b + 0.07, land, "o"), (d, dict(S, hot=0), "s")]
    return clip(r, keys, d, hit=HIT_2, post=lift(a, b, 13.0, r, [(HIT_2 + 0.22, 1.0), (HIT_2 + 0.42, 0.0)]))


def build(r, S) -> dict: return {"atk_loose_1": one(r, S), "atk_loose_2": two(r, S)}


META = {}
