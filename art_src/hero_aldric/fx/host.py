"""The host of Battlefield Warcry: the fallen of his legion (stills of the hero himself, men.py; ash.py for the ash). They get up behind him in three ranks out of the
ash on his plate, without being called, lift their swords with him, then charge: rank by rank they break on the enemy and go home as ash. Origin: his place at home.
Usage: python -I host.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ash as ASH  # noqa: E402
from cuts3 import B_WAY, DARK, GOLD, ORANGE, RUST, STEEL, STOP, WHITE, Frame, dust, path, save, streak  # noqa: E402

W, H, OX, GY = 244, 142, 54.0, 130
T0, GO, FOE = 0.04, 0.52, OX + 148.0                                                         # the sheet's start, the charge, where the enemy stands
FAR = dict(rim=(38, 45, 58), deep=(54, 63, 78), dark=(66, 76, 92), mid=(82, 93, 109), lit=(108, 120, 134), cloth=(112, 116, 122), shade=(92, 98, 108), trim=(104, 98, 104), eye=(206, 176, 120))
MID = dict(rim=(27, 30, 42), deep=(44, 48, 64), dark=(58, 63, 80), mid=(80, 86, 104), lit=(122, 130, 146), cloth=(154, 148, 136), shade=(116, 112, 110), trim=(134, 98, 80), eye=(255, 204, 110))
NEAR = dict(rim=(18, 17, 26), deep=(38, 36, 50), dark=(56, 53, 69), mid=(82, 79, 97), lit=(142, 142, 158), cloth=(208, 190, 152), shade=(158, 138, 112), trim=(176, 100, 56), eye=(255, 228, 140))


def knight(f, x, y, c, s, ph, run, up, kind, seed, wave):
    """One man of the order. y: the floor under him; s: size; ph: phase of his run; run, up 0..1: charging, weapon lifted; kind 0 spear, 1 sword, 2 banner."""
    P = []; add = lambda x0, y0, x1, y1, w0, w1, col: P.append((x + x0 * s, y - y0 * s, x + x1 * s, y - y1 * s, w0 * s, w1 * s, c[col])); L = run * 6.0; bob = run * 1.6 * abs(math.sin(ph)) + (1 - run) * 0.7 * math.sin(ph * 0.35 + seed)
    a, b = math.sin(ph) * 8.5 * run - 3.6 * (1 - run), -math.sin(ph) * 8.5 * run + 3.6 * (1 - run); la, lb = max(0, math.cos(ph)) * 6 * run, max(0, -math.cos(ph)) * 6 * run; hy = 18 + bob; hx = L * 0.35
    if kind == 2:                                                                                    # the banner, behind him
        px, py, tx, ty = -5 + L * 0.5, 24 + bob, -6 + L * 1.7, 74 + 4 * up + bob; add(px, py - 12, tx, ty, 1.7, 1.7, "trim")
        for k in range(15):
            z = k / 14; dy = 1.8 * math.sin(wave * 7 - k * 0.62) * (0.25 + z); x0 = tx - 1 - k * 1.35; l = 19 - (5 * abs(z - 0.72) / 0.28 if z > 0.72 else 5); add(x0, ty - 1.5 + dy - k * 0.25, x0, ty - l + dy - k * 0.25, 1.9, 1.9, "cloth" if math.sin(wave * 7 - k * 0.62 + 1.2) > -0.35 else "shade")
            if 4 <= k <= 9: add(x0, ty - 8 + dy - k * 0.25, x0, ty - 10.4 + dy - k * 0.25, 1.9, 1.9, "trim")
        k = 6; dy = 1.8 * math.sin(wave * 7 - k * 0.62) * 0.7; add(tx - 1 - k * 1.35, ty - 4.5 + dy, tx - 1 - k * 1.35, ty - 14.5 + dy, 2.2, 2.2, "trim"); add(tx, ty, tx, ty + 3.5, 3.0, 0.6, "lit")
    add(hx - 2, hy, (hx + b) / 2 + 2.2 * run, 9 + lb * 0.6 + bob * 0.5, 5.4, 4.6, "deep"); add((hx + b) / 2 + 2.2 * run, 9 + lb * 0.6 + bob * 0.5, b, 1.6 + lb, 4.4, 3.6, "deep"); add(b - 0.5, 1.2 + lb, b + 3.4, 1.0 + lb, 2.6, 1.8, "rim")
    add(hx + 2, hy, (hx + a) / 2 + 2.6 * run + 0.6, 9 + la * 0.6 + bob * 0.5, 5.6, 4.8, "dark"); add((hx + a) / 2 + 2.6 * run + 0.6, 9 + la * 0.6 + bob * 0.5, a, 1.6 + la, 4.6, 3.8, "mid"); add(a - 0.5, 1.2 + la, a + 3.8, 1.0 + la, 2.8, 2.0, "dark")
    add(hx, hy, L, 32 + bob, 10.5, 12, "dark"); add(hx + 0.3, hy + 9, hx - L * 0.9 - 0.4 * math.sin(ph) * run, hy - 9, 6.2, 7.4, "cloth"); add(hx + 2.6, hy + 9, hx + 2.6 - L * 0.9, hy - 9, 1.8, 2.4, "shade"); add(hx - 5, hy + 1, hx + 5, hy + 1, 2.0, 2.0, "trim")
    add(L - 3, 31 + bob, L - 4, 25 + bob, 4.6, 5.0, "mid")
    add(L * 1.25, 36 + bob, L * 1.4, 42.6 + bob, 8.2, 7.4, "mid"); add(L * 1.25 - 2.2, 36.5 + bob, L * 1.4 - 2.0, 43 + bob, 2.8, 2.4, "lit"); add(L * 1.4 - 2.8, 40.4 + bob, L * 1.4 + 3.4, 40.4 + bob, 1.5, 1.5, "rim"); add(L * 1.4 + 0.2, 40.4 + bob, L * 1.4 + 3.2, 40.4 + bob, 1.0, 1.0, "eye")
    add(L * 1.4, 44.5 + bob, L * 1.4 - 1.5 - 5 * run, 47.5 + bob, 2.2, 1.2, "trim")                    # crest
    sx, sy = L - 7, 31.5 + bob; ha = math.radians(92 * up + 12 * (1 - up)) if kind == 1 else math.radians(20); hx1, hy1 = sx - 1 + 6.5 * math.cos(ha) * (0.2 if up > 0.5 else 1), sy + (8.5 * math.sin(ha) if kind == 1 else -6 + 8 * up)
    add(sx, sy, hx1, hy1, 4.2, 3.6, "dark")
    if kind == 0: q = math.radians(80 - 78 * run + 6 * math.sin(seed)); cx, cy = math.cos(q), math.sin(q); add(hx1 - 15 * cx, hy1 - 15 * cy, hx1 + 33 * cx, hy1 + 33 * cy, 1.7, 1.7, "trim"); add(hx1 + 32 * cx, hy1 + 32 * cy, hx1 + 41 * cx, hy1 + 41 * cy, 3.8, 0.6, "lit")
    elif kind == 1: q = math.radians(100 - 60 * run * (1 - up * 0.3)); cx, cy = math.cos(q), math.sin(q); add(hx1 + 3 * cx, hy1 + 3 * cy, hx1 + 25 * cx, hy1 + 25 * cy, 3.2, 1.0, "lit"); add(hx1 + 2.6 * cx - 3.4 * cy, hy1 + 2.6 * cy + 3.4 * cx, hx1 + 2.6 * cx + 3.4 * cy, hy1 + 2.6 * cy - 3.4 * cx, 1.6, 1.6, "trim")
    add(sx - 0.5, sy + 1.5, sx + 0.5, sy - 1.5, 6.4, 6.0, "mid"); add(sx - 2, sy + 2.6, sx + 0.5, sy + 2.4, 1.8, 1.4, "lit")
    gx, gy = L + 6.5, 30 + bob + 2 * run; add(gx, gy, gx - 0.4, gy - 8, 11.0, 10.0, "trim"); add(gx - 0.4, gy - 8, gx - 1.2, gy - 16, 10.0, 1.8, "trim"); add(gx, gy - 0.8, gx - 0.4, gy - 8, 7.8, 7.2, "dark"); add(gx - 0.4, gy - 8, gx - 1.0, gy - 13.4, 7.2, 1.2, "dark"); add(gx - 2.4, gy - 1, gx - 2.4, gy - 8, 1.8, 1.6, "mid"); add(gx - 4, gy - 5, gx + 4, gy - 5, 1.7, 1.7, "trim")
    for x0, y0, x1, y1, w0, w1, col in P: f.line(x0, y0, x1, y1, w0 + 2.0, w1 + 2.0, c["rim"])
    for x0, y0, x1, y1, w0, w1, col in P: f.line(x0, y0, x1, y1, w0, w1, col)


MEN = np.load(HERE / "men.npz"); FOG = ((np.array((100, 100, 118.0)), 0.74, 0.5), (np.array((80, 72, 94.0)), 0.60, 0.68), (np.array((58, 48, 68.0)), 0.42, 1.0))      # haze, how deep in it, contrast


def man(f, x, y, rank, still, wave, flag):
    """The hero's still, sunk in the haze of its rank; flag: he carries the banner."""
    im = MEN["im"][still]; fx, fy = MEN["foot"]; h, w = im.shape[:2]; x0, y0 = int(round(x)) - fx, int(round(y)) - fy; c = (FAR, MID, NEAR)[rank]
    if flag:
        px, py, tx, ty = x - 9, y - 22, x - 11, y - 80; f.line(px, py, tx, ty, 3.6, 3.6, c["rim"]); f.line(px, py, tx, ty, 1.7, 1.7, c["trim"]); col = []
        for k in range(17): z = k / 16; q = wave * 7 - k * 0.6; dy = 1.8 * math.sin(q) * (0.25 + z); a = tx - 1 - k * 1.35; l = 21 - (6 * abs(z - 0.72) / 0.28 if z > 0.72 else 6); col.append((k, a, ty + 1.5 - dy + k * 0.25, ty + l - dy + k * 0.25, math.sin(q + 1.2) > -0.35))
        for k, a, b0, b1, _ in col: f.line(a, b0, a, b1, 4.0, 4.0, c["rim"])
        for k, a, b0, b1, lit in col: f.line(a, b0, a, b1, 1.9, 1.9, c["cloth" if lit else "shade"])
        for k, a, b0, b1, _ in col:
            if 4 <= k <= 10: f.line(a, b0 + 6, a, b0 + 8, 1.9, 1.9, c["trim"])
            if k in (7, 8): f.line(a, b0 + 3, a, b0 + 13, 1.6, 1.6, c["trim"])
    a, b, p, q = max(0, x0), min(W, x0 + w), max(0, y0), min(H, y0 + h)
    if a >= b or p >= q: return
    part = im[p - y0:q - y0, a - x0:b - x0]; m = part[..., 3] > 0; fog, deep, con = FOG[rank]; rgb = part[..., :3].astype(float); grey = rgb.mean(-1, keepdims=True); rgb = grey + (rgb - grey) * (1 - deep * 0.55); rgb = fog + (rgb - 74) * con * (1 - deep * 0.55) if rank < 2 else fog * deep + rgb * con * (1 - deep)
    f.a[p:q, a:b][m] = np.concatenate([np.clip(rgb, 0, 255).astype(np.uint8)[m], np.full((m.sum(), 1), 255, np.uint8)], 1)


def host(frames=100):
    """Each of the fallen settles out of the ash before he has lifted his sword (nobody calls them), lifts his own, charges, and breaks on the enemy into ash that goes home."""
    rng = np.random.default_rng(8); men = []; out = []; N3 = rng.random((H // 3 + 2, W)).astype(float)
    for k in range(6): men.append((0, -38 + 24 * k + rng.uniform(-2, 2), GY - 10, FAR, 1.0, 2 if k in (1, 4) else 1, 0.09 + 0.02 * abs(k - 2), 0.10 + 0.012 * k))
    for k in range(5): men.append((1, -50 + 27 * k + rng.uniform(-2, 2), GY - 5, MID, 1.0, 2 if k == 1 else 1, 0.05 + 0.02 * abs(k - 2), 0.05 + 0.014 * k))
    for k in range(3): men.append((2, (-36, 34, 60)[k], GY, NEAR, 1.0, 1, 0.03 + 0.02 * k, 0.01 + 0.02 * (2 - k)))
    men = [m + (rng.uniform(0, 6), n) for n, m in enumerate(men)]
    PUSH = [(0.895, 0), (0.915, 46), (0.96, 78), (1.01, 86), (1.04, 104), (1.10, 114), (1.16, 126), (1.25, 128)]; thr = lambda t: FOE - 27 + float(np.interp(t, *zip(*PUSH))) / 4.963
    turn = {m[9]: k for k, m in enumerate(sorted(men, key=lambda m: -m[1]))}; hits = [(m, 0.935 + 0.265 * turn[m[9]] / (len(men) - 1)) for m in men]; end = {m[9]: b for m, b in hits}                       # he first, then they, one upon another
    where = lambda m, t: OX + m[1] + (thr(end[m[9]]) - OX - m[1]) * (max(0.0, t - GO - m[7]) / (end[m[9]] - GO - m[7])) ** 1.35
    sparks = [(thr(b) + 6 + rng.uniform(-5, 5), m[2] - rng.uniform(16, 40), b + rng.uniform(0, 0.03), rng.uniform(-62, 40), rng.uniform(60, 280), rng.uniform(0.12, 0.26)) for m, b in hits for _ in range(6)]             # their steel on his hide
    feet = [(where(m, b), b - T0, rng.uniform(-40, 0), rng.uniform(0, 7), rng.uniform(1.0, 2.4)) for m, e in hits if m[0] for b in np.arange(GO + 0.08, e, 0.05)]; G = []
    for m, b in hits:
        x, y = OX + m[1], m[2]
        for _ in range(95): z = rng.uniform(0, 52); life = rng.uniform(0.12, 0.24); G.append((OX + rng.uniform(-9, 9), GY - 38 + rng.uniform(-10, 10), x + rng.normal(0, 9), y - z, T0 + m[6] + 0.15 * z / 52 - life + rng.uniform(0, 0.04), life, rng.normal(0, 9), rng.choice((1, 2, 2, 3, 3, 4)), 1 + (rng.random() < 0.3), 0))
        for _ in range(120): x, z = thr(b), rng.uniform(0, 52); life = rng.uniform(0.26, 0.52); G.append((x + rng.normal(2, 9), y - z, thr(1.6) - 34 + rng.uniform(-9, 9), GY - 38 + rng.uniform(-10, 10), b + rng.uniform(-0.03, 0.09), life, rng.normal(14, 22), rng.choice((1, 1, 2, 2, 3, 3, 4)), 1 + (rng.random() < 0.3), 1))
    G = np.array(G, float); floor = ASH.pool((H, W), 12, OX - 52, OX + 90, GY, T0 + 0.02, GO + 0.16, 80)
    for i in range(frames):
        t = T0 + i / 60; f = Frame(W, H); floor(f, t)
        for m, b in hits:
            rank, x0, y, c, s, kd, rise, late, seed, n = m; age = t - T0 - rise
            if age < 0 or t > b + 0.12: continue
            g = Frame(W, H); go = t - GO - late; pose = 4 if age < 0.13 else int(t * 22 + seed) % 4 if go < -0.03 else 4 if go < 0.05 else 5 + int((go - 0.05) * 50 + seed) % 14; x = where(m, t); up = 9 * (1 - min(1.0, age / 0.17)) ** 2
            man(g, x, y + up, rank, pose, t + seed, kd == 2); g.a[int(y) + 1:, :, 3] = 0; on = g.a[..., 3] > 0
            col = ((g.x - x + 300) // 3).astype(int) % W; row = (g.y // 3).astype(int); nz = N3[row, (col + n * 13) % W]; z = np.clip((y - row * 3) / 60.0, 0, 1)
            a = age - 0.15 * (0.7 * z + 0.3 * nz); l = b + 0.12 * (0.55 * nz + 0.45 * np.clip((thr(b) + 14 - g.x) / 40, 0, 1)) - t; on &= (a >= 0) & (l > 0)                     # settles from the foot up; breaks from the front backwards
            k = np.round(np.clip(np.minimum((a - 0.04) / 0.08, l / 0.05), 0, 1) * 3) / 3 * 0.8; rgb = g.a[..., :3].astype(float); rgb = rgb * k[..., None] + ASH.ashen(rgb) * (1 - k[..., None]); f.a[on] = np.concatenate([rgb[on].astype(np.uint8), np.full((on.sum(), 1), 255, np.uint8)], 1)
        for x, y, b, a, v, life in sparks:
            z = t - b
            if 0 <= z < life: q = math.radians(a); p = lambda z: (x + math.cos(q) * v * (z - 0.7 * z * z), y + math.sin(q) * v * z + 120 * z * z); u = z / life; f.line(*p(z), *p(max(0, z - 0.03)), 1.5 * (1 - 0.5 * u), 0.3, WHITE if u < 0.3 else GOLD if u < 0.6 else ORANGE)
        ASH.fly(f, G, t); dust(f, t - T0, feet, GY, 0.4); out.append(f)
    return out, (OX, float(GY))


def warcut():
    """The chop: a slim sickle of hot steel from over his helm to the stones, ash torn off its back. Origin: the enemy's feet."""
    W1, H1, ox, gy = 150, 132, 100.0, 118.0; T, P, d = path("warcut", ox, gy, 35.0 + B_WAY + STOP); out = []; rng = np.random.default_rng(4); lick = [(rng.uniform(0.15, 0.98), rng.uniform(5, 15), rng.uniform(0, 0.07), rng.uniform(-0.5, 0.5)) for _ in range(30)]; total = 1.0
    for i in range(26):
        t = 1.215 + i / 60; f = Frame(W1, H1); head = float(np.interp(t + 0.02, T, d)); u = min(1.0, max(0.0, (t - 1.30) / 0.22)); tail = 0.95 * u ** 0.8
        for z, l, b, k in lick:
            if tail < z < head:
                j = min(len(P) - 2, max(1, int(np.searchsorted(d, z)))); x, y = P[j]; dx, dy = P[j + 1][0] - P[j - 1][0], P[j + 1][1] - P[j - 1][1]; n = math.hypot(dx, dy) or 1; q = l * (0.5 + 0.8 * u) * abs(math.sin(t * 30 + z * 20)); f.line(x, y, x + dy / n * q - dx / n * q * 0.7, y - dx / n * q - dy / n * q * 0.7 - 6 * u, 3.0 * (1 - 0.6 * u), 0.3, tuple(int(v) for v in ASH.RAMP[3 if u < 0.45 else 2]))
        if head - tail > 0.06: streak(f, P, tail, head, 4.6 * (1 - u) ** 0.7 + 0.3, ((RUST if u > 0.5 else ORANGE, 1.0), (GOLD, 0.76), (WHITE if u < 0.55 else GOLD, 0.46)))
        out.append(f)
    return out, (ox, gy)


if __name__ == "__main__":
    for name in ("host", "warcut"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
