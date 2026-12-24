"""The Eclipse Cantor's clips (cantor_pose.py has the spec's words)."""
import math

import cantor_attacks
import cantor_pose as cp


def idle(r) -> dict:
    """He stands with the staff planted, reciting under his breath (4.8 s): two slow breaths carried by chest, plates and cape. After the first he bows his head to the dead
    moon and listens, for the voice that used to answer; after the second he lifts it and his eyes light at the hero."""
    up = {"hip": (0.0, -0.8, 0), "tor": 0.9, "head": 1.2, "fu": -2.0, "ff": -3.0, "cl": 2.2, "cr": -2.6, "rl": 1.0, "rm": 0.6, "rr": -1.2}
    out = {"hip": (0.0, 0.3, 0), "tor": -0.5, "head": -0.5, "fu": 1.0, "ff": 1.0, "cl": -0.6, "cr": 0.8}
    bow = {"hip": (-0.7, 0.5, 0), "tor": -2.6, "head": -7.0, "fu": 3.0, "ff": -5.0, "cl": 0.6, "cr": -1.6, "rr": -0.8}
    keys = [(0.0, {}), (0.8, up, "s"), (1.5, out, "s"), (2.05, bow, "s"), (2.85, dict(bow, head=-8.0, tor=-3.0), "s"), (3.25, dict(out, head=1.0), "s"), (3.95, dict(up, head=2.6), "s"), (4.8, {}, "s")]
    return cp.clip(r, keys, 4.8, True, {"eyes": [[0.0, 0.25, "s"], [1.7, 0.2, "s"], [2.2, 0.0, "s"], [2.9, 0.0, "s"], [3.3, 0.5, "o"], [3.9, 0.7, "s"], [4.8, 0.25, "s"]]})


PL = cp.plant
REEL = {"hip": (2.6, 0.0, 5), "tor": 12, "head": 13, "st": PL(9), "fu": -34, "ff": -22, "fh": -10, "cl": -9, "cr": -12, "rl": -4, "rm": -5, "rr": -6, "rf": (2.0, 0, 0)}
# He never kneels (the owner): beaten, he stands straight behind his planted staff with his head bowed.
STAND = {"hip": (0.4, 0.5, 0), "tor": 0.5, "head": -17, "st": PL(2.5), "fu": 3, "ff": -2, "cl": 0.5, "cr": -1.0, "lf": (-1.0, 0, 0), "rf": (1.5, 0, 0)}


def _p(a: dict, **b) -> dict:
    o = dict(a)
    for k, v in b.items(): o[k] = v if k in ("st", "arm") else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def hurt(r) -> dict:
    """Struck in the chest (0.6 s): the staff is wrenched back with him, his head snaps up; he lands half a step behind, folds over the blow and leans on the staff to rise."""
    air = _p(REEL, hip=(0.4, -1.6, 0), lf=(1.4, -1.6, 0), rf=(0.6, -2.4, 0), st=PL(11, 0.6, 1.2))
    keys = [(0.0, {}), (0.06, air, "o"), (0.14, _p(REEL, hip=(1.2, 0, 1), lf=(2.0, 0, 0)), "s"), (0.27, {"hip": (3.0, 3.2, -4), "tor": -11, "head": -9, "st": PL(8), "fu": 20, "ff": -26, "cl": 4, "cr": 3, "rr": 3, "lf": (2.0, 0, 0), "rf": (3.0, 0, 0)}, "s"),
            (0.42, {"hip": (1.7, 1.5, -2), "tor": -6, "head": -4, "st": PL(4), "fu": 12, "ff": -14, "lf": (1.2, 0, 0), "rf": (1.6, 0, 0)}, "s"), (0.6, {}, "s")]
    return cp.clip(r, keys, 0.6, False, {"spark": cp.pulse(0.02, 0.6), "dust": cp.pulse(0.2, 0.6), "eyes": [[0.0, 0.25, "l"], [0.05, 0.0, "l"], [0.4, 0.1, "l"], [0.5, 0.9, "o"], [0.6, 0.25, "l"]]})


def stagger(r) -> dict:
    """Break (0.95 s): he is thrown back and totters; before his knees can give he rams the staff into the stones, pulls himself straight by it and only his head sinks."""
    fold = {"hip": (2.0, 3.2, -5), "tor": -10, "head": -4, "st": PL(5, 1.0, 4.0), "fu": 20, "ff": -16, "cl": 6, "cr": 4, "rl": 3, "rr": 3, "lf": (-1.0, 0, 0), "rf": (3.0, 0, 0)}
    keys = [(0.0, {}), (0.08, _p(REEL, hip=(0.8, -1.6, 2), tor=4, head=4, lf=(1, -1.8, 0), st=PL(12, 0.5, 1.0)), "o"), (0.24, _p(REEL, hip=(2.0, 0.4, 2), tor=4, fu=-14, lf=(2, 0, 0), st=PL(11, 0.5, 1.5)), "s"), (0.42, fold, "s"),
            (0.5, dict(fold, st=PL(4), hip=(1.6, 3.4, -5)), "i"), (0.72, _p(STAND, hip=(0, -1.0, 1), tor=3, head=12), "s"), (0.95, STAND, "s")]
    return cp.clip(r, keys, 0.95, False, {"spark": cp.pulse(0.02, 0.95), "dust": cp.pulse(0.5, 0.95), "daze": cp.span(0.76, 0.95, 0.95), "eyes": [[0.0, 0.25, "l"], [0.05, 0.0, "l"], [0.95, 0.0, "l"]]}, next="stunned")


def stunned(r) -> dict:
    """Straight as his staff, both feet set, head down: his breath heaves in the shoulders, the bowed helm sways a little, his eyes are out (2.4 s loop)."""
    keys = []
    for i in range(25):
        t = i / 24; w = lambda k, lag: math.sin(2 * math.pi * (k * t - lag)) - math.sin(-2 * math.pi * lag)
        keys.append((t * 2.4, _p(STAND, hip=(0.35 * w(1, 0), 0.4 * w(2, 0.1), 0.4 * w(1, 0)), tor=0.9 * w(1, 0.05), head=2.6 * w(1, 0.15), fu=2 * w(2, 0.2), cl=1.2 * w(1, 0.2), cr=1.8 * w(1, 0.2)), "l"))
    return cp.clip(r, keys, 2.4, True, {"daze": cp.on(2.4)})


def hurt_stunned(r) -> dict:
    """Hit while he stands there: the blow shakes him, his feet do not give an inch and his head goes down again."""
    jolt = _p(STAND, hip=(1.6, -0.4, 4), tor=9, head=12, fu=-24, ff=-10, cl=-5, cr=-7, st=PL(6))
    return cp.clip(r, [(0.0, STAND), (0.06, jolt, "o"), (0.14, jolt, "l"), (0.42, STAND, "s")], 0.42, False, {"spark": cp.pulse(0.02, 0.42), "daze": cp.on(0.42)}, next="stunned")


def recover(r) -> dict:
    """The dead moon flares; he raises his head, lifts the staff and sets it down hard: his eyes burn again (0.95 s)."""
    up = {"hip": (0.4, -1.0, 1), "tor": 5, "head": 5, "st": PL(3, 0, 5.0), "fu": -24, "ff": -14, "fh": -8, "cl": 9, "cr": -13, "rl": 4, "rr": -5}
    keys = [(0.0, STAND), (0.16, _p(STAND, hip=(-0.4, 1.4, -2), tor=-4, head=-3), "s"), (0.42, dict(up, hip=(0.4, 0.2, 1), head=-3, st=PL(3, 0, 1.0)), "s"), (0.56, up, "o"), (0.66, up, "l"),
            (0.74, {"hip": (-0.4, 1.2, -1), "tor": -3, "head": -2, "cl": -4, "cr": 5}, "i"), (0.95, {}, "s")]
    dark = [[0.0, 1.0, "l"], [0.1, 1.0, "l"], [0.105, 0.0, "l"], [0.785, 0.0, "l"], [0.79, 1.0, "l"], [0.95, 1.0, "l"]]
    return cp.clip(r, keys, 0.95, False, {"daze": cp.span(0.0, 0.12, 0.95), "moon": dark, "flare": cp.span(0.105, 0.8, 0.95), "dust": cp.pulse(0.74, 0.95),
                                               "eyes": [[0.0, 0.0, "s"], [0.45, 0.2, "s"], [0.56, 1.0, "o"], [0.8, 0.8, "s"], [0.95, 0.25, "s"]]}, next="idle")


def defeated(r) -> dict:
    """Beaten, he rams the staff down, pulls himself straight and bows his head; he will not kneel. The dead moon on the staff opens, swells and draws its reader in: his cape
    and robe stream towards it, he turns to ash from the helm down, still standing, then it shuts on itself and is gone (3.0 s)."""
    dur = 3.0; fold = {"hip": (2.0, 3.2, -5), "tor": -10, "head": -4, "st": PL(5, 1.0, 4.0), "fu": 20, "ff": -16, "cl": 6, "cr": 4, "rl": 3, "rr": 3, "lf": (-1.0, 0, 0), "rf": (3.0, 0, 0)}
    pull = _p(STAND, hip=(-0.4, 0, 0), tor=-1.0, fu=10, ff=8, cl=17, cr=22, rl=9, rm=7, rr=11)
    keys = [(0.0, {}), (0.08, _p(REEL, hip=(0.8, -1.6, 1), tor=5, head=5, st=PL(12, 0.5, 1.0)), "o"), (0.24, _p(REEL, hip=(2, 0.4, 2), tor=4, st=PL(11, 0.5, 1.5)), "s"), (0.42, fold, "s"), (0.5, dict(fold, st=PL(4), hip=(1.6, 3.4, -5)), "i"),
            (0.76, _p(STAND, hip=(0, -1.0, 1), tor=3, head=15), "s"), (1.0, STAND, "s"), (1.4, _p(STAND, head=-2), "s"), (1.75, _p(pull, cl=-6, cr=-8, rr=-4), "s"), (2.1, pull, "s"), (2.25, _p(pull, cl=4, cr=5), "s"), (2.4, pull, "s"), (3.0, _p(pull, cl=6, cr=6), "l")]
    fx = {"spark": cp.pulse(0.02, dur), "dust": cp.pulse(0.5, dur), "moon": cp.span(0.0, 1.0, dur), "feast": cp.pulse(0.995, dur), "eyes": [[0.0, 0.2, "l"], [0.05, 0.0, "l"], [dur, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.7, 0.0, "s"], [2.45, 1.0, "l"], [dur, 1.0, "l"]]}
    return cp.clip(r, keys, dur, False, fx)


def build(r) -> dict:
    return dict({"idle": idle(r), "hurt": hurt(r), "stagger": stagger(r), "stunned": stunned(r), "hurt_stunned": hurt_stunned(r), "recover": recover(r), "defeated": defeated(r)}, **cantor_attacks.build(r))
