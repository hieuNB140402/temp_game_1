"""Iron Cut (review round 3, 2026-12-23): he drops behind his shield and drives in low, the sword trailing; the last boot slams down, the shoulders
wind back and wait (COIL), then hips and iron come round level in three pictures (IMPACT), stop dead past the enemy, and he steps back. Clip "basic_cut".
The feet are Iron Cut's old walk (aldric_basic.py) on this clip's clock (step); the other moves still use that walk as it was.
tip(t) is the blade's point in the world (art px, his home grid), which art/fx/cuts3.py draws the streak from."""
import math

import aldric_basic as B
import aldric_v3 as V

IMPACT, DUR, REACH = 0.50, 1.0, 40.0
CUT = 0.45                                                                   # the blade starts to move
STEP = [(0, 0), (0.07, 0.05), (0.14, 0.15), (0.22, 0.27), (0.31, 0.41), (0.38, 0.47), (0.68, 0.68), (0.98, 1.0), (9, 1.0)]    # clip s -> the walk's s
CH = {
    "hx": [(0, 0), (0.07, -3), (0.16, 2.5), (0.30, 2), (0.38, -2.5), (CUT, -3.5), (0.50, 5), (0.54, 6.5), (0.66, 6), (0.82, 0), (DUR, 0)],
    "hy": [(0, 0), (0.07, 4.2), (0.13, 3.0), (0.17, 4.4), (0.22, 3.0), (0.27, 4.6), (0.32, 3.4), (0.38, 5.6), (CUT, 5.8), (0.50, 4.4), (0.54, 5.4), (0.66, 4.6), (0.78, 2), (0.9, 1.6), (DUR, 0)],
    "torso": [(0, 0), (0.08, 9), (0.18, 15), (0.30, 13), (0.38, -8), (CUT, -11), (0.50, 11), (0.54, 17), (0.66, 15), (0.82, 4), (DUR, 0)],
    "head": [(0, 0), (0.08, -5), (0.18, -9), (0.30, -8), (0.38, 6), (CUT, 8), (0.50, -6), (0.54, -11), (0.66, -9), (0.82, -2), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.5), (0.30, -0.9), (0.38, -1.15), (CUT, -1.25), (0.50, 1.0), (0.54, 1.25), (0.66, 1.15), (0.86, 0.1), (DUR, 0)],
    "handx": [(0, 17.5), (0.08, 13), (0.18, 7), (0.30, 3.5), (0.38, -1.8), (CUT, -2.8), (0.466, 9), (0.482, 26), (0.50, 38), (0.54, 41), (0.66, 40), (0.86, 20), (DUR, 17.5)],
    "handy": [(0, 39), (0.08, 37), (0.18, 35), (0.30, 32), (0.38, 25), (CUT, 24), (0.466, 27), (0.482, 28.5), (0.50, 27.5), (0.54, 27), (0.66, 27.5), (0.86, 37), (DUR, 39)],
    "tabard": [(0, 0), (0.12, 10), (0.22, 18), (0.32, 16), (0.44, 6), (0.52, -14), (0.6, 5), (0.7, -8), (0.85, -10), (DUR, 0)],
    "arm_l": [(0, 0), (0.12, -14), (0.32, -20), (CUT, -18), (0.50, 16), (0.56, 26), (0.66, 23), (0.86, 2), (DUR, 0)],
    "fore_l": [(0, 0), (0.12, 4), (0.32, 6), (CUT, 8), (0.50, -8), (0.56, -12), (0.66, -10), (0.86, 0), (DUR, 0)],
}
ROUND = [(0, 62), (0.08, 82), (0.18, 146), (0.30, 164), (0.38, 180), (CUT, 184), (0.466, 146), (0.482, 78), (0.50, 6), (0.52, -16), (0.56, -30), (0.68, -28)]   # the way it points, seen from above


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def _flat(phi, low=0.42):
    q = math.radians(phi); x, y = math.cos(q), 0.2 * math.sin(q) + 0.02
    return math.degrees(math.atan2(y, x)), max(low, math.hypot(x, y))


def _blade(t):
    """(angle on the screen, how long it looks)"""
    a, ln = _flat(B._lin(ROUND, min(t, 0.68)))
    if t < 0.10: u = V.ease([(0, 0), (0.10, 1)], t); return 25.92 + (a - 25.92) * u, 1 + (ln - 1) * u
    if t > 0.68: u = V.ease([(0.68, 0), (0.92, 1)], t); return a + (25.92 - a) * u, ln + (1 - ln) * u
    return a + V.whip(t, 2.2, IMPACT + 0.02, 0.06, 16), ln


def _hand(t):
    e = lambda k: B._ease(CH[k], t)
    return e("handx") + e("hx"), e("handy") + e("hy")


def tip(t):
    (x, y), (a, ln) = _hand(t), _flat(B._lin(ROUND, t), 0.0) if CUT <= t <= 0.56 else _blade(t); q = math.radians(a)
    return body(t) + x + REACH * ln * math.cos(q), y + REACH * ln * math.sin(q)


def pose(t):
    import aldric_rend as R
    c = {k: B._ease(v, t) for k, v in CH.items()}; ring = V.whip(t, 1.0, IMPACT + 0.01, 0.055, 15)
    c["torso"] += 1.6 * ring; c["arm_l"] += 4 * ring
    a, ln = _blade(t)
    return R.figure(c, step(t), *_hand(t), a), ln


def build():
    import aldric_rend as R
    return R.baked(pose, DUR)
