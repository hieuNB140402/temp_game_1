"""Footwork: a foot that is down stays where it is on the floor, however the body moves over it, until it is lifted for its next step. Steps are [(lift, land, x, high[, by]), ...]: seconds, px from the hero,
how high the foot is carried (art px), and the place its way is drawn towards (a knee drawn up, a stride thrown ahead). plan() turns them into the lf / rf / pel of a pose: the hips sink as far as the legs need."""
import math

SHOWN = 0.7031; G = 4
ANKLE = {"l": (53.0, 113.5), "r": (78.5, 113.5)}; HIP = {"l": (54.0, 75.0), "r": (69.0, 75.0)}; LEG = {"l": 38.5, "r": 39.6}; MID = 65.0; DOWN = {"l": -0.2, "r": 0.9}


def ease(u: float) -> float: return u * u * (3 - 2 * u)


def foot(steps: list, home: float, t: float) -> tuple:
    """(x on the screen, height, share of the step done or None when it stands)"""
    x = home
    for a, b, to, high, *by in steps:
        if t >= b: x = to; continue
        if t > a: u = (t - a) / (b - a); w = ease(u); return (1 - w) ** 2 * x + 2 * w * (1 - w) * by[0] + w * w * to if by else x + (to - x) * ease(u ** 0.9), high * math.sin(math.pi * u ** 0.8), u
        break
    return x, 0.0, None


def plan(steps: dict, homes: dict, body: float, t: float, pel: tuple, shown: float = SHOWN, knee: bool = False) -> dict:
    out = {}; sink = pel[1]
    for s in "lr":
        x, h, u = foot(steps[s], homes[s], t); ax = MID + (x - body) / shown / G; far = ax - (HIP[s][0] + pel[0]); rot = 0.0
        if knee and u is not None and abs(far) > 12: far = math.copysign(12 + (abs(far) - 12) * u ** 2.2, far); ax = far + HIP[s][0] + pel[0]      # carried under him with the knee bent, set down ahead: never kicked out
        if u is None:
            behind = max(0.0, far - 9.0) if s == "r" else 0.0; rot = min(34.0, behind * 2.6); lift = min(4.5, behind * 0.34)      # the heel of the leg left behind comes up
            need = (ANKLE[s][1] + DOWN[s] - lift - HIP[s][1]) - math.sqrt(max(1.0, LEG[s] ** 2 - min(abs(far), LEG[s] * 0.86) ** 2)); sink = max(sink, need); h = lift
        else: rot = (-16.0 if s == "l" else 26.0) * math.sin(math.pi * u) * (1.0 if s == "r" else min(1.0, 2 * u))
        out[s + "f"] = (ax - ANKLE[s][0], DOWN[s] - h, rot)
    out["pel"] = (pel[0], min(sink, 11.0), pel[2]); return out


BOSS = 1.16      # UnitActor draws every boss 1.16 times its "display"


def grown(steps: dict, was, now, late: float) -> dict:
    """Steps laid out for a man 1.16 times smaller, for his true size: each as far from his body as it was, times BOSS; was, now: where his body went, and goes."""
    far = lambda x, t: round(now(t) + (x - was(t)) * BOSS, 1); return {s: [(a, b, far(x, b + late), h, *[far(q, (a + b) / 2 + late) for q in by]) for a, b, x, h, *by in v] for s, v in steps.items()}


def slides(m, rig, solve, end: float) -> list:
    """How far every foot that is down moves on the screen: [(foot, from, to, px)]"""
    out = []
    for s in "lr":
        run = None
        for i in range(round((end - m.START[0]) * 60)):
            t = m.START[0] + i / 60; x, _, u = foot(m.FEET[s], m.STANDS[s], t)
            if u is not None: run = None; continue
            q = m.where(t + m.EARLY) + (rig.point(solve(rig, m.pose(t)), "foot_" + s)[0] - 500) * m.SHOWN
            if run is None or run[0] != x: run = [x, s, t, t, q, q]; out.append(run)
            run[3] = t; run[4] = min(run[4], q); run[5] = max(run[5], q)
    return [(r[1], round(r[2], 2), round(r[3], 2), round(r[5] - r[4], 1)) for r in out]
