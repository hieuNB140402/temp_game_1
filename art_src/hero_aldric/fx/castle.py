"""The fortress of Raise the Bulwark (review round 3): real masonry in layers. castle_far stands behind him in the haze (keep, two round towers, the wall between
them), castle_near is the outwork between him and the enemy. It is the legion's own wall (ash.py): ash runs out of his shield and settles course on course,
the fallen stand up on it and beside him, sword raised; then all of it breaks back into ash and goes home to his armour. Origin: his place at home on the floor.
Usage: python -I castle.py <out: assets/sprites/vfx/hero_aldric>"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ash as ASH  # noqa: E402
from cuts3 import Frame, save  # noqa: E402

FAR = ((33, 37, 49), (52, 58, 72), (70, 78, 92), (90, 99, 113), (114, 124, 136))              # joint, deep, shade, face, lit
NEAR = ((22, 21, 29), (50, 49, 60), (77, 77, 90), (108, 109, 121), (156, 158, 166))
CLOTH, TRIM, FIRE, GLOW = (226, 208, 166), (176, 96, 52), ASH.LAMP, ASH.PALE
W, H, OX, GY = 196, 122, 46.0, 112
SHIELD = (OX + 53.0, GY - 20.0)                                                                    # where his shield stands
STAY, GONE, FRAMES = 0.54, 0.22, 62                                                                              # whole that long; the last stone leaves this much later


class Part:
    def __init__(self, x, w, h, b, seed):
        self.x, self.w, self.h, self.b, self.seed = x, w, h, b, seed; self.im = np.zeros((h + 1, w, 3), np.uint8); self.on = np.zeros((h + 1, w), bool)

    def rect(self, x0, y0, x1, y1, col): self.im[max(0, y0):y1, max(0, x0):x1] = col; self.on[max(0, y0):y1, max(0, x0):x1] = True


def masonry(p, x0, x1, top, c, seed, round_=False, bw=7, bh=4):
    """Coursed blocks from row top down, each a little lighter or darker; round_ = a tower, lit on its left side."""
    r = np.random.default_rng(seed); H0 = p.im.shape[0]
    for y in range(top, H0):
        row = (y - top) // bh
        for x in range(x0, x1):
            u = (x + 0.5 - x0) / (x1 - x0); col = (x - x0 + (row % 2) * (bw // 2)) // bw; k = int((row * 73 + col * 151 + seed * 37) % 11)
            t = (4 if u < 0.16 else 3 if u < 0.5 else 2 if u < 0.8 else 1) if round_ else (3 if u < 0.85 else 2)
            if k in (0, 5): t -= 1
            elif k == 3: t += 1
            if (y - top) % bh == bh - 1: t = min(t, 1) if u < 0.75 or not round_ else 0
            elif (x - x0 + (row % 2) * (bw // 2)) % bw == bw - 1: t -= 1
            elif (y - top) % bh == 0 and k % 3 == 0: t += 1
            p.im[y, x] = c[max(0, min(4, t))]; p.on[y, x] = True


def crown(p, x0, x1, top, c, merlon=4, gap=3, hh=5, over=2):
    """The battlements: teeth on a course that stands out over the wall, its shadow under it."""
    a, b = max(0, x0 - over), min(p.im.shape[1], x1 + over)
    for x in range(a, b):
        u = (x - a) / (b - a); t = 4 if u < 0.3 else 3 if u < 0.7 else 2
        if (x - a) % (merlon + gap) < merlon:
            for y in range(top, top + hh): p.im[y, x] = c[4 if y == top else t if (x - a) % (merlon + gap) else 4]; p.on[y, x] = True
        for y in range(top + hh, top + hh + 4): p.im[y, x] = c[4 if y == top + hh else t - 1 if y < top + hh + 3 else 0]; p.on[y, x] = True
    for x in range(x0, x1):
        for y in (top + hh + 4, top + hh + 5): p.im[y, x] = c[0 if (x + y) % 2 or y == top + hh + 4 else 1]; p.on[y, x] = True


def slit(p, x, y, c, lit=True):
    p.rect(x - 1, y - 1, x + 3, y + 7, c[0]); p.rect(x, y, x + 2, y + 6, FIRE if lit else (18, 18, 26)); p.rect(x, y, x + 1, y + 3, GLOW if lit else (18, 18, 26))


def banner(p, x, y, w, h):
    p.rect(x - 1, y - 1, x + w + 1, y + 1, TRIM)
    for i in range(h):
        for j in range(w):
            if i > h - 4 and abs(j - (w - 1) / 2) < (i - h + 4) * 0.9: continue                    # swallow tail
            edge = j in (0, w - 1); cross = abs(j - (w - 1) / 2) < 0.8 and 3 <= i < h - 6 or 5 <= i < 7 and 1 < j < w - 2
            p.im[y + 1 + i, x + j] = TRIM if edge or cross else CLOTH if j < w * 0.6 else (196, 174, 134); p.on[y + 1 + i, x + j] = True


def tower(x, w, h, b, c, seed, slits=(), flag=None):
    p = Part(x, w + 4, h, b, seed); masonry(p, 2, w + 2, 9, c, seed, True); crown(p, 2, w + 2, 0, c)
    for sx, sy in slits: slit(p, sx, sy, c)
    if flag: banner(p, *flag)
    return p


def wall(x, w, h, b, c, seed, slits=(), flag=None, gate=None):
    p = Part(x, w, h, b, seed); masonry(p, 0, w, 9, c, seed, False); crown(p, 0, w, 0, c, over=0)
    for sx, sy in slits: slit(p, sx, sy, c)
    if gate:
        gx, gw, gh = gate
        for y in range(h - gh, h + 1):
            for x1 in range(gx, gx + gw):
                k = (x1 + 0.5 - gx) / gw * 2 - 1; top = h - gh + (1 - math.sqrt(max(0, 1 - k * k))) * gw * 0.5
                if y >= top: p.im[y, x1] = c[4] if y < top + 1.5 else (c[1] if (x1 - gx) % 3 == 0 or (y - h) % 4 == 0 else (14, 14, 21))
    if flag: banner(p, *flag)
    return p


SH, CHEST = (H, W), (OX + 36.0, GY - 40.0)                                                           # where the ash lives: his plate


def raised(parts, t0, seed, tint):
    """Each piece of wall settles out of the ash, course on course."""
    return [ASH.Body(SH, ASH.stone(SH, p.im[:p.h], p.on[:p.h], p.x, GY - p.h), (p.x, GY - p.h, p.x + p.w, GY), t0 + p.b, 0.17, STAY, GONE, seed + n, 7, 4, tint, 1) for n, p in enumerate(parts)]


def castle_far():
    o = int(OX); P = [wall(o - 12, 116, 38, 0.05, FAR, 3, [(24, 18), (88, 18)]), tower(o + 80, 21, 72, 0.075, FAR, 11, [(12, 20), (12, 40)], (8, 54, 8, 15)), tower(o - 22, 19, 60, 0.09, FAR, 7, [(10, 20)]),
                      wall(o + 14, 46, 96, 0.03, FAR, 5, [(8, 24), (22, 18), (36, 24)], (18, 34, 11, 24))]
    M = [ASH.Body(SH, ASH.still(SH, o + x, y, lambda t, n=n: int(t * 14 + n) % 4, d, c), (o + x - 24, y - 80, o + x + 24, y), 0.10 + 0.03 * n, 0.16, STAY + 0.05, 0.16, 40 + n, 3, 3, 0.0, 2) for n, (x, y, d, c) in enumerate(((14, GY - 9, 0.56, 0.6), (-26, GY - 3, 0.26, 0.95)))]
    return ASH.run(SH, raised(P, 0.06, 5, 0.2) + M, SHIELD, CHEST, FRAMES, Frame, ASH.pool(SH, 3, o - 30, o + 112, GY, 0.05, STAY + GONE)), (OX, float(GY))


def castle_near():
    o = int(OX); P = [wall(o + 70, 42, 27, 0.0, NEAR, 13, [], None, (14, 13, 15)), tower(o + 58, 15, 37, 0.03, NEAR, 17, [(8, 17)]), tower(o + 106, 15, 41, 0.055, NEAR, 19, [(8, 18)])]
    M = [ASH.Body(SH, ASH.still(SH, o + x, GY - 2, lambda t, n=n: int(t * 14 + n * 2) % 4, 0.16, 1.0), (o + x - 24, GY - 84, o + x + 24, GY), 0.12 + 0.04 * n, 0.16, STAY + 0.05, 0.16, 50 + n, 3, 3, 0.0, 2) for n, x in enumerate((90,))]
    return ASH.run(SH, M + raised(P, 0.06, 9, 0.14), SHIELD, CHEST, FRAMES, Frame, ASH.pool(SH, 7, o + 50, o + 126, GY, 0.05, STAY + GONE, 50)), (OX, float(GY))


def aegis():
    """The ash is home: it runs in to the shield, settles along its rim and the rim holds a dull violet for a moment, then goes out. Origin: the middle of the shield."""
    W1, H1, cx, cy = 90, 96, 45.0, 50.0; out = []; r = np.random.default_rng(3); kite = np.array([(-8.5, -11.5), (0, -13.5), (8.5, -11.5), (9.0, 1), (5.5, 9), (0, 15), (-5.5, 9), (-9.0, 1), (-8.5, -11.5)], float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(kite, axis=0).T))]); G = []
    for n in range(150):
        k = r.uniform(0, d[-1]); x, y = np.interp(k, d, kite[:, 0]) + cx, np.interp(k, d, kite[:, 1]) + cy; a = r.uniform(0, 6.283); q = r.uniform(18, 42); life = r.uniform(0.14, 0.26); G.append((cx + math.cos(a) * q, cy + math.sin(a) * q, x, y, r.uniform(-0.05, 0.12), life, r.normal(0, 8), r.integers(1, 5), 1 + (r.random() < 0.4), 1))
    G = np.array(G, float)
    for i in range(34):
        t = i / 60; f = Frame(W1, H1); ASH.fly(f, G, t); u = (t - 0.08) / 0.24
        if 0 <= u < 1:
            n = 5 if u < 0.16 else 4 if u < 0.4 else 3 if u < 0.7 else 2; keep = 1 - max(0.0, u - 0.6) / 0.4
            for j, ((a, c), (e, g)) in enumerate(zip(kite, kite[1:])):
                if (j * 5 % 8) / 8 < keep: f.line(cx + a, cy + c, cx + e, cy + g, 1.7 if u < 0.4 else 1.1, 1.7 if u < 0.4 else 1.1, tuple(int(v) for v in ASH.RAMP[n]))
        out.append(f)
    return out, (cx, cy)


if __name__ == "__main__":
    for name in ("castle_far", "castle_near", "aegis"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
