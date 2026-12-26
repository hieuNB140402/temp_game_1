"""The wake of the altar knife since Task 20.183: a thin torn rag of the dark behind the edge, one line of raw red in front (Rag is Bloodmail's, fx/rag.py there, in his colours)."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

NIGHT, DUSK = (13, 10, 15), (40, 33, 44)
LIP = [(46, 8, 20), (92, 11, 28), (160, 18, 36), (228, 44, 54), (255, 132, 116), (255, 230, 220)]


def put(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def field(seed: int, n: int = 256, s: tuple = (1.6, 1.6)) -> np.ndarray:
    """Even noise in 0..1 that tiles; s = how long its grains are (rows, columns)."""
    g = gaussian_filter(np.random.default_rng(seed).random((n, n)), s, mode="wrap"); r = g.ravel().argsort().argsort(); return (r / r.size).reshape(n, n)


def look(f, r, c): return map_coordinates(f, [np.mod(r, f.shape[0]), np.mod(c, f.shape[1])], order=1, mode="wrap")


def smooth(p: np.ndarray, s: float) -> np.ndarray:
    """A blow of two or three frames has corners in it: the line follows the arc the eye makes of them."""
    if s <= 0: return p
    e = 60; q = np.concatenate([2 * p[:1] - p[e:0:-1], p, 2 * p[-1:] - p[-2:-e - 2:-1]]); return gaussian_filter(q, (s, 0))[e:-e]


class Rag:
    """One edge's rag. P: its way (n, 2), Q: where its inside lies (n, 2, unit), T: when the edge was there (s)."""
    def __init__(self, P, Q, T, width, life, seed, grid, thin=0.5, climb=(0.0, -6.0), hot=1.0, peak=0.72):
        self.P, self.T, self.w, self.life, self.thin, self.climb, self.hot = P, T, width, life, thin, climb, hot; H, W = grid
        yy, xx = np.mgrid[0:H, 0:W]; self.shape = (H, W); self.xy = np.stack([xx + .5, yy + .5], -1).reshape(-1, 2).astype(float); self.Q = Q
        L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); self.L = L; u = L / max(1e-6, L[-1])
        self.prof = np.clip(np.minimum((u / peak) ** 0.9, ((1.02 - u) / (1.02 - peak)) ** 0.55), 0, 1); self.long, self.fine, self.slow = field(seed, 256, (1.1, 9)), field(seed + 1, 256, (.9, 2.2)), field(seed + 2, 256, (7, 7)); self.tree = cKDTree(P)

    def draw(self, a, now):
        live = (self.T <= now) & (now - self.T <= self.life)
        if not live.any(): return
        H, W = self.shape
        # the rag drifts as a whole while it dies: look the cell up where it came from
        g = max(0.0, now - self.T[live][-1]); cx, cy = self.climb[0] * g, self.climb[1] * g; wob = 1.6 * np.minimum(1, g / .1) * (look(self.slow, self.xy[:, 1] * 2.2, self.xy[:, 0] * 2.2) - .5); q = self.xy - (cx, cy) + np.stack([wob * 2, wob * 2.4], -1)
        dist, i = self.tree.query(q, distance_upper_bound=self.w * 1.5 + 4); ok = np.isfinite(dist); i = np.where(ok, i, 0); d = ((q - self.P[i]) * self.Q[i]).sum(1); side = np.abs((q - self.P[i]) @ np.array([0, 0]) + 0)
        age = now - self.T[i]; ok &= (age >= 0) & (age <= self.life) & (dist < np.abs(d) + 1.3); w = 1 - np.clip(age / self.life, 0, 1); s = self.L[i]
        lo, fi = look(self.long, d * 1.5 + 40, s * 1.0), look(self.fine, d * 1.3, s * 1.1)
        depth = np.maximum(1.0, self.w * self.prof[i] * (0.35 + 0.65 * w ** 0.8) * (0.62 + 0.62 * lo)); z = d / depth
        # behind the lip it comes apart into strands, more the older and the deeper
        body = ok & (d > -0.55) & (z < 1) & ((d < 1.2 + 1.2 * w) | (0.62 * lo + 0.38 * fi > self.thin * (0.25 + 0.75 * z) + 1.25 * (1 - w) ** 1.3 - 0.12)); body &= (w > 0.02) & ((w > .45) | (fi > .9 - 2 * w))
        m = body.reshape(H, W); w2, d2, z2 = w.reshape(H, W), d.reshape(H, W), z.reshape(H, W); lo2 = lo.reshape(H, W); p = np.pad(m, 1); full = m & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
        a[m] = (*NIGHT, 255); a[full & (lo2 > .78) & (z2 > .2)] = (*DUSK, 255)
        rim = m & ~full; a[rim & (z2 > .25) & (w2 > .45) & (lo2 > .5)] = (*LIP[0], 255); a[rim & (z2 > .25) & (w2 > .72) & (lo2 > .55)] = (*LIP[1], 255)
        front = m & (d2 < 0.75); e = w2 ** 1.5 * self.hot * np.where(self.prof[i].reshape(H, W) > .25, 1, .7)
        for c, l in zip(LIP, (0, .12, .28, .46, .66, .86)): a[front & (e > l)] = (*c, 255)
        a[m & (d2 >= .75) & (d2 < 1.9) & (e > .8) & (lo2 > .35)] = (*LIP[3], 255)
