"""Shared by the clips of review round 3 (2026-12-23): body() poses him from channels with the feet where they are put; whip() is what hangs loose."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R

REACH = 40.0                                     # hand to point (art px)
HOME = {"l": 38.5, "r": 20.5}                    # the ankles at rest (art px)


def ease(keys, t): return B._ease(keys, t)


def out_ease(keys, t):
    """Keys joined by fast starts and soft stops: for blows and recoils."""
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            u = max(0.0, (t - a) / (b - a)); return va + (vb - va) * (1 - (1 - u) ** 2.4)
    return keys[-1][1]


def whip(t, amp, lag=0.0, beat=0.36, die=5.0):
    s = t - lag
    return 0.0 if s <= 0 else amp * math.exp(-die * s) * math.sin(2 * math.pi * s / beat)


def legs(out, feet):
    """feet: {side: (x of the ankle in the body's frame, height, turn)}"""
    r, G = A.RIG[0], A.G
    for s, (x, up, turn) in feet.items():
        a = B._ik(r, out, ("thigh_" + s, "shin_" + s, "foot_" + s), (B.A_X(x), B.A_Y(56.0 - up)), "front")
        out["foot_" + s] = (0.0, 0.0, A._wrap(-a + turn)); out["tasset_" + s] = (0.0, 0.0, 0.35 * out["thigh_" + s][2])


def body(c, feet, hand=None, ang=25.92, sink=0.0):
    """c: hx hy torso head tabard, rise (the plate), sh_r / sh_l (dx, dy of a shoulder), arm_l fore_l; arm_r fore_r, or hand (x, y) for the sword arm to reach."""
    G = A.G; g = c.get
    out = {"hips": (g("hx", 0) * G, g("hy", 0) * G, 0.0), "torso": (0.0, -g("rise", 0) * G, g("torso", 0)), "head": (0.0, 0.0, g("head", 0)), "tabard_lower": (0.0, 0.0, g("tabard", 0))}
    for s in "lr":
        dx, dy = g("sh_" + s, (0, 0))
        out["pauldron_" + s] = (dx * G, dy * G, 0.0); out["upper_arm_" + s] = (dx * G, dy * G, g("arm_" + s, 0)); out["forearm_" + s] = (0.0, 0.0, g("fore_" + s, 0))
    legs(out, feet)
    if hand is not None: B._ik(A.RIG[0], out, ("upper_arm_r", "forearm_r", "blade"), (B.A_X(hand[0]), B.A_Y(hand[1])), "down")
    y, a = A.RIG[0].world(out, "blade")[1], A.RIG[0].world(out, "forearm_r")[2]
    room = (A.FLOOR - 3.0 - y) / (REACH * G)                                                          # the point never goes into the stones
    if sink is not None and room < 1.0:
        lim = math.degrees(math.asin(max(-1.0, min(1.0, room + sink / REACH)))); q = A._wrap(ang)
        if lim < q < 180.0 - lim: ang = lim if q < 90.0 else 180.0 - lim
    out["blade"] = (0.0, 0.0, A._wrap(ang - 25.92 - a))
    return out


TIPS = {}                                        # clip -> [[t, x, y], ...]: the way of the sword's point in the world (art px); build_aldric.py writes art/fx/tips.json for cuts3.py


def trace(clip, pose, way, t0, t1, name=None, part="blade", off=None):
    """off: a point of the part, art px from its joint; None = the sword's point"""
    rows = []
    for i in range(161):
        t = t0 + (t1 - t0) * i / 160; p, ln = pose(t); x, y, a = A.RIG[0].world(p, part); q = math.radians(a + 25.92)
        if off: q = math.radians(a) + math.atan2(off[1], off[0]); ln = math.hypot(*off) / REACH
        rows.append([round(t, 4), round(x / A.G - 40 + way(t) + REACH * ln * math.cos(q), 2), round(y / A.G - 40 + REACH * ln * math.sin(q), 2)])
    TIPS[name or clip] = rows
