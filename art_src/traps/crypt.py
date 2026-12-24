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


def sword() -> np.ndarray:
    p = Pic(36, 36); d = lambda a, b: (4.5 + a * 0.7071 + b * 0.7071, 31.5 - a * 0.7071 + b * 0.7071)                                                                  # a along the sword from the pommel, b across it
    p.poly([d(12, -3.1), d(33, -2.7), d(39, 0), d(12, 0)], (232, 238, 246)); p.poly([d(12, 0), d(39, 0), d(33, 2.7), d(12, 3.1)], (128, 142, 164)); p.poly([d(13, -0.6), d(32, -0.5), d(32, 0.5), d(13, 0.6)], (74, 84, 104))
    p.poly([d(12, -3.1), d(33, -2.7), d(33, -1.8), d(12, -2.1)], (255, 255, 255)); p.poly([d(2.5, -1.6), d(10, -1.6), d(10, 1.6), d(2.5, 1.6)], (110, 58, 38))
    for i in (3.5, 6, 8.5): p.poly([d(i, -1.6), d(i + 1, -1.6), d(i + 1, 1.6), d(i, 1.6)], (66, 32, 26))
    p.poly([d(9.4, -7), d(12.4, -7.6), d(12.4, 7.6), d(9.4, 7)], (206, 146, 58)); p.poly([d(11.4, -7.4), d(12.4, -7.6), d(12.4, 7.6), d(11.4, 7.4)], (252, 214, 122)); p.poly([d(-0.6, 0), d(1, -2.4), d(3, 0), d(1, 2.4)], (236, 184, 84)); return p.rim().a


def trap() -> np.ndarray:
    p = Pic(36, 36); x, y = p.x, p.y; p.box(17, 1, 3, 13, (92, 96, 110)); p.box(17, 1, 1, 13, (150, 156, 170)); p.box(13, 1, 11, 2, (70, 74, 88))
    b = (np.hypot(x - 18, y - 8) < 15) & (y > 11.5) & (np.hypot(x - 18, y - 1.5) > 10.4); p.put(b, (150, 162, 182)); p.put(b & (np.hypot(x - 18, y - 8) > 11.8), (242, 247, 252)); p.put(b & (np.hypot(x - 18, y - 8) > 11.8) & (x > 23), (196, 206, 220)); p.put(b & (np.hypot(x - 18, y - 1.5) < 11.6), (96, 106, 126))
    p.box(15, 11, 7, 3, (206, 146, 58)); p.box(15, 11, 7, 1, (252, 214, 122)); p.rim()
    for cx, tall, wide, lean in ((6.5, 14, 4.2, 1.0), (18, 10, 4.6, 0.0), (29.5, 14, 4.2, -1.0), (12, 8, 3.6, 0), (24, 8, 3.6, 0)):
        for c, q in (((58, 14, 14), 1.16), ((196, 44, 20), 1.0), ((248, 132, 32), 0.7), ((255, 226, 130), 0.4)):
            t = (35 - y) / (tall * q); m = (t >= 0) & (t <= 1); p.put(m & (np.abs(x - cx - lean * t * t * 3) < wide * q * np.sqrt(np.clip(0.35 + t * 3, 0, 1)) * (1 - t) ** 0.75), c)
    return p.a


def gate() -> np.ndarray:
    p = Pic(36, 36); x, y = p.x, p.y; s = [(52, 56, 68), (86, 92, 106), (122, 130, 144), (168, 176, 188)]
    arch = lambda r, top: ((np.hypot(x - 18, y - 15) < r) & (y < 15)) | ((np.abs(x - 18) < r) & (y >= 15) & (y < top)); p.put(arch(15, 32), s[1])
    ang = np.arctan2(15 - y, x - 18); ring = arch(15, 32) & ~arch(9.6, 33); st = np.where(y < 15, np.floor(ang / math.pi * 7), 20 + np.floor((y - 15) / 4.4)).astype(int); p.put(ring & (st % 2 == 0), s[2])
    p.put(ring & (y < 15) & (np.hypot(x - 18, y - 15) > 13.6), s[3]); p.put(ring & (y >= 15) & (np.floor((y - 15) % 4.4) == 0), s[0]); p.put(ring & (np.hypot(x - 18, y - 15) < 10.8) & (y < 15), s[0])
    p.put(arch(9.6, 32), (12, 10, 18)); p.put(arch(9.6, 32) & (y > 22), (40, 24, 26)); p.put(arch(9.6, 32) & (y > 26), (92, 46, 30)); p.put(arch(9.6, 32) & (y > 29.5), (176, 98, 44))
    for bx in (12, 18, 24): p.put((np.abs(x - bx) < 1) & arch(9.6, 21), (112, 118, 132)); p.put((np.abs(x - bx) < 1 - (y - 21) / 3) & (y >= 21) & (y < 24), (150, 156, 170))
    p.box(8, 14, 20, 2, (90, 96, 110)); p.box(16, 0, 5, 5, s[3]); p.box(17, 1, 3, 3, (190, 44, 40)); p.box(1, 32, 34, 3, s[2]); p.box(1, 32, 34, 1, s[3]); return p.rim().a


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
