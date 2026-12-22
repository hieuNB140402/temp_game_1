"""Armor-Rending Edge (the owner's call, 2026-12-22): Iron Cut's heavy steps with the sword's point ploughing the stones behind him, then the hips
turn and the blade rips up through the armour (0.58 s), held high, and the steps back. Clip "skill_rend"; the body's way is skills.json "march".
tip(t) is the blade's point (art px, the 64 grid of his home), which art/fx/smooth.py draws the sparks and the streak from."""
import math

import aldric_basic as B

LATE = 0.06                                    # the coil before Iron Cut's steps start
IMPACT, DUR, BLADE = 0.58, B.DUR + LATE, 29.0
CH = {
    "hx": [(0, 0), (0.1, -2.5), (0.26, 1), (0.48, -1.5), (0.56, 3), (0.62, 5), (0.8, 4), (0.92, 0), (DUR, 0)],
    "hy": [(0, 0), (0.1, 3.4), (0.19, 1.8), (0.23, 3.4), (0.29, 1.8), (0.34, 3.4), (0.43, 1.8), (0.5, 4.6), (0.54, 4.2), (0.62, 0.8), (0.8, 1.0),
           (0.9, 1.4), (DUR, 0)],
    "torso": [(0, 0), (0.12, 9), (0.36, 11), (0.5, 13), (0.56, 3), (0.62, -9), (0.7, -10), (0.8, -8), (0.96, 1), (DUR, 0)],
    "head": [(0, 0), (0.12, -6), (0.36, -8), (0.5, -9), (0.56, -2), (0.62, 5), (0.8, 4), (0.96, 0), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.6), (0.46, -1), (0.515, -1), (0.57, 0.8), (0.63, 1.1), (0.8, 1.0), (0.98, 0.1), (DUR, 0)],
    "handx": [(0, 17.5), (0.08, 15), (0.15, 10), (0.46, 9), (0.515, 11), (0.535, 22), (0.555, 33), (0.58, 39), (0.62, 37), (0.8, 36), (0.98, 19), (DUR, 17.5)],
    "handy": [(0, 39), (0.08, 37), (0.15, 41), (0.46, 41), (0.515, 40), (0.535, 35), (0.555, 33), (0.58, 26.5), (0.62, 17), (0.66, 15), (0.8, 16), (0.98, 38), (DUR, 39)],
    "tabard": [(0, 0), (0.14, 10), (0.26, 15), (0.36, 17), (0.48, 14), (0.58, -10), (0.66, 5), (0.78, -8), (0.92, -10), (DUR, 0)],
    "arm_l": [(0, 0), (0.2, -8), (0.46, -14), (0.56, 12), (0.62, 24), (0.8, 20), (0.96, 2), (DUR, 0)],
    "fore_l": [(0, 0), (0.2, 6), (0.46, 8), (0.56, -8), (0.62, -12), (0.8, -8), (0.96, 0), (DUR, 0)],
    "len": [(0, 1), (0.06, 0.72), (0.1, 0.6), (0.15, 0.9), (0.18, 1), (0.512, 1), (0.525, 0.76), (0.535, 0.64), (0.546, 0.72), (0.558, 1), (0.8, 1), (0.86, 1), (DUR, 1)],
}
ANG = [(0, 25.9), (0.06, 60), (0.1, 105), (0.15, 142), (0.18, 147), (0.515, 147), (0.535, 88), (0.555, 38), (0.58, -8), (0.6, -38), (0.63, -60), (0.67, -66), (0.8, -62), (0.98, 24),
       (DUR, 25.9)]


def body(t: float) -> float:
    return B.way(max(0.0, t - LATE)) * B.WAY


def march() -> list:
    n = int(round(DUR * 60))
    return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(n + 1)]


def _hand(t: float) -> tuple:
    e = lambda k: B._ease(CH[k], t)
    x, y, a = e("handx") + e("hx"), e("handy") + e("hy"), B._ease(ANG, t)
    if 0.15 <= t <= 0.515:                       # the point stays on the stones while the body bobs
        a = 180.0 - math.degrees(math.asin(max(-1, min(1, (60.6 - y) / BLADE))))
    return x, y, a, e("len")


def tip(t: float) -> tuple:
    x, y, a, ln = _hand(t)
    q = math.radians(a)
    return body(t) + x + BLADE * ln * math.cos(q), y + BLADE * ln * math.sin(q)


def figure(c: dict, step: float, x: float, y: float, ang: float) -> dict:
    """His whole pose from the channels c, the moment of Iron Cut's walk the feet show, the hand's place and the blade's angle."""
    import aldric_anims as A
    r, G = A.RIG[0], A.G
    k, jump, tuck = c["turn"], c.get("lift", 0.0), c.get("tuck", 0.0)      # a leap: how far off the floor, and the feet drawn up under him
    out = {"hips": (c["hx"] * G, (c["hy"] - jump) * G, 0.0), "torso": (0.0, 0.0, c["torso"]), "head": (0.0, 0.0, c["head"]), "tabard_lower": (0.0, 0.0, c["tabard"]),
           "pauldron_r": ((5.5 if k > 0 else 2.0) * k * G, 0.6 * abs(k) * G, 0.0), "upper_arm_r": ((6.0 if k > 0 else 2.0) * k * G, 0.6 * abs(k) * G, 0.0),
           "pauldron_l": (-2.0 * k * G, 0.0, 0.0), "upper_arm_l": (-2.5 * k * G, 0.0, c["arm_l"]), "forearm_l": (0.0, 0.0, c["fore_l"])}
    for s in ("l", "r"):
        fx, up = B._foot(s, step)
        a = B._ik(r, out, ("thigh_" + s, "shin_" + s, "foot_" + s), (B.A_X(fx - (tuck * 0.9 if s == "r" else 0.0)), B.A_Y(56.0 - up - jump - tuck * (1.0 if s == "r" else 0.55))), "front")
        out["foot_" + s] = (0.0, 0.0, A._wrap(-a + 14.0 * up / 6.0 + tuck * 5.0))
        out["tasset_" + s] = (0.0, 0.0, 0.35 * out["thigh_" + s][2])
    a = B._ik(r, out, ("upper_arm_r", "forearm_r", "blade"), (B.A_X(x), B.A_Y(y)), "down")
    out["blade"] = (0.0, 0.0, A._wrap(ang - 25.92 - a))
    return out


def pose(t: float) -> tuple:
    x, y, ang, ln = _hand(t)
    return figure({k: B._ease(v, t) for k, v in CH.items()}, max(0.0, t - LATE), x, y, ang), ln


def baked(pose_at, dur: float, faces: dict = {}, zt: dict = {}, **more) -> dict:
    """The clip of a pose function that returns (pose, blade length)."""
    import aldric_anims as A
    n = int(round(dur * 120))
    keys, blade = [], []
    for i in range(n + 1):
        t = i * dur / n
        p, ln = pose_at(t)
        p = {q: tuple(round(v, 3) for v in w) for q, w in p.items()}
        keys.append((t, p))
        blade.append([round(t, 4), 0, 0, p["blade"][2], round(ln, 3), round(ln, 3), "l"])
    return A._clip(keys, {"blade": A._split_wraps(blade), **faces}, zt, dur, **more)


def build() -> dict:
    return baked(pose, DUR)
