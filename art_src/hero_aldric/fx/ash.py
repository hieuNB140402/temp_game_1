"""The violet ash on Aldric's armour (story round, PLAN Task 20.139): the fallen of his legion are in it. Ash streams out of plate and shield, settles block by
block into their walls and men, holds, and breaks back into ash that goes home to the armour. No light, no gold: these are not spells.
Used by castle.py and the others: Body (a picture with the time each block of it settles and leaves), run (draws bodies and their grains)."""
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RAMP = np.array(((21, 18, 26), (43, 35, 49), (70, 55, 77), (101, 82, 108), (142, 122, 147), (194, 179, 197)), float)      # soot to pale ash; the third is the violet of his pauldrons
LAMP, PALE = (150, 128, 160), (206, 192, 210)                                                                              # what burns in their windows and visors
MEN = np.load(HERE / "men.npz"); BARE = np.load(HERE / "unarmed.npz")                                                        # his own stills (men.py): armed, and with empty hands


def ashen(rgb):
    """A colour's own light on the ash ramp, so a thing keeps its drawing while it is ash."""
    g = np.clip(np.asarray(rgb, float) @ (0.3, 0.5, 0.2) / 200.0, 0, 1) * (len(RAMP) - 1); i = np.minimum(g.astype(int), len(RAMP) - 2); u = (g - i)[..., None]
    return RAMP[i] * (1 - u) + RAMP[i + 1] * u


class Body:
    """pic(t) -> (rgb float h x w x 3, on h x w) on the whole sheet. Blocks (bw x bh) settle between t0 and t0 + dur from the foot up and leave from t1 on, from the top down."""
    def __init__(self, shape, pic, box, t0, dur, t1, gone, seed, bw=5, bh=4, tint=0.16, per=2):
        H, W = shape; r = np.random.default_rng(seed); x0, y0, x1, y1 = box; self.pic, self.tint = pic, tint; Y, X = np.mgrid[0:H, 0:W]; row = Y // bh; col = (X + (row % 2) * (bw // 2)) // bw
        n = r.random((H // bh + 2, W // bw + 3)); z = np.clip((y1 - Y) / max(1, y1 - y0), 0, 1); z = np.clip((y1 - row * bh) / max(1, y1 - y0), 0, 1)
        self.A = t0 + dur * (0.72 * z + 0.28 * n[row, col]); self.B = t1 + gone * (0.66 * (1 - z) + 0.34 * n[row, col[:, ::-1]]); self.cell = (row, col); self.seed, self.per, self.mid = seed, per, (t0 + t1) / 2

    def grains(self, src, dst):
        """One flake or more a block, on its way in and on its way home."""
        _, on = self.pic(self.mid); r = np.random.default_rng(self.seed + 1); row, col = self.cell; ys, xs = np.nonzero(on); key = row[ys, xs] * 1000 + col[ys, xs]; _, first, cnt = np.unique(key, return_index=True, return_counts=True); G = []
        for k, c in zip(first, cnt):
            if c < 5: continue
            y, x = ys[k], xs[k]
            for q in range(self.per + 1):
                px, py = x + r.uniform(0, 5), y + r.uniform(0, 4); life = r.uniform(0.13, 0.26); s = r.normal(0, 9)
                if q == 0: G.append((src[0] + r.uniform(-7, 7), src[1] + r.uniform(-9, 9), px, py, self.A[y, x] - life, life, s, r.choice((1, 2, 2, 3, 3, 4)), 1 if r.random() < 0.7 else 2, 0))
                else: G.append((px, py, dst[0] + r.uniform(-9, 9), dst[1] + r.uniform(-10, 10), self.B[y, x] + r.uniform(-0.01, 0.03), life * 1.25, s * 1.4, r.choice((1, 1, 2, 2, 3, 3, 4)), 2 if r.random() < 0.28 else 1, 1))
        return G

    def draw(self, f, t):
        rgb, on = self.pic(t); s, l = t - self.A, self.B - t; on = on & (s >= 0) & (l > 0)
        if not on.any(): return
        a = ashen(rgb); k = np.clip(np.minimum((s - 0.05) / 0.07, (l - 0.03) / 0.07), 0, 1); k = np.round(k * 3) / 3 * (1 - self.tint); c = rgb * k[..., None] + a * (1 - k[..., None]); new = s < 0.028; c[new] = c[new] * 0.5 + RAMP[3] * 0.5
        f.a[on] = np.concatenate([np.clip(c, 0, 255).astype(np.uint8)[on], np.full((on.sum(), 1), 255, np.uint8)], 1)


def fly(f, G, t):
    """Flakes: pixels, no light, none over the hero himself as they leave him; each with a darker one behind it while it is quick."""
    if not len(G): return
    H, W = f.a.shape[:2]; u = (t - G[:, 4]) / G[:, 5]; m = (u >= np.where(G[:, 9] > 0, 0.0, 0.3)) & (u < 1); G, u = G[m], u[m]
    for back, dark in ((0.09, 1), (0.0, 0)):
        v = np.clip(u - back, 0, 1); home = G[:, 9] > 0; e = np.where(home, v ** 2.0, 1 - (1 - v) ** 1.7); sw = np.sin(np.pi * v) * G[:, 6]; x = G[:, 0] + (G[:, 2] - G[:, 0]) * e + sw * 0.5; y = G[:, 1] + (G[:, 3] - G[:, 1]) * e - np.abs(sw) * 0.9 - 5 * np.sin(np.pi * v) * home
        tone = np.clip(G[:, 7] - dark - (u > 0.75) * home, 0, 5).astype(int)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            q = (dx + dy == 0) | (G[:, 8] > 1) & (dark == 0); xi, yi = np.floor(x).astype(int) + dx, np.floor(y).astype(int) + dy; ok = q & (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H); f.a[yi[ok], xi[ok], :3] = RAMP[tone[ok]]; f.a[yi[ok], xi[ok], 3] = 255


def still(shape, x, foot, pose, deep=0.35, con=0.85, fog=(70, 56, 84), kind=None):
    """One of the fallen, on the whole sheet: the hero's own figure (men.npz) sunk into ash, foot on the row foot. pose: index or function of t; kind: a set of unarmed.npz; foot may be
    a function of t too (he gets up)."""
    H, W = shape
    def pic(t):
        im = (MEN["im"] if kind is None else BARE[kind])[pose(t) if callable(pose) else pose]; fx, fy = MEN["foot"]; h, w = im.shape[:2]; x0, y0 = int(round(x)) - fx, int(round(foot(t) if callable(foot) else foot)) - fy; rgb = np.zeros((H, W, 3)); on = np.zeros((H, W), bool)
        a, b, p, q = max(0, x0), min(W, x0 + w), max(0, y0), min(H, y0 + h)
        if a < b and p < q:
            part = im[p - y0:q - y0, a - x0:b - x0]; c = part[..., :3].astype(float); c = ashen(c) * 0.62 + c * 0.38; c = np.array(fog, float) * deep + c * con * (1 - deep) + 6; rgb[p:q, a:b] = c; on[p:q, a:b] = part[..., 3] > 0
        return rgb, on
    return pic


def stone(shape, im, on, x, y0):
    """A fixed picture (h x w) placed with its corner at x, y0."""
    x, y0 = int(round(x)), int(round(y0)); H, W = shape; rgb = np.zeros((H, W, 3)); o = np.zeros((H, W), bool); h, w = on.shape; a, b, p, q = max(0, x), min(W, x + w), max(0, y0), min(H, y0 + h); rgb[p:q, a:b] = im[p - y0:q - y0, a - x:b - x]; o[p:q, a:b] = on[p - y0:q - y0, a - x:b - x]
    return lambda t: (rgb, o)


def pool(shape, seed, x0, x1, gy, t0, t1, n=70):
    """Ash that lies and crawls along the floor while they stand."""
    r = np.random.default_rng(seed); P = [(r.uniform(x0, x1), r.uniform(-1, 4), r.uniform(-14, 14), r.uniform(0, 6.3), int(r.integers(1, 4)), r.uniform(0, 0.12)) for _ in range(n)]
    def draw(f, t):
        for x, y, v, p, tone, d in P:
            if t0 + d < t < t1 + d: xi, yi = int(x + v * (t - t0)), int(gy + y - 3 - 1.5 * math.sin(p + t * 6)); w = 2 + (tone < 3) * 2; f.a[max(0, yi):yi + 1 + (tone < 2), max(0, xi):xi + w] = (*RAMP[tone].astype(int), 255)
    return draw


def run(shape, bodies, src, dst, frames, Frame, floor=None, extra=None):
    """bodies from the back to the front; flakes over all of them."""
    H, W = shape; G = np.array([g for b in bodies for g in b.grains(src, dst)], float); out = []
    for i in range(frames):
        t = i / 60; f = Frame(W, H)
        for b in bodies: b.draw(f, t)
        if floor: floor(f, t)
        fly(f, G, t)
        if extra: extra(f, t)
        out.append(f)
    return out
