"""Weapon trails painted from the rig itself, at the hero's pixel (CELL rig px a cell = 4.96 pt), 60 fps. Every frame shows where the edge has been in the last moments and how that fire
has since climbed and torn: a hard bright edge in front, red behind it, black rags at the end. Pivot = the rig point "base". Frame 0 is `lead` s before the blow."""
import json
import math
from pathlib import Path

import numpy as np

import fxkit as fk

CELL = 4.96 / 0.745
UMBRA = (9, 6, 12)   # the dark of an eclipse: what his blade leaves is a hole in the light, only its rim burns
EMBER = [(20, 10, 16), (74, 10, 24), (150, 16, 26), (220, 48, 28), (255, 128, 54), (255, 214, 150)]


class F:
    def __init__(self, a): self.a = a


class Rig:
    def __init__(self, path: Path): self.d = json.loads(path.read_text()); self.P = {p["name"]: p for p in self.d["parts"]}

    def pose(self, clip: dict, t: float) -> dict:
        out = {}
        for tr in clip["tracks"]:
            ks = [[*k[:1], *(list(k[1:-1] if isinstance(k[-1], str) else k[1:]) + [0, 0, 0, 1, 1][len(k) - (2 if isinstance(k[-1], str) else 1):])] for k in tr["keys"]]
            j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); a, b = ks[max(0, j - 1)], ks[j]; u = max(0.0, min(1.0, (t - a[0]) / max(1e-6, b[0] - a[0]))); out[tr["part"]] = tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
        return out

    def world(self, pose: dict, n: str) -> np.ndarray:
        dx, dy, rot = pose.get(n, (0.0, 0.0, 0.0)); c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); par = self.P[n]["parent"]; px, py = self.P[par]["pivot"] if par else (0.0, 0.0)
        m = np.array([[c, -s, self.P[n]["pivot"][0] - px + dx], [s, c, self.P[n]["pivot"][1] - py + dy], [0, 0, 1]]); return self.world(pose, par) @ m if par else m

    def at(self, pose: dict, point: str, inner: float = 1.0) -> tuple:
        n, loc = self.d["fx_points"][point]; x, y, _ = self.world(pose, n) @ (loc[0] * inner, loc[1] * inner, 1); g = self.d["ground"]; return (x - g[0]) / CELL, (y - g[1]) / CELL


def umbra(v: np.ndarray, ramp: list = EMBER, hot: float = 0.8, vein: bool = True) -> np.ndarray:
    """A heat field drawn as an eclipse: black inside, a one-cell rim of fire (bright where it is young), a white-hot leading edge, a few red veins in the dark."""
    m = v > 0.0; p = np.pad(m, 1); inner = m & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]; a = np.zeros((*v.shape, 4), np.uint8); a[m] = (*UMBRA, 255); rim = m & ~inner
    if vein: a[inner & (np.abs(v - 0.30) < 0.022)] = (*ramp[1], 255); a[inner & (np.abs(v - 0.52) < 0.03)] = (*ramp[2], 255)
    for c, lo in zip(ramp[1:], (0.0, 0.1, 0.24, 0.46, 0.72)): a[rim & (v > lo)] = (*c, 255)
    a[v > hot - 0.16] = (*ramp[3], 255); a[v > hot - 0.07] = (*ramp[4], 255); a[v > hot + 0.05] = (*ramp[5], 255); return a


def trail(rig: Rig, out: Path, name: str, clip_id: str, edges: list, t0: float, t1: float, lead: float, life: float, size: tuple, pivot: tuple, seed: int, ramp: list = EMBER, climb: float = 9.0, sparks: int = 26, floor: bool = True, belly: bool = False, dark: bool = False, smooth: float = 0.0) -> None:
    clip = rig.d["anims"][clip_id]; N = 160; tm = np.linspace(t0, t1, N + 1); poses = [rig.pose(clip, clip["hit"] + t) for t in tm]; W, H = size; PX, PY = pivot; rng = np.random.default_rng(seed); rag = rng.random(90).repeat(2); fr = []
    lines = [[(rig.at(q, p, o), rig.at(q, p, i)) for q in poses] for p, o, i in edges]
    if smooth:   # a blow of two or three frames has corners in it: the trail follows the arc the eye makes of them
        k = np.arange(-60, 61); g = np.exp(-k * k / (2 * smooth * smooth)); g /= g.sum(); lines = [[tuple(map(tuple, m)) for m in np.apply_along_axis(lambda c: np.convolve(np.concatenate([2 * c[0] - c[60:0:-1], c, 2 * c[-1] - c[-2:-62:-1]]), g, "valid"), 0, np.array(ln, float))] for ln in lines]
    sp = [(int(rng.integers(N // 5, N)), rng.uniform(25, 110), rng.uniform(-.5, .5), rng.uniform(.14, .42)) for _ in range(sparks)]
    for k in range(int((lead + t1 + life) * 60) + 2):
        now = -lead + k / 60; v = np.full((H, W), -1.0)
        for ln in lines:
            for i in range(N):
                age = now - tm[i]
                if not 0 <= age <= life: continue
                w = 1 - age / life; (ax, ay), (mx, my) = ln[i]; (bx, by), (nx, ny) = ln[i + 1]; n = max(2, int(math.hypot(bx - ax, by - ay) * 2.5)); u = np.arange(n) / n
                tx, ty, cx, cy = ax + (bx - ax) * u, ay + (by - ay) * u, mx + (nx - mx) * u, my + (ny - my) * u; L = max(1.0, math.hypot(mx - ax, my - ay)); tp = min(1.0, (i + 4) / (N * 0.62)) ** 0.8; bl = math.sin(math.pi * min(1.0, (i + 8) / (N + 8))) ** 0.7 if belly else 1.0; depth = L * tp * bl * (0.1 + 0.9 * w ** 1.2) * (0.78 + 0.22 * rag[(i // 3) % 180])   # a point where the cut began, widest behind the blade
                for d in np.arange(0, depth, 0.5):
                    s = d / depth; g = rag[int(d) % 180]; up = climb * (age / life) ** 1.3 * (0.35 + 1.1 * rag[(int(d * 1.7) + i // 5) % 180])   # torn strands of fire that climb as they die
                    if d > 1.2 and g > 0.3 + 1.05 * w - 0.62 * s: continue
                    x, y = (PX + tx + (cx - tx) * d / L).astype(int), (PY + ty + (cy - ty) * d / L - up).astype(int); ok = (x >= 0) & (x < W) & (y >= 0) & (y < H); np.maximum.at(v, (y[ok], x[ok]), (w ** 0.9 * (1 - 0.8 * s ** 0.7) + (g - 0.55) * 0.42 * (d > 1.2)) * (0.8 + 0.2 * tp))
        a = np.zeros((H, W, 4), np.uint8)
        if dark: a = umbra(v, ramp)
        else:
            for c, lo in zip(ramp, (0.0, 0.14, 0.3, 0.48, 0.66, 0.83)): a[v > lo] = (*c, 255)
        for i, vel, an, ln in sp:
            age = now - tm[i]
            if not 0 <= age <= ln: continue
            pts = lines[i % len(lines)]; (ax, ay), (bx, by) = pts[i - 2][0], pts[i][0]; g = math.atan2(by - ay, bx - ax) + an; x, y = int(PX + bx + vel * age * math.cos(g) * (1 - age)), int(PY + by + vel * age * math.sin(g) * (1 - age) + 40 * age * age)
            if 0 <= x < W and 0 <= y < H: a[y, x] = (*ramp[max(2, 5 - int(4 * age / ln))], 255)
        if floor: a[int(PY) + 2:] = 0
        fr.append(F(a))
    fk.save(out, name, fr, 60.0, (PX, PY))
