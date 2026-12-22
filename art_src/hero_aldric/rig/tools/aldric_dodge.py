"""The dodge with real feet (the owner's call, 2026-12-22): the kit's arms and shield (its "dodge"), the legs planted. UnitActor.play_parry_dodge
throws the body BACK art px in 0.11 s, holds it 0.2 s and brings it home in 0.2 s; here the back foot springs and lands behind him, the front
heel drags after it over the stones, he sinks behind the shield, then steps back in. Clip "parry_dodge"."""
import math

import aldric_anims as A
import aldric_basic as B

BACK, DUR = 15.7, 0.51
CH = {
    "hy": [(0, 0), (0.04, -1.0), (0.1, 3.8), (0.17, 4.4), (0.3, 3.6), (0.4, 1.6), (DUR, 0)],
    "hx": [(0, 0), (0.05, 1.5), (0.12, -1.5), (0.3, -0.5), (DUR, 0)],
    "lean": [(0, 0), (0.04, 7), (0.12, 4), (0.3, 5), (0.42, 2), (DUR, 0)],
}


def body(t: float) -> float:
    if t < 0.11:
        return -BACK * (1 - 2 ** (-10 * t / 0.11)) if t > 0 else 0.0
    if t < 0.31:
        return -BACK
    u = min(1.0, (t - 0.31) / 0.2)
    return -BACK * (1 - (2 * u * u if u < 0.5 else 1 - (2 - 2 * u) ** 2 / 2))


def foot(side: str, t: float) -> tuple:
    """(x in the body's frame, height) of an ankle: planted in the world, except in a step (up) or the drag (down on the stones)."""
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
    if side == "r":
        x = 20.5 - 21.0 * s(0.0, 0.09) + 21.0 * s(0.39, 0.5)
        up = 4.5 * math.sin(math.pi * min(1.0, t / 0.09)) + 4.0 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.39) / 0.11)))
    else:
        d = max(0.0, min(1.0, t / 0.19))
        x = 38.5 - 14.0 * (1 - (1 - d) ** 2.5) + 14.0 * s(0.31, 0.42)
        up = 4.0 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.31) / 0.11)))
    return x - body(t), up


def build() -> dict:
    r, G = A.RIG[0], A.G
    _, faces, zt, _ = A.remap("dodge", [(0.0, 1.2495, 0.0, DUR)])
    keys, n = [], int(round(DUR * 120))
    A.LAST_TURN[0] = 0.0
    for i in range(n + 1):
        t = i * DUR / n
        p = A._pose("dodge", min(1.2495, t / DUR * 1.2495))
        p[""] = (0.0, 0.0, 0.0)
        c = {k: B._ease(v, t) for k, v in CH.items()}
        p["hips"] = (c["hx"] * G, c["hy"] * G, 0.0)
        tr = p.get("torso", (0, 0, 0))
        p["torso"] = (tr[0], tr[1], tr[2] + c["lean"])
        for s in ("l", "r"):
            fx, up = foot(s, t)
            a = B._ik(r, p, ("thigh_" + s, "shin_" + s, "foot_" + s), (B.A_X(fx), B.A_Y(56.0 - up)), "front")
            heel = -12.0 * max(0.0, 1 - t / 0.19) if s == "l" and t < 0.19 else 0.0   # the front heel drags, toes up
            p["foot_" + s] = (0.0, 0.0, A._wrap(-a + heel + 2.0 * up))
            p["tasset_" + s] = (0.0, 0.0, 0.35 * p["thigh_" + s][2])
        keys.append((t, {q: tuple(round(v, 3) for v in w) for q, w in A._keep_blade(p).items()}))
    return A._clip(keys, faces, zt, DUR, blend=0.0)   # no blend in: the shield face would shrink and swell through it
