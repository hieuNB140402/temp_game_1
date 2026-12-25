"""The Lamps, 4 blows. He opens his chest and lets out four of the lights he has reaped; they hang round the hero in little iron cages. The room goes dark and he goes into it. Where a lamp goes out,
the scythe comes out of that dark (drawn by fx/lamps.py: he is not in his own picture then). With the last one he stands right before the hero, bent low, and reaps upwards with his whole body;
the four lights get away. Clock: 0 = the blow lands."""
from azkarn_solve import clip, from_hit, hours, track

HOME = 561.6; NEAR = 214; GAPS = (0.0, 1.0, 1.85, 3.45); GONE, HERE = -1.05, -0.34      # GONE: on the first blow's clock; HERE: on the last one's
PATH4 = [[-0.62, HOME], [-0.55, HOME], [-0.549, NEAR + 26], [-0.14, NEAR + 30], [0.0, NEAR - 8], [0.12, NEAR - 26], [0.44, NEAR - 20], [0.86, HOME]]
FRONT = {"scythe": 40, "arm_r": 41, "forearm_r": 42, "hand_r": 43, "pad_r": 44, "arm_l": 45, "forearm_l": 46, "hand_l": 47, "pad_l": 48}

HOLD = {"hip": (-1, 5, -4), "tor": -4, "head": -4, "hr": (6, -6), "scy": -6, "slip": 4, "hl": (6, -4), "ring": (0, 0, 0), "leg": (8, 8), "far": 6, "core": 1.5}
GIVE = {"hip": (3, -3, 6), "tor": 9, "head": -18, "hr": (8, -10), "scy": -10, "slip": 4, "hl": (-26, -20), "al": (0, 0, -30), "ring": (-1, 0, 0), "leg": (6, 6), "far": -10, "core": 2.0}
BOW = {"hip": (0, 6, -3), "tor": -5, "head": 6, "hr": (6, -5), "scy": -4, "slip": 4, "hl": (-14, -4), "ring": (0, 0, 0), "leg": (12, 12), "far": 8, "core": .8}
LOW = {"hip": (12, 17, 12), "tor": 20, "head": -30, "hr": (16, 2), "scy": 22, "slip": 14, "two": 1, "grip": -13, "ring": (-3, 0, 0), "leg": (40, 34), "far": -44, "robe": -12, "core": 1.3}
LOWER = dict(LOW, hip=(15, 20, 16), tor=25, head=-36, scy=10, hr=(18, 5))
UNDER = {"hip": (-4, 14, -4), "tor": -6, "head": -10, "hr": (-6, 6), "scy": 78, "slip": 22, "two": 1, "grip": -12, "ring": (2, 0, 0), "leg": (34, 26), "far": 34, "robe": 6, "core": 1.5}
REAP = {"hip": (-18, 4, -18), "tor": -22, "head": -4, "hr": (-30, -8), "scy": 128, "slip": 30, "two": 1, "grip": -8, "el": 1, "ring": (5, 0, 0), "leg": (40, 16), "far": 56, "robe": 24, "core": 1.7}
ROSE = {"hip": (-12, -10, 2), "tor": 2, "head": 14, "hr": (-14, -42), "scy": 224, "slip": 28, "two": 1, "grip": -10, "el": 1, "ring": (2, 0, 0), "leg": (22, -6), "far": 44, "robe": 36, "core": 1.7}
OVER = dict(ROSE, hip=(-9, -13, 7), tor=8, head=18, scy=250, hr=(-8, -44), robe=22)
BACK = {"hip": (4, 5, 6), "tor": 8, "head": -10, "hr": (6, -10), "scy": 352, "slip": 6, "ring": (0, 0, 0), "leg": (10, 10), "far": -10, "robe": -8}
NOWHERE = {"hip": (300, 6, 8), "scy": 0}


def build(rig, warn: list) -> dict:
    k1, h1 = from_hit([(-2.60, {}), (-2.34, HOLD, "s"), (-2.20, HOLD, "l"), (-2.04, GIVE, "i"), (-1.60, dict(GIVE, hip=(4, -4, 7), hl=(-28, -23)), "l"), (GONE - .10, BOW, "s"), (GONE, dict(BOW, hip=(0, 8, -4)), "l"), (GONE + .001, NOWHERE, "l"), (1.2, NOWHERE, "l")])
    hold, hh = from_hit([(-0.62, NOWHERE), (1.2, NOWHERE, "l")]); far = dict(NOWHERE, scy=LOW["scy"])
    k4, h4 = from_hit([(-0.62, far), (HERE - .001, far, "l"), (HERE, LOW, "l"), (-0.13, LOWER, "s"), (-0.05, UNDER, "i"), (0.0, REAP, "l"), (0.06, ROSE, "l"), (0.16, OVER, "o"), (0.40, dict(OVER, hip=(-7, -10, 6)), "s"), (0.70, BACK, "s"), (1.0, {"scy": 360}, "s")])
    tick = lambda o, *k: [(t - o, n) for t, n in k]
    return {"atk_lamps_1": clip(rig, k1, {"eyes": track(-h1, (-h1, 0.0), (-2.0, 1.0), (1.2, 1.0))}, hit=h1, swap=hours((0, 0), *tick(-h1, (-2.04, 2), (-2.0, 4), (-1.96, 3)))),
            "atk_lamps_2": clip(rig, hold, {}, hit=hh, blend=0.0), "atk_lamps_3": clip(rig, hold, {}, hit=hh, blend=0.0),
            "atk_lamps_4": clip(rig, k4, {"eyes": track(-h4, (-h4, 1.0), (0.4, 1.0), (0.9, 0.0))}, hit=h4, blend=0.0, zt={n: [[0.0, h4 + 0.40, v]] for n, v in FRONT.items()}, swap=hours((0, 3), *tick(-h4, (-0.05, 6), (0.0, 12), (0.04, 20), (0.08, 28), (0.14, 34), (0.22, 36))))}


META = {}
