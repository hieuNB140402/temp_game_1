"""Twin Collapse (review round 3): a low run, the shield wound far back to his hip and swung round and up with the whole body like a maul (HIT): the first tower
falls on the enemy (FALL); he gathers himself, leaps and brings the sword down with all his weight, arm and blade in one line (CUT), and the second tower comes
down with it. Two blows. The leap and the chop are Battlefield Warcry's (aldric_host), a little sooner. Clip "skill_collapse"; the cut is traced as "ruincut"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_host as H
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

HIT, FALL, OFF, SWAP, ARM = 0.54, 0.80, 0.02, (0.45, 1.02), 16.6
CUT, DUR = H.CUT - OFF, H.DUR - OFF
_tail = lambda rows, t0: [(round(t - OFF, 4), v) for t, v in rows if t > t0]
STEP = [(0, 0), (0.08, 0.05), (0.16, 0.15), (0.24, 0.27), (0.33, 0.41), (0.42, 0.47), (HIT, 0.49), (1.08, 0.5)] + _tail(H.STEP, 1.11)
PRESS = [(0, 0), (0.42, 0), (HIT, 7), (0.66, 9), (0.92, 5), (1.04, 12), (CUT, 22), (1.42, 22), (1.78, 0), (9, 0)]
CH = {
    "hx": [(0, 0), (0.08, -3), (0.18, 2), (0.32, 1), (0.40, -5), (0.48, -7), (HIT, 8), (0.62, 10), (0.76, 6), (0.92, -2)],
    "hy": [(0, 0), (0.08, 4.2), (0.15, 3), (0.2, 4.8), (0.25, 3.2), (0.29, 4.8), (0.36, 4), (0.42, 9), (0.49, 10), (HIT, 3), (0.62, 2.6), (0.76, 3), (FALL, 6), (0.92, 8), (1.01, 8.6)],
    "torso": [(0, 0), (0.1, 10), (0.2, 14), (0.33, 6), (0.42, -8), (0.49, -10), (HIT, 14), (0.60, 20), (0.70, 14), (0.92, 8), (1.01, 10)],
    "head": [(0, 0), (0.1, -5), (0.2, -7), (0.42, 8), (0.49, 9), (HIT, -8), (0.62, -12), (0.92, -4), (1.01, -6)],
    "turn": [(0, 0), (0.12, -0.3), (0.30, 0.4), (0.42, 1.3), (0.49, 1.5), (HIT, -1.0), (0.62, -1.0), (0.78, -0.9), (0.92, -0.7), (1.01, -0.9)],
    "handx": [(0, 17.5), (0.12, 11), (0.3, 8), (0.42, 15), (0.49, 17), (HIT, 4), (0.62, 1), (0.80, 4), (1.0, 4)],
    "handy": [(0, 39), (0.12, 37), (0.3, 33), (0.42, 33), (0.49, 33), (HIT, 30), (0.62, 27), (0.80, 29), (1.0, 25)],
    "tabard": [(0, 0), (0.12, 11), (0.24, 17), (0.36, 10), (0.46, 20), (HIT, -24), (0.64, -12), (0.76, 6), (0.88, -6), (1.0, 4)],
    "arm_l": [(0, 0), (1.03, 0)], "fore_l": [(0, 0), (1.03, 0)],
    "sx": [(0, 45.5), (0.12, 44), (0.28, 38), (0.42, 28), (0.49, 26), (0.515, 40), (HIT, 55), (0.62, 54), (0.78, 51), (0.92, 48), (1.01, 47)],
    "sy": [(0, 34.5), (0.12, 34), (0.28, 36), (0.42, 38), (0.49, 39), (0.515, 34), (HIT, 24), (0.62, 19), (0.78, 24), (0.92, 31), (1.01, 32)],
    "srot": [(0, 0), (0.12, 4), (0.28, 18), (0.42, 40), (0.49, 42), (0.515, 10), (HIT, -24), (0.62, -44), (0.78, -24), (0.92, -4), (1.01, 0)],
    "wide": [(0, 0.6), (0.30, 0.6), (0.45, 0.8), (0.53, 1), (0.94, 1), (1.02, 0.7)],
}
CH = {k: v + _tail(H.CH[k], v[-1][0] + OFF + 0.02) for k, v in CH.items()}
WAY = [(0, 190), (0.98, 190)] + _tail(H.WAY, 1.05)
ANG = [(0, 25.9), (0.06, 60), (0.12, 128), (0.24, 158), (0.42, 156), (0.49, 150), (HIT, 180), (0.62, 194), (0.80, 188), (0.98, 190)] + [(t, a + 360) for t, a in _tail(H.ANG, 1.05)]
PUSH = [[0.0, 0], [0.535, 0], [0.56, 44], [0.62, 72], [0.78, 74], [0.82, 62], [1.225, 58], [1.26, 74], [1.4, 84], [1.6, 78], [1.94, 0]]
SINK = [[0.0, 0], [0.535, 0], [0.565, -44], [0.62, -74], [0.68, -70], [0.76, -30], [0.80, 34], [0.86, 40], [0.95, 32], [1.225, 26], [1.255, 58], [1.31, 48], [1.52, 40], [1.70, 0], [1.94, 0]]


def step(t): return B._lin(STEP, t)


def body(t): return B.way(step(t)) * B.WAY + B._ease(PRESS, t)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    x, up = B._foot(side, step(t)); q = t + OFF; w = lambda a, b: s(a - OFF, b - OFF); air = w(1.12, 1.25) - w(1.48, 1.64); pl = s(0.38, 0.46) - s(1.02, 1.10)
    if side == "l": x += 6 * pl + 5 * (s(0.48, HIT) - s(1.02, 1.10)) + 6 * air; up += hop(0.38, 0.46, 3) + hop(0.49, HIT, 3) + hop(1.09 - OFF, CUT, 25) + hop(1.48, 1.62, 2)
    else: x -= 6 * pl + 6 * air; up += hop(1.09 - OFF, CUT, 21)
    return x, up, 14.0 * up / 6.0


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; r1, r2 = V.whip(t, 1.0, HIT + 0.01, 0.05, 14), V.whip(t, 1.0, CUT + 0.01, 0.05, 14); ang = B._ease(ANG, t)
    c["torso"] += 1.6 * r1 + 1.6 * r2; c["srot"] += 5 * r1; c["hy"] += 1.4 * V.whip(t, 1.0, FALL, 0.07, 12)
    c["sh_r"] = ((5.5 if k > 0 else 1.8) * k, 0.6 * abs(k)); feet = {s: foot(s, t) for s in "lr"}
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); x, y, w = c["handx"] + c["hx"], c["handy"] + c["hy"], s(1.00, 1.10) * (1 - s(1.42, 1.54))
    if w > 0:
        sx, sy, _a = A.RIG[0].world(V.body(c, feet, (x, y), ang, None), "upper_arm_r"); q = math.radians(B._ease(WAY, t))
        x += (sx / A.G - 40 + ARM * math.cos(q) - x) * w; y += (sy / A.G - 40 + ARM * math.sin(q) - y) * w
    out = V.body(c, feet, (x, y), ang, 0.0 if t > 1.18 or t < 0.4 else None); S.shield(c, out)
    return out, 1.0 - 0.3 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.05) / 0.07)))


def build():
    a, z = SWAP; V.trace("skill_collapse", pose, body, 1.195, 1.29, "ruincut"); V.trace("skill_collapse", pose, body, 0.485, 0.60, "maul", "shield", (6.0, 14.0))
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
