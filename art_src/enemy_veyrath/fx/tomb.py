"""The headstones of Graveyard Miasma Rain, as solids (solid.py): stone(kind, seed) -> tones, moss mask, pivot (the middle of its foot). Kinds: 0 round slab, 1 cross, 2 broken slab, 3 pointed slab, 4 pillar with an urn's stump."""
import functools

import numpy as np
from scipy import ndimage as nd

from solid import box, cap, ell, sd, shade, su, turn

GREY = ((17, 14, 22), (41, 38, 48), (68, 65, 76), (98, 95, 105), (132, 128, 134))
MOSS = ((13, 15, 16), (32, 38, 34), (50, 58, 48), (70, 78, 62), (96, 102, 80))


def form(kind, r):
    nick = [(r.uniform(-0.5, 0.5), r.uniform(0.3, 1.3), r.uniform(0.05, 0.11)) for _ in range(7)]
    def f(p):
        y = p[..., 1]
        if kind in (0, 2, 3):
            w, h = 0.46, (0.98, 1.1, 0.95, 0.92)[kind]; d = box(p, (0, h / 2 - 0.15, 0), (w, h / 2 + 0.15, 0.13), 0.03)
            if kind == 0: d = np.minimum(d, np.maximum(np.hypot(p[..., 0], y - h) - w, np.abs(p[..., 2]) - 0.13))
            if kind == 3: d = np.maximum(np.minimum(d, box(p, (0, h, 0), (w, 0.4, 0.13))), (np.abs(p[..., 0]) * 0.75 + (y - h - 0.36)) / 1.25)
            if kind == 2: d = np.maximum(d, (y - 0.78 - 0.55 * p[..., 0] - 0.06 * np.sin(p[..., 0] * 17)) / 1.3)
            d = sd(d, box(p, (0, h * 0.52, 0.15), (w - 0.10, h * 0.40, 0.045)), 0.02)                      # a sunk field with a worn cross or lines standing in it
            if kind == 0: d = np.minimum(d, np.minimum(box(p, (0, 0.66, 0.10), (0.05, 0.27, 0.05)), box(p, (0, 0.74, 0.10), (0.17, 0.05, 0.05))))
            else:
                for i in range(3): d = np.minimum(d, box(p, (0.03 * (i - 1), 0.28 + 0.17 * i, 0.10), (0.24 - 0.05 * i, 0.028, 0.03)))
        elif kind == 1:
            d = su(box(p, (0, 0.55, 0), (0.12, 0.80, 0.10), 0.02), box(p, (0, 0.92, 0), (0.40, 0.11, 0.10), 0.02), 0.04); d = np.minimum(d, box(p, (0, 0.06, 0), (0.27, 0.12, 0.2), 0.03)); a = np.hypot(p[..., 0], y - 0.92); d = np.minimum(d, np.maximum(np.abs(a - 0.27) - 0.04, np.abs(p[..., 2]) - 0.06))
        else:
            d = np.minimum(box(p, (0, 0.10, 0), (0.30, 0.17, 0.26), 0.03), np.maximum(np.hypot(p[..., 0], p[..., 2]) - 0.20 + 0.012 * np.cos(np.arctan2(p[..., 2], p[..., 0]) * 9), np.abs(y - 0.6) - 0.46)); d = np.maximum(d, (y - 0.95 + 0.4 * p[..., 0] - 0.05 * np.sin(p[..., 0] * 21)) / 1.2)
        for x0, y0, z in nick: d = sd(d, ell(p, (np.sign(x0) * (0.40 + z), y0, 0.13), (z, z, z)), 0.02)
        return d
    return f


@functools.lru_cache(64)
def stone(kind, seed, unit=24, lean=0.0):
    r = np.random.default_rng(seed); W, H = int(unit * 1.7), int(unit * 1.9); px, py = W / 2, H - unit * 0.28; T, own = shade(form(kind, r), W, H, px, py, unit, turn(0.30, 0.10, lean), seed, rough=0.065); g = nd.gaussian_filter(r.standard_normal((90, 90)), 2.2); g /= g.std(); a, b = (np.clip((own[..., i] * 22 + o).astype(int), 0, 89) for i, o in ((0, 40), (1, 12)))
    crack = np.abs(nd.gaussian_filter(r.standard_normal((90, 90)), 4.0)) < 0.0028; T[crack[b, a] & (T > 0)] = 0; return T, (g[b, a] + 0.9 - 1.1 * own[..., 1] > 1.0), (px, py)
