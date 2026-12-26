"""The Half-Given hurt, broken, back on his feet, and dead."""
import math

import given_pose as pp
from given_pose import clip, plus, pulse, span

VFX = "res://assets/sprites/vfx/enemy_half_given/"


def hurt(r, S) -> dict:
    """A beast that is struck (0.5 s): the blow goes in at the cut, throws chest and head up and back, and blood is flung out; he does not give a step, he folds over it lower than before, and the eyes come up."""
    S = dict(S); back = {"hip": (4.0, 6.0, 4), "tor": 4, "head": 26, "wl": 1, "pl": (1.0, 12.0, -30), "sw": -46, "wr": 1, "pr": (12.0, -12.0, -78), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 10, "padr": -12, "hot": 2}
    fold = plus(S, hip=(-1.0, 3.6, -4), tor=-14, head=6, pr=(-6.0, 9.0, 34), padl=-4, padr=6, hot=1)
    return clip(r, [(0.0, S), (0.05, back, "o"), (0.11, plus(back, hip=(0.8, 0.2, 1), head=4, hot=2), "l"), (0.24, fold, "s"), (0.33, plus(fold, tor=-1, head=5, hot=1), "l"), (0.5, dict(S, hot=0), "s")], 0.5, False, {"spray": pulse(0.02, 0.5)})


# On all fours: the sword lies flat under his fist, the claws are in the stone, and the cut drags at him.
FOURS = {"hip": (4.0, 23.0, -26), "tor": -44, "head": 44, "wl": 1, "pl": (-6.0, 37.0, 24), "sw": -88, "wr": 1, "pr": (2.0, 36.0, 26), "fl": (3.0, 0, 0), "fr": (15.0, -2.0, 56), "kr": -1, "padl": 4, "padr": 8, "hot": 1}


def stagger(r, S) -> dict:
    """Break (0.9 s): the cut tears open. It takes him by the chest, up on his toes and forward; he loses the pull, and comes down on both hands."""
    d = 0.9; up = {"hip": (-6.0, -1.0, 6), "tor": 16, "head": 30, "wl": 1, "pl": (6.0, 6.0, -10), "sw": -60, "wr": 1, "pr": (16.0, -6.0, -84), "fl": (-10.0, -0.5, 12), "fr": (10.0, -2.0, 50), "kr": -1, "padl": 12, "padr": -14, "hot": 2}
    keys = [(0.0, S), (0.07, up, "o"), (0.16, plus(up, hip=(-1.0, -0.6, 1), tor=2, head=4, hot=2), "l"), (0.24, plus(up, hip=(-1.4, 0.4, 0), tor=-1, hot=2), "l"), (0.42, plus(FOURS, hip=(-3.0, 0.6, -2), tor=-6, head=-20, hot=2), "q"), (0.54, plus(FOURS, hip=(-3.4, 1.4, -2), tor=-8, head=-24, hot=2), "o"), (0.74, plus(FOURS, tor=2, head=-4, hot=1), "s"), (d, FOURS, "s")]
    return clip(r, keys, d, False, {"spray": span(d, (0.02, 0.36)), "slam": pulse(0.42, d), "gape": span(d, (0.05, d))}, next="stunned")


def stunned(r, S) -> dict:
    """2.2 s loop: it pulls, twice a round, once short and once long. The chest goes forward, the head is thrown up, the claws plough; between two pulls he hangs between his own shoulders and heaves for air."""
    T = 2.2; w = lambda t, a, n: max(0.0, math.sin(math.pi * min(1.0, max(0.0, (t - a) / n)))) ** 0.7; keys = []
    for i in range(45):
        t = i / 44 * T; a, b = w(t, 0.25, 0.42) * 0.75, w(t, 1.10, 0.75); q = max(a, b); tr = math.sin(t * math.tau * 11) * q; br = math.sin(t / T * math.tau * 3) * (1 - q)
        keys.append((t, plus(FOURS, hip=(-4.5 * q + 0.3 * tr, 1.0 * q - 0.5 * br, 3 * q), tor=7 * q + 0.8 * tr - 1.6 * br, head=16 * q - 11 * (1 - q) + 2 * br, pr=(-2.6 * q, 0.0, 6 * q), padl=-4 * q, padr=-5 * q, hot=2 if q > 0.35 else 1), "l"))
    return clip(r, keys, T, True, {"gape": span(T, (0, T))})


def hurt_stunned(r, S) -> dict:
    d = 0.42; jolt = plus(FOURS, hip=(2.4, -2.4, 6), tor=13, head=12, pr=(3.0, -7.0, -26), hot=2)
    return clip(r, [(0.0, FOURS), (0.05, jolt, "o"), (0.12, plus(jolt, head=4, hot=2), "l"), (0.26, plus(FOURS, hip=(-0.6, 1.4, -2), tor=-6, head=-14, hot=1), "s"), (d, FOURS, "s")], d, False, {"low": pulse(0.02, d), "gape": span(d, (0.0, d))}, next="stunned")


def recover(r, S) -> dict:
    """1.0 s: he drives his own claws into the cut and holds it shut, gets his legs under him with it, and tears the hand away: up, wide open, howling; then down into the crouch."""
    d = 1.0; grip = plus(FOURS, hip=(-1.0, -2.0, 2), tor=6, head=-22, hot=2); grip["pr"] = (-28.0, 7.0, 66)
    howl = {"hip": (0.0, 4.0, 4), "tor": 8, "head": 24, "wl": 1, "pl": (-4.0, 10.0, -26), "sw": -44, "wr": 1, "pr": (14.0, -14.0, -92), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 12, "padr": -12, "hot": 2}
    keys = [(0.0, FOURS), (0.18, grip, "o"), (0.32, plus(grip, hip=(0.4, 1.4, -2), tor=-4, hot=2), "s"), (0.52, dict(plus(howl, hip=(0, 5.0, -8), tor=-28, head=-22, pl=(0, 6.0, -12), hot=2), pr=(-29.0, -4.0, 60)), "s"), (0.62, howl, "o"), (0.76, plus(howl, tor=2, head=3, hot=2), "l"), (d, dict(S, hot=0), "s")]
    return clip(r, keys, d, False, {"gape": span(d, (0.0, 0.2)), "spray": pulse(0.56, d)}, next="idle")


GONE = 1.06


def defeated(r, S) -> dict:
    """1.8 s: he stops holding on. The last blow drives him up and back; he looks at the cut, and lets the sword go down and the arms fall open; it opens from his throat to his knees, a door with red light in it, and he is
    taken through it, the half that was still owed. It shuts, and what he bled falls on the stones."""
    d = 1.8; hit = {"hip": (4.0, 5.0, 5), "tor": 8, "head": 26, "wl": 1, "pl": (2.0, 10.0, -26), "sw": -46, "wr": 1, "pr": (13.0, -12.0, -80), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 12, "padr": -13, "hot": 2}
    look = {"hip": (1.0, 8.0, -2), "tor": -10, "head": -14, "wl": 1, "pl": (0.0, 13.0, -42), "sw": -42, "wr": 1, "pr": (-23.0, -5.0, 58), "fl": (-9.0, 0, 0), "fr": (11.0, -1.0, 34), "kr": -1, "hot": 1}
    give = {"hip": (-1.0, -3.0, 4), "tor": 12, "head": 26, "wl": 1, "pl": (-9.0, 4.0, -8), "sw": -58, "wr": 1, "pr": (12.0, 2.0, -58), "fl": (-7.0, -1.0, 14), "fr": (6.0, -1.5, 34), "kr": -1, "padl": 10, "padr": -10, "hot": 2}
    took = {"hip": (0.0, -4.0, 3), "tor": 8, "head": 14, "wl": 1, "pl": (10.0, 2.0, -20), "sw": 40, "wr": 1, "pr": (-20.0, -4.0, 50), "fl": (-3.0, -2.0, 20), "fr": (2.0, -2.0, 40), "kr": -1, "padl": 4, "padr": -4, "hot": 2}      # drawn together, the sword with him
    keys = [(0.0, S), (0.05, hit, "o"), (0.13, plus(hit, head=3, hot=2), "l"), (0.42, look, "s"), (0.6, plus(look, tor=-1, head=-2, hot=1), "l"), (0.86, give, "s"), (0.94, plus(give, hip=(-0.6, -1.4, 1), tor=2, head=4, hot=2), "l"), (1.08, took, "q"), (d, took, "l")]
    return clip(r, keys, d, False, {"spray": pulse(0.02, d), "taken": pulse(0.62, d), "fade": [[0.0, 0.0, "l"], [GONE, 0.0, "l"], [1.18, 1.0, "s"], [d, 1.0, "l"]]})


def build(r, S) -> dict: return {f.__name__: f(r, S) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated)}


META = {"loops": [{"param": p, "sheet": VFX + n, "at": at, "loop": loop, "level": lev} for p, n, at, loop, lev in (
    ("drip", "drip", "brand", True, True), ("spray", "spray", "brand", False, True), ("low", "spray_low", "brand", False, True), ("slam", "slam", "palms", False, True), ("gape", "gape", "brand", True, False), ("taken", "taken", "brand", False, True))],
    "fx_points": {"palms": ["ground", [0.0, 0.0]]}}
