"""Clips in which the game carries Veyrath to the hero ("march" in data/enemies.json) while he glides over the stones on one beat of his wings. Times are on
the blow's clock (0 = it lands). A foot stands where a stand says (on the ground he left, so a planted sole never slides); between two stands far apart it hangs
under the body where the spec's lf / rf put it, FROM THE PELVIS; between two close ones it takes a step."""
import math

import veyrath_solve as vs

DISPLAY = 0.8271 * 1.16       # UnitActor draws a boss 1.16 times larger
HOME, HERO = 820.8, 259.2      # where the two stand (px at 1080 wide)
OFF, DOWN = 0.13, 0.11         # leaving the ground, reaching for it
SCYTHE = ("arm_back_upper", "arm_back_forearm", "scythe", "scythe_fx", "hand_back")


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


def _s(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _mix(a: tuple, b: tuple, u: float) -> tuple: return tuple(x + (y - x) * u for x, y in zip(a, b))


def _foot(stands: list, t: float, way, air: tuple, pel: tuple, lift: float) -> tuple:
    for i, (a, b, x, y) in enumerate(stands):
        if t > b and i < len(stands) - 1: continue
        if t >= a or i == 0: return x + way(t), y, 0.0
        _, b0, x0, y0 = stands[i - 1]
        if a - b0 < 0.3 and abs(x - x0) < 160:
            u = (t - b0) / (a - b0)
            h = lift * min(1.0, abs(x - x0) / 60.0)
            return x0 + (x - x0) * _s(u) + way(t), y0 + (y - y0) * _s(u) - h * math.sin(math.pi * u), -14.0 * math.sin(2 * math.pi * u)
        hang = (pel[0] + air[0], pel[1] + air[1], air[2])
        p = _mix((x0 + way(min(t, b0 + 0.03)), y0, 0.0), hang, _s((t - b0) / OFF))
        return _mix(p, (x + way(t), y, 0.0), _s((t - a + DOWN) / DOWN))
    return 0.0, 0.0, 0.0


def fly_clip(rig, name: str, keys: list, lead: list, far: list, way, fx: dict, lift: float = 30.0, tweak=None, hit: bool = True, under: tuple = None, **extra) -> dict:
    """lead / far: the stands [(from, to, x, y)] of the hero-side and the near foot. under (from, to): the scythe and its arm are drawn beneath his body."""
    t0 = keys[0][0]

    def feet(t: float, s: dict) -> dict:
        s["lf"], s["rf"] = _foot(lead, t + t0, way, s["lf"], s["pel"], lift), _foot(far, t + t0, way, s["rf"], s["pel"], lift)
        if tweak: s = tweak(t + t0, s) or s
        return s
    if under: extra["zt"] = dict(extra.get("zt", {}), **{p: [[round(under[0] - t0, 3), round(under[1] - t0, 3), 5]] for p in SCYTHE})
    if "swap" in extra: extra["swap"] = [(a - t0, b - t0, p, [(t - t0, v) for t, v in q]) for a, b, p, q in extra["swap"]]
    if "whip" in extra: extra["whip"] = (extra["whip"][0] - t0, extra["whip"][1] - t0)
    ks = [(round(k[0] - t0, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys]
    f = {p: [[round(max(0.0, a - t0), 4), v, e] for a, v, e in tr] for p, tr in fx.items()}
    return vs.clip(rig, name, ks, f, hit=round(-t0, 4) if hit else None, tweak=feet, **extra)
