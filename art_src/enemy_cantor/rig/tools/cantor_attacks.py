"""The Eclipse Cantor's spells. He stays where he stands; what he calls does the hitting (fx/*.py, data/enemies.json `fx`). "hit" = when the blow of the clip lands."""
import cantor_pose as cp

# --- Broken Verse: two black moons cut out of the air by the staff's head
V_DRAW = {"hip": (2.6, 1.0, 3), "tor": 8, "head": 2, "st": (9.0, -5.0, 30), "fu": 10, "ff": -14, "cl": -4, "cr": -3, "lf": (-1.5, 0, 0), "rf": (2.5, 0, 0)}
V_LOW = {"hip": (-3.6, 2.8, -5), "tor": -14, "head": -5, "st": (-5.0, 2.5, -50), "fu": -20, "ff": -6, "fh": -6, "cl": 7, "cr": -9, "rl": 4, "rr": -4, "lf": (-5.0, 0, 0), "rf": (2.5, 0, 0)}
V_UP = {"hip": (0.8, -0.6, 2), "tor": 8, "head": 5, "st": (4.0, -9.0, 20), "fu": 16, "ff": -10, "cl": -8, "cr": -10, "rl": -3, "rr": -5, "lf": (-5.0, 0, 0), "rf": (2.5, 0, 0)}
VERSE_1 = [(0.0, {}), (0.34, V_DRAW, "s"), (0.52, dict(V_DRAW, st=(10.5, -6.0, 35), tor=10, hip=(3.2, 0.6, 3.5)), "s"), (0.66, V_LOW, "i"), (0.76, dict(V_LOW, st=(-4.5, 3.5, -56), tor=-15.5), "o"), (1.05, dict(V_LOW, st=(-4.5, 3.0, -54)), "l"), (1.5, {}, "s")]
VERSE_2 = [(0.0, dict(V_LOW, st=(-4.5, 3.0, -54))), (0.18, dict(V_LOW, st=(-2.5, 5.5, -66), hip=(-3.8, 4.4, -6), tor=-17, head=-8), "s"), (0.36, V_UP, "i"), (0.46, dict(V_UP, st=(5.0, -9.5, 27), tor=10), "o"), (0.75, V_UP, "s"), (1.2, {}, "s")]
SWING = {"swing_1": (VERSE_1, 0.53, 0.78), "swing_2": (VERSE_2, 0.2, 0.48)}   # clip keys, from, to: fx/verse.py draws the wake of the staff's moon out of them
CAST = {"swing_1": 0.63, "swing_2": 0.32}                                     # the blade leaves the staff
FLY = 0.3


def eyes(d: float, a: float, b: float) -> list: return [[0.0, 0.25, "l"], [a, 1.0, "s"], [b, 0.8, "l"], [d, 0.25, "l"]]


def verse_1(r) -> dict:
    """He draws the staff back; the signs of his verse close round its moon, the last one is wrong and breaks; he strikes down and the first black crescent flies."""
    fx = {"moon": [[0.0, 1.0, "l"], [0.2, 1.0, "l"], [0.205, 0.0, "l"], [0.635, 0.0, "l"], [0.64, 1.0, "l"], [1.5, 1.0, "l"]], "flare": cp.span(0.2, 0.65, 1.5), "call": cp.pulse(0.1, 1.5), "sw1": cp.pulse(0.53, 1.5), "eyes": eyes(1.5, 0.4, 1.1)}
    return cp.clip(r, VERSE_1, 1.5, False, fx, hit=round(CAST["swing_1"] + FLY, 3), steady=True)


def verse_2(r) -> dict:
    """The backhand, from the stones up over his head: the second, larger crescent."""
    fx = {"sw2": cp.pulse(0.2, 1.2), "eyes": [[0.0, 0.8, "l"], [0.35, 1.0, "l"], [0.8, 0.8, "l"], [1.2, 0.25, "l"]]}
    return cp.clip(r, VERSE_2, 1.2, False, fx, hit=round(CAST["swing_2"] + FLY, 3), steady=True)


# --- Fallen Moon: the empty hand comes up from below before his face, over the helm, and presses straight down
OVER = lambda a, b: {"cast_upper": [[a, b, 11]], "cast_fore": [[a, b, 31]], "cast_hand": [[a, b, 32]]}
F_UP = {"hip": (1.0, -1.0, 2), "tor": 6, "head": 7, "st": cp.plant(3), "arm": "cast", "fu": 262, "ff": 12, "fh": -4, "cl": -4, "cr": -8, "rl": -2, "rr": -4, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0)}
F_DOWN = {"hip": (-2.4, 4.6, -4), "tor": -13, "head": -9, "st": cp.plant(1), "arm": "cast", "fu": 172, "ff": -28, "fh": -16, "cl": 6, "cr": -9, "rl": 4, "rr": -4, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0)}


def fall(r) -> dict:
    """He raises the moon over the hero, holds it a breath, and presses it down (hit 1.3)."""
    keys = [(0.0, {}), (0.16, {"hip": (-0.8, 1.6, -2), "tor": -5, "head": -5, "fu": 34, "ff": 34, "fh": 6}, "s"), (0.2, {"hip": (-0.9, 1.7, -2), "tor": -5, "head": -5, "arm": "cast", "fu": 140, "ff": 50, "fh": 0}, "l"),
            (0.34, {"hip": (0.0, 0.6, 0), "tor": 0, "head": 0, "arm": "cast", "st": cp.plant(2), "fu": 196, "ff": 62, "fh": -4, "lf": (-2.0, 0, 0)}, "l"), (0.52, F_UP, "o"), (0.86, dict(F_UP, fu=267, tor=7, head=8), "s"), (1.04, dict(F_UP, fu=273, tor=8.5, head=8, hip=(1.6, -1.4, 3)), "s"),
            (1.28, F_DOWN, "i"), (1.38, dict(F_DOWN, hip=(-2.4, 5.4, -4), tor=-14.5), "o"), (1.75, dict(F_DOWN, hip=(-2.4, 5.0, -4)), "l"), (1.98, {"hip": (-0.8, 1.6, -1), "tor": -4, "head": -3, "arm": "cast", "fu": 120, "ff": 10, "fh": 0}, "s"),
            (2.02, {"hip": (-0.7, 1.4, -1), "tor": -4, "head": -3, "fu": 22, "ff": 12}, "l"), (2.3, {}, "s")]
    fx = {"moon": [[0.0, 1.0, "l"], [0.36, 1.0, "l"], [0.365, 0.0, "l"], [1.395, 0.0, "l"], [1.4, 1.0, "l"], [2.3, 1.0, "l"]], "flare": cp.span(0.36, 1.41, 2.3), "palm": cp.span(0.3, 1.34, 2.3), "eyes": [[0.0, 0.25, "l"], [0.5, 1.0, "s"], [1.7, 0.9, "l"], [2.3, 0.25, "l"]]}
    return cp.clip(r, keys, 2.3, False, fx, hit=1.3, steady=True, zt=OVER(0.2, 2.02))


# --- Total Eclipse: one clip for each hit, each starts in the pose the last one ends in
E_UP = dict(F_UP, fu=266, tor=7, head=8, hip=(1.6, -1.2, 3), st=cp.plant(4))
E_CAST = {"hip": (-2.6, 3.4, -4), "tor": -12, "head": -7, "st": cp.plant(1), "arm": "cast", "fu": 176, "ff": -14, "fh": -10, "cl": 6, "cr": -8, "rl": 4, "rr": -4, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0)}
E_BACK = {"hip": (0.8, -0.6, 2), "tor": 7, "head": 5, "st": cp.plant(5), "arm": "cast", "fu": 286, "ff": 8, "fh": -4, "cl": -6, "cr": -10, "rl": -2, "rr": -4, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0)}
E_HUSH = {"hip": (0.0, 1.0, 0), "tor": -2, "head": -9, "st": cp.plant(0), "arm": "cast", "fu": 352, "ff": -10, "fh": -8, "cl": 0, "cr": -4, "stiff": 0.6, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0)}
E_LIFT = {"hip": (1.4, -1.6, 3), "tor": 9, "head": 8, "st": cp.plant(5, 0, 7), "arm": "cast", "fu": 318, "ff": 10, "fh": -10, "cl": -6, "cr": -10, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0)}
E_STAMP = {"hip": (-1.6, 5.0, -3), "tor": -9, "head": -8, "st": cp.plant(-3), "arm": "cast", "fu": 372, "ff": 12, "fh": 6, "cl": 9, "cr": -12, "rl": 5, "rr": -5, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0)}


def eclipse_1(r) -> dict:
    """The hand goes up and the black moon rises behind him; he throws it forward and the first piece breaks off (hit 1.45)."""
    keys = [(0.0, {}), (0.16, {"hip": (-0.8, 1.6, -2), "tor": -5, "head": -5, "fu": 34, "ff": 34, "fh": 6}, "s"), (0.2, {"hip": (-0.9, 1.7, -2), "tor": -5, "head": -5, "arm": "cast", "fu": 140, "ff": 50, "fh": 0}, "l"), (0.36, dict(F_UP, fu=200, ff=56, tor=1, head=1, hip=(0.2, 0.4, 0)), "l"),
            (0.62, E_UP, "o"), (0.98, dict(E_UP, fu=273, tor=8.5), "s"), (1.12, E_CAST, "i"), (1.24, dict(E_CAST, tor=-13.5, hip=(-2.6, 4.2, -4)), "o"), (1.75, E_CAST, "s")]
    fx = {"moon": [[0.0, 1.0, "l"], [0.3, 1.0, "l"], [0.305, 0.0, "l"], [1.75, 0.0, "l"]], "flare": cp.span(0.3, 1.75, 1.75), "palm": cp.span(0.34, 1.1, 1.75), "eyes": [[0.0, 0.25, "l"], [0.5, 1.0, "s"], [1.75, 1.0, "l"]]}
    return cp.clip(r, keys, 1.75, False, fx, hit=1.45, steady=True, zt=OVER(0.2, 1.75))


def eclipse_2(r) -> dict:
    """The backhand: up and away, and the second piece follows (hit 0.4)."""
    fx = {"moon": [[0.0, 0.0, "l"], [0.5, 0.0, "l"], [0.505, 1.0, "l"], [0.75, 1.0, "l"]], "flare": cp.span(0.0, 0.51, 0.75), "eyes": cp.on(0.75)}
    return cp.clip(r, [(0.0, E_CAST), (0.16, E_BACK, "i"), (0.28, dict(E_BACK, fu=294, tor=9), "o"), (0.75, dict(E_BACK, tor=5, head=2, fu=300), "s")], 0.75, False, fx, hit=0.4, steady=True, zt=OVER(0.0, 0.75))


def eclipse_3(r) -> dict:
    """He bows his head and leaves the silence that was hers; nobody answers; he lifts the staff, strikes the stones, and the moon goes out (hit 1.25)."""
    keys = [(0.0, dict(E_BACK, tor=5, head=2, fu=300)), (0.28, E_HUSH, "s"), (0.66, dict(E_HUSH, hip=(0.0, 1.5, 0), head=-11), "s"), (0.86, E_LIFT, "s"), (0.92, dict(E_LIFT, tor=10), "l"), (1.02, E_STAMP, "i"), (1.12, dict(E_STAMP, hip=(-1.6, 5.8, -3), tor=-10.5), "o"), (1.6, E_STAMP, "l"),
            (1.86, {"hip": (-0.6, 1.6, -1), "tor": -4, "head": -3, "arm": "cast", "fu": 440, "ff": 14, "fh": 0}, "s"), (1.9, {"hip": (-0.5, 1.4, -1), "tor": -4, "head": -3, "fu": -8, "ff": 0}, "l"), (2.25, {}, "s")]
    fx = {"moon": [[0.0, 1.0, "l"], [0.86, 1.0, "l"], [0.865, 0.0, "l"], [1.6, 0.0, "l"], [1.605, 1.0, "l"], [2.25, 1.0, "l"]], "flare": cp.span(0.86, 1.61, 2.25), "eyes": [[0.0, 1.0, "l"], [0.25, 0.0, "s"], [0.7, 0.0, "l"], [0.84, 1.0, "l"], [1.6, 0.9, "l"], [2.25, 0.25, "l"]]}
    return cp.clip(r, keys, 2.25, False, fx, hit=1.25, steady=True)


def build(r) -> dict:
    return {"atk_cverse_1": verse_1(r), "atk_cverse_2": verse_2(r), "atk_cfall": fall(r), "atk_cecl_1": eclipse_1(r), "atk_cecl_2": eclipse_2(r), "atk_cecl_3": eclipse_3(r)}
