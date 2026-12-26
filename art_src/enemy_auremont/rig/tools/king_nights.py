"""Two Nights: on the first he took the sun, on the second the moon. He holds them out like the pans of a scale, the black sun over his left hand, the dead moon over his right, and lets them go: gold may be
parried or dodged, silver only dodged. They go through the hero and stay near him; he calls them back through him, rolls them round him between his palms, faster and faster, sends the moon through once more,
opens his arms wide, and claps his hands. ONE run of time (0 = the first blow); sun(t), moon(t): where they are (fx/nights.py). His weight: body.py."""
import math

import body
from king_solve import at, clip, grips, ramp, reach

GAPS = (0.0, 0.60, 1.40, 1.78, 3.30, 3.95); B2, B3, B4, B5, B6 = GAPS[1:]
START, STOP = (-1.95, 0.18, 0.80, 1.56, 1.98, 3.46), (0.42, 1.20, 1.66, 2.10, 3.60, 5.3)
LINE, EARLY, HOME, SHOWN = 24.0, 0.0, 561.0, 0.7031 * 1.16; PX = 4.963
where = lambda t: HOME


def _p(l, r, lean, head, **k) -> dict: return dict({"fk": 1.0, "lu": l[0], "lx": l[1], "lw": min(l[2], 10) + 14, "ru": r[0], "rx": r[1], "rw": r[2], "lean": lean, "head": head}, **k)


# both arms by their joints (king_solve.joints): the elbow is always the low point of an arm held out, and it only ever bends one way. The right arm goes round once: over his head and down in front (B2), so its angles run on past 360.
OFF = dict(fk=0.0, lu=13, lx=2, lw=14, ru=7, rx=-57); R = 360.0
FIRST = _p((34, 74, 8), (7, -57, 0), 2, 1, core=1.8, pel=(0.4, 0.6, 0))
PART = _p((52, 50, 6), (36, 16, -4), 2.5, -1, core=1.6, pel=(0.4, 0.8, 0))
SCALES = _p((58, 46, 10), (56, 50, 10), 3, -4, sl=(-1, -1), sr=(2, -1), pad=6, core=1.3, pel=(0.4, 0.8, 0))
LEVEL = _p((50, 46, 10), (63, 56, 12), 4.5, -4, sl=(0, -0.5), sr=(2, -1.5), pad=6, core=1.4, pel=(0.6, 0.8, 0))
DRAW = _p((34, 78, 16), (62, 52, 10), 7, -3, sl=(1.5, -0.5), sr=(1.5, -1), pad=6, core=1.4, pel=(1.6, 1.6, -1))
PUSH = _p((80, 9, -8), (52, 62, 8), -12, 7, sl=(-5, 0), sr=(4, -0.5), pel=(-3, 3.0, 2), lf=(-9, -0.2, 0), core=1.9, gust=6, wind=5)
OVER = _p((40, 70, 6), (142, 26, 8), 7, 3, sl=(2, 0), sr=(1, -3), pel=(1.5, 0.8, -2), lf=(-9, -0.2, 0), pad=9, core=1.2)
SWEEP = _p((26, 58, 0), (R - 66, -14, 6), -13, 8, sl=(3, 1), sr=(-6, 1), pel=(-2.6, 3.4, 2), lf=(-9, -0.2, 0), core=1.5, gust=5, wind=4)
CATCH = _p((76, 24, 12), (R + 50, 44, 8), -5, 5, sl=(-3, 0), sr=(2, -0.5), pel=(-1.5, 1.8, 1), lf=(-9, -0.2, 0), core=1.2)
YANK = _p((8, 104, -10), (R + 132, 34, 10), 9, -3, sl=(4, 0), sr=(2, -3), pel=(3.0, 1.8, -2), lf=(-9, -0.2, 0), core=1.8, gust=5, wind=-5)
DROP = _p((22, 76, 0), (R + 40, 14, -14), -7, 9, sl=(2, 1), sr=(0, 3), pel=(-1.0, 4.0, 1), lf=(-9, -0.2, 0), core=1.6)
BALL = _p((60, 34, 8), (R - 16, -58, -6), -3, 5, sl=(-1, 0), sr=(-3, 1), pel=(-0.5, 1.8, 0), lf=(-9, -0.2, 0), core=1.0)
WIND = _p((66, 32, 10), (R + 44, 14, -10), 5, 3, sl=(-2, 0), sr=(3, 0), pel=(1.6, 2.2, -1), lf=(-9, -0.2, 0), core=1.2)
SEND = _p((30, 62, 0), (R - 62, -16, 8), -12, 7, sl=(2, 0), sr=(-7, 1), pel=(-2.6, 3.0, 2), lf=(-9, -0.2, 0), core=1.6, gust=5)
WIDE = _p((82, 28, 14), (R + 82, 30, 14), 10, -8, sl=(-3, -2), sr=(4, -2), pel=(2.5, 0.4, -1), lf=(-9, -0.2, 0), pad=9, core=0.5, gust=9)
CLAP = _p((52, 32, 0), (R - 62, -24, 0), -15, 11, sl=(0, 1), sr=(-8, 1), pel=(-4, 5.0, 2), lf=(-13, -0.2, 0), pad=4, core=2.6, gust=8, wind=6)
LOWER = _p((26, 34, 0), (R + 8, -36, 0), -1, 3, lf=(-9, -0.2, 0), pel=(-0.6, 1.6, 0)); LAST = dict(OFF, ru=R + 7)
RUN = [(-1.95, OFF, "s"), (-1.50, FIRST, "s"), (-1.26, FIRST, "s"), (-1.06, PART, "s"), (-0.76, SCALES, "s"), (-0.34, LEVEL, "s"), (-0.15, DRAW, "s"), (-0.02, PUSH, "i"), (0.16, dict(PUSH, lu=77, lean=-11), "o"),
       (B2 - 0.24, OVER, "s"), (B2 - 0.12, dict(OVER, ru=148, lean=8), "l"), (B2, SWEEP, "i"), (B2 + 0.16, dict(SWEEP, ru=R - 58), "o"), (B3 - 0.32, CATCH, "s"), (B3 - 0.17, dict(CATCH, lu=80, lean=-7), "s"), (B3 - 0.02, YANK, "i"), (B4 - 0.15, dict(YANK, ru=R + 138), "l"), (B4 - 0.01, DROP, "i"), (B4 + 0.14, dict(DROP, ru=R + 36), "o"),
       (2.22, BALL, "s"), (3.00, BALL, "s"), (B5 - 0.13, WIND, "s"), (B5, SEND, "i"), (B5 + 0.12, dict(SEND, ru=R - 57), "o"), (B6 - 0.24, WIDE, "s"), (B6 - 0.12, dict(WIDE, lean=11.5), "l"), (B6, CLAP, "i"), (B6 + 0.34, dict(CLAP, lean=-13), "o"), (4.70, LOWER, "s"), (5.12, LAST, "s")]
_flow = body.flow(lambda t: at(RUN, t + 0.045), -1.95, 5.6)
RIGHT = [(-9.0, 0), (-1.20, 3), (4.80, 0)]


def spin(t: float) -> float: u = max(0.0, min(1.0, (t - 2.10) / 1.02)); return math.pi * 3 * (0.35 * u + 0.65 * u * u)      # how far they have gone round him


def _step(t: float, a: float, b: float, high: float) -> float: return high * math.sin(math.pi * (t - a) / (b - a)) if a < t < b else 0.0


def pose(t: float) -> dict:
    s = body.breath(_flow(t), t, 1.0 if t < 4.9 else max(0.0, 1 - (t - 4.9) / 0.3)); e = max(max(0.0, min(1.0, (t - 4.85) / 0.35)), 1 - min(1.0, max(0.0, (t + 1.95) / 0.3))); e = e * e * (3 - 2 * e)
    lift = _step(t, -0.16, -0.02, 5) + _step(t, B6 - 0.14, B6, 7) + _step(t, 4.45, 4.72, 3) + _step(t, 4.80, 5.05, 2.5); s["lf"] = (s["lf"][0], s["lf"][1] - lift, s["lf"][2] - lift * 1.5)
    w = max(0.0, min(1.0, (t - 2.0) / 0.25)) * max(0.0, min(1.0, (3.14 - t) / 0.14))      # his palms roll them round
    if w > 0: q = spin(t) + 0.6; s["lu"] += 9 * math.cos(q) * w; s["lx"] += 15 * math.sin(q) * w; s["ru"] += 9 * math.cos(q) * w; s["rx"] += 13 * math.sin(q) * w
    if e > 0: n = at([(0.0, OFF if t < 1 else LAST, "l")], 0.0); s = {k: (tuple(a + (b - a) * e for a, b in zip(v, n[k])) if isinstance(v, tuple) else v + (n[k] - v) * e if k not in ("el", "er") else v) for k, v in s.items()}
    return s


def palm(rig, solve, t: float, side: str) -> tuple: x, y = rig.point(solve(rig, pose(t)), "hand_" + side, (0.0, 34.0)); return (HOME + (x - 500) * SHOWN) / PX, (y - 860) * SHOWN / PX      # in cells from the hero's place


def _go(legs: list, t: float) -> tuple:
    for t0, t1, a, c, b, p in legs:
        if t <= t1: u = max(0.0, (t - t0) / (t1 - t0)); u = u ** p if p > 0 else 1 - (1 - u) ** -p; v = 1 - u; return v * v * a[0] + 2 * v * u * c[0] + u * u * b[0], v * v * a[1] + 2 * v * u * c[1] + u * u * b[1]
    return legs[-1][4]


mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
ON = (0.0, -32.0)      # the hero's chest


def _leg(t0, t1, a, b, p, c=None) -> tuple: return t0, t1, a, c or mid(a, b), b, p


def place(rig, solve, who: str, t: float) -> tuple:
    """(x, y, depth): cells from the hero's place on the floor; depth < 0 = behind him"""
    side, off, let = ("l", (-3, -15), -0.15) if who == "sun" else ("r", (3, -15), B2 - 0.25)
    if t <= let: x, y = palm(rig, solve, t, side); return x + off[0], y + off[1], 1.0
    x, y = palm(rig, solve, let, side); h = (x + off[0], y + off[1])
    if 2.10 <= t <= 3.12: q = spin(t) + (0.0 if who == "sun" else math.pi); return 30 * math.cos(q), -34 + 9 * math.sin(q), math.sin(q)
    if who == "sun":
        L = [_leg(let, 0.0, h, ON, 1.7), _leg(0.0, 0.16, ON, (-26, -39), -2.2), _leg(0.16, B3 - 0.20, (-26, -39), (-28, -43), 1.0), _leg(B3 - 0.20, B3, (-28, -43), (0, -29), 2.2), _leg(B3, B3 + 0.18, (0, -29), (29, -35), -2.4), _leg(B3 + 0.18, 2.10, (29, -35), (30, -34), 1.0),
             _leg(3.12, 3.60, (-30, -34), (38, -36), 1.0, (0, -64)), _leg(3.60, B6 - 0.13, (38, -36), (50, -39), -1.6), _leg(B6 - 0.13, B6, (50, -39), ON, 1.8), _leg(B6, 9.0, ON, ON, 1.0)]; back = 3.16 < t < 3.55
    else:
        L = [_leg(let, B2, h, ON, 1.6, (36, -84)), _leg(B2, B2 + 0.14, ON, (-22, -9), -2.0), _leg(B2 + 0.14, B2 + 0.55, (-22, -9), (2, -84), -1.6, (-56, -62)), _leg(B2 + 0.55, B4 - 0.17, (2, -84), (1, -88), 1.0), _leg(B4 - 0.17, B4, (1, -88), ON, 2.0), _leg(B4, 2.10, ON, (-30, -34), -2.0, (-14, 6)),
             _leg(3.12, B5 - 0.10, (30, -34), (44, -36), -1.6), _leg(B5 - 0.10, B5, (44, -36), ON, 1.6), _leg(B5, B5 + 0.16, ON, (-28, -38), -2.2), _leg(B5 + 0.16, B6 - 0.13, (-28, -38), (-31, -41), 1.0), _leg(B6 - 0.13, B6, (-31, -41), ON, 1.8), _leg(B6, 9.0, ON, ON, 1.0)]; back = B2 + 0.16 < t < B2 + 0.45
    return (*_go(L, t), -1.0 if back else 1.0)


def build(rig, warn: list) -> dict:
    H, O = "hand_l", "hand_l_open"; out = {}; hand = [(-9.0, H), (-1.66, O), (4.80, H)]
    cut = lambda L, t0, t1: [[0.0, [n for t, n in L if t <= t0 + 1e-6][-1]]] + [[round(t - t0, 3), n] for t, n in L if t0 < t < t1]
    eyes = (ramp((0.0, 0.0), (0.7, 1.0), (2.2, 1.0)), ramp((0.0, 1.0), (0.9, 0.8)), ramp((0.0, 0.8), (0.6, 1.0)), ramp((0.0, 1.0), (0.4, 0.8)), ramp((0.0, 0.8), (1.0, 1.0)), ramp((0.0, 1.0), (0.9, 1.0), (1.6, 0.0)))
    for k in range(6):
        t0 = START[k]; q = reach(cut(hand, t0, STOP[k])); q.update({n: cut([(a, b) for a, b in v], t0, STOP[k]) for n, v in grips(*RIGHT).items()})
        out["atk_nights_%d" % (k + 1)] = clip(rig, [(0.0, {}, "l"), (round(STOP[k] - t0, 3), {}, "l")], {"eyes": eyes[k]}, nxt="idle", hit=round(GAPS[k] - t0, 3), swap=q, tweak=lambda t, s, t0=t0: pose(t + t0))
    return out
