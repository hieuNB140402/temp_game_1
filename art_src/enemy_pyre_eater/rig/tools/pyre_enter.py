"""He comes into the fight (1.3 s): out of the sky in a ball of his own fire, both fists into the stone. What fell with him still burns round the hole; he lifts his head, takes it all back into his mouth,
the dead in it too, and claps his jaws shut on them."""
import pyre_pose as pp
from pyre_leap import DOWN, SLAM
from pyre_pose import clip, plus

SEEN, LAND, DRINK, SHUT, D = 0.08, 0.30, (0.58, 0.94), 0.99, 1.3
OUT = {"hip": (0, 1.2, 0), "tor": -2.0, "head": 2.0, "al": (3, -4, 3), "ar": (-3, 4, -4), "ta": (0, 1, 2), "padl": 2, "padr": -2}


def build(r, S) -> dict:
    fall = plus(DOWN, hip=(0, 34.0, 0), fl=(0, 34.0, 0), fr=(0, 34.0, 0), hot=2)       # the height is in the path
    drink = {"hip": (1.4, 2.5, 4), "tor": 9, "head": 4, "jaw": 52, "al": (-4, 44, 6), "ar": (-38, 40, 14), "fr": (3.0, 0, 0), "ta": (-8, -14, -20), "padl": -10, "padr": 10, "hot": 1}
    shut = {"hip": (-0.4, 5.0, -4), "tor": -14, "head": -13, "jaw": 0, "al": (2, 34, 10), "ar": (-22, 40, 14), "fr": (2.0, 0, 0), "ta": (0, -4, -8), "padl": 6, "padr": -6, "hot": 2}
    keys = [(0.0, fall), (0.22, plus(fall, head=3, hot=2), "l"), (LAND - 0.02, plus(fall, al=(8, 0, 0), ar=(-6, 0, 0), hot=2), "l"), (LAND, SLAM, "l"), (LAND + 0.06, plus(SLAM, hip=(0, 1.8, -1), tor=-3, head=-5, hot=2), "o"), (0.50, plus(SLAM, hip=(0, 0.6, 0), head=-3, jaw=-14, hot=1), "s"),
            (0.66, drink, "s"), (0.80, plus(drink, tor=3, head=3, hot=2), "s"), (DRINK[1], plus(drink, tor=4, head=4, hot=2), "l"), (SHUT, shut, "q"), (1.05, plus(shut, hip=(0, 1.2, -1), tor=-2, hot=2), "o"), (1.14, plus(shut, hip=(0, -1.0, 1), tor=4, head=4, hot=1), "s"), (D, dict(OUT, hot=0), "s")]
    return {"enter": clip(r, keys, D, next="idle")}


def height(t: float) -> float:
    """px over his place: he falls faster and faster"""
    return 0.0 if t >= LAND else 1050.0 * (1 - (t / LAND) ** 1.7)


META = {"enter": {"hidden": 0.0, "path": [[round(i * LAND / 12, 3), round(64.0 * (1 - i / 12), 1), round(-height(i * LAND / 12), 1)] for i in range(13)], "shakes": [[LAND, 22.0, 0.36], [SHUT, 5.0, 0.12]]}}
