"""Pose helpers for Vaelor's clips (a copy of veyrath_pose.py: the leg bones have the same names): forward kinematics on the rig's joints and two-bone leg IK, so a pose can move the pelvis
while the feet stay planted (or put a foot somewhere on purpose).

A pose is {part: (dx, dy, rot)}: the joint's offset from its rest position in its parent's space and its rotation in degrees
(+ = clockwise, y down), exactly what CutoutRig applies. Missing parts stay at rest.
"""
import math

LEGS = {"back": ("leg_back_thigh", "leg_back_shin", "leg_back_foot"),
        "front": ("leg_front_thigh", "leg_front_shin", "leg_front_foot")}


PIXELS: dict = {}   # part -> [(x, y)]: opaque pixel centres from its pivot, in rig px (build_veyrath.py fills it, for lowest())


class Rig:
    def __init__(self, parts: dict):
        self.parts = parts
        self.pivot = {n: tuple(p["pivot"]) for n, p in parts.items()}
        self.parent = {n: p["parent"] for n, p in parts.items()}

    def rest_local(self, n: str) -> tuple:
        par = self.parent[n]
        px, py = self.pivot[par] if par else (0.0, 0.0)
        return self.pivot[n][0] - px, self.pivot[n][1] - py

    def world(self, pose: dict, n: str) -> tuple:
        """(x, y, angle_deg) of joint n in rig space."""
        par = self.parent[n]
        dx, dy, rot = pose.get(n, (0.0, 0.0, 0.0))
        lx, ly = self.rest_local(n)
        lx, ly = lx + dx, ly + dy
        if not par:
            return lx, ly, rot
        x, y, a = self.world(pose, par)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return x + lx * c - ly * s, y + lx * s + ly * c, a + rot

    def point(self, pose: dict, n: str, local: tuple) -> tuple:
        """A point given in joint n's rest space (rig px from its pivot), where it is in this pose."""
        x, y, a = self.world(pose, n)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return x + local[0] * c - local[1] * s, y + local[0] * s + local[1] * c

    def lowest(self, pose: dict, n: str) -> float:
        """The lowest rig y any opaque pixel of part n reaches in this pose (needs PIXELS)."""
        x, y, a = self.world(pose, n)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return max((y + px * s + py * c for px, py in PIXELS.get(n, [(0.0, 0.0)])), default=y)

    def plant(self, pose: dict, side: str, ankle=None, foot_rot: float = 0.0, warn: list = None) -> dict:
        """Set thigh, shin and foot of one leg so the ankle (the foot's pivot) sits at `ankle` (default: where it is at rest) and the
        foot's world angle is foot_rot. The knee keeps the bend direction it has at rest. Returns the pose (changed in place)."""
        th, sh, ft = LEGS[side]
        hip_x, hip_y, par_a = self.world(pose, self.parent[th])[0:3]
        hx, hy, _ = self.world(dict(pose, **{th: (0, 0, 0)}), th)   # the hip joint itself (only the parents move it)
        ax, ay = ankle if ankle is not None else self.pivot[ft]
        l1 = math.dist(self.pivot[th], self.pivot[sh])
        l2 = math.dist(self.pivot[sh], self.pivot[ft])
        d = math.dist((hx, hy), (ax, ay))
        if d > l1 + l2 - 0.5:
            if warn is not None and d > l1 + l2 + 6:
                warn.append("%s leg short by %.1f px" % (side, d - l1 - l2))
            d = l1 + l2 - 0.5
        if d < abs(l1 - l2) + 0.5:
            d = abs(l1 - l2) + 0.5
        # the knee: rest bend sign = which side of hip->ankle the knee sits on
        rx, ry = self.pivot[sh][0] - self.pivot[th][0], self.pivot[sh][1] - self.pivot[th][1]
        ux, uy = self.pivot[ft][0] - self.pivot[th][0], self.pivot[ft][1] - self.pivot[th][1]
        bend = 1.0 if (ux * ry - uy * rx) >= 0 else -1.0
        base = math.atan2(ay - hy, ax - hx)
        cos_a = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
        th_ang = base + bend * math.acos(cos_a)
        kx, ky = hx + l1 * math.cos(th_ang), hy + l1 * math.sin(th_ang)
        sh_ang = math.atan2(ay - ky, ax - kx)
        rest_th = math.atan2(ry, rx)
        rest_sh = math.atan2(self.pivot[ft][1] - self.pivot[sh][1], self.pivot[ft][0] - self.pivot[sh][0])
        th_rot = math.degrees(th_ang - rest_th) - par_a
        sh_rot = math.degrees(sh_ang - rest_sh) - math.degrees(th_ang - rest_th)
        th_rot, sh_rot = _wrap(th_rot), _wrap(sh_rot)
        pose[th] = (0.0, 0.0, round(th_rot, 2))
        pose[sh] = (0.0, 0.0, round(sh_rot, 2))
        pose[ft] = (0.0, 0.0, round(_wrap(foot_rot - (par_a + th_rot + sh_rot)), 2))
        return pose


def _wrap(a: float) -> float:
    while a > 180: a -= 360
    while a < -180: a += 360
    return a


def tracks(keys: list, parts: list) -> list:
    """keys: [(t, pose, ease)] -> CutoutRig tracks for every part that moves in any key."""
    moving = [n for n in parts if any(any(abs(v) > 1e-6 for v in k[1].get(n, (0, 0, 0))) for k in keys)]
    out = []
    for n in moving:
        ks = []
        for t, pose, ease in keys:
            dx, dy, rot = pose.get(n, (0.0, 0.0, 0.0))
            ks.append([round(t, 3), round(dx, 2), round(dy, 2), round(rot, 2), 1, 1, ease])
        out.append({"part": n, "keys": ks})
    return out
