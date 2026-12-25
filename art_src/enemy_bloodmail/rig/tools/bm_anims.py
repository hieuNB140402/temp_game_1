"""Bloodmail's clips (bm_pose.py has the words of a spec)."""
import bm_attacks
import bm_enter
import bm_pose as bp
from bm_pose import clip, span


GX, GY, GA = -2.4, -2.2, -3.0     # the glaive fist is carried a little forward of where it was drawn, so that the elbow stands out behind him (the owner)
STAND = {"gl": (GX, GY, GA)}


def idle(r) -> dict:
    """An armour with nobody in it that breathes all the same. A heart beats in the cracks, twice and a rest; once in a while the helm turns to look at a body it might fit."""
    B = {"hip": (0, 0.5, 0), "tor": -1.2, "head": 0.8, "gl": (GX - 0.3, GY + 0.6, GA - 1.0), "fu": 2, "ff": -3, "pn": 2, "pf": -2}; I = {"hip": (0, -0.3, 0), "tor": 1.0, "head": -1.0, "gl": (GX + 0.3, GY - 0.5, GA + 1.2), "fu": -2, "ff": 2, "pn": -3, "pf": 3}
    L = dict(I, tor=-2.2, head=-6.5, gl=(GX - 0.9, GY - 0.2, GA + 3.2), fu=-5, ff=-7, fh=-8); L2 = dict(L, head=-8.5, tor=-2.8, ff=-11, fh=-14)
    k = [(0.0, B), (1.1, I), (2.3, B), (3.3, L), (3.95, L2), (4.8, B)]
    keys = []
    beats = [0.25, 0.55, 1.75, 2.05, 3.3, 3.55, 3.8]                       # looking at the hero its heart runs faster
    marks = sorted({t for t, _ in k} | {b + d for b in beats for d in (0.0, 0.11)})
    lo = lambda t: next((a, b) for a, b in zip(k, k[1:]) if a[0] <= t <= b[0])
    for t in marks:
        s = bp.sample([(q[0], q[1], "s") for q in k], t); s = {q: v for q, v in s.items() if q not in ("kl", "kr")}; s["hot"] = 2 if 0 and t else (1 if any(b <= t + 1e-6 < b + 0.11 for b in beats) else 0); keys.append((round(t, 4), s, "l"))
    dense = []                                                               # the marks cut the eases: sample them finely
    for i in range(int(4.8 * 30) + 1):
        t = min(4.8, i / 30.0); s = bp.sample([(q[0], q[1], "s") for q in k], t); s["hot"] = 1 if any(b <= t + 1e-6 < b + 0.11 for b in beats) else 0; dense.append((t, s, "l"))
    return clip(r, dense, 4.8, True, {"drip": span(4.8, (0, 4.8))})


def pulse(t: float, d: float, w: float = 0.05) -> list: return span(d, (t, min(d, t + w)))


def _p(a: dict, **b) -> dict:
    """a with b added to it"""
    o = dict(a)
    for k, v in b.items(): o[k] = v if k in ("hot", "kl", "kr") else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, bp.REST.get(k, 0.0)) + v
    return o


def hurt(r) -> dict:
    """The blow goes into an empty thing (0.55 s): the shell is knocked back over its heels, blood bursts out of the chest where a heart should be; it catches itself on the back foot
    and pushes the helm forward again, straight at whoever did it."""
    back = {"hip": (4.0, 0.8, 7), "tor": 10, "head": 17, "gl": (3.0, -5.0, 14), "fu": -46, "ff": -34, "fh": -14, "lf": (-1.0, 0, 0), "rf": (5.0, 0, 0), "pn": 8, "pf": -10, "hot": 2}
    fore = {"hip": (2.6, 2.6, -3), "tor": -9, "head": -10, "gl": (-1.0, -1.0, -6), "fu": 18, "ff": -34, "lf": (-1.0, 0, 0), "rf": (5.0, 0, 0), "pn": -5, "pf": 5, "hot": 1}
    return clip(r, [(0.0, STAND), (0.05, back, "o"), (0.12, _p(back, hip=(0.6, 0.4, 1), head=4, hot=2), "l"), (0.27, fore, "s"), (0.4, _p(STAND, hip=(1.0, 0.8, 0), tor=-2, head=-3, rf=(2.0, -0.6, 0)), "s"), (0.55, STAND, "s")], 0.55, False, {"spurt": pulse(0.02, 0.55)})


# Down on one knee behind the planted glaive, the helm hanging from nothing.
KNEEL = {"hip": (2.0, 7.2, -4), "tor": -15, "head": -15, "gl": (6.0, -7.0, -62), "fg": 0, "fu": 24, "ff": -6, "fh": 6, "lf": (-4.0, 0, 0), "rf": (9.5, -1.2, 52), "hot": 3, "pn": 4, "pf": -4, "gd": 13.0}
FALL = [(0.06, {"hip": (4.0, -0.6, 9), "tor": 12, "head": 20, "gl": (3.0, -7.0, 18), "fu": -60, "ff": -38, "fh": -16, "lf": (-1.0, -1.5, 12), "rf": (4.0, 0, 0), "pn": 10, "pf": -12, "hot": 2}, "o"),
        (0.16, {"hip": (6.0, 0.6, 10), "tor": 12, "head": 14, "gl": (3.5, -7.5, 14), "fu": -54, "ff": -40, "lf": (0.0, 0, 0), "rf": (8.0, 0, 0), "pn": 8, "pf": -10, "hot": 1}, "l"),
        (0.3, {"hip": (5.0, 1.6, 2), "tor": 2, "head": 6, "gl": (5.0, -14.0, -34), "fu": -20, "ff": -30, "lf": (-2.0, 0, 0), "rf": (9.0, 0, 6), "hot": 2}, "s"),
        (0.42, {"hip": (3.0, 5.0, -3), "tor": -12, "head": -2, "gl": (6.5, -6.5, -62), "fu": 10, "ff": -20, "lf": (-4.0, 0, 0), "rf": (9.5, -0.6, 30), "hot": 0}, "i"),
        (0.54, _p(KNEEL, hip=(0, 0.8, -2), tor=-4, head=-10, hot=3), "q"), (0.68, _p(KNEEL, hip=(0, -0.5, 0), tor=2, head=7, hot=3), "s"), (0.95, KNEEL, "s")]


def stagger(r) -> dict:
    """Break (0.95 s): knocked off its line it drives the glaive into the stone to stop itself, and that is all it has: the heart misses, the cracks go dark, the knee strikes the floor
    and the helm drops onto the breastplate. What held it up drips out of the visor."""
    d = 0.95; return clip(r, [(0.0, STAND)] + FALL, d, False, {"spurt": pulse(0.02, d), "leak": span(d, (0.6, d))}, next="stunned")


def stunned(r) -> dict:
    """An armour on its knee with nobody in it (2.4 s loop): the shell sinks and lifts a little on the planted shaft, the helm rolls loose on the collar, blood runs out of the visor."""
    import math
    w = lambda t, k, lag: math.sin(2 * math.pi * (k * t - lag)) - math.sin(-2 * math.pi * lag)
    keys = [(i / 24 * 2.4, _p(KNEEL, hip=(0.3 * w(i / 24, 1, 0), 0.4 * w(i / 24, 1, 0.1), 0), tor=1.4 * w(i / 24, 1, 0.05), head=5.5 * w(i / 24, 1, 0.18), fu=5 * w(i / 24, 1, 0.2), ff=4 * w(i / 24, 1, 0.3), hot=3), "l") for i in range(25)]
    return clip(r, keys, 2.4, True, {"leak": span(2.4, (0, 2.4))})


def hurt_stunned(r) -> dict:
    d = 0.42; jolt = _p(KNEEL, hip=(1.4, -0.4, 4), tor=9, head=24, fu=-30, ff=-10, pn=7, pf=-8, hot=1)
    return clip(r, [(0.0, KNEEL), (0.05, jolt, "o"), (0.12, _p(jolt, head=5, hot=1), "l"), (0.26, _p(KNEEL, tor=-3, head=-6, hot=3), "s"), (d, KNEEL, "s")], d, False, {"spurt": pulse(0.02, d), "leak": span(d, (0.15, d))}, next="stunned")


def recover(r) -> dict:
    """The blood goes home (1.0 s): it climbs the legs in three threads; the heart strikes once, twice, the helm snaps up, and it tears the glaive out of the floor and
    opens its arms, burning in every crack."""
    d = 1.0; up = {"hip": (0.0, -0.5, 3), "tor": 9, "head": 9, "gl": (3.0, -8.0, 6), "fu": 52, "ff": 24, "fh": 10, "lf": (-3.0, 0, 0), "rf": (3.0, 0, 0), "hot": 2, "pn": 6, "pf": -8}
    keys = [(0.0, KNEEL), (0.2, _p(KNEEL, hip=(0, 0.6, -1), tor=-3, hot=1), "s"), (0.26, _p(KNEEL, hip=(0, -0.6, 1), tor=5, head=9, hot=3), "o"), (0.36, _p(KNEEL, hot=2), "s"), (0.42, _p(KNEEL, hip=(0, -0.8, 1), tor=8, head=24, hot=1), "o"),
            (0.5, _p(KNEEL, hip=(-1.0, 0.4, 0), tor=2, head=16, hot=2), "s"), (0.68, up, "o"), (0.78, _p(up, tor=2, head=3, hot=2), "l"), (0.9, _p(STAND, hip=(0, 1.0, 0), tor=-2, head=-3, lf=(-1.0, 0, 0), rf=(1.0, 0, 0), hot=1), "s"), (d, STAND, "s")]
    return clip(r, keys, d, False, {"leak": span(d, (0, 0.18)), "climb": pulse(0.04, d)}, next="idle")


def defeated(r) -> dict:
    """The heart stops (2.6 s). It stands, takes one step at the hero with the hand held out, and there is nothing left to take the next: whatever held the plates together lets go, and
    an empty armour falls down in pieces round its own blood. The helm comes last, rolls and lies still; then it is rust."""
    d = 2.6; hit = {"hip": (3.6, 0.6, 7), "tor": 10, "head": 17, "gl": (3.0, -5.0, 14), "fu": -46, "ff": -34, "fh": -14, "lf": (-1.0, 0, 0), "rf": (5.0, 0, 0), "hot": 2}
    reach = {"hip": (-3.5, 1.6, -5), "tor": -9, "head": -4, "gl": (-3.0, -0.5, 0), "fu": 58, "ff": 26, "fh": 0, "lf": (-8.0, 0, 0), "rf": (3.0, 0, 0)}; T = 0.84
    keys = [(0.0, STAND), (0.05, hit, "o"), (0.12, _p(hit, hot=2), "l"), (0.27, _p(STAND, hip=(1.5, 2, 0), tor=-6, head=-8, rf=(3.0, 0, 0), hot=0), "s"), (0.42, _p(STAND, hip=(-1.0, 0.6, -2), tor=-3, head=-2, fu=22, ff=4, lf=(-5.0, -2.6, 8), rf=(3.0, 0, 0), hot=1), "s"), (0.5, _p(reach, hot=0), "q"),
            (0.6, _p(reach, tor=-1, fu=4, hot=1), "s"), (0.7, _p(reach, tor=-2, fu=7, ff=4, hot=3), "s"), (T, _p(reach, tor=-4, head=-9, fu=-8, hip=(0, 0.6, 0), hot=3), "q"), (d, _p(reach, tor=-4, head=-9, fu=-8, hot=3), "l")]
    drops = {"glaive": (T - 0.1, 30, 0, 60, 33.0, 0), "far_fore": (T, -120, -90, 160, 84, 0), "far_upper": (T + 0.03, -60, -40, 90, 70, 0.5), "near_fore": (T + 0.02, 90, -80, -140, -80, 0), "near_upper": (T + 0.06, 60, -60, -90, -74, 0.5), "pad_near": (T + 0.05, 130, -160, 150, 64, 0), "pad_far": (T + 0.07, -90, -140, -170, -58, 0),
             "torso": (T + 0.05, 20, 0, 40, 74, 2.0), "hips": (T + 0.07, 10, 0, 14, 8, 2.5), "tab": (T + 0.07, 0, 0, 0, 82, 1.0), "head": (T + 0.1, -95, -150, -60, -96, 0), "thigh_far": (T + 0.02, -30, 0, 60, 78, 0), "shin_far": (T + 0.02, -40, 0, -50, 0, 0), "thigh_near": (T + 0.03, 30, 0, -60, -76, 0), "shin_near": (T + 0.03, 40, 0, 40, 0, 0)}
    return clip(r, keys, d, False, {"spurt": pulse(0.02, d), "gush": pulse(T + 0.03, d), "last": pulse(T + 0.16, d), "dust": pulse(T + 0.24, d), "fade": [[0.0, 0.0, "l"], [1.75, 0.0, "l"], [2.5, 1.0, "s"], [d, 1.0, "l"]]}, post=bp.collapse(r, drops))


def build(r) -> dict: return {"idle": idle(r), "hurt": hurt(r), "stagger": stagger(r), "stunned": stunned(r), "hurt_stunned": hurt_stunned(r), "recover": recover(r), "defeated": defeated(r), **bm_attacks.build(r, STAND),
                               "enter": bm_enter.enter(r, STAND, {"hip": (0, 0.5, 0), "tor": -1.2, "head": 0.8, "gl": (GX - 0.3, GY + 0.6, GA - 1.0), "fu": 2, "ff": -3, "pn": 2, "pf": -2})}   # it ends as the idle begins
