"""Blood for Bloodmail, one cell = one art px, flat tones and hard edges. A jet is a string of drops that left one after another along nearly the same throw: drawn joined, it bends, thins and breaks
the way thrown blood does. pour() moves them under gravity to a floor, where they lie as a splash."""
import math

import numpy as np

INK, DARK, RED, HOT, PALE = (24, 12, 20), (70, 18, 28), (142, 28, 36), (206, 48, 48), (255, 128, 96)


class Sheet:
    def __init__(self, w: int, h: int, n: int): self.f = [np.zeros((h, w, 4), np.uint8) for _ in range(n)]; self.w, self.h, self.n = w, h, n; y, x = np.mgrid[0:h, 0:w]; self.x, self.y = x + 0.5, y + 0.5


class F:                                   # what fxkit.save wants
    def __init__(self, a): self.a = a


def stamp(fields: list, X, Y, x0, y0, r0, x1, y1, r1) -> None:
    """A tapered stroke into a height field (1 in the middle, 0 at the edge)."""
    dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy; m = max(r0, r1) + 1; a, b = int(max(0, min(x0, x1) - m)), int(min(X.shape[1], max(x0, x1) + m + 1)); c, d = int(max(0, min(y0, y1) - m)), int(min(X.shape[0], max(y0, y1) + m + 1))
    if a >= b or c >= d: return
    x, y = X[c:d, a:b], Y[c:d, a:b]; u = np.clip(((x - x0) * dx + (y - y0) * dy) / L2, 0, 1) if L2 > 1e-6 else np.zeros_like(x); r = r0 + (r1 - r0) * u
    v = 1 - np.hypot(x - x0 - dx * u, y - y0 - dy * u) / np.maximum(r, 0.35); np.maximum(fields[c:d, a:b], v, out=fields[c:d, a:b])


def paint(a: np.ndarray, H: np.ndarray, light: float = 1.0) -> None:
    """Three tones from the height field, a dark one underneath and a wet glint on the upper left."""
    m = H > 0; a[m] = (*DARK, 255); up = np.zeros_like(H); up[1:, 1:] = H[:-1, :-1]; core = H > 0.34; a[core] = (*RED, 255); g = (H > 0.2) & (up <= 0.12) & m; a[g] = (*HOT, 255)
    if light > 0.6: p = (H > 0.72) & (up < H - 0.05); a[p] = (*HOT, 255)


def pour(sh: Sheet, jets: list, fps: float, floor: float, g: float = 260.0, seed: int = 1, lie: float = 0.5, puddle: bool = True, drag: float = 0.6) -> None:
    """jets: (start s, how long it runs, x, y, angle deg (0 right, -90 up), speed px/s, thickness, wobble deg)"""
    rng = np.random.default_rng(seed); D = []
    for t0, run, x, y, an, sp, th, wob in jets:
        k = max(2, int(run * 90)); ph = rng.uniform(0, 6.28); string = []
        for i in range(k):
            u = i / (k - 1); v = sp * (1 - 0.55 * u) * rng.uniform(0.93, 1.04); q = math.radians(an + wob * math.sin(ph + u * 5) + rng.uniform(-2.5, 2.5)); string.append((t0 + run * u, x, y, v * math.cos(q), v * math.sin(q), th * (1 - 0.6 * u) * rng.uniform(0.6, 1.15)))
        D.append(string)
    for n in range(sh.n):
        t = n / fps; H = np.zeros((sh.h, sh.w)); S = np.zeros((sh.h, sh.w))
        for string in D:
            prev = None
            for b, x, y, vx, vy, r in string:
                a = t - b
                if a < 0: break
                k = (1 - math.exp(-drag * a)) / drag; px, py = x + vx * k, y + vy * k + g * a * a / 2; size = r * max(0.35, 1 - a * 0.9)
                if py > floor:
                    if puddle:
                        disc = max(0, vy * vy + 2 * g * (floor - y)); land = (-vy + math.sqrt(disc)) / g; since = a - land
                        if since < lie: lx = x + vx * (1 - math.exp(-drag * land)) / drag; w = r * (1.2 + min(1.0, since * 9) * 1.6) * (1 - since / lie) ** 0.5; stamp(S, sh.x, sh.y, lx - w, floor + 0.4, 0.8, lx + w, floor + 0.4, 0.8)
                    prev = None; continue
                q = (px, py, size)
                stamp(H, sh.x, sh.y, *(prev if prev and math.dist(prev[:2], q[:2]) < 4.2 + r else q), *q); prev = q
        paint(sh.f[n], S, 0.0); paint(sh.f[n], H)


def pool(a: np.ndarray, X, Y, cx: float, cy: float, rx: float, ry: float, seed: int = 3, t: float = 0.0, wet: bool = True) -> None:
    """Blood lying on stone: an uneven edge that ran into the joints, one flat dark body, a thin lit rim on the far side."""
    if rx < 1: return
    rng = np.random.default_rng(seed); ph = rng.uniform(0, 6.28, 6); th = np.arctan2((Y - cy) / ry, (X - cx) / rx); e = 1 + sum(k * np.sin(f * th + p) for f, k, p in ((3, 0.10, ph[0]), (5, 0.09, ph[1]), (8, 0.06, ph[2]), (13, 0.05, ph[3])))
    d = np.hypot((X - cx) / rx, (Y - cy) / ry) / e; m = d < 1; a[m] = (*DARK, 255); a[(d < 0.72)] = (96, 22, 32, 255)
    if wet: a[m & (d > 0.8) & (Y < cy - ry * 0.25)] = (*RED, 255); k = (np.floor(X * 0.5 + t * 2) % 7 < 2) & (np.abs(Y - cy) < 0.6) & (d < 0.7); a[k] = (*RED, 255)


def burst(sh: Sheet, groups: list, fps: float, floor: float, g: float = 300.0, seed: int = 1, lie: float = 0.4, streak: float = 0.03) -> None:
    """Blood thrown by a blow. groups: (drops, start s, spread of the start, x, y, angle, half fan deg, slowest, fastest px/s, thinnest, thickest). Each drop is drawn along the way it has just
    come, the slow ones are the thick ones: near the wound they hang together as a torn sheet, further out they are single streaks."""
    rng = np.random.default_rng(seed); D = []
    for n, t0, dt, x, y, an, fan, v0, v1, r0, r1 in groups:
        for i in range(n):
            u = rng.random() ** 0.8; q = math.radians(an + fan * rng.uniform(-1, 1) * (0.55 + 0.45 * rng.random())); v = v0 + (v1 - v0) * u; D.append((t0 + dt * rng.random() ** 1.5, x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), v * math.cos(q), v * math.sin(q), r0 + (r1 - r0) * (1 - u) * rng.uniform(0.6, 1.1)))
    drag = 1.6; P = lambda d, a: (d[1] + d[3] * (1 - math.exp(-drag * a)) / drag, d[2] + d[4] * (1 - math.exp(-drag * a)) / drag + g * a * a / 2)
    for n in range(sh.n):
        t = n / fps; H = np.zeros((sh.h, sh.w)); S = np.zeros((sh.h, sh.w))
        for d in D:
            a = t - d[0]
            if a < 0: continue
            x, y = P(d, a)
            if y >= floor and lie <= 0: continue
            if y >= floor:
                lo, hi = 0.0, a
                for _ in range(12): m = (lo + hi) / 2; lo, hi = (m, hi) if P(d, m)[1] < floor else (lo, m)
                since = a - hi
                if since < lie: lx = P(d, hi)[0]; w = d[5] * (1.0 + min(1.0, since * 14) * 1.4) * (1 - since / lie) ** 0.5; stamp(S, sh.x, sh.y, lx - w, floor + 0.4, 0.8, lx + w, floor + 0.4, 0.8)
                continue
            r = d[5] * max(0.3, 1 - a * 1.1); q = P(d, max(0.0, a - streak * (1 + 0.6 * (r < 1.2)))); stamp(H, sh.x, sh.y, *q, r * 0.45, x, y, r)
        paint(sh.f[n], S, 0.0); paint(sh.f[n], H)
