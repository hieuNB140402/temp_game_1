"""Molten gold, the king's own material (Task 20.18x): the gold he paid for the sun. Heavy, it hangs, pinches off, falls and clings; hot it is pale, cold it is a tarnished crust that cracks black.
  Gold   the particles (pour.py's small FLIP simulation) with a heat of their own: `streak` is the heat, 1 just poured, 0 cold
  metal  paints any body of it: a mask gets a round height, and a mirror of a dark hall with one light in it is laid on that height: sky, horizon, floor, as polished metal shows it
Units: a cell of the hero's pixel, x right of the hero, y UP from the floor in Gold; pictures have y down."""
import math

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

from pour import Sea

#        pit           umber          bronze         old gold        gold            pale            white heat
TONES = [(20, 12, 10), (52, 30, 14), (102, 62, 20), (158, 106, 30), (212, 160, 52), (246, 214, 112), (255, 248, 212)]
PAL = np.array([(*c, 255) for c in TONES], np.uint8)
# what the metal mirrors, from what looks up (-1) to what looks down (1)
SEEN = ([-1.0, -.72, -.45, -.20, -.07, .02, .16, .42, .72, 1.0], [5.6, 4.7, 4.0, 4.9, 5.7, 1.3, 1.9, 3.2, 2.2, 3.1])


class Gold(Sea):
    """cool: heat lost a second; thick: how much of the flow of its neighbours a drop takes on (gold is slow and holds together)"""
    def __init__(self, x0, x1, top, seed=0, g=760.0, cool=.9, thick=.86, soak=3.2): super().__init__(x0, x1, top, seed, g); self.cool, self.thick, self.soak = cool, thick, soak; self.hold = None

    def step(self, dt, force=None):
        super().step(dt, flip=self.thick, force=force); self.foam[:] = 0; self.streak = np.clip(self.streak - self.cool * dt * (.7 + .6 * (np.arange(len(self.p)) * .618 % 1)), 0, 1)
        low = self.p[:, 1] < 2.6; self.v[low, 0] *= 1 - 7 * dt; self.keep(~(low & (self.rng.random(len(self.p)) < self.soak * dt)))      # on the floor it is slow, and sinks into the joints of the stones
        if self.hold is not None and len(self.p): self.hold(self, dt)

    def blob(self, cx, cy, rx, ry, v=(0, 0), n=4, heat=1.0):
        k = int(math.pi * rx * ry * n); a, q = self.rng.uniform(0, math.tau, k), np.sqrt(self.rng.uniform(0, 1, k)); self.add(np.stack([cx + rx * q * np.cos(a), cy + ry * q * np.sin(a)], 1), np.tile(np.array(v, float), (k, 1)), np.clip(heat + self.rng.normal(0, .06, k), 0, 1))


def splat(p, w, W, H, cx, cy, wide=1.15):
    X, Y = p[:, 0] + cx - .5, cy - p[:, 1] - .5; o = np.zeros((H + 4) * (W + 4)); i, j = np.floor(X).astype(int), np.floor(Y).astype(int)
    for dj in range(-1, 3):
        for di in range(-1, 3):
            a, b = i + di, j + dj; k = np.exp(-((a - X) ** 2 + (b - Y) ** 2) / wide); m = (a >= -2) & (a < W + 2) & (b >= -2) & (b < H + 2); o += np.bincount((b[m] + 2) * (W + 4) + a[m] + 2, (k * w)[m], len(o))
    return o.reshape(H + 4, W + 4)[2:-2, 2:-2]


_N = {}
def waves(shape, seed, size):
    if (shape, seed, size) not in _N: n = gaussian_filter(np.random.default_rng(seed).standard_normal(shape), size, mode="wrap"); _N[(shape, seed, size)] = n / n.std()
    return _N[(shape, seed, size)]


def metal(m, heat=1.0, t=0.0, thick=7.0, ripple=.16, high=None, light=(-.55, -.83), scale=1.0) -> np.ndarray:
    """m: the body (bool); heat: 0..1, a number or a field; t moves the ripples; high: a height of its own instead of the round one"""
    a = np.zeros((*m.shape, 4), np.uint8)
    if not m.any(): return a
    if high is None:
        d = distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]; u = np.clip(d / thick, 0, 1); high = thick * np.sqrt(np.maximum(0, 1 - (1 - u) ** 2)); high = gaussian_filter(high, .9)
    gy, gx = np.gradient(high); s = np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx / s, -gy / s
    sh = m.shape; r1 = np.roll(waves(sh, 3, 3.2 * scale), (int(t * 16), int(t * 9)), (0, 1)); r2 = np.roll(waves(sh, 8, 5.0 * scale), (int(-t * 11), int(t * 14)), (0, 1))
    v = np.clip(ny * 1.05 + nx * .28 + ripple * (r1 + r2) * .62, -1, 1); lev = np.interp(v, *SEEN)
    lev += 1.1 * np.clip(nx * light[0] + ny * light[1] - .55, 0, 1) * 2      # the lamp
    h = np.broadcast_to(np.asarray(heat, float), sh); lev = np.where(h > .55, np.maximum(lev, 2.4) + (h - .55) * 3.0, lev - (.55 - h) * 3.4)      # hot metal has no dark in it; cold metal loses its light
    a[m] = PAL[np.clip(np.round(lev), 0, 6).astype(int)[m]]; return a


def crust(a, m, cold, t=0.0, seed=5, seam=.0):
    """cold parts crack: black lines, a little gold in the open ones"""
    n = np.abs(waves(m.shape, seed, 2.6)); n2 = np.abs(waves(m.shape, seed + 1, 4.2)); c = m & ((n < cold * .16) | (n2 < cold * .10)); a[c] = PAL[0]; return a


def over(a, b): m = b[..., 3] > 0; a[m] = b[m]; return a


def fall_apart(src, t: float, seed: int, floor: float, cx0: float, pieces: int = 46, high: float = 34.0) -> np.ndarray:
    """Gold that has set comes down in pieces, the high ones first; what reaches the floor (row `floor`) is gone soon. t from the moment it breaks."""
    H, W = src.shape[:2]; r = np.random.default_rng(seed); N = pieces; ys, xs = np.nonzero(src[..., 3]); a = np.zeros_like(src)
    if not len(ys): return a
    pick = r.integers(0, len(ys), N); cx, cy = xs[pick], ys[pick]; lab = np.argmin((xs[:, None] - cx) ** 2 + (ys[:, None] - cy) ** 2, 1); vx = (cx - cx0) * r.uniform(0.6, 2.2, N); wait = np.clip((cy - floor + 4 + high) / high, 0, 1) * 0.10 + r.uniform(0, 0.07, N); vy = r.uniform(-55, 5, N)
    s = np.maximum(0, t - wait); dx, dy = vx * s, vy * s + 380 * s * s; fl = floor - r.uniform(0, 5, N); land = cy + dy > fl; dy = np.where(land, fl - cy, dy); gone = land & (s > 0.24 + 0.10 * r.random(N)); spin = r.uniform(-9, 9, N) * s * ~land
    c, sn = np.cos(spin), np.sin(spin); ox, oy = xs - cx[lab], ys - cy[lab]; flat = np.where(land, 0.45, 1.0)
    X, Y = np.round(cx[lab] + dx[lab] + ox * c[lab] - oy * sn[lab]).astype(int), np.round(cy[lab] + dy[lab] + (ox * sn[lab] + oy * c[lab]) * flat[lab]).astype(int); ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H) & ~gone[lab]
    a[Y[ok], X[ok]] = src[ys[ok], xs[ok]]; return a


def mask_of(g, W, H, cx, cy, thr=0.60) -> tuple:
    """(where the gold of g is, its heat) on a sheet"""
    if not len(g.p): return np.zeros((H, W), bool), np.zeros((H, W))
    d = splat(g.p, np.ones(len(g.p)), W, H, cx, cy); h = splat(g.p, g.streak, W, H, cx, cy) / np.maximum(d, 1e-6); m = d > thr; m[int(cy) + 3:] = False; return m, np.clip(h, 0, 1)


def flow(g, t, W, H, cx, cy, fade=0.0) -> np.ndarray:
    m, h = mask_of(g, W, H, cx, cy); a = metal(m, h, t, thick=5.0, ripple=0.13); crust(a, m & (h < 0.30), 1.0)
    side = np.minimum(np.arange(W) + 0.5, W - np.arange(W) - 0.5) / 11.0      # it thins out before the side of its sheet: on a wide screen that side is in sight
    if side.min() < 1: a[m & (waves((H, W), 23, 1.3) > -1.9 + 4.2 * side[None, :])] = 0
    if fade > 0: a[m & (waves((H, W), 21, 1.6) < -2.6 + 5.4 * fade)] = 0
    return a


def ball(a, x, y, r, heat, t, stretch=(0.0, 0.0), clip=None) -> None:
    """The king's sun, a body of liquid gold, laid into a; stretch: its speed, in cells a second"""
    H, W = a.shape[:2]; Y, X = np.mgrid[0:H, 0:W] + 0.5; dx, dy = X - x, Y - y; v = math.hypot(*stretch); k = min(0.30, v / 900)
    if v > 1: ux, uy = stretch[0] / v, stretch[1] / v; al, si = dx * ux + dy * uy, -dx * uy + dy * ux; dx, dy = al / (1 + k), si * (1 + 0.6 * k)
    an = np.arctan2(dy, dx); q = np.hypot(dx, dy) / (r * (1 + 0.03 * np.sin(an * 3 + t * 6) + 0.02 * np.sin(an * 5 - t * 9))); m = q < 1
    if clip is not None: m &= clip
    over(a, metal(m, heat, t, high=r * np.sqrt(np.maximum(0, 1 - q * q)), ripple=0.15, scale=max(0.55, min(1.0, r / 18))))
