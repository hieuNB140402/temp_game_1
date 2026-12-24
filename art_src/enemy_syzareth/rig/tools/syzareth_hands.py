"""The Two Hands (twin form): he thrusts both hands into two small tears in the air, and the same arms come out over the hero, grown. What his own hand does, the great one does: gold
presses down (parry), silver sweeps (dodge), at the last both clap. The great arms are fx/hands.py; the small tears hang on his wrists. Clock: 0 = the blow lands."""
from syzareth_solve import clip

SPAN = {1: (-1.55, 0.18), 2: (-0.42, 0.16), 3: (-0.31, 0.30), 4: (-0.53, 0.30), 5: (-0.60, 1.05)}
IMPACT = {1: 1.55, 2: 2.15, 3: 2.62, 4: 3.45, 5: 4.35}
IN, OUT = -1.02, 0.42      # his hands go into the tears (clock of 1) and come out of them (clock of 5)
LEGS = {"lf": (-34, 0, 0), "rf": (42, 0, 0)}
DRAW = dict({"pel": (4, 20, 2), "bel": -5, "tor": -10, "head": 14, "jaw": -8, "al": (40, -96, -20), "ar": (40, -96, -20), "wing": -20, "wt": -14}, **LEGS)
THRUST = dict({"pel": (0, 4, 0), "bel": 5, "tor": 8, "head": -6, "jaw": -26, "al": (104, 8, 0), "ar": (104, 8, 0), "wing": 34, "wm": 8, "wt": 18}, **LEGS)
RISE1 = dict({"pel": (12, 0, 5), "bel": 7, "tor": 14, "head": 0, "jaw": -22, "al": (152, 18, 0), "ar": (84, 10, 0), "shl": -10, "wing": 40, "wl": 10, "wt": 18}, **LEGS)
PRESS1 = dict({"pel": (-22, 40, -8), "bel": -13, "tor": -27, "head": 14, "jaw": -32, "al": (48, -10, 0), "ar": (110, 14, 0), "shl": -14, "wing": -12, "wt": -20}, **LEGS)
WIND2 = dict({"pel": (-24, 24, -8), "bel": -6, "tor": -12, "head": 4, "jaw": -18, "al": (66, 6, 0), "ar": (134, 18, 0), "shr": 8, "wing": 6, "wr": 26, "wt": 8}, **LEGS)
CUT2 = dict({"pel": (18, 30, 7), "bel": -9, "tor": 6, "head": -6, "jaw": -34, "al": (92, 10, 0), "ar": (26, -58, 0), "shr": 14, "wing": 4, "wr": -26, "wt": -14}, **LEGS)
CUT3 = dict({"pel": (-14, 22, -5), "bel": 4, "tor": -8, "head": 6, "jaw": -34, "al": (56, -20, 0), "ar": (138, 26, 0), "shr": -6, "wing": 20, "wr": 26, "wt": 22}, **LEGS)
RISE4 = dict({"pel": (16, -8, 6), "bel": 11, "tor": 20, "head": -8, "jaw": -28, "al": (168, 14, 0), "ar": (96, 6, 0), "shl": -14, "wing": 52, "wm": 12, "wt": 28}, **LEGS)
PRESS4 = dict({"pel": (-26, 72, -9), "bel": -17, "tor": -34, "head": 24, "jaw": -36, "al": (30, -16, 0), "ar": (118, 18, 0), "shl": -16, "wing": -26, "wm": -6, "wt": -28}, **LEGS)
WIDE5 = dict({"pel": (4, 0, 0), "bel": 11, "tor": 20, "head": -16, "jaw": -24, "al": (134, 30, 0), "ar": (134, 30, 0), "wing": 54, "wm": 14, "wt": 30}, **LEGS)
CLAP5 = dict({"pel": (-12, 46, -4), "bel": -14, "tor": -26, "head": 20, "jaw": -37, "al": (66, -104, 0), "ar": (66, -104, 0), "wing": -34, "wm": -8, "wt": -26}, **LEGS)
SPENT = dict({"pel": (0, 34, 0), "bel": -7, "tor": -14, "head": 10, "jaw": -14, "al": (30, 4, 0), "ar": (30, 4, 0), "wing": 0}, **LEGS)
KEYS = {1: [(-1.55, {}), (-1.20, DRAW), (-1.10, dict(DRAW, pel=(4, 24, 2)), "l"), (-0.98, THRUST, "i"), (-0.86, dict(THRUST, tor=11), "o"), (-0.62, dict(THRUST, tor=6)), (-0.24, RISE1), (-0.11, dict(RISE1, tor=17), "l"), (0.0, PRESS1, "i"), (0.09, dict(PRESS1, pel=(-25, 46, -9), tor=-31), "o"), (0.18, dict(PRESS1, tor=-29), "l")],
        2: [(-0.42, dict(PRESS1, tor=-29)), (-0.14, WIND2), (-0.09, dict(WIND2, tor=-15), "l"), (0.0, CUT2, "i"), (0.08, dict(CUT2, pel=(23, 33, 8), tor=9), "o"), (0.16, CUT2, "l")],
        3: [(-0.31, CUT2), (-0.09, dict(CUT2, pel=(26, 36, 9), tor=12)), (0.0, CUT3, "i"), (0.09, dict(CUT3, pel=(-18, 24, -6), tor=-12), "o"), (0.30, CUT3, "s")],
        4: [(-0.53, CUT3), (-0.20, RISE4), (-0.09, dict(RISE4, tor=24, pel=(18, -12, 6)), "l"), (0.0, PRESS4, "i"), (0.09, dict(PRESS4, pel=(-29, 80, -10), tor=-38), "o"), (0.30, dict(PRESS4, tor=-35), "l")],
        5: [(-0.60, dict(PRESS4, tor=-35)), (-0.22, WIDE5), (-0.09, dict(WIDE5, tor=25, head=-20), "l"), (0.0, CLAP5, "i"), (0.09, dict(CLAP5, pel=(-14, 54, -5), tor=-31), "o"), (0.44, dict(CLAP5, tor=-27), "l"), (0.66, SPENT), (1.05, {})]}


def build(rig, warn: list) -> dict:
    out = {}
    for n, keys in KEYS.items():
        a, b = SPAN[n]; k = lambda *p: [[round(t - a, 3), v, "s"] for t, v in p]
        fx = {"eyes": k((a, 0.0), (a + 0.3, 1.0), (b, 1.0)) if n == 1 else (k((a, 1.0), (0.6, 1.0), (b, 0.0)) if n == 5 else k((a, 1.0), (b, 1.0))), "dark": k((a, 1.0), (b, 1.0))}
        out["atk_hands_%d" % n] = clip(rig, [(round(x[0] - a, 3), x[1], x[2] if len(x) > 2 else "s") for x in keys], fx, warn=warn, hit=round(-a, 3))
    return out


META = {}
