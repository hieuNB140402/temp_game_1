"""The reaper of Graveyard Miasma Rain, as solids (solid.py): body() = hood, shoulders and a cloak streaming back in folds; the skull in the hood, the arms and the scythe are drawn on it.
He flies left. Cells are the hero's pixel; the origin is the middle of his hood."""
import functools
import math

import numpy as np
from scipy import ndimage as nd

from shroud import BONE, VOID, arm, face
from solid import cap, ell, lay, sd, shade, su, turn

CLOTH = ((8, 6, 12), (17, 13, 22), (28, 22, 35), (42, 33, 51), (64, 52, 74))
IRON = ((16, 13, 20), (40, 37, 48), (74, 70, 82), (118, 114, 122), (196, 190, 184))


def form(ph):
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; a = np.arctan2(z, y + 0.6 + 0.25 * x); wave = 0.10 * np.sin(2.4 * x - ph) * np.clip(x, 0, 2)
        q = np.stack([x, y - wave, z], -1); d = ell(q, (0.05, 0.0, 0.0), (0.62, 0.74, 0.62)); d = su(d, cap(q, (0.15, 0.55, -0.1), (0.62, 0.80, -0.2), 0.22, 0.06), 0.18)                 # the hood and its peak
        fold = 0.055 * np.sin(a * 9 + 1.7 * x) + 0.03 * np.sin(a * 17 - 2.6 * x + ph); body = cap(q, (0.35, -0.85, 0.0), (3.1, -1.25, -0.2), 0.62, 0.95) + fold * np.clip(0.5 + x * 0.5, 0.3, 1.6)
        d = su(d, body, 0.28); d = su(d, cap(q, (0.15, -0.72, 0.35), (-0.85, -1.05, 0.75), 0.30, 0.36) + 0.03 * np.sin(a * 13), 0.14); d = su(d, cap(q, (0.4, -0.95, 0.5), (0.2, -1.75, 0.95), 0.30, 0.34) + 0.03 * np.sin(a * 15), 0.14)      # two sleeves
        d = sd(d, ell(q, (-0.24, -0.04, 0.42), (0.42, 0.52, 0.46)), 0.05); d = sd(d, ell(q, (-0.98, -1.09, 0.85), (0.22, 0.24, 0.24)), 0.03); return sd(d, ell(q, (0.17, -1.92, 1.02), (0.22, 0.2, 0.2)), 0.03) * 0.8
    return f


@functools.lru_cache(16)
def body(k):
    T = shade(form(2 * math.pi * k / 12), 110, 84, 26, 28, 22, turn(-0.42, 0.06, 0.05), 5, rough=0.05, cuts=(0.10, 0.25, 0.44, 0.66), line=0.16)[0]
    H, W = T.shape; ys, xs = np.mgrid[0:H, 0:W]; r = np.random.default_rng(3); g = nd.gaussian_filter1d(r.standard_normal(H * 2), 1.3); g /= g.std(); lim = 80 + 11 * g[(ys + np.round(3 * np.sin(xs * 0.10 - 2 * math.pi * k / 12)).astype(int) + 20) % (2 * H)]      # the hem is torn into long strips
    T[xs > lim] = -1; T[(xs > lim - 2) & (T > 0)] = 0; return T


def blade(f, tip, root, bow, w, dim=0, only=None, turn_=0.0):
    """The scythe's long curved iron from its tip (left, low) to the root on the shaft: dark, notched, a worn bright edge underneath."""
    n = 26; r = np.random.default_rng(8); ax, ay = tip; bx, by = root; P = []
    for i in range(n + 1): u = i / n; P.append((ax + (bx - ax) * u, ay + (by - ay) * u - bow * math.sin(math.pi * u ** 0.80), 0.7 + w * u ** 0.62))
    for (x0, y0, a), (x1, y1, b) in zip(P, P[1:]): f.line(x0, y0, x1, y1, a + 2.2, b + 2.2, VOID)
    tone = lambda i: IRON[max(0, i - dim)]
    for (x0, y0, a), (x1, y1, b) in zip(P, P[1:]): f.line(x0, y0, x1, y1, a, b, tone(1))
    for (x0, y0, a), (x1, y1, b) in zip(P, P[1:]): f.line(x0 - 0.1 * a, y0 - 0.24 * a, x1 - 0.1 * b, y1 - 0.24 * b, a * 0.32, b * 0.32, tone(2))
    for i, ((x0, y0, a), (x1, y1, b)) in enumerate(zip(P, P[1:])):
        if i % 7 != 5: f.line(x0 + 0.12 * a, y0 + 0.42 * a, x1 + 0.12 * b, y1 + 0.42 * b, 0.9, 0.9, tone(4 if i < 17 else 3))


def reaper(f, x, y, ph, sweep=0.0, dim=0, only=None):
    """(x, y) = the middle of his hood. sweep: how far the scythe has gone round (0 = levelled at the prey)."""
    k = int(round(ph * 12)) % 12; pal = CLOTH if not dim else (CLOTH[0], CLOTH[0], CLOTH[1], CLOTH[2], CLOTH[3]); h2 = (x + 2, y + 41); h1 = (x - 23, y + 20); d = np.array(h1, float) - np.array(h2); d /= np.hypot(*d); top = np.array(h1) + d * 27; low = np.array(h2) - d * 20
    lay(f, body(k), x, y, 26, 28, pal, only); f.line(*low, *top, 3.6, 3.4, VOID); f.line(*low, *top, 2.0, 1.8, (52, 38, 42)); f.line(low[0] - 0.5, low[1] - 0.5, top[0] - 0.5, top[1] - 0.5, 0.8, 0.7, (92, 72, 68))
    for u in (0.2, 0.62, 0.93): p = low + (top - low) * u; f.disc(*p, 1.7, VOID); f.disc(*p, 1.1, IRON[2])
    f.put(((f.x - x + 4.2) / 6.6) ** 2 + ((f.y - y - 1.5) / 11.5) ** 2 < 1, VOID)
    face(f, x - 4.8, y + 1.0, 7.8, -math.pi / 2 - 0.10, 0.55, dim, 1.3, None, 1); [f.put((np.floor(f.x) == math.floor(x + u)) & (np.floor(f.y) == math.floor(y - 1.2)), (232, 96, 176)) for u in (-6.9, -2.5)]
    arm(f, x - 12, y + 21, math.atan2(h1[1] - y - 21, h1[0] - x + 12), 15, 0.1, 2.4, 0.95, dim, only, 1, seed=2); arm(f, x + 5, y + 36, math.atan2(h2[1] - y - 36, h2[0] - x - 5), 14, 0.1, 2.4, 0.95, dim, only, -1, seed=3)
    blade(f, (top[0] - 45, top[1] + 27), (top[0] + 2, top[1] + 1), 17, 7.5, dim); return (top[0] - 45, top[1] + 27)
