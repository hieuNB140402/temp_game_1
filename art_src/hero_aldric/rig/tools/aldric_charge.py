"""Tempo Ram (review round 3): he sinks back behind the shield, then runs, lower and faster with every step, and hits with the shoulder behind the iron
(IMPACT) without stopping: he ploughs on with the enemy on the shield, boots grinding, and at the end of the slide heaves it off (HEAVE). One blow.
Clip "skill_ram"."""
import math

import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

IMPACT, HEAVE, DUR, SWAP = 0.46, 0.72, 1.34, (0.07, 1.10)
STEP = [(0, 0), (0.10, 0.02), (0.17, 0.11), (0.24, 0.22), (0.31, 0.33), (0.38, 0.42), (IMPACT, 0.47), (0.90, 0.60), (1.30, 1.0), (9, 1.0)]
PRESS = [(0, 0), (0.38, 0), (IMPACT, 6), (0.52, 15), (0.60, 21), (0.68, 24), (HEAVE, 25), (0.84, 25), (1.16, 0), (9, 0)]      # past the walk's end (art px)
CH = {
    "hx": [(0, 0), (0.08, -6), (0.12, -5), (0.2, 3), (0.36, 4), (0.42, 1), (IMPACT, 8), (0.60, 8), (0.665, 3), (HEAVE, 9), (0.82, 7), (1.02, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 7), (0.12, 7), (0.17, 5), (0.21, 6.6), (0.25, 5), (0.29, 6.8), (0.33, 5.4), (0.37, 7), (0.42, 5.8), (IMPACT, 7), (0.54, 8.4), (0.665, 9), (HEAVE, 3.4), (0.82, 3), (1.02, 1), (DUR, 0)],
    "torso": [(0, 0), (0.08, -5), (0.12, -3), (0.2, 21), (0.36, 25), (0.42, 17), (IMPACT, 29), (0.60, 26), (0.665, 18), (HEAVE, 4), (0.80, 1), (1.02, 1), (DUR, 0)],
    "head": [(0, 0), (0.08, 3), (0.2, -13), (0.36, -16), (IMPACT, -18), (0.60, -15), (0.665, -10), (HEAVE, -2), (0.82, 0), (DUR, 0)],
    "turn": [(0, 0), (0.09, 0.6), (0.2, -0.8), (0.4, -1), (IMPACT, -1.4), (0.62, -1.3), (0.665, -0.9), (HEAVE, -1.4), (0.84, -0.9), (1.04, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.09, 14), (0.2, 7), (0.38, 5), (IMPACT, 1), (0.60, 2), (0.665, 5), (HEAVE, 3), (0.84, 8), (1.05, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.09, 38), (0.2, 32), (0.38, 31), (IMPACT, 27), (0.60, 30), (HEAVE, 35), (0.84, 37), (1.05, 38.5), (DUR, 39)],
    "ang": [(0, 25.9), (0.07, 92), (0.11, 138), (0.2, 160), (0.38, 166), (IMPACT, 186), (0.60, 176), (HEAVE, 156), (0.84, 146), (0.96, 100), (1.05, 40), (DUR, 25.9)],
    "len": [(0, 1), (0.06, 0.7), (0.11, 1), (0.88, 1), (0.96, 0.7), (1.05, 1), (DUR, 1)],
    "sx": [(0, 45.5), (0.08, 41), (0.12, 42), (0.2, 50), (0.36, 51), (0.42, 46), (IMPACT, 57), (0.60, 56), (0.665, 51), (HEAVE, 60), (0.80, 58), (1.02, 47), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.08, 30), (0.2, 25), (0.42, 25), (IMPACT, 24.5), (0.60, 26), (0.665, 29), (HEAVE, 17.5), (0.80, 18), (1.02, 33), (DUR, 34.5)],
    "srot": [(0, 0), (0.08, 5), (0.2, -10), (0.38, -12), (IMPACT, -16), (0.60, -13), (0.665, 4), (HEAVE, -34), (0.80, -30), (1.02, -3), (DUR, 0)],
    "wide": [(0, 0.6), (0.08, 0.7), (0.13, 1), (0.92, 1), (1.08, 0.7), (DUR, 0.6)],
}
PUSH = [[0.0, 0], [0.455, 0], [0.475, 42], [0.52, 80], [0.60, 108], [0.68, 121], [0.715, 124], [0.75, 142], [0.82, 158], [0.98, 162], [1.04, 156], [1.32, 0]]
SINK = [[0.0, 0], [0.715, 0], [0.75, -52], [0.79, -84], [0.83, -96], [0.87, -90], [0.92, -56], [0.96, 0], [0.985, 16], [1.05, 6], [1.12, 0], [1.32, 0]]


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY + B._ease(PRESS, t)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    x, up = B._foot(side, step(t))
    if side == "l": x += 5 * (s(0.40, IMPACT) - s(0.90, 1.02)) + 5 * (s(0.67, 0.72) - s(0.90, 1.02)); up += hop(0.40, IMPACT, 3) + hop(0.67, 0.72, 2.5) + hop(0.90, 1.02, 2)
    else: x -= 7 * (s(0.40, 0.52) - s(0.84, 0.95)); up += hop(0.84, 0.95, 2)
    return x, up, 14.0 * up / 6.0                     # the boots go with him: they slide


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; r1, r2 = V.whip(t, 1.0, IMPACT, 0.05, 14), V.whip(t, 1.0, HEAVE, 0.05, 12)
    c["torso"] += 1.6 * r1 + 1.2 * r2; c["srot"] += 4 * r1 + 4 * r2; c["sh_r"] = ((5.0 if k > 0 else 1.6) * k, 0.6 * abs(k))
    if IMPACT < t < 0.68: c["hy"] += 0.5 * math.sin(t * 150); c["srot"] += 1.6 * math.sin(t * 170)              # the grind of the slide
    c["tabard"] = V.whip(t, 24, 0.12, 0.6, 2.5) + V.whip(t, -30, IMPACT, 0.3, 6) + V.whip(t, -16, HEAVE, 0.36, 6)
    out = V.body(c, {s: foot(s, t) for s in "lr"}, (c["handx"] + c["hx"], c["handy"] + c["hy"]), c["ang"], None); S.shield(c, out)
    return out, c["len"]


def build():
    a, z = SWAP
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
