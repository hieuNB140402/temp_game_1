"""Mountain-Breaking Quake (review round 3): he stops short, heaves the shield up and drives its point into the floor (PLANT): the flags rear up under the
enemy and throw it into the air. He pulls the sword over his shoulder, leaps after it, and brings the whole of himself down behind the blade, arm and iron
in one line, as the enemy falls into it (CHOP): the floor breaks. Clip "skill_quake"; the chop's way is traced as "sunder"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

PLANT, CHOP, DUR, SWAP, ARM = 0.56, 1.06, 1.78, (0.10, 0.80), 16.6
STEP = [(0, 0), (0.08, 0.05), (0.16, 0.15), (0.24, 0.27), (0.34, 0.41), (0.42, 0.47), (1.40, 0.68), (1.74, 1.0), (9, 1.0)]
PRESS = [(0, 0), (0.10, 0), (0.42, -15), (0.74, -15), (0.90, -4), (CHOP, 5), (1.34, 5), (1.56, 0), (9, 0)]
CH = {
    "hx": [(0, 0), (0.08, -3), (0.2, 2), (0.36, -2), (0.46, -4), (PLANT, 6), (0.66, 5), (0.76, -3), (0.90, -3), (1.0, -1), (CHOP, 8), (1.14, 9), (1.32, 7), (1.5, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 4.4), (0.15, 3.2), (0.2, 4.8), (0.25, 3.4), (0.3, 4.6), (0.37, 1), (0.44, -5), (0.49, -6), (PLANT, 9), (0.60, 10), (0.68, 8.6), (0.75, 9), (0.80, 3), (0.86, -17), (0.92, -25), (0.98, -23),
           (CHOP, 7), (1.10, 11), (1.32, 10), (1.5, 3), (DUR, 0)],
    "torso": [(0, 0), (0.1, 11), (0.2, 15), (0.34, 4), (0.46, -14), (0.49, -14), (PLANT, 24), (0.60, 26), (0.68, 22), (0.75, 14), (0.86, -10), (0.98, -18), (CHOP, 24), (1.10, 29), (1.32, 26), (1.5, 6), (DUR, 0)],
    "head": [(0, 0), (0.1, -6), (0.2, -9), (0.46, 8), (PLANT, -13), (0.68, -12), (0.75, -4), (0.86, 6), (0.98, 10), (CHOP, -13), (1.10, -17), (1.32, -14), (1.5, -2), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.6), (0.34, -0.4), (0.47, 0.5), (PLANT, -1.2), (0.68, -1), (0.76, -0.8), (0.98, -1.1), (CHOP, 1.1), (1.32, 1.1), (1.54, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.12, 11), (0.3, 7), (0.47, 8), (PLANT, 3), (0.68, 3), (1.4, 24), (1.56, 18), (DUR, 17.5)],
    "handy": [(0, 39), (0.12, 37), (0.3, 34), (0.47, 34), (PLANT, 30), (0.68, 28), (1.4, 38), (1.56, 38.5), (DUR, 39)],
    "tabard": [(0, 0), (0.12, 11), (0.24, 17), (0.34, 14), (0.47, 14), (PLANT, -20), (0.66, 5), (0.78, 4), (0.86, 18), (0.98, -10), (1.03, -26), (1.10, 10), (1.2, -6), (1.4, 5), (1.6, -8), (DUR, 0)],
    "sx": [(0, 45.5), (0.1, 49), (0.24, 49), (0.36, 47), (0.46, 45), (0.49, 45), (PLANT, 52), (0.72, 51), (0.80, 47), (0.98, 46), (CHOP, 40), (1.32, 40), (1.52, 45), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.1, 28), (0.24, 27), (0.36, 18), (0.46, 7), (0.49, 6.5), (0.525, 14), (PLANT, 43), (0.72, 43), (0.80, 35), (0.98, 31), (CHOP, 31), (1.32, 32), (1.52, 34), (DUR, 34.5)],
    "srot": [(0, 0), (0.1, -5), (0.24, -4), (0.46, -14), (0.49, -14), (PLANT, 2), (0.72, 1), (0.84, -8), (0.98, -14), (CHOP, 16), (1.32, 13), (1.52, 0), (DUR, 0)],
    "wide": [(0, 0.6), (0.10, 0.7), (0.16, 1), (0.72, 1), (0.79, 0.65), (DUR, 0.6)],
    "len": [(0, 1), (0.06, 0.72), (0.12, 1), (1.40, 1), (DUR, 1)],
}
WAY = [(0, 150), (0.60, 172), (0.70, 186), (0.80, 232), (0.88, 252), (0.985, 246), (1.02, 300), (CHOP, 392), (1.10, 397), (1.34, 396), (1.52, 455), (9, 458)]      # where the arm points (270 = up)
ANG = [(0, 25.9), (0.06, 60), (0.12, 128), (0.24, 152), (0.47, 158), (PLANT, 178), (0.70, 186), (0.80, 222), (0.90, 230), (0.985, 226), (1.02, 296), (CHOP, 392), (1.10, 397), (1.34, 396), (1.54, 387), (DUR, 385.9)]
PUSH = [[0.0, 0], [0.6, 0], [0.7, 14], [0.9, 26], [1.055, 20], [1.09, 40], [1.18, 48], [1.4, 44], [1.76, 0]]
SINK = [[0.0, 0], [0.585, 0], [0.62, -64], [0.68, -116], [0.76, -150], [0.84, -158], [0.92, -142], [1.0, -96], [1.055, -40], [1.085, 60], [1.13, 48], [1.40, 44], [1.62, 0], [1.76, 0]]


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY + B._ease(PRESS, t)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    x, up = B._foot(side, step(t))
    if side == "l": x += 5 * (s(0.48, 0.55) - s(0.82, 0.9)) + 5 * (s(0.95, 1.05) - s(1.40, 1.54)); up += hop(0.42, 0.555, 7) + hop(0.79, 1.055, 24) + hop(1.40, 1.54, 3)
    else: x += 3 * (s(0.90, 1.05) - s(1.36, 1.48)); up += hop(0.80, 1.06, 20) + hop(1.36, 1.48, 2)
    return x, up, 14.0 * up / 6.0 if up < 6 else 14.0 + (up - 6) * 0.9


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; r1, r2 = V.whip(t, 1.0, PLANT + 0.005, 0.05, 14), V.whip(t, 1.0, CHOP + 0.01, 0.06, 13)
    c["torso"] += 1.6 * r1 + 2.0 * r2; c["srot"] += 5 * r1; c["sh_r"] = ((5.5 if k > 0 else 2.0) * k, 0.6 * abs(k)); feet = {s: foot(s, t) for s in "lr"}
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    x, y, ang, w = c["handx"] + c["hx"], c["handy"] + c["hy"], B._ease(ANG, t) + 2.5 * r2, s(0.62, 0.72) * (1 - s(1.50, 1.64))
    if w > 0:
        sx, sy, _a = A.RIG[0].world(V.body(c, feet, (x, y), ang, None), "upper_arm_r"); q = math.radians(B._ease(WAY, t))
        x += (sx / A.G - 40 + ARM * math.cos(q) - x) * w; y += (sy / A.G - 40 + ARM * math.sin(q) - y) * w
    out = V.body(c, feet, (x, y), ang, 1.5); S.shield(c, out)
    return out, c["len"]


def build():
    a, z = SWAP; V.trace("skill_quake", pose, body, 0.985, 1.075, "sunder")
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
