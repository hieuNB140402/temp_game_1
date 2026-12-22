"""Pose helpers for the Skullbeak's clips. A pose is {part: (dx, dy, rot[, sx, sy])}: the joint's offset from its rest position in its
parent's space (rig px, 4 = 1 art px), its rotation in degrees (+ = clockwise, y down) and its scale, exactly what CutoutRig applies (a
scale carries to the children). Missing parts stay at rest. It faces left: leg "l" is the hero-side leg (screen left), "r" the far one;
wing "l" is the one behind the head, "r" the one in front of the body. plant() is a two-bone IK that keeps a foot where it is, flat."""
import math

LEGS = {"l": ("thigh_l", "tarsus_l", "foot_l"), "r": ("thigh_r", "tarsus_r", "foot_r")}
PIXELS: dict = {}   # part -> [(x, y)]: opaque pixel centres from its pivot, in rig px (build_skullbeak.py fills it)


def full(v: tuple) -> tuple:
    return tuple(v) + (1.0, 1.0) if len(v) == 3 else tuple(v)


def add(*poses) -> dict:
    out = {}
    for p in poses:
        for n, v in p.items():
            a, v = full(out.get(n, (0.0, 0.0, 0.0))), full(v)
            out[n] = (a[0] + v[0], a[1] + v[1], a[2] + v[2], a[3] * v[3], a[4] * v[4])
    return out


def mix(a: dict, b: dict, u: float) -> dict:
    out = {}
    for n in set(a) | set(b):
        va, vb = full(a.get(n, (0.0, 0.0, 0.0))), full(b.get(n, (0.0, 0.0, 0.0)))
        out[n] = tuple(x + (y - x) * u for x, y in zip(va, vb))
    return out


class Rig:
    def __init__(self, parts: dict):
        self.parts = parts
        self.pivot = {n: tuple(p["pivot"]) for n, p in parts.items()}
        self.parent = {n: p["parent"] for n, p in parts.items()}

    def matrix(self, pose: dict, n: str) -> tuple:
        """(a, b, c, d, x, y): local (u, v) -> (a u + b v + x, c u + d v + y) in rig space."""
        par = self.parent[n]
        dx, dy, rot, sx, sy = full(pose.get(n, (0.0, 0.0, 0.0)))
        px, py = self.pivot[par] if par else (0.0, 0.0)
        lx, ly = self.pivot[n][0] - px + dx, self.pivot[n][1] - py + dy
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        m = (c * sx, -s * sy, s * sx, c * sy, lx, ly)
        if not par: return m
        a, b, cc, d, x, y = self.matrix(pose, par)
        return (a * m[0] + b * m[2], a * m[1] + b * m[3], cc * m[0] + d * m[2], cc * m[1] + d * m[3], a * lx + b * ly + x, cc * lx + d * ly + y)

    def angle(self, pose: dict, n: str) -> float:
        a = 0.0
        while n:
            a += pose.get(n, (0.0, 0.0, 0.0))[2]
            n = self.parent[n]
        return a

    def point(self, pose: dict, n: str, local: tuple = (0.0, 0.0)) -> tuple:
        a, b, c, d, x, y = self.matrix(pose, n)
        return a * local[0] + b * local[1] + x, c * local[0] + d * local[1] + y

    def lowest(self, pose: dict, n: str) -> float:
        _, _, c, d, _, y = self.matrix(pose, n)
        return max((c * px + d * py + y for px, py in PIXELS.get(n, [(0.0, 0.0)])), default=y)

    def plant(self, pose: dict, side: str, ankle=None, foot_rot: float = 0.0, warn: list = None) -> dict:
        th, sh, ft = LEGS[side]
        hx, hy = self.point(dict(pose, **{th: (0.0, 0.0, 0.0)}), th)
        par_a = self.angle(pose, self.parent[th])
        pt, ps, pf = self.pivot[th], self.pivot[sh], self.pivot[ft]
        ax, ay = ankle if ankle is not None else pf
        l1, l2, d = math.dist(pt, ps), math.dist(ps, pf), math.dist((hx, hy), (ax, ay))
        if d > l1 + l2 + 1.0 and warn is not None: warn.append("%s leg short by %.1f px" % (side, d - l1 - l2))
        d = max(min(d, l1 + l2 - 0.05), abs(l1 - l2) + 0.5)
        r, u = (ps[0] - pt[0], ps[1] - pt[1]), (pf[0] - pt[0], pf[1] - pt[1])
        bend = 1.0 if (u[0] * r[1] - u[1] * r[0]) >= 0 else -1.0
        ta = math.atan2(ay - hy, ax - hx) + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
        kx, ky = hx + l1 * math.cos(ta), hy + l1 * math.sin(ta)
        sa = math.atan2(ay - ky, ax - kx)
        t = wrap(math.degrees(ta - math.atan2(r[1], r[0])) - par_a)
        s = wrap(math.degrees(sa - math.atan2(pf[1] - ps[1], pf[0] - ps[0])) - par_a - t)
        pose[th], pose[sh] = (0.0, 0.0, round(t, 2)), (0.0, 0.0, round(s, 2))
        pose[ft] = (0.0, 0.0, round(wrap(foot_rot - par_a - t - s), 2))
        return pose

    def planted(self, pose: dict, warn: list = None) -> dict:
        pose = {n: v for n, v in pose.items() if n not in sum(LEGS.values(), ())}
        for side in LEGS: self.plant(pose, side, warn=warn)
        return pose


def wrap(a: float) -> float:
    while a > 180: a -= 360
    while a < -180: a += 360
    return a


def tracks(keys: list, parts: list) -> list:
    """keys: [(t, pose, ease)] -> CutoutRig tracks for every part that moves (or scales) in any key."""
    rest = (0.0, 0.0, 0.0, 1.0, 1.0)
    out = []
    for n in parts:
        if not any(any(abs(a - b) > 1e-6 for a, b in zip(full(k[1].get(n, (0, 0, 0))), rest)) for k in keys): continue
        out.append({"part": n, "keys": [[round(t, 3)] + [round(c, 2 if i < 3 else 3) for i, c in enumerate(full(p.get(n, (0.0, 0.0, 0.0))))] + [e]
                                        for t, p, e in keys]})
    return out


def ease(u: float, k: str) -> float:
    return {"l": u, "i": u * u, "o": 1 - (1 - u) ** 2}.get(k, u * u * (3 - 2 * u))


def sample(anim: dict, t: float) -> dict:
    """The pose of a finished clip at time t (keys and waves), as the engine plays it (its "b" and hard cuts aside)."""
    pose = {}
    for tr in anim["tracks"]:
        n = tr["part"]
        v = list(full(pose.get(n, (0.0, 0.0, 0.0))))
        ks = tr.get("keys", [])
        if ks:
            v = list(ks[-1][1:6]) if t >= ks[-1][0] else list(ks[0][1:6])
            for a, b in zip(ks, ks[1:]):
                if a[0] <= t < b[0]:
                    u = ease((t - a[0]) / (b[0] - a[0]), b[6])
                    v = [a[i] + (b[i] - a[i]) * u for i in range(1, 6)]
                    break
        if "wave" in tr:
            w = tr["wave"]
            s = math.sin(math.tau * (t / anim["duration"] * w.get("harm", 1) + w.get("phase", 0)))
            v = [v[0] + w.get("dx", 0) * s, v[1] + w.get("dy", 0) * s, v[2] + w.get("rot", 0) * s, v[3] + w.get("sx", 0) * s, v[4] + w.get("sy", 0) * s]
        pose[n] = tuple(v)
    return pose
