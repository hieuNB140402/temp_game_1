"""The Frozen Hour, 4 blows. He is there at once and cuts four times, at nothing: the cuts stay hanging in the air round the hero, and go cold. He leaps back and stands quite still with an open
hand. Then he makes a fist, and time goes on: they fall, one after another; for the last and largest he throws his whole body down. Clock: 0 = the blow lands."""
from azkarn_solve import clip, from_hit, hours, track

HOME = 561.6; NEAR, FAR = 236, 470; LAY = (-2.02, -1.76, -1.48, -1.12); GAPS = (0.0, 0.65, 1.20, 2.50)      # when each cut is laid, and when it falls, on the first blow's clock
PATH1 = [[-2.55, HOME], [-2.20, HOME], [-2.06, NEAR + 20], [-1.98, NEAR], [-1.60, NEAR - 10], [-1.44, NEAR - 26], [-1.30, NEAR - 20], [-1.02, FAR - 30], [-0.86, FAR], [1.4, FAR]]
FRONT = {"scythe": 40, "arm_r": 41, "forearm_r": 42, "hand_r": 43, "pad_r": 44, "arm_l": 45, "forearm_l": 46, "hand_l": 47, "pad_l": 48}

COIL = {"hip": (9, 11, 12), "tor": 20, "head": -26, "hr": (8, -10), "scy": -8, "slip": 12, "two": 1, "grip": -13, "ring": (-2, 0, 0), "leg": (28, 26), "far": -34, "robe": -10}
S1 = {"hip": (-14, 8, -14), "tor": -20, "head": -4, "hr": (-29, -8), "scy": 122, "slip": 28, "two": 1, "grip": -8, "el": 1, "ring": (4, 1, 0), "leg": (34, 20), "far": 44, "robe": 14}
S1B = dict(S1, hip=(-15, 7, -16), scy=146, hr=(-30, -14))
S2 = {"hip": (-6, 3, 6), "tor": 14, "head": -18, "hr": (6, -26), "scy": -66, "slip": 22, "two": 1, "grip": -13, "ring": (-3, 0, 0), "leg": (-18, 18), "far": -34, "robe": -18}
S2B = dict(S2, hip=(-4, 4, 9), tor=19, head=-24, scy=-92, hr=(9, -30))
S3 = {"hip": (-18, 10, -24), "tor": -26, "head": -12, "hr": (-30, -2), "scy": -226, "slip": 30, "two": 1, "grip": -10, "el": 1, "ring": (4, 0, 0), "leg": (42, 22), "far": 54, "robe": 14}
S3B = dict(S3, hip=(-20, 13, -27), scy=-250, hr=(-28, 4))
S4 = {"hip": (2, -6, -6), "tor": -6, "head": 6, "hr": (-10, -36), "scy": -452, "slip": 26, "two": 1, "grip": -12, "el": 1, "ring": (2, 0, 0), "leg": (24, 16), "far": 40, "robe": 24}
LAND = {"hip": (4, 9, 8), "tor": 10, "head": -14, "hr": (8, -10), "scy": -368, "slip": 6, "ring": (-1, 0, 0), "leg": (10, 24), "far": -14, "robe": -10}
STILL = {"hip": (2, 0, 3), "tor": 4, "head": -16, "hr": (8, -10), "scy": -368, "slip": 4, "hl": (-24, -26), "al": (0, 0, -30), "ring": (0, 0, 0), "leg": (4, 4), "far": -6}
OPEN = dict(STILL, hip=(3, -1, 5), tor=6, hl=(-26, -29))
FIST = {"hip": (-3, 5, -7), "tor": -8, "head": -6, "hr": (8, -8), "scy": -366, "slip": 4, "hl": (-8, -14), "al": (0, 0, 40), "ring": (0, 0, 0), "leg": (12, 10), "far": 14, "core": 1.5}
AGAIN = dict(FIST, hip=(1, 2, 0), tor=0, head=-12, hl=(-19, -23), al=(0, 0, 0), core=1.1)
HIGH = {"hip": (8, -5, 12), "tor": 16, "head": -24, "hr": (6, -14), "scy": -362, "slip": 6, "hl": (-6, -46), "ring": (-2, 0, 0), "leg": (20, 8), "far": -24, "robe": -8}
HIGHER = dict(HIGH, hip=(10, -7, 15), tor=20, head=-29, hl=(-2, -49))
DOWN = {"hip": (-14, 14, -22), "tor": -26, "head": -6, "hr": (12, -2), "scy": -374, "slip": 8, "hl": (-24, 14), "ring": (4, 0, 0), "leg": (44, 26), "far": 58, "robe": 20, "core": 1.7}


def build(rig, warn: list) -> dict:
    a0, a1, a2, a3 = LAY
    k1, h1 = from_hit([(-2.50, {}), (-2.26, COIL, "s"), (-2.18, dict(COIL, hip=(11, 13, 14)), "l"), (a0 - .05, dict(COIL, hip=(-4, 9, -6), scy=20), "i"), (a0 + .05, S1, "l"), (a0 + .13, S1B, "o"), (a1 - .07, dict(S1B, tor=-10), "s"), (a1 + .05, S2, "l"), (a1 + .13, S2B, "o"),
                       (a2 - .07, dict(S2B, hip=(-6, 2, 4)), "s"), (a2 + .05, S3, "l"), (a2 + .13, S3B, "o"), (a3 - .10, dict(S3B, hip=(-8, 6, -10), tor=-14, hr=(-14, -18), slip=6, scy=-296), "i"), (a3 + .06, S4, "l"), (a3 + .16, dict(S4, scy=-476, hip=(3, -8, -4)), "o"),
                       (a3 + .36, LAND, "s"), (-0.62, STILL, "s"), (-0.26, OPEN, "l"), (-0.17, FIST, "i"), (0.0, dict(FIST, hip=(-4, 6, -9)), "l"), (0.8, FIST, "l")])
    k2, h2 = from_hit([(-0.50, FIST), (-0.26, AGAIN, "s"), (-0.17, FIST, "i"), (0.0, dict(FIST, hip=(-5, 6, -10)), "l"), (0.8, FIST, "l")])
    k3, h3 = from_hit([(-0.45, FIST), (-0.25, dict(AGAIN, hl=(-21, -18)), "s"), (-0.16, dict(FIST, hl=(-4, -9)), "i"), (0.0, dict(FIST, hip=(-6, 7, -12), hl=(-4, -9)), "l"), (0.8, FIST, "l")])
    k4, h4 = from_hit([(-1.05, FIST), (-0.62, HIGH, "s"), (-0.26, HIGHER, "l"), (-0.10, DOWN, "i"), (0.0, dict(DOWN, hip=(-15, 16, -24)), "l"), (0.20, dict(DOWN, core=2.0), "l"), (0.44, dict(DOWN, hip=(-8, 9, -12), tor=-14, hl=(-12, 6)), "s"), (0.90, {"scy": -360}, "s")])
    tick = lambda o, *k: [(t - o, n) for t, n in k]; e = lambda h, *k: {"eyes": track(-h, (-h, k[0]), *k[1:])}
    run = [(-2.2 + .05 * i, i) for i in range(22)]
    return {"atk_frost_1": clip(rig, k1, e(h1, 0.0, (-2.1, 1.0), (0.8, 1.0)), hit=h1, zt={n: [[0.0, h1 - 0.86, v]] for n, v in FRONT.items()}, swap=hours((0, 0), *tick(-h1, *run, (-0.17, 23), (-0.13, 25), (-0.09, 24)))),
            "atk_frost_2": clip(rig, k2, e(h2, 1.0, (0.8, 1.0)), hit=h2, blend=0.0, swap=hours((0, 0), *tick(-h2, (-0.17, 3), (-0.13, 5), (-0.09, 4)))),
            "atk_frost_3": clip(rig, k3, e(h3, 1.0, (0.8, 1.0)), hit=h3, blend=0.0, swap=hours((0, 4), *tick(-h3, (-0.16, 7), (-0.12, 9), (-0.08, 8)))),
            "atk_frost_4": clip(rig, k4, e(h4, 1.0, (0.4, 1.0), (0.9, 0.0)), hit=h4, blend=0.0, swap=hours((0, 8), *tick(-h4, (-0.10, 14), (-0.06, 20), (-0.02, 26), (0.02, 32), (0.06, 36))))}


META = {}
