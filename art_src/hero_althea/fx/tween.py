"""Frames in between for a pixel-art effect, object by object (never a cross-fade of two frames, which smears the pixels):
  rings    found by their distance from the middle, drawn again with the radius, width and strength in between
  small    sparks, glints, charms: followed from one key to the next and carried along
  big      flames, moons: the outline is morphed (signed distance), the shades follow and stay on the palette of the two keys
A key is met exactly at its own time, so the kit's drawing is always there."""
import numpy as np
from scipy import ndimage as nd

E8 = np.ones((3, 3), int)


def dist(shape, c, asp=1.0):
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]
    return np.hypot(xs + 0.5 - c[0], (ys + 0.5 - c[1]) / asp)


def rings(a, c, asp=1.0, rmin=5.0, share=0.62):
    """[(r0, r1, rgba)] of the closed rings round c, and the frame without them."""
    d = dist(a.shape, c, asp)
    b = np.round(d).astype(int)
    top = int(min(b.max(), max(a.shape)))
    hits = []
    for r in range(int(rmin), top):
        m = b == r
        px = a[m]
        if len(px) < 12:
            continue
        on = px[px[:, 3] > 6]
        if len(on) < len(px) * share:
            continue
        med = np.median(on, 0)
        same = np.abs(on.astype(int) - med).max(1) < 34
        if same.sum() >= len(px) * share:
            hits.append((r, med))
    out, rest = [], a.copy()
    i = 0
    while i < len(hits):
        j = i
        while j + 1 < len(hits) and hits[j + 1][0] == hits[j][0] + 1 and np.abs(hits[j + 1][1] - hits[i][1]).max() < 40:
            j += 1
        r0, r1 = hits[i][0] - 0.5, hits[j][0] + 0.5
        col = np.median([h[1] for h in hits[i:j + 1]], 0)
        if r1 - r0 < 9:                                    # wider than that it is a disc
            near = (d > r0 - 1.5) & (d < r1 + 1.5)
            like = near & (np.abs(a.astype(int) - col).max(-1) < 44)
            if like.sum():
                r0, r1 = np.percentile(d[like], 2) - 0.25, np.percentile(d[like], 98) + 0.25
            out.append((r0, r1, col))
            rest[like] = 0
        i = j + 1
    return out, rest


def draw_ring(im, c, r0, r1, col, asp=1.0):
    d = dist(im.shape, c, asp)
    over(im, (d >= r0) & (d < r1), col)


def over(im, m, col):
    col = np.asarray(col, float)
    if not m.any() or (col[..., 3] if col.ndim > 1 else col[3:]).max() <= 0:
        return
    src = np.broadcast_to(col, im[m].shape) if col.ndim == 1 else col
    dst = im[m].astype(float)
    sa, da = src[:, 3:] / 255, dst[:, 3:] / 255
    oa = sa + da * (1 - sa)
    rgb = (src[:, :3] * sa + dst[:, :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    im[m] = np.round(np.concatenate([rgb, oa * 255], 1)).clip(0, 255).astype(np.uint8)


def paste(im, sp, x, y, k=1.0):
    """Sprite with its corner at (x, y), at k of its strength."""
    x, y = int(round(x)), int(round(y))
    h, w = sp.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(im.shape[1], x + w), min(im.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = sp[y0 - y:y1 - y, x0 - x:x1 - x].astype(float).copy()
    s[..., 3] *= k
    v = im[y0:y1, x0:x1]
    m = s[..., 3] > 3
    over(v, m, s[m])


class Part:
    def __init__(self, a, m):
        ys, xs = np.nonzero(m)
        self.y, self.x = ys.min(), xs.min()
        self.sp = np.zeros((ys.max() - self.y + 1, xs.max() - self.x + 1, 4), np.uint8)
        self.sp[ys - self.y, xs - self.x] = a[ys, xs]
        self.n = len(ys)
        w = a[ys, xs, 3].astype(float) + 1
        self.c = np.array([(xs * w).sum(), (ys * w).sum()]) / w.sum()
        self.col = np.average(a[ys, xs].astype(float), 0, w)

    @property
    def size(self):
        return max(self.sp.shape[:2])


def parts(a, floor=6):
    lab, n = nd.label(a[..., 3] > floor, E8)
    return [Part(a, lab == i) for i in range(1, n + 1)]


def match(P, Q, reach=16.0, c=None, out=1.0):
    """Pairs (p, q), and what only one of the two has. c: the parts fly away from it, by about `out` px."""
    pairs, cost = [], []
    for i, p in enumerate(P):
        at = p.c.copy()
        if c is not None:
            v = at - np.array(c) + 0.5
            at = at + v / max(1e-6, np.hypot(*v)) * out
        for j, q in enumerate(Q):
            d = np.hypot(*(q.c - at))
            r = max(p.n, q.n) / max(1, min(p.n, q.n))
            if d <= reach + 0.25 * min(p.size, q.size) and r < 4.5:
                cost.append((d + 3.0 * np.log(r) + np.abs(p.col[:3] - q.col[:3]).mean() * 0.08, i, j))
    a, b = set(), set()
    for _, i, j in sorted(cost):
        if i not in a and j not in b:
            a.add(i), b.add(j), pairs.append((P[i], Q[j]))
    return pairs, [p for i, p in enumerate(P) if i not in a], [q for j, q in enumerate(Q) if j not in b]


def morph(im, p, q, u, k=1.0):
    """The shape between two parts: the outline by signed distance, the shades from the same place inside each, back on the palette."""
    pad = 4
    c = p.c * (1 - u) + q.c * u
    hw = max(p.sp.shape[1], q.sp.shape[1]) + pad
    hh = max(p.sp.shape[0], q.sp.shape[0]) + pad
    x0, y0 = int(np.floor(c[0])) - hw, int(np.floor(c[1])) - hh
    ys, xs = np.mgrid[0:2 * hh + 1, 0:2 * hw + 1]
    res = []
    for s in (p, q):
        sp = np.pad(s.sp, ((hh, hh), (hw, hw), (0, 0)))
        on = sp[..., 3] > 6
        sd = nd.distance_transform_edt(on) - nd.distance_transform_edt(~on)
        idx = nd.distance_transform_edt(~on, return_indices=True)[1]
        X = np.round(xs + x0 - c[0] + s.c[0] - s.x + hw).astype(int).clip(0, sp.shape[1] - 1)
        Y = np.round(ys + y0 - c[1] + s.c[1] - s.y + hh).astype(int).clip(0, sp.shape[0] - 1)
        res.append((sd[Y, X], sp[idx[0][Y, X], idx[1][Y, X]].astype(float)))
    D = res[0][0] * (1 - u) + res[1][0] * u
    col = res[0][1] * (1 - u) + res[1][1] * u
    m = D > 0
    Y, X = np.nonzero(m)
    ok = (X + x0 >= 0) & (X + x0 < im.shape[1]) & (Y + y0 >= 0) & (Y + y0 < im.shape[0])
    Y, X = Y[ok], X[ok]
    if not len(Y):
        return
    cc = col[Y, X]
    cc[:, :3] = np.round(cc[:, :3] / 5) * 5
    cc[:, 3] *= k
    t = np.zeros(im.shape[:2], bool)
    t[Y + y0, X + x0] = True
    o = np.lexsort((X, Y))
    over(im, t, cc[o])


def between(A, B, u, c=None, asp=1.0, reach=16.0, out=0.0, small=16, share=0.62, pop=0.55):
    """The frame at u (0..1) between keys A and B. B None: A goes on and dies out."""
    if u <= 0:
        return A.copy()
    im = np.zeros_like(A)
    if B is None:
        B = np.zeros_like(A)
    ra, a = rings(A, c, asp, share=share) if c is not None else ([], A)
    rb, b = rings(B, c, asp, share=share) if c is not None else ([], B)
    # rings: nearest colour first, and outwards
    left = list(range(len(rb)))
    for r0, r1, col in ra:
        best = min(left, key=lambda j: np.abs(rb[j][2][:3] - col[:3]).mean() + 1.2 * abs(rb[j][0] - r0), default=None)
        if best is not None and np.abs(rb[best][2][:3] - col[:3]).mean() < 70 and abs(rb[best][0] - r0) < 34:
            left.remove(best)
            s0, s1, c2 = rb[best]
            draw_ring(im, c, r0 + (s0 - r0) * u, r1 + (s1 - r1) * u, col * (1 - u) + c2 * u, asp)
        else:
            g = np.array([1, 1, 1, 1 - u])
            draw_ring(im, c, r0 + 5 * u, r1 + 5 * u - (r1 - r0) * 0.4 * u, col * g, asp)
    for j in left:
        s0, s1, c2 = rb[j]
        if u >= pop:
            v = (u - pop) / (1 - pop)
            draw_ring(im, c, s0 - 4 * (1 - v), s1 - 4 * (1 - v), c2 * np.array([1, 1, 1, 0.45 + 0.55 * v]), asp)
    pairs, pa, pb = match(parts(a), parts(b), reach, c if out else None, out)
    for p, q in sorted(pairs, key=lambda z: -z[0].n):
        if max(p.size, q.size) <= small:
            s, o = (p, q) if u < 0.5 else (q, p)
            v = u if s is p else 1 - u
            d = (o.c - s.c) * v
            paste(im, s.sp, s.x + d[0], s.y + d[1], 1 + (o.col[3] / max(1, s.col[3]) - 1) * v if o.col[3] < s.col[3] else 1.0)
        else:
            morph(im, p, q, u)
    for p in pa:
        v = np.zeros(2)
        if out and c is not None:
            v = p.c + 0.5 - np.array(c)
            v = v / max(1e-6, np.hypot(*v)) * out * u
        paste(im, p.sp, p.x + v[0], p.y + v[1], 1 - u)
    for q in pb:
        if u >= pop:
            paste(im, q.sp, q.x, q.y, 0.4 + 0.6 * (u - pop) / (1 - pop))
    return im
