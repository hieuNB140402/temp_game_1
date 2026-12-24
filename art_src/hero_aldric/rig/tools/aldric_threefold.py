"""Hilt and Point (review round 3): three blows, each with its own weight and its own stop. He runs in with the hilt cocked by his helm and drives the
pommel into the enemy's face (HILT); the hips turn and the blade comes round level (CUT, Iron Cut's sweep); then the arm is drawn all the way back, he waits
one beat, and the whole of him goes into a straight thrust that throws the enemy off the point (POINT). Clip "skill_combo"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_iron as I
import aldric_rend as R
import aldric_v3 as V

HILT, CUT, POINT, DUR, ARM = 0.50, 0.77, 1.08, 1.70, 16.4
LAG = CUT - I.IMPACT
STEP = [(0, 0), (0.08, 0.05), (0.16, 0.15), (0.24, 0.27), (0.33, 0.41), (0.40, 0.47), (1.32, 0.68), (1.66, 1.0), (9, 1.0)]
PRESS = [(0, 0), (0.43, 0), (HILT, 7), (0.58, 7.5), (0.70, 6), (CUT, 11), (0.88, 11), (1.02, 8), (POINT, 24), (1.26, 25), (1.50, 0), (9, 0)]      # past the walk's end (art px)
CH = {
    "hx": [(0, 0), (0.08, -3), (0.18, 2), (0.32, 1), (0.40, -4), (0.45, -5), (HILT, 6), (0.56, 7), (0.66, -2), (0.72, -3.5), (CUT, 5), (0.81, 6.5), (0.88, 5), (0.97, -4), (1.035, -5), (POINT, 9), (1.14, 10), (1.22, 9), (1.38, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 4.2), (0.15, 3), (0.2, 4.6), (0.25, 3.2), (0.29, 4.6), (0.34, 3.4), (0.45, 5.4), (HILT, 1.6), (0.56, 2), (0.66, 5), (0.72, 5.8), (CUT, 4.6), (0.81, 5.4), (0.88, 5), (0.97, 6.6), (1.035, 7), (POINT, 8.2), (1.14, 9), (1.22, 8), (1.38, 1.6), (DUR, 0)],
    "torso": [(0, 0), (0.1, 9), (0.2, 13), (0.33, 8), (0.40, -8), (0.45, -11), (HILT, 20), (0.56, 23), (0.66, -6), (0.72, -11), (CUT, 11), (0.81, 17), (0.88, 14), (0.97, -7), (1.035, -10), (POINT, 22), (1.14, 25), (1.22, 21), (1.38, 2), (DUR, 0)],
    "head": [(0, 0), (0.1, -5), (0.2, -8), (0.33, -4), (0.45, 7), (HILT, -14), (0.56, -16), (0.66, 4), (0.72, 8), (CUT, -6), (0.81, -11), (0.88, -8), (0.97, 4), (1.035, 7), (POINT, -13), (1.14, -16), (1.22, -12), (1.38, 0), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.6), (0.33, -1), (0.45, -1.3), (HILT, 1.5), (0.56, 1.6), (0.66, -0.9), (0.72, -1.25), (CUT, 1), (0.81, 1.25), (0.88, 1), (0.97, -1.1), (1.035, -1.35), (POINT, 1.1), (1.14, 1.3), (1.22, 1.1), (1.42, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.1, 14), (0.22, 7), (0.33, 4), (0.40, 1), (0.45, 0), (HILT, 38), (0.56, 39), (0.62, 20), (0.66, 2), (0.72, -2.8), (0.736, 9), (0.752, 26), (CUT, 38), (0.81, 41), (0.88, 38), (0.97, 3), (1.035, 0), (POINT, 30), (1.22, 30), (1.36, 19), (DUR, 17.5)],
    "handy": [(0, 39), (0.1, 35), (0.22, 27), (0.33, 19), (0.40, 15), (0.45, 14), (HILT, 18), (0.56, 18.5), (0.62, 19), (0.66, 23), (0.72, 24), (0.736, 27), (0.752, 28.5), (CUT, 27.5), (0.81, 27), (0.88, 27.5), (0.97, 27.5), (1.035, 27.5), (POINT, 24), (1.22, 24), (1.36, 36), (DUR, 39)],
    "tabard": [(0, 0), (0.12, 11), (0.24, 17), (0.34, 16), (0.44, 8), (HILT, -14), (0.60, 6), (0.71, 8), (0.79, -15), (0.88, 4), (1.0, 12), (1.09, -20), (1.17, 2), (1.3, 6), (1.44, -8), (DUR, 0)],
    "arm_l": [(0, 0), (0.12, -12), (0.33, -18), (0.45, -22), (HILT, 18), (0.56, 22), (0.66, -10), (0.72, -18), (CUT, 16), (0.83, 26), (0.97, -16), (1.035, -22), (POINT, 24), (1.14, 30), (1.24, 24), (1.42, 0), (DUR, 0)],
    "fore_l": [(0, 0), (0.12, 4), (0.45, 10), (HILT, -8), (0.72, 8), (CUT, -8), (0.83, -12), (1.035, 12), (POINT, -10), (1.14, -14), (1.24, -10), (1.42, 0), (DUR, 0)],
}
ANG = [(0, 25.9), (0.06, 50), (0.14, 120), (0.22, 178), (0.33, 206), (0.45, 222), (HILT, 201), (0.56, 199), (0.655, 182), (0.93, -4.6), (0.97, 0), (1.035, -1), (POINT, 1), (1.24, 1), (1.42, 30), (DUR, 25.9)]
OVER = [(0, 208), (0.43, 214), (0.455, 210), (HILT, 354), (0.57, 357), (0.60, 340), (0.655, 192), (9, 184)]          # where the arm points, over the top (270 = up)
HOME = [(0, -1), (1.035, -1), (POINT, 1), (1.24, 1), (1.40, 96), (9, 100)]          # and after the thrust, down past his side
LEN = [(0, 1), (0.05, 0.8), (0.12, 0.7), (0.20, 1), (DUR, 1)]
PUSH = [[0.0, 0], [0.495, 0], [0.525, 52], [0.60, 66], [0.76, 52], [0.79, 92], [0.86, 102], [1.075, 74], [1.105, 124], [1.18, 156], [1.36, 160], [1.42, 152], [1.68, 0]]
SINK = [[0.0, 0], [0.495, 0], [0.53, -24], [0.56, -20], [0.60, 0], [1.075, 0], [1.105, -50], [1.15, -84], [1.19, -92], [1.23, -84], [1.29, -48], [1.33, 0], [1.355, 16], [1.42, 5], [1.5, 0], [1.68, 0]]


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY + B._ease(PRESS, t)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    x, up = B._foot(side, step(t)); p = lambda *w: sum(d * s(a, b) for a, b, d in w)
    if side == "l": x += p((0.44, HILT, 7), (0.72, 0.765, 5), (1.025, 1.075, 18), (1.30, 1.48, -30)); up += hop(0.44, HILT, 5) + hop(0.72, 0.765, 2.5) + hop(1.025, 1.075, 5) + hop(1.30, 1.48, 4)
    else: x += p((0.50, 0.58, 6), (0.80, 0.90, 5), (1.09, 1.17, 7), (1.22, 1.34, -18)); up += hop(0.50, 0.58, 1.5) + hop(0.80, 0.90, 2) + hop(1.09, 1.17, 1) + hop(1.22, 1.34, 2.5)
    return x - B._ease(PRESS, t), up, 14.0 * up / 6.0


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; r = [V.whip(t, 1.0, h + 0.01, 0.05, 14) for h in (HILT, CUT, POINT)]
    c["torso"] += 1.3 * sum(r); c["arm_l"] += 4 * sum(r); c["sh_r"] = ((5.5 if k > 0 else 2.0) * k, 0.6 * abs(k)); c["sh_l"] = (-2.2 * k, 0.0); feet = {s: foot(s, t) for s in "lr"}
    x, y, ang, ln = c["handx"] + c["hx"], c["handy"] + c["hy"], B._ease(ANG, t), B._ease(LEN, t)
    if 0.655 < t < 0.93: ang, ln = I._flat(B._lin(I.ROUND, min(t - LAG, 0.68))); ang += V.whip(t, 2.2, CUT + 0.02, 0.06, 16)
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    w, way = s(1.045, POINT) * (1 - s(1.38, 1.52)), B._ease(HOME, t)
    if t < 0.71: w, way = s(0.34, 0.43) * (1 - s(0.64, 0.70)), B._ease(OVER, t)          # the pommel goes over the shoulder on a straight arm
    if w > 0:
        sx, sy, _a = A.RIG[0].world(V.body(c, feet, (x, y), ang, None), "upper_arm_r"); q = math.radians(way)
        x += (sx / A.G - 40 + ARM * math.cos(q) - x) * w; y += (sy / A.G - 40 + ARM * math.sin(q) - y) * w
    return V.body(c, feet, (x, y), ang, None), ln


def build():
    V.trace("skill_combo", pose, body, CUT - 0.05, CUT + 0.02, "round"); V.trace("skill_combo", pose, body, 1.04, 1.12, "last")
    return R.baked(pose, DUR)
