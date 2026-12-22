"""Ironwall Counter (the owner's call, 2026-12-22): the heavy steps and one slash up across the enemy (0.54 s), two steps back, the blade struck on the
shield's rim so that it rings (0.92 s) and laid along it, point at the enemy: he waits; then home. Clip "skill_ironwall"."""
import aldric_basic as B
import aldric_rend as R
import aldric_slam as S

LATE, IMPACT, OFF, HALF, STAND, CLANG, BACK = 0.04, 0.54, 0.64, 0.816, 0.82, 0.92, 1.24
DUR = BACK + B.DUR - HALF
SWAP = (0.72, 1.32)
CH = {
    "hx": [(0, 0), (0.1, -2), (0.26, 0), (0.46, -3), (0.54, 5), (0.62, 5), (0.74, -1), (0.86, -2), (0.92, 1), (1.2, 0), (DUR, 0)],
    "hy": [(0, 0), (0.1, 3), (0.17, 1.4), (0.21, 3), (0.27, 1.4), (0.32, 3), (0.41, 2), (0.48, 5), (0.54, 2.5), (0.62, 2), (0.74, 2), (0.86, 2), (0.92, 5.5), (1.2, 5), (1.36, 1.5), (DUR, 0)],
    "torso": [(0, 0), (0.12, 4), (0.4, 6), (0.48, 12), (0.54, -4), (0.62, -8), (0.74, -4), (0.86, -7), (0.92, 9), (1.0, 7), (1.2, 7), (1.36, 0), (DUR, 0)],
    "head": [(0, 0), (0.12, -2), (0.48, -7), (0.54, 2), (0.62, 4), (0.86, 4), (0.92, -6), (1.0, -5), (1.2, -5), (1.36, 0), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.4), (0.4, -0.9), (0.47, -1), (0.54, 1), (0.62, 1.1), (0.76, 0.2), (0.92, 0.3), (1.2, 0.3), (1.36, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.1, 13), (0.22, 8), (0.42, 6), (0.48, 9), (0.51, 26), (0.54, 40), (0.58, 38), (0.64, 34), (0.74, 25), (0.86, 21), (0.92, 28), (1.2, 27), (1.36, 18), (DUR, 17.5)],
    "handy": [(0, 39), (0.1, 37), (0.22, 34), (0.42, 34), (0.48, 38), (0.51, 38), (0.54, 26), (0.58, 17), (0.64, 14), (0.74, 14), (0.86, 11), (0.92, 21), (1.2, 21), (1.36, 38), (DUR, 39)],
    "ang": [(0, 25.9), (0.07, 60), (0.12, 105), (0.22, 146), (0.42, 160), (0.48, 148), (0.505, 90), (0.52, 38), (0.54, -14), (0.57, -52), (0.64, -66), (0.74, -70), (0.86, -62), (0.92, 2), (0.95, -5), (0.99, 0),
            (1.2, 0), (1.34, 25.9), (DUR, 25.9)],
    "len": [(0, 1), (0.07, 0.6), (0.12, 0.6), (0.22, 1), (0.47, 1), (0.495, 0.6), (0.51, 0.62), (0.535, 1), (DUR, 1)],
    "tabard": [(0, 0), (0.1, 9), (0.24, 14), (0.47, 14), (0.54, -16), (0.62, 2), (0.74, -12), (0.86, 2), (0.92, 8), (1.0, -3), (1.2, 0), (1.34, -9), (DUR, 0)],
    "arm_l": [(0, 0), (DUR, 0)], "fore_l": [(0, 0), (DUR, 0)],
    "sx": [(0, 45.5), (0.4, 46), (0.54, 40), (0.62, 40), (0.72, 45), (0.86, 48), (0.92, 48), (1.2, 48), (1.34, 45.5), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.4, 34), (0.54, 32), (0.62, 32), (0.72, 32), (0.86, 31), (0.92, 33), (1.2, 33), (1.34, 34.5), (DUR, 34.5)],
    "srot": [(0, 0), (0.4, 0), (0.54, 12), (0.62, 10), (0.72, 0), (0.86, -4), (0.92, 3), (0.97, 0), (DUR, 0)],
    "wide": [(0, 1), (DUR, 1)],
}


def _step(t: float) -> float:
    if t < OFF:
        return min(0.6, max(0.0, t - LATE))
    if t < STAND:
        u = (t - OFF) / (STAND - OFF)
        return B.BACK0 + (HALF - B.BACK0) * u * u * (3 - 2 * u)
    return HALF + max(0.0, t - BACK)


def body(t: float) -> float:
    return B.way(_step(t)) * B.WAY


def march() -> list:
    n = int(round(DUR * 60))
    return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(n + 1)]


def pose(t: float) -> tuple:
    c = {k: B._ease(v, t) for k, v in CH.items()}
    out = R.figure(c, _step(t), c["handx"] + c["hx"], c["handy"] + c["hy"], c["ang"])
    S.shield(c, out)
    return out, c["len"]


def build() -> dict:
    a, z = SWAP
    zt = {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}
    zt.update({p: [[0.86, 1.26, v]] for p, v in (("blade", 30), ("forearm_r", 31))})      # the blade lies over the shield's rim
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), zt)
