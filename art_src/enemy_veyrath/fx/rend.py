"""Death Claw and Tail Spike's marks, 60 fps, one cell = 4 rig px: python -I rend.py <out dir> [names]
  gash_back / gash_front       the claw: four wounds torn open across the hero, blood thrown off behind and before him (0.75 s; pivot = his chest)
  furrow_back / furrow_front   the tail tears along the stones from him to the hero: a groove, slabs flung up on both sides (0.9 s; pivot = the hero's feet)
  impale_back / impale_front   the spike goes through: a thick ring of violet force opens round him, splinters of bone fly out in front (0.7 s; pivot = his chest)
  pit_back / pit_front         the spike in the stones: a crater with its far wall, giant ribs closing round him, soul fire (1.5 s; pivot = his feet)"""
import math
import sys

import numpy as np

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground as g  # noqa: E402
from fxkit import INK, Frame, save  # noqa: E402

OUT, FPS = g.OUT, 60.0
R3, R2, R1, R0 = (74, 10, 36), (152, 18, 58), (232, 58, 92), (255, 214, 214)
B0, B1, B2, B3 = (74, 54, 46), (136, 106, 76), (202, 174, 126), (244, 230, 194)


def clamp(v): return max(0.0, min(1.0, v))


def gash():
    r = np.random.default_rng(71)
    W, H, cx, cy = 150, 140, 75.0, 62.0
    drops = [(r.uniform(60, 215), r.uniform(60, 300), r.uniform(1.6, 3.8), r.uniform(0.3, 0.7), r.uniform(-14, 14), r.uniform(-20, 20)) for _ in range(46)]
    bk, ft = [], []
    for k in range(int(0.75 * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(W, H), Frame(W, H)
        for i in range(4):                                # four curved wounds, opening from the top, closing from the top
            t0 = 0.012 * i
            a, z = clamp((t - t0 - 0.16) / 0.42) ** 1.5, 1 - (1 - clamp((t - t0) / 0.07)) ** 2
            if z - a < 0.03: continue
            P = [(cx + 23 - 11.5 * i - 13 * math.sin(v * 1.9) + 6 * v, cy - 30 + 3.5 * abs(i - 1.5) + 62 * v) for v in np.linspace(a, z, 15)]
            wide = (6.4 - 0.9 * abs(i - 1.3)) * (1 - 0.65 * clamp((t - 0.12) / 0.45))
            for col, m in ((INK, 1.75), (R3, 1.3), (R2, 1.0), (R1, 0.62), (R0 if t < 0.16 else R1, 0.3)):
                for j in range(14):
                    w = lambda u: wide * m * math.sin(math.pi * u) ** 0.7
                    f.line(*P[j], *P[j + 1], w(j / 14) + 0.2, w((j + 1) / 14) + 0.2, col)
        for i, (an, v, z, life, ox, oy) in enumerate(drops):
            if t > life: continue
            q, F = math.radians(an), (b if i % 5 < 2 else f)
            p = lambda s: (cx + ox + v * s * (1 - 0.6 * s) * math.cos(q), cy + oy + v * s * (1 - 0.6 * s) * math.sin(q) * 0.7 + 230 * s * s)
            (x1, y1), (x0, y0) = p(t), p(max(0.0, t - 0.035))
            s = z * (1 - 0.55 * t / life)
            F.line(x1, y1, x0, y0, s + 1.6, 1.4, INK); F.disc(x1, y1, s / 2 + 0.7, INK)
            F.line(x1, y1, x0, y0, s, 0.5, R2 if F is b else R1); F.disc(x1, y1, s / 2, R2 if F is b else R1)
            if F is f and s > 2: F.disc(x1 - 0.5, y1 - 0.6, 0.8, R0)
        bk.append(b); ft.append(f)
    save(OUT, "gash_back", bk, FPS, (cx, cy)); save(OUT, "gash_front", ft, FPS, (cx, cy))


def furrow():
    r = np.random.default_rng(73)
    W, H, cx, cy = 190, 96, 62.0, 80.0
    END, LEN = 0.9, 100.0
    slabs = [(r.uniform(0, 1), r.uniform(-120, -58), r.uniform(80, 230), r.uniform(1.8, 4.6), r.uniform(0, 6), r.uniform(-10, 10)) for _ in range(24)]
    puffs = [(r.uniform(0, 1), r.uniform(3, 7.6), r.uniform(6, 24), r.uniform(-8, 8)) for _ in range(26)]
    noise = r.uniform(0, 1, (H, W)); jag = np.interp(np.arange(W), np.arange(0, W + 7, 7), r.uniform(-1, 1, len(np.arange(0, W + 7, 7))))
    when = lambda v: 0.075 * (1 - v)                       # v 1 = at his feet, 0 = under the hero
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(W, H), Frame(W, H)
        front = 1 - clamp(t / 0.075)
        v = (b.x - cx + 4) / LEN
        on = (v > front) & (v < 1.0)
        shut = clamp((t - 0.45) / 0.4)
        wid = (1.2 + 4.2 * (1 - np.clip(v, 0, 1)) ** 0.6 * np.clip(v * 12, 0, 1)) * (1 - 0.9 * shut)
        y = b.y - cy - 1 - 1.3 * jag[None, :]
        b.put(on & (np.abs(y) < wid + 1.3), INK); b.put(on & (np.abs(y) < wid), g.ABYSS)
        b.put(on & (y < -0.2 * wid) & (y > -wid), g.S0); b.put(on & (np.abs(y + wid + 0.5) < 0.7), g.S2)
        if t < 0.6: b.put(on & (np.abs(y - 0.35 * wid) < 0.42 * wid), g.VIO); b.put(on & (np.abs(y - 0.4 * wid) < 0.24 * wid), g.PINK if t < 0.25 else g.MAG)
        f.put(on & (np.abs(y - wid - 0.6) < 0.8), INK); f.put(on & (np.abs(y - wid + 0.4) < 0.6), g.S1)
        for grow, up, col in ((0.0, 0, g.ASH[0]), (-1.6, 1.2, g.ASH[1]), (-3.6, 2.2, g.ASH[2])):
            for i, (u0, R, rise, dx) in enumerate(puffs):
                u = (t - when(u0) - 0.01) / 0.55
                if 0 < u < 1: g.ball(f if i % 2 else b, cx + LEN * u0 + dx * u, cy + (4 if i % 2 else -3) - rise * u - up, R * (0.4 + 0.6 * min(1, u * 4)), u, noise, grow, col)
        for i, (u0, a, sp, z, a0, w) in enumerate(slabs):
            s = t - when(u0)
            if s <= 0: continue
            q = math.radians(a); x, yy = cx + LEN * u0 + sp * s * math.cos(q) * 0.7, cy + sp * s * math.sin(q) + 420 * s * s
            if yy < cy + 5: g.slab(f if i % 2 else b, x, yy, z, a0 + w * s, i, g.PINK if s < 0.12 else g.MAG if s < 0.3 else g.VIO)
        bk.append(b); ft.append(f)
    save(OUT, "furrow_back", bk, FPS, (cx, cy)); save(OUT, "furrow_front", ft, FPS, (cx, cy))


def ring(f, cx, cy, R, w, tilt, near, cols, t, old=0.0):
    """A thick hoop seen from a low side, tilted; near = the half that passes before him."""
    n = 72
    rag = np.random.default_rng(int(abs(tilt) * 100)).uniform(0, 1, n // 3)
    c, s = math.cos(tilt), math.sin(tilt)
    for col, m in cols:
        for i in range(n):
            a, b = math.pi * 2 * i / n, math.pi * 2 * (i + 1) / n
            if (math.sin((a + b) / 2) > 0) != near or rag[i // 3] < old: continue      # it breaks into arcs as it ages
            q = lambda v: (R * math.cos(v) * (1 + 0.02 * math.sin(v * 5 + t * 20)), 0.34 * R * math.sin(v))
            (x0, y0), (x1, y1) = q(a), q(b)
            ww = lambda v: w * m * (0.5 + 0.5 * abs(math.sin(v)) if near else 0.34 + 0.2 * abs(math.sin(v)))
            f.line(cx + x0 * c - y0 * s, cy + x0 * s + y0 * c, cx + x1 * c - y1 * s, cy + x1 * s + y1 * c, ww(a) + 0.3, ww(b) + 0.3, col)


def shard(f, x, y, a, L, w):
    c, s = math.cos(a), math.sin(a)
    for col, m, l in ((INK, w + 2.2, L + 2), (B1, w, L), (B2, w * 0.6, L * 0.9), (B3, w * 0.25, L * 0.7)):
        f.line(x - c * L * 0.3, y - s * L * 0.3, x + c * l * 0.7, y + s * l * 0.7, m, 0.4, col)
        f.line(x - c * L * 0.3, y - s * L * 0.3, x - c * (L * 0.3 + (l - L) * 0.5 + 1.5), y - s * (L * 0.3 + (l - L) * 0.5 + 1.5), m, m * 0.3, col)


def impale():
    r = np.random.default_rng(79)
    W, H, cx, cy = 170, 150, 85.0, 75.0
    bits = [(r.uniform(-175, -20), r.uniform(120, 330), r.uniform(6, 13), r.uniform(1.8, 3.4), r.uniform(0.3, 0.6), r.uniform(-9, 9)) for _ in range(16)]
    motes = [(r.uniform(0, 360), r.uniform(60, 240), r.uniform(0.25, 0.65)) for _ in range(44)]
    bk, ft = [], []
    for k in range(int(0.7 * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(W, H), Frame(W, H)
        for t0, R1_, til, wd in ((0.0, 62, -0.42, 12.0), (0.07, 44, 0.3, 8.0)):
            u = clamp((t - t0) / 0.5)
            if 0 < u < 1:
                R, w = 10 + R1_ * (1 - (1 - u) ** 2.6), wd * (1 - u) ** 0.45
                ring(b, cx, cy, R, w, til, False, ((INK, 1.5), (g.DEEP, 1.2), (g.VIO, 0.8), (g.MAG, 0.4)), t, (u - 0.35) * 1.6)
                ring(f, cx, cy, R, w, til, True, ((INK, 1.4), (g.VIO, 1.12), (g.MAG, 0.85), (g.PINK, 0.55), (g.WHITE, 0.26)), t, (u - 0.35) * 1.6)
        if t < 0.24:                                      # the way the spike went: a lance of light up through him
            w = 9 * (1 - t / 0.24)
            for F, y0, y1 in ((f, 26, -4), (b, -4, -62)):
                for col, m in ((g.VIO, 1.5), (g.MAG, 1.1), (g.PINK, 0.7), (g.WHITE, 0.35)): F.line(cx - y0 * 0.5 * -1, cy + y0, cx + y1 * 0.5, cy + y1, w * m * (1.0 if F is f else 0.8), w * m * (0.8 if F is f else 0.0), col)
        for i, (a, v, L, w, life, sp) in enumerate(bits):
            if t > life: continue
            q = math.radians(a); e = t * (1 - 0.55 * t)
            shard(f if i % 3 else b, cx + v * e * math.cos(q), cy + v * e * math.sin(q) + 190 * t * t, q + sp * t, L * (1 - 0.4 * t / life), w)
        for i, (a, v, life) in enumerate(motes):
            if t > life: continue
            q = math.radians(a); e = t * (1 - 0.7 * t); F = f if i % 2 else b
            F.put((np.abs(F.x - cx - v * e * math.cos(q)) < 1) & (np.abs(F.y - cy - v * e * math.sin(q) * 0.75) < 1), g.WHITE if t < 0.1 else g.PINK if t < life * 0.6 else g.VIO)
        bk.append(b); ft.append(f)
    save(OUT, "impale_back", bk, FPS, (cx, cy)); save(OUT, "impale_front", ft, FPS, (cx, cy))


def rib(f, x, y, h, w, sg, bow, dark, hot, up):
    """A giant rib out of the pit: it leans away, then bends in over him, thinning to a point. up 0..1 = how much of it is out of the stones."""
    if up < 0.04: return
    n = 16
    P = [(x + sg * (bow * math.sin(v * 2.05) - 0.62 * bow * v ** 3), y - h * (v - 0.1 * v ** 3)) for v in np.linspace(0, 1, n + 1)]
    sink = (1 - up) * h
    W_ = lambda v: w * (1 - 0.86 * v ** 1.5) * (0.86 + 0.14 * math.cos(v * 25))
    c0, c1, c2, c3 = ((44, 34, 42), (74, 56, 56), (112, 88, 74), (150, 122, 92)) if dark else ((62, 46, 46), (112, 86, 68), (176, 146, 106), (232, 214, 172))
    lit = -1 if sg > 0 else 1                             # the edge towards him catches the fire
    for col, m, off in ((INK, 0, 0), (c0, 1.0, 0), (c1, 0.72, -0.1), (c2, 0.4, -0.2), (c3, 0.14, -0.3), (hot, 0.16, 0.42)):
        for k in range(n):
            v0, v1 = k / n, (k + 1) / n
            if col == hot and v1 > 0.62: continue
            (x0, y0), (x1, y1) = P[k], P[k + 1]
            o0, o1 = (off * W_(v0) * (lit if col == hot else 1), off * W_(v1) * (lit if col == hot else 1))
            a, b = (W_(v0) + 2.4, W_(v1) + 2.2) if col == INK else (W_(v0) * m, W_(v1) * m)
            if y0 + sink > y + 1 and y1 + sink > y + 1: continue
            f.line(x0 + o0, y0 + sink, x1 + o1, y1 + sink - 0.4, a, b, col)


def pit():
    r = np.random.default_rng(83)
    W, H, cx, cy = 220, 150, 110.0, 128.0
    END = 1.5
    ang = np.linspace(0, 2 * math.pi, 31)[:-1]
    lip = r.uniform(0.84, 1.14, 30)
    tall = [(-1, 20, 104, 9.5, 30), (1, 22, 98, 9.5, 30), (-1, 40, 88, 9.0, 27), (1, 43, 84, 9.0, 27)]      # side, foot, height, width, bow
    low = [(-1, 56, 66, 8.4, 22), (1, 60, 62, 8.4, 22), (-1, 34, 27, 6.0, 9), (1, 37, 25, 6.0, 9)]
    stones = [(r.uniform(-165, -15), r.uniform(160, 390), r.uniform(2.6, 6.4), r.uniform(0, 6), r.uniform(-11, 11)) for _ in range(18)]
    puffs = [(r.uniform(0, 2 * math.pi), r.uniform(0.85, 1.15), r.uniform(4, 9), r.uniform(0, 0.08), r.uniform(4, 18)) for _ in range(34)]
    fires = [(x, r.uniform(0.6, 1), r.uniform(0, 6), r.uniform(-6, 6)) for x in (-52, -34, -12, 10, 32, 53)]
    motes = [(r.uniform(-64, 64), r.uniform(20, 74), r.uniform(0.05, 1.0), r.uniform(0.3, 0.6)) for _ in range(38)]
    noise = r.uniform(0, 1, (H, W))
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(W, H), Frame(W, H)
        op, shut = 1 - (1 - clamp(t / 0.09)) ** 2, clamp((t - 1.08) / 0.4)
        size = op * (1 - 0.9 * shut)
        u, y = b.x - cx, b.y - cy
        th = np.mod(np.arctan2(y / 0.2, u), 2 * math.pi)
        rad = np.hypot(u, y / 0.2) / (np.interp(th, np.append(ang, 2 * math.pi), np.append(lip, lip[0])) * max(0.01, size))
        b.put(rad < 81, INK); b.put(rad < 78, g.S2); b.put(rad < 74, g.S1)
        cr = (np.abs(np.sin(th * 7.5 + 0.3 * np.sin(rad * 0.2))) < 0.14)
        b.put((rad < 78) & cr, INK)
        b.put(rad < 58, INK)
        y2 = y - 2.4 * size
        r2 = np.hypot(u, y2 / 0.19) / max(0.01, size)
        b.put((rad < 56), g.S0); b.put((rad < 56) & (np.floor(th * 9) % 2 == 0), (58, 54, 72))
        heat = 1 - clamp((t - 0.3) / 0.9)
        for col, m in ((g.DEEP, 50), (g.VIO, 43), (g.MAG, 33 * (0.5 + 0.5 * heat)), (g.PINK, 22 * heat), (g.WHITE, 11 * heat)): b.put((rad < 55) & (r2 < m), col)
        f.put((rad[:, :] > 55) & (rad < 60) & (y > 0), INK); f.put((rad > 60) & (rad < 66) & (y > 3 * size), g.S2)
        env = lambda t0: (1 - (1 - clamp((t - t0) / 0.075)) ** 2) * (1 + 0.1 * math.sin(math.pi * clamp((t - t0 - 0.06) / 0.12))) * (1 - clamp((t - 1.0 - t0) / 0.3) ** 2)
        hot = g.PINK if t < 0.35 else g.MAG if t < 0.8 else g.VIO
        for x, gg, ph, ln in fires:
            h = 48 * gg * clamp((t - 0.04) / 0.1) * (1 - 0.5 * clamp((t - 0.35) / 0.3)) * (1 - clamp((t - 1.0) / 0.3)) * (0.86 + 0.14 * math.sin(t * 25 + ph))
            if h > 3: g.tongue(b, cx + x, cy - 3, h, 8.5 * gg * min(1, h / 16), ln, ph, t)
        for i, (sg, x, h, w, bw) in enumerate(tall): rib(b, cx + sg * x, cy - 1 - 9 * (1 - (x / 80) ** 2), h, w, sg, bw, i > 1, hot, env(0.012 * i))
        for i, (sg, x, h, w, bw) in enumerate(low): rib(f, cx + sg * x, cy + 4 + 8 * (1 - (x / 80) ** 2), h, w, sg, bw, False, hot, env(0.03 + 0.012 * i))
        for grow, up, col in ((0.0, 0, g.ASH[0]), (-1.6, 1.2, g.ASH[1]), (-3.6, 2.2, g.ASH[2])):
            for a, m, R, t0, rise in puffs:
                v = (t - t0) / 0.6
                if not 0 < v < 1: continue
                d = (44 + 52 * (1 - (1 - v) ** 2.4)) * m
                g.ball(f if math.sin(a) > 0 else b, cx + d * math.cos(a), cy + 0.2 * d * math.sin(a) - R * 0.4 - rise * v - up, R * (0.4 + 0.6 * min(1, v * 4)), v, noise, grow, col)
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a); x, yy = cx + v * t * math.cos(q) * 0.7, cy + v * t * math.sin(q) + 560 * t * t
            if yy < cy + 9: g.slab(f if i % 2 else b, x, yy, z, a0 + w * t, i, g.PINK if t < 0.16 else g.MAG if t < 0.34 else g.VIO)
        for i, (x, v, t0, life) in enumerate(motes):
            s = (t - t0) / life
            if 0 < s < 1:
                F = f if i % 3 == 0 else b
                F.put((np.abs(F.x - cx - x) < 1) & (np.abs(F.y - cy + 6 + v * 1.3 * s) < 1), g.PALE if s < 0.3 else g.PINK if s < 0.65 else g.VIO)
        bk.append(b); ft.append(f)
    save(OUT, "pit_back", bk, FPS, (cx, cy)); save(OUT, "pit_front", ft, FPS, (cx, cy))


if __name__ == "__main__":
    for n in sys.argv[2:] or ["gash", "furrow", "impale", "pit"]: globals()[n]()
