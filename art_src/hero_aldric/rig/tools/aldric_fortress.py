"""Raise the Bulwark (review round 3): he runs in low, gets the shield under the enemy and heaves it off the ground (HEAVE), springs back with both feet,
and lands with the shield's point driven into the floor (PLANT); the sword goes up and a fortress stands up round him. He holds it there while the stones
turn to light and come back to the shield, then walks home. Clip "skill_bulwark"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

HEAVE, PLANT, DUR, SWAP, ARM = 0.50, 0.90, 2.06, (0.09, 1.86), 16.4
STEP = [(0, 0), (0.08, 0.05), (0.16, 0.15), (0.24, 0.27), (0.32, 0.41), (0.39, 0.47), (0.64, 0.6), (0.86, 0.816), (1.76, 0.816), (1.96, 1.0), (9, 1.0)]
PRESS = [(0, 0), (0.42, 0), (HEAVE, 5), (0.62, 5), (0.76, 0), (9, 0)]
CH = {
    "hx": [(0, 0), (0.08, -3), (0.18, 2), (0.32, 2), (0.40, -3), (0.445, -4), (HEAVE, 7), (0.57, 6), (0.66, 1), (0.82, -3), (PLANT, 5), (1.0, 4), (1.72, 3), (1.9, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 4.4), (0.15, 3.4), (0.2, 5), (0.25, 3.8), (0.29, 5.2), (0.34, 4.8), (0.40, 9), (0.445, 9.6), (HEAVE, 1), (0.56, -1), (0.62, 3), (0.655, 5), (0.72, -11), (0.79, -15), (0.85, -7), (PLANT, 9), (0.95, 9.6),
           (1.04, 6.5), (1.72, 6), (1.9, 1.6), (DUR, 0)],
    "torso": [(0, 0), (0.1, 12), (0.2, 17), (0.33, 17), (0.445, 20), (HEAVE, -3), (0.56, -9), (0.66, 4), (0.78, -8), (0.85, -10), (PLANT, 15), (0.95, 15), (1.06, 3), (1.72, 3), (1.9, 0), (DUR, 0)],
    "head": [(0, 0), (0.1, -6), (0.33, -10), (0.445, -12), (HEAVE, 2), (0.56, 6), (0.66, -2), (0.80, 5), (PLANT, -9), (0.95, -9), (1.06, 1), (1.72, 0), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.6), (0.33, -0.8), (0.445, -0.3), (HEAVE, -1.4), (0.57, -1.3), (0.72, -0.6), (PLANT, -0.6), (1.72, -0.5), (1.92, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.12, 11), (0.33, 8), (0.445, 7), (HEAVE, 4), (0.62, 5), (1.7, 11), (1.9, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.12, 37), (0.33, 34), (0.445, 33), (HEAVE, 35), (0.62, 32), (1.7, 30), (1.9, 38), (DUR, 39)],
    "tabard": [(0, 0), (0.12, 11), (0.24, 17), (0.34, 16), (0.44, 8), (HEAVE, -18), (0.60, 6), (0.74, -18), (0.86, 14), (0.93, -14), (1.02, 6), (1.14, -5), (1.3, 3), (1.5, -3), (1.7, 2), (1.88, -9), (DUR, 0)],
    "sx": [(0, 45.5), (0.1, 49), (0.33, 49), (0.445, 47), (HEAVE, 59), (0.57, 58), (0.68, 49), (0.82, 47), (0.86, 48), (PLANT, 51), (1.72, 50), (1.88, 46), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.1, 28), (0.33, 29), (0.40, 37), (0.445, 39), (HEAVE, 16), (0.57, 14), (0.68, 21), (0.82, 12), (0.86, 17), (PLANT, 43), (1.72, 43), (1.88, 34.5), (DUR, 34.5)],
    "srot": [(0, 0), (0.1, -5), (0.33, -5), (0.445, 13), (HEAVE, -36), (0.57, -40), (0.70, -8), (0.84, -10), (PLANT, 1), (1.72, 0), (DUR, 0)],
    "wide": [(0, 0.6), (0.09, 0.7), (0.15, 1), (1.76, 1), (1.85, 0.7), (DUR, 0.6)],
    "len": [(0, 1), (0.06, 0.7), (0.12, 1), (1.72, 1), (1.80, 0.65), (1.88, 1), (DUR, 1)],
}
WAY = [(0, 150), (0.60, 160), (0.70, 200), (0.80, 226), (PLANT, 215), (0.96, 232), (1.04, 256), (1.08, 260), (1.68, 260), (1.78, 190), (1.88, 120), (9, 110)]                # the arm (270 = up)
ANG = [(0, 25.9), (0.06, 60), (0.12, 130), (0.33, 152), (0.445, 150), (HEAVE, 146), (0.62, 160), (0.70, 206), (0.80, 232), (PLANT, 214), (0.96, 234), (1.04, 266), (1.08, 271), (1.68, 270), (1.76, 190), (1.82, 110), (1.90, 40), (DUR, 25.9)]
PUSH = [[0.0, 0], [0.495, 0], [0.525, 44], [0.62, 82], [0.70, 88], [0.92, 74], [0.98, 104], [1.10, 112], [1.60, 100], [2.0, 0]]
SINK = [[0.0, 0], [0.495, 0], [0.525, -62], [0.57, -104], [0.62, -116], [0.67, -98], [0.73, -48], [0.77, 0], [0.80, 12], [0.88, 0], [2.0, 0]]


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY + B._ease(PRESS, t)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    x, up = B._foot(side, step(t))
    if 0.64 < t < 0.90:                                                          # the spring back: both feet gathered under him
        x0, x1 = B._foot(side, 0.6)[0], B._foot(side, 0.816)[0]; x, up = x0 + (x1 - x0) * s(0.64, 0.88), hop(0.655, 0.895, 16 if side == "l" else 13)
    if side == "l": x += 6 * (s(0.44, 0.495) - s(0.62, 0.70)) + 4 * (s(0.80, 0.89) - s(1.74, 1.86)); up += hop(0.44, 0.495, 2)
    else: x -= 3 * (s(0.80, 0.89) - s(1.74, 1.86))
    return x - B._ease(PRESS, t), up, 14.0 * up / 6.0


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; r1, r2 = V.whip(t, 1.0, HEAVE + 0.01, 0.05, 14), V.whip(t, 1.0, PLANT + 0.005, 0.05, 14)
    if 1.1 < t < 1.7: c["hy"] += 0.8 * math.sin((t - 1.1) * 10.5)                                   # he breathes behind it
    c["torso"] += 1.3 * r1 + 1.8 * r2; c["srot"] += 4 * r1 + 5 * r2; c["sh_r"] = ((5.0 if k > 0 else 1.6) * k, 0.6 * abs(k)); feet = {s: foot(s, t) for s in "lr"}
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    x, y, ang, w = c["handx"] + c["hx"], c["handy"] + c["hy"], B._ease(ANG, t), s(0.60, 0.70) * (1 - s(1.84, 1.98))
    if w > 0:
        sx, sy, _a = A.RIG[0].world(V.body(c, feet, (x, y), ang, None), "upper_arm_r"); q = math.radians(B._ease(WAY, t))
        x += (sx / A.G - 40 + ARM * math.cos(q) - x) * w; y += (sy / A.G - 40 + ARM * math.sin(q) - y) * w
    out = V.body(c, feet, (x, y), ang, 0.0); S.shield(c, out)
    return out, c["len"]


def build():
    a, z = SWAP
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
