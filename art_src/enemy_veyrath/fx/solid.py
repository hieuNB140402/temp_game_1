"""Things modelled as solids and brought down to pixels: shade(sdf, W, H, px, py, unit) marches one ray a cell and gives (tone 0..4 or -1, the point hit in the model's own axes).
Light from the upper left, five flat tones, a dark line where one part stands before another."""
import math

import numpy as np
from scipy import ndimage as nd


def ell(p, c, r): q = (p - np.array(c)) / np.array(r); k = np.sqrt((q ** 2).sum(-1)); return (k - 1) * min(r)
def cap(p, a, b, r, r2=None): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.sqrt(((p - a - d * t[..., None]) ** 2).sum(-1)) - (r + ((r if r2 is None else r2) - r) * t)
def box(p, c, r, e=0.0): q = np.abs(p - np.array(c)) - np.array(r) + e; return np.minimum(q.max(-1), 0) + np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) - e
def su(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def sd(a, b, k): return -su(-a, b, k)


def turn(yaw, pitch, roll=0.0):
    c, s, C, S, k, n = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    return np.array([[k, -n, 0], [n, k, 0], [0, 0, 1]]) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[1, 0, 0], [0, C, -S], [0, S, C]])


def shade(sdf, W, H, px, py, unit, R=None, seed=1, far=3.0, cuts=(0.12, 0.28, 0.47, 0.70), rough=0.05, line=0.10):
    R = np.eye(3) if R is None else R; ys, xs = np.mgrid[0:H, 0:W]; X, Y = (xs + 0.5 - px) / unit, -(ys + 0.5 - py) / unit; O = np.stack([X, Y, np.full_like(X, far)], -1); D = np.array([0, 0, -1.0]); T, hit = np.zeros(X.size), np.zeros(X.size, bool); P = O.reshape(-1, 3); go = np.arange(X.size); f = lambda q: sdf(q @ R)
    for _ in range(80):
        d = f(P[go] + D * T[go][:, None]); near = d < 0.006; hit[go[near]] = True; T[go[~near]] += np.maximum(d[~near] * 0.8, 0.004); go = go[~near]; go = go[T[go] < 2 * far]
        if not len(go): break
    T[~hit] = 9.0; h = hit.reshape(X.shape); t = T.reshape(X.shape); q = (O + D * t[..., None])[h]; e = 0.012; N = np.stack([f(q + e * np.eye(3)[i]) - f(q - e * np.eye(3)[i]) for i in range(3)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    lam = np.clip(N @ np.array([-0.55, 0.62, 0.56]), 0, 1); a1, a2 = (np.clip(f(q + N * w + np.array([0, 0, 0.25 * w])) / w, 0, 1) for w in (0.07, 0.25)); v = (0.11 + 0.9 * lam) * (0.25 + 0.75 * a1) * (0.4 + 0.6 * a2); L = np.zeros(X.shape); L[h] = v
    r = np.random.default_rng(seed); g = nd.gaussian_filter(r.standard_normal(X.shape), 0.9); g /= g.std(); b = nd.gaussian_filter(r.standard_normal(X.shape), 2.6); b /= b.std(); L = L * (1 + rough * 1.6 * b) + rough * 0.6 * g; tone = np.digitize(L, cuts); tone[(nd.minimum_filter(t, 3) < t - line) & h] = 0
    own = np.zeros((*X.shape, 3)); own[h] = q @ R; return np.where(h, tone, -1), own


def lay(f, T, x, y, px, py, pal, only=None, alt=None, pal2=None, outline=(9, 6, 13)):
    """Puts a shaded picture with its pivot at (x, y); alt = where the second palette is used."""
    H, W = T.shape; i, j = np.floor(f.y - y + py).astype(int), np.floor(f.x - x + px).astype(int); ok = (i >= 0) & (j >= 0) & (i < H) & (j < W); m = np.full(f.x.shape, -1); m[ok] = T[i[ok], j[ok]]; a = np.zeros(f.x.shape, bool)
    if alt is not None: a[ok] = alt[i[ok], j[ok]]
    if only is not None: m[~only] = -1
    on = m >= 0; f.put(nd.binary_dilation(on) & ~on & (only if only is not None else True), outline)
    for k in range(5): f.put(on & (m == k) & ~a, pal[k]); f.put(on & (m == k) & a, (pal2 or pal)[k])
    return on
