"""How the Eclipsed Knight comes into a fight (rig clip "enter", UnitEntrance): he leaps in from the right the way he was taught to step forward, first; the greatsword goes through the
place in front of the line and into the floor; the dead sun flares; then he moves one step to his left (to the right on the screen) and leaves the gap at his right side, just wide enough for one
man and a shield. The game carries him along PATH (screen px from his place); on the floor the feet are counted against it, so no sole slides."""
import knight_attacks as ka
import knight_pose as kp
import knight_walk as kw

LAND, STEP = 0.40, (0.80, 1.04)          # he comes down; he makes room
GAP = -84.0                              # where he comes down: this far in front of his place
PATH = [[0.0, 470, -92], [0.08, 350, -132], [0.16, 224, -148], [0.25, 82, -130], [0.33, -34, -66], [LAND, GAP, 0], [STEP[0], GAP, 0], [0.88, GAP * 0.8, 0], [0.98, GAP * 0.16, 0], [STEP[1], 0, 0]]
SHAKES = [[LAND, 9, 0.2], [1.04, 3, 0.08]]


def dx(t: float) -> float:
    for a, b in zip(PATH, PATH[1:]):
        if t <= b[0]: return a[1] + (b[1] - a[1]) * max(0.0, (t - a[0]) / (b[0] - a[0]))
    return 0.0


def way(t: float) -> float: return -dx(t) / kw.DISPLAY


def enter(rig) -> dict:
    from knight_anims import breathe
    rise = {"pel": (-14, -8, 2), "tor": -4, "sun": (10, 16, 0), "hand": (-44, -250), "bw": 112, "fa": (-46, -44, -22), "cape": 26, "rags": 34, "talon": 38, "tab": -12, "w": -20, "lf": (-30, -20, -30), "rf": (10, 6, -66)}
    top = {"pel": (-8, 0, 10), "tor": 18, "sun": (-4, 2, 0), "hand": (10, -386), "bw": 188, "fa": (-74, -58, -20), "cape": 6, "rags": 4, "talon": 2, "tab": 6, "w": 8, "pau": 14, "lf": (-56, -40, 10), "rf": (-6, 16, -70)}
    hang = dict(top, pel=(-8, 0, 14), tor=26, sun=(-2, -12, 0), hand=(24, -380), bw=208, fa=(-84, -62, -16), cape=-26, rags=-36, talon=-42, tab=22, w=26, lf=(-62, -30, 14), rf=(0, 14, -62))
    fall = {"pel": (-22, -6, -5), "tor": -12, "sun": (22, -16, 0), "hand": (-58, -286), "bw": 114, "fa": (-40, -30, -6), "cape": -44, "rags": -54, "talon": -58, "tab": 32, "w": 34, "lf": (-34, 0, 10), "rf": (12, 4, -30), "pau": -6}
    cut = dict(fall, pel=(-36, 18, -7), tor=-24, sun=(12, 6, 0), hand=(-58, -112), bw=48, fa=(-34, -22, 0), cape=-38, rags=-48, talon=-54, lf=(-30, 0, 0), rf=(14, 0, 0))
    past = dict(cut, pel=(-40, 46, -8), tor=-32, sun=(-4, 14, 0), hand=(-26, -26), bw=8, cape=-20, rags=-28, talon=-34)
    low = dict(ka.LOW, lf=(-30, 0, 0), rf=(14, 0, 0)); deep = dict(low, pel=(-42, 62, -9), tor=-36, sun=(-16, 20, 0), cape=4, rags=6)
    raised = dict(low, pel=(-28, 26, 0), tor=-10, sun=(2, -6, 0), ss=1.26, bw=-10, fa=(-38, -30, -12), cape=-8, rags=-12, talon=-14, tab=6, w=12, pau=6)   # the sun flares: head up, chest open, the claw spread
    held = dict(raised, pel=(-28, 32, -1), tor=-13, ss=1.08, cape=-2, rags=-4, talon=-4, w=6)
    out = {"pel": (-4, 14, 3), "tor": 2, "sun": (-8, 4, 0), "hand": (4, -58), "bw": 14, "fa": (-14, -10, 4), "cape": -14, "rags": -20, "talon": -24, "tab": 10, "w": 12}
    down = {"pel": (6, 16, -1), "tor": -6, "sun": (-4, 8, 0), "tip": kw_plant(), "bw": -5, "fa": (8, 8, 12), "cape": 10, "rags": 14, "talon": 18, "tab": -8, "w": -6, "pau": 3}
    keys = [(0.0, rise), (0.13, top, "o"), (0.26, hang, "s"), (0.355, fall, "i"), (LAND, cut, "l"), (0.435, past, "l"), (0.48, deep, "o"), (0.57, dict(low, pel=(-36, 36, -3), tor=-20), "s"), (0.66, raised, "o"), (0.79, held, "s"),
            (0.92, out, "s"), (1.05, down, "o"), (1.25, breathe(0.0, {}), "s")]
    lead, far = [(-9, 0.86, -30 + GAP / kw.DISPLAY, 0), (1.03, 9, 0, 0)], [(-9, 0.78, 14 + GAP / kw.DISPLAY, 0), (0.94, 9, 0, 0)]

    def feet(t: float, s: dict) -> dict:
        if t >= LAND: s["lf"], s["rf"] = kw._foot(lead, t, way, 26.0), kw._foot(far, t, way, 26.0)
        return dict(s, legs="w") if t < 0.94 else s
    return kp.clip(rig, "enter", keys, {}, hit=LAND, tweak=feet)


def kw_plant() -> tuple:
    from knight_anims import PLANT
    return PLANT


def build(rig) -> dict: return {"enter": enter(rig)}


META = {"enter": {"path": PATH, "shakes": SHAKES}}
