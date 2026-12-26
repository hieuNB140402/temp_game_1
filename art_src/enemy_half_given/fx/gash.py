"""A cut that will not heal (Task 20.183). The air, the floor or the hero is opened like flesh: raw lips that curl back, a wall one can look down along, the dark behind it, and sinews from lip to lip that stretch, thin out
and snap one after the other. It tries to close, and is torn open again. Cells of the hero's pixel, x right, y down; `Gash.draw(a, ink, t)` paints it into a frame of murk/gore's film."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

import gore as go

PITS = [(9, 7, 11), (20, 9, 16)]
RAW = [(58, 10, 23), (104, 14, 31), (170, 24, 42), (236, 60, 62), (255, 226, 214)]
SKIN = [(20, 17, 24), (42, 37, 47), (72, 66, 78), (112, 106, 118)]
PAVING = go.STONE


def grain(seed: int, s) -> np.ndarray:
    g = gaussian_filter(np.random.default_rng(seed).random((256, 256)), s, mode="wrap"); return g.ravel().argsort().argsort().reshape(256, 256) / 65535.0


LONG, FINE = grain(21, (0.7, 5.0)), grain(22, 1.0)


def bend(p, n=90) -> np.ndarray:
    """A smooth line through three or more points (a Catmull-Rom spline), n + 1 places."""
    p = [np.array(q, float) for q in p]; p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]; out = []; m = len(p) - 3
    for k in range(n + 1):
        v = k / n * m; i = min(m - 1, int(v)); u = v - i; a, b, c, d = p[i:i + 4]; out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


def ease(x) -> float: x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


class Gash:
    """pts: its way. wide: half its width at the widest. sinews: how many. tears: how it opens over time, [(t, share)]. grow: (t0, t1), when it runs from its first point to its last. skin: tones of its lips."""
    def __init__(self, seed, pts, wide, tears, grow=(0.0, 0.0), sinews=5, skin=SKIN, lip=2.6, snap=(0.10, 0.28), flat=1.0, peak=0.5, belly=0.62):
        r = np.random.default_rng(seed); self.P = bend(pts); g = np.gradient(self.P, axis=0); g /= np.hypot(*g.T)[:, None]; self.N = np.stack([-g[:, 1], g[:, 0]], 1); self.N[:, 1] *= flat; self.wide, self.tears, self.grow, self.skin, self.lip, self.seed, self.flat = wide, tears, grow, skin, lip, seed, flat
        n = len(self.P); u = np.linspace(0, 1, n); v = np.where(u < peak, u / peak * 0.5, 0.5 + (u - peak) / (1 - peak) * 0.5); self.u = u; J = lambda s, a: gaussian_filter(r.normal(0, 1, n), s) * a
        self.shape = np.sin(math.pi * np.clip(v, 0, 1)) ** belly; self.side = [1 + J(3.0, 0.55) + J(1.0, 0.22) for _ in (0, 1)]; self.curl = [np.clip(0.45 + J(2.2, 1.5), 0.05, 1.7) for _ in (0, 1)]; self.tree = cKDTree(self.P)
        self.s = [dict(a=float(np.clip(q + r.uniform(-0.05, 0.05), 0.1, 0.9)), b=float(np.clip(q + r.uniform(-0.13, 0.13), 0.08, 0.92)), t=r.uniform(*snap), w=r.uniform(0.55, 1.05), bow=r.uniform(-2.5, 2.5), c=r.uniform(-1, 1)) for q in (np.linspace(0.2, 0.8, sinews) if sinews else [])]

    def share(self, t) -> float:
        for (t0, a), (t1, b) in zip(self.tears, self.tears[1:]):
            if t0 <= t < t1: return a + (b - a) * ease((t - t0) / (t1 - t0))
        return self.tears[0][1] if t < self.tears[0][0] else self.tears[-1][1]

    def half(self, t):
        o = self.share(t); G0, G1 = self.grow; run = 1.0 if G1 <= G0 else min(1.0, max(0.0, (t - G0) / (G1 - G0))); lead = np.clip((run * 1.12 - self.u) / 0.12, 0, 1) if run < 1 else np.ones_like(self.u); w = self.wide * self.shape * lead * max(0.0, o)
        return o, [np.maximum(0, w * q) for q in self.side]

    def draw(self, a, ink, t, hot=0.0, dim=0.0) -> None:
        o, W = self.half(t)
        if o <= 0.01: return
        top = max(w.max() for w in W) + self.lip * 2 + 3; H, Wd = ink.X.shape; q = np.stack([ink.X, ink.Y], -1).reshape(-1, 2); dist, i = self.tree.query(q, distance_upper_bound=top); ok = np.isfinite(dist); i = np.where(ok, i, 0); D = q - self.P[i]; N = self.N[i] / np.maximum(1e-6, np.hypot(*self.N[i].T))[:, None]
        d = (D * N).sum(1); s = (d > 0).astype(int); w = np.where(s == 1, W[1][i], W[0][i]) * (1 if self.flat == 1 else self.flat + (1 - self.flat) * np.abs(N[:, 0])); e = np.abs(d); ok &= dist < e + 1.2; ok &= w > 0.15
        lit = -(N * (-0.5, -0.86)).sum(1) * np.where(s == 1, 1, -1)                      # > 0: this wall looks at the light
        gr = LONG[(self.seed * 7 + e * 3.0).astype(int) % 256, (i * 1.7).astype(int) % 256]; fi = FINE[(ink.Y.astype(int).ravel()) % 256, (ink.X.astype(int).ravel() + self.seed) % 256]
        ins = ok & (e < w); z = np.where(w > 0.2, (w - e) / np.maximum(w, 0.2), 0); depth = w - e; A = a.reshape(-1, 4); put = lambda m, c: A.__setitem__(m, (*c, 255))
        L = self.lip * np.where(s == 1, self.curl[1][i], self.curl[0][i]) * min(1.0, o * 1.6) * np.clip(w / 2.0, 0, 1); out = ok & (e >= w) & (e < w + L)
        put(out, self.skin[1]); put(out & (lit < -0.1) & (fi > 0.35), self.skin[2]); put(out & (lit < -0.3) & (e > w + L * 0.45) & (fi > 0.5), self.skin[3]); put(out & (lit > 0.1) & (e > w + L * 0.5), self.skin[0])
        put(ins, PITS[0]); put(ins & (z > 0.45) & (gr > 0.86), PITS[1]); wall = ins & (lit > -0.15); deep = np.clip(w * 0.75, 1.0, 6.0)
        put(wall & (depth < deep) & (gr > 0.22), PITS[1]); put(wall & (depth < deep * 0.6) & (gr > 0.30), RAW[0]); put(wall & (depth < deep * 0.3) & (gr > 0.45), RAW[1])
        rim = ok & (np.abs(e - w) < 0.62) & (w > 0.4); put(rim & (fi > 0.18), RAW[1 if dim > 0.5 else 2]); put(rim & (fi > 0.55) & (lit < 0.2), RAW[2 if dim > 0.3 else 3])
        if hot > 0: put(ok & (e < np.maximum(0.8, w * 0.5) * hot + 0.4), RAW[4])
        if o > 0.2 and self.s: ink.clear(); self.sinew(ink, t, W); ink.paint(a)

    def sinew(self, ink, t, W) -> None:
        n = len(self.P) - 1
        for k in self.s:
            i, j = int(k["a"] * n), int(k["b"] * n); A, B = self.P[i] - self.N[i] * (W[0][i] + 0.6), self.P[j] + self.N[j] * (W[1][j] + 0.6); L = float(np.hypot(*(B - A)))
            if L < 2.2: continue
            m = (A + B) / 2 + np.array([k["bow"], 1.4]) * min(1, L / 12); u = np.linspace(0, 1, 13)[:, None]; C = (1 - u) ** 2 * A + 2 * u * (1 - u) * m + u * u * B; g = t - k["t"]; pull = max(0.32, min(1.0, 7 / L))
            if g < 0:
                shake = 0.35 * math.sin(t * 190 + k["c"] * 5) * min(1, max(0, (0.08 + g) / 0.08))                     # it trembles before it goes
                for v in range(12): f = lambda x: k["w"] * (pull + (1.25 - pull) * abs(2 * x - 1) ** 1.6); ink.cap(C[v] + (0, shake), C[v + 1] + (0, shake), f(v / 12), f((v + 1) / 12))
                continue
            back = 1 - ease(g / 0.13); keep = 1 - ease((g - 0.22) / 0.2)
            if keep <= 0.05: continue
            for E, Q in ((A, C[:7]), (B, C[:5:-1])):                                                                  # both ends whip back and curl up
                v0 = Q[3] - Q[0]; an = math.atan2(v0[1], v0[0]); l = (0.5 * L * back + 2.4) * keep; p = np.array(E)
                for v in range(6): q = p + np.array([math.cos(an), math.sin(an)]) * l / 6; ink.cap(p, q, k["w"] * (1.2 - 0.14 * v) * keep, k["w"] * (1.06 - 0.14 * v) * keep); p = q; an += k["c"] * 1.1 * (1 - back) + 0.16
