"""Rake the Coals, 2 blows. He drives the far claw into the stone, throws himself at the hero with the claw still in it, a furrow of coals opens after him, and he rips it up out of the floor into the hero.
At the top the same claw turns and comes down with the whole of him, as the coals he threw up fall again. AIR is the time of the bound (wire.py carries the body in it, his feet are off the floor)."""
import pyre_pose as pp
from pyre_pose import clip, plus

AIR, HIT_1, HIT_2 = (0.50, 0.80), 0.96, 0.46
DIG = {"hip": (1.0, 11.0, -6), "tor": -17, "head": -5, "jaw": 14, "wl": 1, "pl": (4.0, 25.0, 14), "bl": 1, "ar": (-46, 26, 10), "fl": (-3.0, 0, 0), "fr": (4.0, 0, 0), "ta": (-14, -8, -4), "padl": 8, "padr": -6, "hot": 1}
FLY = {"hip": (-3.0, 5.0, -12), "tor": -19, "head": 8, "jaw": 34, "wl": 1, "pl": (9.0, 24.0, 2), "bl": 1, "ar": (-66, 20, 8), "fl": (-10.0, -6.0, -4), "fr": (16.0, -7.0, 42), "ta": (-28, -16, -10), "padl": 10, "padr": -8, "stiff": 0.6, "hot": 2}
LAND = {"hip": (-2.0, 11.0, -7), "tor": -22, "head": 2, "jaw": 26, "wl": 1, "pl": (13.0, 25.0, -8), "bl": 1, "ar": (-48, 20, 8), "fl": (-5.0, 0, 0), "fr": (7.0, -1.0, 14), "ta": (-18, -10, -4), "hot": 2}
RIP = {"hip": (-3.0, 0.5, 2), "tor": 7, "head": 10, "jaw": 44, "al": (104, 30, 22), "ar": (-34, 28, 10), "fl": (-3.0, 0, 0), "fr": (5.0, 0, 0), "ta": (8, -2, -14), "padl": 14, "padr": -6, "hot": 2}
OVER = {"hip": (1.6, -3.0, 7), "tor": 14, "head": 6, "jaw": 34, "al": (166, 26, 26), "ar": (-22, 34, 10), "fl": (-2.0, 0, 0), "fr": (4.0, 0, 0), "ta": (4, -10, -20), "padl": 16, "padr": 4, "hot": 2}
SMITE = {"hip": (-3.0, 13.0, -11), "tor": -25, "head": 3, "jaw": 34, "wl": 1, "pl": (-4.0, 24.0, 30), "bl": 1, "ar": (-52, -18, -4), "fl": (0.0, 0, 0), "fr": (6.0, 0, 0), "ta": (-24, -16, -10), "padl": 8, "padr": -10, "hot": 2}


def one(r, S) -> dict:
    d = HIT_1 + 0.26; up = plus(RIP, hip=(0.6, -1.4, 1), tor=3, head=2, al=(34, 6, 4), hot=2)
    keys = [(0.0, S), (0.16, {"hip": (1.0, -1.0, 3), "tor": 5, "head": 3, "al": (74, 22, 12), "ar": (-10, 10, 0), "ta": (4, 2, 0), "hot": 1}, "s"), (0.27, DIG, "q"), (0.42, plus(DIG, hip=(2.4, 1.4, 1), tor=-3, jaw=4, hot=2), "s"),
            (AIR[0], plus(FLY, hip=(0, 2.0, 0), fl=(5.0, 5.0, 4), hot=2), "i"), (0.62, FLY, "o"), (0.74, plus(FLY, hip=(0, 1.0, 1), hot=2), "l"), (AIR[1], LAND, "q"), (0.86, plus(LAND, hip=(-0.4, 1.0, -1), tor=-2, hot=2), "o"),
            (HIT_1, RIP, "q"), (HIT_1 + 0.08, up, "o"), (d, plus(up, hip=(0.4, 0.4, 0), tor=1, hot=2), "s")]
    return clip(r, keys, d, hit=HIT_1)


def two(r, S) -> dict:
    d = 1.24; up = plus(RIP, hip=(1.0, -1.0, 1), tor=4, head=2, al=(34, 6, 4), hot=2)
    hop = {"hip": (1.0, -17.0, 4), "tor": -6, "head": -4, "jaw": 8, "al": (26, -18, 8), "ar": (-30, 16, -10), "fl": (3.0, -17.0, 12), "fr": (2.0, -18.0, 14), "ta": (16, 18, 18), "hot": 1}
    land = {"hip": (0.5, 8.5, -4), "tor": -12, "head": -4, "al": (8, -20, 10), "ar": (-10, 16, -8), "ta": (-12, -10, -8), "hot": 1}
    OUT = {"hip": (0, 1.2, 0), "tor": -2.0, "head": 2.0, "al": (3, -4, 3), "ar": (-3, 4, -4), "ta": (0, 1, 2), "padl": 2, "padr": -2}
    keys = [(0.0, up), (0.24, OVER, "s"), (0.36, plus(OVER, hip=(0.6, -0.8, 1), tor=2, al=(6, 2, 0), hot=2), "l"), (HIT_2, SMITE, "q"), (HIT_2 + 0.06, plus(SMITE, hip=(0, 1.6, -1), tor=-3, head=-3, hot=2), "o"), (HIT_2 + 0.17, plus(SMITE, jaw=-10, hot=1), "s"),
            (HIT_2 + 0.31, hop, "o"), (HIT_2 + 0.46, land, "q"), (HIT_2 + 0.55, plus(land, hip=(0, 1.2, -1), tor=-2, hot=1), "o"), (d, dict(OUT, hot=0), "s")]
    return clip(r, keys, d, hit=HIT_2)


def build(r, S) -> dict: return {"atk_rake_1": one(r, S), "atk_rake_2": two(r, S)}


META = {}
