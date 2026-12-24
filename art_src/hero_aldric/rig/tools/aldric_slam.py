"""Shield Edge Slam (the owner's call, 2026-12-22): the heavy steps behind the shield, a shove with its face (0.54 s), the shield swung up over his
head and its iron edge chopped down on the enemy's shoulder (0.90 s), then the steps back. Clip "skill_shieldslam"; the body's way is
skills.json "march". Turned edge-on the shield narrows ("wide")."""
import math

import aldric_basic as B
import aldric_rend as R

LATE, HOLD, IMPACT, SLAM = 0.04, 0.36, 0.54, 0.90
DUR = B.DUR + LATE + HOLD
SWAP = (0.13, 1.2)                              # the shield shows its front in between
CH = {
    "hx": [(0, 0), (0.1, -2), (0.26, 0), (0.49, -3), (0.54, 7), (0.6, 7), (0.74, -2), (0.84, -2.5), (0.9, 8), (1.06, 7), (1.2, 0), (DUR, 0)],
    "hy": [(0, 0), (0.1, 3), (0.17, 1.4), (0.21, 3), (0.27, 1.4), (0.32, 3), (0.41, 1.4), (0.49, 4), (0.54, 3.4), (0.62, 2.6), (0.78, 0.2), (0.84, 0.6), (0.9, 6),
           (0.94, 5.2), (1.06, 5), (1.2, 1.4), (DUR, 0)],
    "torso": [(0, 0), (0.12, 4), (0.4, 5), (0.49, -7), (0.54, 11), (0.62, 7), (0.78, -13), (0.84, -15), (0.9, 19), (0.94, 22), (1.06, 18), (1.22, 1), (DUR, 0)],
    "head": [(0, 0), (0.12, -3), (0.49, 5), (0.54, -7), (0.62, -4), (0.78, 7), (0.84, 8), (0.9, -12), (1.06, -11), (1.22, 0), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.2), (0.4, 0.2), (0.49, 0.6), (0.54, -1), (0.62, -0.9), (0.78, 0.5), (0.84, 0.6), (0.9, -1.1), (1.06, -1), (1.22, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.14, 13), (0.4, 12), (0.54, 8), (0.62, 8), (0.8, 13), (0.9, 5), (1.06, 6), (1.22, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.14, 38), (0.54, 36), (0.8, 37), (0.9, 32), (1.06, 33), (1.22, 38.5), (DUR, 39)],
    "ang": [(0, 25.9), (0.14, 60), (0.4, 74), (0.54, 138), (0.62, 140), (0.8, 118), (0.9, 170), (1.06, 164), (1.22, 40), (DUR, 25.9)],
    "len": [(0, 1), (0.14, 0.62), (0.49, 0.62), (0.54, 0.95), (0.66, 0.95), (0.8, 0.8), (0.9, 1), (1.06, 1), (1.14, 0.7), (1.24, 1), (DUR, 1)],
    "tabard": [(0, 0), (0.12, 10), (0.24, 15), (0.34, 17), (0.46, 14), (0.54, -14), (0.64, 2), (0.8, 8), (0.9, -16), (1.0, 2), (1.12, -10), (DUR, 0)],
    "arm_l": [(0, 0), (DUR, 0)], "fore_l": [(0, 0), (DUR, 0)],
    "sx": [(0, 45.5), (0.13, 47), (0.4, 47), (0.49, 42), (0.54, 54), (0.6, 53.5), (0.7, 49), (0.8, 37), (0.84, 35), (0.872, 47), (0.9, 57), (1.06, 57), (1.2, 46), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.13, 30), (0.4, 29.5), (0.49, 30), (0.54, 28), (0.6, 28), (0.7, 17), (0.8, 6), (0.84, 5), (0.872, 6), (0.9, 18.5), (0.94, 20), (1.06, 20.5), (1.2, 33), (DUR, 34.5)],
    "srot": [(0, 0), (0.13, -5), (0.49, 4), (0.54, -8), (0.6, -14), (0.7, -100), (0.8, -190), (0.84, -202), (0.872, -132), (0.9, -74), (0.94, -64), (1.06, -62), (1.2, -4), (DUR, 0)],
    "wide": [(0, 1), (0.6, 1), (0.72, 0.8), (0.82, 0.62), (0.9, 0.5), (1.06, 0.55), (1.17, 1), (DUR, 1)],
}


def _step(t: float) -> float:
    t = max(0.0, t - LATE)
    return t if t < 0.6 else 0.6 if t < 0.6 + HOLD else t - HOLD


def body(t: float) -> float:
    return B.way(_step(t)) * B.WAY


def march() -> list:
    n = int(round(DUR * 60))
    return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(n + 1)]


def shield(c: dict, out: dict) -> None:
    """The shield's grip at (sx, sy) and its turn srot on the screen: the arm reaches for it, the grip takes up what is left."""
    import aldric_anims as A
    r, G = A.RIG[0], A.G
    high = max(0.0, min(1.0, (31.0 - c["sy"]) / 14.0))          # a shield held high stands off him, so that the shoulder and the arm under it show
    tx, ty = B.A_X(c["sx"] + c["hx"] + 5.0 * high), B.A_Y(c["sy"] + c["hy"] - 2.0 * high)
    k = c["turn"]
    out["pauldron_l"] = (-3.0 * k * G, 0.0, 0.0)
    out["upper_arm_l"] = (-3.5 * k * G, 0.0, 0.0)
    B._ik(r, out, ("upper_arm_l", "forearm_l", "shield"), (tx, ty), "down", 46.0)
    x, y, a = r.world(out, "shield")
    q = math.radians(r.world(out, "forearm_l")[2])
    dx, dy = tx - x, ty - y
    out["shield"] = (dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q), c["srot"] - a)


def pose(t: float) -> tuple:
    c = {k: B._ease(v, t) for k, v in CH.items()}
    out = R.figure(c, _step(t), c["handx"] + c["hx"], c["handy"] + c["hy"], c["ang"])
    shield(c, out)
    return out, c["len"]


def faces(wide: list, swap: tuple = SWAP, dur: float = DUR) -> dict:
    """The shield's two pictures: the back outside SWAP, the front (as wide as "wide" says) inside it."""
    (a, z), n = swap, int(round(dur * 60))
    ts = sorted({round(i * dur / n, 4) for i in range(n + 1)} | {a - 0.001, a, z - 0.001, z})
    on = lambda t: a <= t < z
    return {"shield_front": [[t, 0, 0, 0, round(B._ease(wide, t), 3) if on(t) else 0, 1 if on(t) else 0, "l"] for t in ts],
            "shield_back": [[t, 0, 0, 0, 0 if on(t) else 1, 0 if on(t) else 1, "l"] for t in ts]}


def build() -> dict:
    a, z = SWAP
    return R.baked(pose, DUR, faces(CH["wide"]), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
