"""Graveyard Miasma Rain: python -I grave.py <out dir> [names]. Everything is made for the hero's own pixel (4.96 pt, "px" 4.96 in the data): few flat tones, a
one pixel outline, nothing translucent, 30 fps. The numbers in the drawing code are in the older, finer cells: a Frame here has S pixels to a cell.
  grave_field_back/_front   the floor becomes a graveyard: stones and crosses push up out of it, stand (one picture, named many times), sink again (3.9 s; pivot = the hero's feet)
  grave_rain                black drops and their splashes, across the arena (30 fps loop; same pivot)
  miasma_wave_back/_front   the tide of miasma, the dead riding on it; it breaks after TRAVEL s (pivot = the foot of its front)
  miasma_choke_back/_front  it lands: smoke and skulls winding up round him (0.85 s; the hero's feet)
  bone_thorns_back/_front   the floor swells and cracks for TELL s, then a thicket of bone spears bursts up round him and crumbles (same pivot)
  bone_run                  the same, small, with a short tell: the line that runs to him
  grave_grip_back/_front    it lands: a giant dead hand comes up under him and closes (1.0 s; same pivot)
  grave_reaper              the phantom, flying left (loop; pivot = the point of its scythe)
  grave_reap_back/_front    it lands: cut through (0.75 s; the hero's feet)      reaper_break   parried: it bursts (0.6 s; pivot = the blade)"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frenzy as z  # noqa: E402
import ground as g  # noqa: E402
import soul as s  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import fxkit  # noqa: E402
from fxkit import INK  # noqa: E402

OUT, FPS, S = g.OUT, 30.0, 2 / 3
K, V, B, RIM, DIM = g.PINK, g.VIO, g.ABYSS, s.RIM, s.DIM
clamp, ease, cone, dome = s.clamp, s.ease, z.cone, z.dome
TRAVEL, TELL, SHORT = 0.4, 0.54, 0.3


class Frame(fxkit.Frame):
    def __init__(self, w, h):
        super().__init__(math.ceil(w * S), math.ceil(h * S)); self.S = S; self.x, self.y = self.x / S, self.y / S


def save(out, name, frames, fps, pivot, loop=False): fxkit.save(out, name, frames, fps, (pivot[0] * S, pivot[1] * S), loop)


def grains(r, h, w):
    """What a thing dissolves by: clumps of 2 x 2 pixels."""
    a = r.uniform(0, 1, (math.ceil(h * S) // 2 + 1, math.ceil(w * S) // 2 + 1)); return np.repeat(np.repeat(a, 2, 0), 2, 1)[:math.ceil(h * S), :math.ceil(w * S)]


def put(F, img, ox, oy, x, y, keep=None, floor=None):
    """img with its point (ox, oy) at (x, y), all in cells; nothing under row `floor`."""
    H, W = F.a.shape[:2]; h, w = img.shape[:2]; X, Y = int(round((x - ox) * S)), int(round((y - oy) * S))
    y0, y1, x0, x1 = max(0, Y), min(H if floor is None else min(H, int(round(floor * S))), Y + h), max(0, X), min(W, X + w)
    if y1 <= y0 or x1 <= x0: return
    part = img[y0 - Y:y1 - Y, x0 - X:x1 - X]; m = part[..., 3] > 0
    if keep is not None: m = m & keep[y0:y1, x0:x1]
    F.a[y0:y1, x0:x1][m] = part[m]


def grid(w, h, ox, oy):
    Y, X = np.mgrid[0:math.ceil(h * S), 0:math.ceil(w * S)].astype(float); return (X + 0.5) / S - ox, (Y + 0.5) / S - oy


SHADES = [(36, 17, 52), (74, 44, 100), (124, 92, 148), (190, 166, 206)]
STONES = [(30, 16, 42), (56, 34, 74), (88, 60, 110), (126, 98, 148)]


def around(on):
    o = np.pad(on, 1); n = o.copy()
    for d in ((0, 1), (1, 0), (0, -1), (-1, 0)): n |= np.roll(o, d, (0, 1))
    return n[1:-1, 1:-1] & ~on


def lit(zf, on, seed=0, gain=1.0, tones=SHADES, cuts=(0.2, 0.52, 0.84)):
    """A height field in four flat tones (light from the upper left), its lone pixels cleaned away, one pixel of outline."""
    gy, gx = np.gradient(zf * gain * S); l = (0.52 * gx + 0.62 * gy + 0.58) / np.sqrt(gx ** 2 + gy ** 2 + 1)
    v = np.zeros(l.shape, int)
    for c in cuts: v += l > c
    v[~on] = -1
    for _ in range(2):
        p = np.pad(v, 1, constant_values=-1); nb = np.stack([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])
        lone = on & (nb != v).all(0); v[lone] = np.sort(nb, 0)[2][lone]
    out = np.zeros((*v.shape, 4), np.uint8)
    for i, c in enumerate(tones): out[on & (v == i)] = (*c, 255)
    out[on & (v < 0)] = (*tones[0], 255); out[around(on)] = (*INK, 255)
    return out


def dim(img):
    """What stands farther back: every tone one step down."""
    o = img.copy()
    for t in (SHADES, STONES):
        for i in (1, 2, 3): o[(img[..., :3] == t[i]).all(-1) & (img[..., 3] > 0)] = (*t[i - 1], 255)
    return o


def stone(kind, H, seed):
    """A gravestone, lit; (30, 74) is the middle of its foot."""
    r = np.random.default_rng(seed); X, Y = grid(60, 80, 30, 74); lean = r.uniform(-0.16, 0.16); X = X + lean * Y
    w = H * (0.36 if kind != 2 else 0.13)
    if kind == 0: on = (np.abs(X) < w) & (Y > -H + w) & (Y < 6) | (np.hypot(X, Y + H - w) < w)                        # round
    elif kind == 1: on = (np.abs(X) < w * (1 - 0.0 * Y)) & (Y < 6) & (Y > -H + 0.9 * np.abs(X))                          # pointed
    else: on = (np.abs(X) < w) & (Y > -H) & (Y < 6) | (np.abs(Y + H * 0.66) < w * 0.9) & (np.abs(X) < H * 0.36)          # a cross
    bite = np.hypot(X - w * 0.9, Y + H * 0.95) < H * r.uniform(0.1, 0.26); on &= ~bite                                   # a broken corner
    edge = on.copy()
    for d in ((0, 1), (1, 0), (0, -1), (-1, 0)): edge &= np.roll(on, d, (0, 1))
    hgt = on * 6.0 + edge * 3.0
    img = lit(hgt, on, seed, 0.6, STONES, (0.1, 0.3, 0.9))
    f = Frame(60, 80); f.a = img
    if kind < 2:
        for i in range(2):                                                                                              # worn letters
            y = 74 - H * 0.6 + i * 6; L = w * r.uniform(0.35, 0.62); f.line(30 - L - lean * (y - 74), y, 30 + L - lean * (y - 74), y, 1.6, 1.6, STONES[0])
    x, y, a = 30 + r.uniform(-w, w) * 0.5 - lean * -H * 0.8, 74 - H * 0.86, 1.4
    for _ in range(4):
        x1, y1 = x + 5 * math.cos(a), y + 5 * math.sin(a); m = Frame(60, 80); m.line(x, y, x1, y1, 1.6, 1.6, INK); q = (m.a[..., 3] > 0) & on; f.a[q] = m.a[q]; x, y, a = x1, y1, a + r.choice((-0.8, 0.8))
    return f.a


def field():
    r = np.random.default_rng(401)
    W, H, cx, gy = 326, 110, 78.0, 84.0
    back = [(x, dy, h, k, r.uniform(0, 0.22)) for x, dy, h, k in ((-62, -13, 34, 2), (-34, -15, 27, 0), (40, -14, 30, 1), (66, -16, 42, 2), (98, -13, 26, 0), (128, -15, 32, 0), (164, -14, 38, 1), (196, -16, 28, 2), (226, -13, 34, 0))]
    front = [(x, dy, h, k, r.uniform(0.05, 0.25)) for x, dy, h, k in ((-66, 15, 26, 0), (60, 18, 22, 1), (112, 20, 27, 2), (222, 17, 27, 1))]
    im = {(i, n): stone(k, h, 410 + 20 * n + i) for n, row in enumerate((back, front)) for i, (x, dy, h, k, t0) in enumerate(row)}
    noise = grains(r, H, W)
    clods = [(i, n, r.uniform(-13, 13), r.uniform(30, 90), r.uniform(1.2, 2.6)) for (i, n) in im for _ in range(6)]
    RISE, SINK = 17, 13
    out = ([], [])
    for k in range(RISE + 1 + SINK):
        t = (k + 1) / FPS if k <= RISE else 99.0
        down = max(0, k - RISE) / SINK
        for n, row in enumerate((back, front)):
            F = Frame(W, H)
            for i, (x, dy, h, kd, t0) in enumerate(row):
                u = clamp((t - t0) / 0.26); up = 1 - (1 - u) ** 2 * math.cos(3.2 * u) if u > 0 else 0
                y = gy + dy; sinkage = h * 1.1 * (1 - up) + h * 1.15 * clamp(down * 1.5 - t0 * 2) ** 2
                jit = 0.8 * math.sin(k * 2.1 + i) * (0 < u < 1 or down > 0)
                if up > 0.02: put(F, dim(im[i, n]) if n == 0 else im[i, n], 30, 74, cx + x + jit, y + sinkage, floor=y + 1)
                if u > 0:                                                                                                # the broken earth at its foot
                    q = min(1, u * 2) * (1 - down)
                    for m, col in ((1.4, INK), (0.0, (30, 20, 40)), (-1.6, (58, 42, 72))):
                        if 4.2 * q + m > 0.5: F.put((((F.x - cx - x) / (h * 0.52 * q + m + 0.1)) ** 2 + ((F.y - y - 0.5) / (3.6 * q + m * 0.6 + 0.1)) ** 2 < 1) & (F.y > y - 3), col)
                    s.smoke(F, [(cx + x + (j - 1.5) * 8 * ease(u), y - 3 - 9 * clamp((t - t0) / 0.5), 5.0, clamp((t - t0) / 0.55)) for j in range(4)] if t < 9 else [], noise)
            for i, nn, dx, vy, sz in clods:
                if nn != n: continue
                x, dy, h, kd, t0 = row[i]; tt = t - t0
                y = gy + dy - vy * tt + 230 * tt * tt
                if 0 < tt < 0.6 and y < gy + dy + 1: F.put((np.abs(F.x - cx - x - dx * (0.4 + 1.6 * tt)) < sz) & (np.abs(F.y - y) < sz * 0.8), (58, 42, 72)); F.put((np.abs(F.x - cx - x - dx * (0.4 + 1.6 * tt)) < sz - 0.8) & (np.abs(F.y - y) < sz * 0.8 - 0.8), (30, 20, 40))
            out[n].append(F)
    hold = 3.9 - (RISE + SINK) / FPS
    for n, nm in enumerate(("grave_field_back", "grave_field_front")):
        save(OUT, nm, out[n], FPS, (cx, gy))
        p = OUT / nm / "sheet.json"; d = json.loads(p.read_text()); d["frames"][RISE:RISE + 1] = [dict(d["frames"][RISE], duration=50)] * int(hold * 20); p.write_text(json.dumps(d, indent=1))


def rain():
    r = np.random.default_rng(431)
    W, H, cx, gy, N = 218, 156, 52, 142, 16
    dr = [(int(r.integers(0, W + 24)), r.uniform(0, 1), int(r.integers(-9, 11)), bool(i % 3 == 0)) for i in range(64)]
    fr = []
    for k in range(N):
        f = fxkit.Frame(W, H)
        def dot(x, y, c):
            if 0 <= x < W and 0 <= y < H: f.a[int(y), int(x)] = (*c, 255)
        for x, ph, dy, near in dr:
            u = (ph + k / N) % 1.0; end = gy + dy; y = int(u * 1.25 * end); c0, c1 = (SHADES[1], SHADES[2]) if near else (SHADES[0], SHADES[1])
            if y < end:
                for i in range(7 if near else 5): dot(x - (y - i) // 6, y - i, c1 if i < 2 else c0)
            else:                                                                                                        # three pictures of a splash
                q = int((u * 1.25 - 1) / 0.25 * 4); X = x - end // 6
                for a, b in (((0, 0), (-1, 0), (1, 0)), ((-2, -1), (2, -1), (-1, 0), (1, 0), (0, -2)), ((-3, -2), (3, -2), (-2, 0), (2, 0)), ((-3, 0), (3, 0)))[min(q, 3)]: dot(X + a, end + b, c1)
        fr.append(f)
    fxkit.save(OUT, "grave_rain", fr, 20.0, (cx, gy), True)


def wave():
    r = np.random.default_rng(441)
    w, h, cx, gy = 190, 116, 66.0, 94.0
    END = TRAVEL + 0.45
    crest = [(r.uniform(-20, 100), r.uniform(0, 1), r.uniform(6, 13), r.uniform(0, 6.28), int(r.integers(1, 4))) for _ in range(64)]
    heads = [(-2, 0.86, 0.0), (18, 1.02, 1.9), (40, 0.8, 3.6), (64, 0.62, 5.0)]
    arms = [(8, 24, 0.2), (30, 28, 1.4), (52, 22, 2.8), (76, 18, 4.1)]
    noise = grains(r, h, w)
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(w, h), Frame(w, h)
        grow = ease(t / 0.16); brk = clamp((t - TRAVEL) / 0.45)
        prof = lambda x: (58 * math.exp(-((x - 6) / 26) ** 2) + 26 * math.exp(-((x - 50) / 40) ** 2) + 8) * grow
        q = [[], []]
        for i, (x, v, R, ph, sp) in enumerate(crest):
            roll = 5.0 * t * sp + ph                                                                                     # each puff rolls over in the wave
            H0 = prof(x); x1 = x - 24 * brk * v + 6 * math.cos(roll); y1 = gy - v * H0 * (1 - 0.5 * brk) - 4 + 5 * math.sin(roll)
            q[i % 3 == 0].append((cx + x1, y1, R * grow * (0.8 if i % 3 == 0 else 1.1), 0.02 + 0.98 * brk if brk > 0 else 0.0))
        s.smoke(b, q[0], noise)
        for x, H0, ph in arms:
            if brk < 0.6: s.hand(b, cx + x, gy + 1, H0 * grow * (1 - brk) + prof(x) * 0.55, -0.35, 0.3 + 0.5 * brk, -1, t, ph)
        for x, v, ph in heads:
            if brk < 0.75 and grow > 0.4: s.wraith(b, cx + x - 30 * brk + 3 * math.sin(9 * t + ph), gy - prof(x) * v + 3 * math.cos(9 * t + ph), 0.72, t + ph, -1, brk, brk > 0.4, int(ph * 3))
        s.smoke(f, [(X, min(Y + 26, gy + 9), R, u) for X, Y, R, u in q[1] if Y > gy - 44], noise)
        for F in (b, f): F.put(F.y > gy + 16, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "miasma_wave_back", bk, FPS, (cx, gy)); save(OUT, "miasma_wave_front", ft, FPS, (cx, gy))


def choke():
    r = np.random.default_rng(451)
    w, h, cx, gy = 130, 140, 65.0, 122.0
    puffs = [(r.uniform(0, 6.28), r.uniform(0, 1), r.uniform(5, 10), r.uniform(0, 0.25), r.uniform(0.8, 1.15)) for _ in range(46)]
    noise = grains(r, h, w); bk, ft = [], []
    for k in range(26):
        t = (k + 1) / FPS; b, f = Frame(w, h), Frame(w, h)
        for F, near in ((b, False), (f, True)):
            q = []
            for a, v, R, t0, d in puffs:
                u = (t - t0) / 0.6; th = a - 8.5 * t
                if 0 < u < 1 and (math.sin(th) > 0) == near: q.append((cx + (36 - 10 * u) * d * math.cos(th), gy - 6 - 86 * v * ease(u * 1.6) + 9 * math.sin(th), R * min(1, u * 6) * (0.6 if near else 1), u))
            s.smoke(F, q, noise)
        for i in range(3):
            u = (t - 0.05 * i) / 0.72; th = 2.1 * i - 9 * t
            if 0.05 < u < 0.95: s.wraith(f if math.sin(th) > 0 else b, cx + 37 * math.cos(th), gy - 18 - 70 * ease(u) + 9 * math.sin(th), 0.55, t + i, 1 if math.sin(th) > 0 else -1, clamp(u * 1.6 - 0.8), math.sin(th) < 0, i)
        bk.append(b); ft.append(f)
    save(OUT, "miasma_choke_back", bk, FPS, (cx, gy)); save(OUT, "miasma_choke_front", ft, FPS, (cx, gy))


def spear(H, R, lean, bend, seed):
    """A bowed spear of bone, knuckled at the joints, lit; (50, 116) is its root."""
    X, Y = grid(100, 120, 50, 116); a, x, y = -math.pi / 2 + lean, 0.0, 4.0; n = 7; zf = np.zeros_like(X)
    for i in range(n):
        x1, y1 = x + (H + 4) / n * math.cos(a), y + (H + 4) / n * math.sin(a)
        r0, r1 = R * (1 - i / n) ** 0.8 + 0.5, R * (1 - (i + 1) / n) ** 0.8 + 0.35
        zf = np.maximum(zf, cone(X, Y, x, y, x1, y1, r0, r1) * 1.6)
        if i in (2, 4): zf = np.maximum(zf, dome(X, Y, x, y, r0 * 1.45, r0 * 0.95, r0 * 2.0))
        x, y, a = x1, y1, a + bend / n
    return lit(zf, zf > 0.5, seed)


def thicket(name, spots, tell, seed, stones):
    r = np.random.default_rng(seed)
    w, h, cx, gy = 170, 140, 85.0, 118.0
    HOLD, OFF = 0.3, 0.4
    END = tell + HOLD + OFF
    im = [spear(H, R, lean, bend, seed + i) for i, (x, y, H, R, lean, bend, t0) in enumerate(spots)]
    span = max(abs(p[0]) for p in spots) + 9
    cracks = []
    for i in range(11):
        a = 2 * math.pi * i / 11 + r.uniform(-0.2, 0.2); x, y, pts = 0.0, 0.0, [(0.0, 0.0)]
        for _ in range(7): x += span / 7.6 * math.cos(a) + r.uniform(-3, 3); y += 0.25 * span / 7.6 * math.sin(a) + r.uniform(-1.2, 1.2); pts.append((x, y))
        cracks.append(pts)
    rocks = [(r.uniform(0, 6.28), r.uniform(20, 110), r.uniform(90, 250), r.uniform(1.6, 4), r.uniform(0, 6), r.uniform(-10, 10)) for _ in range(stones)]
    puffs = [(r.uniform(0, 6.28), r.uniform(0.7, 1.2), r.uniform(4, 9), r.uniform(0, 0.1)) for _ in range(stones + 8)]
    noise = grains(r, h, w); bk, ft = [], []
    for k in range(int(END * FPS) + 1):
        t = (k + 1) / FPS; T = t - tell; b, f = Frame(w, h), Frame(w, h)
        u = clamp(t / tell); old = clamp((T - HOLD) / OFF)
        q = (0.35 + 0.65 * u) * (1 - old)
        swell = (2 + 9 * u * u + 1.2 * math.sin(t * 70) * u) if T < 0 else 5 * (1 - old)
        if q > 0.04:                                                                                                     # the floor lifts: a mound, lit through its cracks
            for m, col in ((1.8, INK), (0.0, (26, 16, 36)), (-2.0, (44, 30, 58))):
                X, Y = (b.x - cx) / (span * q + m + 1), (b.y - gy)
                top = -swell * np.sqrt(np.clip(1 - X * X, 0, 1)) - m; bot = 0.27 * span * q * np.sqrt(np.clip(1 - X * X, 0, 1)) + m
                b.put((np.abs(X) < 1) & (Y > top - 0.22 * span * q * np.sqrt(np.clip(1 - X * X, 0, 1))) & (Y < bot), col)
            hot = K if 0 < T < 0.07 else V if u > 0.6 else DIM
            for pts in cracks:
                n = max(1, int(len(pts) * min(1, u * 1.3)) - 1)
                for m, col in ((1.3, INK), (0.0, hot if old < 0.5 else DIM)):
                    for (x0, y0), (x1, y1) in zip(pts[:n], pts[1:n + 1]):
                        lift = lambda x: swell * max(0, 1 - (x / span) ** 2) * 0.8
                        b.line(cx + x0 * q, gy + y0 - lift(x0), cx + x1 * q, gy + y1 - lift(x1), 2.0 * u + m, 1.4 * u + m, col)
        order = sorted(range(len(spots)), key=lambda i: spots[i][1])
        for i in order:
            x, y, H, R, lean, bend, t0 = spots[i]; F = f if y > 0 else b
            tip = 0.10 * clamp((u - 0.55) / 0.45) if T < t0 else 0                                                        # the points already show in the cracks: the last warning
            up = max(tip, 1 - (1 - clamp((T - t0) / 0.07)) ** 2) * (1 - 0.9 * old ** 2)
            if up <= 0.02: continue
            shake = 1.0 * math.sin(k * 2.6 + i) * (0 < T - t0 < 0.16)
            keep = (noise > old * 1.3 - 0.25)
            put(F, im[i] if y > -6 else dim(im[i]), 50, 116, cx + x + shake, gy + y + (H + 6) * (1 - up), keep, gy + y + 2)
            if T > t0:
                for m, col in ((1.4, INK), (0, (44, 30, 58))): F.put((((F.x - cx - x) / (R * 1.7 + m)) ** 2 + ((F.y - gy - y - 1) / (2.4 + m * 0.7)) ** 2 < 1) & keep, col)
        if T > 0:
            cl = [(cx + (span * 0.6 + 26 * ease(T / 0.5)) * d * math.cos(a), gy + 0.3 * (span * 0.6 + 26 * ease(T / 0.5)) * d * math.sin(a) - 14 * T, R * min(1, (T - t0) * 12), (T - t0) / 0.55 if T > t0 else -1, math.sin(a) > 0) for a, d, R, t0 in puffs]
            s.smoke(b, [c[:4] for c in cl if not c[4]], noise); s.smoke(f, [c[:4] for c in cl if c[4]], noise)
            for i, (a, vx, vy, sz, a0, wsp) in enumerate(rocks):
                y = gy + 6 * math.sin(a) - vy * T + 420 * T * T
                if y < gy + 9 * math.sin(a) + 3: g.slab(f if i % 2 else b, cx + vx * math.cos(a) * T + 14 * math.cos(a), y, sz, a0 + wsp * T, i, RIM if T < 0.2 else DIM)
        bk.append(b); ft.append(f)
    if name == "bone_run":
        for b, f in zip(bk, ft): m = f.a[..., 3] > 0; b.a[m] = f.a[m]
        save(OUT, name, bk, FPS, (cx, gy)); return
    save(OUT, name + "_back", bk, FPS, (cx, gy)); save(OUT, name + "_front", ft, FPS, (cx, gy))


THORNS = [(-31, -5, 62, 5.5, 0.30, -0.5, 0.02), (-17, -9, 84, 6.5, 0.16, -0.25, 0.0), (2, -11, 98, 7.0, -0.03, 0.12, 0.01), (20, -9, 80, 6.2, -0.18, 0.3, 0.0), (33, -4, 58, 5.4, -0.34, 0.5, 0.03),
          (-26, 5, 40, 5.0, 0.42, -0.5, 0.0), (-9, 9, 34, 4.6, -0.2, 0.5, 0.02), (11, 9, 38, 4.8, 0.24, -0.5, 0.01), (28, 5, 42, 5.0, -0.42, 0.5, 0.0)]
RUN = [(-13, -4, 40, 4.6, -0.3, 0.2, 0.02), (1, -6, 54, 5.4, -0.2, 0.2, 0.0), (15, -3, 38, 4.4, -0.42, 0.3, 0.01), (-6, 4, 26, 3.8, -0.36, 0.3, 0.01), (9, 5, 24, 3.6, -0.1, 0.2, 0.03)]


def thorns(): thicket("bone_thorns", THORNS, TELL, 461, 16)
def run(): thicket("bone_run", RUN, SHORT, 481, 8)


def grip():
    r = np.random.default_rng(491)
    w, h, cx, gy = 180, 170, 90.0, 146.0
    X, Y = grid(w, h, cx, gy)
    # each finger: where it leaves the floor, its bones, how it stands open / shut
    FN = [(-40, -5, (40, 30, 24, 17), (-1.85, -1.55, -1.05, -0.3), False), (-15, -10, (50, 36, 27, 18), (-1.72, -1.5, -0.9, 0.2), False), (17, -10, (49, 35, 26, 18), (-1.42, -1.62, -2.3, -3.3), False),
          (41, -4, (39, 29, 23, 16), (-1.25, -1.6, -2.2, -2.95), True), (-24, 9, (30, 25, 19), (-1.7, -0.95, -0.1), True)]
    puffs = [(r.uniform(0, 6.28), r.uniform(0.7, 1.3), r.uniform(5, 11), r.uniform(0, 0.12)) for _ in range(34)]
    noise = grains(r, h, w); rag = noise
    bk, ft = [], []
    for k in range(30):
        t = (k + 1) / FPS; b, f = Frame(w, h), Frame(w, h)
        up, shut, gone = ease(t / 0.1), clamp((t - 0.06) / 0.1) ** 1.5, clamp((t - 0.5) / 0.4)
        squeeze = 0.10 * math.exp(-max(0, t - 0.16) * 9) * math.sin(max(0, t - 0.16) * 60) + 0.07 * clamp((t - 0.3) / 0.1)
        for m, col in ((1.6, INK), (0, (26, 16, 36)), (-2.4, (12, 6, 20))):                                              # the hole it came out of
            b.put(((b.x - cx) / (52 * up * (1 - gone) + m + 0.1)) ** 2 + ((b.y - gy) / (13 * up * (1 - gone) + m * 0.6 + 0.1)) ** 2 < 1, col)
        cl = [(cx + (30 + 34 * ease(t / 0.5)) * d * math.cos(a), gy + 0.28 * (30 + 34 * ease(t / 0.5)) * d * math.sin(a) - 26 * t, R * min(1, (t - t0) * 12), (t - t0) / 0.8 if t > t0 else -1, math.sin(a) > 0) for a, d, R, t0 in puffs]
        s.smoke(b, [c[:4] for c in cl if not c[4]], noise)
        for near in (False, True):
            F = f if near else b
            for n, (x0, y0, L, A, nr) in enumerate(FN):
                if nr != near: continue
                zf = np.zeros_like(X); x, y = x0, y0 + 78 * (1 - up); open_ = 0.62 * (1 - shut) - squeeze
                sg = 1 if x0 < 0 else -1
                for i, (l, a) in enumerate(zip(L, A)):
                    aa = a - sg * open_ * (0.35 + 0.55 * i); x1, y1 = x + l * math.cos(aa), y + l * math.sin(aa)
                    wd = (6.6 - 1.0 * i) * (0.86 if near and n == 4 else 1); last = i == len(L) - 1
                    mx, my = (x + x1) / 2, (y + y1) / 2
                    zf = np.maximum(zf, cone(X, Y, x, y, mx, my, wd, wd * 0.62) * 1.5); zf = np.maximum(zf, cone(X, Y, mx, my, x1, y1, wd * 0.62, 0.5 if last else wd * 0.86) * 1.5)
                    zf = np.maximum(zf, dome(X, Y, x, y, wd * 1.22, wd * 1.12, wd * 2.1))                                    # the knuckle
                    x, y = x1, y1
                img = lit(zf, zf > 0.6, 7 + n)
                put(F, img if near else dim(img), 0, 0, 0, 0, (rag > gone * 1.35 - 0.1), gy + y0 + 3)
        s.smoke(f, [(c[0], c[1] + 3, c[2] * 0.75, c[3]) for c in cl if c[4]], noise)
        bk.append(b); ft.append(f)
    save(OUT, "grave_grip_back", bk, FPS, (cx, gy)); save(OUT, "grave_grip_front", ft, FPS, (cx, gy))


FACE = ("...######...", "..#LLLLLL#..", ".#LLLLLLll#.", "#LLLLLLllld#", "#LLLLLLllld#", "#lL#LLL##ld#", "#e##lL####d#", "#K##lL#K##d#", "##e#Ll#e##d#", ".#LL#LllldD#",
        ".#L##Lllld#.", "..#LLLlld#..", "..#L#L#L#d#.", "..########d#", "..#L#L#L#dd#", "...#lLlld##.", "....#####...")
FC = {"#": INK, "L": (226, 212, 232), "l": (176, 152, 194), "d": (112, 84, 136), "D": (74, 44, 100), "e": (92, 34, 120), "K": (255, 120, 220)}
ROBE = [(18, 8, 28), (38, 20, 54), (66, 38, 90), (104, 70, 132)]


def curve(pts, n=8):
    """A smooth line through the points."""
    p = [pts[0], *pts, pts[-1]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n):
            t = i / n; out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return out + [pts[-1]]


def specter(sw, W=150, H=92, ox=6, oy=44):
    """The reaper in its own pixels, drawn part over part; (ox, oy) is the point of its scythe; sw: where the shroud's swing is (radians)."""
    a = np.zeros((H, W, 4), np.uint8)
    def mask(pts):
        im = Image.new("1", (W, H)); ImageDraw.Draw(im).polygon([(x + ox, y + oy) for x, y in pts], fill=1); return np.array(im)
    def lay(m, tones, rim=True, edge=True):
        """Flat tone 1, a lit edge above and to the left, a shadow under and to the right, an outline."""
        if edge: a[around(m)] = (*INK, 255)
        a[m] = (*tones[1], 255)
        s1 = np.roll(np.pad(m, 1), (1, 1), (0, 1))[1:-1, 1:-1]; s2 = np.roll(np.pad(m, 2), (-2, -2), (0, 1))[2:-2, 2:-2]
        a[m & ~s2] = (*tones[0], 255)
        if rim: a[m & ~s1] = (*tones[2], 255)
    bob = round(1.2 * math.sin(sw))
    up = lambda pts: [(x, y + bob) for x, y in pts]
    # the shroud: long torn strips streaming back, the far ones first
    for n, (y0, L, wd, ph, dk) in enumerate(((-9, 60, 15, 0.4, 1), (22, 56, 14, 2.9, 1), (6, 76, 17, 2.2, 1), (-2, 72, 17, 1.4, 0), (14, 68, 18, 3.9, 0))):
        top, bot = [], []
        for i in range(9):
            u = i / 8; x = 70 + L * u; y = y0 + bob + 7 * u * math.sin(sw - 4.2 * u + ph) - 4 * u
            w = wd * (1 - u) ** 0.7; notch = (0, 0, 2, 0, 3, 0, 2, 0, 0)[i]
            top.append((x, y - w / 2)); bot.append((x + (3 if i % 2 else 0), y + w / 2 - notch))
        m = mask(top + bot[::-1]); lay(m, [ROBE[0], ROBE[0] if dk else ROBE[1], ROBE[1] if dk else ROBE[2]])
        if not dk:                                                                                                       # one long fold down each near strip
            for i in range(6, 56):
                u = i / 64; x = int(70 + L * u) + ox; y = int(round(y0 + bob + 7 * u * math.sin(sw - 4.2 * u + ph) - 4 * u + 1.5)) + oy
                if m[y, x]: a[y, x] = (*ROBE[0], 255)
                if m[y - 1, x] and i % 9 < 6: a[y - 1, x] = (*ROBE[2], 255)
    # the scythe's haft, behind the hands
    haft = curve([(36, -30), (43, -12), (50, 3), (57, 17), (68, 32)], 10)
    hm = np.zeros((H, W), bool)
    for x, y in haft:
        X, Y = int(round(x)) + ox, int(round(y)) + oy + bob; hm[Y, X:X + 2] = True
    # the body: a hunched back under the robe, open at the waist into rags
    body = curve(up([(56, 4), (62, -6), (74, -9), (86, -4), (92, 8), (90, 20)]), 6) + up([(86, 26), (83, 21), (79, 30), (75, 23), (70, 31), (66, 22), (60, 25), (58, 14)])
    lay(mask(body), ROBE)
    for x0, y0, x1, y1 in ((70, -2, 68, 20), (77, -3, 78, 22), (84, 2, 85, 18)):                                         # folds
        for i in range(14): a[int(y0 + (y1 - y0) * i / 13) + oy + bob, int(x0 + (x1 - x0) * i / 13) + ox] = (*ROBE[0], 255)
        for i in range(2, 11): a[int(y0 + (y1 - y0) * i / 13) + oy + bob, int(x0 + (x1 - x0) * i / 13) + ox - 1] = (*ROBE[2], 255)
    a[around(hm)] = (*INK, 255); a[hm] = (*SHADES[2], 255); a[hm & np.roll(hm, 1, 1)] = (*SHADES[1], 255)
    # the hood: a peak falling back over the shoulders
    hood = curve(up([(50, -8), (47, -18), (50, -29), (59, -35), (70, -36), (82, -31), (90, -34), (85, -24), (82, -14), (84, -4)]), 6) + up([(74, 1), (64, 0), (55, -2)])
    lay(mask(hood), ROBE)
    for i, (x, y) in enumerate(((72, -31), (74, -28), (76, -24), (77, -20), (77, -16), (76, -12), (74, -8))): a[y + oy + bob, x + ox:x + ox + 2] = (*ROBE[0], 255); a[y + oy + bob, x + ox - 2:x + ox] = (*ROBE[2], 255)
    hole = mask(curve(up([(50, -7), (49, -17), (52, -26), (59, -30), (66, -27), (69, -18), (67, -8), (60, -3)]), 6)); a[hole] = (*INK, 255)
    ring = hole & ~np.roll(np.pad(hole, 1), (-1, -1), (0, 1))[1:-1, 1:-1]; a[ring] = (*ROBE[3], 255)                      # the hood's lining catches the light
    for j, row in enumerate(FACE):
        for i, ch in enumerate(row):
            if ch != ".": a[-25 + j + oy + bob, 51 + i + ox] = (*FC[ch], 255)
    # sleeves and hands of bone round the haft
    for sl, hx, hy in ((((70, 3), (62, 0), (55, 1), (53, 9), (58, 13), (60, 10), (63, 15), (72, 14)), 49, 3), (((82, 12), (72, 11), (64, 14), (62, 23), (66, 27), (69, 23), (72, 28), (82, 23)), 57, 17)):
        sm = mask(up(sl)); lay(sm, ROBE)
        for i in range(5):                                                                                              # creases at the elbow
            Y, X = int(sl[0][1]) + 3 + i + oy + bob, int(sl[0][0]) - 4 - i + ox
            if sm[Y, X]: a[Y, X] = (*ROBE[2], 255); a[Y + 1, X] = (*ROBE[0], 255)
        for i in range(4):                                                                                              # four fingers over the haft
            Y = hy + i * 2 + oy + bob - 2; X = hx + i // 2 + ox - 1
            a[Y, X - 1:X + 6] = (*INK, 255); a[Y + 1, X - 1:X + 6] = (*INK, 255); a[Y, X:X + 5] = (*FC["l"], 255); a[Y, X:X + 2] = (*FC["L"], 255)
    # the blade: a long hook, its point leading
    bl = curve([(0, 0), (1, -10), (7, -21), (18, -29), (31, -32), (41, -30)], 8) + curve([(41, -24), (31, -25), (21, -22), (12, -15), (6, -7), (0, 0)], 8)
    m = mask(up(bl)); lay(m, [SHADES[1], SHADES[2], SHADES[2]])
    inner = m & ~np.roll(np.pad(m, 2), (-2, -2), (0, 1))[2:-2, 2:-2]; a[inner] = (*FC["L"], 255)                         # the edge
    a[m & ~np.roll(np.pad(m, 1), (1, 1), (0, 1))[1:-1, 1:-1] & ~inner] = (*SHADES[1], 255)
    c = mask(up([(37, -34), (43, -34), (44, -22), (39, -22)])); lay(c, [ROBE[0], SHADES[1], SHADES[3]])                   # the iron that holds it
    return a


def reaper():
    fr = []
    for k in range(12):
        f = fxkit.Frame(150, 92); f.a = specter(2 * math.pi * k / 12); fr.append(f)
    fxkit.save(OUT, "grave_reaper", fr, 20.0, (6, 44), True)


def reaper_break():
    """Cut on the hero's blade: it comes apart in blocks, the pieces fly back and fall as rags."""
    r = np.random.default_rng(521); base = specter(1.0); W, H = 170, 104
    ys, xs = np.nonzero(base[..., 3]); cell = (ys // 6) * 100 + xs // 7
    mv = {c: (r.uniform(20, 120), r.uniform(-60, 40), r.uniform(0.25, 0.6)) for c in np.unique(cell)}
    vx, vy, life = (np.array([mv[c][i] for c in cell]) for i in range(3)); fr = []
    for k in range(18):
        t = (k + 1) / FPS; f = fxkit.Frame(W, H); tt = max(0.0, t - 0.05)
        X, Y = np.round(xs + vx * tt * (1 - 0.7 * tt)).astype(int), np.round(ys + vy * tt + 90 * tt * tt).astype(int)
        shrink = tt / life; inside = np.maximum(np.abs(ys % 6 - 2.5) / 3, np.abs(xs % 7 - 3) / 3.5) < 1.05 - shrink
        on = (tt < life) & inside & (X >= 0) & (X < W) & (Y >= 0) & (Y < H); f.a[Y[on], X[on]] = base[ys[on], xs[on]]
        fr.append(f)
    fxkit.save(OUT, "reaper_break", fr, FPS, (6, 44))


def reap():
    z.Frame, z.FPS, z.save = Frame, FPS, lambda out, name, *a: save(out, name.replace("fz_wound4", "grave_reap"), *a)
    z.wound(4, 176, 66, -13, 531)


JOBS = {n: globals()[n] for n in ("field", "rain", "wave", "choke", "thorns", "run", "grip", "reaper", "reaper_break", "reap")}
if __name__ == "__main__":
    for n in sys.argv[2:] or JOBS: JOBS[n]()
