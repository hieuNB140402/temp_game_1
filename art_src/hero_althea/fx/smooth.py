"""Althea's effects at 60 steps a second (at 30 fps every second one shows). The kit draws a new picture every 83 ms; here every effect is built again from its own pieces:
magic circles, eclipse, stars, chains, trails and lightning are drawn by code at any moment; flames, moons, gems and cracks are the kit's pixels, carried or morphed between its keys.
Usage: python -I smooth.py <folder of the 12 fps sheets from make_fx.py> <out folder>"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tween import between, Part, parts, morph, paste, over, rings   # noqa: E402
from circle import circle, line, ell, band, VIO, ROSE   # noqa: E402
from scipy import ndimage as nd   # noqa: E402

STEP = 1000 / 60
GOLD, PALE, WHITE = (226, 171, 68), (255, 246, 200), (255, 255, 255)
CRIMSON = [(83, 9, 41), (141, 16, 66), (184, 25, 87), (225, 51, 118), (245, 84, 147), (252, 137, 185), (255, 195, 221), (255, 243, 249), (255, 255, 255)]
VIOLET = [(54, 13, 93), (95, 21, 157), (133, 32, 224), (157, 45, 241), (197, 79, 255), (230, 142, 255), (252, 219, 255), (255, 254, 249)]
DARK = [(11, 4, 22), (22, 10, 41), (53, 19, 89), (85, 24, 130), (121, 30, 147), (155, 35, 153), (191, 52, 162), (222, 76, 171), (245, 123, 194), (255, 178, 207), (255, 242, 248), (255, 255, 255)]


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(v):
    v = clamp(v)
    return v * v * (3 - 2 * v)


def keep(a, m):
    o = a.copy()
    o[~m] = 0
    return o


def lay(im, a, k=1.0, dx=0, dy=0):
    if k > 0:
        paste(im, a, dx, dy, k)


def sized(a, s, c):
    """The picture scaled by s round c (nearest)."""
    if np.min(s) <= 0.05:
        return np.zeros_like(a)
    h, w = a.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    sx, sy = (s, s) if np.isscalar(s) else s
    X, Y = np.floor((xs + 0.5 - c[0]) / sx + c[0]).astype(int), np.floor((ys + 0.5 - c[1]) / sy + c[1]).astype(int)
    ok = (X >= 0) & (Y >= 0) & (X < w) & (Y < h)
    o = np.zeros_like(a)
    o[ok] = a[Y[ok], X[ok]]
    return o


def star(im, x, y, n, col, k=1.0, diag=0.45, core=1):
    x, y = math.floor(x), math.floor(y)
    n = int(round(n))
    for i in range(n, 0, -1):
        f = i / max(1, n)
        q = np.array(WHITE) * (1 - f) + np.array(col) * f
        a = 255 * k * (1 - 0.35 * f)
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            line(im, x + dx, y + dy, x + dx, y + dy, (*q, a))
        if i <= n * diag:
            for dx, dy in ((i, i), (-i, i), (i, -i), (-i, -i)):
                line(im, x + dx, y + dy, x + dx, y + dy, (*q, a * 0.8))
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    over(im, np.abs(xx - x) + np.abs(yy - y) <= core, (*WHITE, 255 * k))


def spray(im, c, u, n, r0, r1, seed, col=(150, 125, 70), k=1.0, asp=1.0, ln=4):
    """n sparks flying out from c while u goes 0..1: a bright head and a short tail."""
    if not 0 <= u < 1:
        return
    rg = np.random.default_rng(seed)
    for i in range(n):
        d = 2 * math.pi * (i + rg.uniform(-0.35, 0.35)) / n
        v = rg.uniform(0.7, 1.15)
        r = r0 + (r1 - r0) * (1 - (1 - u) ** 1.7) * v
        l = ln * (1 - 0.6 * u) * rg.uniform(0.6, 1.1)
        cx, cy = math.cos(d), math.sin(d) * asp
        a = 230 * k * (1 - u) ** 0.8
        line(im, c[0] + cx * (r - l), c[1] + cy * (r - l), c[0] + cx * r, c[1] + cy * r, (*col, a * 0.7))
        line(im, c[0] + cx * r, c[1] + cy * r, c[0] + cx * r, c[1] + cy * r, (*PALE, a))


def chain(im, a, b, f=1.0, k=1.0, gap=6.0, hang=None):
    """A chain from a towards b, f of the way. hang(u) -> (dx, dy): how far it is off the straight line there (it sags, it swings)."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.hypot(*(b - a))
    d = (b - a) / L
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    n = int(L * f // gap)
    at = lambda i: a + d * gap * i + (np.array(hang(gap * i / L)) if hang else 0)
    for i in range(n + 1):
        p = np.floor(at(i))
        r = np.maximum(np.abs(xx - p[0]), np.abs(yy - p[1])) + 0.5 * np.minimum(np.abs(xx - p[0]), np.abs(yy - p[1]))
        over(im, (r <= 2.6) & (r > 0.9), (111, 58, 20, 255 * k))
        over(im, (xx == p[0] + 1) & (yy == p[1] - 1), (253, 216, 173, 255 * k))
        if i < n:
            q, q1 = at(i), at(i + 1)
            line(im, *(q + (q1 - q) / 6 + 0.5), *(q1 - (q1 - q) / 6 + 0.5), ((245, 210, 112) if i % 2 else GOLD) + (255 * k,))


def bolt(im, a, b, seed, wide=1, k=1.0, amp=5.0, col=(255, 190, 255), forks=1):
    """Lightning from a to b; a new seed is a new way."""
    rg = np.random.default_rng(seed)
    a, b = np.array(a, float), np.array(b, float)
    n = max(4, int(np.hypot(*(b - a)) / 9))
    nx = np.array([-(b - a)[1], (b - a)[0]]) / max(1e-6, np.hypot(*(b - a)))
    pts = [a + (b - a) * i / n + nx * (rg.uniform(-amp, amp) if 0 < i < n else 0) for i in range(n + 1)]
    ways = [(pts, wide)]
    for _ in range(forks):
        j = int(rg.integers(1, n))
        e = pts[j] + (b - a) / n * 1.6 + nx * rg.choice([-1, 1]) * rg.uniform(8, 14)
        ways.append(([pts[j], (pts[j] + e) / 2 + nx * rg.uniform(-3, 3), e], 0))
    for way, w in ways:
        for p, q in zip(way, way[1:]):
            for o in range(-w, w + 1):
                line(im, p[0] + o, p[1], q[0] + o, q[1], (*col, 255 * k))
        for p, q in zip(way, way[1:]):
            line(im, *p, *q, (*WHITE, 255 * k))


def trail(im, a, b, w, col, k=1.0):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = max(1e-6, np.hypot(*d))
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    px, py = xs + 0.5 - a[0], ys + 0.5 - a[1]
    t, s = (px * d[0] + py * d[1]) / L, np.abs(px * d[1] - py * d[0]) / L
    over(im, (t >= 0) & (t <= L) & (s <= w / 2), (*col, 255 * k))


def orb(im, x, y, r, ramp, rim=(255, 222, 255)):
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    d = np.hypot(xs + 0.5 - x, ys + 0.5 - y) / r
    n = len(ramp)
    for i, q in enumerate(ramp):
        over(im, (d <= 1 - 0.17) & (d >= i / n * 0.83) & (d < (i + 1) / n * 0.83 + 1e-3), (*q, 255))
    over(im, (d <= 1) & (d > 0.83), (*rim, 255))


def near(a, ramp, tol):
    """Pixels whose colour lies on the ramp."""
    p = a[..., :3].astype(float)
    best = np.full(a.shape[:2], 1e9)
    for u, v in zip(ramp, ramp[1:]):
        u, v = np.array(u, float), np.array(v, float)
        t = (((p - u) * (v - u)).sum(-1) / ((v - u) ** 2).sum()).clip(0, 1)[..., None]
        best = np.minimum(best, np.sqrt(((p - (u + (v - u) * t)) ** 2).sum(-1)))
    return (best < tol) & (a[..., 3] > 240)


def flame(a, ramp, base):
    """The flame alone: what lies over it (sparks, lightning, chains) is filled from its own shades."""
    m = near(a, ramp, 13)
    m[base:] = False
    m = nd.binary_opening(m, iterations=1) | (m & nd.binary_dilation(nd.binary_opening(m, iterations=1), iterations=2))
    lab, n = nd.label(nd.binary_closing(np.pad(m, 6), iterations=4)[6:-6, 6:-6], np.ones((3, 3)))
    big = lab == 1 + int(np.argmax([(lab == i).sum() for i in range(1, n + 1)]))
    big = nd.binary_fill_holes(big)
    idx = nd.distance_transform_edt(~(m & big), return_indices=True)[1]
    f = a[idx[0], idx[1]].copy()
    hole = big & ~m
    for _ in range(3):
        f[hole] = np.stack([nd.median_filter(f[..., q], 5) for q in range(4)], -1)[hole]
    f[..., 3] = 255
    return keep(f, big)


def play(ks, t, end=True, **o):
    """A list of (time, picture): the picture at t."""
    if t < ks[0][0]:
        return np.zeros_like(ks[0][1])
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t < t1:
            return between(a, b, (t - t0) / (t1 - t0), **o)
    t0, a = ks[-1]
    return between(a, None, clamp(t - t0), **o) if end else a.copy()


# ------------------------------------------------------------------ one builder per effect: f(keys, pivot) -> picture at t (in kit frames)
def burst(out=5.0, asp=1.0, reach=16.0, c=None, share=0.62, pop=0.4):
    def make(K, pv):
        ks = list(enumerate(K))
        return lambda t: play(ks, t, c=c or pv, out=out, asp=asp, reach=reach, share=share, pop=pop)
    return make


def loop(small=6, reach=12.0, pop=0.5):
    def make(K, pv):
        n = len(K)
        return lambda t: between(K[int(t) % n], K[(int(t) + 1) % n], t - int(t), small=small, reach=reach, pop=pop)
    return make


def grow(K, pv):
    return lambda t: sized(K[0], 0.45 + 0.55 * ease(t * 1.4), pv)


def born(K, pv):
    """A crystal growing out of a point of light: it takes the place of the spark it came from."""
    def at(t):
        u = clamp(t / max(1, len(K) - 1))
        im = sized(K[0], 0.12 + 0.88 * ease(u), pv)
        if u < 0.75:
            star(im, pv[0], pv[1], 9 * math.sin(math.pi * min(1, u / 0.75 + 0.15)), (125, 40, 215), diag=0.5)
        return im
    return at


def still(K, pv):
    return lambda t: K[min(int(t), len(K) - 1)].copy()


def mandala(K, pv):
    im0 = [np.zeros_like(k) for k in K]
    for i, q in enumerate(im0):
        circle(q, *pv, 25, 25, 18 * i)
    ex = [keep(k, (k[..., 3] > 236)) for k in K]

    def at(t):
        im = np.zeros_like(K[0])
        R = 32 * (0.55 + 0.45 * ease(t / 0.8))                # a quarter bigger than the kit's (the owner, 2026-12-22)
        circle(im, *pv, R, R, 18 * t, VIO, clamp(0.3 + t) * clamp((12 - t) / 1.2))
        if t >= 4:                                           # the glints at the end (the wave's cut edge in the kit's frame 2 is left out)
            lay(im, play([(7.5, np.zeros_like(K[0]))] + [(i, ex[i]) for i in range(8, 12)], t, reach=9, pop=0.3))
        return im
    return at


def sov_moon(K, pv):
    moon = keep(K[0], (K[0][..., 3] > 200) & (np.mgrid[0:105, 0:81][1] > 14))
    ys, xs = np.mgrid[0:105, 0:81]
    d = np.hypot(xs + 0.5 - pv[0], ys + 0.5 - pv[1] + 2)
    moon = keep(K[0], (d > 28.5) & (K[0][..., 3] > 45))

    def at(t):
        im = np.zeros_like(moon)
        circle(im, pv[0], pv[1] - 2, 23, 23, 18 * t, dict(VIO, a=192), clamp(0.35 + t))
        s = 0.8 + 0.2 * ease(t / 0.9)
        lay(im, sized(moon, s, (pv[0], pv[1] - 2)), clamp(0.4 + t))
        return im
    return at


def aegis(K, pv):
    gem = parts(keep(K[3], (K[3][..., 3] > 245)))
    gem = max(gem, key=lambda p: p.n)
    lines = [keep(k, np.zeros(k.shape[:2], bool)) for k in K]
    moon = []
    for i in range(6, 10):
        m = K[i].copy()
        ys, xs = np.mgrid[0:101, 0:101]
        row = max(range(101), key=lambda y: (m[y, 24:58, 3] > 120).sum())
        bar = keep(m, (ys >= row) & (ys <= row))
        m[row] = np.where((m[row - 1][..., 3:] > 0) & (m[row + 1][..., 3:] > 0), m[row - 1], 0)
        m[(xs < 54)] = 0
        moon.append(m)
        lines[i] = (row, bar)
    rows = [lines[i][0] for i in range(6, 10)]
    bar = lines[7][1][rows[1]]

    def at(t):
        im = np.zeros_like(K[0])
        if t < 2.4:
            k = clamp(t * 2 + 0.3) * clamp((2.4 - t) / 0.5)
            s = 0.75 + 0.25 * ease(t)
            circle(im, 46, 82.5, 25 * s, 8 * s, 150 + 18 * t, VIO, k)
            star(im, 24, 32, (7 + 6 * ease(t / 1.2)) * clamp((2.3 - t) / 0.7), (125, 40, 215), diag=0.5)
        if 1.7 < t < 6.3:
            k = clamp((t - 1.7) / 0.5) * clamp((6.3 - t) / 0.5)
            r = 0.5 + 0.5 * ease((t - 1.7) / 0.6) + 0.35 * ease((t - 5.7) / 0.6)
            band(im, 50, 51.5, 27 * r, 9 * r, 2, (112, 96, 60, 200 * k), 1.4)
            for j in sorted(range(3), key=lambda j: math.sin(math.radians(120 * j + 33 * t))):
                d = math.radians(120 * j + 33 * t)
                paste(im, gem.sp, 50 + 26 * r * math.cos(d) - gem.sp.shape[1] / 2, 51.5 + 9 * r * math.sin(d) - gem.sp.shape[0] / 2, k)
        if t > 5.5:
            i = clamp(t - 6, 0, 3)
            j = int(i)
            q = between(moon[j], moon[min(3, j + 1)], i - j, small=0)
            k = ease((t - 5.5) / 0.5) * clamp((10 - t) / 0.9)
            lay(im, sized(q, 0.85 + 0.15 * ease((t - 5.5) / 0.6), pv), k)
            y = int(round(np.interp(t, range(6, 10), rows) if t <= 9 else rows[-1] + (t - 9) * 6))
            if t >= 6 and y < 100:
                b = np.zeros_like(im)
                b[y] = bar
                lay(im, b, clamp((10 - t) / 0.6))
                for q in range(5):
                    x = 30 + q * 11
                    yy = y - 6 - (q * 7 + t * 9) % 18
                    line(im, x, yy, x, yy, (200, 200, 200, 170 * k))
        return im
    return at


def whip(K, pv):
    xs, ys = np.mgrid[0:K[0].shape[0], 0:K[0].shape[1]][1], np.mgrid[0:K[0].shape[0], 0:K[0].shape[1]][0]
    body, mid = [], []
    for k in K:
        P = max(parts(keep(k, k[..., 3] > 90)), key=lambda q: q.n)
        m = np.zeros(k.shape[:2], bool)
        m[P.y:P.y + P.sp.shape[0], P.x:P.x + P.sp.shape[1]] = P.sp[..., 3] > 0
        m = nd.binary_opening(m, iterations=1)
        lab, n = nd.label(m)
        m = lab == 1 + int(np.argmax([(lab == i).sum() for i in range(1, n + 1)]))
        c = np.array([ys[:, x][m[:, x]].mean() if m[:, x].any() else np.nan for x in range(k.shape[1])])
        i = np.arange(len(c))
        c = nd.gaussian_filter1d(np.interp(i, i[~np.isnan(c)], c[~np.isnan(c)]), 2)
        body.append(keep(k, m))
        mid.append(c)
    W = K[0].shape[1]

    def at(t):                                              # one lash whose wave runs on from the first drawing to the second
        im = np.zeros_like(K[0])
        u = 0.5 - 0.5 * math.cos(math.pi * clamp(t / 1.6))
        src, own = (body[0], 0) if u < 0.5 else (body[1], 1)
        want = mid[0] * (1 - u) + mid[1] * u
        for x in range(W):
            d = int(round(want[x] - mid[own][x]))
            im[:, x] = np.roll(src[:, x], d, 0)
        x = xs / W
        im[x > 0.4 + t * 1.5] = 0
        if t > 1:
            im[nd.distance_transform_edt(im[..., 3] > 0) <= 3.0 * (t - 1) ** 1.6] = 0
            im[x < (t - 1.1) * 1.0] = 0
        tip = W * min(0.86, 0.4 + t * 1.5)
        if t > 0.3:
            y = want[int(tip)]
            star(im, tip, y, 9 * clamp((2 - t) / 1.2), (235, 120, 220), clamp((2 - t) / 0.5), diag=0.4)
            spray(im, (tip, y), (t - 0.3) / 1.7, 8, 5, 20, 3, col=(200, 90, 140))
        return im
    return at


def lash_wave(K, pv):
    c = keep(K[2], K[2][..., 3] > 165)
    xs = np.mgrid[0:85, 0:103][1]
    c[xs < 44] = 0
    lab, n = nd.label(c[..., 3] > 0, np.ones((3, 3)))
    for i in range(1, n + 1):
        if (lab == i).sum() < 60:
            c[lab == i] = 0
    ks = [(i, K[i]) for i in (3, 4, 5)]

    def at(t):
        im = np.zeros_like(K[0])
        if t < 3:
            circle(im, 60.5, 42.5, 24 * (0.8 + 0.2 * ease(t)), 24 * (0.8 + 0.2 * ease(t)), 18 * t, ROSE | dict(fill=(60, 20, 45, 60)), clamp(0.5 + t) * clamp((3 - t) / 2.2))
            lay(im, c, clamp((3.1 - t) / 0.8), int(round(-16 * (2 - t))))
            spray(im, (60.5, 42.5), t / 2.2, 9, 20, 44, 4)
        if t > 2.3:
            lay(im, play([(2.3, sized(K[3], 0.5, pv)), *ks], max(t, 2.3), c=pv, out=6), clamp((t - 2.3) / 0.6))
        return im
    return at


def moonmark(K, pv):
    gem = keep(K[3], ell(K[3].shape, pv[0], pv[1], 5.5, 7.5) & (K[3][..., 3] > 200))
    arc = keep(K[3], (np.mgrid[0:61, 0:69][1] < 38) & ~ell(K[3].shape, pv[0], pv[1], 9, 9) & (K[3][..., 3] > 60))
    big = keep(K[1], (K[1][..., 3] > 240) & (np.mgrid[0:61, 0:69][1] < 28))

    def at(t):
        im = np.zeros_like(K[0])
        if t < 1.25:
            lay(im, between(K[0], None, clamp(t), small=0), clamp(1.2 - t), int(-8 * ease(t)))
        k = clamp((t - 0.55) / 0.45) * clamp((3.3 - t) / 0.7)
        if k > 0:
            s = 0.6 + 0.4 * ease((t - 0.55) / 0.5) - 0.3 * ease((t - 2.6) / 0.7)
            circle(im, *pv, 20.5 * s, 20.5 * s, 30 + 18 * t, VIO | dict(a=235), k)
            lay(im, sized(big, s, pv), k)
            star(im, *pv, 19 * s * (0.8 + 0.2 * math.cos(t * 5)), GOLD, k, diag=0.6)
        k = clamp((t - 2.4) / 0.6) * clamp((7 - t) / 3.4)
        if k > 0:
            lay(im, arc, k, int(round(-1.5 * max(0, t - 5))))
            spray(im, pv, (t - 2.6) / 3, 6, 12, 26, 9, k=0.9)
        if t > 0.7:
            lay(im, gem, clamp((t - 0.7) / 0.3) * clamp((7 - t) / 2.5), 0, int(round(-1.2 * math.sin(max(0, t - 3) * 1.4))))
        return im
    return at


def shackle(K, pv):
    """The chains hang and swing (the owner, 2026-12-22): slack while they climb, bowed to her side when she pulls (4.4), ringing on until they break."""
    def swing(t, side):
        jolt = clamp((t - 4.3) / 0.35) * math.exp(-0.45 * max(0, t - 4.65))
        sag = 4.0 + 7.0 * (1 - ease((t - 4.0) / 0.7)) + 0.8 * math.sin(1.7 * t + side)
        sx = 1.6 * math.sin(1.5 * t + side * 1.4) * (1 - 0.5 * clamp(t - 4.3)) - 3.6 * jolt * math.cos(1.8 * (t - 4.5))
        rip = 0.7 + 0.8 * jolt
        return lambda u: (sx * math.sin(math.pi * u) + rip * math.sin(math.tau * u * 1.5 - 1.8 * t), sag * math.sin(math.pi * u) + 0.8 * rip * math.sin(math.tau * u * 1.5 - 1.8 * t + side))

    fl = [keep(K[i], near(K[i], VIOLET, 60) & (np.mgrid[0:79, 0:81][0] < 63)) for i in range(3)]

    def at(t):
        im = np.zeros_like(K[0])
        k = clamp(0.35 + t) * clamp((7.4 - t) / 0.8)
        s = 0.68 + 0.32 * ease(t / 2)
        circle(im, 40, 61, 29 * s, 9.6 * s, 18 * t, ROSE, k)
        if t < 3.2:
            lay(im, play([(i, fl[i]) for i in range(3)], min(t, 2.0), reach=14, small=4), clamp((3.2 - t) / 1.0))
        if t > 1.9:
            f = ease((t - 1.9) / 2.0)
            q = clamp((8 - t) / 0.45)
            for j, (a, b) in enumerate((((14, 62), (66, 13)), ((66, 62), (14, 13)))):
                chain(im, a, b, f, q, hang=swing(t, j))
        if 4.4 < t < 7.2:
            hg = swing(t, 1)                                 # the lightning runs along the hanging chain, not beside it
            for j, (u0, u1) in enumerate(((1.0, 0.06), (0.1, 0.5))):
                rg = np.random.default_rng(31 * int(t * 5 / 2) + j)
                us = np.linspace(u0, u1, 8 if j == 0 else 4)
                ps = [np.array((66 - 52 * u, 62 - 49 * u)) + hg(u) + rg.uniform(-1.6, 1.6, 2) for u in us]
                for p, r in zip(ps, ps[1:]):
                    line(im, *p, *r, (255, 190, 235, 255 * clamp((7.2 - t) / 0.6)))
        if t > 4.1:
            o0, o1 = swing(t, 0)(0.5), swing(t, 1)(0.5)
            star(im, 40 + (o0[0] + o1[0]) / 2, 38 + (o0[1] + o1[1]) / 2, 6 + 13 * ease((t - 4.1) / 0.8) + 9 * ease((t - 6.3) / 0.7) - 14 * ease((t - 7.3) / 0.7), GOLD, clamp((8 - t) / 0.4), diag=0.6, core=2)
        return im
    return at


def mend(front):
    """Crimson Mend (the owner, 2026-12-22: "Giữ hình, đổi sang đỏ thẫm"): the circle, the shell and the glints in crimson and gold. The ring climbs from
    her feet; what passes in front of her is one sheet and fades out at her breast, what passes behind her (over her head too) is the other."""
    pal = VIO | dict(gold=(190, 142, 62), ring=(178, 34, 78), star=(222, 80, 118), hub=(255, 196, 206), fill=(96, 10, 34, 70))
    amp = [25, 100, 163, 210, 236, 236, 212, 166, 103, 30, 0]

    def make(K, pv):
        ys = np.mgrid[0:K[0].shape[0], 0:K[0].shape[1]][0]

        def half(im, cy, draw):
            q = np.zeros_like(im)
            draw(q)
            q[(ys < cy) if front else (ys >= cy)] = 0
            lay(im, q)

        def at(t):
            im = np.zeros_like(K[0])
            k = np.interp(t, range(11), amp) / 236
            if not front:
                circle(im, 52.5, 87, 23, 7, 18 * t, pal, k)
                if t > 3.2:                                 # the shell that opens
                    r = 14 + (t - 3.2) * 4.2
                    band(im, 52.5, 54, min(35, r), min(39, 23 + (t - 3.2) * 3.2), 2, (214, 66, 104, 190 * k * clamp((9 - t) / 5)))
            for q in (0, 1):                                # two ribbons climb round her
                for j in range(90):
                    u = j / 89
                    if u > clamp(t / 4):
                        break
                    d = u * 9.4 + t * 0.9 + q * math.pi
                    if (math.sin(d) > 0) != front or (front and u > 0.5):
                        continue
                    x, y = 52.5 + 18 * math.cos(d), 86 - 70 * u + 3 * math.sin(d)
                    line(im, x, y, x, y, (*((236, 84, 126) if j % 3 else (232, 180, 87)), 215 * k * (1 if front else 0.7)))
            yy = 86 - 7.6 * max(0, t - 0.6)
            dim = k * (clamp((yy - 50) / 9) if front else 1)
            if yy > 6 and dim > 0:
                half(im, yy, lambda q: (band(q, 52.5, yy, 23.5, 7.5, 3, (206, 40, 84, 225 * dim), 2), band(q, 52.5, yy, 20.5, 5.5, 2, (255, 214, 214, 240 * dim), 1)))
            for j in range(9):                              # healing glints rise
                u = (t / 5.5 + j / 9) % 1
                d = j * 2.4 + t * 0.5
                if (j % 2 == 0) != front:
                    continue
                star(im, 52.5 + 21 * math.cos(d), 80 - 62 * u, 3.6 * math.sin(math.pi * u) + 0.6, (245, 84, 130) if j % 3 else GOLD, k * math.sin(math.pi * u) ** 0.5, diag=0, core=1)
            return im
        return at
    return make


def spike(d, a, tip, w):
    """A thorn on the ImageDraw d: its foot w wide at a, its point at tip."""
    a, tip = np.array(a, float), np.array(tip, float)
    n = tip - a
    n = np.array((-n[1], n[0])) / (np.hypot(*n) + 1e-6) * w / 2
    d.polygon([tuple(a + n), tuple(tip), tuple(a - n)], fill=1)


def thorn_paint(im, m, k=1.0, vein=None):
    """A mask as a black thorn: crimson edge, a pink light on the edges that look up and left."""
    if not m.any():
        return
    p = np.pad(m, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    rim = near & ~m
    lit = rim & (p[2:, 1:-1] | p[1:-1, 2:]) & ~p[:-2, 1:-1] & ~p[1:-1, :-2]
    over(im, m, (13, 5, 22, 255 * k))
    over(im, rim, (196, 26, 78, 255 * k))
    over(im, lit, (240, 96, 146, 255 * k))
    if vein is not None:
        over(im, m & vein, (225, 51, 118, 255 * k))


def thorn_rift(K, pv):
    """Rift Execution's figure ("Hiệu ứng gai góc hơn", the owner, 2026-12-22): the tears bristle with thorns, the cross cut is barbed, the burst is a
    ring of spikes with splinters thrown out. The crescent and the charm that cross between the tears are the kit's own (cracks)."""
    from PIL import Image, ImageDraw
    H, W = K[0].shape[:2]
    old = cracks(K, pv, True)
    C = np.array((58.5, 55.5))
    tears = []
    for j, (cx, cy) in enumerate(((29, 27), (88, 27), (29, 84), (88, 84))):
        g = np.random.default_rng(40 + j)
        ys = np.linspace(-16, 16, 8)
        xs = np.array([0, 3.2, -2.6, 2.8, -3.0, 2.4, -2.4, 0]) * (1 if j in (0, 3) else -1) + g.uniform(-0.8, 0.8, 8)
        ws = np.array([0, 2.4, 3.6, 4.2, 4.4, 3.4, 2.2, 0])
        th = [(q, s, g.uniform(8, 11) if q in (2, 5) else g.uniform(4, 6.5), (q - 3.5) * 0.42 + g.uniform(-0.15, 0.15), g.uniform(0, 6)) for q in range(1, 7) for s in (-1, 1) if q in (2, 5) or (q + (s > 0)) % 2]
        tears.append((cx, cy, xs, ys, ws, th))
    g = np.random.default_rng(5)
    barbs = [(u, side, g.uniform(5, 10)) for u in np.arange(0.1, 0.95, 0.085) for side in (-1, 1)]
    N = 15
    ang = np.arange(N) / N * math.tau + g.uniform(-0.09, 0.09, N)
    big = np.where(np.arange(N) % 3 == 0, 1.0, g.uniform(0.5, 0.78, N))
    shards = [(g.uniform(0, math.tau), g.uniform(20, 47), g.uniform(4, 8), g.uniform(-3, 3)) for _ in range(13)]

    def mask():
        q = Image.new("L", (W, H), 0)
        return q, ImageDraw.Draw(q)

    def at(t):
        im = np.zeros_like(K[0])
        op = ease(t / 1.0) if t < 1 else 1.0 if t < 10 else 1 - ease((t - 10) / 1.7)
        hit = math.exp(-1.6 * (t - 5.9)) if t >= 5.9 else 0
        q, d = mask()
        v, dv = mask()
        for cx, cy, xs, ys, ws, th in tears:
            if op < 0.03:
                continue
            P = np.stack([cx + xs, cy + ys * (0.35 + 0.65 * op)], 1)
            wd = ws * op
            d.polygon([(x - w, y) for (x, y), w in zip(P, wd)] + [(x + w, y) for (x, y), w in zip(P[::-1], wd[::-1])], fill=1)
            dv.line([tuple(p) for p in P[1:-1]], fill=1)
            grow = ease((t - 0.35) / 1.1) * op
            for i, s, ln, tilt, ph in th:                    # the thorns push out, twitch, and start when the cut falls
                ln = ln * grow * (1 + 0.14 * math.sin(2.3 * t + ph) + 0.45 * hit)
                if ln > 1.5:
                    spike(d, P[i], P[i] + np.array((s * ln, ln * tilt)) + (s * wd[i] * 0.6, 0), 3.4)
        thorn_paint(im, np.asarray(q) > 0, 1.0, np.asarray(v) > 0 if int(t * 3) % 2 else None)
        lay(im, old(t))
        if t >= 6.6:                                         # the burst: a ring of spikes, then splinters
            u = clamp((t - 6.6) / 3.9)
            e = 1 - (1 - u) ** 2.4
            thick = 0.8 * (1 - clamp((t - 7.1) / 2.6))
            r1 = 12 + 20 * e
            r0 = r1 - 4.5 + 11 * clamp((t - 7.1) / 2.0)      # the ring breaks up into single thorns
            if thick > 0.04:
                q, d = mask()
                pts = []
                for a, b in zip(ang, big):
                    n = math.pi / N
                    tip = r1 + (6 + 14 * b) * (0.3 + 0.7 * thick)
                    pts += [C + tip * np.array((math.cos(a), math.sin(a))), C + r1 * np.array((math.cos(a + n), math.sin(a + n)))]
                d.polygon([tuple(p) for p in pts], fill=1)
                hole = [C + (r0 - (4.5 * thick + 0.5) * (i % 2)) * np.array((math.cos(i * math.pi / N), math.sin(i * math.pi / N))) for i in range(2 * N)]
                d.polygon([tuple(p) for p in hole], fill=0)
                m = np.asarray(q) > 0
                z = np.zeros_like(im)
                thorn_paint(z, m)
                if t < 7.3:                                  # white hot at first
                    over(z, m, (255, 236, 244, 255 * clamp((7.3 - t) / 0.35)))
                lay(im, z)
            for a, far, ln, spin in shards:
                w = clamp((t - 6.7) / 3.6)
                if 0 < w < 1:
                    p = C + (8 + far * (1 - (1 - w) ** 2)) * np.array((math.cos(a), math.sin(a)))
                    h = a + spin * w
                    q, d = mask()
                    dr = np.array((math.cos(h), math.sin(h))) * ln * (1 - w) ** 0.6
                    spike(d, p - dr * 0.4, p + dr, 3.4 * (1 - w) + 0.8)
                    thorn_paint(im, np.asarray(q) > 0)
        if 5.7 <= t < 8.3:                                   # the cross cut, barbed
            f, live = ease((t - 5.7) / 0.35), 1 - ease((t - 6.8) / 1.6)
            out = ease((t - 5.9) / 0.5) * live
            for s in (1, -1):
                a = np.array((58.5 - 32 * s, 23.5))
                b = np.array((58.5 + 32 * s, 87.5))
                n = (b - a) / np.hypot(*(b - a))
                r = np.array((-n[1], n[0]))
                q, d = mask()
                e = a + (b - a) * f
                w = 3.4 * live
                mid = (a + e) / 2
                d.polygon([tuple(a), tuple(mid + r * w), tuple(e), tuple(mid - r * w)], fill=1)
                for u, side, ln in barbs:
                    if u < f and ln * out > 1.2:
                        p = a + (b - a) * u
                        toward = -1 if u < 0.5 else 1        # they point out from the crossing
                        spike(d, p, p + r * side * ln * out * 0.8 + n * toward * ln * out * 0.75, 4.0)
                thorn_paint(im, np.asarray(q) > 0)
                if live > 0.35:
                    trail(im, a, e, 2.6 * live, (252, 137, 185), 1.0)
                    trail(im, a, e, 1.4, WHITE, 1.0)
            k = clamp((9 - t) / 2.4)
            star(im, *C, (10 + 14 * k) * f, (255, 205, 222), k ** 0.5, diag=0.55, core=2 if t < 8 else 1)
        if t >= 6.6:
            spray(im, tuple(C), (t - 6.7) / 3.2, 12, 16, 50, 12)
        return im
    return at


def cracks(K, pv, flights=False):
    """flights: only the crescent and the charm that cross between the tears."""
    base = K[1]
    P0, P1 = parts(K[0]), parts(K[1])
    pair = [(min(P0, key=lambda p: np.hypot(*(p.c - q.c))), q) for q in P1]
    P0, P1 = (parts(keep(K[i], K[i][..., 3] > 200)) for i in (0, 1))
    pair = [(min(P0, key=lambda p: np.hypot(*(p.c - q.c))), q) for q in P1 if q.n > 30]
    same = (np.abs(K[3].astype(int) - base).max(-1) < 10) & (base[..., 3] > 6)
    rest = {3: keep(K[3], ~same)}
    g = keep(K[5], ell(base.shape, 62, 58, 7, 9.5) & (K[5][..., 3] > 240))
    gem = max(parts(g), key=lambda p: p.n)
    deep = sized(keep(K[1], ell(base.shape, 34, 28, 14, 17) & (K[1][..., 3] > 200)), 1, pv)
    deep = np.roll(deep, (27, 24), (0, 1))
    cr = max([p for p in parts(rest[3]) if p.c[0] < 62], key=lambda p: p.n)

    def at(t):
        im = np.zeros_like(base)
        for p, q in () if flights else pair:
            if t < 1:
                morph(im, p, q, ease(t))
            elif t < 10:
                paste(im, q.sp, q.x, q.y)
            else:
                morph(im, q, p, ease(t - 10), clamp((12 - t) / 0.5))
        if 1.4 < t < 5.2:                                   # the crescent flies to the lower right, the charm back to the upper left
            x, y = 51.8 + 9.4 * (t - 3), 47.6 + 9.6 * (t - 3)
            trail(im, (x - 22, y - 22), (x - 4, y - 4), 1.2, (150, 145, 135), 0.6)
            m = keep(cr.sp, np.ones(cr.sp.shape[:2], bool))
            paste(im, m, x - m.shape[1] / 2, y - m.shape[0] / 2, clamp((5.2 - t) / 0.4))
        if 2.4 < t < 6:
            x, y = 62 - 9.2 * (t - 5), 58 - 8.4 * (t - 5)
            trail(im, (x + 4, y + 4), (x + 22, y + 22), 1.2, (150, 145, 135), 0.6)
            paste(im, gem.sp, x - gem.sp.shape[1] / 2, y - gem.sp.shape[0] / 2)
        if flights:
            return im
        if 5.7 <= t < 7.4:                                  # the cross cut
            f, k = ease((t - 5.7) / 0.35), clamp((7.4 - t) / 0.6)
            w = 5.5 * clamp((7.5 - t) / 1.2)
            for s in (1, -1):
                a, b = np.array((58.5 - 30 * s, 25.5)), np.array((58.5 + 30 * s, 85.5))
                e = a + (b - a) * f
                trail(im, a, e, w, (178, 140, 178), 0.95 * k)
                trail(im, a, e, max(1, w * 0.4), WHITE, k)
            star(im, 58, 55, 22 * f, GOLD, k, diag=0, core=3)
        if t >= 6.6:
            c, k = (58.5, 55.5), clamp((11 - t) / 4.4)
            r = 10 + 21 * (1 - (1 - clamp((t - 6.6) / 4.4)) ** 1.6) + 5 * (t - 6.6)
            z = np.zeros_like(im)
            lay(z, sized(deep, (1.0, 0.5 + 1.0 * ease((t - 6.6) / 0.5)), c), clamp((9.4 - t) / 1.6))
            ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
            over(z, ell(im.shape, *c, r * 0.72, r * 0.72) & ((xs + ys) % 2 == 0), (190, 150, 95, 170 * k ** 1.5))
            band(z, *c, r, r, 1.5 + 4 * k, (205, 200, 190, 244 * k), None)
            band(z, *c, r * 0.76, r * 0.76, 1 + 2 * k, (200, 165, 205, 235 * k), None)
            star(z, *c, 10 + 12 * k, GOLD, k ** 0.6, diag=0.6, core=2 if t < 8 else 1)
            lay(im, z)
            spray(im, (58.5, 55.5), (t - 6.7) / 3.2, 12, 16, 50, 12)
        return im
    return at


def flame_tail(im, head, foot, w, ramp, t, k=1.0, seed=0, embers=9, sway=0.28):
    """What a falling star drags behind it: a tongue of flame from its head to its foot (the far end), wide and hot at the head, licking and thin at the end,
    embers shaken off. ramp: dark .. light."""
    a, b = np.array(head, float), np.array(foot, float)
    d = b - a
    L = np.hypot(*d)
    if L < 2 or k <= 0:
        return
    d /= L
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    px, py = xs + 0.5 - a[0], ys + 0.5 - a[1]
    u = (px * d[0] + py * d[1]) / L
    s = px * -d[1] + py * d[0]
    s = s + sway * w * u * np.sin(u * L * 0.24 - 5.2 * t + seed)
    lick = 1 + 0.32 * np.sin(u * L * 0.55 - 8.0 * t + seed * 1.7) * np.where(s > 0, 1, -1)
    half = w / 2 * np.clip(1 - u, 0, 1) ** 0.75 * np.where(u > 0.12, lick, 1)
    v = np.where((u >= 0) & (u <= 1) & (half > 0.35), 1 - np.abs(s) / np.maximum(half, 0.4) - 0.42 * u, -1)
    v = np.where(u < 0, 1 - np.hypot(px, py) / (w / 2), v)              # a round head
    n = len(ramp)
    for j, c in enumerate(ramp):
        over(im, v > -0.36 + j * 1.12 / n, (*c, 255 * k))
    rg = np.random.default_rng(seed + 90)
    for _ in range(embers):
        q, side, ph = rg.uniform(0.25, 1.05), rg.uniform(-1, 1), rg.uniform(0, 1)
        f = (t * 0.9 + ph) % 1
        p = a + d * L * min(1.1, q + 0.18 * f) + np.array((-d[1], d[0])) * side * w * (0.4 + 0.7 * f)
        if f < 0.8:
            line(im, *p, *p, (*ramp[-1 - int(f * (n - 1))], 255 * k))


def rock(im, x, y, r, turn, seed=0, k=1.0):
    """A tumbling lump of night-dark stone with light in its cracks."""
    rg = np.random.default_rng(seed)
    ph = rg.uniform(0, math.tau, 4)
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    px, py = xs + 0.5 - x, ys + 0.5 - y
    c, s = math.cos(turn), math.sin(turn)
    qx, qy = (px * c + py * s) / r, (-px * s + py * c) / r
    th, d = np.arctan2(qy, qx), np.hypot(qx, qy)
    edge = 0.88 + 0.08 * np.sin(2 * th + ph[0]) + 0.07 * np.sin(3 * th + ph[1]) + 0.06 * np.sin(5 * th + ph[2])
    m = d < edge
    lum = 0.5 - 0.42 * (px * 0.55 + py * 0.8) / r + 0.13 * np.sin(5.1 * qx + ph[3]) * np.sin(4.3 * qy + ph[0])
    for _ in range(4):                                      # craters
        a, q, w = rg.uniform(0, math.tau), rg.uniform(0.15, 0.62), rg.uniform(0.14, 0.27)
        h = np.hypot(qx - q * math.cos(a), qy - q * math.sin(a))
        lum = np.where(h < w, lum - 0.26, np.where(h < w + 0.1, lum + 0.12, lum))
    for lo, col in ((-9, (24, 14, 34)), (0.3, (48, 33, 60)), (0.52, (79, 59, 92)), (0.74, (124, 100, 138))):
        over(im, m & (lum > lo), (*col, 255 * k))
    w = 0.75 / r
    for j in range(3):                                      # the cracks burn
        a = ph[1] + j * 2.1
        ox, oy = 0.18 * math.cos(a), 0.18 * math.sin(a)
        f = (qx - ox) * math.cos(a) + (qy - oy) * math.sin(a)
        g = np.abs(-(qx - ox) * math.sin(a) + (qy - oy) * math.cos(a) + 0.1 * np.sin(9 * f + j))
        over(im, m & (f > 0) & (f < 0.75) & (g < w), (230, 142, 255, 255 * k))
        over(im, m & (f > 0) & (f < 0.3) & (g < w), (255, 236, 252, 255 * k))
    over(im, m & (d > edge - 1.5 / r) & (py > 0.25 * r), (197, 79, 255, 255 * k))      # hot where it cuts the air


def meteor(im, x, y, r, foot, t, seed=0, k=1.0, embers=9):
    """The rock in its violet aura: thin and hot where it cuts the air, streaming back over the stone into three tongues of flame."""
    T = [(54, 13, 93), (95, 21, 157), (133, 32, 224), (157, 45, 241), (197, 79, 255), (230, 142, 255), (252, 219, 255)]
    head, foot = np.array((x, y), float), np.array(foot, float)
    d = foot - head
    L = np.hypot(*d)
    d = d / L if L > 0.5 else np.array((0.0, -1.0))
    side = np.array((-d[1], d[0]))
    for q, ln in ((-1, 0.62), (1, 0.7)):
        flame_tail(im, head + side * q * r * 0.72 + d * r * 0.2, head + side * q * r * 0.5 + d * max(L * ln, r * 0.8), r * 1.1, T[:-1], t + q, k, seed + q, 3, 0.2)
    flame_tail(im, head + d * r * 0.3, foot, 1.9 * r, T, t, k, seed, embers, 0.13)
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    px, py = xs + 0.5 - x, ys + 0.5 - y
    th, D = np.arctan2(py, px), np.hypot(px, py) + 1e-6
    back = (px * d[0] + py * d[1]) / D                       # 1 behind it, -1 in front
    rag = 1 + 0.3 * np.sin(7 * th + 3.1 * t + seed) + 0.2 * np.sin(12 * th - 4.3 * t)
    for w, col in ((3.4, (95, 21, 157)), (2.4, (157, 45, 241)), (1.5, (230, 142, 255))):
        over(im, D < r * 0.93 + w * (0.62 + 0.14 * r * np.clip(back, 0, 1)) * rag, (*col, 255 * k))
    rock(im, x, y, r, 0.45 * t + seed, seed, k)


def moon_shard(K, pv):
    """One more meteor for each Moonwick (a loop: the game carries it down)."""
    def at(t):
        im = np.zeros_like(K[0])
        meteor(im, 33, 31, 7.0, (4, 4), t * 12, seed=3, embers=7)
        return im
    return at


def judgement(K, pv):
    """Three circles high in the sky (PADTOP), a meteor out of each: left, right, then the great one from the middle (the owner, 2026-12-22)."""
    G = PADTOP['judgement']
    # lands at x, y; leaves its circle at fx, fy; lands at kit frame `hit`, falls for `way` frames; its size; the size of its burst
    beats = ((40, 91 + G, 25, 14, 3.0, 2.1, 9.0, 15), (61, 91 + G, 74, 16, 5.0, 2.1, 9.0, 15), (50.5, 88 + G, 50, 12, 8.0, 2.9, 17.0, 25))
    chips = [[(rg.uniform(-1, 1), rg.uniform(0.55, 1.2), rg.uniform(1.4, 3.0), rg.uniform(0, 6)) for _ in range(8 if n < 2 else 15)] for n, rg in enumerate(map(np.random.default_rng, (61, 62, 63)))]

    def at(t):
        im = np.zeros_like(K[0])
        k = clamp(0.3 + 1.2 * t) * clamp((14 - t) / 1.2)
        for cx, cy, o in ((24.8, 13.8, 0), (74, 15.8, 40), (49.8, 11.6, 20)):
            s = 0.6 + 0.4 * ease(t / 0.8)
            circle(im, cx + 0.2, cy + 0.4, 13.4 * s, 5 * s, o + 18 * t, VIO | dict(ring=(200, 150, 195), hub=(172, 165, 158)), k)
        for n, (x, y, fx, fy, hit, way, r, big) in enumerate(beats):
            go = hit - way
            if go < t < hit + 0.12:                         # it comes out of its circle and falls
                u = clamp((t - go) / way) ** 1.45
                px, py = fx + (x - fx) * u, fy + (y - r * 0.5 - fy) * u
                tail = max(0.0, u - (0.5 if n < 2 else 0.62))
                meteor(im, px, py, r * (0.35 + 0.65 * ease((t - go) / 0.6)), (fx + (x - fx) * tail, fy + (y - fy) * tail), t * 1.6, seed=n + 1, embers=8 if n < 2 else 16)
            u = (t - hit) / (2.2 if n < 2 else 3.0)
            if 0 <= u < 1:                                  # and breaks
                R = big * (0.55 + 1.05 * (1 - (1 - u) ** 2)) * (1 if n < 2 else 0.95)
                band(im, x, y + 4, min(R, 49), min(R, 49) * 0.36, 3 * (1 - 0.5 * u), (190, 130, 235, 235 * (1 - u) ** 1.1), 2)
                rg = np.random.default_rng(70 + n)
                for q in range(9 if n < 2 else 15):         # tongues of violet fire thrown up from the stone
                    a = -math.pi * (0.08 + 0.84 * (q + rg.uniform(0.2, 0.8)) / (9 if n < 2 else 15))
                    ln = big * rg.uniform(0.8, 1.7) * math.sin(math.pi * min(1, 0.25 + u)) * (1 - u) ** 0.4
                    b = (x + 0.35 * big * math.cos(a), y + 2)
                    if ln > 2:
                        flame_tail(im, b, (b[0] + ln * math.cos(a), b[1] + ln * math.sin(a)), big * 0.34 * (1 - u), [(54, 13, 93), (95, 21, 157), (157, 45, 241), (197, 79, 255), (230, 142, 255), (255, 254, 249)], t * 2, seed=q, embers=1)
                for vx, vy, sz, ph in chips[n]:             # pieces of it
                    cx, cy = x + vx * big * 1.7 * u, y - vy * big * 3.6 * u * (1 - u * 0.95)
                    if sz * (1 - u) > 0.5:
                        rock(im, cx, cy, sz * (1 - 0.5 * u) * (1 if n < 2 else 1.25), ph + 5 * u, 5)
                spray(im, (x, y), u, 11, 5, big * 1.5, n + 3, k=1.0, asp=0.8, col=(170, 90, 220))
                star(im, x, y - 2, big * 1.05 * (0.45 + 0.55 * ease(u * 4)) * (1 - u * 0.6), (197, 79, 255), (1 - u) ** 0.8, diag=0.55, core=2 if u < 0.4 else 1)
        return im
    return at


def disc(im, cx, cy, k=1.0, s=1.0, corona=True):
    """The black sun."""
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    d = np.hypot(xs + 0.5 - cx, ys + 0.5 - cy) / s
    if corona:
        over(im, (d < 16.6), (144, 125, 133, 192 * k))
        over(im, (d < 15.3), (183, 182, 173, 244 * k))
        over(im, (d < 15.3) & (d > 14.3) & ((np.degrees(np.arctan2(ys + 0.5 - cy, xs + 0.5 - cx)) + 11) % 45 < 23), (255, 255, 255, 255 * k))
        over(im, (d < 13.5) & (d >= 12.6), (235, 230, 230, 255 * k))
    r = [(9, 4, 18), (11, 5, 22), (14, 7, 27), (18, 9, 34), (24, 11, 45), (34, 14, 61), (44, 18, 78), (67, 21, 107), (91, 25, 138), (129, 31, 148), (170, 37, 155), (209, 66, 167), (243, 105, 185)]
    n = np.clip(d, 0, 12.6).astype(int)
    m = d < 12.6
    over(im, m, np.concatenate([np.array(r, float)[n[m]], np.full((m.sum(), 1), 255.0 * k)], 1))


def sun(im, cx, cy, t, k=1.0, s=1.0):
    for j in range(8):
        d = math.radians(45 * j + 9 * t)
        l = (4 + 3 * math.sin(t * 2.1 + j * 2.6)) * s
        a, b = 15.5 * s, 17 * s + l
        line(im, cx + a * math.cos(d), cy + a * math.sin(d), cx + b * math.cos(d), cy + b * math.sin(d), (190, 182, 165, 235 * k))
    disc(im, cx, cy, k, s)


def eclipse(K, pv):
    def at(t):
        im = np.zeros_like(K[0])
        sun(im, *pv, 5 * t / 6 * 1.0)
        star(im, pv[0], pv[1], 5 * max(0.0, math.sin(t / 6 * math.pi)), (240, 80, 245), 1, diag=0)
        return im
    return at


def sanctum(K, pv):
    gems = []
    ys, xs = np.mgrid[0:151, 0:113]
    for (x, y) in ((47, 84), (65, 84), (47, 99), (65, 99)):
        p = keep(K[6], (np.abs(xs - x) / 6.2 + np.abs(ys - y) / 9.2 <= 1) & (K[6][..., 3] > 200))
        P = Part(p, p[..., 3] > 0)
        gems.append(P)
    cols = ((150, 60, 230), (225, 51, 118), (226, 171, 68), (95, 215, 185))

    def at(t):
        im = np.zeros_like(K[0])
        k = clamp((t - 1.3) / 0.6) * clamp((4.6 - t) / 0.7)
        if k > 0:
            circle(im, 56.5, 133, 33 * (0.6 + 0.4 * ease((t - 1.3) / 0.8)), 8.8 * (0.6 + 0.4 * ease((t - 1.3) / 0.8)), 18 * t, VIO, k)
        for j in range(8):                                  # light drips from it
            y = 50 + (j * 11 + t * 14) % 38
            line(im, 48.5 + 16 * (j % 2), y, 48.5 + 16 * (j % 2), y + 2, (180, 170, 170, 190 * clamp(1 - (y - 50) / 38)))
        if t > 1.2:                                         # the chain comes down
            f, up = ease((t - 1.2) / 0.9), ease((t - 3.7) / 0.7)
            if up < 1:
                chain(im, (56, 36), (56, 134), f * (1 - up), clamp((4.4 - t) / 0.3))
        s = 0.35 + 0.65 * ease(t / 0.55)
        sun(im, 56.5, 32.5, t * 1.4, 1, s)
        if t < 2:
            star(im, 56.5, 32.5, 5 * math.sin(math.pi * clamp(t / 2)), (240, 80, 245), diag=0)
        if t > 1.6:
            b = 0.8 + 0.2 * math.sin(t * 3.0)
            star(im, 56.5, 92.5, (10 + 5 * clamp(t - 2) * 1.2 if t < 5 else 28) * b * ease((t - 1.6) / 0.5), cols[min(3, max(0, int(t) - 3))], 1, diag=0.4, core=2)
        for j, p in enumerate(gems):                        # one charm for every hit
            u = ease((t - (2.35 + j)) / 0.65)
            if u > 0:
                d = np.array([p.c[0] - 56.5, p.c[1] - 92.5])
                d /= np.hypot(*d)
                w = (1 - u) * 30
                e = p.c + d * (6 + w)
                trail(im, e, p.c + d * (w + 26), 1.2, cols[j], 0.45 * (1 - 0.5 * u))
                paste(im, p.sp, p.x + d[0] * w, p.y + d[1] * w, 0.3 + 0.7 * u)
                if u >= 1 and t < 3.4 + j:
                    star(im, *p.c, 8 * (3.4 + j - t) / 0.4, WHITE, 0.8, diag=0)
        return im
    return at


def pillar(K, pv):
    def at(t):
        im = np.zeros_like(K[0])
        ys, xs = np.mgrid[0:135, 0:113]
        w = np.interp(t, (0, 0.35, 1.2, 2.2, 3), (9, 20.5, 28.5, 24.5, 22)) + 0.7 * math.sin(t * 9)
        fade = clamp((3 - t) / 0.45)
        w *= 0.25 + 0.75 * ease((3 - t) / 0.6)
        circle(im, 56.5, 118, 42, 10.5, 24 * t, VIO | dict(a=240), clamp(0.4 + t * 2) * fade)
        x = np.abs(xs + 0.5 - 56.5) / w
        body = (x <= 1) & (ys < 121)
        body &= ~((ys < 5) & ((xs + ys) % 4 > 0)) & ~((ys >= 5) & (ys < 14) & ((xs + ys) % 2 > 0)) & (ys > 3)
        bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[ys % 4, xs % 4] / 16
        glow = 0.42 + 0.34 * np.sin(ys * 0.085 + t * 6.5)     # light runs up it, dithered
        for lo, hi, a, b in ((0.8, 1.01, (183, 107, 138), (201, 113, 170)), (0.47, 0.8, (105, 27, 170), (144, 40, 220)), (0.27, 0.47, (180, 152, 183), (235, 187, 245)), (-0.1, 0.27, (183, 183, 183), (240, 217, 247))):
            m = body & (x >= lo) & (x < hi)
            a, b = np.array(a, float), np.array(b, float)
            lit = (glow[m] > bay[m])[:, None]
            over(im, m, np.concatenate([a * (1 - lit) + b * lit, np.full((m.sum(), 1), 246.0 * fade)], 1))
        over(im, ell(im.shape, 56.5, 119, w, 7) & (((xs + ys) % 2 == 0) | (x < 0.5)) & (ys > 110), (255, 222, 255, 235 * fade))
        n = int(t * 9 / 3)                                  # a new way for the lightning every 3 steps
        if t < 2.75:
            bolt(im, (56.5 - w + 1, 35), (56.5 + w * 0.8, 116), 7 + n, 1, 1, 6, (255, 196, 255), 2)
        sun(im, 56.5, 31.5, t * 2.5, fade)
        for q in range(3):
            spray(im, (56.5, 118), (t - q * 0.9) / 1.1, 12, 16, 46, 20 + q, asp=0.45)
        return im
    return at


_N = np.random.default_rng(118).uniform(0, 1, (32, 32))


def noise(x, y):
    """Smooth value noise, period 32."""
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    g = lambda i, j: _N[(y0 + j) % 32, (x0 + i) % 32]
    return (g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy


FIRE_V = [(54, 13, 93), (95, 21, 157), (133, 32, 224), (197, 79, 255), (230, 142, 255), (255, 240, 252)]
FIRE_R = [(83, 9, 41), (141, 16, 66), (200, 30, 92), (245, 84, 147), (255, 165, 200), (255, 243, 249)]
FIRE_K = [(11, 4, 22), (30, 12, 50), (72, 22, 104), (141, 24, 100), (225, 51, 118), (255, 195, 221)]
CUTS = (0.08, 0.2, 0.36, 0.54, 0.74, 0.95)


def pyre(im, cx, base, h, w, t, ramps, k=1.0):
    """A column of living flame: h high, w wide. ramps: [(ramp, how far up it has climbed 0..1)], each over the last."""
    if h < 3:
        return
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    Y = (base - ys - 0.5) / h
    X = xs + 0.5 - cx - (0.05 * h * np.sin(4.2 * Y - 2.1 * t) + 0.03 * h * np.sin(7.5 * Y - 3.4 * t)) * np.clip(Y, 0, 1.3)
    Yc = np.clip(Y, 0, 1.4)
    half = w / 2 * (0.78 + 0.5 * np.sin(np.pi * np.clip(Yc * 1.5, 0, 1))) * np.clip(1.12 - Yc, 0.02, 1) ** 0.62
    n = 0.62 * noise(xs / 6.5 + 3, ys / 11.0 + 2.3 * t) + 0.38 * noise(xs / 3.1 + 9, ys / 5.6 + 3.7 * t)
    v = 1.25 * (1 - np.abs(X) / half) + (n - 0.55) * (0.55 + 1.5 * Yc) - 0.34 * Yc
    v = np.where((Y > -0.03) & (Yc < 1.25), v, -1)
    for ramp, up in ramps:
        if up <= 0:
            continue
        on = Yc < up * 1.5 + 0.18 * (n - 0.5) if up < 1 else np.ones_like(Y, bool)
        for c, cut in zip(ramp, CUTS):
            over(im, on & (v > cut), (*c, 255 * k))


def crown(im, cx, cy, R, L, t, ramp, k=1.0, turn=0.0):
    """Flames standing out all round a disc of radius R, about L long."""
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    px, py = xs + 0.5 - cx, ys + 0.5 - cy
    d, th = np.hypot(px, py), np.arctan2(py, px) + math.pi
    u = (d - R) / max(L, 0.1)
    a = (th / math.tau + 0.05 * u + turn) % 1 * 32
    n = 0.65 * noise(a * 0.5 * 1.0, d / 7 - 1.7 * t) + 0.35 * noise(a, d / 4 - 2.6 * t)
    n = np.where(a > 30, n * (32 - a) / 2 + (a - 30) / 2 * noise(a * 0, d / 7 - 1.7 * t), n)
    v = np.where(d >= R - 1.5, 1.0 - np.maximum(u, 0) * (1.75 - 1.5 * n) - 0.1, -1)
    for c, cut in zip(ramp, CUTS):
        over(im, v > cut, (*c, 255 * k))


def crucible(K, pv):
    """Eclipse Crucible, drawn new (the owner, 2026-12-22): hanging chains, a pyre that leaps up violet, crimson, then dark, and falls into a black sun that drinks
    its embers and bursts. Kit frames: the surges at 2, 4, 6, the pull at 7, the burst at 9."""
    G = PADTOP['crucible']
    B, S = 91.0 + G, np.array((56.5, 53.0 + G))
    ch = ((31, 98 + G), (46, 97 + G), (67, 97 + G), (82, 98 + G))
    top = ((48, 47 + G), (53, 50 + G), (60, 50 + G), (65, 47 + G))
    rg = np.random.default_rng(18)
    inward = [(rg.uniform(0, math.tau), rg.uniform(30, 52), rg.uniform(0, 1)) for _ in range(26)]
    out = [(math.tau * (q + rg.uniform(-0.4, 0.4)) / 26, rg.uniform(26, 55), rg.uniform(0.6, 1)) for q in range(26)]

    def at(t):
        im = np.zeros_like(K[0])
        k = clamp(0.35 + t) * clamp((14 - t) / 1.1)
        s = 0.7 + 0.3 * ease(t / 0.7)
        circle(im, 56.5, 90.5 + G, 33 * s, 11 * s, 18 * t, ROSE, k)
        f = ease((t - 0.35) / 0.9) * (1 - ease((t - 5.6) / 1.0))
        if f > 0.02:
            for j, (a, b) in enumerate(zip(ch, top)):
                o = -1 if j < 2 else 1
                sw = 1.1 * math.sin(1.7 * t + j)
                chain(im, a, b, f, gap=6.5, hang=lambda u, o=o, sw=sw: (((3.4 if o in (-1, 1) else 0) * o + sw) * math.sin(math.pi * u), 1.6 * math.sin(math.pi * u)))
        if 1.0 < t < 8.1:                                    # the pyre
            leap = sum(math.exp(-1.5 * (t - q)) * (1 - math.exp(-9 * (t - q))) for q in (2, 4, 6) if t > q)
            h = np.interp(t, (1.0, 2.0, 3.4, 4.4, 5.6, 6.5, 7.1, 8.1), (3, 34, 44, 60, 66, 86, 88, 6)) * (1 + 0.16 * leap)
            w = np.interp(t, (1.0, 2.0, 4.4, 6.5, 7.1, 8.1), (12, 30, 38, 44, 40, 10))
            lift = ease((t - 7.0) / 0.9)
            pyre(im, 56.5, B + (S[1] + 6 - B) * lift, h, w, t, ((FIRE_V, 1), (FIRE_R, clamp((t - 3.8) / 0.9)), (FIRE_K, clamp((t - 5.8) / 0.9))))
            for q in range(3):
                spray(im, (56.5, B - 0.45 * h), (t * 0.45 + q / 3) % 1, 7, 12, 34 + 0.2 * h, 40 + q + 3 * int(t * 0.45 + q / 3), col=(200, 90, 170), k=clamp((7.4 - t) / 0.4))
        if 5.9 < t < 7.4:
            bolt(im, (74, 8 + G), (46, 74 + G), 90 + int(t * 5 / 3), 0, clamp((7.4 - t) / 0.3), 5, (252, 190, 225), 1)
        if 7.0 < t < 9.15:                                   # the black sun
            u = ease((t - 7.0) / 1.0)
            pull = clamp((t - 8.55) / 0.45)                  # it draws in before it bursts
            R = 17.5 * u * (1 - 0.3 * pull)
            crown(im, *S, R + 1, (5 + 13 * u) * (1 - 0.6 * pull), t, FIRE_R, turn=0.06 * t)
            over(im, ell(im.shape, *S, R + 2.2, R + 2.2), (255, 195, 221, 255))
            over(im, ell(im.shape, *S, R + 1.0, R + 1.0), (255, 250, 252, 255))
            over(im, ell(im.shape, *S, R, R), (11, 4, 22, 255))
            over(im, ell(im.shape, S[0] + 0.24 * R, S[1] + 0.24 * R, 0.74 * R, 0.74 * R) & ell(im.shape, *S, R, R), (24, 9, 40, 255))
            for a, far, ph in inward:                        # embers spiral into it
                q = (t * 0.75 + ph) % 1
                r = R + far * (1 - q) ** 1.3
                b = a + 1.9 * q
                p, p1 = S + r * np.array((math.cos(b), math.sin(b))), S + (r + 3.5 * (1 - q) + 1) * np.array((math.cos(b - 0.12), math.sin(b - 0.12)))
                line(im, *p1, *p, (245, 84, 147, 230 * u))
                line(im, *p, *p, (255, 243, 249, 255 * u))
        if t >= 9:                                           # it bursts
            u = clamp((t - 9) / 3.6)
            v = 1 - (1 - u) ** 2.6
            if u < 1:
                crown(im, *S, 6 + 36 * v, 20 * (1 - u) ** 1.2, t, FIRE_R if t > 9.35 else [(245, 84, 147), (252, 137, 185), (255, 195, 221), (255, 243, 249), (255, 255, 255), (255, 255, 255)], turn=0.03 * t)
                if t < 9.5:
                    over(im, ell(im.shape, *S, 26, 26), (255, 246, 250, 255 * clamp((9.5 - t) / 0.4)))
                if u < 0.75:
                    band(im, *S, 8 + 44 * v, 8 + 44 * v, 3 * (1 - u), (252, 170, 205, 220 * (1 - u / 0.75)), None)
                for a, far, z in out:                        # coals thrown out, falling at the end
                    p = S + (10 + far * v) * np.array((math.cos(a), math.sin(a))) + np.array((0, 16 * u * u))
                    if u < z:
                        q = p - (4 * (1 - u)) * np.array((math.cos(a), math.sin(a) + 0.3 * u))
                        line(im, *q, *p, (*FIRE_R[3 if u < 0.4 else 2], 255))
                        line(im, *p, *p, (*FIRE_R[5 if u < 0.5 else 4], 255))
                star(im, *S, 34 * (0.5 + 0.5 * ease((t - 9) * 4)) * (1 - 0.7 * u), (255, 205, 222), (1 - u) ** 0.7, diag=0.5, core=3 if u < 0.2 else 1)
                star(im, 56.5, B, 20 * (1 - u), (245, 84, 147), (1 - u) ** 0.7, diag=0, core=1)
        return im
    return at


def rain(K, pv):
    gems = [p for p in parts(keep(K[2], K[2][..., 3] > 245)) if p.n > 25]
    f3, f4 = Part(K[3], K[3][..., 3] > 200), Part(K[4], K[4][..., 3] > 200)
    c = (54.5, 66.5)

    def at(t):
        im = np.zeros_like(K[0])
        if t < 2.2:                                         # sparks are drawn into the ring
            u = t / 2.2
            for j in range(16):
                d = 2 * math.pi * j / 16 + 0.5 * u
                r = 50 * (1 - ease(u)) + 8 + (j % 3) * 3
                x, y = c[0] + r * math.cos(d), c[1] + 0.85 * r * math.sin(d)
                line(im, x + 4 * math.cos(d), y + 3.4 * math.sin(d), x, y, (150, 125, 70, 210))
                line(im, x, y, x, y, (*PALE, 255))
            for j in range(44):
                d = 2 * math.pi * j / 44 + 0.35 * t
                x, y = c[0] + (36 - 6 * u) * math.cos(d), c[1] + (19 - 3 * u) * math.sin(d)
                line(im, x, y, x, y + 1, (165, 158, 130, 200 * clamp(0.4 + t) * clamp((2.2 - t) / 0.4)))
        if 1.3 < t < 3.4:                                   # the charms rain down
            u = (t - 2) * 21
            for g in gems:
                x, y = g.x + 0.62 * u, g.y + u
                q = clamp((t - 1.3) / 0.25) * clamp((92 - y) / 14)
                trail(im, (x - 9, y - 15), (x + 3, y + 3), 1.3, (150, 135, 155), 0.5 * q)
                paste(im, g.sp, x, y, q)
        if 2.55 < t < 5.35:                                 # and the fire answers
            base = f3.sp.shape[0]
            if t < 3:
                g = ease((t - 2.55) / 0.45)
                z = np.zeros_like(im)
                z[f3.y:f3.y + base, f3.x:f3.x + f3.sp.shape[1]] = f3.sp
                lay(im, sized(z, (0.4 + 0.6 * g, max(0.12, g)), (54.5, 101)))
            else:
                u = clamp((t - 3) / 1.9)
                if t < 4.9:
                    morph(im, f3, f4, 0.5 - 0.5 * math.cos(math.pi * u * 1.0))
                else:
                    z = np.zeros_like(im)
                    z[f4.y:f4.y + f4.sp.shape[0], f4.x:f4.x + f4.sp.shape[1]] = f4.sp
                    g = 1 - ease((t - 4.9) / 0.45)
                    lay(im, sized(z, (max(0.1, g), 1), (54.5, 60)), clamp(g + 0.2))
        if t > 4.8:                                         # the cross cut ends it
            f, k = ease((t - 4.8) / 0.3), clamp((6 - t) / 0.5)
            w = 6 * clamp((6.1 - t) / 0.9)
            for s in (1, -1):
                a, b = np.array((54.5 - 36 * s, 66.5 - 36)), np.array((54.5 + 36 * s, 66.5 + 36))
                trail(im, a, a + (b - a) * f, w, (186, 186, 172), 0.95 * k)
                trail(im, a, a + (b - a) * f, max(1, w * 0.4), WHITE, k)
            star(im, 54.5, 66.5, 22 * f, GOLD, k, diag=0, core=3)
        return im
    return at


def fire_burst(K, pv):
    a, b = [Part(q, near(q, CRIMSON, 25) | (ell(q.shape, 54.5, 64, 15, 20) & (q[..., 3] > 200))) for q in K[:2]]

    def at(t):
        im = np.zeros_like(K[0])
        s = 14 + 15 * (1 - (1 - t / 2) ** 2)
        band(im, 54.5, 66.5, s, s, 4 * (1 - 0.3 * t), (190, 180, 184, 244 * clamp((2 - t) / 0.7)))
        z = np.zeros_like(im)
        morph(z, a, b, 0.5 - 0.5 * math.cos(math.pi * t))
        g = 0.4 + 0.6 * ease(t / 0.5)
        lay(im, sized(z, (g, g * (1 - 0.35 * ease((t - 1.3) / 0.7))), (54.5, 80)), clamp((2 - t) / 0.4))
        spray(im, (54.5, 66.5), t / 2, 12, 18, 44, 5, col=(200, 90, 130))
        return im
    return at


def mark_burst(K, pv):
    def at(t):
        im = np.zeros_like(K[0])
        s = 0.55 + 0.45 * ease(t / 0.7) + 0.12 * t
        circle(im, 54.5, 66.5, 27 * s, 27 * s, 36 * t, VIO | dict(a=240), clamp((2 - t) / 0.6))
        star(im, 54.5, 66.5, 32 * ease(t / 0.4) * clamp((2.3 - t) / 1.2), GOLD, clamp((2 - t) / 0.4), diag=0.5, core=2)
        spray(im, (54.5, 66.5), t / 2, 12, 26, 52, 6)
        return im
    return at


def hoop(radii, alpha, col, w=3.0, n=0, seed=1, scol=(150, 125, 70), flash=0):
    """A ring that opens: its radius and strength at every kit frame."""
    def make(K, pv):
        rr, aa = [*radii, radii[-1] + (radii[-1] - radii[-2]) * 0.7], [*alpha, 0]

        def at(t):
            im = np.zeros_like(K[0])
            r = np.interp(t, range(len(rr)), rr)
            band(im, *pv, r, r, w * (1 - 0.5 * t / len(alpha)), (*col, np.interp(t, range(len(aa)), aa)))
            if n:
                spray(im, pv, t / len(alpha), n, radii[0], radii[-1] * 1.05, seed, col=scol)
            if flash:
                star(im, *pv, flash * clamp(1 - t / 1.2), WHITE, clamp(1.2 - t), diag=0.6, core=2)
            return im
        return at
    return make


def nova(K, pv):
    def at(t):
        im = np.zeros_like(K[0])
        r = np.interp(t, range(6), (30, 37, 45, 53, 57, 58))
        band(im, *pv, r, r, 4 - 0.4 * t, (183, 182, 173, np.interp(t, range(6), (244, 225, 130, 60, 18, 0))))
        if t < 4.6:
            disc(im, *pv, clamp((4.6 - t) / 1.6), np.interp(t, range(6), (1.25, 1.08, 0.92, 0.74, 0.55, 0.3)), corona=False)
        if t > 2.6:
            u = t - 4
            band(im, pv[0], pv[1], 45 + 5.5 * u, 22 + 2.7 * u, 2.4, (160, 145, 95, np.interp(t, (2.6, 4, 5, 6, 7), (0, 165, 85, 30, 0))), 2)
        spray(im, pv, t / 3.6, 14, 26, 56, 31)
        spray(im, pv, (t - 3) / 4, 10, 18, 52, 32, asp=0.6)
        return im
    return at


def slash(K, pv):
    h = [3.4, 1.8, 1.2, 1.0, 0.6, 0.4]                      # the white core, in rows
    v = [250, 246, 244, 195, 120, 0]

    def at(t):
        im = np.zeros_like(K[0])
        ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
        W = im.shape[1]
        u = np.abs(xs + 0.5 - W / 2) / (W / 2)
        w = np.interp(t, range(6), h) / 2 * np.clip(1.15 - u ** 8, 0, 1)
        d = np.abs(ys - 8)
        if t < 0.3:
            w[xs > W * (0.3 + t * 2.6)] = 0
        a = np.interp(t, range(6), v)
        e = np.clip((1 - u) / 0.09, 0, 1)
        for m, q, k in ((d <= w + np.interp(t, (0, 3.4, 4.2), (1, 1, 0)), (196, 194, 187), 0.95), (d <= w, WHITE, 1.0)):
            m = m & (e > 0.05) & (w > 0)
            over(im, m, np.concatenate([np.full((m.sum(), 3), q, float), (a * k * e[m])[:, None]], 1))
        return im
    return at


def arc(K, pv):
    def at(t):
        i = min(int(t * 2.5) * 2 // 2, 99)
        k = K[min(int(t), len(K) - 1)]
        q = k.copy()
        if i % 2:                                           # it jumps
            q = np.roll(q[::-1], 2 * int(round(pv[1])) - q.shape[0], 0) if False else np.roll(q, 1 if i % 4 == 1 else -1, 0)
        xs = np.mgrid[0:q.shape[0], 0:q.shape[1]][1] / q.shape[1]
        if t < 0.35:
            q[xs > 0.3 + t * 2.4] = 0
        q[..., 3] = (q[..., 3] * clamp((len(K) - t) / 0.8)).astype(np.uint8)
        return q
    return at


def beam(K, pv):
    n = len(K)

    def at(t):
        i = min(int(t), n - 1)
        a, b = K[i], K[min(n - 1, i + 1)]
        u = t - int(t)
        im = between(a, b, u, reach=8, small=10, pop=0.4) if i < n - 1 else a.copy()
        ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
        if t < 0.5:                                         # it shoots out
            im[xs > im.shape[1] * (0.35 + 1.4 * t)] = 0
        if t > n - 1:                                       # and closes to a thread
            u = t - n + 1
            im[np.abs(ys + 0.5 - pv[1]) > (1 - u) ** 1.5 * 14] = 0
            im[..., 3] = (im[..., 3] * (1 - 0.5 * u)).astype(np.uint8)
        return im
    return at


def fade(K, pv):
    n = len(K)

    def at(t):
        i = min(int(t), n - 1)
        a, b = K[i].astype(float), (K[i + 1] if i + 1 < n else np.zeros_like(K[0])).astype(float)
        u, q = t - i, a.copy()
        q[..., 3] = a[..., 3] * (1 - u) + b[..., 3] * u
        return q.round().astype(np.uint8)
    return at


def mirror(K, pv):
    def at(t):
        i = min(int(t), len(K) - 1)
        q = between(K[i], K[i + 1], t - i, small=0, reach=20) if i + 1 < len(K) else between(K[i], None, t - i, small=0)
        return sized(q, 0.4 + 0.6 * ease(t / 0.7), pv) if t < 0.7 else q
    return at


def mirror_set(K, pv):
    """Mirror of the Vigil: until the beam (kit frame 2) wick.py's mirror_form shows how the flame sets into it."""
    f = mirror(K, pv)
    return lambda t: f(t) if t >= 1.9 else np.zeros_like(K[0])


HOW = dict(
    moon_shard=moon_shard,    spark_gather=burst(1), spark_orb=loop(), spark_burst=burst(4, reach=12), aegis=aegis, charm_high=loop(small=30), charm_high_born=born, charm_low_born=born, charm_low=loop(small=30), moonmark=moonmark,
    lash_gather=burst(0, reach=24), lash_low=whip, lash_mid=whip, lash_wave=lash_wave, shackle=shackle, shackle_break=hoop((15, 23, 31, 40), (244, 170, 85, 25), (205, 186, 190), w=4, n=14, seed=10, scol=(150, 80, 40), flash=14), mend=mend(True), mend_back=mend(False), mirror=mirror_set, mirror_beam=beam, mirror_ring=hoop((15, 20.5, 26), (225, 95, 35), (165, 95, 185), n=8, seed=8, scol=(200, 120, 160), flash=9),
    answer=mirror, answer_beam=beam, answer_ring=hoop((15, 21, 27), (170, 80, 25), (200, 196, 150), n=8, seed=9, flash=9), rift=thorn_rift, mandala=mandala, judgement=judgement, crucible=crucible, sovereign_moon=sov_moon, sovereign_rain=rain,
    hex_burst=fire_burst, mark_burst=mark_burst, sovereign_slash=slash, sovereign_bolt=arc, sovereign_wave=fade, sovereign_nova=nova, eclipse=eclipse, sanctum=sanctum, pillar=pillar, golden_moon=fade,
    requiem=burst(10), wick_gather=grow, wick_comet=loop(small=4), wick_burst=burst(6), hurt_burst=burst(6), parry_spark=burst(5), dodge_dust=burst(0, reach=10), die_ash=burst(0, reach=9), hexflame=loop(small=3), moonwick=loop(small=3))


def read(d):
    j = json.load(open(d + '/sheet.json'))
    a = np.asarray(Image.open(d + '/sheet.png').convert('RGBA'))
    return [a[f['frame']['y']:f['frame']['y'] + f['frame']['h'], f['frame']['x']:f['frame']['x'] + f['frame']['w']].copy() for f in j['frames']], [f['duration'] for f in j['frames']], j


def write(d, fr, ms, meta):
    """Trimmed frames in rows of at most 1024 px; a picture that comes back is stored once."""
    h, w = fr[0].shape[:2]
    seen, cut = {}, []
    for f in fr:
        f[f[..., 3] < 5] = 0
        ys, xs = np.nonzero(f[..., 3])
        box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1) if len(ys) else (0, 0, 1, 1)
        c = f[box[1]:box[3], box[0]:box[2]]
        cut.append((c.tobytes() + str(c.shape).encode(), c, box))
    order = sorted({k: c for k, c, _ in cut}.items(), key=lambda q: -q[1].shape[0])
    x = y = rh = W = 0
    for k, c in order:
        if x + c.shape[1] > 1024 and x:
            x, y, rh = 0, y + rh + 1, 0
        seen[k] = (x, y)
        x += c.shape[1] + 1
        W, rh = max(W, x), max(rh, c.shape[0])
    sheet = np.zeros((y + rh, max(W - 1, 1), 4), np.uint8)
    for k, c in order:
        sheet[seen[k][1]:seen[k][1] + c.shape[0], seen[k][0]:seen[k][0] + c.shape[1]] = c
    os.makedirs(d, exist_ok=True)
    Image.fromarray(sheet).save(d + '/sheet.png', optimize=True)
    out = [dict(frame=dict(x=seen[k][0], y=seen[k][1], w=c.shape[1], h=c.shape[0]), spriteSourceSize=dict(x=b[0], y=b[1], w=c.shape[1], h=c.shape[0]), sourceSize=dict(w=w, h=h), duration=round(ms, 3)) for k, c, b in cut]
    json.dump(dict(frames=out, meta=meta | dict(size=dict(w=sheet.shape[1], h=sheet.shape[0]))), open(d + '/sheet.json', 'w'))
    return sheet.nbytes


FROM = dict(charm_high_born='charm_high', charm_low_born='charm_low', mend_back='mend')          # a second effect made from another's pictures

PAD = dict(mandala=10)
PADTOP = dict(judgement=26, crucible=14)                                      # room above the kit's cell


def build(src, dst, name):
    K, ms, j = read(f'{src}/{FROM.get(name, name)}')
    if name in FROM:
        j['meta'] = dict(j['meta'], loop=False)
    if name not in HOW:
        return write(f'{dst}/{name}', K, ms[0], j['meta']), 1
    if name in PAD:                                          # drawn bigger than the kit's cell
        g = PAD[name]
        K = [np.pad(k, ((g, g), (g, g), (0, 0))) for k in K]
        j['meta']['pivot'] = [q + g for q in j['meta']['pivot']]
    if name in PADTOP:
        K = [np.pad(k, ((PADTOP[name], 0), (0, 0), (0, 0))) for k in K]
        j['meta']['pivot'] = [j['meta']['pivot'][0], j['meta']['pivot'][1] + PADTOP[name]]
    pv = j['meta']['pivot']
    at = HOW[name](K, tuple(pv))
    edge = np.concatenate([[0], np.cumsum(ms)])
    n = max(1, int(round(edge[-1] / STEP)))
    fr = [at(float(np.interp((i + 0.0) * edge[-1] / n, edge, range(len(edge))))) for i in range(n)]
    return write(f'{dst}/{name}', fr, edge[-1] / n, j['meta']), n


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    src, dst = sys.argv[1:3]
    names = sys.argv[3:] or sorted(FROM) + sorted(q for q in os.listdir(src) if os.path.exists(f'{src}/{q}/sheet.json') and not q.startswith('wick_'))   # Wick Flick is drawn by wick.py
    with ProcessPoolExecutor(8) as ex:
        job = {q: ex.submit(build, src, dst, q) for q in names}
    tot = 0
    for q, r in job.items():
        try:
            b, n = r.result()
            tot += b
            print(f'{q}:{n}', end='  ')
        except Exception as e:
            print('\nFAILED', q, repr(e), e.__traceback__.tb_next and e.__cause__)
    print(f'\n{tot / 1e6:.1f} MB')
