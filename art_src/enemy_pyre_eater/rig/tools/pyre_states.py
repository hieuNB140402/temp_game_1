"""The Pyre Eater hurt, broken, back on his feet, and dead."""
import math

import pyre_pose as pp
from pyre_pose import clip, plus, pulse, span

VFX = "res://assets/sprites/vfx/enemy_pyre_eater/"
OUT = {"hip": (0, 1.2, 0), "tor": -2.0, "head": 2.0, "al": (3, -4, 3), "ar": (-3, 4, -4), "ta": (0, 1, 2), "padl": 2, "padr": -2}      # where the idle begins


def hurt(r, S) -> dict:
    """The blow goes into the furnace (0.55 s): the hips give first, the chest and the head are thrown back after them, the jaw is knocked open and coals fly out; then the whole weight
    comes forward again over the front foot, the head low, burning."""
    back = {"hip": (3.4, 0.6, 5), "tor": 9, "head": 13, "jaw": 24, "al": (34, 22, 16), "ar": (-26, -20, -14), "fr": (3.0, 0, 0), "ta": (-6, -10, -14), "padl": 8, "padr": -8, "hot": 2}
    fore = {"hip": (-1.6, 3.0, -3), "tor": -9, "head": -7, "jaw": 6, "al": (-12, -20, 18), "ar": (14, 16, -18), "fr": (2.0, 0, 0), "ta": (3, 6, 10), "hot": 2}
    return clip(r, [(0.0, S), (0.05, back, "o"), (0.12, plus(back, hip=(0.8, 0.3, 1), head=4, hot=2), "l"), (0.28, fore, "s"), (0.4, plus(OUT, hip=(0, 1.0, -1), tor=-2, head=-2, hot=1), "s"), (0.55, dict(OUT, hot=0), "s")], 0.55, False, {"coals": pulse(0.02, 0.55)})


# Down on the near knee, one hand braced on his thigh, the other clamped over his own mouth: they are screaming and he will not let them out.
KNEEL = {"hip": (3.0, 10.5, -4), "tor": -13, "head": -10, "wr": 1, "pr": (-11.0, 12.0, 24), "wl": 1, "pl": (18.0, -11.0, 62), "bl": 1, "fl": (-3.0, 0, 0), "fr": (12.0, -3.0, 34), "ta": (-8, -6, -10), "padl": 4, "padr": 6, "hot": 0}


def stagger(r, S) -> dict:
    """Break (0.95 s): knocked off his line, a step back that does not hold; the knee strikes the floor, the hand catches the thigh, and with the last of his will he claps the other hand over his mouth."""
    d = 0.95; hit = {"hip": (4.0, -0.4, 8), "tor": 11, "head": 17, "jaw": 34, "al": (48, 26, 20), "ar": (-34, -24, -18), "fl": (-1.0, -1.5, 8), "fr": (5.0, 0, 0), "ta": (-8, -12, -16), "padl": 9, "padr": -9, "hot": 2}
    keys = [(0.0, S), (0.06, hit, "o"), (0.17, plus(hit, hip=(1.6, 0.8, 1), head=4, hot=2), "l"),
            (0.34, {"hip": (4.0, 4.0, 2), "tor": 0, "head": 8, "jaw": 30, "al": (30, 10, 10), "ar": (-30, 30, 0), "wr": 0.4, "pr": KNEEL["pr"], "fl": (-2.0, 0, 0), "fr": (10.0, -0.5, 16), "ta": (-4, -4, -6), "hot": 1}, "s"),
            (0.48, plus(KNEEL, hip=(0.4, 1.4, -3), tor=-5, head=12, jaw=26, wl=-0.7, hot=2), "q"), (0.64, plus(KNEEL, tor=2, head=-4, hot=1), "s"), (0.76, plus(KNEEL, hip=(0, 0.6, 0), tor=-2, head=3, hot=0), "s"), (d, KNEEL, "s")]
    return clip(r, keys, d, False, {"coals": pulse(0.02, d), "leak": span(d, (0.66, d))}, next="stunned")


def stunned(r, S) -> dict:
    """He holds his own jaws shut (2.4 s loop). Twice a round it swells inside him: the back heaves, the cracks flare, light squeezes out between the claws, and he presses it down again."""
    w = lambda t: max(0.0, math.sin(math.pi * min(1.0, t))) ** 0.8; keys = []
    for i in range(49):
        t = i / 48 * 2.4; a = w((t - 0.25) / 0.7) if 0.25 < t < 0.95 else 0.0; b = w((t - 1.35) / 0.85) if 1.35 < t < 2.2 else 0.0; q = max(a, b); tr = 0.5 * math.sin(t * math.tau * 10) * q
        keys.append((t, plus(KNEEL, hip=(tr * 0.4, -1.0 * q, 0), tor=4.0 * q + tr, head=3.0 * q - tr, jaw=9 * q, pl=(0.0, 1.0 * q, 0), ta=(2 * q, 5 * q, 9 * q), hot=2 if q > 0.8 else 1 if q > 0.3 else 0), "l"))
    return clip(r, keys, 2.4, True, {"leak": span(2.4, (0, 2.4))})


def hurt_stunned(r, S) -> dict:
    d = 0.42; jolt = plus(KNEEL, hip=(1.6, -0.6, 3), tor=8, head=14, jaw=22, pl=(4.0, 3.0, 20), hot=2)
    return clip(r, [(0.0, KNEEL), (0.05, jolt, "o"), (0.12, plus(jolt, head=3, hot=2), "l"), (0.27, plus(KNEEL, tor=-3, head=-5, hot=1), "s"), (d, KNEEL, "s")], d, False, {"coals": pulse(0.02, d), "leak": span(d, (0.2, d))}, next="stunned")


def recover(r, S) -> dict:
    """He swallows it (1.0 s): the head goes down hard, the light runs from his throat to his chest, he pushes himself off his thigh and rises, chest out, all cracks burning."""
    d = 1.0; gulp = plus(KNEEL, hip=(-0.4, 1.2, -1), tor=-5, head=-9, hot=1)
    up = {"hip": (0.0, -1.0, 2), "tor": 8, "head": 9, "jaw": 20, "al": (30, -8, -14), "ar": (-34, 10, 14), "fl": (-1.0, 0, 0), "fr": (2.0, 0, 0), "ta": (4, -10, -18), "padl": -9, "padr": 9, "hot": 2}
    return clip(r, [(0.0, KNEEL), (0.18, plus(KNEEL, tor=5, head=9, jaw=8, hot=2), "s"), (0.32, gulp, "q"), (0.42, plus(gulp, hot=1), "l"), (0.66, up, "b"), (0.8, plus(up, tor=1, head=2, hot=2), "l"), (0.92, plus(OUT, hip=(0, 0.8, -1), tor=-2, head=-2, hot=1), "s"), (d, dict(OUT, hot=0), "s")], d, False, {"leak": span(d, (0, 0.2)), "swallow": pulse(0.3, d)}, next="idle")


def defeated(r, S) -> dict:
    """He lets them go (3.0 s). The last blow bends him over; he clamps his mouth with both claws once more, and then he does not. He stands up straight, lifts his face, opens his jaws,
    and every fire he ever swallowed leaves him upwards, without a sound. The cracks go out from the hands inwards. What is left is slag in the shape of a man who bows his head; it falls to ash."""
    d = 3.0; hit = {"hip": (3.6, 1.0, 6), "tor": 9, "head": 14, "jaw": 28, "al": (40, 24, 18), "ar": (-30, -20, -14), "fr": (4.0, 0, 0), "ta": (-6, -10, -14), "hot": 2}
    hold = {"hip": (0.5, 4.0, -3), "tor": -13, "head": -8, "jaw": 4, "wl": 1, "pl": (19.0, -15.0, 62), "wr": 1, "pr": (-35.0, -16.0, 74), "br": 1, "fr": (3.0, 0, 0), "ta": (-4, -4, -6), "hot": 2}
    free = {"hip": (0.4, -0.6, 2), "tor": 9, "head": 22, "jaw": 50, "al": (26, 4, 12), "ar": (-22, -4, -12), "fr": (2.0, 0, 0), "ta": (0, -2, -4), "padl": -6, "padr": 6, "hot": 2}
    cold = {"hip": (0.2, 1.6, 0), "tor": -7, "head": -11, "jaw": 8, "al": (2, 4, 4), "ar": (0, -4, -4), "fr": (2.0, 0, 0), "ta": (2, 6, 10), "hot": 3}
    keys = [(0.0, S), (0.05, hit, "o"), (0.13, plus(hit, head=3, hot=2), "l"), (0.38, hold, "s"), (0.5, plus(hold, tor=2, head=2, jaw=6, hot=2), "s"), (0.62, plus(hold, tor=-1, hot=2), "s"), (0.96, free, "s"), (1.7, plus(free, tor=1.5, head=3, hip=(0, -0.4, 0), hot=2), "s"), (1.95, plus(free, tor=-3, head=-8, jaw=-14, hot=3), "s"), (2.3, cold, "s"), (d, cold, "l")]
    return clip(r, keys, d, False, {"coals": pulse(0.02, d), "leave": pulse(0.86, d), "fade": [[0.0, 0.0, "l"], [2.3, 0.0, "l"], [2.95, 1.0, "s"], [d, 1.0, "l"]]})


def build(r, S) -> dict: return {f.__name__: f(r, S) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated)}


META = {"loops": [{"param": p, "sheet": VFX + n, "at": at, "loop": loop, "level": True, **({"z": z} if z else {})} for p, n, at, loop, z in (
    ("coals", "coals", "chest", False, 0), ("leak", "leak", "mouth", True, 0), ("swallow", "swallow", "throat", False, 0), ("leave", "leave", "mouth", False, 0))]}
