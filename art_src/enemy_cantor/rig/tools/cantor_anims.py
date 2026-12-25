"""The Black Tide Caller's clips (cantor_pose.py has the spec's words)."""
import math

import cantor_attacks
import cantor_enter
import cantor_pose as cp


def hover(t: float) -> dict:
    """The pose he floats in, at `t` (0..1) of the idle's round."""
    W = lambda k, lag: math.sin(2 * math.pi * (k * t - lag)); look = max(0.0, math.sin(math.pi * (t - 0.52) / 0.36)) ** 1.5 if 0.52 < t < 0.88 else 0.0; up = 5.4 + 1.6 * W(2, 0.0); side = 0.8 * W(1, 0.1)
    return {"hip": (side, -up, 1.4 * W(1, 0.0)), "tor": 1.6 * W(1, 0.12) + 1.2 * look, "head": -5.0 + 2.2 * W(2, 0.16) + 7.5 * look, "st": cp.plant(3.0 * W(1, 0.3), 1.6 * W(1, 0.05), 0.6 + 0.6 * W(1, 0.3)),
            "fu": -5.0 + 3.0 * W(2, 0.12), "ff": -9.0 + 4.0 * W(2, 0.24), "fh": 5.0 * W(2, 0.32), "cl": 2.0 + 1.6 * W(2, 0.2), "cr": -4.0 - 2.2 * W(2, 0.2), "rl": 1.0 * W(2, 0.15), "rr": -1.4 * W(2, 0.15),
            "lf": (side * 0.6 + 0.6, -up * 0.9 - 0.4, -11.0 - 4.0 * W(2, 0.2)), "rf": (side * 0.6 - 1.4, -up * 0.9 - 1.6, -17.0 - 4.0 * W(2, 0.26)), "stiff": 0.6}


HOVER = hover(0.0)


def idle(r) -> dict:
    """He hangs a hand's breadth above the black water and never quite stands still (4.8 s): the swell lifts and lowers him twice, body first, helm after; the foot of his staff
    stirs the pool in one slow round, and as it comes about he lifts his face from the water to the hero and his eyes light."""
    keys = [(i / 10, hover((i % 48) / 48), "l") for i in range(49)]
    return cp.clip(r, keys, 4.8, True, {"pool": cp.on(4.8), "drip": cp.on(4.8), "eyes": [[0.0, 0.0, "s"], [2.6, 0.0, "s"], [3.2, 0.9, "o"], [3.9, 0.7, "s"], [4.4, 0.0, "s"], [4.8, 0.0, "l"]]})


PL = cp.plant
REEL = {"hip": (2.6, 0.0, 5), "tor": 12, "head": 13, "st": PL(9), "fu": -34, "ff": -22, "fh": -10, "cl": -9, "cr": -12, "rl": -4, "rm": -5, "rr": -6, "rf": (2.0, 0, 0)}
# He never kneels (the owner): beaten, he stands straight behind his planted staff with his head bowed.
STAND = {"hip": (0.4, 0.5, 0), "tor": 0.5, "head": -17, "st": PL(2.5), "fu": 3, "ff": -2, "cl": 0.5, "cr": -1.0, "lf": (-1.0, 0, 0), "rf": (1.5, 0, 0)}


def _p(a: dict, **b) -> dict:
    o = dict(a)
    for k, v in b.items(): o[k] = v if k in ("st", "arm") else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def hurt(r) -> dict:
    """Struck in the air (0.6 s): the blow throws him back off his line, chest open and legs trailing, black water bursts out of him; he folds over it, the swell catches him
    and carries him back to his place."""
    back = {"hip": (5.0, -8.0, 9), "tor": 11, "head": 14, "st": PL(10, 3.0, 4.0), "fu": -42, "ff": -26, "fh": -12, "cl": -10, "cr": -14, "rl": -8, "rm": -9, "rr": -10, "lf": (0.5, -8.5, 6), "rf": (1.5, -10.0, 4)}
    fold = {"hip": (6.0, -3.4, -5), "tor": -12, "head": -12, "st": PL(8, 2.6, 1.4), "fu": 22, "ff": -30, "cl": 6, "cr": 5, "rl": 4, "rm": 5, "rr": 6, "lf": (4.6, -2.6, -20), "rf": (4.0, -4.6, -26)}
    keys = [(0.0, HOVER), (0.05, back, "o"), (0.12, _p(back, hip=(1.0, 0.6, 1), lf=(1, 1, 0), rf=(1, 1, 0)), "l"), (0.27, fold, "s"), (0.42, _p(HOVER, hip=(1.8, -1.2, 2), tor=2, head=-1, st=PL(5, 1.2, 1.4), lf=(1.2, -1, -4), rf=(1.2, -1, -4)), "s"), (0.6, HOVER, "s")]
    return cp.clip(r, keys, 0.6, False, {"pool": cp.on(0.6), "spark": cp.pulse(0.02, 0.6), "gust": [[0.0, 0.0, "l"], [0.05, 1.0, "l"], [0.6, 0.0, "l"]], "pull_x": [[0.0, 0.0, "l"], [0.06, 3.0, "o"], [0.3, -2.0, "s"], [0.6, 0.0, "s"]], "eyes": cp.on(0.6, 0.0)})


FALL = [(0.07, {"hip": (3.6, -9.0, 10), "tor": 13, "head": 15, "st": PL(12, 1.6, 3.0), "fu": -46, "ff": -26, "cl": -10, "cr": -14, "rl": -8, "rm": -9, "rr": -10, "lf": (0.5, -9.0, 6), "rf": (1.5, -10.5, 4)}, "o"),
        (0.16, {"hip": (4.0, -6.5, 8), "tor": 13, "head": 12, "st": PL(12, 1.6, 4.0), "fu": -38, "ff": -26, "cl": -8, "cr": -12, "rl": -8, "rm": -9, "rr": -9, "lf": (1.0, -6.5, 2), "rf": (2.2, -7.5, 0)}, "l"),
        (0.29, {"hip": (3.0, 2.6, -3), "tor": -9, "head": -5, "st": PL(8, 1.6, 6.0), "fu": -20, "ff": -20, "cl": 6, "cr": 5, "rl": 2, "rr": 3, "lf": (-1.0, 0, 0), "rf": (3.0, 0, 0)}, "i"),
        (0.42, {"hip": (2.2, 3.4, -5), "tor": -11, "head": -6, "st": PL(5, 1.0, 7.0), "fu": 16, "ff": -18, "cl": 4, "cr": 3, "rl": 3, "rr": 3, "lf": (-1.0, 0, 0), "rf": (3.0, 0, 0)}, "s"),
        (0.49, {"hip": (1.6, 3.6, -5), "tor": -12, "head": -7, "st": PL(4), "fu": 20, "ff": -14, "cl": 5, "cr": 3, "rl": 3, "rr": 3, "lf": (-1.0, 0, 0), "rf": (3.0, 0, 0)}, "i"),
        (0.74, _p(STAND, hip=(0, -1.0, 1), tor=3, head=13), "s"), (0.95, STAND, "s")]


def stagger(r) -> dict:
    """Break (0.95 s): the tide lets go of him. He is flung up, drops out of the air onto the stones and the pool bursts under his feet; before his knees can give he rams the
    staff down, pulls himself straight by it, and only his head sinks. The water runs away and leaves a still puddle."""
    d = 0.95
    return cp.clip(r, [(0.0, HOVER)] + FALL, d, False, {"spark": cp.pulse(0.02, d), "splash": cp.pulse(0.285, d), "moon": cp.span(0.0, 0.3, d), "dry": cp.span(0.3, d, d), "pool": cp.span(0.0, 0.3, d), "drain": cp.pulse(0.3, d, 0.6), "daze": cp.span(0.76, d, d),
                                                         "gust": [[0.0, 0.6, "l"], [0.3, 1.0, "l"], [d, 0.0, "l"]], "eyes": cp.on(d, 0.0)}, next="stunned")


def stunned(r) -> dict:
    """Straight as his staff on dry stone, both feet set, head down: his breath heaves in the shoulders, water runs out of the dead moon (2.4 s loop)."""
    keys = []
    for i in range(25):
        t = i / 24; w = lambda k, lag: math.sin(2 * math.pi * (k * t - lag)) - math.sin(-2 * math.pi * lag)
        keys.append((t * 2.4, _p(STAND, hip=(0.35 * w(1, 0), 0.4 * w(2, 0.1), 0.4 * w(1, 0)), tor=0.9 * w(1, 0.05), head=2.6 * w(1, 0.15), fu=2 * w(2, 0.2), cl=1.2 * w(1, 0.2), cr=1.8 * w(1, 0.2)), "l"))
    return cp.clip(r, keys, 2.4, True, {"moon": cp.on(2.4, 0.0), "dry": cp.on(2.4), "still": cp.on(2.4), "daze": cp.on(2.4)})


def hurt_stunned(r) -> dict:
    """Hit while he stands there: the blow shakes him, his feet do not give an inch and his head goes down again."""
    jolt = _p(STAND, hip=(1.6, -0.4, 4), tor=9, head=12, fu=-24, ff=-10, cl=-5, cr=-7, st=PL(6)); d = 0.42
    return cp.clip(r, [(0.0, STAND), (0.06, jolt, "o"), (0.14, jolt, "l"), (d, STAND, "s")], d, False, {"moon": cp.on(d, 0.0), "dry": cp.on(d), "still": cp.on(d), "spark": cp.pulse(0.02, d), "daze": cp.on(d), "gust": [[0.0, 0.8, "l"], [d, 0.0, "l"]]}, next="stunned")


def recover(r) -> dict:
    """He calls it back (0.95 s): the water climbs round him in two turning ribbons, lifts him off the stones past his height, his eyes burn, and he settles over the pool."""
    d = 0.95; high = {"hip": (0.0, -12.0, 1), "tor": 6, "head": 7, "st": PL(4, 0, 7.0), "fu": -44, "ff": -18, "fh": -10, "cl": 13, "cr": -17, "rl": 5, "rr": -6, "lf": (0.6, -11.0, -16), "rf": (-1.4, -12.6, -22), "stiff": 0.3}
    keys = [(0.0, STAND), (0.2, _p(STAND, hip=(-0.4, 1.6, -2), tor=-4, head=-3), "s"), (0.54, high, "s"), (0.66, _p(high, hip=(0, 0.6, 0)), "l"), (0.84, _p(HOVER, hip=(0, 1.6, 0), cl=-3, cr=4), "s"), (d, HOVER, "s")]
    return cp.clip(r, keys, d, False, {"daze": cp.span(0.0, 0.1, d), "still": cp.span(0.0, 0.1, d), "dry": cp.span(0.0, 0.2, d), "moon": cp.span(0.82, d, d), "flare": cp.span(0.2, 0.82, d), "rise": cp.pulse(0.1, d, 0.5), "pool": cp.span(0.55, d, d), "lift": cp.pulse(0.12, d, 0.6),
                                       "gust": [[0.0, 0.0, "l"], [0.3, 1.0, "l"], [d, 0.0, "l"]], "pull_y": [[0.0, 0.0, "l"], [0.45, -2.0, "s"], [d, 0.0, "s"]], "eyes": [[0.0, 0.0, "l"], [0.4, 0.2, "s"], [0.52, 1.0, "o"], [0.82, 0.8, "s"], [d, 0.0, "s"]]}, next="idle")


def defeated(r) -> dict:
    """Beaten (3.2 s) he falls to the stones, rams the staff down, pulls himself straight and bows his head; he will not kneel. Then the tide comes for him: the water runs up
    from the pool and off his shoulders into the dead moon, which opens and swells; he comes apart from the helm down, still standing. It closes to one drop, and the drop falls."""
    d = 3.2; pull = _p(STAND, hip=(-0.4, 0, 0), tor=-1.0, fu=10, ff=8, cl=9, cr=16, rl=6, rm=5, rr=8)
    keys = [(0.0, HOVER)] + FALL + [(1.35, _p(STAND, head=-2), "s"), (1.7, pull, "s"), (2.1, _p(pull, cl=3, cr=4), "s"), (d, pull, "l")]
    return cp.clip(r, keys, d, False, {"spark": cp.pulse(0.02, d), "splash": cp.pulse(0.285, d), "moon": cp.span(0.0, 0.3, d), "dry": cp.span(0.3, 1.0, d), "pool": cp.span(0.0, 0.3, d), "drain": cp.pulse(0.3, d, 0.6), "still": cp.span(0.88, 1.0, d), "take": cp.pulse(0.995, d),
                                       "gust": [[0.0, 0.6, "l"], [0.3, 1.0, "l"], [0.9, 0.0, "l"], [1.4, 0.4, "l"], [1.9, 1.0, "l"], [d, 1.0, "l"]], "pull_x": [[0.0, 0.0, "l"], [1.2, 0.0, "l"], [1.9, -7.0, "s"], [d, -8.0, "l"]], "pull_y": [[0.0, 0.0, "l"], [1.2, 0.0, "l"], [1.9, -4.0, "s"], [d, -5.0, "l"]],
                                       "eyes": cp.on(d, 0.0), "fade": [[0.0, 0.0, "s"], [1.75, 0.0, "s"], [2.45, 1.0, "l"], [d, 1.0, "l"]]})


def build(r) -> dict:
    return dict({"idle": idle(r), "enter": cantor_enter.enter(r, HOVER), "hurt": hurt(r), "stagger": stagger(r), "stunned": stunned(r), "hurt_stunned": hurt_stunned(r), "recover": recover(r), "defeated": defeated(r)}, **cantor_attacks.build(r))
