"""Flesh-Splitting Point (review round 3): he runs in low with the sword drawn right back at the hip, the boot slams down, and the whole of him goes in
behind the point (IMPACT): arm and blade level in one line, through and out of the enemy's back. He leans on it, turns the blade in the wound, then sets his weight
back and tears it out, up and over his shoulder (TEAR), the blood on its way. Clip "skill_pierce"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_v3 as V

IMPACT, TURN, TEAR, DUR, ARM = 0.55, 0.70, 0.81, 1.30, 16.4
STEP = [(0, 0), (0.08, 0.05), (0.16, 0.15), (0.24, 0.27), (0.33, 0.41), (0.41, 0.47), (0.96, 0.68), (1.27, 1.0), (9, 1.0)]
CH = {
    "hx": [(0, 0), (0.08, -3), (0.18, 1), (0.32, 0), (0.42, -4), (0.51, -5), (IMPACT, 9), (0.60, 10), (0.68, 8.5), (0.72, 10.5), (0.76, 9), (TEAR, -3), (0.88, -4.5), (0.98, -2), (1.12, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 4.4), (0.15, 3), (0.2, 4.6), (0.25, 3.2), (0.29, 4.6), (0.34, 3.6), (0.42, 6), (0.51, 6.4), (IMPACT, 8.2), (0.60, 9), (0.72, 9), (0.76, 8), (TEAR, 5), (0.88, 4), (1.0, 2.4), (1.12, 1.6), (DUR, 0)],
    "torso": [(0, 0), (0.1, 8), (0.2, 11), (0.33, 8), (0.42, -5), (0.51, -8), (IMPACT, 22), (0.60, 25), (0.68, 21), (0.72, 25), (0.76, 20), (TEAR, -10), (0.88, -14), (1.0, -6), (1.14, 1), (DUR, 0)],
    "head": [(0, 0), (0.1, -5), (0.33, -6), (0.42, 3), (0.51, 5), (IMPACT, -13), (0.60, -16), (0.76, -13), (TEAR, 6), (0.88, 9), (1.0, 3), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.7), (0.33, -1.1), (0.51, -1.35), (IMPACT, 1.1), (0.60, 1.3), (0.76, 1.2), (TEAR, -0.6), (0.88, -1), (1.02, -0.5), (1.18, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.1, 11), (0.2, 6), (0.33, 4), (0.42, 1), (0.51, 0), (IMPACT, 30), (0.76, 30), (0.80, 14), (0.84, 9), (0.92, 9), (1.02, 12), (1.18, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.1, 34), (0.2, 31), (0.33, 30), (0.42, 28), (0.51, 27.5), (IMPACT, 24), (0.76, 24), (0.80, 25), (0.84, 19), (0.92, 16), (1.02, 22), (1.18, 38), (DUR, 39)],
    "tabard": [(0, 0), (0.12, 11), (0.24, 17), (0.34, 17), (0.46, 10), (0.56, -18), (0.64, 2), (0.76, -4), (0.84, 16), (0.98, -8), (1.14, -10), (DUR, 0)],
    "arm_l": [(0, 0), (0.12, -12), (0.33, -16), (0.51, -22), (IMPACT, 22), (0.60, 30), (0.76, 28), (TEAR, -20), (0.98, -10), (1.18, 0), (DUR, 0)],
    "fore_l": [(0, 0), (0.12, 4), (0.33, 8), (0.51, 12), (IMPACT, -10), (0.60, -14), (0.76, -12), (TEAR, 10), (0.98, 5), (DUR, 0)],
}
ANG = [(0, 25.9), (0.1, 10), (0.2, 3), (0.33, 0), (0.51, -1), (IMPACT, 1), (TURN - 0.03, 1), (TURN, -7), (0.73, 8), (0.76, 3), (0.80, -4), (0.825, -38), (0.855, -92), (0.90, -128), (0.96, -122), (1.08, -40), (1.18, 20), (DUR, 25.9)]
IN = (IMPACT - 0.006, 0.785)                                  # the blade is in the enemy: its picture ends where it goes in (aldric_dress "blade_in")
PRESS = [(0, 0), (0.505, 0), (IMPACT, 1.5), (0.60, 3.5), (0.68, 2.5), (0.72, 4.5), (0.765, 3.5), (0.83, 0), (9, 0)]      # leaning on it past the walk's end (art px)


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY + B._ease(PRESS, t)


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    x, up = B._foot(side, step(t))
    if side == "l": x += 5 * (s(0.49, 0.548) - s(0.84, 0.95)); up += hop(0.49, 0.548, 4.5) + hop(0.84, 0.95, 3.5)
    else: x += 6 * (s(0.53, 0.60) - s(0.80, 0.88)); up += hop(0.80, 0.88, 1.5)
    x -= B._ease(PRESS, t); return x, up, 14.0 * up / 6.0


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; ring = V.whip(t, 1.0, IMPACT + 0.01, 0.05, 13); c["torso"] += 1.2 * ring
    c["sh_r"] = ((5.5 if k > 0 else 2.0) * k, 0.6 * abs(k)); c["sh_l"] = (-2.2 * k, 0.0); feet = {s: foot(s, t) for s in "lr"}
    x, y, ang = c["handx"] + c["hx"], c["handy"] + c["hy"], B._ease(ANG, t)
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    w = s(0.515, IMPACT) * (1 - s(0.755, 0.795))
    if w > 0:
        sx, sy, _a = A.RIG[0].world(V.body(c, feet, (x, y), ang, None), "upper_arm_r"); q = math.radians(ang)
        x += (sx / A.G - 40 + ARM * math.cos(q) - x) * w; y += (sy / A.G - 40 + ARM * math.sin(q) - y) * w
    return V.body(c, feet, (x, y), ang, None), 1.0


def build():
    V.trace("skill_pierce", pose, body, 0.52, 0.60, "spit"); V.trace("skill_pierce", pose, body, 0.795, 0.90, "tear")
    clip = R.baked(pose, DUR); clip["cuts"] = [[*IN, "blade_in"]]
    return clip
PUSH = [[0.0, 0], [0.545, 0], [0.575, 30], [0.62, 42], [0.7, 40], [0.73, 48], [0.775, 44], [0.81, 14], [0.90, 34], [1.12, 0]]        # screen px: run back on the blade, dragged after it, staggering
