"""A Missed Beat, 2 blows. He winds up at home, lower and lower, while the clock strikes. Between two strokes a beat is missing: he already stands behind the hero with his back to him, and only a
red thread hangs where the blade went. Then it opens. The scythe still lies in front of the hero; he throws his whole body forward and drags it home through him. Clock: 0 = the blow lands."""
from azkarn_solve import clip, from_hit, hours, ramp, track

HOME, BACK = 561.6, -124; GONE, LEFT, BACKIN = -0.54, 0.19, 0.42      # BACKIN: the coal at home has run together, he is in it
PATH1 = [[-1.6, HOME], [GONE + 0.024, HOME], [GONE + 0.025, BACK], [1.4, BACK]]
PATH2 = [[-1.1, BACK], [-0.12, BACK + 6], [0.05, BACK - 16], [LEFT + 0.04, BACK - 34], [LEFT + 0.041, HOME]]
FRONT = {"scythe": 40, "arm_r": 41, "forearm_r": 42, "hand_r": 43, "pad_r": 44, "arm_l": 45, "forearm_l": 46, "hand_l": 47, "pad_l": 48}

LIFT = {"hip": (2, -3, 3), "tor": 7, "head": -10, "hr": (2, -16), "scy": -30, "slip": 8, "two": 0.7, "grip": -13, "ring": (0, 0, 0), "leg": (8, 8), "far": -8}
COIL = {"hip": (9, 11, 12), "tor": 20, "head": -26, "hr": (8, -10), "scy": -8, "slip": 12, "two": 1, "grip": -13, "ring": (-2, 0, 0), "leg": (28, 26), "far": -34, "robe": -10, "pad": 8}
PRESS = {"hip": (12, 15, 15), "tor": 25, "head": -31, "hr": (12, -4), "scy": 6, "slip": 10, "two": 1, "grip": -13, "ring": (-2, 0, 0), "leg": (36, 32), "far": -42, "robe": -14, "pad": 9}
CAME = {"hip": (-19, 15, -26), "tor": -24, "head": 16, "hr": (16, -3), "scy": -40, "slip": 4, "hl": (-14, -8), "ring": (4, 0, 0), "leg": (46, 8), "far": 62, "robe": 34}
STAND = {"hip": (-13, 12, -17), "tor": -15, "head": 9, "hr": (19, -7), "scy": -45, "slip": 4, "hl": (-6, 2), "ring": (2, 0, 0), "leg": (33, 18), "far": 50, "robe": 6}
STILL = dict(STAND, hip=(-12, 11, -15), head=13, hr=(19, -8))
JOLT = dict(STAND, hip=(-14, 13, -19), head=2, scy=-41, core=1.35)
DIG = {"hip": (-3, 17, -4), "tor": -2, "head": 20, "hr": (20, -4), "scy": -39, "slip": 4, "two": 1, "grip": -12, "ring": (1, 0, 0), "leg": (18, 42), "far": 36, "robe": 2}
DRAG = {"hip": (-17, 15, -22), "tor": -21, "head": 4, "hr": (-4, 0), "scy": -40, "slip": -6, "two": 1, "grip": -12, "ring": (4, 0, 0), "leg": (42, 12), "far": 60, "robe": 28}
RIP = {"hip": (-22, 9, -28), "tor": -26, "head": 0, "hr": (-5, -19), "scy": -92, "slip": 20, "two": 1, "grip": -12, "el": 1, "ring": (6, 0, 0), "leg": (48, 4), "far": 62, "robe": 34}
OVER = {"hip": (-22, 9, -30), "tor": -28, "head": -4, "hr": (-26, -8), "scy": -200, "slip": 24, "two": 1, "grip": -10, "el": 1, "ring": (5, 0, 0), "leg": (46, 14), "far": 58, "robe": 24}
END = {"hip": (-22, 14, -28), "tor": -28, "head": -12, "hr": (-26, 9), "scy": -242, "slip": 24, "two": 1, "grip": -10, "el": 1, "ring": (3, 0, 0), "leg": (40, 28), "far": 56, "robe": 10}
HOME_ = {"hip": (6, 6, 8), "tor": 12, "head": -10, "hr": (6, -8), "scy": -372, "slip": 6, "ring": (0, 0, 0), "leg": (12, 14), "far": -14, "robe": -8, "core": 1.3}

NOWHERE = dict(HOME_, hip=(300, 6, 8))      # out of his picture


def build(rig, warn: list) -> dict:
    k1, h1 = from_hit([(-1.60, {}), (-1.38, LIFT, "s"), (-1.08, COIL, "i"), (-0.98, dict(COIL, hip=(9, 9, 12)), "o"), (GONE - 0.02, PRESS, "s"), (GONE, PRESS, "l"), (GONE + 0.001, NOWHERE, "l"), (GONE + 0.05, NOWHERE, "l"), (GONE + 0.051, CAME, "l"), (GONE + 0.16, STAND, "o"), (-0.03, STILL, "l"), (0.02, JOLT, "l"),
                       (0.26, STAND, "o"), (1.0, STILL, "l")])
    k2, h2 = from_hit([(-0.62, STILL), (-0.24, DIG, "s"), (-0.12, dict(DIG, hip=(-2, 18, -3)), "l"), (0.02, DRAG, "i"), (0.07, RIP, "l"), (0.135, OVER, "l"), (LEFT, dict(END, scy=-226), "l"), (LEFT + 0.001, NOWHERE, "l"), (BACKIN, NOWHERE, "l"), (BACKIN + 0.001, HOME_, "l"),
                       (BACKIN + 0.42, {"scy": -360}, "o")])
    a, b = -h1, -h2; z = dict(FRONT); tick = lambda o, *k: [(t - o, n) for t, n in k]
    return {"atk_miss_1": clip(rig, k1, {"eyes": track(a, (a, 0.0), (-1.0, 0.7), (GONE, 1.0), (1.0, 1.0))}, hit=h1, z=z,
                               swap=hours((0, 0), *tick(a, (-1.08, 3), (-1.04, 5), (-1.0, 4), (GONE, 8), (0.0, 9), (0.03, 13), (0.06, 12)))),
            "atk_miss_2": clip(rig, k2, {"eyes": track(b, (b, 1.0), (0.3, 1.0), (0.9, 0.0))}, hit=h2, blend=0.0, zt={n: [[0.0, h2 + LEFT, v]] for n, v in FRONT.items()}, swap=hours((0, 12), *tick(b, (-0.24, 11), (-0.15, 10), (0.0, 14), (0.03, 18), (0.06, 22), (0.10, 24))))}


META = {}
