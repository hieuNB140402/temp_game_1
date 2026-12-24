"""Tail Through the Dark (both forms): he rears his tail over his head and drives it into his own shadow; it comes out of the hero's, before him, then behind him. For the third he turns
his whole body into it: under the hero it winds round his legs, and he tears it upwards. He never leaves his place. Clock: 0 = the blow lands. The long tail is painted (fx/through.py),
his own is scaled away meanwhile."""
from syzareth_solve import clip

SPAN = {1: (-1.55, 0.2), 2: (-0.42, 0.3), 3: (-0.78, 1.15)}
IMPACT = {1: 1.35, 2: 1.97, 3: 3.05}
OUT, BACK = -1.36, 0.80
REAR = {"pel": (10, 0, 5), "bel": 5, "tor": 9, "head": -2, "jaw": -22, "al": (50, 28, 18), "ar": (64, 28, 20), "wing": 30, "wm": 8, "wt": 16, "lf": (-10, 0, 0), "rf": (22, 0, 0)}
REAR2 = dict(REAR, pel=(13, -4, 6), tor=13, head=-6, wing=38, al=(58, 32, 22), ar=(74, 30, 22))
DRIVE = {"pel": (-8, 58, -4), "bel": -14, "tor": -26, "head": -2, "jaw": -30, "al": (46, -18, -20), "ar": (52, -14, -16), "wing": -26, "wm": -6, "wt": -18, "lf": (-34, 0, 0), "rf": (40, 0, 0)}
FEEL = {"pel": (-2, 62, -3), "bel": -15, "tor": -28, "head": 12, "jaw": -12, "al": (40, -30, -26), "ar": (46, -28, -24), "wing": -14, "wm": 2, "wt": 4, "lf": (-34, 0, 0), "rf": (40, 0, 0)}
WIND1 = dict(FEEL, pel=(18, 56, 5), tor=-12, bel=-7, head=8, jaw=-20, al=(18, -40, -20), ar=(74, 22, 14), wing=8, wt=14)
LASH1 = dict(FEEL, pel=(-26, 60, -9), tor=-34, bel=-18, head=8, jaw=-32, al=(86, 26, 18), shl=-16, ar=(16, -34, -18), wing=-34, wm=-10, wt=-24)
WIND2 = dict(FEEL, pel=(-30, 52, -10), tor=-38, head=18, al=(96, 30, 20), ar=(10, -40, -18), wing=-24)
LASH2 = dict(FEEL, pel=(24, 58, 8), tor=-8, bel=-4, head=-10, jaw=-32, al=(8, -44, -22), ar=(96, 34, 22), shl=14, wing=26, wm=8, wt=22)
KNOT = {"pel": (22, 84, 7), "bel": -14, "tor": -22, "head": 20, "jaw": -14, "al": (14, -46, -30), "ar": (30, -40, -28), "shl": 16, "wing": -30, "wm": -6, "wt": -12, "lf": (-40, 0, 0), "rf": (48, 0, 0)}
KNOT2 = dict(KNOT, pel=(28, 94, 9), tor=-26, head=28, jaw=-24, wing=-38, shl=20)
TEAR = {"pel": (-14, -8, -4), "bel": 9, "tor": 17, "head": 12, "jaw": -36, "al": (150, 34, 30), "ar": (140, 34, 28), "wing": 44, "wm": 14, "wt": 30, "lf": (-40, 0, 0), "rf": (48, 0, 0)}
TEAR2 = dict(TEAR, pel=(-12, 2, -3), tor=14, wing=30, wt=6, al=(138, 26, 22), ar=(128, 26, 22), head=16)
STAND = {"pel": (0, 14, 0), "bel": -3, "tor": -6, "head": -8, "jaw": -12, "al": (24, 8, 4), "ar": (24, 8, 4), "wing": 2, "lf": (-14, 0, 0), "rf": (18, 0, 0)}


def without(c: dict, a: float, b: float) -> dict:
    """His own tail is gone from a to b (clip time): hard cuts."""
    d = c["duration"]
    keys = [[0.0, 0.0 if a <= 0 else 1.0]] + ([[a - 0.002, 1.0], [a, 0.0]] if a > 0 else []) + ([[b, 0.0], [b + 0.002, 1.0]] if b < d else []) + [[d, 1.0 if b < d else 0.0]]
    own = next((t for t in c["tracks"] if t["part"] == "tail_a"), None)
    if own: c["tracks"].remove(own)
    c["tracks"].append({"part": "tail_a", "keys": [[round(t, 3), 0.0, 0.0, 0.0, s, s, "l"] for t, s in keys]})
    return c


def build(rig, warn: list) -> dict:
    K = {1: [(-1.55, {}), (-1.26, REAR), (-1.06, REAR2, "o"), (-1.0, dict(REAR2, tor=14.5), "l"), (-0.90, DRIVE, "i"), (-0.82, dict(DRIVE, pel=(-10, 70, -5), tor=-30), "o"), (-0.56, FEEL), (-0.2, WIND1), (-0.10, dict(WIND1, pel=(20, 58, 6), tor=-10), "l"), (0.0, LASH1, "i"), (0.09, dict(LASH1, pel=(-30, 64, -10), tor=-37), "o"), (0.2, dict(LASH1, tor=-35), "l")],
         2: [(-0.42, dict(LASH1, tor=-35)), (-0.18, WIND2), (-0.09, dict(WIND2, tor=-40), "l"), (0.0, LASH2, "i"), (0.09, dict(LASH2, pel=(28, 62, 9), tor=-4), "o"), (0.3, dict(LASH2, tor=-8), "s")],
         3: [(-0.78, dict(LASH2, tor=-8)), (-0.42, KNOT), (-0.24, KNOT2, "s"), (-0.09, dict(KNOT2, pel=(30, 97, 10), head=30), "l"), (0.0, TEAR, "i"), (0.10, dict(TEAR, tor=20, pel=(-14, -12, -4), wing=50), "o"), (0.34, TEAR2, "s"), (0.78, STAND), (1.15, {})]}
    out = {}
    for n, keys in K.items():
        a, b = SPAN[n]; d = round(b - a, 3); t0, t1 = (OUT - a if n == 1 else 0.0), (BACK - a if n == 3 else 9.0)

        def strain(t: float, s: dict, n=n, a=a) -> dict:      # the thing pulls at him while it runs through the floor
            import math
            z = t + a; on = (n == 1 and -0.84 < z < -0.2) or (n == 3 and -0.6 < z < -0.02)
            if on: q = math.sin(z * 34); s = dict(s, pel=(s["pel"][0], s["pel"][1] + 3.0 * q, s["pel"][2]), tor=s["tor"] + 1.3 * q)
            return s
        k = lambda *p: [[round(t - a, 3), v, "s"] for t, v in p]
        fx = {"eyes": k((a, 0.0), (a + 0.3, 1.0), (b, 1.0)) if n == 1 else (k((a, 1.0), (b, 1.0)) if n == 2 else k((a, 1.0), (0.7, 1.0), (b, 0.0))),
              "dark": k((a, 1.0), (-1.0, 1.5), (-0.8, 0.8), (b, 0.8)) if n == 1 else (k((a, 0.8), (b, 0.8)) if n == 2 else k((a, 0.8), (-0.2, 0.3), (0.1, 1.8), (b, 1.0)))}
        out["atk_through_%d" % n] = without(clip(rig, [(round(x[0] - a, 3), x[1], x[2] if len(x) > 2 else "s") for x in keys], fx, tweak=strain, warn=warn, hit=round(-a, 3)), t0, t1)
    return out


META = {}
