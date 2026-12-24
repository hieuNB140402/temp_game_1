"""Iron Cut (the owner's call, 2026-12-22): Aldric's basic attack is a horizontal cut at chest height. Three heavy running steps with the feet
planted on the stones, the shoulders wound back, the sword swept level from behind him across the front (foreshortened as it points at the
viewer), held, then the steps back. Clip "basic_cut"; the body's way is MARCH (skills.json "march", SkillMotion "march": [t, share of the way]).
All in art px on the 64 grid; WAY is the distance the feet are planned for."""
import math

import aldric_anims as A

IMPACT, DUR, WAY = 0.52, 1.03, 70.4
BACK0, BACK1 = 0.68, 1.0                       # the way back: the forward steps in reverse
GO = [(0.0, 0.0), (0.06, 0.0), (0.12, 0.07), (0.15, 0.15), (0.21, 0.32), (0.26, 0.47), (0.33, 0.69), (0.41, 0.92), (0.47, 1.0), (9, 1.0)]
# foot plants in the world: (from, to, x) of the ankle; between two plants the foot swings
FOOT = {"l": [(-1, 0.05, 38.5), (0.15, 0.22, 56.0), (0.41, 9, 116.4)], "r": [(-1, 0.125, 20.5), (0.26, 0.34, 65.0), (0.45, 9, 87.4)]}
STEPS = [0.15, 0.26, 0.41]                     # the plants that raise dust
# channel: [(t, value)], eased between keys
CH = {
    "hx": [(0, 0), (0.08, -1.5), (0.2, 1), (0.42, -1), (0.5, 4), (0.54, 5), (0.66, 4.5), (0.8, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 2.4), (0.13, 0.8), (0.17, 2.4), (0.23, 0.8), (0.28, 2.4), (0.37, 0.8), (0.44, 3.0), (0.52, 3.6), (0.66, 3.0),
           (0.78, 1.4), (0.88, 1.8), (DUR, 0)],
    "torso": [(0, 0), (0.1, 5), (0.3, 7), (0.43, -7), (0.5, 9), (0.54, 13), (0.66, 11), (0.82, 3), (DUR, 0)],
    "head": [(0, 0), (0.1, -3), (0.3, -4), (0.43, 5), (0.5, -5), (0.54, -8), (0.66, -7), (0.82, -2), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.3), (0.4, -1), (0.445, -1), (0.51, 1), (0.55, 1.15), (0.66, 1.05), (0.86, 0.1), (DUR, 0)],
    "handx": [(0, 17.5), (0.1, 15), (0.22, 9), (0.38, 5.5), (0.45, 5), (0.475, 14), (0.495, 27), (0.52, 37), (0.56, 39), (0.66, 38), (0.86, 20), (DUR, 17.5)],
    "handy": [(0, 39), (0.1, 36), (0.22, 32), (0.38, 27), (0.45, 27), (0.475, 32), (0.495, 32), (0.52, 29), (0.56, 27.5), (0.66, 28), (0.86, 37), (DUR, 39)],
    "tabard": [(0, 0), (0.12, 8), (0.2, 14), (0.3, 16), (0.42, 12), (0.52, -10), (0.6, 4), (0.7, -8), (0.85, -10), (DUR, 0)],
    "arm_l": [(0, 0), (0.15, -10), (0.4, -16), (0.5, 14), (0.56, 20), (0.66, 18), (0.86, 2), (DUR, 0)],
    "fore_l": [(0, 0), (0.15, 6), (0.4, 8), (0.5, -8), (0.56, -10), (0.66, -8), (0.86, 0), (DUR, 0)],
    # the sword: its angle on the screen and its length there (1 = across the view, small = pointing at the viewer)
    "ang": [(0, 25.9), (0.08, 45), (0.16, 100), (0.24, 142), (0.38, 172), (0.445, 176)],
    "len": [(0, 1), (0.08, 0.76), (0.16, 0.55), (0.24, 0.78), (0.38, 1), (0.445, 1)],
}
SWEEP = [(0.445, 176), (0.462, 150), (0.478, 105), (0.494, 48), (0.51, 12), (0.52, 2), (0.56, -20), (0.62, -26), (0.68, -24)]   # round him, seen from a little above


def _ease(keys: list, t: float) -> float:
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            u = max(0.0, (t - a) / (b - a))
            u = u * u * (3 - 2 * u) if b - a > 0.05 else u
            return va + (vb - va) * u
    return keys[-1][1]


def _lin(keys: list, t: float) -> float:
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            return va + (vb - va) * max(0.0, (t - a) / (b - a))
    return keys[-1][1]


def _forward_t(t: float) -> float:
    """The moment of the way there that the body and feet show at t: on the way back it runs in reverse."""
    if t <= BACK0:
        return t
    return max(0.0, 0.47 - (t - BACK0) / (BACK1 - BACK0) * 0.47)


def way(t: float) -> float:
    return _lin(GO, _forward_t(t))


def march() -> list:
    n = int(round(DUR * 60))
    return [[round(i / 60, 4), round(way(i / 60), 4)] for i in range(n + 1)]


def _foot(side: str, t: float) -> tuple:
    """(x in the body's frame, height over the floor) of an ankle."""
    f = _forward_t(t)
    b = way(t) * WAY
    pl = FOOT[side]
    for i, (a, z, x) in enumerate(pl):
        if f <= z and f >= a:
            return x - b, 0.0
        if i + 1 < len(pl) and z < f < pl[i + 1][0]:
            u = (f - z) / (pl[i + 1][0] - z)
            return x + (pl[i + 1][2] - x) * (u * u * (3 - 2 * u)) - b, 6.0 * math.sin(math.pi * u)
    return pl[-1][2] - b, 0.0


def _ik(r, out: dict, names: tuple, target: tuple, bend: str, low: float = 0.0) -> float:
    """Turns names[0], names[1] so that joint names[2] is at target (rig px); returns the second's world angle."""
    up, lo, end = names
    out[up] = (*out.get(up, (0, 0, 0))[:2], 0.0)
    sx, sy, _ = r.world(out, up)
    par = r.world(out, r.parent[up])[2]
    p = r.pivot
    l1, l2 = math.dist(p[up], p[lo]), low or math.dist(p[lo], p[end])
    u0 = math.degrees(math.atan2(p[lo][1] - p[up][1], p[lo][0] - p[up][0]))
    f0 = math.degrees(math.atan2(p[end][1] - p[lo][1], p[end][0] - p[lo][0]))
    dx, dy = target[0] - sx, target[1] - sy
    d = min(max(math.hypot(dx, dy), abs(l1 - l2) + 1.0), l1 + l2 - 0.3)
    th = math.degrees(math.atan2(dy, dx))
    al = math.degrees(math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))))
    c = []
    for s in (-1, 1):
        q = math.radians(th + s * al)
        c.append((sx + l1 * math.cos(q), sy + l1 * math.sin(q), th + s * al))
    ex, ey, pu = max(c, key=lambda v: v[0] if bend == "front" else v[1])
    hx, hy = sx + d * math.cos(math.radians(th)), sy + d * math.sin(math.radians(th))
    pf = math.degrees(math.atan2(hy - ey, hx - ex))
    out[up] = (*out[up][:2], A._wrap(pu - u0 - par))
    out[lo] = (0.0, 0.0, A._wrap(pf - f0 - (pu - u0)))
    return pf - f0


def pose(t: float) -> tuple:
    r, G = A.RIG[0], A.G
    c = {k: _ease(v, t) for k, v in CH.items()}
    if t > 0.445:
        if t <= 0.68:
            phi = math.radians(_lin(SWEEP, t))
            x, y = math.cos(phi), 0.3 * math.sin(phi) + 0.04
            c["ang"], c["len"] = math.degrees(math.atan2(y, x)), max(0.42, math.hypot(x, y))
        else:
            phi = math.radians(-24)
            a0, l0 = math.degrees(math.atan2(0.3 * math.sin(phi) + 0.04, math.cos(phi))), 0.92
            u = min(1.0, (t - 0.68) / 0.24)
            u = u * u * (3 - 2 * u)
            c["ang"], c["len"] = a0 + (25.9 - a0) * u, l0 + (1 - l0) * u
    k = c["turn"]
    out = {"hips": (c["hx"] * G, c["hy"] * G, 0.0), "torso": (0.0, 0.0, c["torso"]), "head": (0.0, 0.0, c["head"]),
           "tabard_lower": (0.0, 0.0, c["tabard"]),
           "pauldron_r": ((5.5 if k > 0 else 2.0) * k * G, 0.6 * abs(k) * G, 0.0), "upper_arm_r": ((6.0 if k > 0 else 2.0) * k * G, 0.6 * abs(k) * G, 0.0),
           "pauldron_l": (-2.0 * k * G, 0.0, 0.0), "upper_arm_l": (-2.5 * k * G, 0.0, c["arm_l"]), "forearm_l": (0.0, 0.0, c["fore_l"])}
    for s in ("l", "r"):
        fx, up = _foot(s, t)
        a = _ik(r, out, ("thigh_" + s, "shin_" + s, "foot_" + s), (A_X(fx), A_Y(56.0 - up)), "front")
        out["foot_" + s] = (0.0, 0.0, A._wrap(-a + (14.0 * up / 6.0)))
        out["tasset_" + s] = (0.0, 0.0, 0.35 * out["thigh_" + s][2])
    a = _ik(r, out, ("upper_arm_r", "forearm_r", "blade"), (A_X(c["handx"]) + c["hx"] * G, A_Y(c["handy"]) + c["hy"] * G), "down")
    out["blade"] = (0.0, 0.0, A._wrap(c["ang"] - 25.92 - a))
    return out, c["len"]


def A_X(x: float) -> float:
    return 40 * A.G + x * A.G


def A_Y(y: float) -> float:
    return 40 * A.G + y * A.G


def build() -> dict:
    n = int(round(DUR * 120))
    keys, blade = [], []
    for i in range(n + 1):
        t = i * DUR / n
        p, ln = pose(t)
        p = {q: tuple(round(v, 3) for v in w) for q, w in p.items()}
        keys.append((t, p))
        blade.append([round(t, 4), 0, 0, p["blade"][2], round(ln, 3), round(ln, 3), "l"])
    return A._clip(keys, {"blade": A._split_wraps(blade)}, {}, DUR)


if __name__ == "__main__":
    import json
    print(json.dumps(march()))
