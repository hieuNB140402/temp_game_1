"""The Eclipsed Knight's states: hurt, the stagger set and defeated (specs solved per frame by knight_pose.py).
FX params: chips (plate splinters and embers off the chest), dust (his knee), crack (the point of the sword in the stones), gutter (the sun burning low), sunout (it closes for good)."""
import math

from knight_pose import clip, pulse

STUNNED_SEC, DEATH_SEC = 2.4, 3.2
STAB = (326.0, 770.0)
# on one knee, hanging on the sword stuck in front of him; the claw lies on the stones, the sun has sunk into the collar
KNEEL = {"kr": -1.0, "short": 1, "pel": (10, 92, 0), "tor": -9, "sun": (-5, 11, 0), "tip": STAB, "bw": -55, "fa": (-20, 6, 58), "cape": 9, "rags": -14, "talon": -22, "tab": 6, "lf": (-26, 0, 0), "rf": (-7, -4, -8), "w": -12}


def full(end: float, *off) -> dict:
    """The corona burns except in the given spans; there the low one ("gutter") takes over."""
    on = [[0.0, 1.0, "l"]]; low = [[0.0, 0.0, "l"]]
    for a, b in off:
        if a <= 0: on, low = [[0.0, 0.0, "l"]], [[0.0, 1.0, "l"]]
        else: on += [[a - 0.001, 1.0, "l"], [a, 0.0, "l"]]; low += [[a - 0.001, 0.0, "l"], [a, 1.0, "l"]]
        if b < end: on += [[b - 0.001, 0.0, "l"], [b, 1.0, "l"]]; low += [[b - 0.001, 1.0, "l"], [b, 0.0, "l"]]
    return {"corona": on + [[end, on[-1][1], "l"]], "gutter": low + [[end, low[-1][1], "l"]]}


def stuck(end: float, a: float, b: float) -> dict:
    """The fire on the blade while it stands in the stones from a to b."""
    on, off = [], []
    for t, v in ([(0.0, a > 0)] + ([(a - 0.001, 1), (a, 0)] if a > 0 else []) + ([(b - 0.001, 0), (b, 1)] if b < end else []) + [(end, b < end)]): on.append([round(t, 4), float(v), "l"]); off.append([round(t, 4), 1.0 - float(v), "l"])
    return {"blaze": on, "blazedown": off}


def hurt(rig) -> dict:
    """The blow drives the chest back; the sun, that hangs on nothing, stays behind a moment and is thrown after him; he catches himself on the front foot."""
    hit = {"pel": (18, 5, 4), "tor": 11, "sun": (-13, 5, 0), "hand": (24, -22), "bw": 22, "fa": (-16, -18, -14), "cape": -12, "rags": -20, "talon": -24, "tab": 14, "lf": (10, -8, -8), "rf": (20, 0, 0), "pau": 8, "w": 18}
    skid = {"pel": (24, 12, 2), "tor": 5, "sun": (9, -7, 0), "hand": (26, -8), "bw": 8, "fa": (-6, 6, 12), "cape": 4, "rags": 8, "talon": 12, "tab": -6, "lf": (18, 0, 0), "rf": (22, 0, 0), "w": -10}
    low = {"pel": (10, 13, -1), "tor": -6, "sun": (-4, 3, 0), "hand": (4, 6), "bw": -5, "fa": (5, 6, 10), "cape": 6, "rags": 12, "talon": 16, "tab": -4, "lf": (6, 0, 0), "rf": (10, 0, 0), "w": -4}
    return clip(rig, "hurt", [(0.0, {}, "s"), (0.07, hit, "o"), (0.12, dict(hit, pel=(21, 7, 4), sun=(-9, 3, 0)), "l"), (0.24, skid, "s"), (0.38, low, "s"), (0.58, {}, "s")], {"chips": pulse(0.58, (0.015, 0.08))})


REEL = {"pel": (22, 0, 7), "tor": 16, "sun": (-18, 6, 0), "hand": (30, -40), "bw": 46, "fa": (-26, -30, -22), "cape": -18, "rags": -28, "talon": -34, "tab": 18, "lf": (8, -12, -10), "rf": (20, 0, 0), "pau": 10, "w": 24}
SWAY = {"pel": (30, 10, 3), "tor": 6, "sun": (12, -10, 0), "hand": (26, -34), "bw": 18, "fa": (-8, 4, 10), "cape": 5, "rags": 8, "talon": 12, "tab": -8, "lf": (22, 0, 0), "rf": (46, 0, 0), "w": -8}
DROP = {"kr": -1.0, "short": 0, "pel": (18, 46, -2), "tor": -9, "sun": (4, -10, 0), "tip": (STAB[0], STAB[1] - 8), "bw": -46, "fa": (-10, 4, 24), "cape": -8, "rags": -14, "talon": -18, "tab": 4, "lf": (-6, 0, 0), "rf": (22, -3, -8), "w": 10}
LAND = dict(KNEEL, pel=(8, 95, -1), tor=-14, sun=(-9, 20, 0), cape=2, rags=4, talon=6)


def stagger(rig) -> dict:
    """His guard breaks: flung upright, a stumble back, the sword bites into the stones and the knee follows; the eclipse drops into the collar and gutters."""
    keys = [(0.0, {}, "s"), (0.09, REEL, "o"), (0.2, dict(REEL, pel=(26, 2, 7), sun=(-12, 2, 0)), "l"), (0.4, SWAY, "s"), (0.54, DROP, "i"), (0.64, LAND, "i"), (0.8, dict(KNEEL, pel=(10, 89, 0), sun=(-4, 6, 0)), "o"), (1.0, KNEEL, "s")]
    return clip(rig, "stagger", keys, {**full(1.0, (0.62, 1.0)), **stuck(1.0, 0.47, 1.0), "chips": pulse(1.0, (0.015, 0.08)), "crack": pulse(1.0, (0.55, 0.62)), "dust": pulse(1.0, (0.64, 0.7))}, nxt="stunned")


def _sway(t: float, s: dict) -> dict:
    q = 2 * math.pi * t / STUNNED_SEC
    s["pel"] = (10 + 2.4 * math.sin(q), 92 + 2.0 * math.sin(2 * q), 0); s["tor"] = -9 + 1.8 * math.sin(2 * q + 0.4); s["sun"] = (-5 + 4.0 * math.sin(q + 0.7), 11 + 2.4 * math.sin(2 * q + 0.9), 0)
    s["bw"] = -55 + 1.3 * math.sin(q); s["fa"] = (-20 + 1.6 * math.sin(q - 0.5), 6 + 2 * math.sin(q - 0.9), 58); s["cape"] = 9 + 1.6 * math.sin(2 * q - 0.8); s["rags"] = -14 + 3 * math.sin(2 * q - 1.4); s["talon"] = -22 + 3 * math.sin(2 * q - 1.8); s["w"] = -12 + 7 * math.sin(2 * q)
    return s


def stunned(rig) -> dict: return clip(rig, "stunned", [(0.0, KNEEL, "l"), (STUNNED_SEC, KNEEL, "l")], {**full(STUNNED_SEC, (0, STUNNED_SEC)), **stuck(STUNNED_SEC, 0, STUNNED_SEC)}, loop=True, tweak=_sway)


START = _sway(0.0, dict(KNEEL))


def hurt_stunned(rig) -> dict:
    jolt = dict(KNEEL, pel=(15, 86, 3), tor=2, sun=(-14, 6, 0), bw=-51, fa=(-30, -2, 48), cape=-4, rags=-26, talon=-34)
    return clip(rig, "hurt_stunned", [(0.0, START, "s"), (0.07, jolt, "o"), (0.14, dict(jolt, pel=(16, 88, 3), sun=(-6, 4, 0)), "l"), (0.28, dict(KNEEL, pel=(9, 94, -1), tor=-13, sun=(-8, 17, 0)), "s"), (0.42, START, "s")],
                {**full(0.42, (0, 0.42)), **stuck(0.42, 0, 0.42), "chips": pulse(0.42, (0.015, 0.08))}, nxt="stunned")


def recover(rig) -> dict:
    """The sun climbs out of the collar and catches fire again; he heaves himself up on the hilt, rips the sword free and levels it."""
    brace = dict(KNEEL, pel=(4, 94, -2), tor=-15, sun=(-7, 16, 0), bw=-57, cape=12)
    rise = {"kr": -1.0, "pel": (6, 30, 0), "tor": -6, "sun": (2, -10, 0), "tip": STAB, "bw": -48, "fa": (4, 4, 14), "cape": -8, "rags": -14, "talon": -18, "tab": 8, "lf": (-24, 0, 0), "rf": (6, 0, -4), "w": 14}
    rip = {"kr": -1.0, "pel": (10, 4, 2), "tor": 8, "sun": (-6, -8, 0), "hand": (10, -48), "bw": 24, "fa": (-18, -20, -14), "cape": -14, "rags": -22, "talon": -26, "tab": 12, "lf": (-20, 0, 0), "rf": (17, 0, 0), "w": 18}
    set_ = {"pel": (2, 11, -1), "tor": -6, "sun": (-3, 4, 0), "hand": (-4, 2), "bw": 3, "fa": (3, 5, 10), "cape": 6, "rags": 10, "talon": 13, "tab": -5, "lf": (-8, 0, 0), "rf": (4, 0, 0), "w": -5}
    return clip(rig, "recover", [(0.0, START, "s"), (0.14, brace, "s"), (0.36, rise, "o"), (0.44, dict(rise, pel=(8, 26, 1)), "s"), (0.56, rip, "o"), (0.72, set_, "s"), (0.95, {}, "s")],
                {**full(0.95, (0, 0.3)), **stuck(0.95, 0, 0.47), "crack": pulse(0.95, (0.45, 0.52))}, nxt="idle")


def defeated(rig) -> dict:
    """He falls on the sword; the claw goes up to the sun as if to hold it in its place, but the eclipse passes: it swells, closes on itself and is gone. What it wore, an empty suit
    of plate, sinks onto the hilt and burns to ash."""
    reach = dict(KNEEL, set="b", pel=(8, 86, 0), tor=-2, sun=(0, -2, 0), fa=(0, 0, 0), bw=-52, cape=-5, rags=-8, talon=-12, w=12)
    grip = dict(reach, pel=(8, 88, 0), tor=-4, fa=(-7, -9, -8))
    empty = dict(KNEEL, nosun=1, pel=(8, 93, 0), tor=-15, bw=-57, fa=(-14, 10, 62), cape=12, rags=-14, talon=-22, w=-20)
    still = dict(empty, pel=(8, 95, 0), tor=-19, fa=(-12, 14, 66), cape=15)
    d = DEATH_SEC
    keys = [(0.0, {}, "s"), (0.1, REEL, "o"), (0.24, dict(REEL, pel=(28, 3, 8), sun=(-12, 2, 0)), "l"), (0.5, DROP, "i"), (0.6, LAND, "i"), (0.8, dict(KNEEL, pel=(10, 89, 0)), "s"), (0.94, dict(KNEEL, pel=(9, 88, 0), fa=(-34, -26, 20)), "q"), (0.96, dict(reach, fa=(26, 34, 10)), "l"),
            (1.16, reach, "o"), (1.5, dict(grip, nosun=0), "s"), (1.52, dict(grip, nosun=1), "l"), (2.0, dict(grip, nosun=1, tor=-6, fa=(-3, -14, -16)), "s"), (2.1, dict(grip, nosun=1, tor=-8, fa=(24, 46, 10)), "i"), (2.12, dict(empty, pel=(8, 89, 0), tor=-9, fa=(-44, -26, 10)), "l"), (2.26, empty, "i"), (2.36, dict(empty, pel=(8, 91, 0), tor=-14), "o"), (2.6, still, "s"), (d, still, "l")]
    def shake(t: float, s: dict) -> dict:
        if 1.1 < t < 2.0: q = math.sin(t * 95) * min(1.0, (t - 1.1) / 0.3); s["tor"] += 0.7 * q; s["fa"] = (s["fa"][0], s["fa"][1] + 1.4 * q, s["fa"][2] - 2.0 * q)
        return s
    fx = {**full(d, (0.58, d)), "chips": pulse(d, (0.015, 0.08)), "crack": pulse(d, (0.5, 0.57)), "dust": pulse(d, (0.6, 0.66), (2.26, 2.32)), "sunout": pulse(d, (1.505, 1.57)),
          "smoke": pulse(d, (2.3, 3.0)), "fade": [[0.0, 0.0, "l"], [2.35, 0.0, "l"], [3.05, 1.0, "l"], [d, 1.0, "l"]]}
    fx["gutter"] = [[0.0, 0.0, "l"], [0.579, 0.0, "l"], [0.58, 1.0, "l"], [1.504, 1.0, "l"], [1.505, 0.0, "l"], [d, 0.0, "l"]]
    fx.update(stuck(d, 0.44, d)); fx["blazedown"] = fx["blazedown"][:-1] + [[2.05, 1.0, "l"], [2.051, 0.0, "l"], [d, 0.0, "l"]]   # the sword goes out with the sun
    q = lambda t: t if t <= 0.6 else round(0.6 + (t - 0.6) * (2.4 - 0.6) / (d - 0.6), 4)   # the owner wanted it quicker: 2.4 s
    inv = lambda t: t if t <= 0.6 else 0.6 + (t - 0.6) * (d - 0.6) / (2.4 - 0.6)
    return clip(rig, "defeated", [(q(k[0]), *k[1:]) for k in keys], {n: [[q(k[0]), *k[1:]] for k in ks] for n, ks in fx.items()}, tweak=lambda t, s: shake(inv(t), s))


def build(rig) -> dict: return {f.__name__: f(rig) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated)}


V = "res://assets/sprites/vfx/enemy_eclipsed_knight/"
META = {"loops": [{"param": "gutter", "sheet": V + "corona_low", "at": "sun", "loop": True, "level": True, "z": 8}, {"param": "sunout", "sheet": V + "sun_out", "at": "sun_place", "loop": False, "level": True, "z": 9},
                  {"param": "chips", "sheet": V + "chips", "at": "core", "loop": False, "level": True}, {"param": "dust", "sheet": V + "knee_dust", "at": "kneel", "loop": False, "level": True},
                  {"param": "crack", "sheet": V + "stab_crack", "at": "stab", "loop": False, "level": True}],
        "fx_points": {"sun_place": ["torso", [-4.0, -180.0]], "kneel": ["ground", [16.0, 6.0]], "stab": ["ground", [STAB[0] - 480.0, 6.0]]}}
