"""The Ash Throne: python -I throne.py <out dir> [seat|pillar]. The seat is made of loose blocks (BLOCKS), each with its own place, so that it can come up out of the floor block by block and go to pieces
again. throne_rise, throne_idle (a loop), throne_break_b (it shakes itself loose; behind him) and throne_break_f (the blocks in the air and on the hero; before both). throne_pillar_1..4: black fire that
stands up under the hero; throne_run_1..4: the crack that runs to him from the foot of the throne. Pivot of everything: the hero's place on the floor; the hero's pixel; 0 = the blow."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
from fluid import Fluid, drift  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, save  # noqa: E402

PX = 4.963; W, H, CX, CY = 206, 128, 46, 112; KX = 561.0 / PX      # KX: where he sits, cells from the hero
STONE = ((22, 18, 21), (40, 34, 38), (62, 53, 54), (92, 79, 74), (128, 110, 96))
# name, corners (cells from the middle of his feet on the floor, up = minus), how light its face is, when it comes up
L = lambda *p: list(p)
BLOCKS = [
    ("spire0", L((-28, -38), (-22, -38), (-21, -70), (-25, -85), (-29, -66)), 1, 0.20), ("spire6", L((26, -38), (32, -38), (33, -66), (29, -85), (25, -70)), 0, 0.22),
    ("spire1", L((-20, -60), (-13, -60), (-12, -84), (-17, -100), (-21, -80)), 2, 0.25), ("spire5", L((17, -60), (24, -60), (25, -80), (21, -100), (16, -84)), 1, 0.27),
    ("spire3", L((-5, -70), (9, -70), (8, -90), (2, -110), (-4, -90)), 2, 0.31), ("spire2", L((-12, -72), (-6, -72), (-6, -90), (-9, -98), (-13, -88)), 1, 0.29), ("spire4", L((10, -72), (16, -72), (17, -88), (13, -98), (10, -90)), 1, 0.30),
    ("back_l", L((-24, -16), (-6, -16), (-7, -52), (-6, -78), (-19, -74), (-25, -46)), 1, 0.12), ("back_m", L((-7, -16), (11, -16), (12, -50), (11, -80), (2, -86), (-8, -78), (-8, -52)), 1, 0.16), ("back_r", L((10, -16), (28, -16), (29, -46), (23, -74), (10, -78), (12, -52)), 1, 0.14),
    ("chain_l", L((-32, -44), (-24, -44), (-24, -26), (-32, -26)), 9, 0.21), ("chain_r", L((28, -46), (36, -46), (36, -30), (28, -30)), 9, 0.23),
    ("seat", L((-25, 0), (29, 0), (28, -19), (-24, -19)), 1, 0.05), ("step2", L((-37, -3), (41, -3), (39, -8), (-35, -8)), 1, 0.02), ("step", L((-43, 0), (47, 0), (45, -4), (-41, -4)), 2, 0.0),
    ("post_l", L((-37, -7), (-25, -7), (-25, -24), (-37, -24)), 2, 0.08), ("post_r", L((23, -7), (36, -7), (36, -31), (23, -31)), 1, 0.09), ("arm_l", L((-36, -23), (-18, -23), (-18, -28), (-36, -28)), 2, 0.17), ("arm_r", L((13, -30), (36, -30), (36, -35), (13, -35)), 2, 0.18),
    ("beast_l", L((-47, -32), (-35, -32), (-35, -21), (-47, -21)), 9, 0.19), ("beast_r", L((35, -39), (47, -39), (47, -28), (35, -28)), 9, 0.20),
]
HALO = (2.0, -59.0, 15.0)      # the dead sun that is set in the back of it, behind his head


def inside(P: list, X: np.ndarray, Y: np.ndarray) -> np.ndarray:
    m = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): m ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / ((y1 - y0) or 1e-9) + x0)
    return m


GOLDD, GOLDW, GOLDH = (78, 54, 34), (126, 90, 50), (190, 142, 80)      # worn gilding
CLOTH = ((44, 11, 18), (74, 17, 25), (108, 28, 32), (146, 48, 42))
BEAST = ["......LHHH..", "...LHHMMMMD.", "..HMMMMDMMDD", ".HMDDMMMMMDD", "HMMDEEMMDMDD", "HMMMDDMMMDD.", "LMMMMMMMDDD.", ".T.TMDMDDD..", ".T.T.dMDD...", ".LLLLLDDD...", "..DDDDDD...."]


def carve(name: str, X: np.ndarray, Y: np.ndarray, a: np.ndarray, m: np.ndarray, hot: np.ndarray) -> None:
    """What the masons did to each block before it burned: everything in the throne's own cells, so that it stays on its block when that flies."""
    put = lambda q, c, only=True: a.__setitem__(q & m if only else q, (*c, 255)); I, J = np.floor(X).astype(int), np.floor(Y).astype(int); edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); core = m & ~edge
    if name.startswith("spire"):      # a pinnacle: a lit and a dark face, a band, a slit with the fire behind it, a gilded point
        xs = X[m]; top = Y[m].min(); base = Y[m].max(); mid = float(np.median(xs)); tip = float(np.median(X[m & (Y < top + 6)])); ax = tip + (mid - tip) * np.clip((Y - top) / 26, 0, 1); dark = name in ("spire5", "spire6", "spire4"); wide = name == "spire3"
        put(core & (X < ax), STONE[2 if dark else 3]); put(core & (X >= ax), STONE[0 if dark else 1]); put(core & (np.abs(X - ax) < 0.6), STONE[3 if dark else 4]); put(core & (X < ax - 0.6) & ((J + 2 * I) % 7 == 0), STONE[1 if dark else 2]); put(core & (X > ax + 0.6) & ((J - 2 * I) % 9 == 0), STONE[0])
        for by in (top + 15, base - 5): put(core & (J == int(by)), GOLDW); put(core & (J == int(by)) & (I % 3 == 0), GOLDH); put(core & (J == int(by) + 1), STONE[0])
        q = m & (Y < top + 5); put(q, GOLDW); put(q & (X < ax), GOLDH); h = 7 if wide else 5; sl = core & (np.abs(X - mid) < (1.6 if wide else 0.8)) & (np.abs(Y - top - 24) < h); put(sl, INK); hot |= sl & (np.abs(X - mid) < 0.7)
        for k in range(3):      # crockets up its edges
            yy = int(top + 8 + 5 * k)
            for sd in (-1, 1): row = np.argwhere(m & (J == yy)); e = row[:, 1].min() - 1 if sd < 0 else row[:, 1].max() + 1; a[row[0, 0], e] = (*STONE[3 if sd < 0 else 1], 255); m[row[0, 0], e] = True; a[row[0, 0] - 1, e] = (*INK, 255); m[row[0, 0] - 1, e] = True
    if name.startswith("back"):      # mouldings, a blind lancet with fire in its tracery, the rays of the sun round the halo, gilded nails under the cornice
        inner = core & np.roll(core, 2, 1) & np.roll(core, -2, 1) & np.roll(core, 2, 0) & np.roll(core, -2, 0); line = core & ~inner; put(line, STONE[2]); put(line & ~np.roll(core, 1, 1), STONE[3]); rim = inner & ~(np.roll(inner, 1, 0) & np.roll(inner, -1, 0) & np.roll(inner, 1, 1) & np.roll(inner, -1, 1)); put(rim, STONE[0])
        if name != "back_m":
            cx = -15.5 if name == "back_l" else 20.0
            for hw, top, foot, c in ((5.5, -52, -22, STONE[3]), (4.6, -50.5, -22, INK), (3.4, -48, -23, STONE[0])): u = np.clip((Y - top) / 9.0, 0, 1); q = (np.abs(X - cx) < hw * np.sqrt(u)) & (Y > top) & (Y < foot); put(q, c)
            put((np.abs(X - cx) < 0.6) & (Y > -44) & (Y < -23), STONE[2]); put((np.abs(Y + 36 + 0.5 * np.abs(X - cx)) < 0.6) & (np.abs(X - cx) < 3.4), STONE[2]); g = (np.abs(X - cx) > 1) & (np.abs(X - cx) < 3.0) & (Y > -34) & (Y < -23.5); hot |= g & m & ((I * 3 + J) % 5 < 2); q = np.hypot(X - cx, Y + 41.5); put(q < 2.3, GOLDW); put(q < 1.4, INK); hot |= (q < 1.0) & m
            put((J == -20) & core, GOLDW); put((J == -20) & core & (I % 4 == 0), GOLDH)
        q, an = np.hypot(X - HALO[0], Y - HALO[1]), np.arctan2(Y - HALO[1], X - HALO[0]); r = (an / math.tau * 28) % 1.0; k = np.floor(an / math.tau * 28).astype(int) % 2; far = np.where(k == 0, 26.5, 22.5); d = np.abs(r - 0.5) * q * math.tau / 28; ray = (q > 17.5) & (q < far) & (d < 1.5 * (1 - (q - 17.5) / (far - 17))); put(ray, GOLDW); put(ray & (r < 0.5), GOLDH); put((q > 16.0) & (q < 17.4), INK)
        t = m & (Y < -68) & ~edge & (np.abs(Y - (Y[m].min() + 7)) < 0.6); put(t, STONE[3]); put(t & (I % 3 == 0), GOLDH)
    if name.startswith("post"):      # a fluted pier between a base and a capital, a small dead sun on its face
        x0, x1, y0, y1 = X[m].min(), X[m].max(), Y[m].min(), Y[m].max(); r = name == "post_r"; fl = (I - int(x0)) % 3; put(core, STONE[1 if r else 2]); put(core & (fl == 0), STONE[2 if r else 3]); put(core & (fl == 2), STONE[0]); 
        for by, c in ((y0 + 1, GOLDW), (y0 + 2, STONE[0]), (y1 - 1, GOLDW), (y1 - 2, STONE[0])): put(core & (np.abs(Y - by) < 0.5), c)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; q = np.hypot(X - cx, Y - cy); put(q < 4.4, STONE[0]); put(q < 3.8, GOLDW); put((q < 3.8) & (X + Y < cx + cy), GOLDH); put(q < 2.6, INK); hot |= (q < 2.6) & (q > 1.7) & m
    if name.startswith("arm_"):      # the rail: a rounded edge, gilded nails, worn leather on top where his hands have lain
        y0 = Y[m].min(); put(core, STONE[1]); put(core & (Y < y0 + 2.6), CLOTH[1]); put(core & (Y < y0 + 1.6), CLOTH[2]); put(m & (np.abs(Y - y0) < 0.6), CLOTH[3]); put(core & (np.abs(Y - y0 - 3) < 0.5), GOLDW); put(core & (np.abs(Y - y0 - 3) < 0.5) & (I % 3 == 0), GOLDH)
    if name.startswith("beast"):      # a beast with the fire still in its eyes at the end of each rail
        a[:] = 0; m[:] = False; flip = name == "beast_r"; y0, x0 = (-32, -47) if not flip else (-39, 35); KEY = {"L": STONE[4], "H": STONE[3], "M": STONE[2], "D": STONE[1], "d": INK, "T": (196, 178, 150), "E": GOLD}
        for j, row in enumerate(BEAST):
            for i, c in enumerate(row[::-1] if flip else row):
                if c != ".": q = (I == x0 + i) & (J == y0 + j); a[q] = (*(KEY[c] if not flip or c in "ETd" else {"L": STONE[3], "H": STONE[2], "M": STONE[1], "D": STONE[0]}[c]), 255); m |= q; hot |= q & (c == "E")
        near = (np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~m; a[near] = (*INK, 255); m |= near
    if name.startswith("chain"):      # links from the back down to the rail
        a[:] = 0; m[:] = False; (x0, y0), (x1, y1) = ((-24.5, -44), (-31.5, -27)) if name == "chain_l" else ((28.5, -46), (35.5, -34))
        for k in range(15):
            u = k / 14; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 5.0 * math.sin(math.pi * u); q = (np.abs(X - x) < (1.3 if k % 2 else 0.8)) & (np.abs(Y - y) < 1.0); a[q] = (*(GOLDW if k % 2 else STONE[3]), 255); m |= q; q &= X < x; a[q] = (*(GOLDH if k % 2 else STONE[4]), 255)
    if name == "seat":      # a cushion of burnt velvet with a gilded hem, and a row of blind arches under it
        y0 = Y[m].min(); put(core, STONE[1]); cu = m & (Y < y0 + 6); put(cu, CLOTH[1]); put(cu & (Y < y0 + 3), CLOTH[2]); put(cu & (Y < y0 + 1), CLOTH[3]); put(cu & ((I + (J * 0.5).astype(int)) % 9 == 0), CLOTH[0]); put(core & (np.abs(Y - y0 - 6) < 0.6), GOLDW); put(core & (np.abs(Y - y0 - 6) < 0.6) & (I % 2 == 0), GOLDH); put(core & (np.abs(Y - y0 - 7) < 0.6) & (I % 4 == 1), GOLDW)
        u = (I % 9) - 4; q = core & (Y > y0 + 9 + 0.55 * np.abs(u) ** 1.5) & (np.abs(u) < 4) & (Y < -1.5); put(q, INK); q2 = q & (Y > y0 + 10.5 + 0.55 * np.abs(u) ** 1.5) & (np.abs(u) < 3); put(q2, STONE[0]); hot |= q2 & ((I * 5 + J * 3) % 7 < 2)
    if name.startswith("step"):      # worn treads, chipped
        y0 = Y[m].min(); put(core, STONE[1]); put(m & (Y < y0 + 1), STONE[4]); put(core & (Y < y0 + 2) & (Y > y0 + 1), STONE[2]); put(core & (I % 13 == 4), STONE[0]); chip = m & (Y < y0 + 1) & (np.sin(X * 1.7) * np.sin(X * 0.43) > 0.45); put(chip, STONE[0]); hot |= core & (I % 13 == 4) & (J % 2 == 0)


class Block:
    def __init__(self, i: int, name: str, P: list, tone: int, late: float):
        tone = min(tone, 3)
        r = np.random.default_rng(40 + i); xs, ys = [p[0] for p in P], [p[1] for p in P]; self.cx, self.cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; self.late = late; self.name = name; self.n = n = int(max(max(xs) - min(xs), max(ys) - min(ys)) / 2 * 1.5) + 6
        Y, X = np.mgrid[-n:n, -n:n] + 0.5; X, Y = X + self.cx, Y + self.cy; m = inside(P, X, Y); edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); a = np.zeros(X.shape + (4,), np.uint8)
        # broken faces: a few planes meeting along ridges, each its own flat tone; the light comes from the hero's side, above
        pts = [(r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)), r.integers(-1, 2)) for _ in range(3 + int((max(xs) - min(xs)) * (max(ys) - min(ys)) / 130))]; d = np.stack([np.abs(X - x) * 1.0 + np.abs(Y - y) * 0.62 for x, y, _ in pts]); who = d.argmin(0); t = np.clip(tone + np.array([p[2] for p in pts])[who], 0, 3)
        for k in range(4): a[m & (t == k)] = (*STONE[k], 255)
        seam = m & (np.sort(d, 0)[1] - np.sort(d, 0)[0] < 0.9) if len(pts) > 1 else np.zeros_like(m); a[seam] = (*STONE[0], 255); lit = edge & (np.roll(m, 1, 0) == 0); a[edge] = (*INK, 255); a[np.roll(edge, 1, 1) & m & ~edge & (X < self.cx)] = (*STONE[min(4, tone + 2)], 255); a[lit] = (*STONE[min(4, tone + 2)], 255)
        self.hot = seam & (r.uniform(0, 1, X.shape) < 0.9) & (np.array([r.uniform() < 0.55 for _ in pts])[who]); carve(name, X, Y, a, m, self.hot); self.a, self.m = a, m

    def draw(self, out: np.ndarray, x: float, y: float, turn: float, glow: float, k: float, floor: bool = True, size: float = 1.0) -> None:
        """Its middle at x, y (cells from the hero's place), turned; glow (0..1): how much of its cracks burns"""
        n = self.n; x0, y0 = int(round(x + CX)), int(round(y + CY)); ys, xs = np.mgrid[y0 - n:y0 + n, x0 - n:x0 + n]; ok = (ys >= 0) & (xs >= 0) & (ys < H) & (xs < W) & ((ys < CY) | (not floor)); c, s = math.cos(turn) / size, math.sin(turn) / size; u, v = xs - x0 + 0.5, ys - y0 + 0.5
        i, j = np.floor(-u * s + v * c + n).astype(int), np.floor(u * c + v * s + n).astype(int); ok &= (i >= 0) & (j >= 0) & (i < 2 * n) & (j < 2 * n); ys, xs, i, j = ys[ok], xs[ok], i[ok], j[ok]; q = self.m[i, j]; ys, xs, i, j = ys[q], xs[q], i[q], j[q]; col = self.a[i, j].copy()
        if glow > 0: h = self.hot[i, j]; w = np.sin(i * 0.5 + j * 0.7 - k * 0.8); col[h & (w > 1 - 2 * glow)] = (*RED, 255); col[h & (w > 1.35 - 2 * glow)] = (*FIRE, 255); col[h & (w > 1.8 - 2 * glow)] = (*GOLD, 255)
        out[ys, xs] = col


B = [Block(i, *b) for i, b in enumerate(BLOCKS)]


def halo(out: np.ndarray, k: float, dy: float, on: float, r: float = 1.0) -> None:
    """the dead sun in the back of the throne: black, its rim uneven and burning"""
    Y, X = np.mgrid[0:H, 0:W] + 0.5; X, Y = X - CX - KX - HALO[0], Y - CY - HALO[1] - dy; q = np.hypot(X, Y); an = np.arctan2(Y, X); R = HALO[2] * r; w = 1.3 + 1.0 * np.sin(an * 5 + k * 0.785) * np.sin(an * 3 - k * 0.785) + 0.7 * np.sin(an * 11 - k * 1.57); up = Y + HALO[1] + dy < 0
    if on <= 0: return
    lim = an + math.pi < on * math.tau; m = up & lim; out[m & (q < R + w + 1.2)] = (*RED, 255); out[m & (q < R + w)] = (*FIRE, 255); out[m & (q < R + 0.9)] = (*GOLD, 255); out[up & (q < R)] = (8, 6, 9, 255)


def seat(o: Path) -> None:
    r = np.random.default_rng(3); X, Y = np.mgrid[0:H, 0:W][1] + 0.5 - CX, np.mgrid[0:H, 0:W][0] + 0.5 - CY; order = [b for b in B]

    def dust(a, bits, t, g=300.0):
        for x0, y0, vx, vy, z, sp, t0, life in bits:
            d = t - t0
            if 0 < d < life:
                x, y = x0 + vx * d, y0 - vy * d + g * d * d
                if y < 2: q = np.abs(X - x) + np.abs(Y - y) * (0.8 + 0.4 * math.sin(sp + 11 * d)); a[q < z] = (*STONE[1], 255); a[(q < z) & (Y < y - z * 0.25)] = (*STONE[3], 255)

    def ash(a, bits, t):
        for x0, y0, vx, vy, t0, life, c in bits:
            d = (t - t0)
            if 0 < d < life: x, y = x0 + vx * d + 1.6 * math.sin(5 * d + x0), y0 - vy * d; a[(np.abs(X - x) < 0.8) & (np.abs(Y - y) < 0.8)] = (*(GOLD if d < life * 0.3 else FIRE if d < life * 0.6 else c), 255)

    # up out of the floor: each block shoved up through the stones, a jolt too far, and settling
    bits = [(KX + r.uniform(-38, 42), -1, r.uniform(-34, 34), r.uniform(60, 170), r.uniform(0.9, 2.8), r.uniform(0, 6), r.uniform(0.0, 0.42), r.uniform(0.4, 0.8)) for _ in range(70)]; emb = [(KX + r.uniform(-36, 40), r.uniform(-70, -2), r.uniform(-9, 9), r.uniform(12, 46), r.uniform(0.1, 0.8), r.uniform(0.3, 0.8), RED) for _ in range(60)]; fr = []
    for k in range(60):
        t = k / 60; a = np.zeros((H, W, 4), np.uint8); done = max(0.0, min(1.0, (t - 0.46) / 0.22)); 
        for i, b in enumerate(order):
            u = (t - b.late) / 0.20; far = 118.0; e = -1.0 if u <= 0 else (-(1 - min(1, u)) ** 2.4); over = 4.5 * math.exp(-max(0, u - 0.8) * 5) * math.sin(max(0, u - 0.8) * 7) if u > 0.8 else 0.0; dy = -e * far * 0.9 - over
            if u > 0: b.draw(a, KX + b.cx + 0.8 * math.sin(t * 90 + i) * (u < 1), b.cy + dy, 0.0, 0.75 * max(0.0, 1 - max(0, u - 1) / 2.5) + 0.22, k)
            if b.name == "back_r": halo(a, k / 7.5, 0.0, done)
        dust(a, bits, t); ash(a, emb, t); on = (np.abs(X - KX - 2) < 42 * min(1, t / 0.1)) & (np.abs(Y + 0.4 * np.sin(X)) < 1.6); a[on & (a[..., 3] == 0)] = (*(FIRE if t < 0.4 else RED if t < 0.7 else INK), 255); fr.append(a)
    save(o, "throne_rise", fr, (CX, CY))
    fr = []
    for k in range(16):
        a = np.zeros((H, W, 4), np.uint8)
        for b in order:
            b.draw(a, KX + b.cx, b.cy, 0.0, 0.22 + 0.08 * math.sin(k * math.pi / 4), k * math.tau / 16 / 0.8)
            if b.name == "back_r": halo(a, k, 0.0, 1.0)
        for j in range(12): u = (k / 16 + j * 0.37) % 1; x, y = KX - 34 + (j * 29 % 72) + 1.5 * math.sin(u * 6 + j), -8 - (j * 41 % 60) - 22 * u; a[(np.abs(X - x) < 0.8) & (np.abs(Y - y) < 0.8) & (np.hypot(X - KX - HALO[0], Y - HALO[1]) > 17)] = (*(FIRE if u < 0.5 else RED), 255)
        fr.append(a)
    save(o, "throne_idle", fr, (CX, CY), loop=True, fps=10)
    # it comes loose under his pull, hangs, and goes over to the hero: -0.55 to 1.05 round the blow
    back, front = [], []; go = {b.name: -0.21 + 0.13 * i / len(order) for i, b in enumerate(sorted(order, key=lambda b: b.cx))}; to = {b.name: (r.uniform(-24, 22), r.uniform(-34, -4), r.uniform(-5, 5), r.uniform(0.13, 0.17)) for b in order}; spin = {b.name: r.uniform(-0.5, 0.5) for b in order}
    crumbs = [(r.uniform(-26, 24), r.uniform(-40, -4), r.uniform(-110, 60), r.uniform(20, 190), r.uniform(0.9, 3.4), r.uniform(0, 6), r.uniform(0.0, 0.10), r.uniform(0.4, 0.95)) for _ in range(110)]; emb = [(r.uniform(-28, 28), r.uniform(-50, -2), r.uniform(-60, 40), r.uniform(10, 80), r.uniform(0, 0.25), r.uniform(0.25, 0.8), RED) for _ in range(90)]; loose = [(KX + r.uniform(-36, 40), r.uniform(-70, -4), r.uniform(-8, 8), r.uniform(-10, 40), r.uniform(0.9, 2.2), r.uniform(0, 6), r.uniform(-0.5, -0.1), r.uniform(0.3, 0.6)) for _ in range(40)]
    f = Fluid(W, H, 5, cool=8.5, lift=60, curl=40); fx, fy = f.x + 0.5 - CX, f.y + 0.5 - CY; pos = {}
    for k in range(96):
        t = -0.55 + k / 60; bk, ft = np.zeros((H, W, 4), np.uint8), np.zeros((H, W, 4), np.uint8); halo(bk, k / 6, 0.0, 1.0 if t < -0.30 else 0.0, 1.0 if t < -0.42 else max(0.1, 1 - (t + 0.42) / 0.14)); u0 = max(0.0, min(1.0, (t + 0.55) / 0.30)); u0 = u0 * u0 * (3 - 2 * u0)
        for i, b in enumerate(order):
            g = go[b.name]; tx, ty, ro, fly = to[b.name]; hx, hy, ha = KX + b.cx * (1 + 0.22 * u0) + 0.9 * math.sin(t * 80 + i * 2) * (t < -0.2), b.cy * (1 + 0.05 * u0) - (6 + 7 * abs(spin[b.name])) * u0, spin[b.name] * u0; u = (t - g) / fly
            if u <= 0: b.draw(bk, hx, hy, ha, 0.3 + 0.7 * u0, k); pos[b.name] = (hx, hy); continue
            if u < 1:
                e = u ** 1.35; x, y = hx + (tx - hx) * e, hy + (ty - hy) * e - 16 * math.sin(math.pi * e); b.draw(ft, x, y, ha + ro * e, 1.0, k, size=0.92); ox, oy = pos[b.name]; pos[b.name] = (x, y); seg = max(1.0, math.hypot(x - ox, y - oy)); ax_, ay_ = (x - ox) / seg, (y - oy) / seg; al = np.clip((fx - ox) * ax_ + (fy - oy) * ay_, 0, seg); q = np.exp(-(((fx - ox - al * ax_) ** 2 + (fy - oy - al * ay_) ** 2) / (0.9 + b.n * 0.07) ** 2)); f.q = np.maximum(f.q, 0.9 * q * (0.55 + 0.45 * np.sin(fx * 0.9 + fy * 0.5 + i))); f.u += q * 40 * math.sin(i * 2.1 + fy.mean()); f.v += q * 30 * np.sin(fx * 0.4 + i); continue
            # on him: it breaks; what is left lies there and goes to ash
            v = (t - g - fly); sh = max(0.0, 0.72 - v * 0.95)
            if sh > 0.12 and i % 2 == 0: b.draw(ft, tx * (1 + 0.6 * min(1, v * 4)), min(-2.0, ty + 180 * v * v), ha + ro + v * 1.5 * (1 if tx > 0 else -1) * (v < 0.25), max(0, 1 - v * 1.6), k, size=sh)
        if -0.05 < t < 0.10: q = np.exp(-(fx / 22) ** 2 - ((fy + 6) / 6) ** 2) * np.clip(0.2 + 1.1 * np.sin(fx * 0.7 + 9 * t) * np.sin(fy * 0.6 + 2), 0, 1.1); f.q = np.maximum(f.q, q); f.u += q * fx * 9; f.v -= q * 90
        for _ in range(2): f.step(1 / 120); f.q[fy > 1] = 0
        p = f.paint(); m = (p[..., 3] > 0) & (ft[..., 3] == 0); ft[m] = p[m]; dust(ft, crumbs, t); ash(ft, emb, t); dust(bk, loose, t, 200.0); back.append(bk); front.append(ft)
    save(o, "throne_break_b", back[:42], (CX, CY)); save(o, "throne_break_f", front[18:], (CX, CY))


BLACK = ((0.02, WINE), (0.10, RED), (0.19, FIRE), (0.28, GOLD), (0.36, INK))      # black fire: the heart of it is dark, only its skin burns


def pillar(o: Path) -> None:
    for n, (x0, wide, high, lean, last) in enumerate(((-5, 16.0, 78.0, -0.05, 0.20), (6, 16.0, 78.0, 0.06, 0.20), (0, 19.0, 86.0, 0.0, 0.28), (0, 27.0, 98.0, 0.0, 0.40)), 1):
        w, h, cx, cy = 112, 128, 56, 112; Y, X = np.mgrid[0:h, 0:w] + 0.5; X, Y = X - cx, Y - cy; r = np.random.default_rng(n); out = []; st = [(x0 + r.uniform(-wide, wide), r.uniform(110, 260), r.uniform(-70, 70), r.uniform(0.9, 3.0), r.uniform(0, 6), r.uniform(0, 0.08)) for _ in range(20 + 14 * (n == 4))]
        big, fine = drift(512, w, r, 5.0), drift(512, w, r, 2.0); rows, cols = np.mgrid[0:h, 0:w]; run = []; far = KX - 34; ends = last + 0.36; UP = -Y
        for k in range(round(ends * 60) + 6):
            t = k / 60; top = high * min(1.0, (t / 0.055) ** 0.7 if t > 0 else 0.12) * (1 + 0.10 * math.sin(t * 38)); gone = max(0.0, (t - last) / 0.36); base = gone ** 1.5 * high * 0.55 + (gone > 0) * 5 * np.sin(X * 0.45 + n) * np.sin(X * 0.17 + 2)      # it is let go from below and tears as it climbs
            sc = ((rows * 0.62 + t * 330) % 511).astype(int); N = big[sc, cols] * 0.55 + fine[((rows * 0.8 + t * 420) % 511).astype(int), cols] * 0.45; v = np.clip((UP - base) / np.maximum(4.0, top * (1 + 0.25 * gone) - base), 0, 1.2); mid = x0 + lean * UP + np.sin(UP * 0.075 - t * 26) * 5.0 * v
            half = wide * (0.72 + 0.5 * np.exp(-((UP - base) / 7) ** 2) * (gone == 0)) * np.clip(1 - v, 0, 1) ** 0.55 * (1 - 0.55 * gone) * (np.clip((UP - base) / 16, 0.0, 1) ** 0.5 if gone > 0 else 1.0); heat = 1 - np.abs(X - mid) / np.maximum(0.5, half) - (0.10 + 0.60 * v + 0.95 * gone) * (0.35 + 0.55 * N) - np.clip((UP - 92) / 16, 0, 1); heat[(UP < base) | (Y > 0.5) | (v >= 1)] = -1
            a = np.zeros((h, w, 4), np.uint8); skin = heat * half / 7.0
            for lim, col in BLACK: a[skin > lim] = (*col, 255)
            split = (skin > 0.62) & (np.sin(X * 0.8 + 2.0 * np.sin(UP * 0.09 - t * 30)) > 0.93) & (gone < 0.4); a[split] = (*FIRE, 255)      # threads of light run up through the dark
            for sx, vy, vx, z, sp, t0 in st:
                d = t - t0
                if d > 0: y = -vy * d + 380 * d * d; q = np.abs(X - sx - vx * d) + np.abs(Y - y) * (0.8 + 0.4 * math.sin(sp + 10 * d)); m = (q < z) & (Y < 1); a[m] = (*STONE[1], 255); a[m & (Y < y - z * 0.2)] = (*STONE[3], 255)
            out.append(a)
        save(o, "throne_pillar_%d" % n, out, (cx, cy))
        # the crack: from the foot of the throne to him in 0.14 s, then it opens round him and goes out
        gw, gh = int(far) + 40, 26; gx, gy = 30, 14; YY, XX = np.mgrid[0:gh, 0:gw] + 0.5; XX, YY = XX - gx, YY - gy; jag = 1.8 * np.sin(XX * 0.23 + n) + 1.1 * np.sin(XX * 0.61 + 2 * n) + np.sin(XX * 1.3) * 0.5; R = 24 if n == 4 else 17
        for k in range(54):
            t = -0.14 + k / 60; head = far * (1 - min(1.0, (t + 0.14) / 0.13)); a = np.zeros((gh, gw, 4), np.uint8); old = max(0.0, t) / 0.72; line = (XX > head) & (XX < far); thick = 1.5 * (1 - old) * np.clip((XX - head) / 6, 0.3, 1); q = np.abs(YY - jag * np.clip(XX / 14, 0, 1))
            if old < 1: a[line & (q < thick + 0.9)] = (*INK, 255); hot = np.exp(-(XX - head) / 26) if t < 0.03 else np.full(XX.shape, 0.5 * (1 - old * 2)); a[line & (q < thick) & (hot > 0.08)] = (*RED, 255); a[line & (q < thick) & (hot > 0.3)] = (*FIRE, 255); a[line & (q < thick * 0.8) & (hot > 0.65)] = (*GOLD, 255)
            if t > -0.03 and old < 1:
                e = min(1, (t + 0.03) / 0.05) * R; an = np.arctan2(YY / 0.3, XX - x0 * 0.6); rr = np.hypot(XX - x0 * 0.6, YY / 0.3)
                for j in range(9): aj = j * 0.698 + n + 0.25 * np.sin(rr * 0.5 + j); dd = np.abs((an - aj + math.pi) % math.tau - math.pi) * rr * 0.6; m = (dd < 1.5 * (1 - rr / R)) & (rr < e); a[m] = (*INK, 255); a[m & (dd < 0.9 * (1 - rr / R)) & (old < 0.6)] = (*(FIRE if old < 0.3 else RED), 255)
            run.append(a)
        save(o, "throne_run_%d" % n, run, (gx, gy))


if __name__ == "__main__":
    o = Path(sys.argv[1]); [f(o) for n, f in (("seat", seat), ("pillar", pillar)) if n in (sys.argv[2:] or ["seat", "pillar"])]
