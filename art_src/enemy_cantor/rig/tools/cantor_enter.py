"""The Black Tide Caller comes in (his entrance, 1.3 s): the tide is in, on the hour. He stands upright on the head of a black wave that runs in from the right, the staff's moon
flaring over it; it stops in his place, its lip falls, and it lowers him to the stones and draws back into his pool. The water is ../../fx/flood.py, which reads the numbers here.
Everything in art px from his place; path() gives rig.json "enter" its screen px."""
import cantor_pose as cp

DUR = 1.3
PX = 4.963
FROM = 86.0                       # he comes from beyond the right edge
STOP, DOWN = 0.60, 0.90           # the wave stands; he is on the stones
HIGH = 34.0                       # the wave's height


def far(t: float) -> float:
    """How far to the right of his place he is: fast at first, the wave runs itself out."""
    u = min(1.0, t / STOP)
    return FROM * (1 - u) ** 1.55


def tall(t: float) -> float:
    """The height of the water under him."""
    if t < STOP: return HIGH * (0.80 + 0.20 * min(1.0, t / 0.35))
    u = min(1.0, (t - STOP - 0.03) / (DOWN - STOP - 0.03)) if t > STOP + 0.03 else 0.0
    return HIGH * (1 - u * u * (3 - 2 * u))


def path() -> list:
    ts = [i * DOWN / 27 for i in range(28)]
    return [[round(t, 3), round(far(t) * PX, 1), round(-max(0.0, tall(t) - 6.5) * PX, 1)] for t in ts]


def enter(r, hover: dict) -> dict:
    PL = cp.plant
    ride = {"hip": (0.4, -0.8, 0), "tor": -1.5, "head": -4, "st": PL(-1.5, 0.0, 1.0), "fu": -16, "ff": -18, "fh": -6, "cl": -9, "cr": -19, "rl": -6, "rm": -6, "rr": -10, "lf": (-0.6, 0, 0), "rf": (1.2, 0, 0), "stiff": 0.35}
    lift = dict(ride, hip=(0.6, -1.4, 1), tor=3, head=3, st=PL(2.0, 0.6, 7.0), fu=-34, ff=-22, cl=-4, cr=-10, rl=-2, rm=-2, rr=-4)
    down = {"hip": (-0.2, 0.8, 0), "tor": -2, "head": -8, "st": PL(0.5), "fu": -4, "ff": -8, "fh": 2, "cl": 9, "cr": 6, "rl": 3, "rm": 3, "rr": 3, "lf": (-0.6, 0, 0), "rf": (1.2, 0, 0), "stiff": 0.4}
    keys = [(0.0, ride, "l"), (0.42, dict(ride, tor=-0.5, head=-3), "s"), (0.62, lift, "s"), (0.72, dict(lift, st=PL(2.0, 0.6, 7.4)), "l"), (0.88, down, "i"), (0.96, dict(down, hip=(-0.2, 1.0, 0)), "o"), (DUR, hover, "s")]
    d = DUR
    return cp.clip(r, keys, d, False, {"moon": cp.span(1.0, d, d), "flare": cp.span(0.0, 1.0, d), "rise": cp.pulse(0.84, d, 0.5), "gust": [[0.0, 1.0, "l"], [0.6, 0.9, "l"], [d, 0.0, "l"]],
                                       "pull_x": [[0.0, 3.0, "l"], [0.5, 2.0, "s"], [0.75, -2.0, "s"], [d, 0.0, "s"]], "eyes": [[0.0, 0.3, "s"], [0.8, 0.3, "s"], [0.92, 1.0, "o"], [1.12, 0.6, "s"], [d, 0.0, "s"]]})
