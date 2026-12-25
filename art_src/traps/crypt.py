"""The Treasure Hunt's map as a plan of the crypt seen from above (the owner's choice, 2026-12-24): one sheet, assets/sprites/ui/crypt_map.png. python -I crypt.py <out dir>.
4 frames of ground for each vault (ash, water, lava; 128 x 128, they join on every side), the rooms in 5 lights, the boss's room, causeway slabs, rock for the edges, a torch and three
signs. One cell is 4 px on the map (signs 2 px). Prints the places for TreasureMap.PIECE."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

INK = (10, 9, 14); rng = np.random.default_rng(11); T = 128
GY, GX = np.mgrid[0:T, 0:T]


def noise(n: int, seed: int) -> np.ndarray:
    """Smooth noise that joins on every side, n cells across, 0..1."""
    g = np.random.default_rng(seed).random((n, n)); u, v = GX * n / T, GY * n / T; x, y = u.astype(int), v.astype(int); a, b = u - x, v - y; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    at = lambda i, j: g[(y + j) % n, (x + i) % n]
    return (at(0, 0) * (1 - a) + at(1, 0) * a) * (1 - b) + (at(0, 1) * (1 - a) + at(1, 1) * a) * b


def cracks(n: int, seed: int) -> np.ndarray:
    """How far a cell is from the line between two stones (joins on every side)."""
    p = np.random.default_rng(seed).random((n, 2)) * T; d = []
    for x, y in p:
        dx = np.abs(GX - x); dy = np.abs(GY - y); d.append(np.hypot(np.minimum(dx, T - dx), np.minimum(dy, T - dy) * 1.35))
    d = np.sort(np.array(d), 0); return d[1] - d[0]


def steps(v: np.ndarray, cuts: list, cols: list) -> np.ndarray:
    return np.array(cols, np.uint8)[np.digitize(v, cuts)]


def ground(kind: str, k: int) -> np.ndarray:
    ph = k / 4 * math.tau
    if kind == "water":                                                                # drowned flagstones, ripples of light over them
        c = cracks(46, 5); base = steps(noise(7, 1) * 0.6 + noise(17, 2) * 0.4, [0.38, 0.55], [(10, 24, 32), (13, 31, 40), (17, 39, 48)]); base[c < 1.5] = (7, 17, 25)
        w = np.sin(GY / T * math.tau * 11 + 1.6 * np.sin(GX / T * math.tau * 5 + ph) + noise(9, 3) * 9) ; m = (w > 0.97) & (noise(13, 4) > 0.62); base[m] = (36, 74, 84); base[(w > 0.9) & (noise(11, 8) > 0.64) & ~m] = (24, 55, 66); return base
    if kind == "ash":                                                                  # grey dust in drifts, embers that glow and go
        d = noise(9, 11) * 0.55 + noise(21, 12) * 0.3 + 0.15 * (0.5 + 0.5 * np.sin((GY * 3 + 6 * np.sin(GX / T * math.tau)) / T * math.tau)); base = steps(d, [0.36, 0.5, 0.64], [(19, 17, 20), (25, 22, 25), (32, 28, 30), (40, 35, 36)])
        r = np.random.default_rng(13)
        for i in range(90):
            x, y = r.integers(0, T, 2)
            if i < 50: base[y, x] = (52, 46, 46); continue
            g = math.sin(ph + i * 1.7); base[y, x] = (214, 104, 40) if g > 0.4 else (132, 48, 26) if g > -0.4 else (66, 32, 26)
        return base
    c = cracks(30, 21); n = noise(15, 22); base = steps(n, [0.4, 0.62], [(20, 13, 15), (27, 17, 19), (35, 22, 23)])                                                    # black crust, fire in the cracks
    heat = np.clip(2.3 - c, 0, 3) * (0.55 + 0.45 * np.sin(noise(6, 23) * 9 + ph)); base[heat > 0.35] = (56, 19, 18); base[heat > 1.1] = (112, 32, 19); base[heat > 1.85] = (178, 66, 24); return base


STONE = {"dark": [(24, 26, 34), (34, 37, 46), (45, 49, 59), (58, 63, 74), (76, 82, 93)], "gone": [(15, 16, 22), (20, 22, 29), (26, 28, 36), (32, 35, 43), (41, 44, 53)],
         "lit": [(40, 34, 38), (64, 56, 56), (90, 80, 74), (118, 105, 92), (158, 142, 118)], "here": [(58, 36, 24), (104, 68, 34), (150, 102, 44), (190, 138, 62), (238, 198, 112)],
         "walked": [(30, 26, 28), (46, 39, 38), (62, 52, 47), (82, 68, 58), (112, 92, 70)]}
RED = {"dark": [(58, 14, 20), (84, 22, 26)], "gone": [(34, 12, 17), (46, 15, 20)], "lit": [(112, 20, 26), (154, 34, 34)], "here": [(134, 26, 26), (182, 46, 38)], "walked": [(74, 18, 22), (100, 26, 28)]}


class Pic:
    def __init__(self, w: int, h: int): self.a = np.zeros((h, w, 4), np.uint8); self.w, self.h = w, h; self.y, self.x = np.mgrid[0:h, 0:w] + 0.5
    def box(self, x, y, w, h, c): self.a[max(0, y):y + h, max(0, x):x + w] = (*c, 255)
    def put(self, m, c): self.a[m] = (*c, 255)
    def poly(self, pts, c):
        m = np.zeros((self.h, self.w), bool); j = len(pts) - 1
        for i in range(len(pts)):
            (xi, yi), (xj, yj) = pts[i], pts[j]
            if yi != yj: m ^= ((yi > self.y) != (yj > self.y)) & (self.x < (xj - xi) * (self.y - yi) / (yj - yi) + xi)
            j = i
        self.put(m, c)
    def rim(self, c=INK):
        m = self.a[..., 3] > 0; g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; self.put(g & ~m, c); return self


def room(state: str, boss: bool = False) -> np.ndarray:
    """A floor of flagstones on a foundation, broken walls on its four corners, open on every side for the causeways."""
    w, h = (34, 30) if boss else (28, 26); s = STONE[state]; p = Pic(w, h); r = np.random.default_rng(5 if boss else 3); x0, y0, x1, y1 = 1, 4, w - 1, h - 5
    p.box(x0, y1, x1 - x0, 4, s[0])                                                    # the foundation's front, in blocks
    for x in range(x0 + 4, x1, 6): p.box(x, y1, 1, 4, INK)
    p.box(x0, y1, x1 - x0, 1, s[1]); p.box(x0, y0, x1 - x0, y1 - y0, s[1])
    y = y0; row = 0
    while y < y1:                                                                      # flagstones: each its own tone, a light edge above
        x = x0 - (3 if row % 2 else 0); hh = min(5, y1 - y)
        while x < x1:
            a, b = max(x0, x), min(x1, x + 7); c = tuple(int(q * k) for q, k in zip(s[1], (1.18, 1.18, 1.16))) if r.random() < 0.35 else s[1]
            p.box(a, y, b - a, hh, c); p.box(b - 1, y, 1, hh, s[0]); x += 7
        p.box(x0, y + 4, x1 - x0, 1, s[0]) if hh == 5 else None
        y += 5; row += 1
    if boss: c = RED[state]; p.box(w // 2 - 4, y0, 8, y1 - y0, c[0]); p.box(w // 2 - 3, y0, 6, y1 - y0, c[1]); p.box(w // 2 - 4, y1, 8, 2, c[0])
    n = 9 if boss else 7
    for left in (True, False):                                                         # the corner walls: the back ones show their face, the front ones only their top
        x = x0 if left else x1 - n; e = x0 if left else x1 - 3; tall = 1 if state == "gone" else 4
        p.box(x, y0 - tall + 1, n, tall + 3, s[1]); p.box(x, y0 - tall + 1, n, 2, s[4]); p.box(x, y0 + 3, n, 1, INK)
        for k in range(3): p.box(x + 1 + (k * 3), y0 - tall + 3 + k % 2, 2, 1, s[2])
        p.box(e, y0 + 3, 3, 4, s[3]); p.box(e + (2 if left else 0), y0 + 3, 1, 4, s[1])
        p.box(x, y1 - 3, n, 3, s[3]); p.box(x, y1 - 3, n, 1, s[4]); p.box(e, y1 - 7, 3, 4, s[3]); p.box(x, y1, n, 3, s[1]); p.box(x + n // 2, y1, 1, 3, s[0])
        q = x + n - 1 if left else x; p.box(q, y0 - tall + 1, 1, 1 + int(r.integers(0, 2)), s[2]); p.box(q, y1 - 3, 1, 1, s[1])                       # chipped ends
        if boss and state != "gone":                                                   # horns on the back walls
            m = x + n // 2; p.box(m - 1, 0, 3, 3, s[4]); p.box(m - 2 if left else m + 2, 0, 1, 2, s[3])
    if state == "gone":                                                                # stones that fell away
        for _ in range(9): a, b = int(r.integers(x0 + 6, x1 - 7)), int(r.integers(y0 + 1, y1 - 2)); p.box(a, b, int(r.integers(1, 4)), 1, INK)
    return p.rim().a


def slab(state: str, k: int) -> np.ndarray:
    s = STONE[state]; r = np.random.default_rng(40 + k); p = Pic(9, 9); w, h = [(7, 5), (6, 5), (7, 4)][k]; x, y = (9 - w) // 2, 1
    p.box(x, y + h, w, 2, s[0]); p.box(x, y, w, h, s[2]); p.box(x, y, w, 1, s[4] if state != "gone" else s[3]); p.box(x, y + h - 1, w, 1, s[1])
    for _ in range(3): p.box(x + 1 + int(r.integers(0, w - 2)), y + 1 + int(r.integers(0, h - 2)), 1, 1, s[int(r.choice([1, 3]))])
    if k == 1: p.box(x, y, 1, 1, s[1]); p.box(x + w - 1, y + h - 1, 1, 1, s[0])
    return p.a


def footing() -> np.ndarray:
    p = Pic(11, 11); p.box(1, 0, 9, 11, INK); p.box(0, 1, 11, 9, INK); return p.a


def rock(k: int) -> np.ndarray:
    """A lump of the cave's rock, faceted, lit from above."""
    w, h = [(30, 22), (24, 26), (34, 18)][k]; r = np.random.default_rng(60 + k); p = Pic(w, h); n = 11; c = [(17, 17, 23), (25, 25, 32), (35, 35, 43), (47, 47, 55)]
    pts = [(w / 2 + (w / 2 - 1.5) * r.uniform(0.78, 1) * math.cos(i / n * math.tau), h / 2 + (h / 2 - 1.5) * r.uniform(0.78, 1) * math.sin(i / n * math.tau)) for i in range(n)]; mid = (w * 0.46, h * 0.4)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]; up = -((a[1] + b[1]) / 2 - h / 2) / (h / 2); p.poly([a, b, mid], c[int(np.clip(round(1.4 + 1.5 * up + r.uniform(-0.5, 0.5)), 0, 3))])
    return p.rim().a


def torch(k: int) -> np.ndarray:
    p = Pic(9, 14); f = [(118, 26, 16), (222, 84, 24), (250, 176, 58), (255, 240, 180)]; sway = math.sin(k / 6 * math.tau) * 1.1; tall = 7.5 + 1.2 * math.sin(k / 6 * math.tau * 2 + 1)
    p.box(4, 9, 1, 5, (84, 58, 36)); p.box(3, 9, 3, 1, (120, 110, 100))
    for c, w, q in ((0, 3.3, 1.0), (1, 2.5, 0.82), (2, 1.6, 0.6), (3, 0.8, 0.34)):
        t = (9.0 - p.y) / (tall * q); m = (t >= 0) & (t <= 1); p.put(m & (np.abs(p.x - 4.5 - sway * t * t * 1.4) < w * np.sqrt(np.clip(t * 6, 0, 1)) * (1 - t) ** 0.8 + 0.1), f[c])
    return p.a


IRON = [(30, 29, 36), (54, 53, 62), (88, 88, 98), (134, 134, 142), (212, 206, 194)]      # from the shadow to the honed edge
STEEL = [(132, 130, 138), (190, 188, 188), (240, 234, 220)]                                   # a blade that must be seen in a dark room
RUST = [(48, 32, 28), (92, 62, 46), (146, 104, 74), (196, 154, 110)]                         # the copper of the stone kit
BLOOD = [(70, 12, 16), (128, 20, 22), (178, 38, 30)]
EMBER = [(92, 26, 18), (184, 62, 24), (240, 138, 48)]


def sword() -> np.ndarray:
    """A fight: a long notched war sword, black iron with a honed edge, blood along it, a guard of two horns, an ember in the pommel."""
    p = Pic(36, 36); d = lambda a, b: (4.2 + a * 0.7071 + b * 0.7071, 31.8 - a * 0.7071 + b * 0.7071)      # a along the sword from the pommel, b across it
    p.poly([d(11, -2.9), d(34, -2.7), d(41.5, 0), d(11, 0)], STEEL[1]); p.poly([d(11, 0), d(41.5, 0), d(34, 2.7), d(11, 2.9)], STEEL[0])
    p.poly([d(11, -2.9), d(34, -2.7), d(41.5, 0), d(33, -1.4), d(11, -1.6)], STEEL[2]); p.poly([d(11, -0.8), d(31, -0.6), d(31, 0.6), d(11, 0.8)], IRON[1])      # the honed edge, the groove
    p.poly([d(26, 2.9), d(34, 2.7), d(41.5, 0), d(34, 1.0), d(26, 1.3)], BLOOD[1]); p.poly([d(33, 2.8), d(41.5, 0), d(35, 0.8)], BLOOD[2])
    for a, b in ((20, -3.2), (28, -3.1), (19, 3.2)): p.a[(np.hypot(p.x - d(a, b)[0], p.y - d(a, b)[1]) < 1.05)] = 0                                              # bites out of the edges
    p.poly([d(2, -1.4), d(9, -1.4), d(9, 1.4), d(2, 1.4)], RUST[0])
    for a in (3.4, 5.8, 8.2): p.poly([d(a, -1.4), d(a + 1.1, -1.4), d(a + 1.1, 1.4), d(a, 1.4)], RUST[1])
    p.poly([d(8.6, -3.4), d(11.8, -3.4), d(11.8, 3.4), d(8.6, 3.4)], RUST[1]); p.poly([d(10.6, -3.4), d(11.8, -3.4), d(11.8, 3.4), d(10.6, 3.4)], RUST[3])
    for q in (-1, 1): p.poly([d(8.6, q * 3), d(11.8, q * 3), d(12.6, q * 6.4), d(16.6, q * 9.2), d(11.4, q * 8.4), d(9.2, q * 5.8)], RUST[3 if q < 0 else 2])       # horns that bend towards the point
    p.poly([d(12.4, -6.2), d(16.6, -9.2), d(12.8, -7.6)], IRON[4]); m = np.hypot(p.x - 5, p.y - 31) < 3.1; p.put(m, IRON[1]); p.put(m & (p.x + p.y < 35), IRON[3]); p.rim()
    p.box(4, 30, 2, 2, EMBER[2]); p.box(5, 31, 1, 1, EMBER[1]); return p.a


def trap() -> np.ndarray:
    """A trap: a crescent blade on two chains over a slot of spikes, blood on the edge, embers in the dark under it."""
    p = Pic(36, 36); x, y = p.x, p.y
    for cx in (13, 22):                                                                # chains
        for k in range(4): (p.box(cx, k * 3 - 1, 1, 3, IRON[3]) if k % 2 else (p.box(cx - 1, k * 3 - 1, 3, 3, IRON[2]), p.box(cx, k * 3, 1, 1, INK)))
    out = np.hypot((x - 18) * 0.94, y - 4.5); cut = np.hypot((x - 18) * 0.80, y - 0.2); b = (out < 16.2) & (cut > 10.3) & (y > 7.0); p.put(b, IRON[1])            # an anchor's crescent, its horns up
    p.put(b & (out > 10.6), IRON[2]); p.put(b & (out > 12.4), STEEL[0]); p.put(b & (out > 13.8), STEEL[2]); p.put(b & (cut < 11.4), IRON[0])
    p.poly([(11.5, 9), (24.5, 9), (22, 14), (14, 14)], IRON[1]); p.poly([(11.5, 9), (24.5, 9), (24, 10.2), (12, 10.2)], IRON[3]); p.box(17, 11, 2, 2, RUST[3]); p.box(12, 9, 2, 1, RUST[2]); p.box(22, 9, 2, 1, RUST[2])
    p.put(b & (out > 13.0) & (x > 20) & (x < 27.5) & (np.sin(x * 1.9) > -0.7), BLOOD[1]); p.put(b & (out > 14.7) & (x > 21) & (x < 26), BLOOD[2]); p.rim()
    p.box(22, 20, 1, 4, BLOOD[2]); p.box(25, 18, 1, 3, BLOOD[1])
    p.box(2, 30, 32, 5, IRON[0]); p.box(2, 34, 32, 1, IRON[1]); p.box(2, 30, 32, 1, INK); p.box(4, 32, 28, 2, EMBER[0]); p.box(8, 33, 20, 1, EMBER[1])
    for k, cx in enumerate((5.5, 11.5, 17.5, 23.5, 29.5)):                             # spikes out of the slot
        t = (4, 6, 5, 6, 4)[k]; p.poly([(cx - 2.6, 33), (cx + 3.4, 33), (cx + 0.4, 32 - t)], INK); p.poly([(cx - 1.4, 33), (cx + 0.6, 33), (cx + 0.4, 33 - t)], IRON[4]); p.poly([(cx + 0.4, 33), (cx + 2.2, 33), (cx + 0.4, 33 - t)], IRON[2])
    p.box(1, 30, 1, 5, INK); p.box(34, 30, 1, 5, INK); p.box(1, 35, 34, 1, INK); return p.a


def gate() -> np.ndarray:
    """The way in: a pointed arch of cut stone, a skull on its key, the portcullis drawn up like teeth over steps that go down to the embers."""
    p = Pic(36, 36); x, y = p.x, p.y; s = [(34, 33, 42), (58, 57, 68), (86, 86, 96), (126, 124, 128), (172, 166, 158)]
    def arch(w, top, base): h = 15.5; t = np.clip((top + h - y) / h, 0, 1); return (np.abs(x - 18) < w * np.sqrt(np.clip(1 - t ** 1.55, 0, 1)) + 0.02) & (y > top) & (y < base)
    out = arch(15.0, 3.0, 33); hole = arch(9.2, 9.0, 33); p.put(out, s[2]); lit = out & ~arch(13.4, 4.8, 34); p.put(lit & (x < 18), s[4]); p.put(lit & (x >= 18), s[1])
    p.put(out & (x > 18) & ~lit & (np.abs(x - 18) > 11.4), s[1]); ang = np.arctan2(18 - y, x - 18); seam = np.where(y < 17, np.abs((ang / math.pi * 8) % 1 - 0.5) > 0.44, (y - 17) % 5 < 1); p.put(out & ~hole & seam & (np.abs(x - 18) > 2.5), s[0])
    p.put(out & arch(10.4, 7.6, 33) & ~hole, s[0]); p.put(hole, (9, 8, 14))
    for k, (top, w, c) in enumerate(((23, 5.2, EMBER[2]), (25, 6.4, EMBER[1]), (27, 7.4, (132, 40, 22)), (29, 8.4, EMBER[0]), (31, 9.2, (52, 26, 28)))): p.put(hole & (y > top) & (y < top + 2) & (np.abs(x - 18) < w), c); p.put(hole & (y > top + 1) & (y < top + 2) & (np.abs(x - 18) < w), tuple(int(q * 0.6) for q in c))
    for cx in (11, 14.5, 18, 21.5, 25):
        m = hole & (np.abs(x - cx) < 0.9); p.put(m & (y < 19), IRON[3]); p.put(m & (y < 19) & (x > cx), IRON[1]); p.put(hole & (np.abs(x - cx) < 1.6 - (y - 19) / 2.2) & (y >= 19) & (y < 22), IRON[4])
    p.put(hole & (y > 14) & (y < 16), IRON[2]); p.put(hole & (y > 15) & (y < 16), IRON[0]); p.box(1, 32, 34, 3, s[2]); p.box(1, 32, 34, 1, s[4]); p.box(1, 34, 34, 1, s[0])
    for k in (9, 18, 27): p.box(k, 33, 1, 2, s[0])
    for q in (-1, 1): p.poly([(18 + q * 15, 20), (18 + q * 17.2, 13), (18 + q * 14, 16)], s[3 if q < 0 else 1])                                                   # thorns of stone on the shoulders
    p.rim(); b = [(150, 134, 106), (206, 192, 160), (238, 228, 200)]
    p.box(14, 1, 8, 7, INK); p.box(15, 8, 6, 3, INK); p.box(15, 2, 6, 5, b[1]); p.box(15, 2, 6, 1, b[2]); p.box(16, 7, 4, 3, b[0]); p.box(16, 4, 1, 2, INK); p.box(19, 4, 1, 2, INK); p.box(17, 8, 1, 2, INK); p.box(15, 6, 1, 1, b[0]); p.box(20, 5, 1, 2, b[0])
    p.box(12, 0, 2, 3, b[0]); p.box(22, 0, 2, 3, b[0]); p.box(12, 0, 1, 1, b[2]); p.box(23, 0, 1, 1, b[1]); return p.a


def main() -> None:
    np.seterr(invalid="ignore")
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); pics = []
    for t in ("ash", "water", "lava"):
        for k in range(4): a = np.full((T, T, 4), 255, np.uint8); a[..., :3] = ground(t, k); pics.append((f"{t}{k}", a))
    for s in STONE: pics += [(f"room_{s}", room(s)), (f"boss_{s}", room(s, True))] + [(f"slab_{s}{k}", slab(s, k)) for k in range(3)]
    pics += [("foot", footing())] + [(f"rock{k}", rock(k)) for k in range(3)] + [(f"torch{k}", torch(k)) for k in range(6)] + [("sword", sword()), ("trap", trap()), ("gate", gate())]
    W, x, y, h, at = 520, 0, 0, 0, {}
    for n, a in sorted(pics, key=lambda q: -q[1].shape[0]):
        if x + a.shape[1] > W: x, y, h = 0, y + h + 2, 0
        at[n] = (x, y, a.shape[1], a.shape[0]); x += a.shape[1] + 2; h = max(h, a.shape[0])
    sheet = np.zeros((y + h, W, 4), np.uint8)
    for n, a in pics: X, Y, w, q = at[n]; sheet[Y:Y + q, X:X + w] = a
    Image.fromarray(sheet).save(out / "crypt_map.png"); print(sheet.shape)
    print("const PIECE: Dictionary = {" + ", ".join(f'"{n}": Rect2({a}, {b}, {c}, {d})' for n, (a, b, c, d) in at.items()) + "}")


main()
