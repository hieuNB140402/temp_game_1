"""How Bloodmail comes into a fight (rig clip "enter", UnitEntrance): blood runs in along the joints of the floor and stands up as a man (fx/enter.py, drawn behind the rig); the armour comes after it over the
stones, piece by piece, and shuts on it from the feet up; the glaive comes last, into the open hand; the cracks burn, knock twice and die down. The pieces are the rig's own parts, carried by assemble()."""
import math

import bm_pose as bp
from bm_pose import G, clip

OUT = 392.0                       # rig px to the right of his place: past the edge of the screen, still inside the rig's own picture
# piece: the parts that travel as one (the first carries the others), when it shuts, how long it is on its way, how it lies on the floor (degrees), turns on its way
PIECES = [(("shin_far", "foot_far"), 0.37, 0.24, 84, 0), (("shin_near", "foot_near"), 0.43, 0.24, 84, 0), (("thigh_far",), 0.48, 0.24, 76, 0), (("thigh_near",), 0.53, 0.24, 76, 0),
          (("hips",), 0.59, 0.25, 30, 0), (("tab",), 0.61, 0.25, 70, 0), (("torso",), 0.66, 0.27, 78, 0), (("far_upper", "far_fore", "far_hand"), 0.72, 0.25, 70, 0), (("near_upper", "near_fore", "near_hand"), 0.75, 0.25, 70, 0),
          (("pad_far",), 0.77, 0.22, 60, 0), (("pad_near",), 0.80, 0.22, 60, 0), (("head",), 0.86, 0.28, -96, -1)]
CATCH, SECS = 0.98, 1.3
SHUTS = {p[0][0]: p[1] for p in PIECES}


def assemble(r):
    floor = r.at(0, 61.6)[1]

    def post(t: float, pose: dict) -> dict:
        for n in r.names: pose.setdefault(n, (0.0, 0.0, 0.0))
        home = {n: r.world(pose, n) for n in r.names}
        for parts, shut, way, lie, spin in PIECES:
            n = parts[0]; hx, hy, ha = home[n]; u = (t - shut + way) / way
            if u >= 1: x, y, a = home[n]
            elif u <= 0: x, y, a = hx + 3000, hy, ha
            else:
                run = u ** 1.5; up = max(0.0, (u - 0.62) / 0.38) ** 1.6; a = ha + (lie + 360 * spin) * (1 - run if spin else 1 - up); c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                low = max(px * s + py * c for q in parts for px, py in _points(r, n, q)); x = hx + OUT * (1 - run); y = (floor - low) * (1 - up) + hy * up
            pose[n] = bp.local(r, pose, n, x, y, a)
        n = "glaive"; hx, hy, ha = home[n]; u = (t - CATCH + 0.24) / 0.24
        if u < 1:
            if u <= 0: x, y, a = hx + 3000, hy, ha
            else: x, y, a = hx + 360 * (1 - u), hy - 150 * (1 - u) - 90 * 4 * u * (1 - u) * 0.5, ha + 300 * (1 - u)
            pose[n] = bp.local(r, pose, n, x, y, a)
        return pose
    return post


def _points(r, root: str, n: str) -> list:
    """Outline points of part n, counted from the joint of `root` as they are drawn (the parts of a piece keep their places)."""
    if n == root: return r.points.get(n, [(0.0, 0.0)])
    dx, dy = r.pivot[n][0] - r.pivot[root][0], r.pivot[n][1] - r.pivot[root][1]; return [(x + dx, y + dy) for x, y in r.points.get(n, [(0.0, 0.0)])]


def enter(r, S: dict, first: dict) -> dict:
    wait = {"hip": (0, 1.2, 0), "tor": -3, "head": -5, "gl": (1.5, -7.0, 14), "fu": 6, "ff": -8, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0), "stiff": 1, "hot": 1}
    def jolt(k, **b): o = dict(wait); o.update(b); o["hip"] = (0, 1.2 + k, 0); return o
    keys = [(0.0, wait, "l"), (0.59, wait, "l"), (0.61, jolt(1.0), "o"), (0.66, wait, "s"), (0.685, jolt(1.6, tor=-6), "o"), (0.75, wait, "s"), (0.80, jolt(0.8, tor=-4), "o"), (0.86, jolt(0.2, tor=-3, head=-2), "s"), (0.885, jolt(1.6, tor=-7, head=-14), "o"),
            (0.94, jolt(-0.4, tor=2, head=2, gl=(0.0, -9.5, 22), fu=16, hot=1), "s"), (CATCH, jolt(-0.2, tor=3, head=3, gl=(0.5, -9.0, 20), fu=18, hot=2), "s"),
            (1.02, {"hip": (1.6, 1.8, 3), "tor": 7, "head": 8, "gl": (3.4, -4.0, 9), "fu": -14, "ff": -16, "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0), "hot": 2, "pn": 8, "pf": -6}, "o"),
            (1.09, {"hip": (0.4, 2.2, -2), "tor": -5, "head": -6, "gl": (-2.4, -0.6, -7), "fu": 8, "ff": -10, "lf": (-1.4, 0, 0), "rf": (1.4, 0, 0), "hot": 1, "pn": -4, "pf": 3}, "s"),
            (1.13, {"hip": (0.2, 1.6, -1), "tor": -3, "head": -3, "gl": (-2.4, -1.2, -5), "fu": 6, "ff": -8, "lf": (-0.8, 0, 0), "rf": (0.8, 0, 0), "hot": 2}, "l"), (1.19, {**first, "hip": (0, 1.0, 0), "hot": 1}, "s"), (1.24, {**first, "hot": 0}, "s"), (SECS, first, "s")]
    return clip(r, keys, SECS, False, {}, post=assemble(r))


META = {"path": [[0.0, 0, 0]], "shakes": [[0.43, 2, 0.06], [0.66, 3, 0.07], [0.86, 4, 0.08], [CATCH, 8, 0.16]]}
