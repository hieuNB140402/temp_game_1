"""Falling Pyre, 2 blows. He gathers himself, leaps out of the picture, and comes down with both fists where the hero stands; then the stone he broke catches fire.
From GONE to BACK the figure is not in the rig: fx/leap.py draws him leaving and falling (sheets leap_up, leap_fall), with the poses UP and DOWN of these clips."""
import pyre_pose as pp
from pyre_pose import clip, plus

GONE, BACK, HIT_1, HIT_2 = 0.70, 1.80, 1.82, 0.50
CROUCH = {"hip": (2.0, 13.0, -4), "tor": -17, "head": -4, "jaw": 4, "al": (-34, -26, -10), "ar": (-46, -14, -8), "fl": (-2.0, 0, 0), "fr": (3.0, 0, 0), "ta": (-12, -8, -4), "padl": -6, "padr": 8, "hot": 1}
SPRING = {"hip": (-1.0, -14.0, 3), "tor": 8, "head": 10, "jaw": 22, "al": (112, 24, 10), "ar": (-104, -22, -8), "fl": (2.0, -5.0, 34), "fr": (1.0, -4.0, 30), "ta": (-24, -22, -18), "hot": 2}
UP = {"hip": (-1.0, -62.0, 5), "tor": 8, "head": 12, "jaw": 26, "al": (150, 22, 12), "ar": (-146, -20, -10), "fl": (9.0, -57.0, 46), "fr": (3.0, -55.0, 42), "ta": (-34, -26, -20), "stiff": 1, "hot": 2}
DOWN = {"hip": (0.0, -34.0, -10), "tor": -8, "head": -14, "jaw": 30, "al": (166, 30, 24), "ar": (-152, -34, -16), "fl": (8.0, -42.0, 10), "fr": (-4.0, -44.0, 16), "ta": (-40, -34, -26), "padl": 10, "padr": -10, "stiff": 1, "hot": 2}
SLAM = {"hip": (1.0, 14.0, -13), "tor": -26, "head": 4, "jaw": 26, "wl": 1, "pl": (-2.0, 24.0, 34), "wr": 1, "pr": (-7.0, 25.0, -24), "bl": 1, "br": 1, "fl": (4.0, 0, 0), "fr": (7.0, 0, 0), "ta": (-22, -16, -10), "padl": 8, "padr": -8, "hot": 2}


def hidden(a: float, b: float):
    def post(t, pose):
        q = pose["hip"]; k = 0.001 if a - 1e-6 <= t < b - 1e-6 else 1.0; pose["hip"] = (*q[:3], k, k); return pose
    return post


def one(r, S) -> dict:
    d = HIT_1 + 0.5
    keys = [(0.0, S), (0.14, {"hip": (-0.6, -1.0, 1), "tor": 3, "head": -3, "al": (6, 4, 0), "ar": (8, 4, 0), "hot": 1}, "s"), (0.42, CROUCH, "s"), (0.56, plus(CROUCH, hip=(0.4, 1.8, -1), tor=-3, al=(-5, -4, 0), ar=(-5, 0, 0), hot=2), "s"),
            (0.64, SPRING, "i"), (GONE, UP, "l"), (BACK - 0.02, DOWN, "l"), (BACK, DOWN, "l"), (HIT_1, SLAM, "l"), (HIT_1 + 0.07, plus(SLAM, hip=(0, 1.6, -1), tor=-3, head=-4, hot=2), "o"), (HIT_1 + 0.3, plus(SLAM, hip=(0, 0.6, 0), jaw=-12, hot=1), "s"), (d, plus(SLAM, jaw=-14, hot=1), "s")]
    return clip(r, keys, d, post=hidden(GONE, BACK), hit=HIT_1)


def two(r, S) -> dict:
    """The fists still in the stone he presses down with all he has; it gives; he tears himself upright and screams with them. Then a heavy hop home."""
    d = 1.62; low = plus(SLAM, jaw=-14, hot=1)
    roar = {"hip": (1.5, -1.0, 4), "tor": 13, "head": 15, "jaw": 48, "al": (62, 34, -12), "ar": (-58, -30, 14), "fl": (2.0, 0, 0), "fr": (6.0, 0, 0), "ta": (4, -12, -22), "padl": -10, "padr": 10, "hot": 2}
    hop = {"hip": (1.0, -17.0, 4), "tor": -6, "head": -4, "jaw": 8, "al": (26, -18, 8), "ar": (-30, 16, -10), "fl": (3.0, -17.0, 12), "fr": (2.0, -18.0, 14), "ta": (16, 18, 18), "hot": 1}
    land = {"hip": (0.5, 8.5, -4), "tor": -12, "head": -4, "al": (8, -20, 10), "ar": (-10, 16, -8), "ta": (-12, -10, -8), "hot": 1}
    OUT = {"hip": (0, 1.2, 0), "tor": -2.0, "head": 2.0, "al": (3, -4, 3), "ar": (-3, 4, -4), "ta": (0, 1, 2), "padl": 2, "padr": -2}
    keys = [(0.0, low), (0.30, plus(low, hip=(0.6, 2.6, -2), tor=-4, head=-6, hot=2), "s"), (0.38, plus(low, hip=(0.6, 3.0, -2), tor=-5, head=-7, hot=2), "l"), (HIT_2, roar, "q"), (HIT_2 + 0.10, plus(roar, tor=3, head=4, jaw=4, hot=2), "o"), (HIT_2 + 0.16, plus(roar, hip=(0.5, 6.0, -3), tor=-14, head=-10, jaw=-22, hot=2), "s"),
            (HIT_2 + 0.28, plus(hop, hot=2), "o"), (HIT_2 + 0.44, land, "q"), (HIT_2 + 0.54, plus(land, hip=(0, 1.4, -1), tor=-2, hot=1), "o"), (HIT_2 + 0.74, plus(land, hip=(0, 0.4, 0), hot=1), "s"), (d, dict(OUT, hot=0), "s")]
    return clip(r, keys, d, hit=HIT_2)


def build(r, S) -> dict: return {"atk_leap_1": one(r, S), "atk_leap_2": two(r, S)}


META = {}
