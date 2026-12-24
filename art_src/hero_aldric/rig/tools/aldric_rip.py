"""Armor-Rending Edge (review round 3): he runs low with the sword's point ploughing the stones behind him, the last boot slams down and he sinks over it
(coil), then legs, hips and arm drive the edge up through the armour: arm and blade in one line from the floor to over his head (IMPACT), held there.
Clip "skill_rend"; the feet are Iron Cut's old walk on this clip's clock (step). The traced ways "drag" and "rip" feed art/fx/cuts3.py."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_v3 as V

IMPACT, DUR, CUT, ARM = 0.56, 1.10, 0.51, 16.6
STEP = [(0, 0), (0.09, 0.05), (0.17, 0.15), (0.25, 0.27), (0.35, 0.41), (0.43, 0.47), (0.78, 0.68), (1.07, 1.0), (9, 1.0)]
CH = {
    "hx": [(0, 0), (0.09, -3), (0.2, 2), (0.34, 1.5), (0.43, -3), (CUT, -3.5), (0.56, 4), (0.62, 5.5), (0.76, 5), (0.92, 0), (DUR, 0)],
    "hy": [(0, 0), (0.09, 4.6), (0.16, 3.4), (0.21, 5), (0.26, 3.6), (0.31, 5), (0.36, 4), (0.43, 7.4), (CUT, 8), (0.56, 3), (0.61, -0.6), (0.68, 0.4), (0.78, 0.6), (0.92, 1.8), (DUR, 0)],
    "torso": [(0, 0), (0.1, 12), (0.2, 17), (0.34, 16), (0.43, 19), (CUT, 20), (0.56, -2), (0.62, -14), (0.76, -11), (0.94, 2), (DUR, 0)],
    "head": [(0, 0), (0.1, -7), (0.2, -11), (0.34, -10), (0.43, -12), (CUT, -13), (0.56, 0), (0.62, 7), (0.76, 5), (0.94, -1), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.6), (0.35, -1), (CUT, -1.1), (0.56, 0.8), (0.62, 1.2), (0.76, 1.1), (0.98, 0.1), (DUR, 0)],
    "handx": [(0, 17.5), (0.08, 13), (0.15, 7), (0.34, 5), (0.43, 3), (CUT, 3), (0.527, 14), (0.54, 26), (0.78, 17), (0.96, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.08, 38), (0.15, 38), (0.34, 37.5), (0.43, 36), (CUT, 35.5), (0.527, 36), (0.54, 33), (0.78, 27), (0.96, 38), (DUR, 39)],
    "tabard": [(0, 0), (0.12, 11), (0.24, 18), (0.36, 17), (0.48, 8), (0.57, -16), (0.66, 6), (0.78, -8), (0.92, -10), (DUR, 0)],
    "arm_l": [(0, 0), (0.12, -12), (0.35, -18), (CUT, -16), (0.56, 14), (0.62, 28), (0.76, 23), (0.94, 2), (DUR, 0)],
    "fore_l": [(0, 0), (0.12, 4), (0.35, 7), (CUT, 8), (0.56, -8), (0.62, -13), (0.76, -9), (0.94, 0), (DUR, 0)],
    "len": [(0, 1), (0.06, 0.72), (0.09, 0.6), (0.14, 0.92), (0.17, 1), (CUT, 1), (0.522, 0.7), (0.53, 0.6), (0.54, 0.86), (0.548, 1), (DUR, 1)],
}
ANG = [(0, 25.9), (0.05, 58), (0.09, 105), (0.14, 142), (0.17, 150), (CUT, 150), (0.522, 108), (0.532, 62), (0.542, 28), (0.70, 28), (0.71, -60), (0.80, -60), (0.92, 14), (0.98, 25), (DUR, 25.9)]
LINE = [(0, 30), (0.535, 30), (0.56, -14), (0.58, -50), (0.605, -82), (0.65, -106), (0.78, -102), (9, -102)]                  # arm and blade together, up through him


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; ring = V.whip(t, 1.0, IMPACT + 0.05, 0.055, 13); c["torso"] += 1.4 * ring
    c["sh_r"] = ((5.5 if k > 0 else 2.0) * k, 0.6 * abs(k)); c["sh_l"] = (-2.2 * k, 0.0)
    feet = {}
    for s in "lr": x, up = B._foot(s, step(t)); feet[s] = (x, up, 14.0 * up / 6.0)
    x, y, ang = c["handx"] + c["hx"], c["handy"] + c["hy"], B._ease(ANG, t)
    if 0.17 <= t <= CUT:                                                                                                    # the point stays on the stones
        y0 = A.RIG[0].world(V.body(c, feet, (x, y), ang, None), "blade")[1] / A.G - 40; ang = 180.0 - math.degrees(math.asin(max(-1, min(1, (60.6 - y0) / V.REACH))))
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    w = s(0.525, 0.545) * (1 - s(0.78, 0.98))
    if w > 0:
        sx, sy, _a = A.RIG[0].world(V.body(c, feet, (x, y), ang, None), "upper_arm_r"); d = B._ease(LINE, t) + 2 * ring; q = math.radians(d)
        x += (sx / A.G - 40 + ARM * math.cos(q) - x) * w; y += (sy / A.G - 40 + ARM * math.sin(q) - y) * w; ang += (d - ang) * w
    return V.body(c, feet, (x, y), ang, None), c["len"]


def build():
    V.trace("skill_rend", pose, body, 0.17, CUT, "drag"); V.trace("skill_rend", pose, body, 0.527, 0.64, "rip")
    return R.baked(pose, DUR)
