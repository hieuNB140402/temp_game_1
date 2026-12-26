"""Black feathers as heavy as nails (Task 20.182): what the attack effects of both skills are made of, on top of plume.py and flight.py.
nail(): one long stiff feather with a bone quill; down(): the soft black fluff that bursts out where one goes in; tear(): a ragged claw mark;
threads(): the air behind a wing or a claw, a few long lines on the real way of the part, never a cloud of scraps."""
import math

import numpy as np

from plume import BLOOD, BONE, COAL, EDGE, GORE, INK, NIGHT, PALE, RED, SHEEN, SLATE, WINE, Pic


def nail(p: Pic, x: float, y: float, ang: float, L: float, tone: int = 0, seed: int = 0, cut: tuple = (0.0, 1.0), wear: float = 0.0) -> None:
    """Its point at (x, y), pointing along ang. cut: which part of the length is seen, 0 = the point, 1 = the quill's end. wear 0..1: it falls to scraps."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); w = p._win(x - c * L - 9, y - s * L - 9, x + 9, y + 9) if c >= 0 and s >= 0 else p._win(min(x, x - c * L) - 9, min(y, y - s * L) - 9, max(x, x - c * L) + 9, max(y, y - s * L) + 9)
    if w is None: return
    dx, dy = p.x[w] - x, p.y[w] - y; u, v = -(dx * c + dy * s) / L, -dx * s + dy * c; v = v + L * 0.05 * (1 - (2 * u - 1) ** 2) * (1 if seed % 2 else -1); W = max(1.9, L * 0.118)       # a slight bow, as a flight feather has
    form = np.where(u < 0.30, np.clip(u / 0.30, 0, 1) ** 0.8, 1.0 - 0.72 * np.clip((u - 0.30) / 0.54, 0, 1) ** 1.3); rag = np.random.default_rng(seed + 9).uniform(0.72, 1.18, 64)[np.clip(((u * L + np.abs(v) * 0.9) / 2.6).astype(int), 0, 63)]; up, lo = W * 0.42 * form, W * form * rag; side = np.where(v < 0, up, lo)
    split = np.mod(u * L + np.abs(v) * 1.2 + seed * 3.7, 11.0) < 1.5; q = np.random.default_rng(seed + 5).random(p.x[w].shape)
    on = (u > 0) & (u < 0.82) & (np.abs(v) <= side) & ~(split & (v > side * 0.3) & (side > 1.6)); quill = (np.abs(v) <= 0.6) & (u > 0.0) & (u <= 1.0); see = (u >= cut[0]) & (u <= cut[1]) & (q >= wear)
    a = p.a[w]; hi, mid = (EDGE, SLATE) if tone else (SHEEN, NIGHT)
    rim = (u > -0.02) & (u < 0.84) & (np.abs(v) <= side + 0.8) & ~on; a[rim & see] = (*INK, 255)
    a[on & see] = (*COAL, 255); a[on & see & (v < 0)] = (*mid, 255); a[on & see & (v < 0) & (-v > up - 1.05)] = (*hi, 255); a[quill & see] = (*(SHEEN if tone else SLATE), 255); a[quill & see & (u > 0.84)] = (*BONE, 255); a[quill & see & (u > 0.96)] = (*PALE, 255)
    a[on & see & (u < 0.10)] = (*SHEEN, 255)                                                                   # the point is hard: it catches the light


class Down:
    """Soft black fluff: torn small feathers and tufts, thrown out fast, stopped by the air, then sinking, swinging."""

    def __init__(self, seed: int, n: int, ang: tuple, speed: tuple, size=(3.0, 7.5), life=(0.45, 0.95), t0=(0.0, 0.03), spread: float = 4.0):
        r = np.random.default_rng(seed)
        self.f = [(math.radians(r.uniform(*ang)), r.uniform(*speed), r.uniform(*size), r.uniform(*life), r.uniform(*t0), r.uniform(-spread, spread), r.uniform(-spread, spread), r.uniform(0, 6.28), r.uniform(-500, 500), i) for i in range(n)]

    def draw(self, p: Pic, ox: float, oy: float, t: float, floor: float = 1e9) -> None:
        for a, v, z, lf, t0, x0, y0, ph, sp, i in self.f:
            q = t - t0
            if q <= 0 or q >= lf: continue
            d = v * (1 - math.exp(-7.5 * q)) / 7.5; sway = min(1.0, q / 0.2); x = ox + x0 + d * math.cos(a) + 2.4 * sway * math.sin(7 * q + ph); y = min(floor - 1, oy + y0 + d * math.sin(a) + 34 * q * q + 5 * q); k = min(1.0, (lf - q) / 0.2); spin = sp * (1 - math.exp(-3 * q)) / 3
            if i % 3 == 0:   # a tuft
                for e in range(4): b = ph + spin / 57 + e * 1.45; p.stroke([(x, y, 1.6 * k), (x + z * 0.42 * k * math.cos(b), y + z * 0.42 * k * math.sin(b), 0.9)], (COAL, NIGHT, INK, SLATE)[e])
            else: p.feather(x, y, math.degrees(a) + spin, max(3.0, z * (0.55 + 0.45 * k)), max(1.6, z * 0.42 * k), 1.1 * math.sin(9 * q + ph), math.cos(8 * q + ph), i % 2, seed=i)


def tear(p: Pic, pts: list, w: float, t: float, run: float, seed: int, hold: float = 0.16, shut: float = 0.24) -> None:
    """A claw mark: cloth and hide torn along pts, opened in `run` s from the first point, black inside, its lips dark red; frayed threads stand off it; then it closes."""
    if t <= 0 or t > run + hold + shut: return
    r = np.random.default_rng(seed); N = 26; P = np.array(pts, float); far = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; far /= far[-1]; at = lambda u: (np.interp(u, far, P[:, 0]), np.interp(u, far, P[:, 1]))
    b = min(1.0, t / run); c = min(1.0, max(0.0, (t - run - hold) / shut)); jag = np.convolve(r.uniform(-1.6, 1.6, N + 3), (0.25, 0.5, 0.25), 'valid'); wid = np.convolve(r.uniform(0.2, 1.5, N + 3), (0.2, 0.6, 0.2), 'valid'); row = []
    for k in range(N + 1):
        u = k / N
        if u > b or u < 0.75 * c: continue
        (x, y), (x1, y1) = at(u), at(min(1.0, u + 0.04)); (x0, y0) = at(max(0.0, u - 0.04)); d = math.hypot(x1 - x0, y1 - y0) + 1e-6; nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        z = w * wid[k] * math.sin(math.pi * u ** 0.75) ** 0.8 * (1 - 0.8 * c) - 0.6; row.append((x + nx * jag[k] * 0.9, y + ny * jag[k] * 0.9, z, nx, ny, k))
    for g, col in ((1.6, INK), (0.6, BLOOD if t < run + 0.06 else GORE), (-0.8, WINE), (-1.6, INK)): p.stroke([(x, y, max(0.0, z + g)) for x, y, z, *_ in row if z + g > 0.4], col)
    for x, y, z, nx, ny, k in row:                                                                             # a few long frayed threads, all hanging the way the claw went
        if k in (7, 13, 18) and c < 0.7: ln = (5.0 + 3.0 * wid[k]) * (1 - c) * min(1.0, t / 0.12); (xe, ye) = at(min(1.0, k / N + 0.3)); d = math.hypot(xe - x, ye - y) + 1e-6; e = 1 if k == 13 else -1; p.stroke([(x + e * nx * z / 2, y + e * ny * z / 2, 1.2), (x + (xe - x) / d * ln * 0.6 + e * nx * (z / 2 + 2.2), y + (ye - y) / d * ln * 0.6 + e * ny * (z / 2 + 2.2), 0.9), (x + (xe - x) / d * ln + e * nx * (z / 2 + 2.0), y + (ye - y) / d * ln + 1.5 + e * ny * (z / 2 + 2.0), 0.6)], NIGHT)
    if 0 < b < 1 and row: x, y, z, *_ = row[-1]; p.dot(x, y, 2.6, EDGE)                                        # the talon at the head of it


def threads(p: Pic, ways: list, tail_tone=SLATE) -> None:
    """ways: [(points from the oldest to the newest, width)]: long lines that swell towards the part that drew them, and end in nothing."""
    for pts, w in ways:
        n = len(pts)
        if n < 4: continue
        q = [(x, y, w * (k / (n - 1)) ** 0.9 * min(1.0, (n - 1 - k) / 2.0 + 0.4)) for k, (x, y) in enumerate(pts)]
        p.stroke([(x, y, z + 1.1 * min(1.0, 1.4 * z)) for x, y, z in q], INK); p.stroke([(x, y, z) for x, y, z in q if z > 0.4], tail_tone)
        if w > 1.7: p.stroke([(x, y - 0.6, 0.7) for x, y, z in q[n // 2:-1]], SHEEN)
