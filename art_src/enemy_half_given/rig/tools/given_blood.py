"""Blood Stands Up, 3 blows, from his place. He lays the edge over his own cut and draws it along; what runs down the blade he flings out over the floor. It lies there. Then he closes his claw, and it gets up: once from before the hero, once
from behind him; and the third time, for which he goes down and heaves with everything he has, from under his feet. FLING: when the blood leaves the blade."""
from given_pose import clip, plus, pulse, span

FLING, HIT_1, HIT_2, HIT_3, G2, G3 = 0.80, 1.50, 0.34, 0.58, 0.64, 0.96
LAID = {"hip": (3.0, 7.0, 0), "tor": -2, "head": -6, "wl": 1, "pl": (5.0, -6.0, 60), "sw": 44, "wr": 1, "pr": (6.0, 8.0, -50), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 10, "padr": 6, "hot": 1, "front": 1}
DRAWN = {"hip": (5.0, 3.0, 6), "tor": 12, "head": 26, "wl": 1, "pl": (-17.0, -8.0, 50), "sw": 40, "wr": 1, "pr": (10.0, 2.0, -74), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 14, "padr": -8, "hot": 2, "heat": 1, "front": 1}
COCK = {"hip": (6.0, 7.0, 4), "tor": 6, "head": 8, "wl": 1, "pl": (6.0, -30.0, 40), "sw": 36, "wr": 1, "pr": (4.0, -6.0, -40), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 16, "padr": -4, "hot": 2, "heat": 1, "front": 1}
FLUNG = {"hip": (-5.0, 12.0, -14), "tor": -26, "head": 28, "wl": 1, "pl": (-18.0, 10.0, -50), "sw": -42, "wr": 1, "pr": (14.0, -4.0, -86), "fl": (-11.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": -4, "padr": 10, "hot": 1}
WAIT = {"hip": (0.0, 15.0, -12), "tor": -28, "head": 30, "wl": 1, "pl": (-4.0, 18.0, -46), "sw": -42, "wr": 1, "pr": (6.0, 14.0, -120), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 2, "padr": 6, "hot": 1}
FIST = {"hip": (2.0, 5.0, 2), "tor": -4, "head": 20, "wl": 1, "pl": (-3.0, 10.0, -38), "sw": -42, "wr": 1, "pr": (14.0, -30.0, -168), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 8, "padr": -14, "hot": 2}
POINT = {"hip": (-6.0, 8.0, -10), "tor": -20, "head": 26, "wl": 1, "pl": (-19.0, -12.0, -40), "sw": -26, "wr": 1, "pr": (14.0, -2.0, -80), "fl": (-11.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 6, "padr": -4, "hot": 2}
LATE = plus(POINT, hip=(1.0, 3.0, -2), tor=-5, pl=(1.0, 2.0, 0), pr=(-2.0, 5.0, 14), hot=1)
UNDER = {"hip": (2.0, 21.0, -16), "tor": -38, "head": 26, "wl": 1, "pl": (-6.0, 26.0, -34), "sw": -52, "wr": 1, "pr": (4.0, 28.0, -110), "fl": (-10.0, 0, 0), "fr": (14.0, -1.5, 46), "kr": -1, "padl": -2, "padr": 8, "hot": 2}
HEAVE = {"hip": (3.0, -4.0, 10), "tor": 14, "head": 20, "wl": 1, "pl": (-3.0, -44.0, 0), "sw": 6, "wr": 1, "pr": (18.0, -40.0, -176), "fl": (-10.0, -0.5, 10), "fr": (11.0, -2.0, 46), "kr": -1, "padl": 18, "padr": -20, "hot": 2}


def one(r, S) -> dict:
    d = round(HIT_1 + G2 - HIT_2, 4)
    keys = [(0.0, S), (0.09, dict(plus(S, hip=(1.0, -2.0, 2), tor=5, pl=(-1.0, -5.0, 24), sw=20), front=1), "i"), (0.28, LAID, "s"), (0.36, plus(LAID, tor=-1, hot=2), "l"), (0.58, DRAWN, "s"), (0.64, plus(DRAWN, tor=1, head=2, hot=2, heat=1), "l"), (0.73, COCK, "s"), (FLING + 0.02, FLUNG, "q"), (FLING + 0.09, plus(FLUNG, hip=(-0.6, 1.6, -1), tor=-3, hot=1), "o"), (1.12, WAIT, "s"),
            (HIT_1 - 0.12, plus(WAIT, hip=(0.4, 2.0, -1), tor=-3, pr=(-1.0, 3.0, 8), hot=2), "s"), (HIT_1, FIST, "q"), (HIT_1 + 0.07, plus(FIST, hip=(0.4, -1.0, 1), tor=2, pr=(1.0, -2.0, -4), hot=2), "o"), (d, plus(FIST, hip=(1.0, 2.0, 0), tor=-3, pr=(5.0, 8.0, 40), hot=1), "s")]
    return clip(r, keys, d, hit=HIT_1, fx={"gape": span(d, (0.34, 0.70)), "spray": pulse(0.55, d)})


def two(r, S) -> dict:
    d = round(HIT_2 + G3 - HIT_3, 4); cock = plus(FIST, hip=(1.0, 2.0, 0), tor=-3, pr=(5.0, 8.0, 40), hot=1)
    back = plus(cock, hip=(2.0, 1.0, 5), tor=8, head=-2, pl=(12.0, -14.0, 8), sw=2, pr=(1.0, 2.0, 6), hot=2)
    keys = [(0.0, cock), (HIT_2 - 0.10, back, "s"), (HIT_2, POINT, "q"), (HIT_2 + 0.07, plus(POINT, hip=(-0.8, 0.8, -1), tor=-2, pl=(-1.0, 0, 0), hot=2), "o"), (d, LATE, "s")]
    return clip(r, keys, d, hit=HIT_2)


def three(r, S) -> dict:
    d = HIT_3 + 0.62
    keys = [(0.0, LATE), (0.26, UNDER, "s"), (HIT_3 - 0.12, plus(UNDER, hip=(0.4, 1.6, -1), tor=-3, hot=2), "s"), (HIT_3, HEAVE, "q"), (HIT_3 + 0.08, plus(HEAVE, hip=(0.4, -1.0, 1), tor=2, head=3, hot=2), "o"), (HIT_3 + 0.24, plus(HEAVE, hip=(0.4, 0, 1), tor=2, head=3, hot=1), "l"), (d, dict(S, hot=0), "s")]
    return clip(r, keys, d, hit=HIT_3)


def build(r, S) -> dict: return {"atk_blood_1": one(r, S), "atk_blood_2": two(r, S), "atk_blood_3": three(r, S)}


META = {}
