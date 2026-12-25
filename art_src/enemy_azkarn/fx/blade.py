"""Where his blade really is: points of the rig over time, in cells of the hero's pixel (4.96 pt) from the hero's feet, and the fire a moving edge leaves. Clock: 0 = the blow lands."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "rig/tools"))
import azkarn_pose as vp  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, Frame  # noqa: E402

PX, SHOW = 4.96, 0.9594      # the game draws a boss 1.16 times its rig's display (0.8271)
HOT = (LIGHT, GOLD, FIRE, RED, WINE)
TAU = math.tau


class Blade:
    def __init__(self, rig_dir: Path, clip: str, path: list):
        d = json.loads((rig_dir / "rig.json").read_text()); self.d, self.path = d, path; self.a = d["anims"][clip]; self.rig = vp.Rig({p["name"]: p for p in d["parts"]}); self.g = d["ground"]; self.c = {}

    def x(self, t: float) -> float:
        P = self.path
        if t <= P[0][0]: return P[0][1]
        for (a, u), (b, v) in zip(P, P[1:]):
            if t <= b: return u + (v - u) * (t - a) / (b - a)
        return P[-1][1]

    def at(self, t: float, point: str) -> tuple:
        k = round(t, 4)
        if k not in self.c: self.c[k] = vp.sample(self.a, min(self.a["duration"], max(0.0, t + self.a["hit"])))
        n, loc = self.d["fx_points"][point]; px, py = self.rig.point(self.c[k], n, loc)
        return (self.x(t) + (px - self.g[0]) * SHOW) / PX, (py - self.g[1]) * SHOW / PX


def quad(f: Frame, a, b, c, d, col) -> None:
    """Filled a-b-c-d, split into two triangles so a twisted one still fills."""
    for t in ((a, b, c), (a, c, d)):
        if abs((t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])) > 0.05: f.poly(list(t), col)


def noise(x, y, seed=0) -> np.ndarray:
    """Smooth noise 0..1."""
    r = np.random.default_rng(seed).random((64, 64)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda i, j: r[j % 64, i % 64]
    return (g(xi, yi) * (1 - u) + g(xi + 1, yi) * u) * (1 - v) + (g(xi, yi + 1) * (1 - u) + g(xi + 1, yi + 1) * u) * v


def ember(f: Frame, x, y, x0, y0, u, big=False) -> None:
    c = HOT[min(4, int(u * 5))]; f.line(x0, y0, x, y, 0.6, 1.5 if big else 1.0, HOT[min(4, int(u * 5) + 1)]); f.disc(x, y, 1.25 if big and u < 0.6 else 0.72, c)


def sweep(f: Frame, b: Blade, o: tuple, t: float, t0: float, t1: float, outer: str, inner: str, keep: float, thin: float = 1.0) -> None:
    """The fire behind an edge that runs from inner to outer: broad and hot at the blade, thin and dark at its end; only what was drawn in the last `keep` s is left."""
    now = min(t, t1); s0 = max(t0, t - keep); n = 22
    if now <= s0: return
    ts = [s0 + (now - s0) * i / n for i in range(n + 1)]; pt = [((x + o[0], y + o[1]), (p + o[0], q + o[1])) for (x, y), (p, q) in ((b.at(s, outer), b.at(s, inner)) for s in ts)]
    for tone, reach in ((4, 1.0), (3, 0.82), (2, 0.6), (1, 0.38), (0, 0.17)):
        for i in range(n):
            a0, a1 = (t - ts[i]) / keep, (t - ts[i + 1]) / keep
            if a0 > reach: continue
            w = [max(0.0, (1 - a / reach)) ** 0.7 * thin * (0.35 + 0.65 * reach) for a in (a0, a1)]
            P = lambda j, k: (pt[j][0][0] + (pt[j][1][0] - pt[j][0][0]) * k, pt[j][0][1] + (pt[j][1][1] - pt[j][0][1]) * k)
            quad(f, P(i, 0), P(i + 1, 0), P(i + 1, w[1]), P(i, w[0]), HOT[tone])


def figure(rig_dir: Path, clip: str, t: float, ring: str = "halo") -> tuple:
    """His own picture in a pose, in cells of the hero's pixel: (RGBA array, the cell where he stands)."""
    from PIL import Image
    d = json.loads((rig_dir / "rig.json").read_text()); P = {p["name"]: p for p in d["parts"]}; R = vp.Rig(P); pose = vp.sample(d["anims"][clip], t); K = PX / SHOW; W, H = 190, 150; gx, gy = 95.0, 136.0; im = Image.new("RGBA", (W, H))
    for k in sorted(P, key=lambda k: P[k]["z"]):
        if k in d["swaps"]["halo"] and k != ring: continue
        i = Image.open(rig_dir / P[k]["texture"]).convert("RGBA"); i = i.crop((0, 0, i.width // d["flicker"]["frames"], i.height)) if k in d["flicker"]["parts"] else i
        a, b, c, e, x, y = R.matrix(pose, k); o = P[k]["origin"]; ox, oy = o[0] - P[k]["pivot"][0], o[1] - P[k]["pivot"][1]
        M = np.array([[a / K, b / K, (a * ox + b * oy + x - d["ground"][0]) / K + gx], [c / K, e / K, (c * ox + e * oy + y - d["ground"][1]) / K + gy], [0, 0, 1]])
        if abs(np.linalg.det(M)) > 1e-6: im.alpha_composite(i.transform((W, H), Image.AFFINE, tuple(np.linalg.inv(M)[:2].flatten()), Image.NEAREST))
    return np.asarray(im), (gx, gy)
