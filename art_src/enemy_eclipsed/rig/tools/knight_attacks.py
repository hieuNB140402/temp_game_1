"""The Eclipsed Knight's attacks. His sword arm stays under the body and behind the head and the sun (the owner's rule), so the rig's own order is kept."""
import knight_pose as kp
import knight_walk as kw

FLOOR = 768.0
# ---- 1. Vanguard Cuts: he leaps in and the sword falls through the hero, then it is torn back up out of the stones ----
LOW = {"pel": (-30, 30, -2), "tor": -17, "sun": (-7, 6, 0), "hand": (2, 0), "bw": -10, "fa": (-14, -8, 6), "cape": 4, "rags": 8, "talon": 12, "tab": -6, "w": -4}   # where the first cut ends


def vanguard_1(rig) -> dict:
    """He sinks where he stands (the tell), throws himself up and over the ground between them (the game carries him: LEAP), hangs with the sword behind the sun, and comes down with it."""
    dip = {"pel": (12, 42, -2), "tor": -17, "sun": (-6, 9, 0), "hand": (16, 4), "bw": -8, "fa": (10, 6, 12), "cape": 10, "rags": 14, "talon": 18, "tab": -8, "w": -8, "pau": 4}
    held = dict(dip, pel=(16, 58, -3), tor=-21, hand=(22, 8), bw=-10)
    off = {"pel": (-12, -26, 2), "tor": -7, "sun": (6, 12, 0), "hand": (-46, -96), "bw": 58, "fa": (-20, -20, -8), "cape": 16, "rags": 22, "talon": 26, "tab": -10, "w": -14, "lf": (0, 0, -34), "rf": (0, 0, -40)}
    rise = {"pel": (-12, -84, 3), "tor": 0, "sun": (3, 6, 0), "hand": (-38, -280), "bw": 124, "fa": (6, 0, 2), "cape": 14, "rags": 18, "talon": 20, "tab": -6, "w": -10, "lf": (-34, -92, -26), "rf": (-34, -60, -58)}
    top = {"pel": (-10, -106, 4), "tor": 9, "sun": (2, -4, 0), "hand": (-10, -372), "bw": 176, "fa": (24, 16, 10), "cape": -8, "rags": -12, "talon": -14, "tab": 8, "w": 10, "pau": 8, "lf": (-44, -140, 4), "rf": (-60, -102, -52)}
    hang = dict(top, pel=(-10, -96, 5), tor=12, sun=(4, -9, 0), hand=(-2, -362), bw=184, cape=-24, rags=-32, talon=-36, tab=16, w=20, lf=(-50, -112, 8), rf=(-46, -88, -46))
    fall = {"pel": (-18, -18, 0), "tor": -4, "sun": (10, -12, 0), "hand": (-56, -252), "bw": 104, "fa": (-4, -4, 0), "cape": -32, "rags": -40, "talon": -44, "tab": 24, "w": 28, "lf": (-24, 0, 8), "rf": (6, -10, -24)}
    cut = dict(fall, pel=(-30, 20, -1), tor=-12, sun=(4, 4, 0), hand=(-44, -98), bw=46, fa=(-16, -14, -6), cape=-24, rags=-32, talon=-38, lf=(-24, 0, 0), rf=(6, 0, 0))
    past = dict(cut, pel=(-32, 34, -2), tor=-19, sun=(-4, 9, 0), hand=(-24, -22), bw=4, cape=-10, rags=-16, talon=-20)
    low = dict(LOW, lf=(-24, 0, 0), rf=(6, 0, 0))
    keys = [(-1.1, {}), (-0.86, dip, "s"), (-0.6, held, "s"), (-0.5, off, "i"), (-0.4, rise, "l"), (-0.27, top, "o"), (-0.15, hang, "s"), (-0.045, fall, "i"), (0.0, cut, "l"), (0.04, past, "l"), (0.1, dict(low, pel=(-32, 40, -3), tor=-21, sun=(-10, 11, 0)), "o"), (0.24, low, "s")]
    return kp.clip(rig, "atk_vanguard_1", [(round(k[0] + 1.1, 4), *k[1:]) if len(k) > 2 else (round(k[0] + 1.1, 4), k[1], "s") for k in keys], {}, hit=1.1, blend=0.12, tweak=lambda t, q: dict(q, legs="w") if t > 0.585 else q)


def vanguard_2(rig) -> dict:
    """The point goes into the floor beside him and is dragged back with the whole body (the tell); then it comes up through the stones and the hero and drags the fire of the ground after it."""
    L, F = -24.0, 6.0   # the feet from the last stand
    under = {"pel": (-10, 26, 0), "tor": -9, "sun": (-6, 4, 0), "tip": (430, FLOOR), "bw": -56, "fa": (-4, 0, 8), "cape": 6, "rags": 10, "talon": 12, "tab": -6}
    coil = {"pel": (10, 40, -2), "tor": -15, "sun": (-9, 8, 0), "tip": (604, FLOOR - 6), "bw": -99, "fa": (-16, -20, -10), "cape": 9, "rags": 14, "talon": 18, "tab": -10, "w": -8, "pau": 4}
    held = dict(coil, pel=(14, 45, -3), tor=-18, tip=(614, FLOOR - 6), bw=-101)
    rush = dict(coil, pel=(-12, 36, -2), tor=-17, sun=(8, 2, 0), tip=(476, FLOOR), bw=-66, cape=-12, rags=-16, talon=-18, fa=(8, 6, 6))
    scoop = dict(rush, pel=(-26, 30, -1), tor=-11, tip=(318, FLOOR), bw=-24, cape=-20, rags=-26, talon=-30)
    cut = {"pel": (-36, 12, 0), "tor": -1, "sun": (12, 8, 0), "hand": (-24, -52), "bw": 40, "fa": (22, 20, 10), "cape": -22, "rags": -30, "talon": -38, "tab": 18, "w": 18}
    rise = dict(cut, pel=(-34, -2, 2), tor=8, sun=(6, 10, 0), hand=(-54, -160), bw=92, cape=-4, rags=-14, talon=-20)
    over = {"pel": (-28, -6, 3), "tor": 13, "sun": (-6, 2, 0), "hand": (-46, -270), "bw": 138, "fa": (26, 22, 8), "cape": 12, "rags": 10, "talon": 6, "tab": -10, "w": -10}
    rest = dict(over, pel=(-24, 6, 2), tor=9, sun=(2, -5, 0), hand=(-38, -246), bw=146, cape=6, rags=12, talon=14)
    leap = {"pel": (4, -40, 3), "tor": 4, "sun": (-5, 5, 0), "hand": (-10, -96), "bw": 74, "fa": (-6, -8, 0), "cape": -18, "rags": -24, "talon": -28, "tab": 12, "w": 14}
    land = {"pel": (4, 22, -1), "tor": -8, "sun": (-4, 8, 0), "hand": (2, -6), "bw": 6, "fa": (8, 8, 12), "cape": 10, "rags": 14, "talon": 18, "tab": -8, "w": -6, "pau": 3}
    keys = [(-0.52, LOW), (-0.4, under, "s"), (-0.26, coil, "o"), (-0.12, held, "s"), (-0.055, rush, "i"), (-0.022, scoop, "l"), (0.0, cut, "l"), (0.05, rise, "l"), (0.12, over, "o"), (0.2, rest, "s"), (0.34, leap, "s"), (0.5, dict(land, pel=(4, 4, -1), tor=-5), "s"), (0.57, land, "s"), (0.7, dict(land, pel=(3, 15, 0)), "s"), (1.0, {}, "s")]   # the game takes him home from 0.22 to 0.5: he leaps back over it
    lead = [(-9, -0.05, L, 0), (0.0, 0.2, L - 26, 0), (0.32, 0.36, -34, -58), (0.5, 9, 0, 0)]; far = [(-9, 0.24, F, 0), (0.34, 0.38, -50, -66), (0.53, 9, 0, 0)]
    return kw.walk_clip(rig, "atk_vanguard_2", keys, lead, far, kw.still, {"drag": kw.on(-0.52, 1.0, (-0.4, -0.02))}, lift=40.0, tweak=lambda t, s: dict(s, legs="w") if t < 0.46 else s)


# ---- 2. Lightswallow Claw: a low leap, the claw comes up past the face and over the sun, drinks the light there, and falls straight down; then the sword goes through what is left ----
RAKED = {"pel": (-44, 40, -3), "tor": -22, "sun": (-10, 12, 0), "hand": (30, 6), "bw": 24, "fa": (14, 16, 10), "cape": 8, "rags": 14, "talon": 18, "tab": -8, "w": -6, "lf": (-40, 0, 0), "rf": (0, 0, 0)}


def claw_1(rig) -> dict:
    dip = {"pel": (14, 40, -2), "tor": -14, "sun": (-5, 8, 0), "hand": (12, 0), "bw": -4, "fa": (-30, -30, -20), "cape": 8, "rags": 12, "talon": 16, "tab": -8, "w": -10, "pau": 3}
    held = dict(dip, pel=(20, 52, -3), tor=-17, fa=(-36, -36, -26), hand=(18, 4))
    off = {"pel": (-16, -14, 0), "tor": -12, "sun": (8, 10, 0), "hand": (16, -30), "bw": 14, "fa": (4, 0, 10), "cape": 14, "rags": 20, "talon": 24, "tab": -10, "w": 4, "lf": (-20, 0, -30), "rf": (0, 0, -40)}
    over = {"pel": (-14, -64, 2), "tor": -2, "sun": (3, 0, 0), "hand": (30, -70), "bw": 20, "fa": (56, 62, 26), "cape": -6, "rags": -10, "talon": -12, "tab": 8, "w": 14, "lf": (-50, -88, 6), "rf": (-36, -56, -50)}
    reach = dict(over, pel=(-10, -40, 5), tor=8, sun=(6, -4, 0), hand=(34, -56), fa=(78, 76, 18), lf=(-46, -34, 8), rf=(-14, -34, -36))
    up = {"pel": (-2, 14, 4), "tor": 13, "sun": (9, -6, 0), "hand": (30, -14), "bw": 18, "fa": (94, 84, 4), "cape": -14, "rags": -24, "talon": -30, "tab": 12, "w": 12, "lf": (-40, 0, 0), "rf": (0, 0, -10)}
    drink = dict(up, pel=(4, 18, 5), tor=17, sun=(4, 6, 0), fa=(108, 86, -14), cape=-6, rags=-12, talon=-16)
    whip = dict(up, pel=(-14, 8, 1), tor=4, sun=(12, -8, 0), fa=(100, 74, 12), cape=-24, rags=-34, talon=-40, rf=(0, 0, -20))
    fall = dict(whip, pel=(-22, 12, 0), tor=-2, fa=(84, 62, 10), sun=(10, -4, 0))
    rake = dict(fall, pel=(-40, 28, -2), tor=-14, sun=(4, 6, 0), fa=(56, 34, -14), hand=(34, -8), cape=-26, rags=-34, talon=-40, rf=(0, 0, 0))
    past = dict(rake, pel=(-46, 42, -3), tor=-22, sun=(-4, 12, 0), fa=(22, 16, 4), cape=-10, rags=-18, talon=-22)
    keys = [(-1.15, {}), (-0.95, dip, "s"), (-0.72, held, "s"), (-0.62, off, "i"), (-0.48, over, "o"), (-0.4, reach, "s"), (-0.3, up, "s"), (-0.1, drink, "s"), (-0.05, whip, "i"), (-0.032, fall, "l"), (0.0, rake, "l"), (0.05, past, "l"), (0.12, dict(RAKED, pel=(-46, 47, -4), tor=-25), "o"), (0.26, RAKED, "s")]
    return kp.clip(rig, "atk_claw_1", [(round(k[0] + 1.15, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {}, hit=1.15, blend=0.12, tweak=lambda t, q: dict(q, legs="w") if t > 0.515 else q)


def claw_2(rig) -> dict:
    """The point is already level behind him when he looks up; the whole body goes in after it."""
    draw = {"pel": (6, 28, 1), "tor": 6, "sun": (-4, 4, 0), "hand": (88, -38), "bw": 28, "fa": (62, 34, 8), "cape": 6, "rags": 10, "talon": 12, "tab": -4, "lf": (-40, 0, 0), "rf": (0, 0, 0), "pau": 6}
    held = dict(draw, pel=(16, 34, 2), tor=10, hand=(104, -36), bw=28, fa=(70, 38, 14), w=4)
    go = dict(held, pel=(-10, 26, 0), tor=0, sun=(10, 0, 0), hand=(30, -56), bw=31, fa=(30, 16, 4), cape=-16, rags=-22, talon=-26, tab=10, w=14)
    stab = {"pel": (-52, 30, -2), "tor": -12, "sun": (8, 4, 0), "hand": (-128, -76), "bw": 32, "fa": (-26, -24, -10), "cape": -26, "rags": -36, "talon": -42, "tab": 18, "w": 22, "lf": (-64, 0, 0), "rf": (0, 0, -16)}
    deep = dict(stab, pel=(-60, 35, -3), tor=-15, sun=(-4, 10, 0), hand=(-140, -68), cape=-10, rags=-18, talon=-22, w=6)
    keys = [(-0.62, RAKED), (-0.42, draw, "s"), (-0.14, held, "s"), (-0.05, go, "i"), (0.0, stab, "l"), (0.06, deep, "o"), (0.2, dict(deep, pel=(-54, 32, -2)), "s"), (0.34, BACK, "s"), (0.5, dict(HOME, pel=(4, 4, -1), tor=-5), "s"), (0.57, HOME, "s"), (0.7, dict(HOME, pel=(3, 15, 0)), "s"), (1.0, {}, "s")]
    return kp.clip(rig, "atk_claw_2", [(round(k[0] + 0.62, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {}, hit=0.62, tweak=lambda t, q: dict(q, legs="w") if t < 1.08 else q)


# the leap home, 0.34 and 0.57 s after the last blow
BACK = {"pel": (4, -40, 3), "tor": 4, "sun": (-5, 5, 0), "hand": (-10, -96), "bw": 74, "fa": (-6, -8, 0), "cape": -18, "rags": -24, "talon": -28, "tab": 12, "w": 14, "lf": (-34, -58, 0), "rf": (-50, -66, -20)}
HOME = {"pel": (4, 22, -1), "tor": -8, "sun": (-4, 8, 0), "hand": (2, -6), "bw": 6, "fa": (8, 8, 12), "cape": 10, "rags": 14, "talon": 18, "tab": -8, "w": -6, "pau": 3}


# ---- 3. Eclipse Fall: he lays the claw on the sun and it swells; it throws two blades of its own fire; then he pours it into the sword, leaps, and brings the night down ----
FLUNG = {"pel": (-18, 26, -1), "tor": -9, "sun": (-14, 2, 0), "ss": 1.3, "hand": (24, -4), "bw": -6, "fa": (62, 46, 14), "cape": 8, "rags": 14, "talon": 18, "tab": -6, "w": -8}
DRAWN = {"pel": (10, 14, 3), "tor": 12, "sun": (10, -6, 0), "ss": 1.62, "hand": (12, 2), "bw": -10, "fa": (106, 86, -14), "cape": -6, "rags": -12, "talon": -16, "tab": 6, "w": 10, "pau": 4}
FLING = {"pel": (-12, 20, 0), "tor": -2, "sun": (-20, 0, 0), "ss": 1.42, "hand": (18, -2), "bw": -6, "fa": (84, 60, 26), "cape": -14, "rags": -22, "talon": -28, "tab": 12, "w": 16}


def eclipse_1(rig) -> dict:
    grip = {"pel": (4, 16, 1), "tor": 3, "sun": (2, 2, 0), "ss": 1.0, "hand": (10, 0), "bw": -8, "fa": (56, 60, 24), "cape": 2, "rags": 4, "talon": 6, "w": 4}
    laid = dict(grip, pel=(6, 18, 2), tor=7, fa=(98, 84, 2), ss=1.06)
    keys = [(-1.35, {}), (-1.12, grip, "s"), (-0.94, laid, "s"), (-0.62, dict(DRAWN, ss=1.5), "s"), (-0.34, DRAWN, "s"), (-0.24, FLING, "i"), (-0.1, dict(FLUNG, tor=-12), "o"), (0.0, FLUNG, "s"), (0.3, dict(FLUNG, ss=1.24), "s")]
    return kp.clip(rig, "atk_eclipse_1", [(round(k[0] + 1.35, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {}, hit=1.35, blend=0.12)


def eclipse_2(rig) -> dict:
    keys = [(-0.5, FLUNG), (-0.34, dict(DRAWN, ss=1.55), "s"), (-0.24, FLING, "i"), (-0.1, dict(FLUNG, tor=-13, ss=1.2), "o"), (0.0, dict(FLUNG, ss=1.15), "s"), (0.3, dict(FLUNG, ss=1.1), "s")]
    return kp.clip(rig, "atk_eclipse_2", [(round(k[0] + 0.5, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {}, hit=0.5)


def eclipse_3(rig) -> dict:
    """nova: the sword wearing the eclipse. The sun is gone from his collar until he has landed at home again."""
    sheath = {"pel": (6, 16, 2), "tor": 8, "sun": (4, -2, 0), "ss": 1.2, "hand": (-22, -236), "bw": 150, "fa": (100, 82, -4), "cape": -4, "rags": -8, "talon": -10, "w": 8}
    pour = dict(sheath, pel=(8, 10, 4), tor=12, sun=(0, -20, 0), ss=0.45, hand=(-14, -262), bw=146, fa=(110, 84, -16))
    dip = {"pel": (16, 54, -2), "tor": -10, "ss": 0.0, "hand": (4, -196), "bw": 160, "fa": (24, 16, 16), "cape": 10, "rags": 14, "talon": 18, "tab": -8, "w": -8, "pau": 6}
    off = {"pel": (-12, -26, 2), "tor": -5, "ss": 0.0, "hand": (-20, -270), "bw": 152, "fa": (-20, -20, -8), "cape": 16, "rags": 22, "talon": 26, "tab": -10, "w": -14, "lf": (0, 0, -34), "rf": (0, 0, -40)}
    top = {"pel": (-10, -100, 4), "tor": 10, "ss": 0.0, "hand": (-6, -366), "bw": 172, "fa": (24, 16, 10), "cape": -8, "rags": -12, "talon": -14, "tab": 8, "w": 10, "pau": 8, "lf": (-44, -134, 4), "rf": (-60, -96, -52)}
    hang = dict(top, pel=(-10, -92, 5), tor=14, hand=(2, -358), bw=186, cape=-24, rags=-32, talon=-36, tab=16, w=20, lf=(-50, -108, 8), rf=(-46, -84, -46))
    fall = {"pel": (-18, -18, 0), "tor": -4, "ss": 0.0, "hand": (-56, -252), "bw": 108, "fa": (-4, -4, 0), "cape": -32, "rags": -40, "talon": -44, "tab": 24, "w": 28, "lf": (-24, 0, 8), "rf": (6, -10, -24)}
    cut = dict(fall, pel=(-34, 24, -1), tor=-14, hand=(-52, -84), bw=38, fa=(-22, -20, -8), cape=-26, rags=-34, talon=-40, lf=(-24, 0, 0), rf=(6, 0, 0))
    deep = {"pel": (-40, 52, -4), "tor": -26, "ss": 0.0, "hand": (-34, 10), "bw": -4, "fa": (-34, -28, -12), "cape": -8, "rags": -14, "talon": -18, "tab": -6, "w": 4, "lf": (-24, 0, 0), "rf": (6, 0, 0)}
    keys = [(-1.1, dict(FLUNG, ss=1.15)), (-0.9, sheath, "s"), (-0.72, pour, "s"), (-0.66, dict(pour, ss=0.0), "l"), (-0.54, dip, "s"), (-0.46, off, "i"), (-0.27, top, "o"), (-0.15, hang, "s"), (-0.045, fall, "i"), (0.0, cut, "l"), (0.045, deep, "l"),
            (0.2, dict(deep, pel=(-38, 48, -4)), "s"), (0.36, dict(BACK, ss=0.0), "s"), (0.5, dict(HOME, pel=(4, 4, -1), tor=-5, ss=0.0), "s"), (0.57, dict(HOME, ss=0.0), "s"), (0.62, dict(HOME, ss=0.05), "s"), (0.78, dict(HOME, pel=(3, 15, 0), ss=1.16), "o"), (0.9, dict(pel=(2, 8, 0), ss=0.97), "s"), (1.1, {}, "s")]
    on = lambda *sp: kw.on(-1.1, 1.1, *sp); shift = lambda tr: [[round(a + 1.1, 4), v, e] for a, v, e in tr]
    return kp.clip(rig, "atk_eclipse_3", [(round(k[0] + 1.1, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {"nova": shift(on((-0.7, 0.2))), "blaze": shift(on((-1.1, -0.7), (0.2, 1.1))), "corona": shift(on((-1.1, -0.68), (0.62, 1.1)))}, hit=1.1, tweak=lambda t, q: dict(q, legs="w") if 0.645 < t < 1.56 else q)


def build(rig) -> dict: return {"atk_vanguard_1": vanguard_1(rig), "atk_vanguard_2": vanguard_2(rig), "atk_claw_1": claw_1(rig), "atk_claw_2": claw_2(rig),
                                      "atk_eclipse_1": eclipse_1(rig), "atk_eclipse_2": eclipse_2(rig), "atk_eclipse_3": eclipse_3(rig)}


V = "res://assets/sprites/vfx/enemy_eclipsed_knight/"
META = {"loops": [{"param": "drag", "sheet": V + "drag_sparks", "at": "sword_tip", "loop": True, "level": True}, {"param": "nova", "sheet": V + "nova", "at": "fist", "loop": True}]}
