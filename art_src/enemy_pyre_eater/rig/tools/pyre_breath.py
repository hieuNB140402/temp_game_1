"""Open Mouth, 3 blows, from where he stands. He breathes in, and the fire of all the pyres comes up out of his belly: low over the floor, back high, and then he stops holding it.
While it pours out of him he braces himself: elbows bent and out, claws spread beside the hips, as one who holds on against his own throat."""
import pyre_pose as pp
from pyre_pose import clip, plus

HIT_1, HIT_2, HIT_3 = 1.30, 0.50, 1.02
IN = {"hip": (2.0, 1.0, 5), "tor": 13, "head": 13, "jaw": 12, "al": (-16, 40, 6), "ar": (-34, 36, 14), "ta": (-8, -14, -20), "padl": -10, "padr": 10, "hot": 1}
FULL = plus(IN, hip=(0.6, -1.0, 1), tor=4, head=5, jaw=-12, al=(-6, 14, 6), ar=(-8, 14, 6), hot=2)
LOW = {"hip": (-3.0, 7.0, -7), "tor": -21, "head": 1, "jaw": 46, "al": (12, 26, -20), "ar": (-22, 50, 12), "fr": (2.0, 0, 0), "ta": (-22, -14, -8), "padl": 8, "padr": -8, "hot": 2}
HIGH = {"hip": (-0.5, 1.5, -1), "tor": -9, "head": 11, "jaw": 50, "al": (-2, 34, -14), "ar": (-26, 46, 14), "fr": (2.0, 0, 0), "ta": (-12, -8, -6), "padl": 4, "padr": -4, "hot": 2}
SHUT = {"hip": (1.0, 7.5, -4), "tor": -15, "head": -13, "jaw": 0, "wl": 1, "pl": (18.0, -9.0, 62), "wr": 1, "pr": (-36.0, -9.0, 74), "br": 1, "fr": (2.0, 0, 0), "ta": (4, 0, -4), "hot": 1}
RISE = {"hip": (2.4, -1.0, 6), "tor": 15, "head": 16, "jaw": 6, "al": (-10, 62, 10), "ar": (-46, 58, 18), "fr": (2.0, 0, 0), "ta": (-14, -18, -22), "padl": -12, "padr": 12, "hot": 2}
BURST = {"hip": (-4.0, 6.0, -8), "tor": -17, "head": 6, "jaw": 60, "al": (20, 22, -26), "ar": (-44, 58, 4), "fl": (-3.0, 0, 0), "fr": (4.0, 0, 0), "ta": (-28, -20, -14), "padl": 14, "padr": -14, "hot": 2}


def one(r, S) -> dict:
    """He sets his feet, 0.30 to 1.00 the breath, then the head is thrown forward and down; the stream runs along the floor and reaches the hero at HIT_1."""
    d = HIT_1 + 0.25
    keys = [(0.0, S), (0.22, {"hip": (-0.6, 3.6, -3), "tor": -8, "head": -6, "al": (8, 6, 0), "ar": (4, 8, 0), "ta": (4, 5, 5), "hot": 0}, "s"), (0.32, {"hip": (-0.6, 4.0, -3), "tor": -9, "head": -7, "al": (8, 8, 0), "ar": (4, 10, 0), "ta": (4, 5, 5), "hot": 1}, "l"),
            (0.74, IN, "s"), (0.92, FULL, "s"), (1.0, plus(FULL, tor=1, head=2, hot=2), "l"), (1.10, LOW, "q"), (HIT_1, plus(LOW, tor=-1, head=2, hot=2), "s"), (d, plus(LOW, hip=(0, -0.5, 0), head=4, hot=2), "s")]
    return clip(r, keys, d, hit=HIT_1, steady=True)


def two(r, S) -> dict:
    """Without a breath between: the head comes up and the whole stream is lifted off the floor to the height of his face."""
    d = HIT_2 + 0.34; low = plus(LOW, hip=(0, -0.5, 0), head=4, hot=2)
    return clip(r, [(0.0, low), (0.16, plus(low, hip=(0.6, 1.4, -1), head=-6, hot=2), "s"), (HIT_2 - 0.06, plus(HIGH, head=-3, hot=2), "s"), (HIT_2, HIGH, "o"), (HIT_2 + 0.16, plus(HIGH, head=5, tor=2, hot=2), "s"), (d, plus(HIGH, hip=(0.5, 2.0, -1), tor=-3, head=-8, jaw=-36, hot=1), "q")], d, hit=HIT_2, steady=True)


def three(r, S) -> dict:
    """He claps both claws over his mouth. It swells, shakes him, and there is one beat of nothing; then he tears his own hands away."""
    d = HIT_3 + 0.86; now = plus(HIGH, hip=(0.5, 2.0, -1), tor=-3, head=-8, jaw=-36, hot=1); q = []
    for i in range(12): t = 0.26 + i * 0.03; q.append((t, plus(SHUT, hip=((-1) ** i * (0.3 + i * 0.06), -0.12 * i, 0), tor=0.45 * i, head=0.4 * i, jaw=0.9 * i, hot=2 if i > 4 else 1), "l"))
    OUT = {"hip": (0, 1.2, 0), "tor": -2.0, "head": 2.0, "al": (3, -4, 3), "ar": (-3, 4, -4), "ta": (0, 1, 2), "padl": 2, "padr": -2}
    keys = [(0.0, now), (0.20, SHUT, "q")] + q + [(0.72, plus(SHUT, tor=5, head=5, jaw=10, hot=2), "l"), (0.88, RISE, "s"), (0.94, plus(RISE, head=3, hot=2), "l"), (HIT_3 - 0.02, BURST, "q"), (HIT_3 + 0.06, plus(BURST, hip=(1.6, 0, 1), head=3, hot=2), "o"), (HIT_3 + 0.24, plus(BURST, hip=(2.0, -0.6, 1), tor=1, head=5, hot=2), "s"),
            (HIT_3 + 0.42, {"hip": (0.5, 5.0, -3), "tor": -11, "head": -10, "jaw": 10, "al": (6, -10, 6), "ar": (-8, 10, -6), "ta": (0, 2, 4), "hot": 1}, "s"), (HIT_3 + 0.56, {"hip": (0.3, 5.0, -3), "tor": -10, "head": -9, "jaw": 6, "al": (6, -10, 6), "ar": (-8, 10, -6), "ta": (0, 2, 4), "hot": 1}, "l"), (d, dict(OUT, hot=0), "s")]
    return clip(r, keys, d, hit=HIT_3)


def build(r, S) -> dict: return {"atk_breath_1": one(r, S), "atk_breath_2": two(r, S), "atk_breath_3": three(r, S)}


META = {}
