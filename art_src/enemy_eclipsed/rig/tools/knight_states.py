"""The Eclipsed Knight's states: hurt, the stagger set and defeated (specs solved per frame by knight_pose.py).
FX params: chips (plate splinters and embers off the chest), dust (his knee), crack (the point of the sword in the stones), gutter (the sun burning low), sunout (it closes for good)."""
import math

from knight_pose import clip, pulse

STUNNED_SEC = 2.4
SWALLOW, SUN_HOLD = 1.36, (10.0, -312.0)   # the death: when the eclipse begins to eat him (fx/swallow.py is painted from this pose), and where it hangs, from the ground point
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
    """The blow folds him: the chest is thrown back over the hips, the sword arm flies up, the front foot leaves the stones; the sun, that hangs on nothing, stays where it was and is then snapped
    after him past its place; both heels plough the stones, he sinks deep into the knees, the sword's point comes down and he shoves himself back up."""
    hit = {"pel": (22, -2, 7), "tor": 19, "sun": (-30, 10, 0), "hand": (34, -44), "bw": 40, "fa": (-28, -34, -26), "cape": -20, "rags": -32, "talon": -36, "tab": 22, "lf": (10, -16, -14), "rf": (18, 0, 0), "pau": 14, "w": 26}
    fly = dict(hit, pel=(34, 2, 8), tor=22, sun=(-22, 6, 0), hand=(40, -52), bw=48, lf=(22, -12, -10), rf=(30, 0, 0), cape=-24, rags=-38)
    skid = {"pel": (42, 20, 1), "tor": 4, "sun": (20, -16, 0), "hand": (32, -14), "bw": 14, "fa": (-4, 14, 22), "cape": 8, "rags": 16, "talon": 22, "tab": -12, "lf": (32, 0, 0), "rf": (42, 0, 0), "pau": -5, "w": -16}
    sink = {"pel": (34, 26, -3), "tor": -13, "sun": (4, 8, 0), "hand": (14, 6), "bw": -4, "fa": (8, 12, 20), "cape": 12, "rags": 20, "talon": 24, "tab": -8, "lf": (24, 0, 0), "rf": (36, 0, 0), "w": -8}
    push = {"pel": (10, 6, 0), "tor": -7, "sun": (-6, 2, 0), "bw": -2, "fa": (3, 4, 8), "cape": -4, "rags": -6, "talon": -8, "tab": 4, "lf": (4, 0, 0), "rf": (10, 0, 0), "w": 5}
    return clip(rig, "hurt", [(0.0, {}, "s"), (0.05, hit, "o"), (0.11, fly, "l"), (0.21, skid, "o"), (0.31, sink, "s"), (0.46, push, "s"), (0.58, {}, "s")], {"chips": pulse(0.58, (0.015, 0.08)), "skid": pulse(0.58, (0.13, 0.19))})


REEL = {"pel": (26, -4, 9), "tor": 23, "sun": (-34, 10, 0), "hand": (38, -58), "bw": 62, "fa": (-34, -44, -30), "cape": -22, "rags": -36, "talon": -40, "tab": 24, "lf": (12, -20, -16), "rf": (18, 0, 0), "pau": 15, "w": 28}
SWAY = {"pel": (46, 8, 4), "tor": 12, "sun": (22, -20, 0), "hand": (36, -70), "bw": 40, "fa": (-14, -14, 4), "cape": 8, "rags": 14, "talon": 18, "tab": -12, "lf": (34, 0, 0), "rf": (62, 0, 0), "w": -14}
HEAVE = {"kr": -1.0, "short": 0, "pel": (30, 22, -1), "tor": 7, "sun": (10, -22, 0), "tip": (STAB[0] + 6, STAB[1] - 96), "bw": -44, "fa": (-20, -20, 12), "cape": -12, "rags": -20, "talon": -24, "tab": 8, "lf": (0, -10, -6), "rf": (40, -3, -8), "w": 14}
DROP = {"kr": -1.0, "short": 0, "pel": (14, 60, -3), "tor": -16, "sun": (6, -26, 0), "tip": STAB, "bw": -50, "fa": (-4, 14, 34), "cape": -14, "rags": -24, "talon": -28, "tab": 6, "lf": (-22, 0, 0), "rf": (8, -3, -8), "w": 16}
LAND = dict(KNEEL, pel=(5, 98, -2), tor=-19, sun=(-12, 30, 0), cape=0, rags=6, talon=10, fa=(-12, 14, 66))


def stagger(rig) -> dict:
    """His guard breaks: flung open, two heels ploughing, he hangs a moment off his balance; heaves the greatsword up and drives it into the stones with all that is left, the knee crashes down after it;
    the eclipse drops into the collar like a stone into a well and gutters."""
    keys = [(0.0, {}, "s"), (0.06, REEL, "o"), (0.14, dict(REEL, pel=(36, 0, 9), sun=(-22, 4, 0), hand=(42, -66)), "l"), (0.3, SWAY, "s"), (0.42, HEAVE, "s"), (0.47, dict(HEAVE, pel=(32, 20, 0), tor=9), "o"), (0.53, DROP, "i"), (0.6, LAND, "i"),
            (0.74, dict(KNEEL, pel=(12, 86, 1), tor=-5, sun=(-1, 0, 0)), "o"), (0.88, dict(KNEEL, pel=(9, 94, 0), tor=-11, sun=(-7, 14, 0)), "s"), (1.0, KNEEL, "s")]
    return clip(rig, "stagger", keys, {**full(1.0, (0.58, 1.0)), **stuck(1.0, 0.45, 1.0), "chips": pulse(1.0, (0.015, 0.08)), "skid": pulse(1.0, (0.12, 0.18)), "crack": pulse(1.0, (0.53, 0.6)), "dust": pulse(1.0, (0.6, 0.66))}, nxt="stunned")


def _sway(t: float, s: dict) -> dict:
    q = 2 * math.pi * t / STUNNED_SEC
    s["pel"] = (10 + 2.4 * math.sin(q), 92 + 2.0 * math.sin(2 * q), 0); s["tor"] = -9 + 1.8 * math.sin(2 * q + 0.4); s["sun"] = (-5 + 4.0 * math.sin(q + 0.7), 11 + 2.4 * math.sin(2 * q + 0.9), 0)
    s["bw"] = -55 + 1.3 * math.sin(q); s["fa"] = (-20 + 1.6 * math.sin(q - 0.5), 6 + 2 * math.sin(q - 0.9), 58); s["cape"] = 9 + 1.6 * math.sin(2 * q - 0.8); s["rags"] = -14 + 3 * math.sin(2 * q - 1.4); s["talon"] = -22 + 3 * math.sin(2 * q - 1.8); s["w"] = -12 + 7 * math.sin(2 * q)
    return s


def stunned(rig) -> dict: return clip(rig, "stunned", [(0.0, KNEEL, "l"), (STUNNED_SEC, KNEEL, "l")], {**full(STUNNED_SEC, (0, STUNNED_SEC)), **stuck(STUNNED_SEC, 0, STUNNED_SEC)}, loop=True, tweak=_sway)


START = _sway(0.0, dict(KNEEL))


def hurt_stunned(rig) -> dict:
    jolt = dict(KNEEL, pel=(20, 80, 5), tor=9, sun=(-26, 4, 0), bw=-46, fa=(-40, -10, 36), cape=-14, rags=-38, talon=-46, pau=10)
    return clip(rig, "hurt_stunned", [(0.0, START, "s"), (0.05, jolt, "o"), (0.11, dict(jolt, pel=(23, 81, 5), sun=(-14, 2, 0)), "l"), (0.25, dict(KNEEL, pel=(6, 97, -2), tor=-17, sun=(-2, 24, 0), cape=14, rags=2), "s"), (0.42, START, "s")],
                {**full(0.42, (0, 0.42)), **stuck(0.42, 0, 0.42), "chips": pulse(0.42, (0.015, 0.08))}, nxt="stunned")


def recover(rig) -> dict:
    """The collar draws the light of the place in; the sun climbs out of it and catches fire again. He gathers himself low over the hilt, drives up with both legs and tears the greatsword out of the stones:
    it flies up past his shoulder with the splinters after it, its weight takes him back a step; he brings it down and its point strikes the stones: on guard."""
    brace = dict(KNEEL, pel=(2, 98, -3), tor=-20, sun=(-10, 24, 0), bw=-60, cape=15, rags=-4, talon=-12, fa=(-10, 14, 66))
    lift = dict(KNEEL, pel=(6, 88, -1), tor=-12, sun=(2, -16, 0), cape=2, rags=-22, talon=-30)
    rise = {"kr": -1.0, "pel": (4, 34, -2), "tor": -15, "sun": (4, -14, 0), "tip": STAB, "bw": -50, "fa": (6, 10, 24), "cape": -10, "rags": -18, "talon": -22, "tab": 8, "lf": (-24, 0, 0), "rf": (0, 0, -4), "w": 14}
    rip = {"kr": -1.0, "pel": (20, -4, 6), "tor": 17, "sun": (-20, -6, 0), "hand": (18, -92), "bw": 78, "fa": (-30, -34, -20), "cape": -22, "rags": -34, "talon": -38, "tab": 18, "lf": (-16, -6, -8), "rf": (24, 0, 0), "pau": 12, "w": 26}
    over = dict(rip, pel=(28, 4, 5), tor=13, sun=(-4, -14, 0), hand=(22, -86), bw=84, lf=(-8, 0, 0), rf=(30, 0, 0), cape=-8, rags=-12)
    set_ = {"pel": (2, 20, -3), "tor": -13, "sun": (-6, 10, 0), "hand": (-2, -6), "bw": 1, "fa": (7, 12, 20), "cape": 12, "rags": 20, "talon": 24, "tab": -9, "lf": (-6, 0, 0), "rf": (6, 0, 0), "w": -10}
    return clip(rig, "recover", [(0.0, START, "s"), (0.12, brace, "s"), (0.23, lift, "o"), (0.37, rise, "s"), (0.42, dict(rise, pel=(2, 38, -3), tor=-18), "s"), (0.5, rip, "o"), (0.6, over, "s"), (0.7, set_, "i"), (0.8, dict(set_, pel=(3, 8, -1), tor=-5, bw=0, hand=(0, 2)), "o"), (0.95, {}, "s")],
                {**full(0.95, (0, 0.24)), **stuck(0.95, 0, 0.44), "relit": pulse(0.95, (0.04, 0.12)), "rip": pulse(0.95, (0.44, 0.5)), "settle": pulse(0.95, (0.7, 0.76))}, nxt="idle")


def defeated(rig) -> dict:
    """He falls on the sword as when he staggers, but the claw goes up to the sun to hold it in its place. The eclipse passes all the same, and it takes him along: it swells over him, tears him off his knee
    by the claw and the cloak, and winds him in, plate, bone and at the last the greatsword out of the stones; then it closes on itself, and a last bead snaps out."""
    d = 2.4; g = SWALLOW
    wind = dict(KNEEL, pel=(9, 90, 0), tor=-13, sun=(-6, 12, 0), fa=(-36, -30, 18), cape=12, rags=-6)
    reach = dict(KNEEL, set="b", pel=(8, 80, 1), tor=3, sun=(0, -4, 0), fa=(-2, 4, 0), bw=-50, cape=-8, rags=-14, talon=-18, w=12)
    grip = dict(reach, nosun=1, pel=(8, 82, 1), tor=4, fa=(-7, -6, -10), cape=-16, rags=-24, talon=-28)
    drag = dict(grip, pel=(4, 50, 4), tor=2, bw=-46, fa=(-16, -8, -22), cape=-46, rags=-58, talon=-62, tab=-34, pau=-18, w=40, rf=(-9, -8, -18))
    keys = [(0.0, {}, "s"), (0.06, REEL, "o"), (0.14, dict(REEL, pel=(36, 0, 9), sun=(-22, 4, 0), hand=(42, -66)), "l"), (0.25, SWAY, "s"), (0.35, HEAVE, "s"), (0.44, DROP, "i"), (0.51, LAND, "i"), (0.61, dict(KNEEL, pel=(12, 87, 1), tor=-6, sun=(-1, 2, 0)), "o"),
            (0.7, wind, "s"), (0.705, dict(reach, pel=(9, 90, 0), tor=-13, fa=(30, 38, 10)), "l"), (0.84, reach, "o"), (0.945, dict(reach, tor=5), "s"), (0.95, dict(grip, fa=(-2, 4, 0)), "l"), (1.08, grip, "s"), (g, drag, "i"), (g + 0.002, dict(drag, gone=1), "l"), (d, dict(drag, gone=1), "l")]
    def shake(t: float, s: dict) -> dict:
        if 0.9 < t < g: q = math.sin(t * 118) * min(1.0, (t - 0.9) / 0.4); s["tor"] += 1.0 * q; s["fa"] = (s["fa"][0], s["fa"][1] + 1.6 * q, s["fa"][2] - 2.2 * q); s["pel"] = (s["pel"][0] + 1.6 * q, *s["pel"][1:])
        return s
    fx = {**full(d, (0.49, d)), "chips": pulse(d, (0.015, 0.08)), "skid": pulse(d, (0.12, 0.18)), "crack": pulse(d, (0.44, 0.51)), "dust": pulse(d, (0.51, 0.57)), "sunout": pulse(d, (0.95, 1.01)), "swallow": pulse(d, (g, g + 0.06))}
    fx["gutter"] = [[0.0, 0.0, "l"], [0.489, 0.0, "l"], [0.49, 1.0, "l"], [0.949, 1.0, "l"], [0.95, 0.0, "l"], [d, 0.0, "l"]]
    fx.update(stuck(d, 0.37, d)); fx["blazedown"] = fx["blazedown"][:-1] + [[g, 1.0, "l"], [g + 0.001, 0.0, "l"], [d, 0.0, "l"]]
    return clip(rig, "defeated", keys, fx, tweak=shake)


def build(rig) -> dict: return {f.__name__: f(rig) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated)}


V = "res://assets/sprites/vfx/enemy_eclipsed_knight/"
META = {"loops": [{"param": "gutter", "sheet": V + "corona_low", "at": "sun", "loop": True, "level": True, "z": 8}, {"param": "sunout", "sheet": V + "sun_out", "at": "sun_hold", "loop": False, "level": True, "z": 9}, {"param": "swallow", "sheet": V + "swallow", "at": "sun_hold", "loop": False, "level": True},
                  {"param": "chips", "sheet": V + "chips", "at": "core", "loop": False, "level": True}, {"param": "dust", "sheet": V + "knee_dust", "at": "kneel", "loop": False, "level": True},
                  {"param": "skid", "sheet": V + "heel_skid", "at": "heels", "loop": False, "level": True},
                  {"param": "relit", "sheet": V + "sun_relit", "at": "sun", "loop": False, "level": True, "z": 7}, {"param": "rip", "sheet": V + "rip_stones", "at": "stab", "loop": False, "level": True},
                  {"param": "settle", "sheet": V + "knee_dust", "at": "plant", "loop": False, "level": True},
                  {"param": "crack", "sheet": V + "stab_crack", "at": "stab", "loop": False, "level": True}],
        "fx_points": {"sun_hold": ["ground", list(SUN_HOLD)], "plant": ["ground", [-240.0, 6.0]], "heels": ["ground", [30.0, 6.0]], "kneel": ["ground", [16.0, 6.0]], "stab": ["ground", [STAB[0] - 480.0, 6.0]]}}
