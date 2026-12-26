"""The iron coffin of Vengeful Frenzy's last blow, modelled as solid plates and brought down to pixels: render(what, angle) with what = "shell" (the box, open in front, seen into) or
"left" / "right" (a door on its hinge; angle 0 = shut, 1.6 = straight out, 2.1 = thrown wide; spikes on its inner side). One unit = U cells; the pivot is the middle of its foot."""
import functools
import math

import numpy as np
from scipy import ndimage as nd

U, YAW, PITCH = 36.0, 0.20, 0.10                 # cells a unit; turned a little to the right, seen from slightly above
HEX = [(-0.46, 2.42), (0.46, 2.42), (0.88, 1.72), (0.54, 0.0), (-0.54, 0.0), (-0.88, 1.72)]       # the outline, foot at 0
DEEP = 0.62


def hexa(p, grow=0.0):
    d = np.full(p.shape[:-1], -9.0); n = len(HEX)
    for i in range(n):
        (x0, y0), (x1, y1) = HEX[i], HEX[(i + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); d = np.maximum(d, (-(p[..., 0] - x0) * (y1 - y0) + (p[..., 1] - y0) * (x1 - x0)) / L)
    return d - grow


def box(p, c, r): q = np.abs(p - np.array(c)) - np.array(r); return np.minimum(q.max(-1), 0) + np.sqrt((np.maximum(q, 0) ** 2).sum(-1))
def slab(d2, z, z0, z1): return np.maximum(d2, np.maximum(z0 - z, z - z1))
def cone(p, x, y, z0, L, r): k = np.clip((z0 - p[..., 2]) / L, 0, 1); return np.maximum((np.hypot(p[..., 0] - x, p[..., 1] - y) - r * (1 - k)) * 0.8, np.maximum(p[..., 2] - z0, z0 - L - p[..., 2]))


def shell(p):
    z = p[..., 2]; out = slab(hexa(p, 0.05), z, -DEEP, 0.0); hole = slab(hexa(p, -0.05), z, -DEEP + 0.08, 0.5); d = np.maximum(out, -hole)
    for y in (0.42, 1.18, 1.95): d = np.minimum(d, np.maximum(slab(hexa(p, 0.085), z, -DEEP + 0.02, -0.04), np.abs(p[..., 1] - y) - 0.07) if y else d); d = np.maximum(d, -hole)
    for y in (0.5, 0.95, 1.4, 1.85): 
        for x in (-0.42, -0.14, 0.14, 0.42): d = np.minimum(d, cone(p * np.array([1, 1, -1.0]), x * (0.8 + 0.25 * y / 1.7), y, DEEP - 0.08, 0.20, 0.05))
    return d


def door(p, s):
    """s -1 = the left one. Shut, it lies in front of the box: z 0 .. 0.09."""
    z = p[..., 2]; x = p[..., 0] * s; half = np.maximum(hexa(p, 0.04), 0.012 - x); d = slab(half, z, 0.0, 0.08); rim = np.maximum(half, -np.maximum(hexa(p, -0.075), 0.085 - x)); d = np.minimum(d, slab(rim, z, 0.0, 0.135))
    for y in (0.42, 1.18, 1.95): d = np.minimum(d, slab(np.maximum(half, np.abs(p[..., 1] - y) - 0.075), z, 0.0, 0.15))                                      # straps, rivets
    for y in (0.42, 1.18, 1.95):
        for u in (0.16, 0.36, 0.56): d = np.minimum(d, np.sqrt((x - u) ** 2 + (p[..., 1] - y) ** 2 + (z - 0.15) ** 2) - 0.036)
    slot = box(np.stack([x, p[..., 1], z], -1), (0.27, 1.56, 0.05), (0.10, 0.17, 0.3)); d = np.maximum(d, -slot)                                              # a barred window
    for u in (0.21, 0.27 + 0.06): d = np.minimum(d, np.maximum(np.hypot(x - u, z - 0.05) - 0.02, np.abs(p[..., 1] - 1.56) - 0.19))
    for y in (0.24, 0.66, 0.94, 1.36, 1.76, 2.16):
        for u in (0.20, 0.46): d = np.minimum(d, cone(np.stack([x, p[..., 1], z], -1), u, y + 0.06 * (u > 0.3), 0.0, 0.26, 0.055))
    return d


@functools.lru_cache(64)
def render(what, angle=0.0):
    """tones (-1 nothing, 0..4), rust (bool), light (bool: through the window), and the cell of the pivot."""
    W, H, px, py = 132, 128, 66, 112; ys, xs = np.mgrid[0:H, 0:W]; X, Y = (xs + 0.5 - px) / U, -(ys + 0.5 - py) / U; o = np.stack([X, Y, np.full_like(X, 3.0)], -1); cy, sy, cp, sp = math.cos(YAW), math.sin(YAW), math.cos(PITCH), math.sin(PITCH)
    R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); s = -1 if what == "left" else 1
    def local(q):
        q = q @ R
        if what == "shell": return q
        h = np.array([0.90 * s, 0, 0.0]); a = angle * s; c, k = math.cos(a), math.sin(a); q = q - h; return np.stack([q[..., 0] * c - q[..., 2] * k, q[..., 1], q[..., 0] * k + q[..., 2] * c], -1) + h
    f = (lambda q: shell(local(q))) if what == "shell" else (lambda q: door(local(q), s))
    t = np.zeros(X.shape); hit = np.zeros(X.shape, bool); D = np.array([0, 0, -1.0]); T, HT, O, go = t.ravel(), hit.ravel(), o.reshape(-1, 3), np.arange(t.size)
    for _ in range(80):
        d = f(O[go] + D * T[go][:, None]); near = d < 0.006; HT[go[near]] = True; T[go[~near]] += np.maximum(d[~near] * 0.8, 0.004); go = go[~near]; go = go[T[go] < 5.5]
        if not len(go): break
    T[~HT] = 9.0; full = f
    def f(q): out = np.zeros(X.shape); out[hit] = full(q[hit]); return out
    p = o + D * t[..., None]; e = 0.012; N = np.stack([f(p + e * np.eye(3)[i]) - f(p - e * np.eye(3)[i]) for i in range(3)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    lam = np.clip(N @ np.array([-0.55, 0.60, 0.58]), 0, 1); a1, a2 = (np.clip(f(p + N * w + np.array([0, 0, 0.25 * w])) / w, 0, 1) for w in (0.07, 0.24)); lum = (0.12 + 0.80 * lam) * (0.25 + 0.75 * a1) * (0.4 + 0.6 * a2)
    if what == "shell": lum *= np.where(np.abs(N[..., 2]) > 0.7, 0.55, 0.9)                         # it is dark in there
    Q = local(p); r = np.random.default_rng(6); G = nd.gaussian_filter(r.standard_normal((200, 200)), 3.0); G /= G.std(); g2 = nd.gaussian_filter(r.standard_normal((200, 200)), 1.0); g2 /= g2.std(); iu, iv = np.clip((Q[..., 0] * U + 100).astype(int), 0, 199), np.clip((Q[..., 1] * U + 30 + (Q[..., 2] > 0.04) * 40).astype(int), 0, 199)      # the rust stays on the iron as it moves
    rust = (G[iv, iu] + 0.35 * g2[iv, iu] > 0.35); lum = lum * (1 + 0.07 * G[iu, iv]) + 0.022 * g2[iv, iu]; tone = np.digitize(lum, (0.12, 0.27, 0.45, 0.66)); dep = np.where(hit, t, 9.0); tone[(nd.minimum_filter(dep, 3) < dep - 0.10) & hit] = 0
    return np.where(hit, tone, -1), rust, (px, py)


IRON = ((13, 10, 17), (31, 28, 38), (54, 51, 62), (83, 80, 91), (122, 118, 127))
RUST = ((15, 9, 14), (38, 22, 26), (64, 36, 35), (92, 52, 44), (122, 80, 64))


def stamp(f, what, x, y, angle=0.0, only=None, dark=0):
    """Its foot's middle at (x, y). dark: tones sunk by so many steps."""
    T, rust, (px, py) = render(what, round(angle, 2)); H, W = T.shape; i, j = np.floor(f.y - y + py).astype(int), np.floor(f.x - x + px).astype(int); ok = (i >= 0) & (j >= 0) & (i < H) & (j < W); m = np.full(f.x.shape, -1); m[ok] = T[i[ok], j[ok]]; ru = np.zeros(f.x.shape, bool); ru[ok] = rust[i[ok], j[ok]]
    if only is not None: m[~only] = -1
    on = m >= 0; f.put(nd.binary_dilation(on) & ~on & (only if only is not None else True), (9, 6, 13))
    for k in range(5): q = max(0, k - dark); f.put(on & (m == k) & ~ru, IRON[q]); f.put(on & (m == k) & ru, RUST[q])
    return on


def edge(what, angle, y):
    """Where the free edge of a door is at height y (units), in cells from the pivot."""
    s = -1 if what == "left" else 1; h = 0.90 * s; a = angle * s; c, k = math.cos(a), math.sin(a); u, w = 0.02 * s - h, 0.08; p = np.array([u * c + w * k + h, y, -u * k + w * c])
    cy, sy, cp, sp = math.cos(YAW), math.sin(YAW), math.cos(PITCH), math.sin(PITCH); R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); q = R @ p; return q[0] * U, -q[1] * U
