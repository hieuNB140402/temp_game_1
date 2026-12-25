"""Veyrath's reworked attacks (2026-12). His scythe arm is drawn under the body and behind the head (the owner's rule); he is never turned or squashed."""
import veyrath_fly as vf
import veyrath_tail as vt

# hanging in the air: the legs trail, the scythe streams behind him with its blade up
GLIDE = {"pel": (-10, -58, -7), "tor": -13, "head": 13, "jaw": -5, "arm": (62, 56), "bw": 168, "fa": (22, 18, 12), "wing": 6, "wt": -4, "tail": (-8, 2), "loin": 22,
         "lf": (34, -34, 26), "rf": (52, -14, 34)}
SCYTHE_MARCH = [[-1.36, 0.0], [-1.0, 0.0], [-0.9, 0.09], [-0.78, 0.26], [-0.34, 0.85], [-0.16, 1.0]]
L, N = -46.0, 8.0              # where the feet stand between the blows
BITE = (112.0, 600.0)
STUCK = {"pel": (-34, 38, -2), "tor": -19, "head": 5, "jaw": -8, "tip": BITE, "bw": -8, "fa": (22, 20, 12), "wing": -14, "wt": -8, "tail": (4, -8), "loin": 4}


def scythe_1(rig) -> dict:
    """Twin Black Scythes 1: he sinks, one beat of the wings throws him off the floor; he glides in low with the scythe streaming behind, rears back on open
    wings with the blade over his head (the tell), and comes down on the hero with his whole weight; the point goes into the stones."""
    way = vf.way_of(SCYTHE_MARCH)
    E = -way.far
    sink = {"pel": (6, 32, -2), "tor": -12, "head": 6, "jaw": -6, "arm": (-8, -86), "bw": 112, "fa": (-10, -6, -4), "wing": 32, "wt": 14, "tail": (4, 8), "loin": -6}
    low = dict(sink, pel=(8, 40, -3), tor=-17, head=10, arm=(60, 58), bw=158, wing=38, wt=16, fa=(-18, -12, -6))
    beat = dict(GLIDE, pel=(-4, -22, -6), wing=-26, wt=-20, tor=-15, loin=-12)
    top = dict(GLIDE, pel=(-10, -56, -8), wing=-34, wt=-10)
    rear = {"pel": (4, -50, 3), "tor": 7, "head": -4, "jaw": -20, "arm": (6, -87), "bw": 134, "fa": (-14, -10, -8), "wing": 34, "wt": 14, "tail": (-14, -34), "loin": 8, "lf": (-20, -44, -6), "rf": (30, -20, 24)}
    over = {"pel": (-20, -16, -1), "tor": -4, "head": 0, "jaw": -18, "arm": (-44, -74), "bw": 98, "fa": (8, 8, 4), "wing": 12, "wt": 6, "tail": (-20, -36), "loin": 16, "lf": (-30, -10, 0), "rf": (20, -6, 10)}
    cut = {"pel": (-34, 22, -3), "tor": -14, "head": 4, "jaw": -16, "arm": (-86, -8), "bw": 50, "fa": (24, 22, 10), "wing": -12, "wt": -4, "tail": (-12, -30), "loin": 18}
    bite = dict(STUCK, pel=(-38, 46, -4), tor=-23, head=8, wing=-30, wt=-16, loin=10, tail=(8, 4))
    keys = [(-1.36, {}), (-1.18, sink, "s"), (-1.05, low, "s"), (-0.9, beat, "i"), (-0.78, top, "o"), (-0.58, dict(GLIDE, wing=8), "s"), (-0.38, dict(GLIDE, pel=(-10, -64, -7), wing=12, wt=2, tail=(-10, -4)), "s"),
            (-0.2, rear, "s"), (-0.13, dict(rear, pel=(2, -54, 4), bw=139, wing=37), "o"), (-0.06, over, "i"), (0.0, cut, "l"), (0.045, bite, "l"), (0.18, dict(STUCK, wing=-20), "o"), (0.51, STUCK, "s")]
    lead = [(-9, -0.98, 0, 0), (-0.03, 9, E + L, 0)]
    far = [(-9, -0.94, 0, 0), (0.0, 9, E + N, 0)]
    fx = {"eyes": [[-1.36, 0.0, "s"], [-1.05, 0.6, "s"], [-0.2, 1.0, "o"], [0.51, 0.7, "s"]]}
    return vf.fly_clip(rig, "atk_scythe_1", keys, lead, far, way, fx, blend=0.12, under=(-1.26, 9))


def scythe_2(rig) -> dict:
    """2: he bears down on the hooked scythe, the wings going up (the tell); they beat, and he rips the blade out of the floor, up through the hero and over his
    own head. The same beat carries him home."""
    load = dict(STUCK, pel=(-26, 52, -3), tor=-25, head=12, jaw=-4, bw=-14, wing=34, wt=14, fa=(-6, -4, 0), tail=(8, 6))
    rip = {"pel": (-34, 34, -1), "tor": -15, "head": 6, "jaw": -14, "arm": (-72, 50), "bw": 22, "fa": (14, 14, 6), "wing": 8, "wt": 4, "tail": (-4, -20), "loin": 10}
    cut = {"pel": (-38, 12, 1), "tor": -4, "head": 0, "jaw": -20, "arm": (-86, -14), "bw": 64, "fa": (30, 26, 10), "wing": -22, "wt": -10, "tail": (-12, -30), "loin": 18}
    rise = {"pel": (-32, -4, 4), "tor": 6, "head": -4, "jaw": -22, "arm": (-54, -68), "bw": 104, "fa": (32, 28, 10), "wing": -34, "wt": -16, "tail": (-6, -14), "loin": 4}
    over = {"pel": (-26, -8, 5), "tor": 10, "head": -6, "jaw": -20, "arm": (-6, -87), "bw": 138, "fa": (20, 20, 8), "wing": -20, "wt": -6, "tail": (4, 6), "loin": -8}
    lift = {"pel": (-12, 14, 2), "tor": 0, "head": 0, "jaw": -10, "arm": (-20, -84), "bw": 128, "fa": (4, 6, 4), "wing": 34, "wt": 14, "tail": (6, 4), "loin": -4, "lf": (-20, -20, 0), "rf": (10, -10, 0)}
    back = {"pel": (6, -46, 5), "tor": 2, "head": 0, "jaw": -6, "arm": (-66, -52), "bw": 80, "fa": (-10, -4, 0), "wing": -26, "wt": -14, "tail": (10, 12), "loin": -18, "lf": (-34, -26, -12), "rf": (4, -30, 6)}
    land = {"pel": (4, 26, -1), "tor": -9, "head": 2, "jaw": -4, "hand": (4, -2), "bw": 8, "fa": (10, 10, 8), "wing": 14, "wt": 8, "tail": (-6, -14), "loin": 10}
    keys = [(-0.36, STUCK), (-0.2, load, "s"), (-0.08, dict(load, pel=(-24, 55, -3), wing=38), "s"), (-0.035, rip, "l"), (0.0, cut, "l"), (0.05, rise, "l"), (0.1, over, "o"), (0.17, lift, "s"),
            (0.26, back, "o"), (0.36, dict(back, pel=(6, -40, 3), wing=-6), "l"), (0.5, land, "i"), (0.64, dict(land, pel=(3, 18, 0), wing=2), "s"), (0.9, {}, "s")]
    lead = [(-9, 0.16, L, 0), (0.48, 9, 0, 0)]
    far = [(-9, 0.18, N, 0), (0.51, 9, 0, 0)]
    fx = {"eyes": [[-0.36, 0.7, "s"], [-0.1, 1.0, "s"], [0.2, 1.0, "s"], [0.9, 0.0, "s"]]}
    return vf.fly_clip(rig, "atk_scythe_2", keys, lead, far, vf.still, fx, under=(-9, 0.42))


# --- Death Claw and Tail Spike -------------------------------------------------------------------------------------------------------
RL, RN = -58.0, 6.0           # where he stands: further in, his claw is short
BACK = {"arm": (-58, 36), "bw": -96}      # the scythe held low before him, its blade swept back beneath him: the arm is seen, the way of the tail is free
RAKED = dict(BACK, pel=(-50, 40, -3), tor=-24, head=10, jaw=-10, claw=(262, 474, 28), cw=1.0, wing=-16, wt=-8, tail=(-8, -20), loin=8)
FOLD = vt.FOLD
SPRING = (404, 548, 462, 572, 528, 556, 548, 480, 500, 440)      # coiled behind him, the spike looking over his hip
ALONG = (366, 552, 312, 574, 248, 566, 178, 516, 122, 440)        # under him, along the stones, up through the hero
SLIP = (420, 566, 452, 572, 420, 572, 372, 572, 330, 572)
RAISED = (452, 470, 512, 370, 480, 236, 392, 176, 330, 214)      # over his back like a scorpion's
FALL = (446, 452, 470, 316, 372, 214, 232, 232, 160, 330)
DRIVEN = (440, 440, 440, 300, 330, 226, 206, 292, 128, 596)


def rend_1(rig) -> dict:
    """Death Claw and Tail Spike 1: he glides in with the scythe held low; the empty claw comes up from below past his face, waits over his brow, and rakes
    straight down through the hero."""
    way = vf.way_of(SCYTHE_MARCH, 200.0)
    E = -way.far
    sink = {"pel": (6, 32, -2), "tor": -12, "head": 6, "jaw": -6, "arm": (-54, 44), "bw": -56, "fa": (-10, -6, -4), "wing": 32, "wt": 14, "tail": (4, 8), "loin": -6}
    low = dict(sink, pel=(8, 40, -3), tor=-17, head=10, wing=38, wt=16, fa=(-18, -12, -6), **BACK)
    AIR = dict(GLIDE, arm=(-50, 48), bw=-104)
    beat = dict(AIR, pel=(-4, -22, -6), wing=-26, wt=-20, tor=-15, loin=-12)
    top = dict(AIR, pel=(-10, -56, -8), wing=-34, wt=-10)
    under_ = dict(AIR, pel=(-10, -56, -7), wing=10, claw=(304, 396, 60), cw=1.0)
    front = dict(AIR, pel=(-14, -52, -4), tor=-6, head=6, wing=22, wt=8, claw=(262, 304, 96), cw=1.0)
    cock = dict(BACK, pel=(-10, -44, 1), tor=4, head=-2, jaw=-18, claw=(264, 208, 140), cw=1.0, wing=34, wt=14, tail=(-14, -34), loin=8, lf=(-24, -40, -6), rf=(30, -20, 24))
    hold = dict(cock, arm=(-54, 46), bw=-86, pel=(-10, -46, 2), tor=6, head=-3, claw=(270, 200, 146), wing=37)
    fall = dict(BACK, pel=(-42, -2, -1), tor=-8, head=3, jaw=-20, claw=(214, 268, 98), cw=1.0, wing=4, wt=2, tail=(-18, -36), loin=16, lf=(-34, -10, 0), rf=(24, -6, 10))
    rake = dict(BACK, pel=(-52, 22, -2), tor=-16, head=6, jaw=-18, claw=(204, 392, 58), cw=1.0, wing=-16, wt=-8, tail=(-14, -32), loin=18)
    end = dict(RAKED, arm=(-60, 28), bw=-102, pel=(-54, 44, -4), tor=-27, head=12, wing=-28, wt=-14, claw=(242, 482, 24))
    keys = [(-1.36, {}), (-1.18, sink, "s"), (-1.05, low, "s"), (-0.9, beat, "i"), (-0.78, top, "o"), (-0.56, under_, "s"), (-0.4, front, "s"), (-0.26, cock, "o"), (-0.12, hold, "s"),
            (-0.05, fall, "i"), (0.0, rake, "l"), (0.06, end, "o"), (0.2, dict(RAKED, wing=-10), "s"), (0.4, RAKED, "s")]
    lead = [(-9, -0.98, 0, 0), (-0.03, 9, E + RL, 0)]
    far = [(-9, -0.94, 0, 0), (0.0, 9, E + RN, 0)]
    fx = {"eyes": [[-1.36, 0.0, "s"], [-1.05, 0.6, "s"], [-0.2, 1.0, "o"], [0.4, 0.7, "s"]]}
    return vf.fly_clip(rig, "atk_rend_1", keys, lead, far, way, fx, blend=0.12, under=(-1.26, 9),
                       swap=[(-0.52, -0.05, "claw_up", [(-0.52, -58), (-0.4, -22), (-0.26, 2), (-0.12, 8), (-0.05, -26)]), (-0.05, 0.2, "claw_hit", [(-0.05, 24), (0.0, 0), (0.06, -34), (0.2, -44)])])


def rend_2(rig) -> dict:
    """2: he crouches over his tail: it comes apart into plates on a cord of fire, coils behind him (the tell) and shoots under him along the stones, up through
    the hero. He never turns."""
    down = dict(BACK, pel=(-44, 52, -2), tor=-18, head=6, jaw=-8, fa=(-14, -10, 0), wing=26, wt=12, loin=4, whip=(410, 540, 462, 560, 512, 540, 548, 508, 572, 470))
    coil = dict(BACK, arm=(-50, 46), bw=-86, pel=(-34, 58, 0), tor=-14, head=4, jaw=-4, fa=(-24, -16, -6), wing=36, wt=16, loin=-6, whip=SPRING)
    slip = dict(BACK, pel=(-44, 50, -2), tor=-19, head=8, jaw=-14, fa=(0, 0, 0), wing=12, wt=4, loin=14, whip=SLIP)
    stab = dict(BACK, pel=(-50, 42, -3), tor=-22, head=9, jaw=-22, fa=(28, 22, 10), wing=-24, wt=-12, loin=26, whip=ALONG)
    deep = dict(stab, arm=(-62, 26), bw=-104, pel=(-52, 46, -4), tor=-25, wing=-32, whip=(366, 554, 310, 576, 240, 566, 164, 506, 104, 414))
    keep = dict(stab, pel=(-50, 48, -3), wing=-10, wt=-4, loin=14)
    haul = dict(slip, pel=(-46, 46, -1), tor=-15, wing=8, whip=(420, 562, 470, 572, 500, 560, 520, 508, 512, 452))
    keys = [(-0.48, dict(RAKED, whip=FOLD)), (-0.34, down, "s"), (-0.2, coil, "s"), (-0.09, dict(coil, pel=(-32, 60, 0), wing=39, whip=(404, 552, 470, 572, 540, 552, 552, 470, 494, 436)), "s"),
            (-0.045, slip, "l"), (0.0, stab, "l"), (0.05, deep, "o"), (0.2, keep, "s"), (0.34, haul, "s"), (0.52, REAR, "s")]
    stand = [(-9, 9, RL, 0)], [(-9, 9, RN, 0)]
    fx = {"eyes": [[-0.48, 0.7, "s"], [-0.12, 1.0, "s"], [0.52, 0.8, "s"]]}
    zt = {n: [[0.0, 1.0, 9]] for n in vt.NAMES[4:]}
    return vf.fly_clip(rig, "atk_rend_2", keys, *stand, vf.still, fx, under=(-9, 9), whip=(-0.46, 9), zt=zt)


REAR = dict(BACK, pel=(-40, 42, 0), tor=-12, head=2, jaw=-8, fa=(-6, -4, 0), wing=10, wt=4, loin=2, whip=(444, 520, 512, 500, 548, 420, 520, 330, 452, 300))


def rend_3(rig) -> dict:
    """3: the whip climbs over his back like a scorpion's and hangs there (the tell); he throws himself forward and the spike goes over his head, down through
    the hero into the stones. One beat of the wings tears it out and carries him home."""
    high = dict(BACK, pel=(-26, 28, 3), tor=-2, head=-2, jaw=-12, fa=(-20, -14, -4), wing=-22, wt=-10, loin=-6, whip=RAISED)
    hang = dict(high, arm=(-52, 48), bw=-84, pel=(-22, 26, 4), tor=1, jaw=-20, whip=(458, 474, 524, 366, 494, 222, 404, 158, 344, 190))
    throw = dict(BACK, pel=(-44, 32, 0), tor=-12, head=4, jaw=-22, fa=(10, 8, 4), wing=-32, wt=-14, loin=12, whip=FALL)
    slam = dict(BACK, pel=(-50, 46, -4), tor=-24, head=10, jaw=-22, fa=(30, 26, 10), wing=-36, wt=-18, loin=26, whip=DRIVEN)
    sunk = dict(slam, arm=(-62, 22), bw=-104, pel=(-52, 52, -5), tor=-27, wing=-20, wt=-8, loin=10)
    lift = dict(BACK, pel=(-40, 24, 0), tor=-12, head=4, jaw=-10, fa=(4, 6, 4), wing=34, wt=14, loin=-4, whip=(446, 440, 454, 300, 346, 220, 222, 282, 134, 560))
    back = dict(BACK, arm=(-52, 50), bw=-88, pel=(0, -44, 4), tor=-2, head=2, jaw=-6, fa=(-10, -4, 0), wing=-26, wt=-14, loin=-18, lf=(-34, -26, -12), rf=(4, -30, 6), whip=(452, 404, 500, 380, 520, 330, 500, 290, 460, 284))
    fold = dict(back, pel=(6, -40, 3), wing=-6, whip=(428, 452, 478, 466, 524, 458, 552, 456, 576, 466))
    land = {"pel": (4, 26, -1), "tor": -9, "head": 2, "jaw": -4, "hand": (4, -2), "bw": 8, "fa": (10, 10, 8), "wing": 14, "wt": 8, "loin": 10, "whip": FOLD}
    keys = [(-0.55, REAR), (-0.3, high, "s"), (-0.12, hang, "s"), (-0.078, dict(throw, pel=(-32, 28, 2), tor=-4, wing=-26, whip=(452, 464, 502, 344, 446, 208, 336, 172, 262, 188)), "i"), (-0.056, dict(throw, pel=(-39, 30, 1), tor=-9, whip=(448, 458, 486, 328, 406, 208, 278, 194, 194, 246)), "l"),
            (-0.036, dict(throw, whip=(446, 452, 470, 316, 372, 212, 232, 226, 143, 340)), "l"), (-0.017, dict(throw, pel=(-48, 40, -2), tor=-19, wing=-35, whip=(442, 446, 452, 306, 348, 219, 212, 256, 122, 466)), "l"), (0.0, slam, "l"), (0.05, sunk, "o"), (0.13, sunk), (0.18, lift, "s"), (0.28, back, "o"), (0.38, fold, "s"),
            (0.5, land, "i"), (0.64, dict(land, pel=(3, 18, 0), wing=2), "s"), (0.9, {"whip": FOLD}, "s")]
    lead = [(-9, 0.17, RL, 0), (0.48, 9, 0, 0)]
    far = [(-9, 0.19, RN, 0), (0.51, 9, 0, 0)]
    fx = {"eyes": [[-0.55, 0.8, "s"], [-0.12, 1.0, "s"], [0.2, 1.0, "s"], [0.9, 0.0, "s"]]}
    zt = {n: [[0.12, 0.88, 25]] for n in vt.NAMES[6:]}
    return vf.fly_clip(rig, "atk_rend_3", keys, lead, far, vf.still, fx, under=(-9, 0.42), whip=(-9, 0.4), zt=zt)


# --- Black Gale Wings ----------------------------------------------------------------------------------------------------------------
GALE_MARCH = [[-0.7, 0.0], [-0.27, 0.0], [-0.2, 0.3], [-0.12, 1.0]]
BOWED = dict(BACK, pel=(-28, 42, -3), tor=-22, head=9, jaw=-10, fa=(22, 20, 10), wing=-44, wt=-20, tail=(2, -8), loin=8)
HOVER = {"pel": (6, -44, 2), "tor": -4, "head": 2, "jaw": -8, "hand": (-6, -10), "bw": 6, "fa": (-6, -4, 0), "wing": 24, "wt": 10, "tail": (12, 18), "loin": -10, "lf": (-20, -30, -14), "rf": (18, -20, 12)}


def gale_1(rig) -> dict:
    """Black Gale Wings 1: he folds down over himself, the air runs in round his feet; he rears back on wings spread to the full (the tell), then one beat of both
    throws the whole wall of wind at the hero."""
    fold = dict(BACK, pel=(8, 40, -2), tor=-16, head=8, jaw=-4, fa=(10, 8, 4), wing=-34, wt=-18, tail=(6, 10), loin=-4)
    swell = dict(BACK, pel=(10, 12, 2), tor=2, head=0, jaw=-10, fa=(-22, -18, -8), wing=22, wt=8, tail=(-4, -12), loin=-10, arm=(-50, 46), bw=-84)
    rear = dict(BACK, pel=(14, -4, 5), tor=14, head=-7, jaw=-22, fa=(-46, -34, -12), wing=42, wt=20, tail=(-12, -30), loin=-14, arm=(-46, 50), bw=-78)
    hold = dict(rear, pel=(16, -6, 6), tor=16, wing=45, wt=22)
    beat = dict(BACK, pel=(-18, 22, -1), tor=-12, head=4, jaw=-26, fa=(20, 16, 8), wing=-26, wt=-8, tail=(-6, -20), loin=20)
    deep = dict(BOWED, pel=(-30, 44, -4), tor=-25, jaw=-24, wing=-50, wt=-26, loin=24)
    keys = [(-1.3, {}), (-1.02, fold, "s"), (-0.88, dict(fold, pel=(8, 43, -2)), "s"), (-0.6, swell, "s"), (-0.42, rear, "o"), (-0.25, hold, "s"), (-0.17, beat, "i"), (-0.1, deep, "o"), (0.12, dict(deep, jaw=-16, loin=14), "s"), (0.4, BOWED, "s")]
    lead = [(-9, -0.4, 0, 0), (-0.17, 9, -40, 0)]
    far = [(-9, 9, 6, 0)]
    fx = {"eyes": [[-1.3, 0.0, "s"], [-0.9, 0.6, "s"], [-0.3, 1.0, "o"], [0.4, 0.7, "s"]]}
    return vf.fly_clip(rig, "atk_gale_1", keys, lead, far, vf.still, fx, blend=0.12, under=(-1.2, 9))


def gale_2(rig) -> dict:
    """2: his free claw reaches out for the hero and the whirlwind stands up round him (the tell); he tears the claw and both wings back, and the air comes home
    with them. It throws him off the floor."""
    reach = dict(BACK, pel=(-26, 24, 0), tor=-3, head=-3, jaw=-14, claw=(236, 500, 88), cw=1.0, wing=-46, wt=-22, tail=(-6, -18), loin=10)
    grip = dict(reach, pel=(-30, 26, -1), tor=-5, jaw=-6, claw=(226, 508, 80), wing=-50, wt=-24)
    tear = dict(BACK, pel=(-10, 26, 1), tor=-1, head=0, jaw=-22, claw=(310, 480, 40), cw=1.0, wing=20, wt=2, tail=(4, 0), loin=-22)
    flung = dict(BACK, pel=(8, 26, 3), tor=8, head=-5, jaw=-26, fa=(-52, -30, -10), claw=(420, 380, 0), cw=0.0, wing=42, wt=20, tail=(10, 14), loin=-28)
    coil = dict(BACK, pel=(2, 44, -1), tor=-10, head=4, jaw=-8, fa=(-14, -10, -4), wing=44, wt=20, tail=(4, 6), loin=0)
    leap = dict(HOVER, pel=(4, -44, 2), wing=-34, wt=-20, loin=20, lf=(-10, -18, 24), rf=(28, -4, 30), bw=-20)
    keys = [(-0.6, BOWED), (-0.34, reach, "s"), (-0.1, grip, "s"), (0.0, tear, "i"), (0.07, flung, "o"), (0.17, dict(flung, jaw=-14), "s"), (0.27, coil, "s"), (0.38, leap, "o"), (0.46, HOVER, "s")]
    lead = [(-9, 0.06, -40, 0), (0.18, 0.31, 0, 0), (9, 10, 0, 0)]
    far = [(-9, 0.33, 6, 0), (9, 10, 0, 0)]
    fx = {"eyes": [[-0.6, 0.7, "s"], [-0.1, 1.0, "s"], [0.46, 0.8, "s"]]}
    return vf.fly_clip(rig, "atk_gale_2", keys, lead, far, vf.still, fx, under=(-9, 9),
                       swap=[(-0.42, 0.01, "claw_up", [(-0.42, -40), (-0.34, -74), (-0.1, -80), (0.0, -30), (0.01, -20)])])


def gale_3(rig) -> dict:
    """3: two beats lift him higher while the scythe goes up over his head and stops there (the tell); the wings close and he drops on the hero with the blade.
    Then home on the wings."""
    way = vf.way_of(GALE_MARCH)
    E = -way.far
    beat = dict(HOVER, pel=(6, -54, 2), wing=-32, wt=-20, loin=10, arm=(-60, -50), bw=70); beat.pop("hand")
    top = dict(beat, pel=(12, -58, 7), tor=8, head=-5, jaw=-22, arm=(6, -87), bw=134, fa=(-20, -14, -8), wing=36, wt=16, tail=(-14, -34), loin=-6, lf=(-22, -44, -8), rf=(26, -24, 18))
    hold = dict(top, pel=(14, -60, 9), bw=140, wing=40)
    drop = {"pel": (-14, -50, -12), "tor": -8, "head": 6, "jaw": -22, "arm": (-30, -82), "bw": 118, "fa": (22, 18, 8), "wing": -34, "wt": -20, "tail": (-26, -44), "loin": 28, "lf": (20, -40, 20), "rf": (46, -24, 34)}
    cut = {"pel": (-34, 10, -6), "tor": -14, "head": 4, "jaw": -18, "arm": (-86, -8), "bw": 50, "fa": (26, 22, 10), "wing": -20, "wt": -8, "tail": (-22, -42), "loin": 26}
    bite = dict(STUCK, pel=(-38, 50, -4), tor=-25, head=9, wing=-38, wt=-22, loin=16, tail=(8, 4))
    lift = {"pel": (-12, 14, 2), "tor": 0, "head": 0, "jaw": -10, "arm": (-40, -30), "bw": 40, "fa": (4, 6, 4), "wing": 34, "wt": 14, "tail": (6, 4), "loin": -4, "lf": (-20, -20, 0), "rf": (10, -10, 0)}
    back = {"pel": (6, -46, 5), "tor": 2, "head": 0, "jaw": -6, "arm": (-66, -30), "bw": 36, "fa": (-10, -4, 0), "wing": -26, "wt": -14, "tail": (10, 12), "loin": -18, "lf": (-34, -26, -12), "rf": (4, -30, 6)}
    land = {"pel": (4, 26, -1), "tor": -9, "head": 2, "jaw": -4, "hand": (4, -2), "bw": 8, "fa": (10, 10, 8), "wing": 14, "wt": 8, "tail": (-6, -14), "loin": 10}
    keys = [(-0.7, HOVER), (-0.52, beat, "s"), (-0.36, top, "s"), (-0.24, hold, "s"), (-0.1, drop, "i"), (0.0, cut, "l"), (0.045, bite, "l"), (0.16, dict(STUCK, wing=-20), "o"), (0.2, STUCK, "s"),
            (0.27, lift, "s"), (0.36, back, "o"), (0.46, dict(back, pel=(6, -40, 3), wing=-6), "l"), (0.58, land, "i"), (0.72, dict(land, pel=(3, 18, 0), wing=2), "s"), (0.98, {}, "s")]
    lead = [(-10, -9, 0, 0), (-0.01, 0.23, E + L, 0), (0.56, 9, E, 0)]
    far = [(-10, -9, 0, 0), (0.02, 0.25, E + N, 0), (0.59, 9, E, 0)]
    fx = {"eyes": [[-0.7, 0.8, "s"], [-0.2, 1.0, "s"], [0.2, 1.0, "s"], [0.98, 0.0, "s"]]}
    return vf.fly_clip(rig, "atk_gale_3", keys, lead, far, way, fx, under=(-9, 0.5))


# --- Soul-Devouring Eye --------------------------------------------------------------------------------------------------------------
GAZE = dict(BACK, pel=(-22, 20, -2), tor=-14, head=-2, jaw=-20, fa=(8, 10, 4), wing=-6, wt=6, tail=(-2, -10), loin=8)
CAST = {"pel": (-40, 32, -3), "tor": -20, "head": 4, "jaw": -16, "arm": (-84, -4), "bw": -14, "fa": (18, 14, 8), "wing": -24, "wt": -8, "tail": (-8, -22), "loin": 16}


def souleye_1(rig) -> dict:
    """Soul-Devouring Eye 1: he bows his skull and the souls run into his eyes; he rears up on spread wings (the tell), then the head comes down and the gaze strikes."""
    bow = dict(BACK, pel=(4, 30, -2), tor=-12, head=14, jaw=6, fa=(6, 6, 2), wing=-20, wt=-10, tail=(4, 8), loin=-2)
    rear = dict(BACK, pel=(18, 2, 4), tor=11, head=-14, jaw=-24, fa=(-34, -28, -10), wing=28, wt=14, tail=(-10, -24), loin=-12, arm=(-48, 48), bw=-82)
    keys = [(-1.2, {}), (-0.86, bow, "s"), (-0.7, dict(bow, pel=(5, 33, -2)), "s"), (-0.4, rear, "s"), (-0.13, dict(rear, pel=(20, 0, 5), tor=13, head=-17, wing=31), "s"), (-0.04, GAZE, "i"),
            (0.04, dict(GAZE, pel=(-14, 20, -1), tor=-11, wing=2), "o"), (0.16, dict(GAZE, pel=(-19, 21, -2), jaw=-24), "s"), (0.28, dict(GAZE, jaw=-12, wing=-10), "s")]
    fx = {"eyes": [[-1.2, 0.0, "s"], [-0.8, 0.8, "s"], [-0.4, 1.0, "s"], [0.28, 0.8, "s"]]}
    return vf.fly_clip(rig, "atk_souleye_1", keys, [(-9, -0.42, 0, 0), (-0.1, 9, -30, 0)], [(-9, 9, 6, 0)], vf.still, fx, blend=0.12, under=(-1.1, 9))


def souleye_2(rig) -> dict:
    """2: a shorter coil to the side, a harder snap: he leans his whole weight into the second gaze."""
    coil = dict(BACK, pel=(8, 14, 3), tor=5, head=-12, jaw=-6, fa=(-24, -20, -8), wing=20, wt=10, tail=(-8, -20), loin=-8)
    lean = dict(GAZE, pel=(-36, 30, -3), tor=-19, head=1, jaw=-26, fa=(20, 16, 8), wing=-28, wt=-12, loin=16)
    keys = [(-0.41, dict(GAZE, jaw=-12, wing=-10)), (-0.2, coil, "s"), (-0.11, dict(coil, pel=(9, 13, 4), tor=7, head=-14), "s"), (-0.03, lean, "i"), (0.05, dict(lean, pel=(-29, 30, -2), tor=-15, wing=-20), "o"),
            (0.18, dict(lean, pel=(-33, 31, -3)), "s"), (0.4, dict(BACK, pel=(-20, 28, -2), tor=-13, head=2, jaw=-8, fa=(8, 8, 4), wing=-16, wt=-6, tail=(0, -8), loin=6), "s")]
    fx = {"eyes": [[-0.41, 0.8, "s"], [-0.15, 1.0, "s"], [0.4, 0.8, "s"]]}
    return vf.fly_clip(rig, "atk_souleye_2", keys, [(-9, 9, -30, 0)], [(-9, 9, 6, 0)], vf.still, fx, under=(-9, 9))


def souleye_3(rig) -> dict:
    """3: the scythe drawn back to his hip while its gem lights up (the tell), then a lunge and the gem thrust at the hero: the chain leaves it."""
    draw = {"pel": (16, 34, 4), "tor": 6, "head": -8, "jaw": -6, "hand": (42, 14), "bw": -24, "fa": (-26, -20, -8), "wing": 24, "wt": 12, "tail": (-8, -22), "loin": -10}
    keys = [(-0.57, dict(BACK, pel=(-20, 28, -2), tor=-13, head=2, jaw=-8, fa=(8, 8, 4), wing=-16, wt=-6, tail=(0, -8), loin=6)), (-0.3, draw, "s"), (-0.17, dict(draw, pel=(19, 36, 5), tor=9, wing=27), "s"),
            (-0.07, CAST, "i"), (0.02, dict(CAST, pel=(-46, 35, -4), tor=-23), "o"), (0.4, dict(CAST, jaw=-10), "s")]
    fx = {"eyes": [[-0.57, 0.8, "s"], [-0.2, 1.0, "s"], [0.4, 0.8, "s"]]}
    return vf.fly_clip(rig, "atk_souleye_3", keys, [(-9, -0.18, -30, 0), (-0.05, 9, -62, 0)], [(-9, 9, 6, 0)], vf.still, fx, under=(-9, 9))


def souleye_4(rig) -> dict:
    """4: he sinks on the chain (the tell), then heaves it back with his whole body and strains against the hero's weight until it bursts; the soul comes home to him,
    he drinks it with his chest thrown open, and stands."""
    sink = dict(CAST, pel=(-30, 44, -3), tor=-15, head=2, jaw=-4, fa=(24, 20, 10), wing=-34, wt=-14, arm=(-78, -14), bw=-8)
    heave = {"pel": (24, 36, 6), "tor": 13, "head": -8, "jaw": -22, "hand": (40, 20), "bw": -20, "fa": (-36, -28, -10), "wing": 34, "wt": 16, "tail": (-14, -34), "loin": 20}
    strain = dict(heave, pel=(28, 40, 7), tor=16, head=-5, jaw=-12, wing=38)
    snap = dict(heave, pel=(40, 18, 8), tor=20, head=-14, jaw=-28, fa=(-56, -34, -12), wing=44, wt=20, loin=-22)
    drink = {"pel": (22, 2, 4), "tor": 15, "head": -20, "jaw": -30, "hand": (26, 26), "bw": -10, "fa": (-48, -36, -14), "wing": 36, "wt": 18, "tail": (-10, -28), "loin": -10}
    keys = [(-0.6, dict(CAST, jaw=-10)), (-0.32, sink, "s"), (-0.14, dict(sink, pel=(-28, 47, -3)), "s"), (0.0, heave, "i"), (0.08, strain, "o"), (0.14, dict(strain, pel=(25, 39, 6)), "s"), (0.2, strain, "s"), (0.27, snap, "o"),
            (0.5, drink, "s"), (0.68, dict(drink, pel=(20, -2, 4), head=-23, wing=40), "s"), (0.88, {"pel": (4, 10, 0), "tor": -2, "head": 0, "jaw": -4, "wing": 8, "wt": 4, "tail": (-2, -6)}, "s"), (1.08, {}, "s")]
    fx = {"eyes": [[-0.6, 0.8, "s"], [0.0, 1.0, "s"], [0.68, 1.0, "s"], [1.08, 0.0, "s"]]}
    return vf.fly_clip(rig, "atk_souleye_4", keys, [(-9, -0.12, -62, 0), (0.0, 0.66, -14, 0), (0.86, 9, 0, 0)], [(-9, 0.18, 6, 0), (0.28, 0.6, 22, 0), (0.8, 9, 0, 0)], vf.still, fx, under=(-9, 0.6))


def souleye_break(rig) -> dict:
    """The hero slipped the chain altogether: it runs out past its length and drags him a step after it; he hauls it in, snarling."""
    lurch = dict(CAST, pel=(-56, 44, -7), tor=-28, head=10, jaw=-24, arm=(-90, 6), bw=6, wing=-44, wt=-22, fa=(-30, -10, 0), loin=26, tail=(14, 26))
    haul = {"pel": (4, 30, 2), "tor": -2, "head": -4, "jaw": -14, "hand": (30, 24), "bw": -14, "fa": (10, 10, 4), "wing": 16, "wt": 8, "tail": (-8, -18), "loin": -12}
    keys = [(0.0, CAST), (0.14, lurch, "o"), (0.3, dict(lurch, pel=(-54, 46, -6)), "s"), (0.55, haul, "s"), (0.95, {}, "s")]
    fx = {"eyes": [[0.0, 1.0, "s"], [0.95, 0.0, "s"]]}
    return vf.fly_clip(rig, "atk_souleye_break", keys, [(-9, 0.02, -62, 0), (0.12, 0.38, -86, 0), (0.55, 9, 0, 0)], [(-9, 0.6, 6, 0), (0.8, 9, 0, 0)], vf.still, fx, hit=False, under=(-9, 0.5))


# --- Vengeful Frenzy -----------------------------------------------------------------------------------------------------------------
FRENZY_MARCH = [[-1.25, 0.0], [-0.95, 0.0], [-0.86, 0.09], [-0.74, 0.26], [-0.34, 0.85], [-0.18, 1.0]]
ALOFT = {"pel": (-22, -6, 3), "tor": 6, "head": -4, "jaw": -20, "arm": (-22, -84), "bw": 126, "fa": (18, 16, 8), "wing": 26, "wt": 12, "tail": (-8, -20), "loin": 2}
SUNK = {"pel": (-42, 44, -4), "tor": -24, "head": 9, "jaw": -12, "arm": (-76, 38), "bw": 0, "fa": (24, 22, 10), "wing": -26, "wt": -14, "tail": (4, -8), "loin": 14}
SPEAR = {"pel": (-56, 34, -5), "tor": -24, "head": 8, "jaw": -22, "arm": (-88, 0), "bw": -20, "fa": (30, 26, 12), "wing": -34, "wt": -18, "tail": (-16, -30), "loin": 22}


def frenzy_1(rig) -> dict:
    """Vengeful Frenzy 1: he comes in on one beat of the wings, the scythe drawn far back beneath him (the tell); it swings under his body along the stones
    and up through the hero, and stops over his head."""
    way = vf.way_of(FRENZY_MARCH)
    E = -way.far
    sink = {"pel": (6, 32, -2), "tor": -12, "head": 6, "jaw": -6, "arm": (-54, 44), "bw": -56, "fa": (-10, -6, -4), "wing": 32, "wt": 14, "tail": (4, 8), "loin": -6}
    low = dict(sink, pel=(8, 40, -3), tor=-17, head=10, wing=38, wt=16, fa=(-18, -12, -6), **BACK)
    AIR = dict(GLIDE, arm=(-50, 48), bw=-104)
    beat = dict(AIR, pel=(-4, -22, -6), wing=-26, wt=-20, tor=-15, loin=-12)
    top = dict(AIR, pel=(-10, -56, -8), wing=-34, wt=-10)
    draw = dict(AIR, pel=(-8, -60, -5), tor=-10, head=8, jaw=-14, arm=(46, 66), bw=-166, wing=26, wt=10)
    hold = dict(draw, pel=(-6, -62, -4), arm=(52, 62), bw=-174, wing=31, jaw=-20)
    pull = {"pel": (-26, -22, -7), "tor": -18, "head": 9, "jaw": -20, "arm": (-20, 80), "bw": -84, "fa": (14, 12, 6), "wing": 6, "wt": 2, "tail": (-12, -30), "loin": 18, "lf": (-30, -8, 0), "rf": (22, -6, 10)}
    cut = {"pel": (-42, 14, -2), "tor": -12, "head": 4, "jaw": -22, "arm": (-86, 2), "bw": 34, "fa": (28, 24, 10), "wing": -20, "wt": -10, "tail": (-14, -32), "loin": 18}
    rise = dict(ALOFT, pel=(-36, 0, 2), arm=(-58, -64), bw=96, wing=-24, wt=-10)
    keys = [(-1.25, {}), (-1.1, sink, "s"), (-1.0, low, "s"), (-0.86, beat, "i"), (-0.74, top, "o"), (-0.52, dict(AIR, wing=10), "s"), (-0.3, draw, "s"), (-0.14, hold, "s"),
            (-0.055, pull, "i"), (0.0, cut, "l"), (0.05, rise, "l"), (0.16, ALOFT, "o")]
    lead = [(-9, -0.94, 0, 0), (-0.03, 9, E + L, 0)]
    far = [(-9, -0.9, 0, 0), (0.0, 9, E + N, 0)]
    fx = {"eyes": [[-1.25, 0.0, "s"], [-1.0, 0.6, "s"], [-0.2, 1.0, "o"], [0.16, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_frenzy_1", keys, lead, far, way, fx, blend=0.12, under=(-1.15, 9))


def frenzy_2(rig) -> dict:
    """2: the blade hangs over his head for a breath, then the wings throw him down behind it: a chop through the hero, stopped just over the stones."""
    hold = dict(ALOFT, pel=(-14, -14, 6), tor=11, head=-7, arm=(-4, -87), bw=140, wing=36, wt=16)
    cut = {"pel": (-40, 24, -3), "tor": -15, "head": 5, "jaw": -20, "arm": (-87, -4), "bw": 46, "fa": (28, 24, 10), "wing": -14, "wt": -6, "tail": (-12, -30), "loin": 18}
    keys = [(-0.32, ALOFT), (-0.14, hold, "s"), (-0.08, dict(hold, bw=143, wing=39), "s"), (0.0, cut, "i"), (0.05, dict(SUNK, wing=-34, wt=-20), "l"), (0.2, SUNK, "o")]
    fx = {"eyes": [[-0.32, 1.0, "s"], [0.2, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_frenzy_2", keys, [(-9, -0.24, L + 0, 0), (-0.02, 9, L - 14, 0)], [(-9, 9, N, 0)], vf.still, fx, under=(-9, 9))


def frenzy_3(rig) -> dict:
    """3: he winds the scythe back level under his ribs, its spike at the hero's heart (the tell), and drives it in with a beat of both wings."""
    draw = {"pel": (-2, 34, 4), "tor": -4, "head": 2, "jaw": -8, "arm": (26, 50), "bw": -20, "fa": (-12, -8, -2), "wing": 34, "wt": 14, "tail": (6, 6), "loin": -8}
    hold = dict(draw, pel=(4, 37, 5), tor=-2, arm=(40, 44), wing=39, jaw=-14)
    keys = [(-0.38, SUNK), (-0.19, draw, "s"), (-0.07, hold, "s"), (0.0, SPEAR, "i"), (0.05, dict(SPEAR, pel=(-62, 36, -6), wing=-42, wt=-24), "o"), (0.16, SPEAR, "s")]
    fx = {"eyes": [[-0.38, 1.0, "s"], [0.16, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_frenzy_3", keys, [(-9, 9, L - 14, 0)], [(-9, -0.05, N, 0), (0.06, 9, N - 30, 0)], vf.still, fx, under=(-9, 9), lift=14.0)


def frenzy_4(rig) -> dict:
    """4: the blade is let drop behind the hero's knees (the tell) and torn back up through him, the whole body thrown back; it ends over his head."""
    load = dict(SPEAR, pel=(-36, 50, -3), tor=-25, head=12, jaw=-6, arm=(-82, 24), bw=-26, wing=32, wt=14, fa=(-4, -4, 0), tail=(8, 6), loin=6)
    rip = {"pel": (-42, 34, -1), "tor": -16, "head": 6, "jaw": -16, "arm": (-82, 28), "bw": 12, "fa": (14, 14, 6), "wing": 8, "wt": 4, "tail": (-4, -20), "loin": 10}
    cut = {"pel": (-42, 14, 1), "tor": -5, "head": 0, "jaw": -22, "arm": (-86, -14), "bw": 62, "fa": (30, 26, 10), "wing": -22, "wt": -10, "tail": (-12, -30), "loin": 18}
    rise = {"pel": (-36, -2, 4), "tor": 6, "head": -4, "jaw": -22, "arm": (-54, -68), "bw": 104, "fa": (32, 28, 10), "wing": -34, "wt": -16, "tail": (-6, -14), "loin": 4}
    over = dict(ALOFT, pel=(-26, -4, 5), tor=9, arm=(-8, -87), bw=136, wing=-14, wt=-4)
    keys = [(-0.32, SPEAR), (-0.15, load, "s"), (-0.07, dict(load, pel=(-34, 53, -3), wing=37), "s"), (-0.03, rip, "l"), (0.0, cut, "l"), (0.05, rise, "l"), (0.11, over, "o"), (0.24, ALOFT, "s")]
    fx = {"eyes": [[-0.32, 1.0, "s"], [0.24, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_frenzy_4", keys, [(-9, 0.08, L - 14, 0), (0.22, 9, L, 0)], [(-9, 0.04, N - 30, 0), (0.18, 9, N, 0)], vf.still, fx, under=(-9, 9), lift=14.0)


def frenzy_5_keys() -> dict:
    """The poses of the leaping blow (Nightfall ends on it too)."""
    fold = dict(ALOFT, pel=(-16, 44, -2), tor=-12, head=6, jaw=-8, arm=(-14, -86), bw=128, wing=40, wt=18, fa=(-14, -10, -4), tail=(8, 8), loin=-6)
    beat = {"pel": (-16, -34, 2), "tor": -4, "head": 0, "jaw": -14, "arm": (-20, -84), "bw": 124, "fa": (18, 14, 8), "wing": -34, "wt": -20, "tail": (6, 18), "loin": -16, "lf": (-8, -10, 20), "rf": (24, 2, 26)}
    top = {"pel": (-8, -84, 6), "tor": 9, "head": -7, "jaw": -26, "arm": (6, -87), "bw": 136, "fa": (-26, -18, -10), "wing": 38, "wt": 18, "tail": (-14, -34), "loin": -4, "lf": (-22, -44, -8), "rf": (26, -24, 18)}
    hold = dict(top, pel=(-6, -88, 9), tor=12, bw=142, wing=43)
    drop = {"pel": (-22, -50, -12), "tor": -8, "head": 6, "jaw": -24, "arm": (-30, -82), "bw": 118, "fa": (22, 18, 8), "wing": -34, "wt": -20, "tail": (-26, -44), "loin": 28, "lf": (20, -40, 20), "rf": (46, -24, 34)}
    cut = {"pel": (-34, 10, -6), "tor": -14, "head": 4, "jaw": -20, "arm": (-86, -8), "bw": 50, "fa": (26, 22, 10), "wing": -20, "wt": -8, "tail": (-22, -42), "loin": 26}
    bite = dict(STUCK, pel=(-38, 52, -4), tor=-26, head=9, wing=-40, wt=-24, loin=16, tail=(8, 4))
    lift = {"pel": (-12, 14, 2), "tor": 0, "head": 0, "jaw": -10, "arm": (-40, -30), "bw": 40, "fa": (4, 6, 4), "wing": 34, "wt": 14, "tail": (6, 4), "loin": -4, "lf": (-20, -20, 0), "rf": (10, -10, 0)}
    back = {"pel": (6, -46, 5), "tor": 2, "head": 0, "jaw": -6, "arm": (-66, -30), "bw": 36, "fa": (-10, -4, 0), "wing": -26, "wt": -14, "tail": (10, 12), "loin": -18, "lf": (-34, -26, -12), "rf": (4, -30, 6)}
    land = {"pel": (4, 26, -1), "tor": -9, "head": 2, "jaw": -4, "hand": (4, -2), "bw": 8, "fa": (10, 10, 8), "wing": 14, "wt": 8, "tail": (-6, -14), "loin": 10}
    return dict(fold=fold, beat=beat, top=top, hold=hold, drop=drop, cut=cut, bite=bite, lift=lift, back=back, land=land)


def frenzy_5(rig) -> dict:
    """5: he folds down under the raised blade, leaps on two beats and hangs up there with everything open (the tell), then comes down on the hero with all of it;
    the floor breaks. Home on the wings."""
    fold = dict(ALOFT, pel=(-16, 44, -2), tor=-12, head=6, jaw=-8, arm=(-14, -86), bw=128, wing=40, wt=18, fa=(-14, -10, -4), tail=(8, 8), loin=-6)
    beat = {"pel": (-16, -34, 2), "tor": -4, "head": 0, "jaw": -14, "arm": (-20, -84), "bw": 124, "fa": (18, 14, 8), "wing": -34, "wt": -20, "tail": (6, 18), "loin": -16, "lf": (-8, -10, 20), "rf": (24, 2, 26)}
    top = {"pel": (-8, -84, 6), "tor": 9, "head": -7, "jaw": -26, "arm": (6, -87), "bw": 136, "fa": (-26, -18, -10), "wing": 38, "wt": 18, "tail": (-14, -34), "loin": -4, "lf": (-22, -44, -8), "rf": (26, -24, 18)}
    hold = dict(top, pel=(-6, -88, 9), tor=12, bw=142, wing=43)
    drop = {"pel": (-22, -50, -12), "tor": -8, "head": 6, "jaw": -24, "arm": (-30, -82), "bw": 118, "fa": (22, 18, 8), "wing": -34, "wt": -20, "tail": (-26, -44), "loin": 28, "lf": (20, -40, 20), "rf": (46, -24, 34)}
    cut = {"pel": (-34, 10, -6), "tor": -14, "head": 4, "jaw": -20, "arm": (-86, -8), "bw": 50, "fa": (26, 22, 10), "wing": -20, "wt": -8, "tail": (-22, -42), "loin": 26}
    bite = dict(STUCK, pel=(-38, 52, -4), tor=-26, head=9, wing=-40, wt=-24, loin=16, tail=(8, 4))
    lift = {"pel": (-12, 14, 2), "tor": 0, "head": 0, "jaw": -10, "arm": (-40, -30), "bw": 40, "fa": (4, 6, 4), "wing": 34, "wt": 14, "tail": (6, 4), "loin": -4, "lf": (-20, -20, 0), "rf": (10, -10, 0)}
    back = {"pel": (6, -46, 5), "tor": 2, "head": 0, "jaw": -6, "arm": (-66, -30), "bw": 36, "fa": (-10, -4, 0), "wing": -26, "wt": -14, "tail": (10, 12), "loin": -18, "lf": (-34, -26, -12), "rf": (4, -30, 6)}
    land = {"pel": (4, 26, -1), "tor": -9, "head": 2, "jaw": -4, "hand": (4, -2), "bw": 8, "fa": (10, 10, 8), "wing": 14, "wt": 8, "tail": (-6, -14), "loin": 10}
    keys = [(-0.74, ALOFT), (-0.6, fold, "s"), (-0.48, beat, "i"), (-0.33, top, "o"), (-0.13, hold, "s"), (-0.055, drop, "i"), (0.0, cut, "l"), (0.045, bite, "l"), (0.16, dict(STUCK, wing=-20), "o"), (0.22, STUCK, "s"),
            (0.29, lift, "s"), (0.38, back, "o"), (0.48, dict(back, pel=(6, -40, 3), wing=-6), "l"), (0.6, land, "i"), (0.74, dict(land, pel=(3, 18, 0), wing=2), "s"), (1.0, {}, "s")]
    lead = [(-9, -0.55, L, 0), (-0.01, 0.25, L, 0), (0.58, 9, 0, 0)]
    far = [(-9, -0.53, N, 0), (0.02, 0.27, N, 0), (0.61, 9, 0, 0)]
    fx = {"eyes": [[-0.74, 1.0, "s"], [0.22, 1.0, "s"], [1.0, 0.0, "s"]]}
    return vf.fly_clip(rig, "atk_frenzy_5", keys, lead, far, vf.still, fx, under=(-9, 0.52))


# --- Graveyard Miasma Rain -----------------------------------------------------------------------------------------------------------
FLOAT = dict(BACK, pel=(4, -62, 0), tor=-6, head=3, jaw=-8, fa=(-4, -2, 0), wing=22, wt=10, tail=(10, 18), loin=-8, lf=(-20, -34, -14), rf=(20, -22, 12))
SUNG = dict(FLOAT, pel=(4, -52, -1), wing=-26, wt=-18, loin=6)             # the wings at the bottom of a beat


def grave_1(rig) -> dict:
    """Graveyard Miasma Rain 1: one beat takes him off the floor, the scythe goes up over his head on open wings (the tell) and slashes down through the empty
    air: the miasma pours out of the cut and rolls at the hero. The graves come up. He stays in the air."""
    sink = {"pel": (6, 34, -2), "tor": -13, "head": 6, "jaw": -6, "arm": (-54, 44), "bw": -56, "fa": (-10, -6, -4), "wing": 34, "wt": 16, "tail": (4, 8), "loin": -6}
    beat = {"pel": (2, -26, 0), "tor": -6, "head": 2, "jaw": -10, "arm": (-66, -36), "bw": 40, "fa": (14, 10, 6), "wing": -34, "wt": -20, "tail": (6, 16), "loin": 14, "lf": (-10, -12, 20), "rf": (24, 0, 26)}
    top = {"pel": (12, -70, 6), "tor": 9, "head": -6, "jaw": -24, "arm": (4, -87), "bw": 132, "fa": (-26, -18, -8), "wing": 38, "wt": 18, "tail": (-14, -32), "loin": -6, "lf": (-22, -44, -8), "rf": (26, -24, 18)}
    hold = dict(top, pel=(14, -73, 8), tor=11, bw=139, wing=43)
    cut = {"pel": (-10, -58, -5), "tor": -12, "head": 5, "jaw": -26, "arm": (-86, 6), "bw": 26, "fa": (26, 22, 10), "wing": -14, "wt": -6, "tail": (-22, -40), "loin": 24, "lf": (-6, -34, 6), "rf": (34, -18, 26)}
    thru = dict(cut, pel=(-14, -54, -7), tor=-17, head=8, arm=(-34, 78), bw=-70, wing=-32, wt=-18)
    keys = [(-1.4, {}), (-1.2, sink, "s"), (-1.05, beat, "i"), (-0.88, top, "o"), (-0.56, hold, "s"), (-0.43, cut, "i"), (-0.37, thru, "l"), (-0.22, dict(thru, wing=-36, jaw=-18), "o"), (0.02, FLOAT, "s"), (0.18, SUNG, "s"), (0.3, FLOAT, "s")]
    air = [(-9, -1.08, 0, 0), (50, 60, 0, 0)]
    fx = {"eyes": [[-1.4, 0.0, "s"], [-1.1, 0.6, "s"], [-0.6, 1.0, "o"], [0.3, 0.7, "s"]]}
    return vf.fly_clip(rig, "atk_grave_1", keys, air, [(-9, -1.06, 0, 0), (50, 60, 0, 0)], vf.still, fx, blend=0.12, under=(-9, 9))


def grave_2(rig) -> dict:
    """2: the empty claw goes down before him, open over the graves (the tell: the floor swells under the hero), and comes up clenching: the bones obey."""
    call = dict(FLOAT, pel=(-8, -50, -3), tor=-14, head=8, jaw=-10, claw=(302, 398, 60), cw=1.0, wing=-24, wt=-14, tail=(-2, -8), loin=10)
    bid = dict(call, pel=(-10, -46, -4), tor=-16, head=9, claw=(300, 408, 54), wing=-30, wt=-18, jaw=-14)
    lift = dict(FLOAT, pel=(2, -72, 3), tor=4, head=-4, jaw=-24, claw=(268, 210, 138), cw=1.0, wing=36, wt=16, tail=(-10, -24), loin=-8)
    keys = [(-0.6, FLOAT), (-0.36, call, "s"), (-0.1, bid, "s"), (-0.05, dict(FLOAT, pel=(-4, -58, 0), tor=-4, head=3, jaw=-20, claw=(262, 304, 96), cw=1.0, wing=2), "i"), (0.0, lift, "l"), (0.06, dict(lift, pel=(4, -76, 4), claw=(272, 198, 146), wing=40), "o"), (0.17, dict(lift, wing=30), "s"), (0.32, dict(FLOAT, wing=18), "s")]
    fx = {"eyes": [[-0.6, 0.7, "s"], [-0.1, 1.0, "s"], [0.32, 0.8, "s"]]}
    return vf.fly_clip(rig, "atk_grave_2", keys, [(-10, -9, 0, 0), (50, 60, 0, 0)], [(-10, -9, 0, 0), (50, 60, 0, 0)], vf.still, fx, under=(-9, 9),
                       swap=[(-0.42, 0.24, "claw_up", [(-0.42, -40), (-0.36, -58), (-0.1, -62), (-0.05, -22), (0.0, 2), (0.06, 8), (0.24, 0)])])


def grave_3(rig) -> dict:
    """3: both wings up, the scythe held high (the tell) and driven down at the graves: a line of bone runs from under the blade to the hero."""
    up = {"pel": (10, -72, 6), "tor": 8, "head": -5, "jaw": -16, "arm": (2, -87), "bw": 128, "fa": (-20, -14, -8), "wing": 34, "wt": 16, "tail": (-12, -28), "loin": -6, "lf": (-22, -44, -8), "rf": (26, -24, 18)}
    hold = dict(up, pel=(12, -76, 8), tor=11, bw=137, wing=42, jaw=-24)
    cut = {"pel": (-6, -48, -4), "tor": -12, "head": 5, "jaw": -26, "arm": (-86, -4), "bw": 46, "fa": (26, 22, 10), "wing": -18, "wt": -8, "tail": (-20, -38), "loin": 22, "lf": (-6, -30, 6), "rf": (34, -14, 26)}
    down = dict(cut, pel=(-12, -26, -6), tor=-20, head=9, arm=(-62, 62), bw=-4, wing=-36, wt=-22)
    keys = [(-0.65, dict(FLOAT, wing=18)), (-0.42, up, "s"), (-0.24, hold, "s"), (-0.15, cut, "i"), (-0.1, down, "l"), (0.04, dict(down, pel=(-12, -24, -6), wing=-38), "o"), (0.18, down, "s"), (0.35, FLOAT, "s")]
    fx = {"eyes": [[-0.65, 0.8, "s"], [-0.24, 1.0, "s"], [0.35, 0.8, "s"]]}
    return vf.fly_clip(rig, "atk_grave_3", keys, [(-10, -9, 0, 0), (50, 60, 0, 0)], [(-10, -9, 0, 0), (50, 60, 0, 0)], vf.still, fx, under=(-9, 9))


def grave_4(rig) -> dict:
    """4: he comes down on his feet, draws the scythe far back beneath him (the tell) and swings it up at the hero from across the arena: the reaper leaves the
    blade and goes through him. He straightens up."""
    land = dict(BACK, pel=(-2, 40, -3), tor=-18, head=8, jaw=-8, fa=(12, 10, 6), wing=36, wt=18, tail=(6, 8), loin=-8)
    draw = {"pel": (6, 6, 1), "tor": -4, "head": 4, "jaw": -12, "arm": (46, 58), "bw": -160, "fa": (-22, -16, -8), "wing": 28, "wt": 12, "tail": (-6, -14), "loin": -8}
    hold = dict(draw, pel=(10, 4, 3), tor=-1, arm=(52, 54), bw=-168, wing=34, jaw=-20)
    pull = {"pel": (-16, 18, -4), "tor": -14, "head": 7, "jaw": -22, "arm": (-20, 76), "bw": -80, "fa": (14, 12, 6), "wing": 4, "wt": 0, "tail": (-10, -26), "loin": 16}
    cut = {"pel": (-34, 24, -3), "tor": -14, "head": 5, "jaw": -26, "arm": (-87, 4), "bw": 30, "fa": (28, 24, 10), "wing": -24, "wt": -12, "tail": (-14, -32), "loin": 20}
    rise = {"pel": (-34, 16, -1), "tor": -6, "head": 1, "jaw": -26, "arm": (-70, -50), "bw": 78, "fa": (30, 26, 10), "wing": -32, "wt": -16, "tail": (-12, -28), "loin": 14}
    keys = [(-0.9, FLOAT), (-0.78, dict(FLOAT, wing=36, wt=16, pel=(0, -50, 1)), "s"), (-0.66, land, "i"), (-0.46, draw, "s"), (-0.32, hold, "s"), (-0.235, pull, "i"), (-0.18, cut, "l"), (-0.12, rise, "l"), (0.0, dict(rise, wing=-36), "o"),
            (0.3, dict(rise, pel=(-26, 20, -2), arm=(-78, -30), bw=54, wing=-14, wt=-4, jaw=-10), "s"), (0.62, {"pel": (-6, 14, -1), "tor": -6, "head": 2, "wing": 12, "wt": 6, "hand": (0, 0), "bw": 6}, "s"), (1.0, {}, "s")]
    lead = [(-10, -9, 0, 0), (-0.68, -0.26, 0, 0), (-0.16, 0.34, -40, 0), (0.52, 9, 0, 0)]
    far = [(-10, -9, 0, 0), (-0.64, 9, 0, 0)]
    fx = {"eyes": [[-0.9, 0.8, "s"], [-0.3, 1.0, "s"], [0.2, 0.9, "s"], [1.0, 0.0, "s"]]}
    return vf.fly_clip(rig, "atk_grave_4", keys, lead, far, vf.still, fx, under=(-9, 0.7))


# --- Torn-Wing Nightfall --------------------------------------------------------------------------------------------------------------
NIGHT_MARCH = [[-0.55, 0.0], [-0.3, 0.0], [-0.22, 0.3], [-0.11, 1.0]]
STOOP_MARCH = [[-0.6, 0.0], [-0.36, 0.0], [-0.12, 1.0]]
OUT_OF_REACH = 400.0                                                       # how far from the hero he hangs for the quills
RISEN = dict(ALOFT, pel=(-22, -52, 5), tor=9, head=-5, wing=30, wt=14, tail=(-8, -14), loin=-2, lf=(-20, -36, -10), rf=(24, -20, 16))
PERCHED = dict(BACK, pel=(8, -72, 3), tor=2, head=2, jaw=-14, fa=(-10, -6, -2), wing=30, wt=12, tail=(6, 10), loin=-6, lf=(-20, -40, -12), rf=(22, -24, 14))


def night_1(rig) -> dict:
    """Torn-Wing Nightfall 1: he folds up in his own wings while the light goes out; two heartbeats, and he rears up under his grown wings with everything open and
    the gem held up to it (the tell); then the scythe comes down level at the hero and throws a little sun of its own."""
    fold = dict(BACK, pel=(6, 44, -3), tor=-22, head=12, jaw=0, fa=(24, 20, 10), wing=-46, wt=-24, tail=(8, 12), loin=-4)
    swell = {"pel": (4, 24, 1), "tor": -4, "head": 2, "jaw": -10, "arm": (-66, -10), "bw": 40, "fa": (-10, -8, -4), "wing": 20, "wt": 8, "tail": (-2, -8), "loin": -8}
    rear = {"pel": (8, -4, 5), "tor": 13, "head": -8, "jaw": -22, "arm": (-12, -87), "bw": 112, "fa": (-40, -28, -12), "wing": 40, "wt": 18, "tail": (-14, -34), "loin": -10}
    beat = dict(rear, pel=(10, -8, 7), tor=16, jaw=-28, wing=46, wt=22, bw=116)
    cut = {"pel": (-30, 26, -3), "tor": -15, "head": 5, "jaw": -26, "arm": (-86, -22), "bw": 44, "fa": (26, 22, 10), "wing": -24, "wt": -10, "tail": (-10, -26), "loin": 20}
    cast = dict(cut, pel=(-36, 30, -4), tor=-19, arm=(-87, -4), bw=20, wing=-36, wt=-18)
    keys = [(-1.7, {}), (-1.42, fold, "s"), (-1.12, dict(fold, pel=(6, 47, -3)), "s"), (-0.9, swell, "s"), (-0.7, rear, "o"), (-0.64, beat, "o"), (-0.5, rear, "s"), (-0.38, beat, "o"), (-0.24, dict(beat, pel=(11, -10, 7)), "s"),
            (-0.18, cut, "i"), (-0.12, cast, "l"), (0.06, dict(cast, wing=-40, jaw=-20), "o"), (0.24, dict(cast, pel=(-30, 34, -3), jaw=-10, wing=-24), "s")]
    fx = {"eyes": [[-1.7, 0.0, "s"], [-1.42, 1.0, "s"], [0.24, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_nightfall_1", keys, [(-9, -0.26, 0, 0), (-0.13, 9, -40, 0)], [(-9, 9, 6, 0)], vf.still, fx, blend=0.12, under=(-1.6, 9))


def night_2(rig) -> dict:
    """2: the scythe goes up behind him as he crouches (the tell); one beat, a black streak across the arena, and the blade comes down through the hero."""
    way = vf.way_of(NIGHT_MARCH)
    E = -way.far
    start = {"pel": (-30, 34, -3), "tor": -19, "head": 5, "jaw": -10, "arm": (-87, -4), "bw": 20, "fa": (26, 22, 10), "wing": -24, "wt": -18, "tail": (-10, -26), "loin": 20}
    cock = dict(ALOFT, pel=(-10, 40, -3), tor=-14, head=6, jaw=-14, arm=(2, -87), bw=132, wing=38, wt=18, fa=(-10, -6, -2), tail=(6, 8), loin=-4)
    dash = {"pel": (-16, -20, -8), "tor": -14, "head": 9, "jaw": -20, "arm": (-6, -87), "bw": 134, "fa": (22, 18, 10), "wing": -32, "wt": -18, "tail": (-20, -36), "loin": 26, "lf": (0, -26, 16), "rf": (44, -14, 32)}
    cut = {"pel": (-40, 20, -3), "tor": -14, "head": 5, "jaw": -22, "arm": (-87, -6), "bw": 48, "fa": (28, 24, 10), "wing": -10, "wt": -4, "tail": (-14, -32), "loin": 20}
    keys = [(-0.52, start), (-0.34, cock, "s"), (-0.28, dict(cock, pel=(-8, 43, -3), bw=137), "s"), (-0.2, dash, "o"), (-0.08, dict(dash, pel=(-14, -18, -4), wing=6, wt=4, bw=136), "s"), (0.0, cut, "i"), (0.05, dict(SUNK, wing=-34, wt=-20), "l"), (0.2, SUNK, "o")]
    fx = {"eyes": [[-0.52, 1.0, "s"], [0.2, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_nightfall_2", keys, [(-9, -0.25, -40, 0), (-0.04, 9, E + L, 0)], [(-9, -0.23, 6, 0), (-0.01, 9, E + N, 0)], way, fx, under=(-9, 9))


def night_3(rig) -> dict:
    """3: the wings go up over the sunken blade (the tell) and carry him off the floor with it: it comes up the other way through the hero, the cross is whole."""
    load = dict(SUNK, pel=(-34, 50, -3), tor=-25, head=12, jaw=-6, arm=(-82, 22), bw=-24, wing=40, wt=18, fa=(-4, -4, 0), tail=(8, 6), loin=6)
    rip = {"pel": (-40, 34, -1), "tor": -17, "head": 6, "jaw": -16, "arm": (-80, 32), "bw": 8, "fa": (14, 14, 6), "wing": 8, "wt": 4, "tail": (-4, -20), "loin": 10}
    cut = {"pel": (-40, 6, 1), "tor": -5, "head": 0, "jaw": -24, "arm": (-86, -10), "bw": 60, "fa": (30, 26, 10), "wing": -26, "wt": -14, "tail": (-14, -34), "loin": 20}
    rise = {"pel": (-34, -26, 4), "tor": 6, "head": -4, "jaw": -24, "arm": (-54, -68), "bw": 104, "fa": (32, 28, 10), "wing": -38, "wt": -20, "tail": (-8, -20), "loin": 8, "lf": (-10, -22, 12), "rf": (26, -8, 24)}
    keys = [(-0.5, SUNK), (-0.22, load, "s"), (-0.08, dict(load, pel=(-32, 53, -3), wing=45), "s"), (-0.035, rip, "l"), (0.0, cut, "l"), (0.05, rise, "l"), (0.12, dict(RISEN, pel=(-26, -48, 6), wing=-20, wt=-8), "o"), (0.2, RISEN, "s")]
    fx = {"eyes": [[-0.5, 1.0, "s"], [0.2, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_nightfall_3", keys, [(-9, 0.02, L, 0), (50, 60, 0, 0)], [(-9, 0.03, N, 0), (50, 60, 0, 0)], vf.still, fx, under=(-9, 9))


def night_4(rig) -> dict:
    """4: he throws himself back and up, and hangs there with both torn wings spread before the sun (the tell); they beat once, hard, and the quills fly."""
    push = dict(PERCHED, pel=(-6, -58, 7), tor=8, wing=-34, wt=-20, tail=(-10, -16), loin=14)
    spread = dict(PERCHED, pel=(14, -80, 8), tor=13, head=-6, jaw=-24, fa=(-44, -32, -12), wing=44, wt=22, tail=(-14, -30), loin=-12)
    hold = dict(spread, pel=(16, -84, 9), tor=15, wing=49, wt=25)
    beat = dict(PERCHED, pel=(-8, -62, -5), tor=-14, head=6, jaw=-28, fa=(24, 20, 10), wing=-38, wt=-22, tail=(-18, -36), loin=26, lf=(0, -34, 14), rf=(40, -18, 30))
    keys = [(-0.62, RISEN), (-0.5, push, "o"), (-0.34, spread, "s"), (-0.2, hold, "s"), (-0.12, beat, "i"), (-0.04, dict(beat, pel=(-10, -58, -6), wing=-46, wt=-28), "o"), (0.14, dict(PERCHED, wing=-10), "s"), (0.28, PERCHED, "s")]
    fx = {"eyes": [[-0.62, 1.0, "s"], [0.28, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_nightfall_4", keys, [(-10, -9, 0, 0), (50, 60, 0, 0)], [(-10, -9, 0, 0), (50, 60, 0, 0)], vf.still, fx, under=(-9, 9))


def night_5(rig) -> dict:
    """5: he folds his wings and stoops, the scythe drawn far back beneath him (the tell); it runs along the stones, hooks the hero and throws him up."""
    way = vf.way_of(STOOP_MARCH, OUT_OF_REACH + 1.6)
    E = -way.far
    AIR = dict(GLIDE, arm=(-50, 48), bw=-104)
    draw = dict(AIR, pel=(4, -80, -8), tor=-10, head=8, jaw=-14, arm=(46, 66), bw=-166, wing=34, wt=14, lf=(-10, -36, 8), rf=(34, -20, 26))
    stoop = dict(AIR, pel=(-8, -44, -14), tor=-14, head=12, jaw=-22, arm=(52, 62), bw=-174, wing=-30, wt=-18, tail=(-26, -44), loin=30)
    pull = {"pel": (-28, -4, -7), "tor": -20, "head": 9, "jaw": -22, "arm": (-20, 80), "bw": -84, "fa": (14, 12, 6), "wing": 8, "wt": 2, "tail": (-12, -30), "loin": 18, "lf": (-30, -8, 0), "rf": (22, -6, 10)}
    cut = {"pel": (-42, 18, -2), "tor": -12, "head": 4, "jaw": -24, "arm": (-86, 2), "bw": 34, "fa": (28, 24, 10), "wing": -20, "wt": -10, "tail": (-14, -32), "loin": 18}
    rise = dict(ALOFT, pel=(-36, 0, 2), arm=(-58, -64), bw=96, wing=-30, wt=-14)
    keys = [(-0.56, PERCHED), (-0.34, draw, "s"), (-0.16, stoop, "s"), (-0.055, pull, "i"), (0.0, cut, "l"), (0.05, rise, "l"), (0.13, dict(ALOFT, pel=(-24, -12, 5), tor=10, wing=-20), "o"), (0.24, ALOFT, "s")]
    fx = {"eyes": [[-0.56, 1.0, "s"], [0.24, 1.0, "s"]]}
    return vf.fly_clip(rig, "atk_nightfall_5", keys, [(-10, -9, 0, 0), (-0.03, 9, E + L, 0)], [(-10, -9, 0, 0), (0.0, 9, E + N, 0)], way, fx, under=(-9, 9))


def night_6(rig) -> dict:
    """6: he folds down, climbs on two beats until he hangs before his grown wings with the scythe over his head (the long tell), and comes down with the night
    itself: sun, sky and floor are cut through. He stays bowed over the blade a moment; home on the wings, the light comes back."""
    c = frenzy_5_keys()
    top = dict(c["top"], pel=(-4, -74, 7)); hold = dict(c["hold"], pel=(-2, -80, 10), wing=47)
    beat2 = dict(c["beat"], pel=(-10, -58, 3), wing=-38)
    keys = [(-0.86, ALOFT), (-0.74, c["fold"], "s"), (-0.64, c["beat"], "i"), (-0.55, dict(top, pel=(-10, -50, 5), wing=34), "o"), (-0.47, beat2, "i"), (-0.36, top, "o"), (-0.13, hold, "s"), (-0.055, dict(c["drop"], pel=(-20, -46, -12)), "i"), (0.0, c["cut"], "l"), (0.045, c["bite"], "l"), (0.18, dict(STUCK, wing=-26), "o"), (0.3, STUCK, "s"),
            (0.38, c["lift"], "s"), (0.47, c["back"], "o"), (0.57, dict(c["back"], pel=(6, -40, 3), wing=-6), "l"), (0.69, c["land"], "i"), (0.83, dict(c["land"], pel=(3, 18, 0), wing=2), "s"), (1.08, {}, "s")]
    lead = [(-9, -0.68, L, 0), (-0.01, 0.33, L, 0), (0.67, 9, 0, 0)]
    far = [(-9, -0.66, N, 0), (0.02, 0.35, N, 0), (0.7, 9, 0, 0)]
    fx = {"eyes": [[-0.86, 1.0, "s"], [0.3, 1.0, "s"], [1.08, 0.0, "s"]]}
    return vf.fly_clip(rig, "atk_nightfall_6", keys, lead, far, vf.still, fx, under=(-9, 0.62))


def build(rig, warn: list) -> dict:
    return {"atk_scythe_1": scythe_1(rig), "atk_scythe_2": scythe_2(rig),
            "atk_rend_1": rend_1(rig), "atk_rend_2": rend_2(rig), "atk_rend_3": rend_3(rig),
            "atk_gale_1": gale_1(rig), "atk_gale_2": gale_2(rig), "atk_gale_3": gale_3(rig),
            "atk_souleye_1": souleye_1(rig), "atk_souleye_2": souleye_2(rig), "atk_souleye_3": souleye_3(rig), "atk_souleye_4": souleye_4(rig),
            "atk_souleye_break": souleye_break(rig),
            "atk_frenzy_1": frenzy_1(rig), "atk_frenzy_2": frenzy_2(rig), "atk_frenzy_3": frenzy_3(rig), "atk_frenzy_4": frenzy_4(rig), "atk_frenzy_5": frenzy_5(rig),
            "atk_grave_1": grave_1(rig), "atk_grave_2": grave_2(rig), "atk_grave_3": grave_3(rig), "atk_grave_4": grave_4(rig),
            "atk_nightfall_1": night_1(rig), "atk_nightfall_2": night_2(rig), "atk_nightfall_3": night_3(rig), "atk_nightfall_4": night_4(rig), "atk_nightfall_5": night_5(rig), "atk_nightfall_6": night_6(rig)}


META = {"fx_points": {"base": ["ground", [10.0, 2.0]], "sole": ["leg_back_foot", [-12.0, 42.0]], "sole_far": ["leg_front_foot", [10.0, 32.0]], "under": ["ground", [30.0, 2.0]],
                      "talon": ["hand_front", [-28.0, 30.0]], "barb": ["whip_spike", [70.0, 0.0]], "barb_in": ["whip_spike", [8.0, 0.0]]}}
