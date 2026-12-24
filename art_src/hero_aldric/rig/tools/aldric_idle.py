"""Aldric at rest (review round 3): a heavy breath under the plate. The hips sink and the knees give as he breathes out; the chest, the shoulders, the helmet, the
sword's point and the shield follow one after the other. The feet never move. Clip "idle", a loop of DUR; the tabard's sway is aldric_dress.py's."""
import math

import aldric_rend as R

DUR = 2.4


def breath(t: float, late: float) -> float:
    """0 (out) .. 1 (in), `late` of a loop behind the hips: in quickly, held, out slowly; even and smooth over the loop's joint."""
    a = math.tau * ((t / DUR - late) % 1.0)
    return 0.5 - 0.5 * math.cos(a - 0.35 * math.sin(a))


def pose(t: float) -> tuple:
    hips, chest, arms, head, tip = (breath(t, k) for k in (0.0, 0.05, 0.11, 0.14, 0.2))
    side = math.sin(math.tau * t / DUR)
    c = {"hx": 0.35 * side, "hy": 0.7 * (1 - hips), "torso": 1.4 - 2.4 * chest, "head": -1.2 + 2.2 * head, "turn": 0.0, "tabard": 1.2 * side,
         "arm_l": 1.6 - 3.0 * arms, "fore_l": -1.4 + 2.8 * tip}
    out = R.figure(c, 0.0, 17.5, 39.0, 25.92)
    up, low = 1.4 - 2.6 * arms, -1.2 + 2.6 * tip                                                    # the sword arm hangs as in his picture, no reaching
    out["upper_arm_r"], out["forearm_r"] = (0.0, 0.0, up), (0.0, 0.0, low)
    out["blade"] = (0.0, 0.0, 2.4 * (0.5 - tip) - up - low - c["torso"])
    x, y, a = out["torso"]; out["torso"] = (x, y - 2.6 * chest, a)                                  # the plate rises on the belt
    for p, k in (("pauldron_r", 3.6), ("pauldron_l", 2.6)): x, y, a = out[p]; out[p] = (x, y - k * arms, a - (2.0 if p[-1] == "r" else -2.0) * arms)
    return out, 1.0


def build() -> dict:
    return R.baked(pose, DUR, loop=True)
