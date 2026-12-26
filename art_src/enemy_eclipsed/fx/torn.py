"""What the knight's blows leave since the rework of 2026-12-27: torn darkness. A slender rag of night behind the edge, one burning lip in front, split into strands that let go of each other and fall as
ash. Shared by umbral.py; everything on the hero's pixel (a cell = 4.96 pt), 60 fps, flat tones, no translucent copies."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

NIGHT, DUSK = (9, 6, 12), (34, 20, 36)   # the dark itself, and its folds
LIP = [(44, 10, 20), (104, 14, 26), (176, 28, 28), (238, 84, 36), (255, 170, 84), (255, 236, 196)]   # the burning rim, from dying to just struck
ASH = [(18, 14, 20), (46, 38, 48), (84, 74, 84)]


class F:
    def __init__(self, a): self.a = a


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


def edge(rig, clip_id: str, tip: str, root: str, t0: float, t1: float, pivot: tuple, sm: float = 7.0, n: int = 420, stretch: float = 0.0):
    """The way of a rig point between t0 and t1 (s from the blow) and the direction to `root`, in cells."""
    c = rig.d["anims"][clip_id]; T = np.linspace(t0, t1, n); A, B = [], []
    for t in T: q = rig.pose(c, c["hit"] + t); A.append(rig.at(q, tip)); B.append(rig.at(q, root))
    A, B = smooth(np.array(A), sm), smooth(np.array(B), sm); d = B - A; d /= np.maximum(1e-6, np.hypot(*d.T))[:, None]; return A - d * stretch + np.array(pivot), d, T


class Ash:
    """What the rag becomes: flakes of one to three cells that keep some of the blow's way, then sink and sway; one in three still has an ember in it."""
    def __init__(self, rng, born: list, spread=26.0, life=(.35, .8), fall=95.0):
        self.f = [(x, y, vx + rng.normal(0, spread), vy + rng.normal(0, spread), t, rng.uniform(*life), int(rng.integers(1, 4)), rng.random(), rng.uniform(0, 6.28)) for x, y, vx, vy, t in born]; self.fall = fall

    def draw(self, a, now, floor=None):
        for x, y, vx, vy, t, life, size, k, ph in self.f:
            g = now - t; q = g / life
            if not 0 <= q < 1: continue
            e = (1 - math.exp(-5.5 * g)) / 5.5; X = x + vx * e + 2.2 * math.sin(ph + 9 * g) * min(1, 4 * g); Y = y + vy * e + self.fall * g * g * .5
            if floor is not None and Y > floor: Y = floor
            c = LIP[4 if q < .15 else 3 if q < .35 else 2 if q < .6 else 1] if k < .3 else ASH[0 if k < .72 else 1 if k < .92 else 2]; put(a, X, Y, c)
            if size > 1 and q < .75: put(a, X + (1 if math.sin(ph + 13 * g) > 0 else 0), Y + (0 if math.sin(ph + 13 * g) > 0 else 1), ASH[0] if k < .3 else c)
            if size > 2 and q < .4: put(a, X + 1, Y + 1, ASH[0])


def born(rng, P, T, n, speed=90.0, late=(.02, .14), lo=.3):
    out = []
    for _ in range(n):
        i = int(rng.uniform(lo, .98) * (len(P) - 2)); v = P[min(len(P) - 1, i + 6)] - P[max(0, i - 6)]; v = v / max(1e-6, np.hypot(*v)); s = speed * rng.uniform(.2, 1.1); out.append((P[i, 0], P[i, 1], v[0] * s, v[1] * s, T[i] + rng.uniform(*late)))
    return out


def ribbon(p0, p1, bend, n=160):
    """A curved way from p0 to p1, its middle pushed `bend` to the side, and the unit normal along it."""
    u = np.linspace(0, 1, n)[:, None]; p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; nrm = np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d)); m = (p0 + p1) / 2 + nrm * bend * 2; P = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * m + u * u * p1; g = np.gradient(P, axis=0); g /= np.maximum(1e-6, np.hypot(*g.T))[:, None]; return P, np.stack([-g[:, 1], g[:, 0]], -1)
