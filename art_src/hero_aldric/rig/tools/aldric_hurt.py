"""Hit (review round 3): he takes it standing. The plate throws the blow off in sparks: both feet stay where they are, the knees give a little, the chest is
knocked back a hand's breadth and at once leans into it, helmet down, the shield jolts, sword and armour shudder. Clip "hurt"."""
import aldric_rend as R
import aldric_v3 as V

DUR = 0.46
K = {
    "hx": [(0, 0), (0.04, -1.3), (0.10, -1.0), (0.17, 0.9), (0.28, 0.6), (DUR, 0)],
    "hy": [(0, 0), (0.05, 1.5), (0.11, 2.1), (0.22, 1.7), (0.34, 0.4), (DUR, 0)],
    "torso": [(0, 0), (0.04, -5.5), (0.08, -4.5), (0.16, 6.5), (0.25, 5.5), (0.36, 1), (DUR, 0)],
    "head": [(0, 0), (0.03, 3), (0.07, -8), (0.14, 6), (0.24, 4), (0.36, 0), (DUR, 0)],
    "arm_l": [(0, 0), (0.05, -9), (0.10, -7), (0.18, 7), (0.27, 5), (DUR, 0)],
    "fore_l": [(0, 0), (0.06, -7), (0.18, 5), (DUR, 0)],
    "arm_r": [(0, 0), (0.05, 7), (0.10, 8), (0.18, -3), (0.28, -2), (DUR, 0)],
    "fore_r": [(0, 0), (0.06, -9), (0.12, -10), (0.20, 0), (DUR, 0)],
    "ang": [(0, 25.9), (0.05, 31), (0.12, 33), (0.20, 22), (0.30, 23), (DUR, 25.9)],
}


def pose(t):
    c = {k: V.out_ease(v, t) for k, v in K.items() if k != "ang"}
    end = max(0.0, 1 - (t / DUR) ** 5); shudder = V.whip(t, 1.0, 0.03, 0.05, 13) * end               # iron rings through the whole of him
    c["torso"] += 1.6 * shudder; c["hx"] += 0.45 * shudder; c["tabard"] = V.whip(t, 15, 0.0, 0.32, 6) * end
    k = max(0.0, 1 - t / 0.13); c["sh_r"] = (-0.7 * k, -0.9 * k); c["sh_l"] = (0.6 * k - 0.4 * shudder, -0.7 * k)
    ang = V.ease(K["ang"], t) + 5.0 * V.whip(t, 1.0, 0.05, 0.055, 12) * end
    return V.body(c, {"l": (V.HOME["l"], 0.0, 0.0), "r": (V.HOME["r"], 0.0, 0.0)}, None, ang), 1.0


def build(): return R.baked(pose, DUR, blend=0.02)
