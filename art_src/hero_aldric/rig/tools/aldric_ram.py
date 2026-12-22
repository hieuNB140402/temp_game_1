"""Tempo Ram (the owner's call, 2026-12-22): he drops behind the shield and runs, faster with every step, throws his whole weight into the enemy
(0.46 s) and drives it back over the stones ("push" in skills.json moves the enemy), then straightens and steps back. Clip "skill_ram"."""
import math

import aldric_basic as B
import aldric_rend as R
import aldric_slam as S

RUN, IMPACT, BACK, PUSH = 0.07, 0.46, 0.80, 8.0
DUR = BACK + B.BACK1 - B.BACK0 + 0.04
SWAP = (0.08, 0.98)
CH = {
    "hx": [(0, 0), (0.08, -3), (0.2, 1), (0.4, -1), (0.46, 7), (0.56, 9), (0.66, 7), (0.82, 1), (0.96, 0), (DUR, 0)],
    "hy": [(0, 0), (0.08, 5.5), (0.2, 5), (0.26, 6), (0.32, 4.8), (0.38, 6), (0.42, 5), (0.46, 5.6), (0.56, 6.2), (0.66, 5), (0.8, 1), (0.96, 1.4), (DUR, 0)],
    "torso": [(0, 0), (0.08, 8), (0.2, 16), (0.4, 17), (0.46, 24), (0.56, 25), (0.66, 18), (0.8, -3), (0.96, 1), (DUR, 0)],
    "head": [(0, 0), (0.08, -5), (0.2, -12), (0.4, -12), (0.46, -15), (0.56, -17), (0.66, -12), (0.8, 3), (0.96, 0), (DUR, 0)],
    "turn": [(0, 0), (0.08, 0.3), (0.2, -0.3), (0.4, -0.2), (0.46, -1.1), (0.56, -1.2), (0.7, -0.6), (0.86, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.1, 11), (0.2, 6), (0.46, 5), (0.56, 5), (0.7, 9), (0.86, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.1, 36), (0.2, 31), (0.46, 28), (0.56, 28), (0.7, 33), (0.86, 38), (DUR, 39)],
    "ang": [(0, 25.9), (0.07, 70), (0.12, 128), (0.2, 160), (0.46, 172), (0.56, 170), (0.68, 140), (0.78, 70), (0.88, 27), (DUR, 25.9)],
    "len": [(0, 1), (0.07, 0.6), (0.12, 0.75), (0.2, 1), (0.62, 1), (0.74, 0.62), (0.88, 1), (DUR, 1)],
    "tabard": [(0, 0), (0.1, 10), (0.2, 18), (0.42, 22), (0.48, -18), (0.58, 4), (0.7, -2), (0.86, -10), (DUR, 0)],
    "arm_l": [(0, 0), (DUR, 0)], "fore_l": [(0, 0), (DUR, 0)],
    "sx": [(0, 45.5), (0.08, 45), (0.2, 49), (0.38, 49), (0.42, 46), (0.46, 54), (0.56, 55), (0.68, 52), (0.86, 46), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.08, 32), (0.2, 29), (0.42, 29), (0.46, 27), (0.56, 27), (0.68, 29), (0.86, 34), (DUR, 34.5)],
    "srot": [(0, 0), (0.08, -4), (0.2, 7), (0.42, 9), (0.46, -3), (0.56, -5), (0.7, -6), (0.86, 0), (DUR, 0)],
    "wide": [(0, 1), (DUR, 1)],
}


def _step(t: float) -> float:
    """Iron Cut's walk, speeding up; it stands still while he pushes."""
    if t < IMPACT:
        return 0.47 * max(0.0, (t - RUN) / (IMPACT - RUN)) ** 1.35
    return 0.55 if t < BACK else B.BACK0 + t - BACK


def body(t: float) -> float:
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    go = 1 - (1 - max(0.0, min(1.0, (t - IMPACT) / 0.14))) ** 3
    return B.way(_step(t)) * B.WAY + PUSH * go * (1 - s(BACK, BACK + 0.2))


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
