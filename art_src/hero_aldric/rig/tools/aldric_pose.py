"""Forward kinematics for Aldric's clips (a cut of art_src/enemy_spearman/rig/tools/spearman_pose.py): a pose is {part: (dx, dy, rot)},
the joint's offset from rest in its parent's space and its rotation in degrees; part "" is the rig root (Aldric's root bone), which moves
every joint. PIXELS: part -> opaque pixel centres from its pivot, in rig px (build_aldric.py fills it).
"""
import math

PIXELS: dict = {}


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
            rx, ry, rr = pose.get("", (0.0, 0.0, 0.0))
            return lx + rx, ly + ry, rot + rr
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
