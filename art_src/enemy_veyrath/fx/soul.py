"""Soul-Devouring Eye, 60 fps: python -I soul.py <out dir> [names]
  soul_seal              an eye opens in the floor under the hero, glares at 0.9 s and 1.6 s (1.95 s; pivot = his feet)
  eye_charge             souls spiralling into his eye (0.62 s; pivot = the eye)
  soul_beam              the gaze: a torrent of black smoke with the faces of the dead in it, one thread of lightning (0.5 s; pivot = the eye at its right end; it strikes
                         LEN cells to the left of the pivot, level)
  soul_rend_back/_front  the beam lands: the soul torn out behind him (0.85 s; pivot = the hero's feet)
  soul_burst_back/_front the chain bursts: hooks and links flung out of him, a ring of black fire (1.1 s; same pivot)
  soul_hands_back/_front dead hands out of the floor eye, holding the bound hero (1.12 s; same pivot)
  soul_wraith            the stolen soul, flying right (0.4 s loop; pivot = its face)
  chain_parts            one picture: the chain's links and its hook, for VeyrathSoulEyeFx (no animation)"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground as g  # noqa: E402
from fxkit import INK, Frame, save  # noqa: E402

OUT, FPS = g.OUT, 60.0
W, P, K, M, V, D, B = g.WHITE, g.PALE, g.PINK, g.MAG, g.VIO, g.DEEP, g.ABYSS
LEN = 120


def clamp(v): return max(0.0, min(1.0, v))


def ease(v): v = clamp(v); return 1 - (1 - v) ** 3


def seal():
    r = np.random.default_rng(211)
    w, h, cx, cy = 150, 62, 75.0, 34.0
    END = 1.95
    runes = [(a, int(r.integers(4))) for a in np.linspace(0, 2 * math.pi, 19)[:-1]]
    lash = [(a + r.uniform(-0.08, 0.08), r.uniform(6, 13)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
    motes = [(r.uniform(0, 6.28), r.uniform(18, 62), r.uniform(0.25, 1.6), r.uniform(12, 30)) for _ in range(34)]
    fr = []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        f = Frame(w, h)
        op = ease((t - 0.12) / 0.4) * (1 - ease((t - 1.72) / 0.2)) * (0.12 if 1.22 < t < 1.27 else 1.0)   # one blink between the two glares
        hot = max(clamp(1 - abs(t - 0.9) / 0.14), clamp(1 - abs(t - 1.6) / 0.16))
        grow = ease(t / 0.22) * (1 - ease((t - 1.76) / 0.18))
        X, Y = (f.x - cx), (f.y - cy) / 0.33
        q = np.hypot(X, Y); ang = np.arctan2(Y, X)
        for R, wd, c in ((66 * grow, 2.6, INK), (66 * grow, 1.1, K if hot > 0.3 else M), (52 * grow, 1.8, INK), (52 * grow, 0.8, V)):
            f.put(np.abs(q - R) < wd * 1.3, c)
        for a, kind in runes:                                                               # the script between the two rings, turning
            a2 = a + 0.5 * t; x, y = cx + 59 * grow * math.cos(a2), cy + 0.33 * 59 * grow * math.sin(a2)
            c = P if hot > 0.4 else K
            if grow > 0.7: f.line(x - 2, y, x + 2, y, 0.8, 0.8, c); f.line(x + kind - 1.5, y - 1.6, x + 1.5 - kind, y + 1.6, 0.8, 0.8, c)
        lid = lambda x: 15.5 * np.sqrt(np.clip(1 - (x / 47.0) ** 2, 0, 1)) ** 1.5
        L = lid(X * 1.0) * op
        yy = f.y - cy
        f.put((np.abs(X) < 49) & (np.abs(yy) < L + 2.2), INK)
        inside = np.abs(yy) < L
        f.put(inside, B); f.put(inside & (np.abs(yy) < L - 1.6), D)
        vein = (np.sin(ang * 13 + 2 * np.sin(q * 0.35)) > 0.82) & (q > 20)
        f.put(inside & vein, V)
        ir = np.hypot(X, yy / 0.62)
        f.put(inside & (ir < 20), INK); f.put(inside & (ir < 18), V)
        f.put(inside & (ir < 18) & (np.sin(ang * 17 + 5 * t) > 0.1), M); f.put(inside & (ir < 13 + 3 * hot), K if hot > 0.2 else M)
        f.put(inside & (ir < 13 + 3 * hot) & (np.sin(ang * 11 - 7 * t) > 0.45), P if hot > 0.2 else K)
        slit = np.abs(X) < (2.2 + 5 * (1 - hot)) * np.sqrt(np.clip(1 - (yy / 12.5) ** 2, 0, 1))
        f.put(inside & slit, INK); f.put(inside & (np.hypot(X + 6, (yy + 4) / 0.6) < 2.6), W)
        for a, z in lash:                                                                   # lashes: thorns round the lids
            if op < 0.25: continue
            x0 = 47 * math.cos(a); y0 = math.copysign(float(lid(np.array(x0))), math.sin(a)) * op
            f.line(cx + x0, cy + y0, cx + x0 * 1.0 + z * 0.7 * math.cos(a), cy + y0 + z * 0.55 * math.sin(a) * op, 3.4, 0.6, INK)
            f.line(cx + x0, cy + y0, cx + x0 + z * 0.5 * math.cos(a), cy + y0 + z * 0.4 * math.sin(a) * op, 1.4, 0.4, M)
        for a, d, t0, up in motes:
            u = (t - t0) / 0.5
            if 0 < u < 1: x, y = cx + d * math.cos(a), cy + 0.33 * d * math.sin(a) - up * u; f.line(x, y, x, y + 3 * (1 - u), 1.6, 0.6, K if u < 0.5 else V)
        fr.append(f)
    save(OUT, "soul_seal", fr, FPS, (cx, cy))


def eye_charge():
    r = np.random.default_rng(223)
    w, c = 96, 48.0
    arms = [(r.uniform(0, 6.28), r.uniform(0, 0.28), r.uniform(26, 44), r.uniform(1.8, 3.6), r.uniform(1.8, 3.0)) for _ in range(17)]
    fr = []
    for k in range(int(0.62 * FPS)):
        t = (k + 1) / FPS
        f = Frame(w, w)
        for a, t0, d0, wd, tw in arms:
            v = (t - t0) / 0.34
            if not 0 < v < 1: continue
            pts = []
            for i in range(11):
                s = clamp(v * 1.4 - 0.4 * (1 - i / 10)) ** 1.5; q = a + tw * s; pts.append((c + d0 * (1 - s) * math.cos(q), c + d0 * (1 - s) * math.sin(q) * 0.8))
            for m, col in ((2.2, INK), (0.0, V), (-1.5, D)):
                for i in range(10):
                    if wd * i / 10 + m > 0.4 and math.dist(pts[i], pts[i + 1]) > 0.05: f.line(*pts[i], *pts[i + 1], wd * i / 10 + m, wd * (i + 1) / 10 + m, col)
        R = 1.5 + 5.5 * ease(t / 0.5) * (1 + 0.2 * math.sin(t * 60)) * (1 - ease((t - 0.56) / 0.06))
        for m, col in ((2.4, INK), (0.8, V), (-0.8, B), (-4.0, K)):
            if R + m > 0.5: f.put(np.hypot(f.x - c, f.y - c) < R + m, col)
        fr.append(f)
    save(OUT, "eye_charge", fr, FPS, (c, c))


# The dark: black smoke with a violet edge, pink only in the eyes and in a thread of lightning.
SM = ((INK, 1.6, 0.0), (B, 0.0, 0.0), ((40, 18, 56), -1.7, 1.2), ((72, 38, 98), -3.7, 2.4))
RIM, DIM, BONE_V, BONE_S = (104, 58, 138), (72, 38, 98), (190, 170, 204), (112, 92, 132)
IRON = ((26, 22, 34), (62, 54, 78), (128, 114, 150))
DARKFIRE = ((B, 1.0, 1.0), (RIM, 0.84, 0.92), (D, 0.62, 0.82), (B, 0.4, 0.66), (INK, 0.2, 0.44))
GHOUL = ("...#####...", "..#BBBSS#..", ".#BBBBBSS#.", "#BBBBBBBSS#", "#Beee#eeeS#", "#BeKe#eKeS#", "#SeeeBeeeS#", ".#SSB#BSS#.", "..#S###S#..", "..#e#e#e#..", "..#eeeee#..", "..#eeeee#..", "..#S#S#S#..", "...#SSS#...", "....###....")


def ghoul(f, x, y, flip=False, dim=False, eyes=True):
    """A screaming skull: hollow, the jaw dropped."""
    c = {"#": INK, "B": BONE_S if dim else BONE_V, "S": DIM if dim else BONE_S, "e": INK, "K": K if eyes else V}
    k = getattr(f, "S", 1.0)                                                                 # a frame of bigger pixels: the face keeps its pixels
    X, Y = int(round(x * k)) - 5, int(round(y * k)) - 7
    for a, row in enumerate(GHOUL):
        for b, ch in enumerate(row[::-1] if flip else row):
            if ch != "." and 0 <= Y + a < f.a.shape[0] and 0 <= X + b < f.a.shape[1]: f.a[Y + a, X + b] = (*c[ch], 255)


def smoke(f, puffs, noise):
    """puffs: (x, y, radius, how far gone 0..1); drawn together so they melt into one cloud. Each is torn: three horns of smoke that turn as it dies."""
    live = []; noise = noise[:f.a.shape[0], :f.a.shape[1]]
    for i, (x, y, R, u) in enumerate(puffs):
        if not (0 <= u < 1 and R > 0.6): continue
        X, Y = f.x - x, (f.y - y) / 0.8
        th = np.arctan2(Y, X) + 2.6 * u * (1 if i % 2 else -1) + 0.09 * np.hypot(X, Y)
        live.append((np.hypot(X, Y) - R * (0.86 + 0.3 * np.sin(3 * th + i * 2.1) + 0.16 * np.sin(7 * th + i)), noise > u * 1.3 - 0.35, Y))
    for col, grow, lift in SM:
        for d, keep, Y in live: f.put(keep & (d < grow * 0.8) & ((lift == 0) | (Y < 1.5)), col)


def beam():
    r = np.random.default_rng(227)
    w, h, ex, cy = 158, 66, 138.0, 33.0
    hx = ex - LEN
    face = [(0.02, -5, False), (0.3, 5, True), (0.55, -3, False), (0.82, 4, True)]
    wisp = [(r.uniform(0, 1), sg, r.uniform(9, 21), r.uniform(16, 34), r.uniform(0, 6), r.uniform(2.4, 4.6)) for sg in (-1, 1) for _ in range(9)]
    pf = [(r.uniform(0, 1), r.uniform(-9, 9), r.uniform(4, 8), r.uniform(0, 0.3)) for _ in range(42)]
    sp = [(a, r.uniform(16, 29), r.uniform(-1.3, 1.3), r.uniform(4, 7)) for a in np.linspace(-1.9, 1.9, 12)]
    noise = r.uniform(0, 1, (h, w))
    fr = []
    for k in range(int(0.5 * FPS)):
        t = (k + 1) / FPS
        f = Frame(w, h)
        run, gone = clamp(t / 0.045), clamp((t - 0.24) / 0.25)
        X = f.x; on = (X >= ex - LEN * run) & (X <= ex + 1); u = (ex - X) / LEN
        mid = cy + (1.5 + 3 * gone) * np.sin(u * 8 - 24 * t) * (0.25 + u)
        rag = 1.7 * np.sin(X * 0.61 + 55 * t) + 1.5 * np.sin(X * 0.27 - 38 * t) + 1.1 * np.sin(X * 1.31 + 81 * t)
        body = (4.6 + 6.0 * np.clip(u, 0, 1) ** 0.8) * (1 - gone) ** 0.7
        dy = np.abs(f.y - mid)
        for u0, sg, off, L, ph, wd in wisp:                                                 # shreds of it streaming along its sides
            uu = (u0 + 1.7 * t) % 1.15
            if uu > run or gone > 0.9: continue
            x = ex - LEN * uu
            pts = [(x + L * i / 8, cy + sg * (off * (1 - i / 11.0) * (0.55 + 0.45 * uu) + 2.4 * math.sin(ph + i * 0.8 + 20 * t))) for i in range(9)]
            for m, col in ((2.0, INK), (0.2, D), (-1.6, RIM)):
                for i in range(8):
                    a, b = wd * math.sin(math.pi * (i + 0.4) / 8.8) * (1 - gone) + m, wd * math.sin(math.pi * (i + 1.4) / 9.4) * (1 - gone) + m
                    if max(a, b) > 0.5: f.line(*pts[i], *pts[i + 1], max(0.3, a), max(0.3, b), col)
        if gone < 0.97:
            keep = noise > gone * 1.2 - 0.1
            for add, col in ((3.0, INK), (1.4, RIM), (0.2, B)): f.put(on & keep & (dy < body + add + rag * 0.8), col)
            fl = np.sin(X * 0.33 + (f.y - mid) * 0.7 + 52 * t) + np.sin(X * 0.17 - (f.y - mid) * 0.9 + 37 * t)     # smoke running through the black
            f.put(on & keep & (dy < body - 1.6) & (fl > 0.75), D); f.put(on & keep & (dy < body - 2.6) & (fl > 1.4), DIM)
        for u0, off, fl2 in face:                                                           # faces swept along in it
            uu = (u0 + 2.1 * t) % 1.0
            if 0.08 < uu < run - 0.06 and gone < 0.55: ghoul(f, ex - LEN * uu, cy + off * uu * 1.2, False, fl2)
        if gone < 0.5:                                                                      # one thread of lightning
            q = np.random.default_rng(300 + k // 2); x, y = ex, cy
            while x > ex - LEN * run:
                nx, ny = x - q.uniform(5, 11), cy + q.uniform(-6, 6) * (0.4 + 0.6 * (ex - x) / LEN); f.line(x, y, nx, ny, 1.6, 1.4, K if (k // 2) % 3 else P); x, y = nx, ny
        if run >= 1:                                                                        # it breaks on him and claws round his sides
            e = ease((t - 0.045) / 0.12) * (1 - 0.5 * gone)
            for m, col in ((2.4, INK), (0.4, B), (-1.4, RIM)):
                for a, L, bend, wd in sp:
                    x, y = hx + 4, cy
                    for i in range(6):
                        aa = a + bend * i / 5; l = L * e / 6; nx, ny = x + l * math.cos(aa), y + l * math.sin(aa) * 1.1
                        ww = wd * (1 - i / 6.2) * (1 - gone) + m
                        if ww > 0.5: f.line(x, y, nx, ny, ww, max(0.4, ww - wd / 6.2), col)
                        x, y = nx, ny
            z = (1 - gone) * (1 + 0.15 * math.sin(90 * t))
            th = np.arctan2(f.y - cy, f.x - hx - 2)
            d = np.hypot(f.x - hx - 2, (f.y - cy) / 1.3) - 7.5 * z * (1 + 0.24 * np.sin(5 * th + 40 * t) + 0.16 * np.sin(9 * th - 61 * t))
            if gone < 0.9:
                for m, col in ((2.0, INK), (0.2, RIM), (-1.3, B)): f.put(d < m, col)
        fr.append(f)
    save(OUT, "soul_beam", fr, FPS, (ex, cy))


def wraith(f, x, y, s, t, dirx=1, fade=0.0, dim=False, seed=0):
    """A dead soul: a screaming skull in a torn black shroud streaming behind it."""
    tails = ((-0.75, 33, 6.4, 0.0), (-0.2, 44, 7.6, 1.6), (0.4, 38, 7.0, 3.1), (0.85, 27, 5.0, 4.4), (0.1, 24, 5.0, 5.5))
    for m, col in ((2.4, INK), (0.6, RIM), (-1.1, B), (-3.4, D)):
        for off, L, wd, ph in tails:
            n = 12
            pts = [(x - dirx * s * L * (1 - fade) * i / n, y + s * (off * 7 + (6.0 * i / n) * math.sin(ph + seed + 16 * t - i * 0.6))) for i in range(n + 1)]
            for i in range(n):
                tear = 0.5 if (i + int(ph * 3)) % 4 == 3 else 1.0                             # the cloth is in rags
                w0, w1 = s * wd * (1 - i / n) ** 0.7 * tear + m, s * wd * (1 - (i + 1) / n) ** 0.7 + m
                if w0 > 0.4: f.line(*pts[i], *pts[i + 1], w0, max(0.3, w1), col)
    ghoul(f, x + dirx * 3 * s, y, dirx < 0, dim)


def rend():
    r = np.random.default_rng(229)
    w, h, cx, gy = 190, 124, 116.0, 106.0
    END, CH = 0.85, 57.0
    sm = [(r.uniform(-14, 40), r.uniform(-26, 26), r.uniform(4, 9), r.uniform(0, 0.2)) for _ in range(34)]
    fr = [(r.uniform(-0.9, 0.9), r.uniform(60, 190), r.uniform(1.6, 3.4), r.uniform(0, 0.05)) for _ in range(16)]
    noise = r.uniform(0, 1, (h, w))
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(w, h), Frame(w, h)
        y0 = gy - CH; e = ease(t / 0.5); out = clamp((t - 0.44) / 0.38)
        cl = [(cx - 12 - dx - 46 * ease((t - t0) / 0.6), y0 + dy * (1 + 0.5 * t) - 14 * t, R * clamp((t - t0) * 8), (t - t0) / 0.72 if t > t0 else -1) for dx, dy, R, t0 in sm]
        smoke(b, cl[::2] + cl[1::4], noise); smoke(f, cl[3::4], noise)
        if out < 1 and (out < 0.6 or k % 2):
            for i, (dx, dy, s) in enumerate(((-54, -19, 0.8), (-36, 20, 0.7), (-70, 1, 1.05))): wraith(b, cx - 8 + dx * e, y0 + dy * e, s, t, -1, out, i < 2, i)
        for a, v, z, t0 in fr:
            u = t - t0
            if 0 < u < 0.3: d = v * u; x, y = cx - d * math.cos(a), y0 + d * math.sin(a); q = z * (1 - u / 0.3); f.line(x + 7 * math.cos(a), y - 7 * math.sin(a), x, y, 1.4, q + 2, INK); f.line(x + 6 * math.cos(a), y - 6 * math.sin(a), x, y, 0.5, q, V)
        bk.append(b); ft.append(f)
    save(OUT, "soul_rend_back", bk, FPS, (cx, gy)); save(OUT, "soul_rend_front", ft, FPS, (cx, gy))


def link(f, x, y, a, edge, s=1.0):
    """Black iron, worn on its upper edge, a violet ember in the joint."""
    c, q = math.cos(a), math.sin(a)
    if edge:
        for m, col in ((2.6, INK), (0.4, IRON[1]), (-1.4, IRON[2])): f.line(x - 3.6 * s * c, y - 3.6 * s * q - (0.6 if m < 0 else 0), x + 3.6 * s * c, y + 3.6 * s * q - (0.6 if m < 0 else 0), 2.2 * s + m, 2.2 * s + m, col)
        return
    X, Y = (f.x - x) * c + (f.y - y) * q, -(f.x - x) * q + (f.y - y) * c
    e = np.hypot(X / 6.2, Y / 4.2) / s
    ring = np.abs(e - 0.78) < 0.25
    f.put(np.abs(e - 0.78) < 0.46, INK); f.put(ring, IRON[0]); f.put(ring & (Y < 0.4), IRON[1]); f.put(ring & (Y < -2) & (np.abs(X) < 3), IRON[2]); f.put(ring & (np.abs(Y) < 0.8) & (X > 0), V)


def burst():
    r = np.random.default_rng(233)
    w, h, cx, gy = 230, 164, 115.0, 134.0
    END, CH = 1.1, 57.0
    ln = [(r.uniform(0, 6.28), r.uniform(70, 230), r.uniform(0, 6.28), r.uniform(-14, 14), i % 2 == 0, i % 3 > 0) for i in range(24)]
    sp = [(a + r.uniform(-0.15, 0.15), r.uniform(36, 72), r.uniform(-0.9, 0.9), r.uniform(7, 11), i % 5 < 3) for i, a in enumerate(np.linspace(0, 6.283, 17)[:-1])]
    fl = [(a + r.uniform(-0.1, 0.1), r.uniform(16, 32), r.uniform(8, 13), r.uniform(-0.5, 0.5), r.uniform(0, 6)) for a in np.linspace(0, 6.283, 23)[:-1]]
    sm = [(r.uniform(0, 6.28), r.uniform(20, 70), r.uniform(6, 13), r.uniform(0, 0.12)) for _ in range(44)]
    fa = [(-2.5, 50, 0.0), (-0.75, 54, 0.05), (-1.6, 58, 0.02)]
    noise = r.uniform(0, 1, (h, w))
    keep, g.FIRE = g.FIRE, DARKFIRE
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(w, h), Frame(w, h)
        y0 = gy - CH
        cl = [(cx + d * ease((t - t0) / 0.5) * math.cos(a), y0 + 0.75 * d * ease((t - t0) / 0.5) * math.sin(a) - 26 * t, R * clamp((t - t0) * 9), (t - t0) / 0.85 if t > t0 else -1) for a, d, R, t0 in sm]
        smoke(b, cl[:30], noise)
        for a, d, t0 in fa:                                                                 # faces thrown up in the smoke behind him
            u = t - t0
            if 0.04 < u < 0.62 and (u < 0.45 or k % 2): e = ease(u / 0.4); ghoul(b, cx + d * e * math.cos(a), y0 + d * 0.95 * e * math.sin(a) - 8 * u, a < -1.57, u > 0.3)
        z = ease(t / 0.06) * (1 - ease((t - 0.14) / 0.34))
        if z > 0.03:                                                                        # black thorns, bent like claws, out of his chest
            for m, col in ((2.8, INK), (0.8, RIM), (-1.0, B)):
                for a, L, bend, wd, near in sp:
                    F = f if near else b; x, y = cx, y0
                    for i in range(7):
                        aa = a + bend * (i / 6) ** 1.5; l = L * z / 7; nx, ny = x + l * math.cos(aa), y + 0.92 * l * math.sin(aa)
                        w0, w1 = wd * z * (1 - i / 7) + m, wd * z * (1 - (i + 1) / 7) + m
                        if w0 > 0.5: F.line(x, y, nx, ny, w0, max(0.4, w1), col)
                        x, y = nx, ny
            if t < 0.12:
                for m, col in ((2, INK), (0, V), (-3, K)): f.put(np.hypot(f.x - cx, f.y - y0) < 9 * z + m, col)
        d = 16 + 78 * ease(t / 0.65); old = clamp((t - 0.35) / 0.65)
        for a, H, wd, lean, ph in sorted(fl, key=lambda q: math.sin(q[0])):                    # black fire running out over the floor
            hh = H * (1 - old) * min(1, t / 0.08)
            if hh > 2: g.tongue(f if math.sin(a) > 0 else b, cx + d * math.cos(a), gy + 0.24 * d * math.sin(a), hh, wd * (1 - 0.5 * old), lean + 0.5 * math.cos(a), ph, t)
        smoke(f, [(x, y + 30, R * 0.8, u) for x, y, R, u in cl[30:]], noise)
        for a, v, a0, wsp, edge, near in ln:
            q = v * t * (1 - 0.35 * t); x, y = cx + q * math.cos(a), y0 + q * 0.8 * math.sin(a) + 190 * t * t
            if y < gy + (7 if near else 1) and t < 0.75: link(f if near else b, x, y, a0 + wsp * t, edge, 0.85)
        bk.append(b); ft.append(f)
    g.FIRE = keep
    save(OUT, "soul_burst_back", bk, FPS, (cx, gy)); save(OUT, "soul_burst_front", ft, FPS, (cx, gy))


def hand(f, x, y, H, lean, grip, sg, t, ph):
    """A dead arm out of the floor at (x, y): forearm, palm, four fingers that close as grip goes to 1. sg: the side its thumb is on."""
    if H < 3: return
    sway = 1.6 * math.sin(7 * t + ph)
    wx, wy = x + lean * H + sway, y - H
    ex, ey = x + lean * 0.35 * H - sg * 2.5, y - H * 0.5
    fingers = []
    for i in range(4):
        a = -math.pi / 2 + sg * (-0.75 + 0.42 * i) * (1 - 0.45 * grip); L = (7.5, 9.5, 9.0, 7.0)[i]
        k1 = (wx + sg * (-3.2 + 2.2 * i), wy - 4); k2 = (k1[0] + L * 0.55 * math.cos(a), k1[1] + L * 0.55 * math.sin(a))
        a2 = a + sg * 1.7 * grip; fingers.append((k1, k2, (k2[0] + L * 0.7 * math.cos(a2), k2[1] + L * 0.7 * math.sin(a2))))
    for m, col in ((2.4, INK), (0.4, RIM), (-1.0, B)):
        f.line(x, y, ex, ey, 6.5 + m, 4.6 + m, col); f.line(ex, ey, wx, wy, 4.6 + m, 3.8 + m, col); f.line(wx, wy, wx, wy - 5.5, 4.2 + m, 8.6 + m, col)
        for k1, k2, k3 in fingers:
            if 2.4 + m > 0.4: f.line(*k1, *k2, 2.7 + m, 2.3 + m, col)
            if 1.8 + m > 0.4: f.line(*k2, *k3, 2.2 + m, 0.7 + max(0, m), col)
    for _, _, k3 in fingers: f.put(np.hypot(f.x - k3[0], f.y - k3[1]) < 0.8, BONE_V)


def hands():
    """The dead under the eye reach up and hold him while the chain does (1.12 s)."""
    r = np.random.default_rng(239)
    w, h, cx, gy = 120, 98, 60.0, 82.0
    END = 1.12
    arms = [(-27, -3, 40, 0.24, 1), (-11, -6, 49, 0.10, 1), (9, -6, 46, -0.10, -1), (26, -3, 42, -0.24, -1), (-20, 6, 27, 0.20, 1), (21, 6, 29, -0.24, -1)]
    pf = [(r.uniform(-36, 36), r.uniform(-4, 9), r.uniform(3, 6.5), r.uniform(0, 0.75), r.uniform(8, 20)) for _ in range(60)]
    noise = r.uniform(0, 1, (h, w))
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(w, h), Frame(w, h)
        for i, (dx, dy, H, lean, sg) in enumerate(arms):
            t0 = 0.025 * ((i * 3) % 7)
            up = ease((t - t0) / 0.2) * (1 - ease((t - 0.92 - t0 * 0.4) / 0.16)); hand(b if dy < 0 else f, cx + dx, gy + dy, H * up, lean, ease((t - t0 - 0.14) / 0.14), sg, t, i * 1.7)
        for F, near in ((b, False), (f, True)):
            smoke(F, [(cx + dx, gy + dy - v * (t - t0), R * clamp((t - t0) * 9), (t - t0) / 0.42 if t > t0 else -1) for dx, dy, R, t0, v in pf if (dy > 2) == near], noise)
        bk.append(b); ft.append(f)
    save(OUT, "soul_hands_back", bk, FPS, (cx, gy)); save(OUT, "soul_hands_front", ft, FPS, (cx, gy))


def soul_wraith():
    fr = []
    for k in range(24):
        f = Frame(84, 50); wraith(f, 62, 25, 1.0, k / 24 * 2 * math.pi / 16); fr.append(f)
    save(OUT, "soul_wraith", fr, FPS, (64.0, 25.0), loop=True)


def chain_parts():
    """Cells 24 x 18: 0 a link face on, 1 edge on, 2 the hook (pointing right), 3 / 4 the two links in shadow (behind the hero)."""
    out = np.zeros((18, 120, 4), np.uint8)
    for i in range(5):
        f = Frame(24, 18)
        if i in (0, 3): link(f, 12, 9, 0, False)
        elif i in (1, 4): link(f, 12, 9, 0, True)
        else:
            for m, c1, c2 in ((2.4, INK, INK), (0, IRON[1], IRON[1])):
                f.line(2, 9, 15, 9, 3.0 + m, 4.4 + m, c1); f.line(13, 9, 23, 9, 5.0 + m, 0.4 + m * 0.3, c2)
                f.line(15, 9, 6, 2.0, 3.2 + m, 0.5 + m * 0.4, c1); f.line(15, 9, 6, 16, 3.2 + m, 0.5 + m * 0.4, c1)
            f.line(10, 8.2, 20, 8.6, 1.0, 0.7, IRON[2]); f.put(np.hypot(f.x - 13, f.y - 9.5) < 1.5, K)
        a = np.array(f.a).copy()
        if i > 2: a[..., :3] = (a[..., :3] * 0.55).astype(np.uint8)
        out[:, i * 24:i * 24 + 24] = a
    os.makedirs(OUT / "chain_parts", exist_ok=True); Image.fromarray(out).save(OUT / "chain_parts" / "parts.png")
    print("chain_parts")


if __name__ == "__main__":
    for n in sys.argv[2:] or ["seal", "eye_charge", "beam", "rend", "burst", "hands", "soul_wraith", "chain_parts"]: globals()[n]()
