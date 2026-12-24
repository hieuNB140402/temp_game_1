"""Clips in which the game carries the Eclipsed Knight to the hero while he runs ("march" in data/enemies.json). Times are on the blow's clock (0 = it lands);
feet are given on the ground he left, so a planted sole never slides. See knight_pose.py for the specs."""
import math

import knight_pose as kp

DISPLAY, HOME, HERO = 0.745, 820.8, 259.2   # the last two: where the two stand (px at 1080 wide)


def way_of(march: list, reach: float = 240.0, start: float = None):
    """How far (rig px) the game has carried him at t; `start`: the distance he sets out from (default: home)."""
    base = 0.0 if start is None else (HOME - HERO - start) / DISPLAY; far = (HOME - HERO - reach) / DISPLAY - base

    def way(t: float) -> float:
        for (a, u), (b, v) in zip(march, march[1:]):
            if t <= b: return far * (u + (v - u) * max(0.0, min(1.0, (t - a) / (b - a))))
        return far
    way.far = far
    return way


def still(_t: float) -> float: return 0.0


def _foot(steps: list, t: float, way, lift: float) -> tuple:
    """steps [(from, to, x, y)]: the ankle stands x px from its rest place (negative = towards the hero), from..to. Between stands it goes as a foot does in a run: up off the ball, the heel
    thrown behind, the knee through, then toes up onto the heel."""
    for i, (a, b, x, y) in enumerate(steps):
        if t <= b or i == len(steps) - 1:
            if t >= a or i == 0: return x + way(t), y, 14.0 * max(0.0, 1 - (t - a) / 0.05) if i and abs(x - steps[i - 1][2]) > 60 and t >= a else 0.0
            _, b0, x0, y0 = steps[i - 1]; u = (t - b0) / (a - b0); su = u * u * (3 - 2 * u); far = min(1.0, abs(x - x0) / 150.0); h = lift * far
            turn = far * (-62.0 * math.sin(math.pi * min(1.0, u / 0.62)) + 14.0 * max(0.0, (u - 0.62) / 0.38))
            return x0 + (x - x0) * su + way(t), y0 + (y - y0) * su - h * math.sin(math.pi * u ** 0.8), turn
    return 0.0, 0.0, 0.0


def walk_clip(rig, name: str, keys: list, lead: list, far: list, way, fx: dict, lift: float = 34.0, tweak=None, **extra) -> dict:
    """lead / far: the stands of the hero-side and the far foot. fx: {param: [[t, v, ease]]} on the blow's clock."""
    t0 = keys[0][0]

    def feet(t: float, s: dict) -> dict:
        s["lf"], s["rf"] = _foot(lead, t + t0, way, lift), _foot(far, t + t0, way, lift); return tweak(t + t0, s) or s if tweak else s
    return kp.clip(rig, name, [(round(k[0] - t0, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {p: [[round(max(0.0, a - t0), 4), v, e] for a, v, e in tr] for p, tr in fx.items()}, hit=round(-t0, 4), tweak=feet, **extra)


def on(t0: float, t1: float, *spans) -> list:
    """An fx param that is 1 in each (from, to), on the blow's clock."""
    return [[a + t0, v, e] for a, v, e in kp.pulse(t1 - t0, *[(a - t0, b - t0) for a, b in spans])]
