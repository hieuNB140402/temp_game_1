"""The fortress of Raise the Bulwark (review round 3): real masonry in layers. castle_far stands behind him in the haze (keep, two round towers, the wall between
them), castle_near is the outwork between him and the enemy. Every piece comes up out of the floor whole, dust and hot seams at its foot; then the stones
turn to light, block by block from the top, and fly into his shield. Origin: his place at home on the floor.
Usage: python -I castle.py <out: assets/sprites/vfx/hero_aldric>"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from cuts3 import DARK, GOLD, ORANGE, RUST, WHITE, Frame, dust, save  # noqa: E402

FAR = ((33, 37, 49), (52, 58, 72), (70, 78, 92), (90, 99, 113), (114, 124, 136))              # joint, deep, shade, face, lit
NEAR = ((22, 21, 29), (50, 49, 60), (77, 77, 90), (108, 109, 121), (156, 158, 166))
CLOTH, TRIM, FIRE, GLOW = (226, 208, 166), (176, 96, 52), (255, 196, 84), (255, 238, 176)
W, H, OX, GY = 196, 122, 46.0, 112
SHIELD = (OX + 53.0, GY - 20.0)                                                                    # where his shield stands
STAY, GONE = 0.38, 0.27                                                                              # whole that long; the last stone leaves this much later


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


def build(parts, hot, frames=84, seed=5):
    rng = np.random.default_rng(seed); out = []; full = np.zeros((H, W), bool); pic = np.zeros((H, W, 3), np.uint8)
    for p in parts:
        y0 = GY - p.h; sub = p.on[:p.h]; full[y0:GY, p.x:p.x + p.w] |= sub; pic[y0:GY, p.x:p.x + p.w][sub] = p.im[:p.h][sub]
    cells = []; top = min(GY - p.h for p in parts)
    for y in range(GY, top - 4, -4):
        for x in range(0, W, 7):
            o = (y // 4 % 2) * 3; m = np.zeros((H, W), bool); m[max(0, y - 4):y, max(0, x - o):x - o + 7] = True; m &= full
            if m.any(): cells.append((m, x - o + 3.5, y - 2.0, STAY + GONE * ((y - top) / (GY - top)) ** 0.8 * 0.72 + rng.uniform(0, GONE * 0.28), rng.uniform(0.15, 0.25), rng.uniform(-26, 26)))
    feet = [(q.x + rng.uniform(0, q.w), q.b + rng.uniform(0, 0.10), rng.uniform(-55, 55), rng.uniform(0, 11), rng.uniform(1.3, 3.5)) for q in parts for _ in range(max(5, q.w // 4))]
    sp = [(q.x + rng.uniform(0, q.w), q.b + rng.uniform(0, 0.12), rng.uniform(-128, -52), rng.uniform(90, 280), rng.uniform(0.15, 0.36)) for q in parts for _ in range(q.w // 4)] if hot else []
    for i in range(frames):
        t = i / 60; f = Frame(W, H)
        if t < STAY:
            for p in parts:
                u = (t - p.b) / 0.15
                if u <= 0: continue
                k = (1 - (1 - min(1.0, u)) ** 2.2) * (1 + 0.035 * math.sin(min(1.0, max(0.0, (u - 0.9) / 0.6)) * math.pi)); n = min(p.h, int(round(p.h * min(1.0, k)))); y0 = GY - n
                sub = p.on[:n]; f.a[y0:GY, p.x:p.x + p.w][sub] = np.concatenate([p.im[:n][sub], np.full((sub.sum(), 1), 255, np.uint8)], 1)
                a = t - p.b
                if a < 0.34: f.line(p.x, GY - 0.5, p.x + p.w, GY - 0.5, 1.8, 1.8, WHITE if a < 0.05 else GOLD if a < 0.12 else ORANGE if a < 0.22 else RUST)
            if t > STAY - 0.2:                                                                      # a light runs up the stones before they go
                y = GY - (GY - top + 14) * ((t - STAY + 0.2) / 0.2); m = full & (np.abs(f.y - y + 0.25 * (f.x - W / 2) * 0.3) < 5) & (f.a[..., 3] > 0); f.put(m, GOLD); f.put(m & (np.abs(f.y - y + 0.25 * (f.x - W / 2) * 0.3) < 2), GLOW)
        else:
            for m, x, y, b, fly, side in cells:
                s = t - b
                if s < -0.05: f.a[m] = np.concatenate([pic[m], np.full((m.sum(), 1), 255, np.uint8)], 1)
                elif s < 0: f.put(m, GOLD if s < -0.02 else WHITE)
                elif s < fly:
                    at = lambda u: (x + (SHIELD[0] - x) * u ** 1.7 + side * math.sin(math.pi * u), y + (SHIELD[1] - y) * u ** 1.7 - 12 * math.sin(math.pi * u)); u = s / fly; x1, y1 = at(u); x0, y0 = at(max(0, u - 0.13)); w = 2.8 * (1 - 0.6 * u)
                    f.line(x1, y1, x0, y0, w, 0.4, WHITE if u < 0.2 else GOLD if u < 0.75 else ORANGE)
        for x, b, a, v, life in sp:
            z = t - b
            if 0 <= z < life: q = math.radians(a); g = lambda z: (x + math.cos(q) * v * z, min(GY, GY + math.sin(q) * v * z + 380 * z * z)); u = z / life; f.line(*g(z), *g(max(0, z - 0.032)), 1.4, 0.3, WHITE if u < 0.2 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        dust(f, t, feet, GY, 0.55); out.append(f)
    return out, (OX, float(GY))


def castle_far():
    o = int(OX); return build([wall(o - 12, 116, 38, 0.05, FAR, 3, [(24, 18), (88, 18)]), tower(o + 80, 21, 72, 0.075, FAR, 11, [(12, 20), (12, 40)], (8, 54, 8, 15)), tower(o - 22, 19, 60, 0.09, FAR, 7, [(10, 20)]),
                               wall(o + 14, 46, 96, 0.03, FAR, 5, [(8, 24), (22, 18), (36, 24)], (18, 34, 11, 24))], False)


def castle_near():
    o = int(OX); return build([wall(o + 70, 42, 27, 0.0, NEAR, 13, [], None, (14, 13, 15)), tower(o + 58, 15, 37, 0.03, NEAR, 17, [(8, 17)]), tower(o + 106, 15, 41, 0.055, NEAR, 19, [(8, 18)])], True, seed=9)


def aegis():
    """The light goes into the shield: it burns gold to its rim, one slim outline of it swells and is gone, and a second runs up the raised sword. Origin:
    the middle of the shield."""
    W1, H1, cx, cy = 90, 96, 45.0, 50.0; out = []; rng = np.random.default_rng(3); sp = [(rng.uniform(0, 360), rng.uniform(60, 210), rng.uniform(0.2, 0.45)) for _ in range(26)]
    kite = [(-8.5, -11.5), (0, -13.5), (8.5, -11.5), (9.0, 1), (5.5, 9), (0, 15), (-5.5, 9), (-9.0, 1), (-8.5, -11.5)]
    for i in range(34):
        t = i / 60; f = Frame(W1, H1)
        for b, big, fat in ((0.0, 1.35, 2.6), (0.07, 2.3, 2.0)):
            u = (t - b) / 0.26
            if 0 <= u < 1:
                k = 1 + (big - 1) * (1 - (1 - u) ** 2.4); w = fat * (1 - u) + 0.5; col = WHITE if u < 0.3 else GOLD if u < 0.7 else ORANGE
                for (a, c), (d, e) in zip(kite, kite[1:]): f.line(cx + a * k, cy + c * k, cx + d * k, cy + e * k, w, w, col)
        for a, v, life in sp:
            if t < life: q = math.radians(a); g = lambda s: (cx + math.cos(q) * (8 + v * s), cy + math.sin(q) * (10 + v * s) - 40 * s); u = t / life; f.line(*g(t), *g(max(0, t - 0.03)), 1.4 * (1 - 0.5 * u), 0.3, WHITE if u < 0.3 else GOLD if u < 0.7 else ORANGE)
        out.append(f)
    return out, (cx, cy)


if __name__ == "__main__":
    for name in ("castle_far", "castle_near", "aegis"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
