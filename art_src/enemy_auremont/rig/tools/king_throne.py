"""The Ash Throne: he does not come to the hero at all. A seat of burnt stone breaks up out of the floor behind him, he sits, his chin on his fist, and lets his fingers fall on the arm of it; every tap
opens the floor under the hero: two quick, one late, then a hand lifted that does not fall, and falls after all. Then he gets up, and all that stone goes with his hand. ONE run of time (0 = the first
tap's fire). The throne, the cracks and the fire are fx/throne.py; the weight, the overlap and the breathing by body.py. He never leaves his place."""
import math

import body
from king_solve import at, clip, grips, ramp, reach

GAPS = (0.0, 0.45, 1.25, 2.90, 4.15); B2, B3, B4, B5 = GAPS[1:]
START, STOP = (-2.7, 0.16, 0.62, 1.42, 3.10), (0.40, 1.05, 1.60, 3.40, 5.6)
LINE, EARLY, HOME, SHOWN = 24.0, 0.0, 561.0, 0.7031 * 1.16
TAP = 0.14      # the finger falls that long before the fire stands under the hero: the crack runs across the floor in between
where = lambda t: HOME


def _p(hl, a, lean, head, **k) -> dict: return dict({"hl": hl, "al": (0, 0, LINE + a), "lean": lean, "head": head}, **k)


SEAT = dict(pel=(3.0, 15.0, 0), lf=(-12.0, -0.2, 0.0), rf=(2.5, 0.9, 0.0), kn=1.0, hr=(12.0, -19.0), er=1.0, ar=(0, 0, -34), sr=(2.5, 1.0), pad=6, gust=4)      # on the throne, his chin on his fist
CALL = _p((-20, -20), 14, 4, -5, hr=(-13, -7), core=1.9, pel=(0, 0.6, 0))
RISE = _p((-16, -42), 18, 6, -7, hr=(-13, -7), core=2.2, pel=(0.5, 0.2, 0), sl=(0, -2), gust=5)
DROP = _p((-6, -12), 6, -8, 5, core=1.2, **dict(SEAT, pel=(2.5, 10.0, 0), hr=(-2, -10)))
SIT = _p((-9, -8), 34, 6, 3, core=1.0, **SEAT)
UP = _p((-9, -21), 52, 6, 1, core=1.3, **SEAT)
DOWN = _p((-10, -6), 24, 6, 4, core=1.8, **SEAT)
HELD = _p((-10, -23), 50, 4.5, -3, core=0.6, **dict(SEAT, sl=(-0.5, -1.5)))
SLAM = _p((-10, -4), 16, 3, 6, core=2.2, **dict(SEAT, pel=(4.0, 16.0, 0)))
LEAVE = _p((-4, -8), 20, -13, 8, core=1.6, **dict(SEAT, pel=(0.5, 10.0, 0), hr=(-4, -8)))
TAKE = _p((4, -38), 10, 9, -5, core=2.4, hr=(-13, -7), sl=(3, -2), pel=(3.0, 1.0, -2), lf=(-7, -0.2, 0), rf=(-3, 0.9, 0), gust=6, wind=-4)
HURL = _p((-40, -28), 10, -13, 8, core=2.6, hr=(-13, -7), sl=(-4, 0), pel=(-3.0, 3.0, 2), lf=(-13, -0.2, 0), rf=(-1, 0.9, 0), pad=9, gust=8, wind=9)


def _tap(b: float) -> list: return [(b - TAP - 0.06, UP, "s"), (b - TAP, DOWN, "i"), (b - TAP + 0.12, dict(DOWN, hl=(-9.5, -7)), "o")]


RUN = [(-2.7, {}, "s"), (-2.25, CALL, "s"), (-1.80, RISE, "s"), (-1.50, dict(RISE, lean=7), "l"), (-1.18, DROP, "s"), (-0.88, SIT, "s"), (-0.55, SIT, "s"), (-0.34, UP, "s"), *_tap(0.0), *_tap(B2)[0:], (0.95, SIT, "s"), *_tap(B3),
       (1.62, SIT, "s"), (1.95, HELD, "s"), (B4 - TAP - 0.07, dict(HELD, hl=(-10, -24.5), core=0.35), "l"), (B4 - TAP, SLAM, "i"), (B4 + 0.10, dict(SLAM, hl=(-9.5, -5)), "o"), (3.28, LEAVE, "s"), (3.66, TAKE, "s"), (B5 - 0.24, dict(TAKE, lean=11, core=2.8), "s"), (B5 - 0.10, HURL, "i"), (B5 + 0.20, dict(HURL, lean=-11), "o"), (4.75, dict(HURL, hl=(-30, -20), lean=-6, lf=(-9, -0.2, 0)), "s"), (5.35, {}, "s")]
_flow = body.flow(lambda t: at(RUN, t + 0.045), -2.7, 6.0)
RIGHT = [(-9.0, 0), (-1.22, 1), (-1.05, 2), (3.30, 1), (3.52, 0)]


def _step(t: float, a: float, b: float, high: float) -> float: return high * math.sin(math.pi * (t - a) / (b - a)) if a < t < b else 0.0


def pose(t: float) -> dict:
    s = body.breath(_flow(t), t, 1.0 if t < 5.1 else max(0.0, 1 - (t - 5.1) / 0.3)); e = max(max(0.0, min(1.0, (t - 5.05) / 0.4)), 1 - min(1.0, max(0.0, (t + 2.7) / 0.3))); e = e * e * (3 - 2 * e)
    lift = _step(t, -1.36, -1.14, 3) + _step(t, 3.42, 3.62, 4) + _step(t, B5 - 0.23, B5 - 0.10, 6) + _step(t, 4.45, 4.70, 3) + _step(t, 4.95, 5.2, 2.5); s["lf"] = (s["lf"][0], s["lf"][1] - lift, s["lf"][2] - lift * 1.5); back = _step(t, -1.2, -1.0, 2) + _step(t, 3.5, 3.7, 3) + _step(t, 4.8, 5.05, 2.5); s["rf"] = (s["rf"][0], s["rf"][1] - back, s["rf"][2] + back * 2)
    if 2.0 < t < B4 - TAP - 0.05: s["hl"] = (s["hl"][0], s["hl"][1] + 0.3 * math.sin(t * 40) * min(1.0, t - 2.0))
    if e > 0: n = at([(0.0, {}, "l")], 0.0); s = {k: (tuple(a + (b - a) * e for a, b in zip(v, n[k])) if isinstance(v, tuple) else v + (n[k] - v) * e if k not in ("el", "er") else v) for k, v in s.items()}
    return s


def palm(rig, solve, t: float, far: float = 40.0) -> tuple: x, y = rig.point(solve(rig, pose(t)), "hand_l", (0.0, far)); return HOME + (x - 500) * SHOWN, (y - 860) * SHOWN


def build(rig, warn: list) -> dict:
    H, O, F = "hand_l", "hand_l_open", "hand_l_fist"; out = {}; hand = [(-9.0, H), (-2.42, O), (B5 - 0.42, F), (B5 - 0.12, O), (5.15, H)]
    cut = lambda L, t0, t1: [[0.0, [n for t, n in L if t <= t0 + 1e-6][-1]]] + [[round(t - t0, 3), n] for t, n in L if t0 < t < t1]
    eyes = (ramp((0.0, 0.0), (0.8, 1.0), (2.8, 0.6)), ramp((0.0, 0.6), (0.6, 0.6)), ramp((0.0, 0.6), (0.6, 0.8)), ramp((0.0, 0.6), (1.2, 1.0)), ramp((0.0, 1.0), (1.2, 1.0), (2.2, 0.0)))
    for k in range(5):
        t0 = START[k]; q = reach(cut(hand, t0, STOP[k])); q.update({n: cut([(a, b) for a, b in v], t0, STOP[k]) for n, v in grips(*RIGHT).items()})
        out["atk_throne_%d" % (k + 1)] = clip(rig, [(0.0, {}, "l"), (round(STOP[k] - t0, 3), {}, "l")], {"eyes": eyes[k]}, nxt="idle", hit=round(GAPS[k] - t0, 3), swap=q, tweak=lambda t, s, t0=t0: pose(t + t0))
    return out
