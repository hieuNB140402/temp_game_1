"""Winding the Light, 3 blows. He throws the hook over his head into the hero and leans back: light comes out on it, a whole skein. He goes away turning the scythe a full round, the skein winds on
the shaft, and at its end he yanks. Then he takes it over his shoulder and heaves with all of him, until it tears. Clock: 0 = the blow lands. Every clip runs 0.85 s up to its blow, so the
skein (drawn from the blade's own way, fx/skein.py) can be handed from one to the next."""
from azkarn_solve import clip, from_hit, hours, track

HOME = 561.6; D1, D2, D3 = 176, 372, 452; PRE = 0.85
PATH1 = [[-1.6, HOME], [-0.34, HOME], [-0.06, D1 + 14], [0.02, D1], [0.12, D1 - 4], [0.40, D2 - 24], [0.60, D2], [1.4, D2]]
PATH2 = [[-1.1, D2], [-0.74, D2 - 6], [-0.18, D3 - 44], [0.0, D3 - 34], [0.10, D3], [1.4, D3]]
PATH3 = [[-1.1, D3], [-0.30, D3 - 30], [-0.02, D3 - 46], [0.10, D3 - 62], [0.26, D3 - 56], [0.60, HOME]]
FRONT = {"scythe": 40, "arm_r": 41, "forearm_r": 42, "hand_r": 43, "pad_r": 44, "arm_l": 45, "forearm_l": 46, "hand_l": 47, "pad_l": 48}

LIFT = {"hip": (4, -2, 6), "tor": 10, "head": -14, "hr": (6, -24), "scy": -62, "slip": 10, "two": 0.8, "grip": -13, "leg": (12, 8), "far": -14}
RAISE = {"hip": (10, 4, 14), "tor": 22, "head": -28, "hr": (12, -34), "scy": -118, "slip": 14, "two": 1, "grip": -13, "ring": (-3, 0, 0), "leg": (30, 16), "far": -36, "robe": -10}
DEEP = dict(RAISE, hip=(13, 8, 17), tor=26, head=-32, scy=-104, hr=(14, -31))
THROW = {"hip": (-12, 2, -14), "tor": -14, "head": -6, "hr": (-16, -26), "scy": -176, "slip": 26, "two": 1, "grip": -12, "el": 1, "ring": (4, 0, 0), "leg": (40, 8), "far": 54, "robe": 24}
HOOK = {"hip": (-20, 12, -26), "tor": -28, "head": -12, "hr": (-32, -3), "scy": -224, "slip": 32, "two": 1, "grip": -10, "el": 1, "ring": (4, 0, 0), "leg": (42, 24), "far": 56, "robe": 14}
BITE = dict(HOOK, hip=(-21, 14, -27), scy=-232, hr=(-31, 0))
STRAIN = {"hip": (4, 7, 11), "tor": 11, "head": -22, "hr": (-25, -10), "scy": -215, "slip": 26, "two": 1, "grip": -11, "el": 1, "ring": (-2, 0, 0), "leg": (-22, 30), "far": -36, "robe": -8}
TAUT = dict(STRAIN, hip=(6, 9, 13), tor=13, head=-25, scy=-217, leg=(-26, 34))
UP = {"hip": (-2, -2, -4), "tor": -2, "head": -2, "hr": (-8, -34), "scy": -130, "slip": 14, "two": 1, "grip": -12, "ring": (0, 0, 0), "leg": (6, 10), "far": 24, "robe": 14}
DOWN = {"hip": (4, 9, 11), "tor": 17, "head": -16, "hr": (13, -4), "scy": -10, "slip": 10, "two": 1, "grip": -13, "ring": (0, 0, 0), "leg": (22, 24), "far": -24, "robe": -12}
UNDER = {"hip": (0, 11, 2), "tor": 5, "head": -14, "hr": (-6, -2), "scy": 72, "slip": 12, "two": 1, "grip": -12, "ring": (0, 0, 0), "leg": (6, 30), "far": 8}
YANK = {"hip": (9, 6, 21), "tor": 21, "head": -26, "hr": (-14, -14), "scy": 124, "slip": 14, "two": 1, "grip": -12, "el": 1, "ring": (-4, 0, 0), "leg": (-30, 26), "far": -48, "robe": -20, "core": 1.3}
HELD = dict(YANK, hip=(7, 8, 17), tor=17, scy=127, core=1.1)
SHOULDER = {"hip": (-9, 14, -15), "tor": -15, "head": 4, "hr": (-2, -16), "scy": -160, "slip": 6, "two": 1, "grip": -13, "el": 1, "ring": (3, 0, 0), "leg": (30, 40), "far": 52, "robe": 4}
SINK = dict(SHOULDER, hip=(-11, 17, -18), tor=-19, head=8, scy=-168, leg=(34, 46))
HEAVE = {"hip": (12, 3, 24), "tor": 27, "head": -14, "hr": (14, -24), "scy": -62, "slip": 20, "two": 1, "grip": -13, "ring": (-5, 0, 0), "leg": (-30, 8), "far": -50, "robe": -26, "core": 1.2}
SLAM = {"hip": (14, 13, 21), "tor": 27, "head": -23, "hr": (19, -1), "scy": 18, "slip": 20, "two": 1, "grip": -13, "ring": (-3, 0, 0), "leg": (32, 32), "far": -48, "robe": -14, "core": 1.6}


def build(rig, warn: list) -> dict:
    k1, h1 = from_hit([(-1.60, {}), (-1.34, LIFT, "s"), (-1.02, RAISE, "s"), (-0.36, DEEP, "s"), (-0.30, DEEP, "l"), (-0.09, THROW, "i"), (0.0, HOOK, "l"), (0.05, BITE, "o"), (0.13, BITE, "l"), (0.40, STRAIN, "s"), (0.60, TAUT, "o"), (1.2, TAUT, "l")])
    k2, h2 = from_hit([(-PRE, TAUT), (-0.72, dict(TAUT, hip=(3, 9, 9), scy=-211), "s"), (-0.50, UP, "i"), (-0.32, DOWN, "l"), (-0.16, UNDER, "l"), (0.0, YANK, "o"), (0.12, dict(YANK, hip=(11, 5, 24), tor=24), "o"), (0.34, HELD, "s"), (1.1, HELD, "l")])
    k3, h3 = from_hit([(-PRE, dict(HELD, scy=127 - 360)), (-0.42, SHOULDER, "s"), (-0.14, SINK, "s"), (-0.10, SINK, "l"), (0.0, HEAVE, "i"), (0.075, SLAM, "l"), (0.16, dict(SLAM, hip=(15, 16, 23)), "o"), (0.46, dict(SLAM, hip=(10, 9, 14), tor=17, core=1.8), "s"), (0.90, {}, "s")])
    a, b, c = -h1, -h2, -h3; z = dict(FRONT); tick = lambda o, *k: [(t - o, n) for t, n in k]
    return {"atk_wind_1": clip(rig, k1, {"eyes": track(a, (a, 0.0), (-1.0, 0.7), (0.0, 1.0), (1.2, 1.0))}, hit=h1, z=z, swap=hours((0, 0), *tick(a, (-1.02, 2), (-0.98, 4), (-0.94, 3), (0.0, 6), (0.03, 9), (0.06, 8)))),
            "atk_wind_2": clip(rig, k2, {"eyes": track(b, (b, 1.0), (1.1, 1.0))}, hit=h2, blend=0.0, z=z, swap=hours((0, 8), *tick(b, *[(-0.72 + 0.06 * i, 8 + 2 * i) for i in range(12)], (0.0, 34), (0.04, 32)))),
            "atk_wind_3": clip(rig, k3, {"eyes": track(c, (c, 1.0), (0.4, 1.0), (0.9, 0.0))}, hit=h3, blend=0.0, zt={n: [[0.0, h3 + 0.40, v]] for n, v in FRONT.items()},
                               swap=hours((0, 8), *tick(c, (-0.14, 7), (0.0, 12), (0.03, 18), (0.06, 24), (0.10, 30), (0.16, 34), (0.24, 36))))}


META = {}
