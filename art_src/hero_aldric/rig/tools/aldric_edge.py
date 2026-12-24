"""Shield Edge Slam (review round 3): he runs hunched behind the shield and drives its face into the enemy with his whole weight (IMPACT); while the enemy
reels he heaves the shield up behind his helm, springs off the stones, and comes down with it (SLAM): the iron point chopped into the shoulder, the enemy
driven to its knees. Clip "skill_shieldslam". The way of the shield's point is traced as "edge" for art/fx/cuts3.py."""
import math

import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

IMPACT, SLAM, DUR, SWAP = 0.52, 0.90, 1.38, (0.08, 1.24)
STEP = [(0, 0), (0.08, 0.05), (0.16, 0.15), (0.24, 0.27), (0.33, 0.41), (0.41, 0.47), (1.04, 0.68), (1.34, 1.0), (9, 1.0)]
PRESS = [(0, 0), (0.47, 0), (IMPACT, 4), (0.62, 4), (0.76, 3), (SLAM, 9), (1.06, 9), (1.24, 0), (9, 0)]        # past the walk's end (art px)
CH = {
    "hx": [(0, 0), (0.08, -3), (0.18, 2), (0.32, 2), (0.42, -4), (0.475, -5), (IMPACT, 7), (0.58, 7.5), (0.70, -2), (0.80, -4), (0.84, -3), (SLAM, 7), (1.04, 7), (1.2, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 4.4), (0.15, 3.2), (0.2, 4.8), (0.25, 3.4), (0.29, 4.8), (0.34, 4), (0.42, 6.4), (0.475, 6.8), (IMPACT, 4.4), (0.58, 4.6), (0.67, 7), (0.72, 6.5), (0.79, -17), (0.835, -20), (0.862, -15),
           (SLAM, 8), (0.95, 11), (1.06, 9), (1.22, 1.6), (DUR, 0)],
    "torso": [(0, 0), (0.1, 13), (0.2, 17), (0.33, 15), (0.42, -3), (0.475, -6), (IMPACT, 21), (0.58, 19), (0.70, -6), (0.80, -17), (0.845, -19), (SLAM, 21), (0.95, 27), (1.06, 23), (1.22, 2), (DUR, 0)],
    "head": [(0, 0), (0.1, -7), (0.2, -10), (0.33, -9), (0.475, 4), (IMPACT, -12), (0.58, -10), (0.70, 3), (0.80, 9), (0.845, 11), (SLAM, -12), (0.95, -17), (1.06, -14), (1.22, 0), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.6), (0.33, -0.7), (0.475, 0.7), (IMPACT, -1.4), (0.60, -1.2), (0.78, 0.7), (0.845, 0.8), (SLAM, -1.4), (1.06, -1.2), (1.24, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.12, 11), (0.33, 9), (0.475, 12), (IMPACT, 3), (0.60, 3), (0.80, 14), (0.845, 15), (SLAM, 2), (1.06, 3), (1.24, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.12, 37), (0.475, 36), (IMPACT, 33), (0.60, 34), (0.80, 38), (SLAM, 28), (1.06, 30), (1.24, 38.5), (DUR, 39)],
    "ang": [(0, 25.9), (0.1, 92), (0.14, 142), (0.475, 148), (IMPACT, 164), (0.60, 160), (0.80, 128), (0.845, 126), (SLAM, 184), (0.95, 192), (1.06, 180), (1.16, 100), (1.24, 40), (DUR, 25.9)],
    "len": [(0, 1), (0.08, 0.7), (0.14, 1), (1.10, 1), (1.16, 0.7), (1.24, 1), (DUR, 1)],
    "sx": [(0, 45.5), (0.1, 49), (0.33, 49), (0.42, 42), (0.475, 40), (IMPACT, 57), (0.58, 57), (0.68, 50), (0.78, 31), (0.845, 26), (0.868, 37), (SLAM, 56), (0.95, 58), (1.06, 57.5), (1.24, 46), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.1, 27), (0.33, 26.5), (0.475, 28), (IMPACT, 25), (0.58, 25), (0.68, 20), (0.78, 7), (0.845, 6), (0.868, 3), (SLAM, 17), (0.95, 23), (1.06, 23), (1.24, 33.5), (DUR, 34.5)],
    "srot": [(0, 0), (0.1, -6), (0.33, -4), (0.475, 9), (IMPACT, -9), (0.58, -13), (0.68, -70), (0.78, -186), (0.845, -214), (0.868, -150), (SLAM, -66), (0.95, -48), (1.06, -50), (1.24, -3), (DUR, 0)],
    "wide": [(0, 0.6), (0.08, 0.7), (0.14, 1), (0.60, 1), (0.74, 0.8), (1.10, 0.8), (1.20, 0.7), (DUR, 0.6)],
}
PUSH = [[0.0, 0], [0.515, 0], [0.545, 56], [0.62, 84], [0.74, 82], [0.89, 44], [0.93, 54], [1.12, 52], [1.36, 0]]
SINK = [[0.0, 0], [0.895, 0], [0.925, 52], [0.97, 44], [1.14, 42], [1.28, 0], [1.36, 0]]


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY + B._ease(PRESS, t)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    x, up = B._foot(side, step(t))
    if side == "l": x += 6 * (s(0.45, 0.515) + s(0.76, 0.89) - 2 * s(1.06, 1.18)); up += hop(0.45, 0.515, 4) + hop(0.725, 0.90, 19) + hop(1.06, 1.18, 3)
    else: x += 5 * (s(0.52, 0.60) + s(0.76, 0.89) - 2 * s(1.02, 1.12)); up += hop(0.52, 0.60, 1.5) + hop(0.73, 0.905, 17) + hop(1.02, 1.12, 2)
    return x - B._ease(PRESS, t), up, 14.0 * up / 6.0


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; r1, r2 = V.whip(t, 1.0, IMPACT, 0.05, 14), V.whip(t, 1.0, SLAM + 0.01, 0.05, 12)
    c["torso"] += 1.4 * r1 + 1.8 * r2; c["srot"] += 3 * r1 + 5 * r2; c["sh_r"] = ((5.0 if k > 0 else 1.6) * k, 0.6 * abs(k))
    c["tabard"] = V.whip(t, 14, 0.02, 0.5, 3) + V.whip(t, -22, IMPACT, 0.36, 6) + 12 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.74) / 0.16))) + V.whip(t, -22, SLAM, 0.36, 6)
    out = V.body(c, {s: foot(s, t) for s in "lr"}, (c["handx"] + c["hx"], c["handy"] + c["hy"]), c["ang"], None); S.shield(c, out)
    return out, c["len"]


def build():
    a, z = SWAP; V.trace("skill_shieldslam", pose, body, 0.846, 0.93, "edge", "shield", (0.0, 13.0))
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
