"""Clips in which the game carries Vaelor to the hero while he walks ("march" in data/enemies.json). Times are on the blow's clock (0 = it lands);
feet are given on the ground he left, so a planted sole never slides. See vaelor_solve.py for the specs."""
import math

import vaelor_solve as vs

DISPLAY = 0.8271
HOME, HERO = 820.8, 259.2      # where the two stand (px at 1080 wide)


def way_of(march: list, reach: float = 240.0):
    """How far (rig px) the game has carried him at t."""
    far = (HOME - HERO - reach) / DISPLAY

    def way(t: float) -> float:
        for (a, u), (b, v) in zip(march, march[1:]):
            if t <= b: return far * (u + (v - u) * max(0.0, min(1.0, (t - a) / (b - a))))
        return far
    way.far = far
    return way


def still(_t: float) -> float: return 0.0


def _foot(steps: list, t: float, way, lift: float) -> tuple:
    """steps [(from, to, x, y)]: the ankle stands x px from its rest place (negative = towards the hero), from..to; it swings in an arc between stands."""
    for i, (a, b, x, y) in enumerate(steps):
        if t <= b or i == len(steps) - 1:
            if t >= a or i == 0: return x + way(t), y, 0.0
            _, b0, x0, y0 = steps[i - 1]
            u = (t - b0) / (a - b0)
            su = u * u * (3 - 2 * u)
            h = lift * min(1.0, abs(x - x0) / 90.0)
            return x0 + (x - x0) * su + way(t), y0 + (y - y0) * su - h * math.sin(math.pi * u), -16.0 * math.sin(2 * math.pi * u) * min(1.0, h / lift)
    return 0.0, 0.0, 0.0


def walk_clip(rig, name: str, keys: list, lead: list, far: list, way, fx: dict, lift: float = 34.0, tweak=None, hit: bool = True, swap: list = (), **extra) -> dict:
    """lead / far: the stands of the hero-side and the far foot. fx: {param: [[t, v, ease]]} on the blow's clock."""
    t0 = keys[0][0]

    def feet(t: float, s: dict) -> dict:
        s["lf"], s["rf"] = _foot(lead, t + t0, way, lift), _foot(far, t + t0, way, lift)
        if tweak: s = tweak(t + t0, s) or s
        return s
    ks = [(round(k[0] - t0, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys]
    f = {p: [[round(max(0.0, a - t0), 4), v, e] for a, v, e in tr] for p, tr in fx.items()}
    return vs.clip(rig, name, ks, f, hit=round(-t0, 4) if hit else None, tweak=feet, swap=[(a - t0, b - t0, p, [(t - t0, g) for t, g in tu]) for a, b, p, tu in swap], **extra)


def on(t0: float, t1: float, *spans) -> list:
    """An fx param that is 1 in each (from, to), on the blow's clock."""
    return [[a + t0, v, e] for a, v, e in vs.pulse(t1 - t0, *[(a - t0, b - t0) for a, b in spans])]
