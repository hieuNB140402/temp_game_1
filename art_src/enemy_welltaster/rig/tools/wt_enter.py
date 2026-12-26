"""He comes in (1.6 s): the well has been standing there. A hand claps on its curb, then the other; he hangs from them a moment, hauls himself up to the waist, the wings come out over the stones, and
one stroke tears him out of it with the water. He hangs in the air, the water burning in his hand, and holds it out; the well goes back into the ground."""
import math

import wt_attacks as wa
import wt_pose as wp
from wt_attacks import _p

SECS = 1.62
CELL = 3.31                     # screen pt a cell
DOWN = [(0.0, 420, "s"), (0.08, 300, "o"), (0.24, 222, "s"), (0.34, 238, "s"), (0.55, 172, "s"), (0.62, 170, "l"), (0.70, 212, "q"), (0.76, 216, "o"), (0.97, 104, "s"), (1.03, 116, "s"), (1.20, -58, "o"), (1.40, -12, "s"), (1.50, -15, "s"), (SECS, 0, "s")]    # how deep he is, pt
CLAP_L, CLAP_R, OUT = 0.07, 0.19, 1.07
SLIP, AGAIN = 0.62, 0.76        # the first pull fails: the near hand slips off the wet stone, and claps on again
CURB = 11.0                     # cells: how high the stones stand where he holds them


def deep(t: float) -> float: return wp.sample([(a, {"tor": v}, e) for a, v, e in DOWN], t)["tor"]


def road() -> list: return [[round(i / 60, 4), 0, round(deep(i / 60), 1)] for i in range(int(SECS * 60) + 1)]


def enter(r, S: dict) -> dict:
    hang = {"hip": (0.0, 0.0, -3), "tor": -6, "hd": (0.0, 1.0, 0), "head": -10, "lf": (2.0, 0.0, 4), "rf": (3.0, 0.0, 8), "tt": 6, "ta": 0, "tb": -1, "tc": -2, "hot": 1}
    heave = {"hip": (-3.0, 0.0, -9), "tor": -12, "hd": (-0.5, -1.0, 0), "head": 14, "lf": (5.0, -3.0, 16), "rf": (7.0, -4.0, 22), "tt": 8, "hot": 1}
    burst = {"hip": (3.0, 0.0, 9), "tor": 13, "hd": (0.5, -1.5, 0), "head": 6, "al": (-4.0, -26.0, 58), "ar": (8.0, -4.0, -26), "lf": (-3.0, 2.0, -12), "rf": (-2.0, 2.0, -8), "tt": -6, "ta": -2, "tb": -3, "tc": -3, "hot": 1}
    show = _p(S, hip=(-1.0, 0.0, -2), tor=-3, head=-3, al=(-6.0, -3.0, 12), hot=1)
    ks = wa.wings([(0.0, hang), (0.24, hang, "s"), (0.34, _p(hang, hip=(0, 0, 2), tor=3, head=-5, hot=1), "s"), (0.55, _p(heave, hip=(1.0, 0, 3), tor=3, head=8, hot=1), "s"), (0.62, _p(heave, hip=(1.0, 0, 3), tor=3, head=10, hot=1), "l"), (0.72, _p(hang, hip=(-2.0, 0, 8), tor=9, head=-14, hot=1), "q"), (0.80, _p(hang, hip=(-1.0, 0, 2), tor=0, head=-8, hot=1), "s"), (0.97, heave, "s"), (1.03, _p(heave, hip=(-0.5, 0, -2), tor=-2, head=3, hot=1), "s"), (1.17, burst, "o"), (1.40, show, "s"), (1.48, show, "s"), (SECS, S, "s")],
                  [(OUT, 1.25), (OUT + 0.38, 0.7)], S); out = []
    for t, s, e in ks:
        d = deep(t) / CELL; let = max(0.0, min(1.0, (t - OUT + 0.04) / 0.1)); let = let * let * (3 - 2 * let)
        for k, clap, x, y in (("l", CLAP_L, -6.5, 120.5 - CURB - 73.0), ("r", CLAP_R, 9.0, 120.5 - CURB - 75.0)):
            come = max(0.0, 1 - t / clap) if t < clap else 0.75 * math.sin(math.pi * min(1.0, max(0.0, (t - SLIP) / (AGAIN - SLIP)))) if k == "r" else 0.0; g = (x, y - d - 13 * come * (1 if k == "l" else 1.6), (24 if k == "l" else -10) * (1 - come)); own = s["a" + k]; s["w" + k] = 1 - let; s["a" + k] = tuple(p * (1 - let) + q * let for p, q in zip(g, own))
        w = 1 - max(0.0, min(1.0, (t - 0.83) / 0.14)); w = w * w * (3 - 2 * w)                      # folded down along him as long as he is in the shaft
        for k in ("vl", "vr"): s[k] = tuple(p * (1 - w) + q * w for p, q in zip(s[k], (44.0, -20.0, -22.0)))
        out.append((t, s, e))
    return wp.clip(r, out, SECS, False, {"flame": wp.span(SECS, (OUT + 0.06, SECS))}, next="idle")
