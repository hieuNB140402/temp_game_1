"""The Lantern Warlock comes in (PLAN Task: his entrance): out of the mist with the dead behind him. Three short steps from the depth of the field, the lantern swinging; he
plants himself, lifts the lantern and its fire leaps up. What goes with it (the mist, the line of the dead) is ../../fx/procession.py.
PATH is his way in screen px from his place (rig.json "enter"), WALK the same in art px."""
import math

import warlock_pose as wp

DUR = 1.3
STOP = 0.70                       # he stands
FAR = (36.0, -7.0)                # art px: where he comes from (right, deeper)
PX = 4.963
FLARE = 0.86                      # the fire leaps


def way(t: float) -> float:
    """1 far away, 0 in his place: an even walk that settles."""
    u = min(1.0, t / STOP)
    return 1.0 - (u * 1.18 - 0.18 * u ** 6 if u < 1 else 1.0)


def path() -> list:
    ts = [i * STOP / 14 for i in range(15)]
    return [[round(t, 3), round(FAR[0] * PX * way(t), 1), round(FAR[1] * PX * way(t), 1)] for t in ts]


def _foot(t: float, steps: list) -> tuple:
    """Where a foot stands in the field (art px from its own place): steps (from, to, start, end); between them it does not move."""
    x = steps[0][0]
    for a, b, t0, t1 in steps:
        if t >= t1: x = b; continue
        if t > t0:
            u = (t - t0) / (t1 - t0); s = u * u * (3 - 2 * u)
            return a + (b - a) * s, -3.4 * math.sin(math.pi * u)
    return x, 0.0


FRONT = [(32.0, 14.0, 0.08, 0.27), (14.0, 0.0, 0.46, 0.64)]
BACK = [(25.0, 0.0, 0.27, 0.46)]


def enter(r) -> dict:
    keys = []
    lift = {"hip": (0.3, -0.8, 1), "tor": 4, "head": 3, "lu": 24, "lf": 15, "lh": -8, "fu": -12, "fl": -10, "sf": -3, "sb": -6}
    pose = [(0.0, {"tor": -7, "head": -5, "lu": 4, "lf": 3, "fu": 7, "sb": -6, "sf": 3}, "s"), (0.60, {"tor": -7, "head": -5, "lu": 2, "lf": 2, "fu": 5, "sb": -6, "sf": 3}, "s"),
            (0.74, {"hip": (-0.3, 1.0, -1), "tor": -7, "head": -8, "lu": -7, "lf": -3, "fu": 7, "sf": 3, "sb": 2}, "s"), (FLARE + 0.03, lift, "o"), (1.02, dict(lift, lu=25), "l"), (DUR, {}, "s")]
    for i in range(int(DUR * 60) + 1):
        t = i / 60; s = wp.sample(pose, t); b = FAR[0] * way(t)
        (fx, fy), (bx, by) = _foot(t, FRONT), _foot(t, BACK)
        bob = -1.0 * abs(math.sin(math.pi * (t - 0.08) / 0.19)) + 0.6 if 0.08 < t < 0.65 else 0.0
        s["hip"] = (s["hip"][0], s["hip"][1] + bob, s["hip"][2])
        s["ff"], s["fb"] = (fx - b, fy, -8.0 * min(0.0, fy) / -3.4 if fy < -0.2 else 0.0), (bx - b, by, 0.0)
        keys.append((t, s, "l"))
    c = wp.clip(r, keys, DUR, False, {"fire": [[0.0, 1.0, "l"], [FLARE - 0.005, 1.0, "l"], [FLARE, 0.0, "l"], [1.2, 0.0, "l"], [1.205, 1.0, "l"], [DUR, 1.0, "l"]], "flare": wp.span(FLARE, 1.2, DUR),
                                      "dust": wp.pulse(0.66, DUR), "eyes": [[0.0, 0.3, "s"], [0.7, 0.2, "s"], [0.9, 1.0, "o"], [1.1, 0.7, "s"], [DUR, 0.15, "s"]]})
    lamp = []                                                                    # for the sheets: the flame in the field, art px from his place, every frame
    for t, p in wp.bake(r, keys, DUR):
        x, y, a = r.world(p, "lantern"); q = math.radians(a); X, Y = x - 78 * math.sin(q), y + 78 * math.cos(q)
        lamp.append([round((X - 440) / wp.G + FAR[0] * way(t), 2), round((Y - 660) / wp.G + FAR[1] * way(t), 2)])
    r.lamp_way = lamp
    return c
