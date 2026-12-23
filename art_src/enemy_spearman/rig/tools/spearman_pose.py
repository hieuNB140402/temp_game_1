"""Pose helpers for the Gargoyle Spearman's clips (a copy of gargoyle_pose.py; his legs are cut at the knee by build_spearman.py: leg_* is the thigh). The
Gargoyle's legs have two bones (the foot is drawn on the shin), so a leg is planted by its ANKLE point on the shin, not a foot joint.

A pose is {part: (dx, dy, rot)}: the joint's offset from its rest position in its parent's space and its rotation in degrees
(+ = clockwise, y down), exactly what CutoutRig applies. Missing parts stay at rest. He faces left: "back" is the hero-side leg
(the kit's leg_right_*, on screen left), "front" the far leg (leg_left_*).
"""
import math

LEGS = {"back": ("leg_right", "leg_right_shin"), "front": ("leg_left", "leg_left_shin")}
ANKLE: dict = {}    # shin -> (x, y) rest rig position of the ankle (build_gargoyle.py fills it)
PIXELS: dict = {}   # part -> [(x, y)]: opaque pixel centres from its pivot, in rig px (for lowest())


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

    def plant(self, pose: dict, side: str, ankle=None, warn: list = None) -> dict:
        """Set thigh and shin of one leg so the shin's ankle point sits at `ankle` (default: where it is at rest). The knee keeps its
        rest bend; the foot turns with the shin (it is part of it), so keep big pelvis moves for steps. Returns the pose."""
        th, sh = LEGS[side]
        hx, hy, par_a = self.world(dict(pose, **{th: (0, 0, 0)}), th)
        par_a = self.world(pose, self.parent[th])[2]
        ax, ay = ankle if ankle is not None else ANKLE[sh]
        rest_ank = ANKLE[sh]
        l1 = math.dist(self.pivot[th], self.pivot[sh])
        l2 = math.dist(self.pivot[sh], rest_ank)
        d = math.dist((hx, hy), (ax, ay))
        if d > l1 + l2 - 0.5:
            if warn is not None and d > l1 + l2 + 6:
                warn.append("%s leg short by %.1f px" % (side, d - l1 - l2))
            d = l1 + l2 - 0.5
        d = max(d, abs(l1 - l2) + 0.5)
        rx, ry = self.pivot[sh][0] - self.pivot[th][0], self.pivot[sh][1] - self.pivot[th][1]
        ux, uy = rest_ank[0] - self.pivot[th][0], rest_ank[1] - self.pivot[th][1]
        bend = 1.0 if (ux * ry - uy * rx) >= 0 else -1.0
        base = math.atan2(ay - hy, ax - hx)
        cos_a = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
        th_ang = base + bend * math.acos(cos_a)
        kx, ky = hx + l1 * math.cos(th_ang), hy + l1 * math.sin(th_ang)
        sh_ang = math.atan2(ay - ky, ax - kx)
        rest_th = math.atan2(ry, rx)
        rest_sh = math.atan2(rest_ank[1] - self.pivot[sh][1], rest_ank[0] - self.pivot[sh][0])
        th_rot = _wrap(math.degrees(th_ang - rest_th) - par_a)
        sh_rot = _wrap(math.degrees(sh_ang - rest_sh) - math.degrees(th_ang - rest_th))
        pose[th] = (0.0, 0.0, round(th_rot, 2))
        pose[sh] = (0.0, 0.0, round(sh_rot, 2))
        return pose


ARM = ("arm_right_upper", "arm_right_forearm")
BUTT = (42.0, 140.0)      # the spear's lower end from the hand, at rest


def shaft(ang: float) -> tuple:
    """Unit vector up the shaft (from the butt to the blade) when the spear is turned by ang from rest."""
    n, a = math.hypot(*BUTT), math.radians(ang)
    x, y = -BUTT[0] / n, -BUTT[1] / n
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def put(rig: "Rig", pose: dict, n: str, x: float, y: float, ang: float) -> dict:
    """Part n at a place and angle in the world, whatever carries it."""
    px, py, pa = rig.world(pose, rig.parent[n])
    c, s = math.cos(math.radians(-pa)), math.sin(math.radians(-pa))
    bx, by = rig.rest_local(n)
    pose[n] = ((x - px) * c - (y - py) * s - bx, (x - px) * s + (y - py) * c - by, ang - pa)
    return pose


def grip(rig: "Rig", pose: dict, g: tuple) -> dict:
    """The spear held in the world: g = (butt x, butt y, angle from rest, how far up the shaft from its usual place the hand holds it or
    None: the hand has let go). The arm is solved to the hand's place."""
    bx, by, ang, slide = g
    ux, uy = shaft(ang)
    n = math.hypot(*BUTT)
    x, y = bx + ux * n, by + uy * n
    if slide is not None:
        up, fo = ARM
        hx, hy = x + ux * slide, y + uy * slide
        sx, sy, _ = rig.world(dict(pose, **{up: (0, 0, 0)}), up)
        pa = rig.world(pose, rig.parent[up])[2]
        S, E, H = rig.pivot[up], rig.pivot[fo], rig.pivot["spear"]
        l1, l2 = math.dist(S, E), math.dist(E, H)
        d = max(abs(l1 - l2) + 0.5, min(l1 + l2 - 0.01, math.dist((sx, sy), (hx, hy))))
        bend = 1.0 if (H[0] - S[0]) * (E[1] - S[1]) - (H[1] - S[1]) * (E[0] - S[0]) >= 0 else -1.0
        a1 = math.atan2(hy - sy, hx - sx) + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
        ex, ey = sx + l1 * math.cos(a1), sy + l1 * math.sin(a1)
        a2 = math.atan2(hy - ey, hx - ex)
        r1, r2 = math.atan2(E[1] - S[1], E[0] - S[0]), math.atan2(H[1] - E[1], H[0] - E[0])
        pose[up] = (0.0, 0.0, _wrap(math.degrees(a1 - r1) - pa))
        pose[fo] = (0.0, 0.0, _wrap(math.degrees((a2 - r2) - (a1 - r1))))
    return put(rig, pose, "spear", x, y, ang)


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
