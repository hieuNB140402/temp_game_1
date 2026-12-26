"""The Closing Night (black form): his wings grow into walls. The near one comes down over the hero and is torn up again through him; the other stays on its own side until the third blow, when it grows as well and both close and there is
no light left. In the black two eyes open, nearer each time, and the skull bites. His own wings are scaled away while the great ones (fx/closing.py) are out. Clock: 0 = the blow lands."""
from syzareth_solve import clip

SPAN = {1: (-1.45, 0.22), 2: (-0.38, 0.26), 3: (-0.54, 1.40), 4: (-1.28, 1.55)}      # 3 is held longer than it is needed: the next clip cuts it, and he never shows between the two
IMPACT = {1: 1.45, 2: 2.05, 3: 2.85, 4: 4.75}
GROW, GONE, BACK = -0.84, 0.34, 0.74      # on the clocks of 1, 3 and 4: his wings leave him, the dark has him, he is there again
LEGS = {"lf": (-34, 0, 0), "rf": (42, 0, 0)}
GATHER = dict({"pel": (6, 34, 3), "bel": -10, "tor": -20, "head": 26, "jaw": -4, "al": (30, -40, -20), "ar": (34, -36, -20), "wing": -34, "wm": -10, "wt": -30}, **LEGS)
RISE = dict({"pel": (16, 2, 6), "bel": 9, "tor": 17, "head": -4, "jaw": -26, "al": (146, 30, 26), "ar": (72, 20, 20), "wing": 52, "wm": 14, "wt": 30, "shl": -8}, **LEGS)
FALL = dict({"pel": (-28, 34, -10), "bel": -14, "tor": -28, "head": 10, "jaw": -36, "al": (58, -8, 4), "ar": (30, -40, -20), "wing": -14, "shl": -16}, **LEGS)
COIL = dict({"pel": (-30, 28, -10), "bel": -10, "tor": -32, "head": 16, "jaw": -16, "al": (20, -60, -30), "ar": (120, 30, 24), "wing": 0}, **LEGS)
SWEEP = dict({"pel": (22, 34, 8), "bel": -6, "tor": 8, "head": -6, "jaw": -36, "al": (96, 24, 20), "ar": (52, -100, -30), "wing": 30, "wt": 14, "shr": 12}, **LEGS)
WIDE = dict({"pel": (4, 0, 0), "bel": 9, "tor": 16, "head": -16, "jaw": -30, "al": (124, 24, 26), "ar": (124, 24, 26), "wing": 0}, **LEGS)
CLAP = dict({"pel": (-14, 40, -4), "bel": -14, "tor": -27, "head": 22, "jaw": -34, "al": (70, -112, -30), "ar": (70, -112, -30), "wing": 0}, **LEGS)
KNEEL = dict({"pel": (0, 60, 0), "bel": -12, "tor": -24, "head": 26, "jaw": -12, "al": (24, -10, -10), "ar": (24, -10, -10), "wing": -30, "wt": -30}, **LEGS)
KEYS = {1: [(-1.45, {}), (-1.02, GATHER), (-0.90, dict(GATHER, pel=(6, 38, 3)), "l"), (-0.40, RISE), (-0.13, dict(RISE, tor=20, pel=(20, 0, 7)), "l"), (0.0, FALL, "i"), (0.09, dict(FALL, pel=(-32, 40, -11), tor=-32), "o"), (0.22, dict(FALL, tor=-30), "l")],
        2: [(-0.38, dict(FALL, tor=-30)), (-0.16, COIL), (-0.10, dict(COIL, tor=-34), "l"), (0.0, SWEEP, "i"), (0.09, dict(SWEEP, pel=(27, 38, 9), tor=12), "o"), (0.26, dict(SWEEP, tor=9), "s")],
        3: [(-0.54, dict(SWEEP, tor=9)), (-0.24, WIDE), (-0.12, dict(WIDE, tor=20, head=-20), "l"), (0.0, CLAP, "i"), (0.08, dict(CLAP, pel=(-16, 46, -5), tor=-30), "o"), (1.40, CLAP, "l")],
        4: [(-1.28, CLAP), (0.50, KNEEL, "l"), (0.84, KNEEL, "l"), (1.55, {})]}


def without(c: dict, a: float, b: float, parts: tuple) -> dict:
    d = c["duration"]; keys = [[0.0, 0.0 if a <= 0 else 1.0]] + ([[a - 0.002, 1.0], [a, 0.0]] if a > 0 else []) + ([[b, 0.0], [b + 0.01, 1.0]] if b < d else []) + [[d, 1.0 if b < d else 0.0]]
    for p in parts:
        own = next((t for t in c["tracks"] if t["part"] == p), None); rest = [[k[0], *k[1:4]] for k in own["keys"]] if own and b < d else []
        if own: c["tracks"].remove(own)
        def at(t):
            if not rest: return (0.0, 0.0, 0.0)
            i = max(0, min(len(rest) - 2, sum(k[0] <= t for k in rest) - 1)); p0, p1 = rest[i], rest[i + 1]; u = max(0.0, min(1.0, (t - p0[0]) / max(1e-6, p1[0] - p0[0]))); return tuple(p0[j] + (p1[j] - p0[j]) * u for j in (1, 2, 3))
        ks = keys if b >= d else keys[:-1] + [[round(b + 0.01 + (d - b - 0.01) * i / 8, 3), 1.0] for i in range(1, 9)]
        c["tracks"].append({"part": p, "keys": [[round(t, 3), *[round(v, 2) for v in at(t)], s, s, "l"] for t, s in ks]})
    return c


def build(rig, warn: list) -> dict:
    out = {}; W = ("wing_l_arm", "wing_r_arm")      # the right one is still his own through two blows
    for n, keys in KEYS.items():
        a, b = SPAN[n]; k = lambda *p: [[round(t - a, 3), v, "l"] for t, v in p]; hid = [(a, 0.0), (b, 0.0)]
        fx = {"eyes": k((a, 0.0), (a + 0.3, 1.0), (b, 1.0)) if n == 1 else (k((a, 1.0), (0.9, 1.0), (b, 0.0)) if n == 4 else k((a, 1.0), (b, 1.0)))}
        if n == 3: hid = [(a, 0.0), (GONE, 0.0), (GONE + 0.001, 1.0), (b, 1.0)]
        if n == 4: hid = [(a, 1.0), (BACK - 0.101, 1.0), (BACK - 0.10, 0.0)      # the light opens and he stands there: he never grows out of the dark
                       , (b, 0.0)]
        fx["depth"] = k(*hid); fx["dark"] = k((a, 1.0), (-0.9, 1.5), (b, 1.0)) if n == 1 else (k((a, 0.0), (BACK, 0.0), (b, 1.0)) if n == 4 else (k((a, 1.0), (b, 1.0)) if n < 3 else k((a, 1.0), (0.05, 1.0), (0.22, 0.0), (b, 0.0))))
        fx["aloft"] = k((a, 0.0), (b, 0.0)) if n < 3 else (k((a, 0.0), (0.0, 0.0), (0.3, 1.0), (b, 1.0)) if n == 3 else k((a, 1.0), (BACK, 1.0), (b, 0.0)))
        c = clip(rig, [(round(x[0] - a, 3), x[1], x[2] if len(x) > 2 else "s") for x in keys], fx, warn=warn, hit=round(-a, 3))
        out["atk_closing_%d" % n] = without(c, (GROW - a) if n == 1 else 0.0, (BACK - 0.10 - a) if n == 4 else 9.0, W[:1] if n < 3 else W)
    return out


META = {}
