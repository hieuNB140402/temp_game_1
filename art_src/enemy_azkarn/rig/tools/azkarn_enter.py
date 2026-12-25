"""Azkarn comes into a fight: "the lamps go out" (2026-12-25). Five little lamps burn round the field; one after another they go out, faster and faster, and what light each had runs to one point.
Then it is quite dark and nothing beats (LAST to HERE). The clock of fire strikes, and he has been standing there all the time: a keeper over his upright scythe. His hours run forward and are dragged
back to the one he keeps; he lifts his head, and the scythe comes down before him and round into its place with his whole body behind it. fx/enter.py draws the lamps and the dark he comes out of."""
from azkarn_solve import clip, hours, pulse, ramp

OUT = (0.30, 0.50, 0.67, 0.81, 0.93); LAST, HERE, SEC = 1.09, 1.36, 2.6; CUT = (2.03, 2.18)      # OUT: when a lamp goes out; LAST: its light has reached the point
RIG = {"hidden": HERE, "shakes": [[HERE, 9, 0.22], [2.13, 7, 0.16]], "dim": [0.66, 0.05, 1.37, 0.55]}

VIGIL = {"hip": (2, 9, -2), "tor": -9, "head": -26, "hl": (10, 2), "al": (0, 0, 24), "hr": (5, -8), "scy": -131, "leg": (-8, 26), "far": 6, "sq": 0.9, "core": 0.6, "ring": (0, 1, 0)}
SWELL = dict(VIGIL, hip=(2, 4, 1), tor=1, head=-14, hl=(2, -8), core=1.9, pad=6, leg=(-4, 18), ring=(0, -2, 0))
LOAD = {"hip": (7, 6, 9), "tor": 13, "head": -2, "hl": (-14, -16), "al": (0, 0, -20), "hr": (6, -26), "scy": -112, "leg": (16, 22), "far": -16, "robe": -8, "core": 1.7, "ring": (2, 0, 0), "pad": 8}
DOWN = {"hip": (-8, 4, -9), "tor": -14, "head": 4, "hl": (14, -4), "hr": (-20, -4), "scy": -236, "slip": 10, "leg": (24, 16), "far": 30, "robe": 14, "core": 1.4, "ring": (-2, 0, 0)}
THROUGH = {"hip": (-6, 7, -4), "tor": -7, "head": 6, "hl": (12, -2), "hr": (-4, 6), "scy": -338, "slip": 5, "leg": (16, 14), "far": 18, "robe": 26, "core": 1.2, "ring": (-1, 0, 0)}
OVER = dict(THROUGH, hip=(-5, 7, -2), tor=-5, scy=-372, hr=(0, 3), robe=18)


def build(rig, warn: list) -> dict:
    keys = [(0.0, VIGIL, "l"), (HERE + .16, VIGIL, "l"), (HERE + .30, SWELL, "o"), (1.78, dict(SWELL, head=-8, core=1.5), "s"), (1.98, LOAD, "s"), (CUT[0], dict(LOAD, hip=(8, 7, 10), scy=-108), "l"), (2.12, DOWN, "i"), (CUT[1], THROUGH, "l"), (2.28, OVER, "o"), (SEC, {"scy": -360}, "s")]
    face = hours((0, 0), (HERE + .06, 1), (HERE + .10, 3), (HERE + .15, 2), (HERE + .22, 4), (HERE + .26, 6), (HERE + .31, 5), (1.76, 4), (1.81, 3), (1.86, 1), (1.90, -1), (1.95, 0), (2.10, 2), (2.14, 6), (2.18, 9), (2.24, 11), (2.32, 12))
    return {"enter": clip(rig, keys, {"strike": pulse(SEC, (HERE, HERE + .09)), "eyes": ramp((0.0, 0.0), (HERE + .18, 0.0), (HERE + .30, 1.0), (2.3, 1.0), (SEC, 0.0))}, nxt="idle", swap=face)}


META = {"enter": RIG}
