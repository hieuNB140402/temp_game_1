"""The dodge (review round 3): a man in full plate cannot skip away, he throws his weight back. He dips, the back foot springs, he drops low behind the
shield that swings across him, boots and sword point plough the stones until he stands; a beat of stillness, eyes over the rim; then he steps back in.
UnitActor.play_parry_dodge throws the body BACK art px in 0.11 s, holds it 0.2 s and brings it home in 0.2 s. Clip "parry_dodge"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

BACK, DUR, SWAP = 15.7, 0.51, (0.045, 0.40)
K = {
    "hx": [(0, 0), (0.03, 2.0), (0.10, -3.5), (0.16, -4.0), (0.22, -1.5), (0.31, -1.0), (0.42, 1.0), (DUR, 0)],
    "hy": [(0, 0), (0.03, 1.5), (0.09, 4.0), (0.15, 8.2), (0.21, 7.0), (0.31, 6.6), (0.40, 3.0), (DUR, 0)],
    "torso": [(0, 0), (0.03, 5), (0.09, -6), (0.16, 9), (0.22, 13), (0.31, 11), (0.42, 4), (DUR, 0)],
    "head": [(0, 0), (0.04, 3), (0.10, 5), (0.17, -9), (0.31, -8), (0.42, -2), (DUR, 0)],
    "turn": [(0, 0), (0.09, 0.5), (0.18, -0.3), (0.31, -0.2), (DUR, 0)],
    "sx": [(0, 45.5), (0.045, 44), (0.10, 41), (0.18, 43), (0.31, 43.5), (0.40, 45.5), (DUR, 45.5)],
    "sy": [(0, 34.5), (0.045, 31), (0.10, 25), (0.18, 27), (0.31, 27.5), (0.40, 33), (DUR, 34.5)],
    "srot": [(0, 0), (0.045, 6), (0.10, 13), (0.18, -5), (0.31, -3), (0.40, 0), (DUR, 0)],
    "wide": [(0, 0.55), (0.045, 0.6), (0.09, 1), (0.31, 1), (0.40, 0.7), (DUR, 0.7)],
    "handx": [(0, 17.5), (0.03, 18), (0.10, 13), (0.17, 12), (0.31, 12.5), (0.44, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.03, 39), (0.10, 37), (0.17, 40), (0.31, 40), (0.44, 39), (DUR, 39)],
    "ang": [(0, 25.9), (0.05, 40), (0.30, 40), (0.42, 27), (DUR, 25.9)],
}


def body(t: float) -> float:
    if t < 0.11:
        return -BACK * (1 - 2 ** (-10 * t / 0.11)) if t > 0 else 0.0
    if t < 0.31:
        return -BACK
    u = min(1.0, (t - 0.31) / 0.2)
    return -BACK * (1 - (2 * u * u if u < 0.5 else 1 - (2 - 2 * u) ** 2 / 2))


def foot(side: str, t: float) -> tuple:
    """(x in the body's frame, height, turn) of an ankle: planted in the world, except in a step (up) or the drag (down on the stones)."""
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    if side == "r":
        x = 20.5 - 26.0 * s(0.0, 0.09) + 26.0 * s(0.39, 0.5); up = hop(0.0, 0.09, 4.0) + hop(0.39, 0.5, 3.5)
        return x - body(t), up, 2.0 * up
    d = max(0.0, min(1.0, t / 0.2)); x = 38.5 - 11.0 * (1 - (1 - d) ** 2.5) + 11.0 * s(0.31, 0.42); up = hop(0.31, 0.42, 3.5)
    return x - body(t), up, 2.0 * up - 13.0 * max(0.0, 1 - t / 0.2)


def pose(t):
    c = {k: V.ease(v, t) for k, v in K.items()}; shudder = V.whip(t, 1.0, 0.11, 0.05, 16)     # plates settle when he stops
    c["torso"] += 1.4 * shudder; c["srot"] += 2.5 * shudder; c["tabard"] = V.whip(t, 26, 0.0, 0.42, 4.5) * max(0.0, 1 - (t / DUR) ** 4)
    c["sh_r"] = (c["turn"] * 2.0, 0.0)
    out = V.body(c, {s: foot(s, t) for s in "lr"}, (c["handx"] + c["hx"], c["handy"] + c["hy"] * 0.8), c["ang"]); S.shield(c, out)
    return out, 1.0


def build() -> dict:
    a, z = SWAP
    return R.baked(pose, DUR, S.faces(K["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}, blend=0.0)
