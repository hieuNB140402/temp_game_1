"""Where a point of the rig is, read from rig.json: at(clip, part, (x, y) rig px from its joint, t) -> art px from the ground point."""
import json
import math


class RigPath:
    def __init__(self, path: str): self.r = json.load(open(path)); self.P = {p["name"]: p for p in self.r["parts"]}; self.G = self.r["grid"]; self.T = {c: {x["part"]: x["keys"] for x in a["tracks"]} for c, a in self.r["anims"].items()}

    def _val(self, clip: str, part: str, t: float) -> list:
        ks = self.T[clip].get(part)
        if not ks: return [0, 0, 0]
        a = b = ks[0]
        for k in ks:
            if k[0] <= t + 1e-6: a = b = k
            else: b = k; break
        u = 0.0 if b[0] <= a[0] else (t - a[0]) / (b[0] - a[0]); return [x + (y - x) * u for x, y in zip(a[1:4], b[1:4])]

    def world(self, clip: str, part: str, t: float) -> tuple:
        p = self.P[part]; par = self.P.get(p["parent"]); d = self._val(clip, part, t); px, py, pa = self.world(clip, p["parent"], t) if par else (0.0, 0.0, 0.0); q = par["pivot"] if par else (0, 0)
        lx, ly = p["pivot"][0] - q[0] + d[0], p["pivot"][1] - q[1] + d[1]; c, s = math.cos(math.radians(pa)), math.sin(math.radians(pa)); return px + lx * c - ly * s, py + lx * s + ly * c, pa + d[2]

    def at(self, clip: str, part: str, xy: tuple, t: float) -> tuple:
        x, y, a = self.world(clip, part, t); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); g = self.r["ground"]; return (x + xy[0] * c - xy[1] * s - g[0]) / self.G, (y + xy[0] * s + xy[1] * c - g[1]) / self.G

    def point(self, clip: str, name: str, t: float) -> tuple:
        """between two pictures (60 a second) on the straight line, whatever the joints do there"""
        part, xy = self.r["fx_points"][name]; k = math.floor(t * 60 + 1e-6); u = t * 60 - k; a, b = (self.at(clip, part, tuple(xy), q / 60) for q in (k, k + 1)); return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
