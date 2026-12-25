"""The Ninetieth Beat, 6 blows, from half his HP. He lets go of the ring: it goes up and is the eclipse, as large as the sky. In front of it stands his shadow (fx/ninety.py draws it from these same
clips); he swings his scythe to and fro like the weight of a clock, and the shadow with him, on a heart that beats quicker and quicker. Then it stops. He hangs before the black sun with the scythe
over his head, nothing moves; and he comes down through it. Clock: 0 = the blow lands."""
from azkarn_solve import clip, from_hit, hours, track

HOME = 561.6; NIL = 0.00001; GAPS = (0.0, 0.95, 1.75, 2.41, 2.96, 5.10); LEAD = (2.90, 0.50, 0.44, 0.38, 0.34, 1.75); RISE = -1.12; SUN = (62.0, -70.0)
UPX, LANDX = 330, 168; LEAP = -1.25      # on the last blow's clock
OFF = -(HOME - UPX) / 3.8376      # he leaps before the game reads his path: his picture is moved, then handed over
PATH6 = [[-0.62, HOME], [-0.58, HOME], [-0.22, UPX], [-0.17, UPX], [-0.03, LANDX + 26], [0.0, LANDX], [0.10, LANDX - 12], [0.80, LANDX - 6], [1.25, HOME]]
FRONT = {"scythe": 40, "arm_r": 41, "forearm_r": 42, "hand_r": 43, "pad_r": 44, "arm_l": 45, "forearm_l": 46, "hand_l": 47, "pad_l": 48}

GRASP = {"hip": (-1, 6, -5), "tor": -6, "head": -6, "hl": (2, -8), "al": (0, 0, 10), "hr": (8, -6), "scy": -10, "slip": 4, "leg": (12, 12), "far": 8, "core": 1.4, "size": .9}
LET = {"hip": (1, -6, 5), "tor": 10, "head": 10, "hl": (-4, -42), "al": (0, 0, 30), "hr": (10, -10), "scy": -20, "size": 1.12, "leg": (2, 8), "far": 2, "core": 1.7}
GONE = dict(LET, size=NIL, head=14, hip=(1, -7, 6))
RAISE = {"hip": (10, 2, 14), "tor": 22, "head": -26, "hr": (12, -34), "scy": -112, "slip": 18, "two": 1, "grip": -13, "el": 1, "size": NIL, "leg": (30, 14), "far": -36, "robe": -12}
DEEP = dict(RAISE, hip=(13, 6, 18), tor=27, head=-31, scy=-96, hr=(15, -31))
FELL = {"hip": (-14, 8, -18), "tor": -20, "head": -8, "hr": (-28, -4), "scy": -234, "slip": 32, "two": 1, "grip": -10, "el": 1, "size": NIL, "leg": (40, 18), "far": 54, "robe": 22, "core": 1.4}
THRU = dict(FELL, hip=(-18, 12, -24), tor=-27, head=-10, hr=(-24, 6), scy=-258, leg=(40, 26), robe=12, core=1.1)
BACK = {"hip": (-3, 8, 0), "tor": 0, "head": -14, "hr": (-24, -3), "scy": -236, "slip": 32, "two": 1, "grip": -10, "el": 1, "size": NIL, "leg": (6, 30), "far": 10, "robe": -18, "core": 1.4}
SWUNG = {"hip": (9, 4, 16), "tor": 20, "head": -20, "hr": (2, -30), "scy": -136, "slip": 24, "two": 1, "grip": -12, "el": 1, "size": NIL, "leg": (-22, 26), "far": -38, "robe": -26, "core": 1.1}
CROUCH = {"hip": (4, 17, 2), "tor": 2, "head": -18, "hr": (2, -12), "scy": -70, "slip": 12, "two": 1, "grip": -13, "size": NIL, "leg": (38, 40), "far": 10, "robe": -6, "core": .8}
TOP = {"hip": (4, -33, 8), "tor": 14, "head": 2, "hr": (6, -40), "scy": -128, "slip": 14, "two": 1, "grip": -13, "el": 1, "size": NIL, "leg": (40, 52), "far": -26, "robe": 6, "core": NIL}
HUNG = dict(TOP, hip=(5, -36, 11), tor=18, head=-4, scy=-114, hr=(9, -39))
FALL = {"hip": (-10, -26, -20), "tor": -18, "head": 0, "hr": (-18, -34), "scy": -180, "slip": 26, "two": 1, "grip": -12, "el": 1, "size": NIL, "leg": (14, -10), "far": 48, "robe": 44, "core": NIL}
SPLIT = {"hip": (-20, 13, -28), "tor": -30, "head": -8, "hr": (-30, 4), "scy": -240, "slip": 32, "two": 1, "grip": -10, "el": 1, "size": NIL, "leg": (44, 28), "far": 58, "robe": 22, "core": 1.8}
SUNK = dict(SPLIT, hip=(-21, 17, -31), tor=-34, scy=-258, hr=(-26, 10), robe=8, core=1.9)


def swing(k: int) -> tuple:
    """Blow k (2..5): out of the last one's end, and through him."""
    a, over, hitp, end = (THRU, dict(THRU, hip=(-20, 14, -27), tor=-30, scy=-264), BACK, SWUNG) if k % 2 == 0 else (SWUNG, dict(SWUNG, hip=(12, 5, 20), tor=25, scy=-108), FELL, THRU); L = LEAD[k - 1]
    return from_hit([(-L, a), (-.50 * L, over, "s"), (-.36 * L, over, "l"), (0.0, hitp, "i"), (0.08, end, "l"), (0.15, dict(end, tor=end["tor"] * 1.12), "o"), (0.9, end, "s")])


def build(rig, warn: list) -> dict:
    k1, h1 = from_hit([(-LEAD[0], {}), (-2.62, GRASP, "s"), (-2.52, GRASP, "l"), (-2.36, LET, "i"), (-2.30, LET, "l"), (-2.29, GONE, "l"), (-1.55, dict(GONE, hip=(2, -9, 7)), "l"), (-0.95, RAISE, "s"), (-0.36, DEEP, "s"), (-0.16, DEEP, "l"), (0.0, FELL, "i"), (0.08, THRU, "l"), (0.16, dict(THRU, tor=-30), "o"), (1.1, THRU, "s")])
    k6, h6 = from_hit([(-LEAD[5], THRU), (LEAP - .06, CROUCH, "s"), (LEAP + .30, dict(TOP, hip=(4 + OFF, -33, 8)), "o"), (-0.58, dict(HUNG, hip=(5 + OFF, -36, 11)), "s"), (-0.22, HUNG, "l"), (-0.17, HUNG, "l"), (-0.07, FALL, "i"), (0.0, SPLIT, "l"), (0.06, SUNK, "o"), (0.62, dict(SUNK, hip=(-18, 14, -26), tor=-28), "s"), (0.80, dict(GRASP, size=NIL), "s"), (1.25, {"size": 1.0, "scy": -360}, "s")])
    tick = lambda o, *k: [(t - o, n) for t, n in k]; T = lambda k: k[-1][0]
    out = {"atk_ninety_1": clip(rig, k1, {"eyes": track(-h1, (-h1, 0.0), (-2.4, 1.0), (1.1, 1.0))}, hit=h1, dense=True, z=FRONT, swap=hours((0, 0), *tick(-h1, (-2.52, -2), (-2.44, 3), (-2.36, 8)))),
           "atk_ninety_6": clip(rig, k6, {"eyes": track(-h6, (-h6, 1.0), (.7, 1.0), (T(k6) - h6, 0.0))}, hit=h6, dense=True, blend=0.0, zt={n: [[0.0, h6 + 0.80, v]] for n, v in FRONT.items()})}
    for k in range(2, 6): kk, h = swing(k); out["atk_ninety_%d" % k] = clip(rig, kk, {"eyes": track(-h, (-h, 1.0), (.9, 1.0))}, hit=h, blend=0.0, z=FRONT)
    return out


META = {}
