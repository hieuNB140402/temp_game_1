"""The counter after a parry (the owner's call, 2026-12-22): the raised shield knocks the enemy's weapon aside, one long planted step, a slanting
cut from the shoulder that reaches the enemy on the blow (0.26 s). BattleThemeHelper._rig_counter carries the body: rig.json "counter_step"
[start, secs, reach] (s, s, screen px in front of the enemy), held 0.3 s, home in 0.22 s. Clip "counter"."""
import math

import aldric_anims as A
import aldric_basic as B

STEP, WAY, HOME, DUR = [0.08, 0.16, 205.0], 33.2, -5.2, 0.78
CH = {
    "hx": [(0, 0), (0.06, 1.5), (0.18, -1), (0.26, 4.5), (0.34, 5.5), (0.54, 5), (0.7, 0), (DUR, 0)],
    "hy": [(0, 2.5), (0.07, 1.6), (0.14, 0.6), (0.21, 2.6), (0.27, 4.2), (0.54, 3.6), (0.68, 1.4), (DUR, 0)],
    "torso": [(0, -9), (0.07, -12), (0.18, -9), (0.26, 14), (0.33, 19), (0.54, 16), (0.7, 3), (DUR, 0)],
    "head": [(0, 6), (0.18, 6), (0.26, -9), (0.33, -13), (0.54, -11), (0.7, -2), (DUR, 0)],
    "turn": [(0, 0), (0.08, -0.5), (0.18, -1), (0.26, 0.9), (0.33, 1.15), (0.54, 1.05), (0.72, 0.1), (DUR, 0)],
    "handx": [(0.04, 17.5), (0.1, 21), (0.15, 16), (0.19, 13), (0.215, 22), (0.24, 34), (0.26, 38), (0.33, 36), (0.54, 35), (0.72, 19), (DUR, 17.5)],
    "handy": [(0.04, 37), (0.1, 28), (0.15, 18), (0.19, 14.5), (0.215, 14), (0.24, 22), (0.26, 27), (0.33, 33), (0.54, 32.5), (0.72, 38), (DUR, 39)],
    "ang": [(0.04, 0), (0.1, -62), (0.15, -118), (0.19, -136), (0.215, -92), (0.24, -28), (0.26, 14), (0.33, 36), (0.54, 33), (0.72, 27), (DUR, 25.9)],
    "tabard": [(0, -12), (0.12, 12), (0.24, 8), (0.3, -12), (0.4, 4), (0.54, 0), (0.64, -8), (DUR, 0)],
    "arm_l": [(0, 32), (0.05, -30), (0.08, -48), (0.12, -40), (0.2, -8), (0.27, 16), (0.35, 22), (0.54, 18), (0.72, 2), (DUR, 0)],
    "fore_l": [(0, 20), (0.05, -14), (0.08, -26), (0.12, -18), (0.2, 4), (0.27, -8), (0.54, -8), (0.72, 0), (DUR, 0)],
    "shield": [(0, -49), (0.05, 8), (0.08, 16), (0.12, 8), (0.2, 0), (DUR, 0)],
}
SWAP = 0.115   # the shield's front turns away here


def _s(a: float, b: float, t: float) -> float:
    u = max(0.0, min(1.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def body(t: float) -> float:
    u = max(0.0, min(1.0, (t - STEP[0]) / STEP[1]))
    q = 2 * u * u if u < 0.5 else 1 - (2 - 2 * u) ** 2 / 2
    v = max(0.0, min(1.0, (t - 0.54) / 0.22))
    w = 2 * v * v if v < 0.5 else 1 - (2 - 2 * v) ** 2 / 2
    return WAY * q + (HOME - WAY) * w


def foot(side: str, t: float) -> tuple:
    if side == "l":
        x = 38.5 + 40.0 * _s(0.06, 0.21, t) + (HOME - 40.0) * _s(0.64, 0.76, t)
        up = 5.0 * math.sin(math.pi * max(0, min(1, (t - 0.06) / 0.15))) + 4.0 * math.sin(math.pi * max(0, min(1, (t - 0.64) / 0.12)))
    else:
        x = 20.5 + 25.0 * _s(0.14, 0.29, t) + (HOME - 25.0) * _s(0.55, 0.67, t)
        up = 2.5 * math.sin(math.pi * max(0, min(1, (t - 0.14) / 0.15))) + 4.0 * math.sin(math.pi * max(0, min(1, (t - 0.55) / 0.12)))
    return x - body(t), up


def pose(t: float) -> dict:
    r, G = A.RIG[0], A.G
    hold = A._pose("parry", 0.4545)
    c = {k: B._ease(v, t) for k, v in CH.items()}
    k = c["turn"]
    up = 1.0 - _s(0.05, SWAP, t)    # what is left of the raised shield's place
    off = lambda n: tuple(hold.get(n, (0, 0, 0))[i] * up for i in (0, 1))
    pl, ul, fl, sh = off("pauldron_l"), off("upper_arm_l"), off("forearm_l"), off("shield")
    out = {"hips": (c["hx"] * G, c["hy"] * G, 0.0), "torso": (0.0, 0.0, c["torso"]), "head": (0.0, 0.0, c["head"]), "tabard_lower": (0.0, 0.0, c["tabard"]),
           "pauldron_r": ((5.0 if k > 0 else 2.0) * k * G, 0.6 * abs(k) * G, 0.0), "upper_arm_r": ((5.5 if k > 0 else 2.0) * k * G, 0.6 * abs(k) * G, 0.0),
           "pauldron_l": (pl[0] - 2.0 * k * G, pl[1], -8.0 * up), "upper_arm_l": (ul[0] - 2.5 * k * G, ul[1], c["arm_l"]),
           "forearm_l": (*fl, c["fore_l"]), "shield": (*sh, c["shield"])}
    for s in ("l", "r"):
        fx, h = foot(s, t)
        a = B._ik(r, out, ("thigh_" + s, "shin_" + s, "foot_" + s), (B.A_X(fx), B.A_Y(56.0 - h)), "front")
        out["foot_" + s] = (0.0, 0.0, A._wrap(-a + 2.4 * h))
        out["tasset_" + s] = (0.0, 0.0, 0.35 * out["thigh_" + s][2])
    a = B._ik(r, out, ("upper_arm_r", "forearm_r", "blade"), (B.A_X(c["handx"]) + c["hx"] * G, B.A_Y(c["handy"]) + c["hy"] * G), "down")
    out["blade"] = (0.0, 0.0, A._wrap(c["ang"] - 25.92 - a))
    w = _s(0.0, 0.04, t)             # out of the parry's own arm
    if w < 1:
        for n in ("upper_arm_r", "forearm_r", "blade", "pauldron_r"):
            h0, h1 = hold.get(n, (0, 0, 0)), out[n]
            out[n] = (h0[0] + (h1[0] - h0[0]) * w, h0[1] + (h1[1] - h0[1]) * w, h0[2] + A._wrap(h1[2] - h0[2]) * w)
    return out


def build() -> dict:
    n = int(round(DUR * 120))
    keys = []
    A.LAST_TURN[0] = 0.0
    for i in range(n + 1):
        t = i * DUR / n
        keys.append((t, {q: tuple(round(v, 3) for v in x) for q, x in A._keep_blade(pose(t)).items()}))
    on = lambda a, b: [[0, 0, 0, 0, a, a, "l"], [SWAP - 0.001, 0, 0, 0, a, a, "l"], [SWAP, 0, 0, 0, b, b, "l"], [DUR, 0, 0, 0, b, b, "l"]]
    arm = {p: [[0.0, SWAP, z]] for p, z in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}
    return A._clip(keys, {"shield_front": on(1, 0), "shield_back": on(0, 1)}, arm, DUR, blend=0.0)
