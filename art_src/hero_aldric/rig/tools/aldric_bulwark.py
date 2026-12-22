"""Raise the Bulwark (the owner's call, 2026-12-22): the heavy steps and a shove with the shield's face (0.54 s), two steps back, the shield's point
driven into the floor (0.84 s) with the sword held up beside it while the wall rises, then the rest of the way home. Clip "skill_bulwark"."""
import aldric_basic as B
import aldric_rend as R
import aldric_slam as S

LATE, IMPACT, OFF, HALF, STAND, PLANT, BACK = 0.04, 0.54, 0.62, 0.816, 0.80, 0.84, 1.30
DUR = BACK + B.DUR - HALF
SWAP = (0.12, 1.36)
CH = {
    "hx": [(0, 0), (0.1, -2), (0.26, 0), (0.46, -3), (0.54, 7), (0.6, 7), (0.7, -1), (0.79, -1), (0.84, 3), (1.24, 2), (1.4, 0), (DUR, 0)],
    "hy": [(0, 0), (0.1, 3), (0.17, 1.4), (0.21, 3), (0.27, 1.4), (0.32, 3), (0.41, 1.6), (0.54, 4.5), (0.6, 4.5), (0.7, 2), (0.79, 0), (0.84, 7), (0.95, 6), (1.24, 5.5),
           (1.4, 1.6), (DUR, 0)],
    "torso": [(0, 0), (0.12, 4), (0.4, 0), (0.47, -7), (0.54, 20), (0.6, 19), (0.7, -5), (0.79, -7), (0.84, 9), (0.95, 5), (1.24, 4), (1.4, 0), (DUR, 0)],
    "head": [(0, 0), (0.12, -2), (0.47, 5), (0.54, -13), (0.6, -12), (0.7, 3), (0.79, 4), (0.84, -5), (0.95, -2), (1.24, -2), (1.4, 0), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.3), (0.47, -0.5), (0.54, -1.1), (0.6, -1), (0.72, -0.4), (0.84, -0.5), (1.24, -0.4), (1.4, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.1, 12), (0.22, 8), (0.47, 6), (0.54, 5), (0.62, 6), (0.74, 9), (0.84, 11), (1.24, 11), (1.4, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.1, 36), (0.22, 32), (0.47, 30), (0.54, 28), (0.62, 26), (0.74, 20), (0.84, 19), (1.24, 18.5), (1.4, 38), (DUR, 39)],
    "ang": [(0, 25.9), (0.07, 60), (0.12, 110), (0.22, 150), (0.47, 160), (0.54, 172), (0.62, 180), (0.74, 236), (0.84, 262), (1.24, 263), (1.3, 220), (1.36, 110), (1.43, 40), (DUR, 25.9)],
    "len": [(0, 1), (0.07, 0.6), (0.12, 0.72), (0.22, 1), (1.24, 1), (1.31, 0.75), (1.36, 0.6), (1.43, 1), (DUR, 1)],
    "tabard": [(0, 0), (0.1, 9), (0.24, 14), (0.47, 14), (0.54, -16), (0.62, 2), (0.72, -12), (0.84, 6), (0.95, -2), (1.24, 0), (1.38, -9), (DUR, 0)],
    "arm_l": [(0, 0), (DUR, 0)], "fore_l": [(0, 0), (DUR, 0)],
    "sx": [(0, 45.5), (0.08, 45), (0.24, 47), (0.47, 44), (0.54, 54), (0.6, 54), (0.7, 47), (0.79, 47), (0.84, 49), (1.24, 49), (1.36, 46), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.08, 33), (0.24, 30), (0.47, 29), (0.54, 27), (0.6, 27), (0.7, 24), (0.79, 22), (0.84, 43), (1.24, 43), (1.36, 34.5), (DUR, 34.5)],
    "srot": [(0, 0), (0.24, 4), (0.47, 7), (0.54, -4), (0.6, -5), (0.79, -5), (0.84, 0), (1.24, 0), (DUR, 0)],
    "wide": [(0, 1), (DUR, 1)],
}


def _step(t: float) -> float:
    """Iron Cut's walk; the way home in two halves, he stands behind the planted shield between them."""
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
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
