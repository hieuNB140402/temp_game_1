"""Defeated (the owner's call, 2026-12-22): he reels from the blow, the back foot giving ground, his knee slams down on the stones (0.40 s), the
sword is driven into the floor to hold him up, the shield slides down beside him and the helmet sinks. 1.2 s, held. Clip "defeated"."""
import math

import aldric_anims as A
import aldric_basic as B

KNEE, DUR = 0.40, 1.2
CH = {
    "hx": [(0, 0), (0.1, -4), (0.2, -4.5), (KNEE, 1.5), (0.6, 2.5), (1.1, 3), (DUR, 3)],
    "hy": [(0, 0), (0.1, 1.5), (0.22, 1.2), (0.3, 3), (KNEE, 9.6), (0.45, 8.5), (0.52, 9.4), (0.75, 9.4), (1.1, 9.8), (DUR, 9.8)],
    "torso": [(0, 0), (0.1, -12), (0.2, -9), (KNEE, 16), (0.47, 21), (0.58, 16), (0.75, 18), (1.1, 25), (DUR, 25)],
    "head": [(0, 0), (0.08, -14), (0.2, -8), (KNEE, 4), (0.47, 14), (0.58, 4), (0.75, 6), (1.05, 22), (DUR, 22)],
    "handx": [(0, 17.5), (0.1, 12), (0.22, 14), (0.34, 28), (0.46, 37), (DUR, 37.5)],       # on the screen, not on the body
    "handy": [(0, 39), (0.1, 33.5), (0.22, 27.5), (0.34, 21), (0.46, 27.2), (0.75, 27.2), (1.1, 27.8), (DUR, 27.8)],
    "ang": [(0, 25.9), (0.1, 48), (0.22, 62), (0.34, 80), (0.46, 84), (DUR, 82)],
    "tabard": [(0, 0), (0.12, 12), (0.3, 6), (KNEE, -14), (0.5, 8), (0.62, 0), (DUR, -4)],
    "arm_l": [(0, 0), (0.1, -26), (0.22, -18), (KNEE, 14), (0.55, 6), (0.8, 2), (1.1, -4), (DUR, -4)],
    "fore_l": [(0, 0), (0.1, -14), (0.22, -8), (KNEE, 10), (0.55, 6), (0.8, 4), (DUR, 4)],
    "shield": [(0, 0), (0.1, -8), (0.3, -4), (KNEE, 6), (0.55, 2), (0.8, 14), (1.0, 22), (1.08, 19), (DUR, 20)],
    "shy": [(0, 0), (KNEE, -3), (0.55, -3), (0.8, -1.5), (1.0, 0), (DUR, 0)],
    "footr": [(0, 20.5), (0.03, 20.5), (0.16, 12), (DUR, 12)],
}


def body(t: float) -> float:
    return 0.0


def pose(t: float) -> dict:
    r, G = A.RIG[0], A.G
    c = {k: B._ease(v, t) for k, v in CH.items()}
    out = {"hips": (c["hx"] * G, c["hy"] * G, 0.0), "torso": (0.0, 0.0, c["torso"]), "head": (0.0, 0.0, c["head"]), "tabard_lower": (0.0, 0.0, c["tabard"]),
           "upper_arm_l": (0.0, 0.0, c["arm_l"]), "forearm_l": (0.0, 0.0, c["fore_l"]), "shield": (0.0, c["shy"] * G, c["shield"])}
    u = max(0.0, min(1.0, (t - 0.25) / (KNEE - 0.25)))
    u *= u
    for s, fx, h in (("l", 38.5, 0.0), ("r", c["footr"], 2.5 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.03) / 0.13))))):
        a = B._ik(r, out, ("thigh_" + s, "shin_" + s, "foot_" + s), (B.A_X(fx), B.A_Y(56.0 - h)), "front")
        out["foot_" + s] = (0.0, 0.0, A._wrap(-a + 2.0 * h))
        if s == "r" and u > 0:           # the back leg gives way: the knee down, the shin along the stones, the toes bent under
            for n, v in (("thigh_r", 6.0), ("shin_r", 76.0), ("foot_r", -28.0)):
                q = out[n][2]
                out[n] = (0.0, 0.0, q + A._wrap(v - q) * u)
        out["tasset_" + s] = (0.0, 0.0, 0.35 * out["thigh_" + s][2])
    a = B._ik(r, out, ("upper_arm_r", "forearm_r", "blade"), (B.A_X(c["handx"]), B.A_Y(c["handy"])), "down")
    out["blade"] = (0.0, 0.0, A._wrap(c["ang"] - 25.92 - a))
    return out


def build() -> dict:
    n = int(round(DUR * 60))
    A.LAST_TURN[0] = 0.0
    keys = [(i * DUR / n, {q: tuple(round(v, 3) for v in x) for q, x in pose(i * DUR / n).items()}) for i in range(n + 1)]
    return A._clip(keys, {}, {}, DUR)
