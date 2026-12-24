"""Hunting Shadow (black form): he does not move. His shadow leaves him, crawls to the hero and stands up there; only his hand closes when it strikes. Then he sinks into the stones
where he is and bursts out of the puddle it left, over the hero, and comes down with both claws and all his weight. Clock: 0 = the blow lands. "sink" = how deep he is in the floor."""
from syzareth_solve import clip

R2 = 246                      # px from the hero where he comes up
PATH2 = [[-1.4, 561.6], [-0.52, 561.6], [-0.5, R2], [0.6, R2]]
WATCH = {"pel": (2, 6, 0), "bel": -3, "tor": -7, "head": -14, "jaw": -4, "al": (8, 6, 4), "ar": (8, 6, 4), "wing": -8, "wm": -2, "wt": -6, "tail": (2, 4, 6, -4), "lf": (-6, 0, 0), "rf": (8, 0, 0)}
LEAD = dict(WATCH, al=(70, 34, 22), tor=-9, head=-18, jaw=-14, wing=6)       # the hand that holds the thread
SNAP = dict(WATCH, al=(38, -16, -20), pel=(-6, 14, -1), tor=-15, head=-22, jaw=-28, wing=22, wt=8, tail=(6, 12, 16, -10))
SWELL = {"pel": (4, -4, 0), "bel": 5, "tor": 10, "head": 12, "jaw": -26, "al": (60, 26, 18), "ar": (56, 24, 16), "wing": 40, "wm": 10, "wt": 20, "tail": (-6, -10, -14, 10), "lf": (-6, 0, 0), "rf": (8, 0, 0)}
DROP = {"pel": (0, 96, -3), "bel": -14, "tor": -22, "head": -20, "jaw": -10, "al": (120, 40, 20), "ar": (116, 40, 20), "wing": 60, "wm": 20, "wt": 34, "tail": (-20, -30, -34, 10), "lf": (-26, 0, 0), "rf": (36, 0, 6)}
SURGE = {"pel": (0, -10, 2), "bel": 4, "tor": 6, "head": 10, "jaw": -30, "al": (164, 16, 10), "ar": (160, 16, 10), "wing": -44, "wm": -20, "wt": -34, "tail": (20, 26, 30, -10), "lf": (6, -10, -24), "rf": (0, -6, -28), "ty": 26}
TOWER = {"pel": (16, -6, 5), "bel": 8, "tor": 15, "head": -8, "jaw": -34, "al": (168, 36, 36), "ar": (162, 38, 34), "wing": 40, "wm": 12, "wt": 24, "tail": (-14, -22, -28, 18), "lf": (-14, -34, 14), "rf": (22, -20, -12), "ty": 34}
SLAM = {"pel": (-54, 76, -8), "bel": -14, "tor": -30, "head": 0, "jaw": -34, "al": (52, -2, -14), "ar": (-112, 4, 10), "shr": -62, "wing": 44, "wm": 8, "wt": 14, "tail": (14, 20, 26, -18), "lf": (-66, 0, 0), "rf": (62, 0, 6)}
SUNK = dict(SLAM, pel=(-60, 92, -10), tor=-35, bel=-17, al=(36, -10, -20), ar=(-80, 0, 6), shr=-56, wing=20, wt=-16, head=6)
HEAVE = {"pel": (-20, 40, -3), "bel": -7, "tor": -15, "head": -10, "jaw": -18, "al": (30, 6, 0), "ar": (-16, 2, 0), "shr": -14, "wing": -6, "wm": -2, "wt": -10, "tail": (4, 8, 10, -8), "lf": (-34, 0, 0), "rf": (34, 0, 4)}


def tr(t0: float, **p) -> dict: return {k: [[round(t - t0, 3), v, "s"] for t, v in ks] for k, ks in p.items()}


def build(rig, warn: list) -> dict:
    a = -1.75; still = [(-1.75, {}), (-1.5, WATCH)]
    for t, h in ((-1.41, -8), (-1.13, -20), (-0.85, -10)):      # each time it drags itself on, his head tips: he feels the way with it
        still += [(t, dict(WATCH, head=-14), "l"), (t + 0.07, dict(WATCH, head=h, jaw=-9), "o"), (t + 0.2, dict(WATCH, head=h, jaw=-6), "l")]
    k1 = still + [(-0.58, WATCH), (-0.26, LEAD), (-0.09, dict(LEAD, al=(76, 38, 28)), "l"), (-0.01, SNAP, "i"), (0.08, dict(SNAP, pel=(-7, 17, -1), tor=-17), "o"), (0.3, dict(SNAP, tor=-15), "l")]
    f1 = tr(a, dark=[(a, 1.0), (-1.5, 1.6), (-1.42, 0.0), (0.3, 0.0)], aloft=[(a, 0.0), (-1.5, 0.0), (-1.40, 1.0), (0.3, 1.0)], eyes=[(a, 0.0), (-1.5, 1.0), (0.3, 1.0)])
    b = -0.9
    k2 = [(b, dict(SNAP, tor=-15)), (-0.76, SWELL), (-0.70, dict(SWELL, head=15), "l"), (-0.58, DROP, "i"), (-0.44, DROP, "l"), (-0.435, SURGE, "l"), (-0.27, dict(SURGE, ty=58, wing=-10, wt=6), "o"), (-0.17, dict(TOWER, ty=54), "s"), (-0.085, dict(TOWER, tor=17, al=(172, 38, 40), ty=50), "l"),
          (0.0, dict(SLAM, ar=(238, 6, 12)), "i"), (0.012, dict(SLAM, ar=(248, 4, 10)), "l"), (0.013, SLAM, "l"), (0.07, SUNK, "o"), (0.34, dict(SUNK, head=2), "l"), (0.62, HEAVE), (0.98, {})]
    f2 = tr(b, aloft=[(b, 1.0), (-0.84, 1.0), (-0.74, 0.0), (-0.5, 0.0), (-0.49, 1.0), (0.3, 1.0), (0.5, 0.0), (0.98, 0.0)], dark=[(b, 0.2), (-0.72, 1.7), (-0.54, 0.0), (0.0, 0.3), (0.98, 1.0)], eyes=[(b, 1.0), (0.5, 1.0), (0.98, 0.0)])
    f2["sink"] = [[round(t - b, 3), v, e] for t, v, e in ((b, 0.0, "l"), (-0.68, 0.0, "l"), (-0.53, 620.0, "i"), (-0.43, 620.0, "l"), (-0.25, 0.0, "o"), (0.98, 0.0, "l"))]
    z = lambda k: [(round(x[0] - k[0][0], 3), x[1], x[2] if len(x) > 2 else "s") for x in k]
    return {"atk_hunt_1": clip(rig, z(k1), f1, warn=warn, hit=-a), "atk_hunt_2": clip(rig, z(k2), f2, warn=warn, hit=-b)}


META = {}
