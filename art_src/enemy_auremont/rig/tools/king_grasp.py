"""The Hand That Holds the Sun: one hand stays behind his back through all of it. He glides in and lays his open palm on the hero, strikes him with the back of it, brings the fist down; then he
shuts the sun in his fist, holds it there far too long, and puts it through him. ONE run of time (0 = the first blow); ROAD is where he stands (px from the hero); palm(t) is where the sun is
(fx/grasp.py burns it there). FEET: every blow falls on a step; the hips go first, then the shoulder, then the hand (pose)."""
import math

import footwork
from king_solve import at, clip, ramp, reach, solve

GAPS = (0.0, 0.55, 1.15, 2.75); START = (-1.6, 0.25, 0.75, 1.35); STOP = (0.30, 0.80, 1.40, 4.0)
LINE = 24.0; LATE = 0.03; B2, B3, B4 = GAPS[1:]


def _p(hl, a, lean, head, **k) -> dict: return dict({"hl": hl, "al": (0, 0, LINE + a), "lean": lean, "head": head}, **k)


LIT = _p((-9, -26), 10, 3.5, -4, core=1.3)
COIL = _p((-5, -23), 14, 6, -5, sl=(1.5, 0), core=1.6, gust=2)
GLIDE = _p((-8, -25), 14, -8, 5, sl=(0, 0), pel=(-1, 0.6, 0), core=1.6, wind=-9)
PALM = _p((-37, -22), 27, -13, 7, sl=(-3, 0), pel=(-3, 1.6, 0), core=1.8, wind=3, gust=3)
GRIP = _p((-17, -30), 0, -5, 4, sl=(-1, 0), pel=(-1.5, 1.0, 0), core=1.3)
ACROSS = _p((3, -33), -6, 3, 6, sl=(1.5, -0.5), pel=(-0.8, 1.0, 1), core=1.3)
BACK = _p((-35, -40), -14, -6, -1, sl=(-3, -0.5), pel=(-2.5, 1.0, -1), core=1.6, gust=5)
OUT = _p((-14, -59), -20, 0, 2, sl=(-1, -2), pel=(-2, 0.8, -1), core=1.4)
OVER = _p((-7, -63), 6, 5, 8, sl=(1, -2.5), pad=9, pel=(-1, 0.4, 1), core=1.6)
DOWN = _p((-34, -15), 8, -16, 6, sl=(-3.5, 2.5), pel=(-3, 3.0, -1), core=1.8, gust=6, wind=-3)
RISE = _p((-13, -33), 16, 1.5, -2, pel=(-0.5, 0.2, 0), core=1.3)
SHUT = _p((-9, -30), 2, 3, -4, pel=(0, 0.3, 0), core=1.0)
HOLD = _p((6, -21), 4, 8, -6, sl=(3, 0.5), pel=(2.5, 1.4, 1), core=0.7, gust=3)
THROUGH = _p((-43, -23), 0, -19, 9, sl=(-4.5, 0), pel=(-5, 3.6, -1), pad=9, core=2.1, wind=5, gust=5)
RUN = [(-1.6, {}, "s"), (-1.05, LIT, "s"), (-0.52, COIL, "s"), (-0.40, COIL, "l"), (-0.24, GLIDE, "s"), (-0.10, GLIDE, "l"), (-0.01, PALM, "i"), (0.07, dict(PALM, hl=(-38, -21), lean=-15), "o"), (0.25, dict(PALM, lean=-13), "s"),
       (0.34, GRIP, "s"), (0.44, ACROSS, "s"), (B2 - 0.01, BACK, "i"), (B2 + 0.08, dict(BACK, lean=-8), "o"), (B2 + 0.22, dict(BACK, lean=-6), "s"), (0.94, OVER, "s"), (1.03, dict(OVER, lean=6.5), "l"), (B3 - 0.01, DOWN, "i"), (B3 + 0.08, dict(DOWN, hl=(-32, -9), lean=-18), "o"), (B3 + 0.20, dict(DOWN, hl=(-31, -11)), "l"),
       (1.72, RISE, "s"), (1.95, SHUT, "s"), (2.35, HOLD, "s"), (B4 - 0.13, dict(HOLD, hl=(7.5, -20.5), lean=9.5), "l"), (B4 - 0.01, THROUGH, "i"), (B4 + 0.08, dict(THROUGH, lean=-21), "o"), (B4 + 0.42, dict(THROUGH, lean=-18), "l"), (3.55, dict(RISE), "s"), (4.0, {}, "s")]
HOME = 561.0
ROAD = [(-1.6, HOME), (-1.0, HOME), (-0.50, HOME + 14), (-0.40, HOME - 24), (-0.10, 256), (0.0, 214), (0.07, 196), (0.26, 194), (0.40, 226), (B2, 222), (B2 + 0.07, 200), (B2 + 0.22, 200), (0.93, 216), (1.03, 216), (B3, 186), (B3 + 0.07, 172), (1.45, 178), (1.80, 220), (2.20, 262), (B4 - 0.14, 272), (B4, 226), (B4 + 0.045, 198), (B4 + 0.125, 142), (B4 + 0.45, 146), (3.55, 190)]
# (lift, land, where, how high): the push off the back foot and one long stride; back and in for the back of the hand; the knee drawn up and stamped down with the fist; two steps back, and the lunge
FEET = {"l": [(-0.43, -0.03, 126, 9, 90), (0.25, 0.39, 152, 2), (0.43, B2 - 0.03, 122, 4), (0.80, B3 - 0.03, 104, 19, 215), (1.42, 1.66, 156, 4), (1.98, 2.18, 198, 2.5), (2.55, B4 - 0.03, 92, 11, 170), (3.02, 3.30, 146, 4)],
        "r": [(-0.36, 0.03, 252, 6), (0.28, 0.44, 276, 3), (0.66, 0.84, 246, 3), (1.70, 1.96, 306, 4), (2.655, B4 + 0.05, 212, 4), (3.36, 3.58, 210, 3)]}
# WHERE EACH BLOW LANDS: (s, share, x, y) of the sun, px from the hero's place on the floor. His body is 57 to 66 px to each side of it, the chest 125 to 160 up, the face 208. The sun's rim (30 px) meets
# his front as the game's impact comes, presses in, and stays until an unanswered blow is settled (0.23 s later: the number comes up while the hand is still on him).
TOUCH = [(-0.10, 0.0, 120, -170), (0.0, 1.0, 34, -150), (0.06, 1.0, 14, -146), (0.25, 1.0, 12, -146), (0.36, 0.0, 40, -170),
         (B2 - 0.10, 0.0, 110, -190), (B2, 1.0, 34, -204), (B2 + 0.06, 1.0, 10, -210), (B2 + 0.23, 1.0, 4, -216), (B2 + 0.33, 0.0, 30, -260),
         (B3 - 0.08, 0.0, 66, -250), (B3, 1.0, 32, -158), (B3 + 0.06, 1.0, 14, -124), (B3 + 0.27, 1.0, 12, -120), (B3 + 0.45, 0.0, 40, -150),
         (B4 - 0.10, 0.0, 130, -165), (B4, 1.0, 26, -152), (B4 + 0.09, 1.0, -44, -150), (B4 + 0.40, 1.0, -46, -148), (B4 + 0.62, 0.0, 0, -160)]
RIG, _AIMED = [None], {}
STANDS = {"l": HOME - 43.6 * footwork.BOSS, "r": HOME + 19.7 * footwork.BOSS}
SHOWN = 0.7031 * footwork.BOSS
EARLY = 0.045      # the game carries his body that much ahead of its own clock: seen only in a rush


def path(k: int) -> list:
    """ROAD on blow k's own clock, from its cue to the next one's."""
    g = GAPS[k]; a, b = (-1.6 if k == 0 else GAPS[k - 1] + 0.05), (GAPS[k + 1] - 0.5 if k < 3 else 3.5)
    return [[round(a - g, 3), round(where(a), 1)]] + [[round(t - g, 3), x] for t, x in ROAD if a < t <= b + 0.6]


def where(t: float) -> float:
    for (a, x), (b, y) in zip(ROAD, ROAD[1:]):
        if t <= b: return x + (y - x) * max(0.0, (t - a) / (b - a))
    return ROAD[-1][1]


_was = list(ROAD); _w0 = lambda t: next((x + (y - x) * max(0.0, (t - a) / (b - a)) for (a, x), (b, y) in zip(_was, _was[1:]) if t <= b), _was[-1][1])
ROAD = [(t, x if x >= HOME - 30 else round(x + 29.0 * min(1.0, (HOME - x) / 250.0), 1)) for t, x in ROAD]      # his arm is that much longer than the first layout had it
FEET = footwork.grown(FEET, _w0, where, EARLY)


def _pose(t: float) -> dict:
    s = at(RUN, t); s.update({k: at(RUN, t + d)[k] for k, d in (("sl", 0.025), ("sr", 0.025), ("lean", 0.012), ("al", -LATE))}); hip = at(RUN, t + 0.055)["pel"]; u = max(0.0, min(1.0, (t - 3.45) / 0.5))      # and home into the stance
    f = footwork.plan(FEET, STANDS, where(t + EARLY), t, hip, SHOWN, True); return dict(s, **{k: tuple(a + (b - a) * u for a, b in zip(v, {"lf": (-3.5, -0.2, 0.0), "rf": (-6.5, 0.9, 0.0), "pel": (0.0, 0.0, 0.0)}[k])) for k, v in f.items()})


def pose(t: float) -> dict:
    """_pose, with the hand led onto the place its blow lands on (TOUCH): the arm is solved for it, the shoulder and the hips keep their own way."""
    s = _pose(t); n = next((i for i, k in enumerate(TOUCH) if k[0] > t), 0)
    if n == 0 or RIG[0] is None: return s
    (a, wa, xa, ya), (b, wb, xb, yb) = TOUCH[n - 1], TOUCH[n]; u = (t - a) / (b - a); w = wa + (wb - wa) * u * u * (3 - 2 * u)
    if w <= 0: return s
    q = round(t, 4)
    if q not in _AIMED:
        gx, gy = xa + (xb - xa) * u, ya + (yb - ya) * u; h = list(s["hl"]); at_ = lambda h: _spot(t, dict(s, hl=tuple(h)))
        for _ in range(9):
            x, y = at_(h); ex, ey = gx - x, gy - y
            if abs(ex) + abs(ey) < 0.4: break
            (x1, y1), (x2, y2) = at_((h[0] + 0.5, h[1])), at_((h[0], h[1] + 0.5)); A, C, B, D = (x1 - x) * 2, (y1 - y) * 2, (x2 - x) * 2, (y2 - y) * 2
            m, k, d = A * A + C * C + 0.4, A * B + C * D, B * B + D * D + 0.4; g1, g2 = A * ex + C * ey, B * ex + D * ey; o = m * d - k * k; dh = ((d * g1 - k * g2) / o, (m * g2 - k * g1) / o); lim = max(1.0, math.hypot(*dh) / 6); h = [h[0] + dh[0] / lim, h[1] + dh[1] / lim]
        _AIMED[q] = tuple(h)
    return dict(s, hl=tuple(c + (d - c) * w for c, d in zip(s["hl"], _AIMED[q])))


def _spot(t: float, s: dict, far: float = 40.0) -> tuple: x, y = RIG[0].point(solve(RIG[0], s), "hand_l", (0.0, far)); return where(t + EARLY) + (x - 500) * SHOWN, (y - 860) * SHOWN


def palm(rig, solve, t: float, far: float = 40.0) -> tuple:
    """(x, y) of the sun, in screen px from the hero's place on the floor; far = how far out of the wrist, rig px"""
    RIG[0] = rig
    x, y = rig.point(solve(rig, pose(t)), "hand_l", (0.0, far)); return where(t + EARLY) + (x - 500) * SHOWN, (y - 860) * SHOWN


def build(rig, warn: list) -> dict:
    RIG[0] = rig; H, O, F = "hand_l", "hand_l_open", "hand_l_fist"; out = {}
    swaps = ([[0.0, H], [0.22, O], [1.66, F]], [[0.0, F]], [[0.0, F]], [[0.0, F], [0.24, O], [0.62, F], [1.40 + 0.62, O], [1.40 + 1.0, H]]); eyes = (ramp((0.0, 0.0), (0.6, 1.0), (1.9, 1.0)), ramp((0.0, 1.0), (0.55, 1.0)), ramp((0.0, 1.0), (0.65, 0.8)), ramp((0.0, 0.8), (0.8, 1.0), (1.8, 1.0), (2.65, 0.0)))
    for k in range(4): t0 = START[k]; out["atk_grasp_%d" % (k + 1)] = clip(rig, [(0.0, {}, "l"), (round(STOP[k] - t0, 3), {}, "l")], {"eyes": eyes[k]}, nxt="idle", hit=round(GAPS[k] - t0, 3), swap=reach(swaps[k]), tweak=lambda t, s, t0=t0: pose(t + t0))
    return out
