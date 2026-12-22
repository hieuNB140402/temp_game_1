"""The kit's magic circle drawn at any angle, size and squash, so it can turn smoothly (the kit only has one drawing every 83 ms)."""
import math
import numpy as np
from tween import over

VIO = dict(gold=(154, 125, 55), ring=(150, 92, 166), star=(147, 137, 98), hub=(168, 163, 146), hot=(255, 246, 200), fill=(28, 9, 40, 40), a=220)
ROSE = dict(gold=(161, 130, 58), ring=(172, 100, 130), star=(154, 143, 102), hub=(255, 255, 226), hot=(255, 250, 205), fill=(127, 42, 76, 98), a=230)


def line(im, x0, y0, x1, y1, col):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.0) + 1
    t = np.linspace(0, 1, n + 1)
    X, Y = np.floor(x0 + (x1 - x0) * t).astype(int), np.floor(y0 + (y1 - y0) * t).astype(int)
    ok = (X >= 0) & (Y >= 0) & (X < im.shape[1]) & (Y < im.shape[0])
    m = np.zeros(im.shape[:2], bool)
    m[Y[ok], X[ok]] = True
    over(im, m, col)


def ell(shape, cx, cy, rx, ry):
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]
    return ((xs + 0.5 - cx) / max(rx, 0.1)) ** 2 + ((ys + 0.5 - cy) / max(ry, 0.1)) ** 2 <= 1


def band(im, cx, cy, rx, ry, w, col, wy=None):
    wy = w if wy is None else wy
    m = ell(im.shape, cx, cy, rx, ry)
    if rx > w and ry > wy:
        m &= ~ell(im.shape, cx, cy, rx - w, ry - wy)
    over(im, m, col)


def circle(im, cx, cy, R, ry, ang, pal=VIO, k=1.0, tips=True):
    """R, ry: the half sizes of the gold ring. ang in degrees."""
    s, asp, a = R / 25.0, ry / R, pal['a'] * k
    flat = asp < 0.7
    c = lambda n, m=1.0: (*pal[n], a * m)
    P = lambda r, d: (cx + r * s * math.cos(math.radians(d)), cy + r * s * asp * math.sin(math.radians(d)))
    f = pal['fill']
    m = ell(im.shape, cx, cy, 9 * s, max(1, 9 * s * asp))
    if not flat:
        ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
        m &= ((xs + ys) % 2 == 0) | ((ys % 2) == 0)
    over(im, m, (*f[:3], f[3] * k))
    for t in (0, 60):
        for j in range(3):
            line(im, *P(20, ang + t + 120 * j), *P(20, ang + t + 120 * (j + 1)), c('star', 0.9))
    w = max(1.6, 2.0 * s)
    band(im, cx, cy, 9.6 * s, max(1.5, 9.6 * s * asp), w, c('hub'), 1.0 if flat else w)
    if flat:
        ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
        band_m = ell(im.shape, cx, cy, 9.6 * s, max(1.5, 9.6 * s * asp)) & ~ell(im.shape, cx, cy, 9.6 * s - w, max(0.5, 9.6 * s * asp - 1)) & ((xs + ys) % 2 == 0)
        over(im, band_m, (*[(a_ + b_) / 2 for a_, b_ in zip(pal['hub'], pal['ring'])], a))
    band(im, cx, cy, 20.5 * s, 20.5 * s * asp, w, c('ring'), max(1.0, 1.5 * min(1, s)) if flat else w)
    band(im, cx, cy, R, ry, 2.9 * max(1, s * 0.95), c('gold'), min(2.2, 2.9 * s) if flat else 2.9 * max(1, s * 0.95))
    for j in range(6):
        d = ang + 60 * j
        x, y = P(19.6, d)
        line(im, x, y, *P(22, d), c('hot'))
        x, y = P(21.6, d + 30)
        line(im, x, y, x, y, (165, 160, 165, a))
    if tips:
        for j in range(4):
            d = ang + 90 * j
            x, y = P(26.2, d)
            for dx, dy, q in ((0, 0, pal['hot']), (1, 0, (150, 110, 38)), (-1, 0, (150, 110, 38)), (0, 1, (150, 110, 38)), (0, -1, (150, 110, 38))):
                line(im, x + dx, y + dy, x + dx, y + dy, (*q, a))
