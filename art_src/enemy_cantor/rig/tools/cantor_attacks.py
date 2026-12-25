"""The Black Tide Caller's spells. He glides over his pool; the water he calls does the hitting (fx/*.py, data/enemies.json `fx`). "hit" = when the blow of the clip lands."""
import cantor_pose as cp

H0 = {"hip": (-0.05, -5.4, 0), "tor": -1.1, "head": -6.9, "st": cp.plant(-2.9, -0.5, 0.0), "fu": -7.0, "ff": -13, "fh": -4.5, "cl": 0.5, "cr": -1.9, "rl": -0.8, "rr": 1.1, "lf": (0.5, -5.3, -7), "rf": (-1.4, -6.5, -13), "stiff": 0.6}   # cantor_anims.HOVER, nearly


# --- Rising Tide: two waves struck out of the water, the second taller. He glides at the hero with the first and is carried up by the second (the way across: data "path")
T_DRAW = {"hip": (3.0, -11.5, 8), "tor": 10, "head": 3, "st": (11.0, -12.0, 38), "fu": -26, "ff": -20, "fh": -8, "cl": -5, "cr": -4, "rl": -4, "rm": -5, "rr": -6, "lf": (0.0, -11.5, -4), "rf": (-1.0, -13.5, -10)}
T_HIT = {"hip": (-2.5, -3.4, -13), "tor": -15, "head": 2, "st": (-5.0, 5.5, -60), "fu": 38, "ff": -24, "fh": 8, "cl": 9, "cr": 12, "rl": 9, "rm": 11, "rr": 13, "lf": (3.5, -4.4, -22), "rf": (4.6, -6.0, -24)}
T_HOLD = dict(T_HIT, hip=(-2.0, -4.6, -9), tor=-11, st=(-4.0, 1.0, -48), fu=26, ff=-22, cl=5, cr=7, lf=(2.4, -5.2, -18), rf=(2.8, -6.6, -22))
T_DIP = {"hip": (-2.2, -2.6, -14), "tor": -17, "head": -4, "st": (-4.2, 7.5, -70), "fu": 30, "ff": -30, "cl": 6, "cr": 5, "rl": 5, "rm": 6, "rr": 6, "lf": (2.4, -2.6, -14), "rf": (3.0, -4.0, -18)}
T_RISE = {"hip": (0.5, -21.0, 9), "tor": 12, "head": 6, "st": (5.0, -27.0, 26), "fu": -34, "ff": -22, "fh": -12, "cl": 12, "cr": -4, "rl": 3, "rm": -4, "rr": -8, "lf": (-2.0, -19.0, -30), "rf": (-0.5, -22.5, -38)}
TIDE_1 = [(0.0, H0), (0.34, T_DRAW, "s"), (0.48, dict(T_DRAW, hip=(3.6, -12.4, 9), st=(12.0, -13.0, 43), tor=12), "s"), (0.64, T_HIT, "i"), (0.74, dict(T_HIT, st=(-4.6, 6.0, -66), tor=-16.5), "o"), (1.02, T_HOLD, "s"), (1.7, H0, "s")]
TIDE_2 = [(0.0, dict(T_HOLD)), (0.15, T_DIP, "s"), (0.33, T_RISE, "i"), (0.45, dict(T_RISE, hip=(0.6, -23.0, 10), st=(5.6, -29.5, 32), tor=14, lf=(-2.0, -20.5, -26), rf=(-0.5, -24.0, -34)), "o"), (0.72, dict(T_RISE, hip=(0.4, -19.5, 6), st=(4.0, -24.0, 20), tor=8, lf=(-1.4, -18.0, -24), rf=(-0.6, -20.5, -30)), "s"), (1.3, H0, "s")]
SWING = {"swing_1": (TIDE_1, 0.5, 0.75), "swing_2": (TIDE_2, 0.15, 0.46)}   # clip keys, from, to: fx/tide_wave.py draws the water the staff's moon drags out of them
CAST = {"swing_1": 0.63, "swing_2": 0.27}                                     # the staff strikes the pool and the wave stands up
FLY = {"swing_1": 0.45, "swing_2": 0.45}                                      # ... and this long later it is on the hero (fx/tide_wave.py ROLL)


def eyes(d: float, a: float, b: float) -> list: return [[0.0, 0.0, "l"], [a, 1.0, "s"], [b, 0.8, "l"], [d, 0.0, "l"]]


def tide_1(r) -> dict:
    """He is lifted back on the swell, throws himself forward along the water and brings the dead moon down into the pool: the first wave stands up and runs (hit 1.08)."""
    d = 1.7
    return cp.clip(r, TIDE_1, d, False, {"pool": cp.on(d), "moon": [[0.0, 1.0, "l"], [0.12, 1.0, "l"], [0.125, 0.0, "l"], [0.995, 0.0, "l"], [1.0, 1.0, "l"], [d, 1.0, "l"]], "flare": cp.span(0.12, 1.0, d), "sw1": cp.pulse(0.5, d), "splash": cp.pulse(CAST["swing_1"], d),
                                        "gust": [[0.0, 0.0, "l"], [0.5, 0.5, "l"], [0.64, 1.0, "l"], [1.1, 0.4, "l"], [d, 0.0, "l"]], "pull_x": [[0.0, 0.0, "l"], [0.45, -3.0, "s"], [0.64, 6.0, "s"], [0.95, 3.0, "s"], [1.4, 0.0, "s"], [d, 0.0, "l"]], "eyes": eyes(d, 0.35, 1.2)}, hit=round(CAST["swing_1"] + FLY["swing_1"], 3), steady=True)


def tide_2(r) -> dict:
    """The backhand: he drags the staff through the pool and up over his head, and the taller wave carries him with it (hit 0.72)."""
    d = 1.3
    return cp.clip(r, TIDE_2, d, False, {"pool": cp.on(d), "moon": cp.span(0.74, d, d), "flare": cp.span(0.0, 0.75, d), "sw2": cp.pulse(0.15, d), "splash": cp.pulse(CAST["swing_2"], d),
                                        "gust": [[0.0, 0.4, "l"], [0.3, 1.0, "l"], [0.8, 0.6, "l"], [d, 0.0, "l"]], "pull_y": [[0.0, 0.0, "l"], [0.33, 5.0, "s"], [0.6, -4.0, "s"], [d, 0.0, "s"]], "eyes": [[0.0, 0.8, "l"], [0.33, 1.0, "l"], [0.9, 0.7, "l"], [d, 0.0, "l"]]}, hit=round(CAST["swing_2"] + FLY["swing_2"], 3), steady=True)


# --- Undertow: he draws the water from under the hero's feet into the dead moon, then calls it back from behind him (the way across: data "path")
U_TURN = {"hip": (-0.6, -4.6, -3), "tor": -4, "head": -3, "st": (-0.4, -4.0, -4), "fu": -4, "ff": -6, "fh": 0, "lf": (0.8, -5.0, -10), "rf": (-0.6, -6.2, -16)}
U_REACH = {"hip": (-3.0, -3.0, -12), "tor": -15, "head": 6, "st": (-3.4, 2.0, -36), "arm": "cast", "fu": 52, "ff": 14, "fh": 10, "cl": 6, "cr": 8, "rl": 6, "rm": 8, "rr": 9, "lf": (3.0, -3.6, -20), "rf": (3.6, -5.0, -24)}
U_DRAW = {"hip": (2.6, -11.5, 7), "tor": 9, "head": 2, "st": (5.0, -12.0, 16), "arm": "cast", "fu": -26, "ff": -22, "fh": -16, "cl": -4, "cr": -9, "rl": -4, "rm": -4, "rr": -5, "lf": (0.0, -11.0, -8), "rf": (-1.0, -13.0, -14)}
U_LOW = {"hip": (-3.4, -2.4, -15), "tor": -17, "head": 6, "st": (-4.4, 5.0, -54), "arm": "cast", "fu": 60, "ff": 18, "fh": 14, "cl": 7, "cr": 9, "rl": 7, "rm": 9, "rr": 11, "lf": (3.4, -3.0, -20), "rf": (4.2, -4.4, -24)}
U_YANK = {"hip": (3.0, -16.0, 13), "tor": 14, "head": -4, "st": (10.0, -17.5, 42), "arm": "cast", "fu": -52, "ff": -18, "fh": -14, "cl": -8, "cr": -10, "rl": -8, "rm": -9, "rr": -10, "lf": (-2.4, -13.5, 6), "rf": (-1.6, -16.0, 2)}
UNDER = [(0.0, H0), (0.12, U_TURN, "s"), (0.16, dict(U_TURN, arm="cast", fu=68, ff=6, fh=0), "l"), (0.36, U_REACH, "o"), (0.46, dict(U_REACH, hip=(-3.4, -2.6, -13)), "l"), (0.94, U_DRAW, "s"), (1.02, dict(U_DRAW, hip=(2.8, -12.2, 8), fu=-30), "l"),
         (1.18, U_LOW, "s"), (1.24, dict(U_LOW, tor=-18.5, st=(-4.6, 5.6, -58)), "l"), (1.42, U_YANK, "i"), (1.54, dict(U_YANK, hip=(3.4, -17.5, 15), tor=16, fu=-60, st=(10.6, -19.0, 46)), "o"), (1.8, dict(U_YANK, hip=(2.4, -13.0, 8), tor=9, fu=-34, st=(7.0, -13.5, 26)), "s"), (2.12, dict(U_TURN, arm="cast", fu=66, ff=4, fh=2, hip=(0.4, -6.6, 2), tor=2, st=(1.0, -6.0, 4)), "s"), (2.16, dict(U_TURN, fu=-6, ff=-6, fh=0, hip=(0.4, -6.4, 2), tor=2, st=(1.0, -5.8, 4)), "l"), (2.5, H0, "s")]


def undertow(r) -> dict:
    """He leans out over the water with the dead moon, draws it slowly to him with a rising hand, reaches again and tears it back: the sea comes in behind the hero (hit 1.5)."""
    d = 2.5
    return cp.clip(r, UNDER, d, False, {"pool": cp.on(d), "moon": [[0.0, 1.0, "l"], [0.44, 1.0, "l"], [0.445, 0.0, "l"], [2.095, 0.0, "l"], [2.1, 1.0, "l"], [d, 1.0, "l"]], "flare": cp.span(0.44, 2.1, d),
                                        "gust": [[0.0, 0.0, "l"], [0.5, 0.3, "l"], [1.2, 0.4, "l"], [1.42, 1.0, "l"], [1.8, 0.7, "l"], [d, 0.0, "l"]], "pull_x": [[0.0, 0.0, "l"], [0.45, 2.0, "s"], [0.9, -3.0, "s"], [1.2, 3.0, "s"], [1.45, -7.0, "s"], [1.9, 2.0, "s"], [d, 0.0, "s"]], "eyes": eyes(d, 0.4, 1.8)}, hit=1.5, steady=True)


# --- Moontide: one clip for each hit, each starts in the pose the last one ends in; he is in the air through all of it (the way across: data "path")
M_SINK = {"hip": (-0.4, -1.6, -3), "tor": -8, "head": -9, "st": (-0.4, 0.6, -6), "fu": 10, "ff": 16, "fh": 6, "cl": 4, "cr": -3, "lf": (0.6, -1.6, -8), "rf": (-0.6, -2.6, -14)}
M_RISE = {"hip": (1.0, -25.0, 4), "tor": 7, "head": 8, "st": (2.0, -31.0, 8), "arm": "cast", "fu": -40, "ff": -14, "fh": -12, "cl": 5, "cr": -8, "rl": 2, "rr": -3, "lf": (-0.6, -23.0, -26), "rf": (-1.0, -27.0, -36)}
M_CAST = {"hip": (-1.6, -21.0, -10), "tor": -14, "head": 1, "st": (-4.6, -15.0, -56), "arm": "cast", "fu": 40, "ff": 6, "fh": 8, "cl": 8, "cr": 9, "rl": 7, "rm": 9, "rr": 11, "lf": (3.0, -20.0, -26), "rf": (4.0, -23.0, -34)}
M_BACK = {"hip": (1.0, -27.0, 9), "tor": 12, "head": 5, "st": (6.0, -34.0, 30), "arm": "cast", "fu": -50, "ff": -16, "fh": -12, "cl": -5, "cr": -10, "rl": -5, "rm": -6, "rr": -8, "lf": (-1.6, -25.0, -18), "rf": (-1.0, -28.5, -26)}
M_HUSH = {"hip": (0.4, -26.0, 0), "tor": 1, "head": -13, "st": (0.6, -27.0, 0), "arm": "cast", "fu": 8, "ff": 8, "fh": 4, "cl": 1, "cr": -2, "stiff": 1.0, "lf": (0.2, -25.0, -30), "rf": (-0.8, -27.0, -36)}
M_HIGH = {"hip": (1.6, -32.0, 10), "tor": 13, "head": 6, "st": (6.0, -41.0, 26), "arm": "cast", "fu": -66, "ff": -10, "fh": -10, "cl": 6, "cr": -8, "rl": 2, "rm": -3, "rr": -6, "lf": (-2.0, -29.0, -34), "rf": (-1.0, -32.0, -44)}
M_SLAM = {"hip": (-2.6, -3.0, -14), "tor": -17, "head": 3, "st": (-4.6, 5.6, -62), "arm": "cast", "fu": 46, "ff": 12, "fh": 12, "cl": 12, "cr": 14, "rl": 9, "rm": 12, "rr": 14, "lf": (3.2, -3.4, -20), "rf": (4.4, -5.0, -26)}


def moon_1(r) -> dict:
    """He bows to the water, and it lifts him as the moon comes up behind him; from the air he throws the first wave (hit 1.45)."""
    d = 1.95; keys = [(0.0, H0), (0.14, M_SINK, "s"), (0.18, dict(M_SINK, arm="cast", fu=78, ff=10, fh=0), "l"), (0.78, M_RISE, "s"), (0.9, dict(M_RISE, hip=(2.0, -26.5, 7), tor=10, st=(5.0, -34.0, 26), fu=-52), "s"), (1.04, M_CAST, "i"), (1.14, dict(M_CAST, tor=-15.5, st=(-4.4, -14.0, -62)), "o"), (1.6, dict(M_CAST, tor=-9, hip=(-1.0, -22.5, -5), st=(-3.0, -20.0, -36)), "s"), (d, M_RISE, "s")]
    return cp.clip(r, keys, d, False, {"pool": cp.on(d), "moon": cp.span(0.0, 0.3, d), "flare": cp.span(0.295, d, d), "splash": cp.pulse(0.2, d), "gust": [[0.0, 0.0, "l"], [0.3, 0.8, "l"], [d, 0.6, "l"]], "pull_y": [[0.0, 0.0, "l"], [0.4, 4.0, "s"], [0.9, -2.0, "s"], [1.04, -5.0, "s"], [1.5, 1.0, "s"], [d, 0.0, "l"]], "eyes": eyes(d, 0.5, d)}, hit=1.45, steady=True)


def moon_2(r) -> dict:
    """The backhand throws the second (hit 0.72)."""
    d = 1.0; low = dict(M_CAST, tor=-9, hip=(-1.0, -22.5, -5), st=(-3.0, -20.0, -36))
    return cp.clip(r, [(0.0, low), (0.13, M_CAST, "s"), (0.29, M_BACK, "i"), (0.4, dict(M_BACK, hip=(1.6, -28.5, 11), st=(6.8, -36.0, 35), tor=14), "o"), (d, M_RISE, "s")], d, False,
                   {"pool": cp.on(d), "moon": cp.on(d, 0.0), "flare": cp.on(d), "gust": [[0.0, 0.6, "l"], [0.3, 1.0, "l"], [d, 0.4, "l"]], "pull_y": [[0.0, 0.0, "l"], [0.29, 4.0, "s"], [0.6, -2.0, "s"], [d, 0.0, "s"]], "eyes": cp.on(d, 0.9)}, hit=0.72, steady=True)


def moon_3(r) -> dict:
    """The sea goes still and so does he, head bowed in the air: he listens. Then he climbs with the staff over his head and comes down on the water, and all of it comes down with him (hit 1.4)."""
    d = 2.5; end = dict(M_SLAM, st=(-3.6, 3.0, -46), tor=-12, hip=(-1.8, -4.0, -9))
    keys = [(0.0, dict(M_RISE)), (0.28, M_HUSH, "s"), (0.76, dict(M_HUSH, hip=(0.4, -26.6, 0), head=-14), "l"), (1.06, M_HIGH, "s"), (1.16, dict(M_HIGH, hip=(2.0, -33.0, 12), st=(6.6, -42.4, 31)), "l"), (1.36, M_SLAM, "i"), (1.46, dict(M_SLAM, tor=-19, st=(-4.4, 6.2, -68)), "o"), (1.85, end, "s"),
            (2.14, dict(H0, arm="cast", fu=74, ff=6, fh=0), "s"), (2.18, H0, "l"), (d, H0, "s")]
    return cp.clip(r, keys, d, False, {"pool": cp.on(d), "moon": cp.span(1.9, d, d), "flare": cp.span(0.0, 1.905, d), "splash": cp.pulse(1.36, d), "gust": [[0.0, 0.4, "l"], [0.25, 0.0, "l"], [0.8, 0.0, "l"], [1.1, 0.8, "l"], [1.36, 1.0, "l"], [1.9, 0.4, "l"], [d, 0.0, "l"]],
                                       "pull_y": [[0.0, 0.0, "l"], [0.8, 0.0, "l"], [1.06, 3.0, "s"], [1.3, -8.0, "s"], [1.6, 1.0, "s"], [d, 0.0, "s"]], "eyes": [[0.0, 0.9, "l"], [0.25, 0.0, "s"], [0.78, 0.0, "l"], [0.95, 1.0, "o"], [1.9, 0.8, "l"], [d, 0.0, "l"]]}, hit=1.4, steady=True)


def build(r) -> dict:
    return {"atk_ctide_1": tide_1(r), "atk_ctide_2": tide_2(r), "atk_cunder": undertow(r), "atk_cmoon_1": moon_1(r), "atk_cmoon_2": moon_2(r), "atk_cmoon_3": moon_3(r)}
