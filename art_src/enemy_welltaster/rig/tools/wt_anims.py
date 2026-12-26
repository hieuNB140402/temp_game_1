"""The Welltaster's clips (wt_pose.py has the words of a spec)."""
import math

import wt_attacks
import wt_enter
import wt_pose as wp
from wt_pose import clip, span

TAU = 2 * math.pi
REST: dict = {"hip": (0, 0, 0)}


def wing(u: float, k: float = 1.0) -> tuple:
    """One wing beat, u = 0..1 (0 = the arm at its highest): the arm goes first, the skin follows it; quick down, slow up."""
    a = lambda lag: math.cos(TAU * ((u - lag) % 1.0) + 0.55 * math.sin(TAU * ((u - lag) % 1.0))); return (6.5 * k * a(0.0), 4.0 * k * a(0.15), 5.0 * k * a(0.24))


def idle(r) -> dict:
    """He hangs over the floor on slow wings (4.8 s, three beats); the legs do not stir. Each downstroke lifts him a little. In the last beat he looks into his hand and holds it out: drink."""
    d, keys = 4.8, []
    for i in range(145):
        t = i / 30; u = (t / 1.6) % 1.0; lift = math.cos(TAU * (u - 0.30)); o = min(1, max(0, (t - 2.3) / 0.7)); o = o * o * (3 - 2 * o); c = min(1, max(0, (t - 3.9) / 0.8)); o *= 1 - c * c * (3 - 2 * c); w = wing(u); b = math.sin(TAU * t / 2.4)
        keys.append((t, {"hip": (0, 1.3 * lift, 0), "tor": 0.7 * lift - 1.6 * o, "head": -0.8 * lift - 5.0 * o, "hd": (-0.8 * o, 0.8 * o, 0), "al": (-4.0 * o, -2.6 * o + 0.5 * lift, 3.0 * o), "ar": (0.3 * lift, 0.7 * lift, 0),
                         "vl": w, "vr": w, "ta": 0.5 * b, "tb": 1.3 * math.sin(TAU * t / 2.4 - 0.9), "tc": 2.2 * math.sin(TAU * t / 2.4 - 1.9), "stiff": 1, "hot": 1 if 2.75 <= t < 4.0 else 0}, "l"))
    return clip(r, keys, d, True, {"flame": span(d, (0, d))})


def pulse(t: float, d: float, w: float = 0.05) -> list: return span(d, (t, min(d, t + w)))


def _p(a: dict, **b) -> dict:
    """a with b added to it (flags and places of the world are set)"""
    o = dict(a)
    for k, v in b.items(): o[k] = v if k in wp.FLAGS or k in ("wl", "wr", "fl", "fr") else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def hurt(r) -> dict:
    """Struck (0.6 s): the wings are thrown open and the body is driven back in the air; the water slops over his fingers and he snatches it in to his chest, bent over it. It must not be spilt."""
    a = START; hit = {"hip": (4.0, -1.5, 7), "tor": 9, "hd": (1.5, -1.0, 0), "head": 14, "al": (6.0, -3.0, -16), "ar": (8.0, -7.0, -22), "vl": (15, 4, 5), "vr": (17, 5, 6), "ta": 2, "tb": 4, "tc": 6, "hot": 1}
    keep = {"hip": (-0.5, 2.5, -3), "tor": -9, "hd": (-1.5, 2.0, 0), "head": -13, "al": (9.0, -4.0, 10), "ar": (-9.0, -3.0, 14), "vl": (-9, -4, -5), "vr": (-10, -5, -6), "ta": -1, "tb": -2, "tc": -3, "hot": 1}
    return clip(r, [(0.0, a), (0.05, hit, "o"), (0.13, _p(hit, head=3, tor=1, hot=1), "l"), (0.31, keep, "s"), (0.42, _p(keep, hip=(0, 0.6, 0), head=-2, hot=1), "s"), (0.6, a, "s")], 0.6, False, {"slop": pulse(0.02, 0.6), "flame": span(0.6, (0, 0.6))})


# Down on the stones: the wings hang, one hand on the floor in what he has spilt, the green gone from his veins.
DOWN = {"hip": (-2.5, 18.0, -5), "tor": -17, "hd": (-2.0, 3.0, 0), "head": -18, "wl": 1, "al": (-1.0, 34.0, 10), "ar": (-1.0, 3.0, 6), "fl": 1, "lf": (-4.0, 14.0, 0), "fr": 1, "rf": (6.0, 4.0, 0), "vl": (-13, -8, -8), "vr": (-15, -8, -8), "tt": -8, "ta": 0, "tb": 2, "tc": 3, "hot": 2}


def stagger(r) -> dict:
    """Break (1.0 s): the wings miss a beat, he drops out of the air on both feet, his hand strikes the floor to hold him, and the water runs out of it."""
    d = 1.0; away = {"hip": (3.0, -4.0, 8), "tor": 10, "hd": (1.5, -1.0, 0), "head": 15, "al": (-2.0, -14.0, 20), "ar": (9.0, -9.0, -26), "vl": (18, 5, 7), "vr": (20, 6, 8), "ta": 3, "tb": 4, "tc": 5, "hot": 1}
    fall = {"hip": (2.0, 7.0, 2), "tor": -2, "head": 2, "wl": 0.4, "al": (0.0, 2.0, 0), "ar": (6.0, -9.0, -10), "fl": 1, "lf": (-3.0, 9.0, 0), "fr": 1, "rf": (5.0, 0.0, 0), "vl": (12, 3, 4), "vr": (13, 3, 4), "tt": -4, "ta": -2, "tb": -2, "tc": -2, "hot": 2}
    return clip(r, [(0.0, START), (0.06, away, "o"), (0.2, _p(away, hip=(0.5, -0.5, 0), head=2, hot=1), "l"), (0.25, _p(away, hot=2, hip=(0.5, 0, 0)), "l"), (0.3, _p(away, hot=1, hip=(0.5, 0.6, 0)), "l"), (0.46, fall, "q"), (0.58, _p(DOWN, hip=(0, 2.0, 0), tor=-5, head=-9, hot=2, vl=(-4, 0, 0), vr=(-4, 0, 0)), "q"),
                    (0.76, _p(DOWN, hip=(0, -0.8, 0), tor=2, head=5, hot=2), "o"), (d, DOWN, "s")], d, False, {"slop": pulse(0.02, d), "land": pulse(0.57, d), "pour": pulse(0.6, d), "flame": span(d, (0, 0.25), (0.3, 0.4))}, next="stunned")


def stunned(r) -> dict:
    """He is on his feet and one hand (2.4 s loop), breathing over the pool; the fingers rake at it as if it could be gathered up."""
    w = lambda t, k, lag: math.sin(TAU * (k * t - lag)) - math.sin(-TAU * lag); keys = []
    for i in range(73):
        t = i / 72; keys.append((t * 2.4, _p(DOWN, hip=(0.2 * w(t, 1, 0), 0.8 * w(t, 1, 0.1), 0), tor=1.8 * w(t, 1, 0.05), head=4.0 * w(t, 1, 0.2), al=(1.3 * w(t, 2, 0.1), 0, 3 * w(t, 2, 0.1)), ar=(0.6 * w(t, 1, 0.2), 0.6 * w(t, 1, 0.1), 0), vl=(2.0 * w(t, 1, 0.1), 1.2 * w(t, 1, 0.2), 1.2 * w(t, 1, 0.3)), vr=(2.0 * w(t, 1, 0.12), 1.2 * w(t, 1, 0.22), 1.2 * w(t, 1, 0.32)), tc=1.5 * w(t, 1, 0.3), hot=2), "l"))
    return clip(r, keys, 2.4, True, {"pool": span(2.4, (0, 2.4))})


def hurt_stunned(r) -> dict:
    d = 0.42; jolt = _p(DOWN, hip=(2.0, -1.0, 4), tor=9, head=18, ar=(5, -5, -14), vl=(8, 2, 3), vr=(9, 3, 3), hot=1)
    return clip(r, [(0.0, DOWN), (0.05, jolt, "o"), (0.12, _p(jolt, head=3, hot=2), "l"), (0.27, _p(DOWN, tor=-3, head=-5, hip=(0, 0.8, 0), hot=2), "s"), (d, DOWN, "s")], d, False, {"slop": pulse(0.02, d), "pool": span(d, (0, d))})


def recover(r) -> dict:
    """The water comes back to his hand (1.1 s): it runs up the arm, the veins light, one great beat of the wings lifts him off the floor, and he hangs there again."""
    d = 1.1; up = {"hip": (1.0, -5.0, 3), "tor": 7, "hd": (0.5, -1.0, 0), "head": 9, "al": (-3.0, -12.0, 12), "ar": (6.0, -6.0, -18), "vl": (-14, -5, -7), "vr": (-15, -5, -7), "ta": -1, "tb": -3, "tc": -4, "hot": 1}
    return clip(r, [(0.0, DOWN), (0.2, _p(DOWN, hip=(0, 1.6, 0), tor=-3, head=-3, hot=2), "s"), (0.3, _p(DOWN, hip=(0, 2.0, 0), tor=-3, head=6, vl=(16, 6, 6), vr=(16, 6, 6), hot=1), "s"), (0.42, _p(DOWN, hip=(0, 1.0, 0), tor=2, head=12, vl=(32, 12, 13), vr=(32, 12, 13), hot=1), "s"), (0.62, up, "o"), (0.8, _p(up, hip=(-0.5, 1.5, -2), tor=-4, head=-4, vl=(12, 6, 8), vr=(12, 6, 8), hot=1), "s"), (d, START, "s")],
                d, False, {"drink": pulse(0.02, d), "pool": span(d, (0, 0.14)), "gust": pulse(0.46, d), "flame": span(d, (0.34, d))}, next="idle")


def defeated(r) -> dict:
    """He may die (1.8 s). Down on the stones he looks into his hand once more: the green goes out of the water and it lies there clear. He lifts it to his mouth, drinks, and goes."""
    d = 1.8; hit = {"hip": (4.0, -2.0, 9), "tor": 11, "hd": (1.5, -1.0, 0), "head": 17, "al": (7.0, -4.0, -18), "ar": (9.0, -8.0, -24), "vl": (17, 5, 6), "vr": (19, 6, 7), "ta": 3, "tb": 4, "tc": 6, "hot": 1}
    look = {"hip": (0.0, 15.0, -2), "tor": -9, "hd": (-1.0, 2.5, 0), "head": -15, "al": (3.0, -9.0, 14), "ar": (0.0, 3.0, 4), "fl": 1, "lf": (-4.0, 14.0, 0), "fr": 1, "rf": (6.0, 4.0, 0), "vl": (-10, -6, -6), "vr": (-10, -6, -6), "tt": -6, "tb": 2, "tc": 3, "hot": 1}
    sip = _p(look, hip=(0.5, -0.5, 2), tor=8, head=20, al=(4.0, -13.0, 22), hot=2); end = _p(look, hip=(-1.0, 4.0, -3), tor=-9, head=-14, hd=(-1.0, 1.0, 0), al=(-1.0, 15.0, 10), vl=(-8, -3, -4), vr=(-8, -3, -4), hot=2)
    return clip(r, [(0.0, START), (0.06, hit, "o"), (0.14, _p(hit, head=2, hot=2), "l"), (0.34, _p(look, hip=(0, 2.0, 0), tor=-3, head=-4, hot=1), "q"), (0.5, look, "o"), (0.66, _p(look, head=-2, hot=2), "s"), (0.92, sip, "s"), (1.08, _p(sip, head=2, hot=2), "s"), (1.42, end, "s"), (d, _p(end, hip=(0, 0.6, 0), hot=2), "s")],
                d, False, {"slop": pulse(0.02, d), "land": pulse(0.33, d), "clear": pulse(0.4, d), "fade": [[0.0, 0.0, "l"], [1.2, 0.0, "l"], [1.74, 1.0, "s"], [d, 1.0, "l"]]})


START: dict = {}


def build(r) -> dict:
    a = idle(r); START.update({"hip": (0, 1.3 * math.cos(TAU * 0.3), 0), "tor": 0.7 * math.cos(TAU * 0.3), "head": -0.8 * math.cos(TAU * 0.3), "vl": wing(0), "vr": wing(0)})
    return {"idle": a, **{f.__name__: f(r) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated)}, "enter": wt_enter.enter(r, START), **wt_attacks.build(r, START)}
