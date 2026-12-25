"""The Eclipsed Knight's attacks. His sword arm stays under the body and behind the head and the sun (the owner's rule), so the rig's own order is kept."""
import knight_pose as kp
import knight_walk as kw

FLOOR = 768.0
# ---- 1. Vanguard Cut and Pierce: he leaps in and the sword falls through the hero into the floor; hanging on it he drives the claw through him ----
LOW = {"pel": (-34, 42, -4), "tor": -24, "sun": (-9, 9, 0), "tip": (226, FLOOR), "bw": -5, "fa": (-22, -14, 6), "cape": 6, "rags": 10, "talon": 14, "tab": -8, "w": -4}   # where the first cut ends: the point in the stones


def vanguard_1(rig) -> dict:
    """He folds down over his front knee, claw on the stones like a beast about to spring (the tell); throws himself up and over (the game carries him: LEAP), opens like a bow with the greatsword
    behind the sun, and the whole body snaps shut round the cut: chest over the knees, the point through the hero and into the floor."""
    dip = {"pel": (16, 48, -5), "tor": -24, "sun": (-9, 12, 0), "hand": (24, 2), "bw": -4, "fa": (18, 14, 12), "cape": 14, "rags": 20, "talon": 24, "tab": -10, "w": -10, "pau": 6}
    held = dict(dip, pel=(24, 68, -7), tor=-30, sun=(-12, 16, 0), hand=(36, 4), bw=-3, fa=(24, 20, 16))
    off = {"pel": (-18, -34, -4), "tor": -20, "sun": (14, 20, 0), "hand": (-52, -92), "bw": 50, "fa": (-34, -34, -18), "cape": 24, "rags": 32, "talon": 36, "tab": -16, "w": -20, "lf": (0, 0, -36), "rf": (4, 0, -46)}
    rise = {"pel": (-14, -98, 6), "tor": 4, "sun": (6, 14, 0), "hand": (-40, -292), "bw": 128, "fa": (-52, -50, -24), "cape": 20, "rags": 26, "talon": 30, "tab": -8, "w": -14, "lf": (-30, -98, -30), "rf": (-14, -56, -66)}
    top = {"pel": (-8, -126, 12), "tor": 21, "sun": (-6, -2, 0), "hand": (14, -392), "bw": 196, "fa": (-76, -58, -20), "cape": -10, "rags": -14, "talon": -16, "tab": 12, "w": 14, "pau": 14, "lf": (-56, -160, 10), "rf": (-14, -96, -70)}
    hang = dict(top, pel=(-8, -118, 14), tor=26, sun=(-2, -12, 0), hand=(24, -380), bw=208, fa=(-84, -62, -16), cape=-30, rags=-40, talon=-46, tab=22, w=26, lf=(-62, -136, 14), rf=(-8, -88, -62))
    fall = {"pel": (-22, -44, -5), "tor": -12, "sun": (22, -16, 0), "hand": (-58, -286), "bw": 114, "fa": (-40, -30, -6), "cape": -44, "rags": -54, "talon": -58, "tab": 32, "w": 34, "lf": (-34, -26, 10), "rf": (12, -22, -30), "pau": -6}
    cut = dict(fall, pel=(-36, 18, -7), tor=-24, sun=(12, 6, 0), hand=(-58, -112), bw=48, fa=(-34, -22, 0), cape=-38, rags=-48, talon=-54, lf=(-30, 0, 0), rf=(14, 0, 0))
    past = dict(cut, pel=(-40, 46, -8), tor=-32, sun=(-4, 14, 0), hand=(-26, -26), bw=8, cape=-20, rags=-28, talon=-34)
    low = dict(LOW, lf=(-30, 0, 0), rf=(14, 0, 0))
    keys = [(-1.1, {}), (-0.86, dip, "s"), (-0.6, held, "s"), (-0.5, off, "i"), (-0.4, rise, "l"), (-0.27, top, "o"), (-0.13, hang, "s"), (-0.045, fall, "i"), (0.0, cut, "l"), (0.035, past, "l"), (0.08, dict(low, pel=(-42, 62, -9), tor=-36, sun=(-16, 20, 0), cape=4, rags=6), "o"), (0.17, dict(low, pel=(-36, 36, -3), tor=-20), "s"), (0.26, low, "s")]
    return kp.clip(rig, "atk_vanguard_1", [(round(k[0] + 1.1, 4), *k[1:]) if len(k) > 2 else (round(k[0] + 1.1, 4), k[1], "s") for k in keys], {}, hit=1.1, blend=0.12, tweak=lambda t, q: dict(q, legs="w") if t > 0.585 else q)


def vanguard_2(rig) -> dict:
    """The greatsword stays where it bit into the floor and he hangs his weight on it; the claw goes back, elbow high, fingers closing to a point (the tell), then hips, chest and shoulder drive it straight
    through the hero to the wrist. He turns it in the wound, tears it out, and rips the sword free as he leaps back."""
    L, F = -30.0, 14.0; P = LOW["tip"]   # the feet and the point from the last stand
    under = {"pel": (-22, 40, -1), "tor": -13, "sun": (-6, 4, 0), "tip": P, "bw": -9, "fa": (-58, 60, 16), "cape": 0, "rags": 4, "talon": 8, "tab": -6}
    coil = {"pel": (4, 44, 5), "tor": 7, "sun": (-12, 4, 0), "tip": P, "bw": -20, "fa": (-104, 142, 22), "cape": -4, "rags": 2, "talon": 4, "tab": -10, "w": -10, "pau": 12}
    held = dict(coil, pel=(12, 52, 6), tor=11, sun=(-7, 8, 0), bw=-23, fa=(-116, 152, 26), pau=17)
    rush = dict(coil, pel=(-26, 40, -2), tor=-8, sun=(20, -4, 0), bw=-8, fa=(-20, 84, 8), cape=-22, rags=-30, talon=-34, tab=20, w=22, pau=4)
    stab = {"pel": (-72, 38, -7), "tor": -20, "sun": (30, 2, 0), "tip": P, "bw": 8, "fa": (88, 14, -8), "cape": -40, "rags": -52, "talon": -58, "tab": 30, "w": 32, "pau": -8}
    deep = dict(stab, pel=(-84, 42, -8), tor=-24, sun=(4, 12, 0), fa=(96, 9, -10), cape=-22, rags=-32, talon=-38, w=12)
    turn = dict(deep, pel=(-80, 46, -7), tor=-22, sun=(-6, 8, 0), fa=(88, 18, 24), cape=-6, rags=-10, talon=-14, w=0)
    tear = {"pel": (-40, 26, 3), "tor": 4, "sun": (-16, 4, 0), "tip": P, "bw": -8, "fa": (-20, 50, 26), "cape": 14, "rags": 20, "talon": 26, "tab": -14, "w": -16, "pau": 10}
    leap = {"pel": (4, -48, 5), "tor": 4, "sun": (-6, 6, 0), "hand": (-10, -110), "bw": 80, "fa": (-16, -16, 0), "cape": -24, "rags": -30, "talon": -34, "tab": 14, "w": 18}
    land = {"pel": (6, 34, -3), "tor": -15, "sun": (-6, 14, 0), "hand": (4, -14), "bw": 8, "fa": (12, 14, 18), "cape": 14, "rags": 20, "talon": 24, "tab": -10, "w": -8, "pau": 5}
    keys = [(-0.52, LOW), (-0.42, under, "s"), (-0.27, coil, "o"), (-0.1, held, "s"), (-0.045, rush, "i"), (0.0, stab, "l"), (0.05, deep, "o"), (0.13, turn, "s"), (0.21, tear, "i"), (0.34, leap, "s"), (0.5, dict(land, pel=(4, 4, -1), tor=-7), "s"), (0.57, land, "s"), (0.7, dict(land, pel=(3, 16, 0), tor=-8), "s"), (1.0, {}, "s")]   # the game takes him home from 0.22 to 0.5: he leaps back over it
    lead = [(-9, -0.06, L, 0), (0.0, 0.2, L - 44, 0), (0.32, 0.36, -34, -58), (0.5, 9, 0, 0)]; far = [(-9, 0.24, F, 0), (0.34, 0.38, -50, -66), (0.53, 9, 0, 0)]
    return kw.walk_clip(rig, "atk_vanguard_2", keys, lead, far, kw.still, {}, lift=40.0, tweak=lambda t, s: dict(s, legs="w") if t < 0.46 else s)


# ---- 2. Lightswallow Claw: he springs in and plants the greatsword before him; leaning on it the claw climbs over the sun, drinks the light there, crushes it and falls; he tears the sword out as he recoils, levels it at the hip and runs it through ----
POST = (232, FLOOR)   # where the point stands in the stones
RAKED = {"pel": (-46, 46, -5), "tor": -29, "sun": (-12, 14, 0), "tip": POST, "bw": -8, "fa": (10, 10, 10), "cape": 10, "rags": 16, "talon": 20, "tab": -10, "w": -8, "lf": (-44, 0, 0), "rf": (6, 0, 0)}


def claw_1(rig) -> dict:
    """The tell is the empty hand: it goes back low while he sinks. In the air the sword hangs under him, point down; it is driven into the floor as he lands and holds him up while the claw opens above the sun."""
    dip = {"pel": (18, 44, -4), "tor": -20, "sun": (-7, 11, 0), "hand": (22, 0), "bw": -4, "fa": (-46, -42, -24), "cape": 12, "rags": 18, "talon": 22, "tab": -10, "w": -12, "pau": 6}
    held = dict(dip, pel=(28, 62, -6), tor=-26, sun=(-10, 15, 0), hand=(34, 4), bw=-3, fa=(-58, -52, -30))
    off = {"pel": (-18, -26, -3), "tor": -17, "sun": (12, 16, 0), "hand": (-6, -46), "bw": 4, "fa": (-6, -4, 6), "cape": 22, "rags": 30, "talon": 34, "tab": -14, "w": -14, "lf": (-10, 0, -34), "rf": (2, 0, -44)}
    over = {"pel": (-14, -92, 5), "tor": 3, "sun": (4, 8, 0), "hand": (-14, -110), "bw": -8, "fa": (58, 62, 26), "cape": -4, "rags": -8, "talon": -10, "tab": 6, "w": 10, "lf": (-52, -118, 6), "rf": (-26, -70, -58)}
    reach = dict(over, pel=(-10, -56, 9), tor=14, sun=(4, -6, 0), hand=(4, -84), bw=-13, fa=(84, 78, 18), cape=-22, rags=-30, talon=-36, tab=18, w=20, lf=(-50, -50, 8), rf=(-8, -44, -40))
    up = {"pel": (0, 18, 6), "tor": 19, "sun": (5, 2, 0), "tip": POST, "bw": -13, "fa": (98, 84, 2), "cape": -18, "rags": -28, "talon": -34, "tab": 14, "w": 12, "pau": 8, "lf": (-44, 0, 0), "rf": (6, 0, -8)}
    drink = dict(up, pel=(6, 24, 7), tor=24, sun=(-3, 9, 0), bw=-11, fa=(114, 88, -16), cape=-8, rags=-14, talon=-18, pau=12)
    whip = dict(up, pel=(-16, 8, 0), tor=5, sun=(18, -8, 0), bw=-12, fa=(104, 74, 14), cape=-32, rags=-42, talon=-48, tab=24, w=26, rf=(6, 0, -22), pau=-2)
    fall = dict(whip, pel=(-26, 12, -3), tor=-6, fa=(84, 58, 12), sun=(20, -4, 0))
    rake = dict(fall, pel=(-46, 32, -6), tor=-22, sun=(10, 8, 0), bw=-9, fa=(54, 30, -14), cape=-38, rags=-48, talon=-54, rf=(6, 0, 0))
    past = dict(rake, pel=(-52, 50, -8), tor=-33, sun=(-4, 16, 0), bw=-6, fa=(16, 10, 6), cape=-18, rags=-26, talon=-30)
    keys = [(-1.15, {}), (-0.92, dip, "s"), (-0.72, held, "s"), (-0.62, off, "i"), (-0.48, over, "o"), (-0.4, reach, "s"), (-0.29, up, "i"), (-0.1, drink, "o"), (-0.05, whip, "i"), (-0.032, fall, "l"), (0.0, rake, "l"), (0.04, past, "l"), (0.09, dict(RAKED, pel=(-54, 62, -9), tor=-37, bw=-4, sun=(-16, 21, 0)), "o"), (0.18, dict(RAKED, pel=(-44, 38, -4), tor=-24), "s"), (0.26, RAKED, "s")]
    return kp.clip(rig, "atk_claw_1", [(round(k[0] + 1.15, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {}, hit=1.15, blend=0.12, tweak=lambda t, q: dict(q, legs="w") if t > 0.515 else q)


def claw_2(rig) -> dict:
    """He tears the point out of the stones as he springs well back, draws the hilt to his hip with the elbow behind him and the claw held out along the line (the tell), sinks on the back leg; then shoulder, elbow and
    blade come into one straight line through the hero."""
    hop = {"pel": (74, -2, 4), "tor": -2, "sun": (-14, 6, 0), "hand": (82, -52), "bw": 16, "fa": (30, 26, 12), "cape": -20, "rags": -28, "talon": -32, "tab": 10, "w": 14, "lf": (44, -36, 8), "rf": (104, -24, -14)}
    draw = {"pel": (158, 38, 4), "tor": 6, "sun": (-6, 9, 0), "hand": (166, -30), "bw": 45, "fa": (78, 40, 6), "cape": 8, "rags": 12, "talon": 16, "tab": -6, "w": -8, "lf": (110, 0, 0), "rf": (166, 0, 0), "pau": 8}
    held = dict(draw, pel=(172, 52, 6), tor=11, sun=(-3, 11, 0), hand=(188, -26), bw=46, fa=(88, 44, 12), cape=12, rags=18, talon=22, w=-10, pau=12)
    go = dict(held, pel=(82, 38, -2), tor=-8, sun=(22, -2, 0), hand=(36, -62), bw=42, fa=(26, 12, 0), cape=-24, rags=-32, talon=-38, tab=16, w=22, lf=(46, -22, 10), rf=(156, 0, -16), pau=0)
    stab = {"pel": (12, 42, -7), "tor": -21, "sun": (28, 4, 0), "hand": (-158, -106), "bw": 37, "fa": (-44, -38, -16), "cape": -42, "rags": -54, "talon": -60, "tab": 30, "w": 34, "lf": (-10, 0, 0), "rf": (114, 0, -22), "pau": -8}
    deep = dict(stab, pel=(2, 48, -8), tor=-26, sun=(2, 14, 0), hand=(-174, -94), cape=-22, rags=-32, talon=-38, w=12)
    wrench = dict(deep, pel=(12, 44, -6), tor=-21, sun=(-7, 9, 0), hand=(-134, -96), bw=43, cape=-4, rags=-8, talon=-12, w=0)
    keys = [(-0.62, RAKED), (-0.55, dict(RAKED, pel=(-34, 52, -4), tor=-24, bw=-6), "s"), (-0.44, hop, "i"), (-0.32, draw, "o"), (-0.12, held, "s"), (-0.045, go, "i"), (0.0, stab, "l"), (0.05, deep, "o"), (0.17, wrench, "s"), (0.34, BACK, "s"), (0.5, dict(HOME, pel=(4, 4, -1), tor=-5), "s"), (0.57, HOME, "s"), (0.7, dict(HOME, pel=(3, 15, 0)), "s"), (1.0, {}, "s")]
    return kp.clip(rig, "atk_claw_2", [(round(k[0] + 0.62, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {}, hit=0.62, tweak=lambda t, q: dict(q, legs="w") if t < 1.08 else q)


# the leap home, 0.34 and 0.57 s after the last blow
BACK = {"pel": (4, -40, 3), "tor": 4, "sun": (-5, 5, 0), "hand": (-10, -96), "bw": 74, "fa": (-6, -8, 0), "cape": -18, "rags": -24, "talon": -28, "tab": 12, "w": 14, "lf": (-34, -58, 0), "rf": (-50, -66, -20)}
HOME = {"pel": (4, 22, -1), "tor": -8, "sun": (-4, 8, 0), "hand": (2, -6), "bw": 6, "fa": (8, 8, 12), "cape": 10, "rags": 14, "talon": 18, "tab": -8, "w": -6, "pau": 3}


# ---- 3. Eclipse Fall: propped on his sword he lays the claw on the sun and it swells; it throws two blades of its own fire; then he pours it into the sword, leaps, and brings the night down ----
PROP = (187, 765)   # the point where he stands at rest
FLUNG = {"pel": (-34, 34, -4), "tor": -21, "sun": (-20, 6, 0), "ss": 1.3, "tip": PROP, "bw": -4, "fa": (44, 26, -6), "cape": 12, "rags": 18, "talon": 22, "tab": -10, "w": -10, "pau": -4}
DRAWN = {"pel": (2, 36, 5), "tor": 18, "sun": (6, -4, 0), "ss": 1.62, "tip": (208, 765), "bw": -23, "fa": (112, 86, -14), "cape": -10, "rags": -18, "talon": -22, "tab": 10, "w": 14, "pau": 10}
FLING = {"pel": (-22, 22, -1), "tor": -7, "sun": (-26, -4, 0), "ss": 1.44, "tip": PROP, "bw": -9, "fa": (92, 62, 24), "cape": -30, "rags": -40, "talon": -46, "tab": 22, "w": 26}


def eclipse_1(rig) -> dict:
    grip = {"pel": (6, 18, 1), "tor": 3, "sun": (2, 2, 0), "ss": 1.0, "tip": PROP, "bw": -7, "fa": (58, 62, 24), "cape": 4, "rags": 6, "talon": 8, "w": 4}
    laid = dict(grip, pel=(12, 24, 3), tor=11, bw=-11, fa=(100, 84, 2), ss=1.06, pau=6)
    keys = [(-1.35, {}), (-1.12, grip, "s"), (-0.94, laid, "s"), (-0.62, dict(DRAWN, pel=(6, 28, 4), tor=17, bw=-20, ss=1.5), "s"), (-0.34, DRAWN, "s"), (-0.24, FLING, "i"), (-0.16, dict(FLUNG, pel=(-42, 42, -6), tor=-28, sun=(-26, 12, 0), cape=-18, rags=-26, talon=-32, w=14), "o"), (0.0, FLUNG, "s"), (0.3, dict(FLUNG, tor=-18, ss=1.24), "s")]
    return kp.clip(rig, "atk_eclipse_1", [(round(k[0] + 1.35, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {}, hit=1.35, blend=0.12)


def eclipse_2(rig) -> dict:
    """The second comes backhanded: the claw drops low behind him and tears the blade up out of the sun."""
    wind = {"pel": (10, 40, 3), "tor": 4, "sun": (-10, 8, 0), "ss": 1.5, "tip": PROP, "bw": -13, "fa": (-34, 10, 20), "cape": 14, "rags": 20, "talon": 24, "tab": -10, "w": -14, "pau": 8}
    whip = dict(FLING, pel=(-20, 20, 0), tor=-4, bw=-10, fa=(48, 24, -20))
    up = dict(FLUNG, pel=(-30, 24, -3), tor=-13, ss=1.2, sun=(-14, -4, 0), bw=-8, fa=(82, 44, 10), cape=-16, rags=-24, talon=-30, w=12)
    keys = [(-0.5, dict(FLUNG, tor=-18, ss=1.24)), (-0.32, wind, "s"), (-0.24, whip, "i"), (-0.14, up, "o"), (0.0, dict(up, pel=(-26, 26, -2), ss=1.15, cape=4, rags=6, talon=8, w=-4), "s"), (0.3, dict(FLUNG, pel=(-18, 26, -1), tor=-9, ss=1.1), "s")]
    return kp.clip(rig, "atk_eclipse_2", [(round(k[0] + 0.5, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {}, hit=0.5)


def eclipse_3(rig) -> dict:
    """nova: the sword wearing the eclipse. The sun is gone from his collar until he has landed at home again."""
    N = {"ss": 0.0}
    sheath = {"pel": (12, 22, 3), "tor": 10, "sun": (4, -2, 0), "ss": 1.2, "hand": (-34, -226), "bw": 140, "fa": (100, 82, -4), "cape": -4, "rags": -8, "talon": -10, "w": 8, "pau": 8}
    pour = dict(sheath, pel=(16, 18, 5), tor=16, sun=(-8, -16, 0), ss=0.45, hand=(-28, -248), bw=138, fa=(112, 86, -16))
    dip = {"pel": (22, 66, -5), "tor": -23, **N, "hand": (-10, -170), "bw": 158, "fa": (24, 20, 16), "cape": 14, "rags": 20, "talon": 24, "tab": -10, "w": -12, "pau": 8}
    off = {"pel": (-16, -32, -2), "tor": -12, **N, "hand": (-48, -250), "bw": 138, "fa": (-34, -34, -14), "cape": 24, "rags": 32, "talon": 36, "tab": -16, "w": -20, "lf": (0, 0, -36), "rf": (4, 0, -46)}
    top = {"pel": (-10, -140, 9), "tor": 16, **N, "hand": (8, -400), "bw": 190, "fa": (96, 80, 6), "cape": -6, "rags": -10, "talon": -12, "tab": 10, "w": 12, "pau": 12, "lf": (-50, -168, 12), "rf": (-16, -108, -70)}   # sword and claw go up together
    hang = dict(top, pel=(-2, -138, 17), tor=31, hand=(46, -372), bw=226, fa=(122, 90, -20), cape=-22, rags=-30, talon=-34, tab=20, w=22, pau=18, lf=(-66, -150, 20), rf=(6, -104, -76))   # bent back like a drawn bow, the blade down behind him
    tight = dict(hang, pel=(2, -132, 19), tor=35, hand=(52, -364), bw=232, fa=(126, 92, -24))
    fall = {"pel": (-24, -66, -4), "tor": -6, **N, "hand": (-50, -310), "bw": 122, "fa": (88, 60, 14), "cape": -54, "rags": -66, "talon": -70, "tab": 40, "w": 42, "lf": (-38, -34, 12), "rf": (10, -34, -36), "pau": -8}   # hips first, then chest, the arms last
    cut = dict(fall, pel=(-42, 22, -9), tor=-30, hand=(-64, -100), bw=42, fa=(44, 24, -6), cape=-48, rags=-60, talon=-66, lf=(-34, 0, 0), rf=(14, 0, 0))
    past = dict(cut, pel=(-48, 60, -11), tor=-42, hand=(-30, -14), bw=2, fa=(4, 0, 10), cape=-34, rags=-44, talon=-50)
    bowed = dict(LOW, **N, fa=(-6, -4, 14), lf=(-34, 0, 0), rf=(14, 0, 0)); bowed.pop("sun")
    keys = [(-1.1, dict(FLUNG, pel=(-18, 26, -1), tor=-9, ss=1.1)), (-0.9, sheath, "s"), (-0.72, pour, "s"), (-0.66, dict(pour, ss=0.0), "l"), (-0.54, dip, "s"), (-0.46, off, "i"), (-0.37, dict(top, pel=(-14, -108, 4), tor=3, hand=(-38, -310), bw=138, fa=(40, 40, 20), cape=22, rags=28, talon=32), "l"), (-0.26, top, "o"), (-0.15, hang, "s"), (-0.055, tight, "s"), (-0.022, fall, "i"), (0.0, cut, "l"), (0.03, past, "l"),
            (0.07, dict(bowed, pel=(-52, 78, -12), tor=-46, cape=8, rags=10, talon=12), "o"), (0.13, dict(bowed, pel=(-42, 48, -6), tor=-31, cape=14, rags=20, talon=24), "s"), (0.22, dict(bowed, pel=(-42, 56, -7), tor=-36), "s"), (0.36, dict(BACK, ss=0.0), "s"), (0.5, dict(HOME, pel=(4, 4, -1), tor=-5, ss=0.0), "s"), (0.57, dict(HOME, ss=0.0), "s"), (0.62, dict(HOME, ss=0.05), "s"), (0.78, dict(HOME, pel=(3, 15, 0), ss=1.16), "o"), (0.9, dict(pel=(2, 8, 0), ss=0.97), "s"), (1.1, {}, "s")]
    on = lambda *sp: kw.on(-1.1, 1.1, *sp); shift = lambda tr: [[round(a + 1.1, 4), v, e] for a, v, e in tr]
    return kp.clip(rig, "atk_eclipse_3", [(round(k[0] + 1.1, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys], {"nova": shift(on((-0.7, 0.2))), "blaze": shift(on((-1.1, -0.7), (0.2, 1.1))), "corona": shift(on((-1.1, -0.68), (0.62, 1.1)))}, hit=1.1, tweak=lambda t, q: dict(q, legs="w") if 0.645 < t < 1.56 else q)


def build(rig) -> dict: return {"atk_vanguard_1": vanguard_1(rig), "atk_vanguard_2": vanguard_2(rig), "atk_claw_1": claw_1(rig), "atk_claw_2": claw_2(rig),
                                      "atk_eclipse_1": eclipse_1(rig), "atk_eclipse_2": eclipse_2(rig), "atk_eclipse_3": eclipse_3(rig)}


V = "res://assets/sprites/vfx/enemy_eclipsed_knight/"
META = {"loops": [{"param": "nova", "sheet": V + "nova", "at": "fist", "loop": True}]}
