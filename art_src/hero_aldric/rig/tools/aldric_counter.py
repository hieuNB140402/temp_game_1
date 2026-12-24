"""The counter after a parry (review round 3, 2026-12-23): it starts out of the parry's heave (aldric_parry.py at FROM), so shield and sword do not jump.
The shield knocks the weapon the rest of the way aside while the sword goes up behind his shoulder; one long step, the boot slams down, and the whole
of him falls into a slanting chop, arm and blade in one line, that reaches the enemy on the blow (0.26 s). BattleThemeHelper._rig_counter carries the
body: rig.json "counter_step" [start, secs, reach] (s, s, screen px in front of the enemy), held 0.3 s, home in 0.22 s. Clip "counter"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

STEP, WAY, HOME, DUR, IMPACT = [0.08, 0.16, 205.0], 33.2, -5.2, 0.78, 0.26
SWAP, ARM, CUT = (0.0, 0.155), 16.6, (0.19, 0.29)                          # the shield's front shows; shoulder to grip with the arm out; the chop
CH = {
    "hx": [(0, 4.2), (0.07, 2.5), (0.17, -2), (0.21, -1.5), (0.26, 5), (0.33, 6.5), (0.54, 6), (0.7, 0), (DUR, 0)],
    "hy": [(0, 2.7), (0.07, 2.2), (0.14, 0.4), (0.20, 1.0), (0.26, 5.0), (0.33, 6.2), (0.54, 5.2), (0.68, 1.6), (DUR, 0)],
    "torso": [(0, 12), (0.05, 14), (0.17, -12), (0.21, -10), (0.26, 14), (0.33, 21), (0.54, 18), (0.7, 3), (DUR, 0)],
    "head": [(0, -8), (0.05, -9), (0.17, 8), (0.21, 6), (0.26, -9), (0.33, -14), (0.54, -12), (0.7, -2), (DUR, 0)],
    "turn": [(0, -1.2), (0.05, -1.4), (0.18, -1.2), (0.21, -0.8), (0.26, 0.9), (0.33, 1.25), (0.54, 1.1), (0.72, 0.1), (DUR, 0)],
    "sx": [(0, 57), (0.045, 60), (0.11, 54), (0.2, 47), (0.27, 41), (0.54, 42), (0.72, 45.5), (DUR, 45.5)],
    "sy": [(0, 20.3), (0.045, 18.5), (0.11, 24), (0.2, 31), (0.27, 34), (0.54, 34), (0.72, 34.5), (DUR, 34.5)],
    "srot": [(0, -15), (0.045, -24), (0.11, -10), (0.2, 2), (0.27, 12), (0.54, 9), (0.72, 0), (DUR, 0)],
    "wide": [(0, 1), (0.09, 1), (0.155, 0.6), (DUR, 0.6)],
    "handx": [(0, 16), (0.06, 13), (0.12, 10.5), (0.19, 9.5), (0.22, 10), (0.54, 17.5), (DUR, 17.5)],
    "handy": [(0, 38), (0.06, 29), (0.12, 16), (0.19, 11.5), (0.22, 11), (0.54, 39), (DUR, 39)],
    "ang": [(0, 20.5), (0.06, -38), (0.12, -112), (0.18, -140), (0.22, -142), (0.54, 25.9), (DUR, 25.9)],
    "tabard": [(0, -8), (0.12, 12), (0.24, 9), (0.3, -14), (0.4, 4), (0.54, 0), (0.64, -8), (DUR, 0)],
}
LINE = [(0, -132), (0.19, -132), (0.213, -96), (0.236, -42), (0.26, 8), (0.28, 22), (0.33, 29), (9, 28)]         # the chop: the way arm and blade point together


def _s(a, b, t):
    u = max(0.0, min(1.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def body(t):
    u = max(0.0, min(1.0, (t - STEP[0]) / STEP[1])); q = 2 * u * u if u < 0.5 else 1 - (2 - 2 * u) ** 2 / 2
    v = max(0.0, min(1.0, (t - 0.54) / 0.22)); w = 2 * v * v if v < 0.5 else 1 - (2 - 2 * v) ** 2 / 2
    return WAY * q + (HOME - WAY) * w


def foot(side, t):
    hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    if side == "l": x = 43.5 + 37.0 * _s(0.06, 0.225, t) + (HOME - 42.0) * _s(0.64, 0.76, t); up = hop(0.06, 0.225, 7.0) + hop(0.64, 0.76, 4.0)
    else: x = 13.5 + 32.0 * _s(0.14, 0.28, t) + (HOME - 25.0) * _s(0.55, 0.67, t); up = hop(0.14, 0.28, 2.5) + hop(0.55, 0.67, 4.0)
    return x - body(t), up, 2.4 * up


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; ring = V.whip(t, 1.0, IMPACT + 0.01, 0.055, 14)
    c["torso"] += 1.4 * ring; c["srot"] += 3 * ring; c["sh_r"] = ((5.0 if k > 0 else 1.6) * k, 0.6 * abs(k))
    feet = {s: foot(s, t) for s in "lr"}; free = (c["handx"] + c["hx"], c["handy"] + c["hy"]); ang = c["ang"]; w = _s(0.185, 0.21, t) * (1 - _s(0.55, 0.74, t))
    if w > 0:
        x, y, _a = A.RIG[0].world(V.body(c, feet, free, ang, None), "upper_arm_r"); x, y = x / A.G - 40, y / A.G - 40
        d = B._ease(LINE, t) + 1.5 * ring; q = math.radians(d); free = tuple(f + (g - f) * w for f, g in zip(free, (x + ARM * math.cos(q), y + ARM * math.sin(q)))); ang += (d - ang) * w
    out = V.body(c, feet, free, ang, 1.5); S.shield(c, out)
    return out, 1.0


def build():
    a, z = SWAP; V.trace("counter", pose, body, *CUT)
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}, blend=0.0)
