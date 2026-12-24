"""Devour the Light (both forms): he takes hold of his own ribs and tears them open; the light of the place runs into him. Twice his whole body jerks backwards and rips the light off
the hero. Then he shuts over it, holds it in silence, shaking, and roars it all back. He does not leave his place. Clock: 0 = the blow lands."""
import math

from syzareth_solve import clip

R = 561.6      # from the hero's place to his own (px)
SPAN = {1: (-1.5, 0.22), 2: (-0.36, 0.3), 3: (-1.05, 1.2)}
IMPACT = {1: 1.5, 2: 2.08, 3: 3.43}
LEGS = {"lf": (-30, 0, 0), "rf": (38, 0, 0)}
GRIP = dict({"pel": (4, 10, 2), "bel": -8, "tor": -14, "head": 24, "jaw": -10, "al": (50, -148, -40), "ar": (50, -148, -40), "wing": -22, "wm": -4, "wt": -18}, **LEGS)
STRAIN = dict(GRIP, pel=(6, 16, 3), tor=-17, head=30, jaw=-20, wing=-28)
OPEN = dict({"pel": (-6, 8, -3), "bel": 8, "tor": 15, "head": -14, "jaw": -36, "al": (94, 28, 30), "ar": (92, 26, 30), "wing": 40, "wm": 10, "wt": 24}, **LEGS)
REACH = dict({"pel": (-18, 14, -6), "bel": -6, "tor": -14, "head": 2, "jaw": -26, "al": (100, -14, 20), "ar": (70, -60, 10), "wing": -10, "wt": -8}, **LEGS)
YANK = dict({"pel": (22, 18, 8), "bel": 10, "tor": 22, "head": -8, "jaw": -37, "al": (28, -96, -20), "ar": (78, -70, -10), "wing": 30, "wm": 8, "wt": 26, "shr": 10}, **LEGS)
REACH2 = dict({"pel": (-24, 22, -8), "bel": -9, "tor": -20, "head": 6, "jaw": -30, "al": (112, -6, 26), "ar": (112, -30, 20), "wing": -22, "wm": -6, "wt": -18}, **LEGS)
YANK2 = dict({"pel": (27, 32, 10), "bel": 14, "tor": 28, "head": -14, "jaw": -38, "al": (60, -110, -20), "ar": (110, -40, 10), "wing": 46, "wm": 12, "wt": 32}, **LEGS)
SWELL = dict({"pel": (12, 40, 4), "bel": -8, "tor": -14, "head": 30, "jaw": -2, "al": (48, -144, -40), "ar": (48, -144, -40), "wing": -40, "wm": -10, "wt": -30}, **LEGS)
SWELL2 = dict(SWELL, pel=(18, 58, 6), bel=-12, tor=-22, head=40, jaw=-1, wing=-52, wt=-40)
ROAR = dict({"pel": (-24, 26, -8), "bel": 7, "tor": 13, "head": -22, "jaw": -39, "al": (116, 32, 34), "ar": (124, 34, 34), "wing": 54, "wm": 16, "wt": 38}, **LEGS)
SPENT = dict({"pel": (-8, 40, -3), "bel": -8, "tor": -16, "head": 14, "jaw": -22, "al": (30, 6, 4), "ar": (30, 6, 4), "wing": 0, "wt": 6}, **LEGS)
KEYS = {1: [(-1.5, {}), (-1.22, GRIP), (-1.02, STRAIN), (-0.96, STRAIN, "l"), (-0.84, OPEN, "i"), (-0.72, dict(OPEN, tor=18, wing=46), "o"), (-0.46, dict(OPEN, tor=13)), (-0.12, REACH), (-0.06, dict(REACH, tor=-16), "l"), (0.0, YANK, "i"), (0.1, dict(YANK, pel=(26, 20, 9), tor=26), "o"), (0.22, dict(YANK, tor=22), "s")],
        2: [(-0.36, dict(YANK, tor=22)), (-0.13, REACH2), (-0.07, dict(REACH2, tor=-23), "l"), (0.0, YANK2, "i"), (0.1, dict(YANK2, pel=(31, 36, 11), tor=32), "o"), (0.3, dict(YANK2, tor=27), "s")],
        3: [(-1.05, dict(YANK2, tor=27)), (-0.78, SWELL, "i"), (-0.56, SWELL2, "o"), (-0.12, dict(SWELL2, pel=(20, 62, 7), tor=-24)), (-0.07, dict(SWELL2, pel=(21, 64, 7), tor=-25), "l"), (0.0, ROAR, "i"), (0.08, dict(ROAR, tor=17, wing=60), "o"), (0.52, dict(ROAR, tor=12, head=-18)), (0.80, SPENT), (1.2, {})]}


def build(rig, warn: list) -> dict:
    out = {}
    for n, keys in KEYS.items():
        a, b = SPAN[n]

        def shake(t: float, s: dict, n=n, a=a) -> dict:
            z = t + a; q = 0.0
            if n == 1 and -1.2 < z < -0.95: q = 1.3 * (z + 1.2) * 4
            if n == 3 and -0.6 < z < -0.06: q = 0.5 + 2.6 * (z + 0.6) / 0.54
            if n == 3 and 0.02 < z < 0.55: q = 2.4 * (1 - (z / 0.6))
            if q: s = dict(s, pel=(s["pel"][0] + 1.5 * q * math.sin(z * 71), s["pel"][1], s["pel"][2]), tor=s["tor"] + 0.7 * q * math.sin(z * 83), head=s.get("head", 0) + 1.0 * q * math.sin(z * 97))
            return s
        k = lambda *p: [[round(t - a, 3), v, "s"] for t, v in p]
        fx = {"eyes": k((a, 0.0), (a + 0.3, 1.0), (b, 1.0)) if n == 1 else (k((a, 1.0), (b, 1.0)) if n == 2 else k((a, 1.0), (0.7, 1.0), (b, 0.0))),
              "dark": k((a, 1.0), (-0.96, 1.2), (-0.7, 0.4), (b, 0.4)) if n == 1 else (k((a, 0.4), (b, 0.4)) if n == 2 else k((a, 0.4), (-0.6, 1.4), (0.05, 0.2), (0.7, 0.3), (b, 1.0)))}
        out["atk_devour_%d" % n] = clip(rig, [(round(x[0] - a, 3), x[1], x[2] if len(x) > 2 else "s") for x in keys], fx, tweak=shake, warn=warn, hit=round(-a, 3))
    return out


META = {}
