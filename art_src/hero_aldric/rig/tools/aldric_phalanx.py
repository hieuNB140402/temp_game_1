"""Ironwall Counter (review round 3): a low run, a short leap and one heavy slanting cut, arm and blade in one line (CUT); then he lets himself be carried back
on both boots, grinding over the stones, the shield swung in front, and slams the blade down on its rim, point at the enemy (LOCK): the iron wall falls into
place round him. He waits behind it, then steps home. Clip "skill_ironwall"; the cut's way is traced as "slant"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

CUT, LOCK, DUR, SWAP, ARM = 0.52, 0.98, 2.06, (0.72, 1.88), 16.6
STEP = [(0, 0), (0.08, 0.05), (0.16, 0.15), (0.24, 0.27), (0.33, 0.41), (0.40, 0.47), (0.66, 0.6), (0.94, 0.816), (1.74, 0.816), (1.96, 1.0), (9, 1.0)]
PRESS = [(0, 0), (0.42, 0), (CUT, 5), (0.64, 5), (0.80, 0), (9, 0)]
CH = {
    "hx": [(0, 0), (0.08, -3), (0.18, 2), (0.32, 1), (0.40, -3), (0.47, -3), (CUT, 7), (0.60, 8), (0.68, 5), (0.80, 3), (0.92, -4), (LOCK, 2), (1.1, 1), (1.7, 1), (1.9, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 4.2), (0.15, 3), (0.2, 4.8), (0.25, 3.2), (0.29, 4.8), (0.35, 5), (0.39, 1), (0.44, -9), (0.475, -10), (CUT, 6), (0.56, 8.6), (0.64, 8), (0.72, 8.6), (0.86, 7.6), (0.93, 4.6), (LOCK, 8), (1.1, 6.4), (1.7, 6), (1.9, 1.7), (DUR, 0)],
    "torso": [(0, 0), (0.1, 10), (0.2, 15), (0.33, 10), (0.42, -10), (0.475, -14), (CUT, 20), (0.58, 25), (0.66, 21), (0.76, 14), (0.92, -8), (LOCK, 12), (1.1, 8), (1.7, 8), (1.9, 0), (DUR, 0)],
    "head": [(0, 0), (0.1, -5), (0.2, -8), (0.42, 6), (0.475, 9), (CUT, -11), (0.58, -15), (0.66, -12), (0.76, -9), (0.92, 4), (LOCK, -8), (1.1, -5), (1.7, -5), (1.9, 0), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.6), (0.33, -0.9), (0.475, -1.2), (CUT, 1.1), (0.62, 1.2), (0.76, 0.3), (0.92, 0.1), (LOCK, 0.4), (1.7, 0.3), (1.9, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.12, 11), (0.3, 6), (0.40, 4), (0.76, 34), (0.86, 29), (0.93, 27), (LOCK, 29), (1.7, 28), (1.86, 20), (DUR, 17.5)],
    "handy": [(0, 39), (0.12, 37), (0.3, 30), (0.40, 24), (0.76, 24), (0.86, 17), (0.93, 13), (LOCK, 21.5), (1.7, 21.5), (1.86, 36), (DUR, 39)],
    "tabard": [(0, 0), (0.12, 11), (0.24, 17), (0.34, 15), (0.44, 16), (0.49, -10), (CUT, -22), (0.60, 8), (0.70, -16), (0.88, -19), (LOCK, 10), (1.08, -5), (1.2, 3), (1.4, -2), (1.7, 0), (1.84, -9), (DUR, 0)],
    "arm_l": [(0, 0), (0.12, -12), (0.33, -18), (0.475, -24), (CUT, 16), (0.62, 24), (0.72, 0), (DUR, 0)],
    "fore_l": [(0, 0), (0.12, 4), (0.475, 10), (CUT, -8), (0.62, -12), (0.72, 0), (DUR, 0)],
    "sx": [(0, 45.5), (0.4, 46), (CUT, 40), (0.64, 40), (0.72, 44), (0.88, 50), (LOCK, 50), (1.7, 50), (1.88, 45.5), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.4, 34), (CUT, 32), (0.64, 32), (0.72, 32), (0.88, 31), (0.93, 30), (LOCK, 35), (1.7, 35), (1.88, 34.5), (DUR, 34.5)],
    "srot": [(0, 0), (0.4, 0), (CUT, 12), (0.64, 10), (0.72, 6), (0.88, -6), (LOCK, 2), (1.7, 0), (DUR, 0)],
    "wide": [(0, 0.6), (0.72, 0.6), (0.80, 1), (1.78, 1), (1.88, 0.65), (DUR, 0.6)],
}
WAY = [(0, 150), (0.33, 196), (0.42, 236), (0.485, 240), (0.503, 296), (CUT, 372), (0.55, 390), (0.64, 390), (0.76, 372), (9, 372)]
ANG = [(0, 25.9), (0.06, 60), (0.12, 128), (0.24, 156), (0.33, 188), (0.42, 226), (0.485, 222), (0.503, 292), (CUT, 372), (0.55, 390), (0.64, 390), (0.76, 372), (0.86, 344), (0.93, 332), (LOCK, 362), (1.0, 355), (1.03, 360), (1.7, 360), (1.86, 385.9), (DUR, 385.9)]
PUSH = [[0.0, 0], [0.515, 0], [0.545, 60], [0.62, 88], [0.95, 66], [1.115, 66], [1.145, 112], [1.24, 138], [1.38, 150], [1.46, 147], [1.62, 140], [2.0, 0]]
SINK = [[0.0, 0], [0.515, 0], [0.54, 46], [0.60, 36], [0.74, 24], [0.90, 0], [1.115, 0], [1.145, -46], [1.19, -80], [1.23, -88], [1.27, -78], [1.33, -40], [1.37, 0], [1.395, 18], [1.46, 6], [1.54, 0], [2.0, 0]]


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY + B._ease(PRESS, t)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    x, up = B._foot(side, step(t)); wide = 6 if side == "l" else -6
    if 0.40 < t < 0.94: x0, x1 = B._foot(side, 0.5)[0], B._foot(side, 0.816)[0]; x = x0 + (x1 - x0) * s(0.66, 0.94); up = hop(0.40, 0.515, 13 if side == "l" else 10)      # leap, then both boots slide with him
    x += wide * (s(0.44, 0.515) - s(1.74, 1.88))
    return x - B._ease(PRESS, t) * (1 - s(0.52, 0.60)), up, 14.0 * up / 6.0


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; r1, r2 = V.whip(t, 1.0, CUT + 0.01, 0.05, 14), V.whip(t, 1.0, LOCK + 0.005, 0.05, 14)
    if 0.68 < t < 0.92: c["hy"] += 0.5 * math.sin(t * 150)
    if 1.1 < t < 1.7: c["hy"] += 0.7 * math.sin((t - 1.1) * 11)
    c["torso"] += 1.5 * r1 + 1.2 * r2; c["srot"] += 5 * r2; c["sh_r"] = ((5.5 if k > 0 else 2.0) * k, 0.6 * abs(k)); feet = {s: foot(s, t) for s in "lr"}
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    x, y, ang, w = c["handx"] + c["hx"], c["handy"] + c["hy"], B._ease(ANG, t), s(0.28, 0.38) * (1 - s(0.70, 0.80))
    if w > 0:
        sx, sy, _a = A.RIG[0].world(V.body(c, feet, (x, y), ang, None), "upper_arm_r"); q = math.radians(B._ease(WAY, t))
        x += (sx / A.G - 40 + ARM * math.cos(q) - x) * w; y += (sy / A.G - 40 + ARM * math.sin(q) - y) * w
    out = V.body(c, feet, (x, y), ang, 0.0); S.shield(c, out)
    return out, 1.0 - 0.3 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.05) / 0.07)))


def build():
    a, z = SWAP; V.trace("skill_ironwall", pose, body, 0.485, 0.56, "slant")
    zt = {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}; zt.update({p: [[0.84, 1.76, v]] for p, v in (("blade", 30), ("forearm_r", 31))})      # the blade lies over the shield's rim
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), zt)
