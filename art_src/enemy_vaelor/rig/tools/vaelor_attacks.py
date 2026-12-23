"""Vaelor's reworked attacks (2026-12). His sword arm stays under the body and behind the head (the owner's rule), so the rig's own order is kept."""
import vaelor_walk as vw

# the greatsword trails behind him, its point cutting the stones
DRAG = {"pel": (-2, 16, 1), "tor": -9, "head": 3, "tip": (452, 590), "bw": -98, "fa": (-12, -8, -4), "cape": -8, "loin": 5}
CLEAVE_MARCH = [[-1.5, 0.0], [-1.36, 0.06], [-1.14, 0.2], [-1.02, 0.25], [-0.72, 0.5], [-0.42, 0.53], [-0.32, 0.64], [-0.14, 0.96], [-0.06, 1.0]]


def cleave(rig) -> dict:
    """Gravity Cleave: two slow steps in full armour, the sword's point burning a line in the stones behind him; he gathers himself (the tell), rushes the
    third step and rips the blade forward out of the floor, up through the hero and over his own head."""
    way = vw.way_of(CLEAVE_MARCH)
    E = -way.far
    under = {"pel": (4, 10, 1), "tor": -4, "head": 0, "tip": (262, 598), "bw": -54, "fa": (6, 8, 4), "cape": 4, "loin": -4}
    down = lambda dx: dict(DRAG, pel=(dx, 27, -1), tor=-13, head=7, pau=5, cape=2, loin=-6, fa=(-4, 4, 4))       # the armour drops with the footfall
    up = lambda dx: dict(DRAG, pel=(dx, 10, 2), tor=-7, head=1, pau=-4, cape=-12, loin=8, fa=(-16, -12, -6))
    coil = dict(DRAG, pel=(14, 38, -2), tor=-17, head=9, tip=(474, 588), bw=-104, fa=(-26, -20, -14), cape=6, loin=-8, pau=3)
    coil2 = dict(coil, pel=(18, 42, -3), tor=-19, head=11, tip=(480, 588), bw=-105)
    rush = dict(DRAG, pel=(-16, 30, -2), tor=-23, head=16, tip=(430, 590), bw=-92, fa=(22, 26, 10), cape=-34, loin=20, pau=-5)
    scoop = dict(rush, pel=(-26, 34, -2), tor=-21, head=14, tip=(238, 598), bw=-52, cape=-30)
    bite = dict(scoop, pel=(-30, 30, -1), tor=-14, head=9, tip=(92, 580), bw=-12, cape=-24, fa=(30, 34, 12))
    cut = {"pel": (-34, 16, 0), "tor": -4, "head": 0, "hand": (0, -52), "bw": 32, "fa": (38, 38, 14), "cape": -10, "loin": 14}
    rise = {"pel": (-30, 2, 2), "tor": 6, "head": -4, "hand": (-6, -138), "bw": 84, "fa": (40, 36, 12), "cape": 8, "loin": -6}
    over = {"pel": (-24, -4, 3), "tor": 11, "head": -6, "hand": (8, -168), "bw": 128, "fa": (34, 30, 10), "cape": 16, "loin": -12}
    held = dict(over, pel=(-20, 8, 2), tor=8, head=-10, hand=(10, -156), bw=134, cape=6, loin=-4, fa=(22, 22, 14))
    leap = {"pel": (4, -8, 2), "tor": 2, "head": -4, "hand": (6, -84), "bw": 66, "fa": (-6, -6, 0), "cape": -26, "loin": 14}
    land = {"pel": (4, 24, -1), "tor": -10, "head": 2, "hand": (4, -8), "bw": 8, "fa": (12, 12, 8), "cape": 12, "loin": -8, "pau": 4}
    keys = [(-1.6, {}), (-1.42, under, "s"), (-1.28, up(-4), "s"), (-1.12, down(-2), "i"), (-0.98, up(-4), "s"), (-0.82, dict(up(-6), pel=(-6, 8, 2)), "s"), (-0.68, down(4), "i"),
            (-0.54, coil, "o"), (-0.4, coil2, "s"), (-0.24, rush, "s"), (-0.12, dict(rush, pel=(-22, 32, -2)), "l"), (-0.07, scoop, "l"), (-0.03, bite, "l"), (0.0, cut, "l"), (0.05, rise, "l"), (0.12, over, "o"),
            (0.32, held, "s"), (0.44, leap, "s"), (0.6, land, "i"), (0.74, dict(land, pel=(3, 18, 0)), "s"), (1.05, {}, "s")]
    lead = [(-9, -1.48, 0, 0), (-1.12, -0.38, -172, 0), (-0.09, 0.34, E - 42, 0), (0.48, 0.48, E - 12, -26), (0.6, 9, E, 0)]
    far = [(-9, -1.22, 0, 0), (-0.68, -0.27, -196, 0), (0.04, 0.36, E - 30, 0), (0.46, 0.48, E + 8, -24), (0.62, 9, E, 0)]
    fx = {"drag": vw.on(-1.6, 1.05, (-1.4, -0.06)),
          "eyes": [[-1.6, 0.35, "s"], [-0.9, 0.5, "s"], [-0.5, 1.0, "o"], [0.12, 1.0, "s"], [0.6, 0.5, "s"], [1.05, 0.35, "s"]]}
    return vw.walk_clip(rig, "atk_cleave_1", keys, lead, far, way, fx, blend=0.12)


# ---- Red Blade Rain: four blows, each clip starts where the last one stopped ----
FLURRY_MARCH = [[-1.36, 0.0], [-1.24, 0.06], [-1.04, 0.22], [-0.94, 0.26], [-0.66, 0.5], [-0.4, 0.53], [-0.3, 0.66], [-0.14, 0.96], [-0.06, 1.0]]
CLAW_REACH = 160.0
CLAW_MARCH = [[-0.24, 0.0], [-0.17, 0.2], [-0.08, 0.85], [-0.04, 1.0]]
BACK_MARCH = [[-0.56, 0.0], [-0.5, 0.25], [-0.4, 1.45], [-0.34, 1.7], [-0.07, 1.7], [-0.01, 1.0]]
NEAR = (240.0 - CLAW_REACH) / vw.DISPLAY
L, F = -42.0, -30.0       # where his feet stand between the blows
# the sword upright before him after the first cut / its point in the floor after the second
GUARD = {"pel": (-16, 12, 1), "tor": 2, "head": -4, "hand": (6, -96), "bw": 106, "fa": (18, 20, 8), "cape": 8, "loin": -6}
STUCK = {"pel": (-26, 34, -2), "tor": -20, "head": 10, "tip": (84, 584), "bw": -10, "fa": (20, 26, 10), "cape": 4, "loin": -4}
RAKED = {"pel": (-34, 30, -2), "tor": -17, "head": 10, "tip": (84 + NEAR, 586), "bw": -38, "claw": (272, 468, 26), "cw": 1.0, "cape": 6, "loin": -6}


def flurry_1(rig) -> dict:
    """The knight's walk again, quicker; the blade sweeps out of the floor and level through the hero's chest, and stops upright before him."""
    way = vw.way_of(FLURRY_MARCH)
    E = -way.far
    under = {"pel": (4, 10, 1), "tor": -4, "head": 0, "tip": (262, 598), "bw": -54, "fa": (6, 8, 4), "cape": 4, "loin": -4}
    down = lambda dx: dict(DRAG, pel=(dx, 25, -1), tor=-12, head=7, pau=5, cape=2, loin=-6, fa=(-4, 4, 4))
    up = lambda dx: dict(DRAG, pel=(dx, 11, 2), tor=-7, head=1, pau=-4, cape=-12, loin=8, fa=(-14, -10, -6))
    coil = dict(DRAG, pel=(12, 32, -2), tor=-14, head=8, tip=(462, 588), bw=-100, fa=(-10, -8, -8), cape=4, loin=-6)
    rush = dict(DRAG, pel=(-16, 28, -2), tor=-20, head=14, tip=(426, 590), bw=-91, fa=(22, 26, 10), cape=-32, loin=18, pau=-5)
    scoop = dict(rush, pel=(-26, 32, -2), tor=-19, head=13, tip=(236, 596), bw=-52, cape=-28)
    low = dict(scoop, pel=(-30, 28, -1), tor=-14, head=9, hand=(-6, 6), bw=2, cape=-20)
    low.pop("tip")
    cut = {"pel": (-34, 20, 0), "tor": -7, "head": 2, "hand": (-4, -44), "bw": 34, "fa": (34, 36, 14), "cape": -8, "loin": 12}
    past = {"pel": (-30, 12, 1), "tor": 0, "head": -2, "hand": (0, -90), "bw": 82, "fa": (32, 32, 12), "cape": 8, "loin": -4}
    keys = [(-1.42, {}), (-1.26, under, "s"), (-1.14, up(-4), "s"), (-1.0, down(-2), "i"), (-0.88, up(-4), "s"), (-0.76, dict(up(-6), pel=(-6, 9, 2)), "s"), (-0.62, down(2), "i"),
            (-0.5, coil, "o"), (-0.38, dict(coil, pel=(14, 35, -2)), "s"), (-0.24, rush, "s"), (-0.11, dict(rush, pel=(-22, 30, -2)), "l"), (-0.065, scoop, "l"), (-0.03, low, "l"), (0.0, cut, "l"),
            (0.05, past, "l"), (0.12, dict(GUARD, pel=(-20, 8, 2), bw=112), "o"), (0.21, GUARD, "s")]
    lead = [(-9, -1.34, 0, 0), (-1.0, -0.36, -170, 0), (-0.08, 9, E + L, 0)]
    far = [(-9, -1.1, 0, 0), (-0.62, -0.26, -196, 0), (0.05, 9, E + F, 0)]
    fx = {"drag": vw.on(-1.42, 0.21, (-1.24, -0.06)), "eyes": [[-1.42, 0.35, "s"], [-0.5, 1.0, "o"], [0.21, 0.9, "s"]]}
    return vw.walk_clip(rig, "atk_flurry_1", keys, lead, far, way, fx, blend=0.12)


def flurry_2(rig) -> dict:
    """The blade goes up over him, hangs a beat (the tell), and drops through the hero into the stones."""
    high = {"pel": (-8, 0, 3), "tor": 9, "head": -8, "hand": (16, -166), "bw": 122, "fa": (-4, 4, 6), "cape": 12, "loin": -8}
    hang = dict(high, pel=(-4, -2, 4), tor=11, head=-9, bw=127)
    over = {"pel": (-24, 14, 0), "tor": -4, "head": 0, "hand": (-22, -92), "bw": 74, "fa": (14, 18, 8), "cape": -16, "loin": 8}
    hit = {"pel": (-34, 26, -2), "tor": -16, "head": 6, "hand": (-10, -14), "bw": 24, "fa": (24, 28, 10), "cape": -26, "loin": 14}
    bite = dict(STUCK, pel=(-32, 38, -3), tor=-23, head=11, cape=-14, loin=8)
    keys = [(-0.33, GUARD), (-0.17, high, "o"), (-0.08, hang, "s"), (-0.03, over, "i"), (0.0, hit, "l"), (0.04, bite, "l"), (0.12, dict(STUCK, pel=(-28, 36, -2), tor=-22), "o"), (0.22, STUCK, "s")]
    lead = [(-9, -0.24, L, 0), (-0.02, 9, L - 14, 0)]
    far = [(-9, 9, F, 0)]
    return vw.walk_clip(rig, "atk_flurry_2", keys, lead, far, vw.still, {"eyes": [[-0.33, 0.9, "s"], [-0.08, 1.0, "s"], [0.22, 0.8, "s"]]}, lift=70.0)


def flurry_3(rig) -> dict:
    """The sword stays in the stones; the free claw comes up past his face, waits at his brow, and rakes straight down as he steps in."""
    way = _near(CLAW_MARCH, NEAR)
    low = dict(STUCK, pel=(-20, 36, -2), tor=-14, claw=(310, 446, 40), cw=1.0, cape=-4)
    front = dict(low, pel=(-12, 28, 0), tor=-6, head=4, claw=(262, 356, 78), cape=-8)
    cock = dict(low, pel=(-4, 20, 2), tor=5, head=-3, claw=(258, 262, 138), cape=10, loin=-6)
    hold = dict(cock, pel=(-2, 19, 2), tor=7, head=-4, claw=(262, 254, 144))
    fall = dict(RAKED, pel=(-26, 24, 0), tor=-6, head=2, claw=(206, 300, 96), bw=-28, tip=(84 + NEAR * 0.85, 586), cape=-24, loin=12)
    rake = dict(RAKED, pel=(-36, 26, -2), tor=-14, head=6, claw=(200, 376, 58), cape=-26, loin=14)
    end = dict(RAKED, pel=(-36, 33, -2), tor=-21, head=10, claw=(238, 462, 26), cape=-10)
    keys = [(-0.46, STUCK), (-0.37, low, "s"), (-0.28, front, "s"), (-0.19, cock, "o"), (-0.1, hold, "s"), (-0.04, fall, "i"), (0.0, rake, "l"), (0.06, end, "o"), (0.24, RAKED, "s")]
    def stuck(t: float, s: dict) -> dict:      # the point does not leave its crack while he steps past the sword
        s["tip"] = (84 + way(t), 584 + 2 * way(t) / NEAR)
        return s
    lead = [(-9, -0.2, L - 14, 0), (-0.02, 9, L - NEAR - 6, 0)]
    far = [(-9, -0.12, F, 0), (0.07, 9, F - NEAR, 0)]
    return vw.walk_clip(rig, "atk_flurry_3", keys, lead, far, way, {"eyes": [[-0.46, 0.8, "s"], [-0.1, 1.0, "s"], [0.24, 0.8, "s"]]}, lift=40.0, tweak=stuck,
                        swap=[(-0.33, -0.045, "claw_up", [(-0.33, -62), (-0.19, 2), (-0.1, 8), (-0.045, -26)]), (-0.045, 0.16, "claw_hit", [(-0.045, 24), (0.0, 0), (0.06, -34), (0.16, -44)])],
                        zt={"arm_front_upper": [[0.1, 0.45, 13]]})


def flurry_4(rig) -> dict:
    """He springs back pulling the sword out, draws it past his hip, level, and waits (the tell); then the whole body goes in behind the point."""
    way = _near(BACK_MARCH, -NEAR)
    pull = {"pel": (6, 14, 2), "tor": 2, "head": -2, "hand": (30, -20), "bw": 6, "fa": (6, 10, 6), "cape": -14, "loin": 10}
    draw = {"pel": (18, 34, 1), "tor": -4, "head": 2, "hand": (88, -26), "bw": 33, "fa": (24, 34, 12), "cape": 8, "loin": -6}
    hold = dict(draw, pel=(24, 40, 0), tor=-6, head=3, hand=(97, -20), bw=35, cape=10)
    go = {"pel": (-6, 34, -1), "tor": -14, "head": 9, "hand": (40, -38), "bw": 36, "fa": (4, 16, 8), "cape": -24, "loin": 12}
    thrust = {"pel": (-40, 32, -2), "tor": -21, "head": 14, "hand": (-22, -50), "bw": 37, "fa": (-30, -24, -12), "cape": -36, "loin": 20, "pau": -4}
    deep = dict(thrust, pel=(-44, 36, -2), tor=-22, head=14, hand=(-23, -46), cape=-28, loin=12)
    out = {"pel": (-12, 24, 0), "tor": -8, "head": 5, "hand": (30, -34), "bw": 30, "fa": (4, 8, 6), "cape": -6, "loin": -8}
    leap = {"pel": (4, -8, 2), "tor": 2, "head": -4, "hand": (6, -54), "bw": 46, "fa": (-6, -6, 0), "cape": -26, "loin": 14}
    land = {"pel": (4, 24, -1), "tor": -10, "head": 2, "hand": (4, -8), "bw": 8, "fa": (12, 12, 8), "cape": 12, "loin": -8, "pau": 4}
    keys = [(-0.6, RAKED), (-0.46, pull, "s"), (-0.3, draw, "o"), (-0.12, hold, "s"), (-0.05, go, "i"), (0.0, thrust, "l"), (0.06, deep, "o"), (0.24, dict(deep, pel=(-42, 34, -2)), "s"),
            (0.36, out, "s"), (0.46, leap, "s"), (0.62, land, "i"), (0.76, dict(land, pel=(3, 18, 0)), "s"), (1.05, {}, "s")]
    lead = [(-9, -0.54, L - 6, 0), (-0.38, -0.09, 1.7 * NEAR - 6, 0), (0.0, 0.34, NEAR - 62, 0), (0.5, 0.5, NEAR - 12, -26), (0.62, 9, NEAR, 0)]
    far = [(-9, -0.5, F, 0), (-0.32, -0.04, 1.7 * NEAR + 10, 0), (0.07, 0.36, NEAR - 24, 0), (0.48, 0.5, NEAR + 6, -24), (0.64, 9, NEAR, 0)]
    return vw.walk_clip(rig, "atk_flurry_4", keys, lead, far, way, {"eyes": [[-0.6, 0.8, "s"], [-0.12, 1.0, "s"], [0.24, 1.0, "s"], [1.05, 0.35, "s"]]}, lift=30.0)


# ---- Void Wave: he never leaves his place, the blade in the floor carries the blow ----
STAB = {"pel": (-22, 40, -3), "tor": -17, "head": 5, "tip": (106, 592), "bw": -27, "fa": (22, 26, 10), "cape": 4, "loin": -4}


def _shiver(s: dict, t: float, k: float) -> dict:
    """The body shaking against itself, a new jolt every other frame."""
    j = k * (1 if int(round(t * 60)) // 2 % 2 else -1)
    s["pel"] = (s["pel"][0] + 1.4 * j, s["pel"][1], s["pel"][2])
    s["tor"] += 0.9 * j; s["head"] -= 2.0 * j; s["cape"] -= 2.0 * j; s["loin"] += 1.5 * j
    s["fa"] = (s["fa"][0], s["fa"][1] - 1.5 * j, s["fa"][2] + 3.0 * j)
    return s


def rift_1(rig) -> dict:
    """The greatsword goes up over him and his knee with it (the tell); he stamps and drives the point into the floor, then leans on it and grinds
    it round: the ground gives way under the hero as he wrenches it over."""
    dip = {"pel": (6, 16, 0), "tor": -5, "head": 2, "hand": (10, 2), "bw": -8, "fa": (8, 10, 4), "cape": 4, "loin": -4}
    high = {"pel": (12, -4, 4), "tor": 10, "head": -9, "hand": (12, -164), "bw": 118, "fa": (-22, -16, -8), "cape": 12, "loin": -10}
    hang = dict(high, pel=(15, -7, 5), tor=12, head=-10, bw=124, fa=(-28, -20, -12))
    over = {"pel": (-8, 14, 0), "tor": -4, "head": 0, "hand": (-20, -96), "bw": 58, "fa": (4, 10, 4), "cape": -18, "loin": 10}
    bite = dict(STAB, pel=(-26, 48, -4), tor=-23, head=10, cape=-16, loin=10, fa=(30, 34, 12))
    lean = dict(STAB, pel=(-14, 36, -2), tor=-12, head=2, bw=-38, fa=(-8, 2, 2), cape=8, loin=-6)
    twist = dict(STAB, pel=(-36, 44, -4), tor=-24, head=12, tip=(106, 582), bw=-12, fa=(32, 36, 14), cape=-14, loin=10)
    keys = [(-1.59, {}), (-1.44, dip, "s"), (-1.22, high, "o"), (-1.0, hang, "s"), (-0.91, over, "i"), (-0.86, dict(STAB, pel=(-24, 40, -3), cape=-20), "l"), (-0.81, bite, "o"),
            (-0.6, STAB, "s"), (-0.3, lean, "s"), (-0.1, dict(lean, pel=(-12, 34, -2), bw=-40), "s"), (0.0, twist, "i"), (0.16, dict(twist, pel=(-33, 42, -3), bw=-15, cape=-2), "s")]
    lead = [(-9, -1.4, 0, 0), (-1.2, -0.97, -14, -58), (-0.87, 9, -44, 0)]
    far = [(-9, 9, 10, 0)]
    fx = {"rift_glow": [[-1.59, 0.0, "s"], [-1.3, 0.0, "s"], [-1.0, 1.0, "s"], [-0.8, 0.7, "s"], [-0.3, 0.45, "s"], [0.0, 1.0, "s"], [0.16, 0.7, "s"]],
          "eyes": [[-1.59, 0.35, "s"], [-1.1, 1.0, "s"], [0.16, 0.9, "s"]]}
    return vw.walk_clip(rig, "atk_rift_1", keys, lead, far, vw.still, fx, tweak=lambda t, s: _shiver(s, t, 0.8) if -0.42 < t < -0.06 else s)


def rift_2(rig) -> dict:
    """He tears the point half out, knee up again, and rams it in deeper with all his weight; the wrench splits the floor wide open. Then he pulls the blade free."""
    start = dict(STAB, pel=(-33, 42, -3), tor=-24, head=12, tip=(106, 582), bw=-15, fa=(32, 36, 14), cape=-2, loin=10)
    heave = {"pel": (0, 6, 3), "tor": 6, "head": -7, "tip": (112, 488), "bw": -34, "fa": (-20, -12, -8), "cape": 10, "loin": -8}
    hang = dict(heave, pel=(4, 2, 4), tor=8, head=-8, tip=(124, 484), bw=-38, fa=(-26, -18, -10))
    ram = dict(STAB, pel=(-30, 56, -5), tor=-26, head=10, tip=(106, 594), bw=-24, cape=-18, loin=12, fa=(34, 38, 14))
    lean = dict(STAB, pel=(-8, 40, -1), tor=-10, head=0, tip=(106, 594), bw=-35, fa=(-16, -4, -2), cape=10, loin=-8)
    twist = dict(STAB, pel=(-42, 52, -5), tor=-27, head=13, tip=(106, 580), bw=-7, fa=(38, 42, 16), cape=-20, loin=14)
    tug = {"pel": (-6, 26, 1), "tor": -4, "head": -2, "tip": (112, 584), "bw": -26, "fa": (6, 12, 6), "cape": 8, "loin": -8}
    free = {"pel": (10, 8, 3), "tor": 4, "head": -5, "hand": (8, -52), "bw": 14, "fa": (-6, -4, 0), "cape": -10, "loin": 8}
    keys = [(-1.09, start), (-0.96, heave, "o"), (-0.86, hang, "s"), (-0.8, dict(ram, pel=(-22, 40, -3), tor=-16, tip=(106, 586)), "i"), (-0.76, ram, "l"), (-0.58, dict(STAB, tip=(106, 594), pel=(-24, 46, -3)), "s"),
            (-0.3, lean, "s"), (-0.1, dict(lean, pel=(-5, 37, 0), bw=-37), "s"), (0.0, twist, "i"), (0.24, dict(twist, pel=(-39, 50, -4), bw=-9, cape=0), "s"),
            (0.42, tug, "s"), (0.54, free, "o"), (0.72, {"pel": (4, 16, 0), "tor": -6, "head": 1, "hand": (2, 2), "bw": 2, "fa": (8, 8, 6), "cape": 8, "loin": -6}, "s"), (1.0, {}, "s")]
    lead = [(-9, -1.04, -44, 0), (-0.94, -0.84, -26, -50), (-0.77, 0.46, -50, 0), (0.64, 9, 0, 0)]
    far = [(-9, 0.62, 10, 0), (0.78, 9, 0, 0)]
    fx = {"rift_glow": [[-1.09, 0.7, "s"], [-0.86, 1.0, "s"], [-0.3, 0.6, "s"], [0.0, 1.0, "s"], [0.24, 0.8, "s"], [0.6, 0.0, "s"]],
          "eyes": [[-1.09, 0.9, "s"], [0.24, 1.0, "s"], [1.0, 0.35, "s"]]}
    return vw.walk_clip(rig, "atk_rift_2", keys, lead, far, vw.still, fx, tweak=lambda t, s: _shiver(s, t, 1.1) if -0.42 < t < -0.06 else s)


# ---- Dragon Roar: the sword stands in the floor as his brace; three breaths, each bigger ----
BRACE = {"tip": (176, 594), "bw": -50}
ROARED = dict(BRACE, pel=(-24, 24, -2), tor=-15, head=1, fa=(-10, -4, -10), cape=-10, loin=6)


def _roar(k: float) -> tuple:
    """(the breath, held; the roar) of strength k."""
    breath = dict(BRACE, pel=(2 + 2 * k, 10 - 3 * k, 3), tor=8 + 5 * k, head=12 + 7 * k, fa=(6 + 8 * k, 14 + 10 * k, 8), cape=6 + 4 * k, loin=-6, pau=-3 * k)
    shout = dict(BRACE, pel=(-26 - 6 * k, 22 + 6 * k, -3), tor=-14 - 4 * k, head=-1 - 3 * k, fa=(-18 - 14 * k, -10 - 12 * k, -14), cape=-14 - 12 * k, loin=8 + 6 * k, pau=4 * k)
    return breath, shout


def _roar_clip(rig, name: str, keys: list, lead: list, far: list, end: float, k: float) -> dict:
    t0 = keys[0][0]
    fx = {"roar_rim": [[t0, 0.0, "s"], [-0.6, 0.35, "s"], [-0.5, 1.0, "o"], [-0.12, 0.8, "s"], [0.06, 0.0, "s"]], "eyes": [[t0, 0.5, "s"], [-0.52, 1.0, "s"], [min(end, 0.2), 0.9, "s"], [end + 0.001, 0.35, "s"]][:3 if end < 0.3 else 4]}
    shake = lambda t, s: _shiver(s, t, k * (1.0 - 0.5 * (t + 0.52) / 0.5)) if -0.52 < t < -0.02 else s
    return vw.walk_clip(rig, name, keys, lead, far, vw.still, fx, tweak=shake)


def roar_1(rig) -> dict:
    """He plants the greatsword, draws a breath that lifts his whole chest, and stamps the roar out at the hero."""
    b, r = _roar(0.4)
    keys = [(-1.22, {}), (-1.1, {"pel": (4, 6, 1), "tor": 2, "head": -2, "hand": (-10, -70), "bw": -40, "fa": (4, 6, 4), "cape": 4}, "s"), (-1.0, dict(BRACE, pel=(-8, 22, -1), tor=-8, head=3, fa=(10, 12, 6), cape=-6), "i"),
            (-0.72, b, "s"), (-0.6, dict(b, pel=(b["pel"][0] + 2, b["pel"][1] - 2, 4), head=b["head"] + 2), "s"), (-0.52, r, "i"), (-0.14, dict(r, pel=(r["pel"][0] + 3, r["pel"][1] - 2, -2)), "s"), (0.08, ROARED, "s")]
    return _roar_clip(rig, "atk_roar_1", keys, [(-9, -0.72, 0, 0), (-0.64, -0.6, -6, -26), (-0.53, 9, -40, 0)], [(-9, 9, 8, 0)], 0.08, 0.8)


def roar_2(rig) -> dict:
    b, r = _roar(0.7)
    keys = [(-0.8, ROARED), (-0.63, b, "o"), (-0.58, dict(b, head=b["head"] + 2), "s"), (-0.52, r, "i"), (-0.14, dict(r, pel=(r["pel"][0] + 3, r["pel"][1] - 2, -2)), "s"), (0.08, ROARED, "s")]
    return _roar_clip(rig, "atk_roar_2", keys, [(-9, -0.76, -40, 0), (-0.64, -0.59, -22, -30), (-0.53, 9, -46, 0)], [(-9, 9, 8, 0)], 0.08, 1.1)


def roar_3(rig) -> dict:
    """The last one takes everything: he rears highest, the claw flung wide; then he pulls the sword out and straightens up."""
    b, r = _roar(1.15)
    keys = [(-0.84, ROARED), (-0.65, b, "o"), (-0.58, dict(b, pel=(b["pel"][0] + 2, b["pel"][1] - 2, 5), head=b["head"] + 2), "s"), (-0.52, r, "i"), (-0.1, dict(r, pel=(r["pel"][0] + 2, r["pel"][1] - 2, -3)), "s"), (0.14, dict(ROARED, pel=(-18, 30, -1)), "s"),
            (0.4, dict(BRACE, pel=(-6, 22, 0), tor=-7, head=4, fa=(6, 8, 4), cape=6, loin=-4), "s"), (0.56, {"pel": (4, 6, 2), "tor": 2, "head": -3, "hand": (-6, -62), "bw": -18, "fa": (0, 2, 0), "cape": -8, "loin": 6}, "s"),
            (0.72, {"pel": (3, 14, 0), "tor": -5, "head": 1, "hand": (2, 0), "bw": 2, "fa": (6, 6, 4), "cape": 6, "loin": -4}, "s"), (0.96, {}, "s")]
    return _roar_clip(rig, "atk_roar_3", keys, [(-9, -0.78, -46, 0), (-0.66, -0.59, -20, -44), (-0.53, 0.46, -52, 0), (0.62, 9, 0, 0)], [(-9, 0.6, 8, 0), (0.74, 9, 0, 0)], 0.96, 1.6)


def _near(march: list, far: float):
    """The same as way_of for a step of `far` rig px (negative: backwards)."""
    unit = vw.way_of(march, 0.0)

    def way(t: float) -> float: return unit(t) / unit.far * far
    way.far = far
    return way


def build(rig, warn: list) -> dict:
    return {"atk_cleave_1": cleave(rig), "atk_flurry_1": flurry_1(rig), "atk_flurry_2": flurry_2(rig), "atk_flurry_3": flurry_3(rig), "atk_flurry_4": flurry_4(rig),
            "atk_rift_1": rift_1(rig), "atk_rift_2": rift_2(rig), "atk_roar_1": roar_1(rig), "atk_roar_2": roar_2(rig), "atk_roar_3": roar_3(rig)}


V = "res://assets/sprites/vfx/enemy_vaelor/"
META = {"rims": [{"param": "rift_glow", "parts": ["sword"], "inner": "ffb347", "outer": "7a1410", "lift": 0.35},
                 {"param": "roar_rim", "parts": ["head"], "inner": "ff8a2a", "outer": "6a1410", "lift": 0.35}],
        "loops": [{"param": "drag", "sheet": V + "lava_drag", "at": "edge", "loop": True, "level": True}],
        "fx_points": {"roar_mouth": ["head", [-68.0, -16.0]], "edge": ["sword", [-168.0, 128.0]], "base": ["ground", [10.0, 2.0]], "sole": ["leg_back_foot", [-14.0, 48.0]], "claw": ["hand_front", [-28.0, 52.0]], "sole_far": ["leg_front_foot", [6.0, 40.0]]}}
