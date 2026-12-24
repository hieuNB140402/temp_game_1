"""The parry (review round 3): the shield is a weapon. UnitActor.play_parry_dodge steps him STEP art px into the blow in 0.085 s (when the weapons meet
ClashFx freezes the picture there), holds 0.2 s and brings him home in 0.2 s. The front boot stamps down and the shield is slammed out flat to meet the
blow, the sword kept low in front of him, as he stands (the owner: never swung back); the blow drives him down behind it and the iron rings; then the whole of him heaves the shield up and out and the
weapon is flung off it. Clip "parry". The place of the clash is rig.json fx_points "contact", on the shield's outer edge."""
import math

import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

STEP, DUR, HIT, SWAP = 26.0 / 4.963, 0.54, 0.085, (0.02, 0.43)
K = {
    "hx": [(0, 0), (0.025, -2.0), (0.085, 3.0), (0.13, -1.5), (0.21, -1.8), (0.265, 4.5), (0.33, 4.0), (0.44, 0.6), (DUR, 0)],
    "hy": [(0, 0), (0.025, 1.0), (0.085, 3.2), (0.13, 5.6), (0.21, 5.2), (0.265, 2.6), (0.33, 2.8), (0.44, 1.0), (DUR, 0)],
    "torso": [(0, 0), (0.025, -6), (0.085, 9), (0.13, -3), (0.21, -4), (0.265, 13), (0.33, 11), (0.44, 2), (DUR, 0)],
    "head": [(0, 0), (0.025, 3), (0.085, -7), (0.13, -3), (0.21, 0), (0.265, -9), (0.33, -7), (0.44, 0), (DUR, 0)],
    "turn": [(0, 0), (0.025, 0.6), (0.085, -1.0), (0.13, -0.2), (0.21, 0.0), (0.265, -1.3), (0.33, -1.1), (0.44, 0), (DUR, 0)],
    "sx": [(0, 45.5), (0.025, 41), (0.085, 54), (0.13, 47), (0.21, 46), (0.265, 58), (0.33, 56), (0.43, 46), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.025, 31), (0.085, 25.5), (0.13, 26), (0.21, 26), (0.265, 20), (0.33, 21), (0.43, 33), (DUR, 34.5)],
    "srot": [(0, 0), (0.025, 4), (0.085, -5), (0.13, 7), (0.21, 6), (0.265, -17), (0.33, -14), (0.43, 0), (DUR, 0)],
    "wide": [(0, 0.6), (0.02, 0.7), (0.07, 1), (0.33, 1), (0.43, 0.7), (DUR, 0.7)],
    "handx": [(0, 17.5), (0.03, 17), (0.085, 15), (0.13, 14.5), (0.21, 14.5), (0.265, 16), (0.33, 16), (0.45, 17.5), (DUR, 17.5)],
    "handy": [(0, 39), (0.03, 39), (0.085, 38.5), (0.13, 39), (0.21, 39), (0.265, 38), (0.33, 38), (0.45, 39), (DUR, 39)],
    "ang": [(0, 25.9), (0.03, 28), (0.085, 24), (0.13, 29), (0.21, 28), (0.265, 20), (0.33, 21), (0.46, 26), (DUR, 25.9)],
}


def press(t):
    if t < 0.085: return STEP * (1 - 2 ** (-10 * t / 0.085)) if t > 0 else 0.0
    if t < 0.285: return STEP
    u = min(1.0, (t - 0.285) / 0.20)
    return STEP * (1 - (2 * u * u if u < 0.5 else 1 - 2 * (1 - u) ** 2))


def foot(side, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    if side == "l": x = 38.5 + (STEP + 5.0) * (s(0.0, 0.08) - s(0.36, 0.48)); up = hop(0.0, 0.08, 4.0) + hop(0.36, 0.48, 3.0)
    else: x, up = 20.5 - 2.0 * (s(0.085, 0.13) - s(0.40, 0.50)), hop(0.40, 0.50, 1.2)            # shoved back a little under the blow
    return x - press(t), up, 2.4 * up


def pose(t):
    c = {k: V.out_ease(v, t) if t < 0.36 else V.ease(v, t) for k, v in K.items()}
    ring = V.whip(t, 1.0, HIT, 0.045, 14)
    c["sx"] += 1.0 * ring; c["srot"] += 3.5 * ring; c["torso"] += 1.2 * ring; c["ang"] += 2.5 * ring
    c["tabard"] = (V.whip(t, -9, 0.0, 0.4, 5) + V.whip(t, 20, HIT, 0.36, 5)) * max(0.0, 1 - (t / DUR) ** 5); c["sh_r"] = (c["turn"] * -1.6, 0.0)
    out = V.body(c, {s: foot(s, t) for s in "lr"}, (c["handx"] + c["hx"], c["handy"] + c["hy"] * 0.8), c["ang"]); S.shield(c, out)
    return out, 1.0


def build() -> dict:
    a, z = SWAP
    return R.baked(pose, DUR, S.faces(K["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}, blend=0.0)
