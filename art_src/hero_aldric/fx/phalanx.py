"""The iron wall of Ironwall Counter (review round 3): great shields fall out of the air and lock together in three rows, one behind him in the haze and two
between him and the enemy; spears run out of the seams at the enemy; then the shields snap back into his own, one after another. Origin: his place at home.
Usage: python -I phalanx.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from castle import GY, H, OX, W  # noqa: E402
from cuts3 import B_WAY, DARK, GOLD, GREY, ORANGE, RUST, STEEL, STOP, WHITE, Frame, dust, path, save, streak  # noqa: E402

FAR = dict(rim=(31, 36, 48), deep=(48, 55, 69), dark=(62, 70, 85), mid=(80, 89, 104), lit=(104, 114, 128), edge=(98, 92, 94), hi=(128, 122, 120))
MID = dict(rim=(20, 19, 27), deep=(37, 34, 47), dark=(50, 46, 61), mid=(66, 61, 77), lit=(92, 87, 103), edge=(122, 72, 46), hi=(168, 108, 70))
NEAR = dict(rim=(18, 16, 24), deep=(43, 37, 52), dark=(59, 51, 69), mid=(80, 71, 90), lit=(124, 114, 132), edge=(168, 98, 58), hi=(232, 166, 110))
SHIELD, STAY = (OX + 53.0, GY - 21.0), 0.66


def great(w, h, c):
    """One great shield: iron, a raised spine, a bronze rim with rivets, a cross-band and boss, the kite's foot that bites into the stones."""
    n, m = h + 2, w + 2; im = np.zeros((n, m, 3), np.uint8); on = np.zeros((n, m), bool); cx = m / 2; foot = h * 0.30
    for y in range(n):
        for x in range(m):
            dx, yy = abs(x + 0.5 - cx), y + 0.5
            half = w / 2 if yy < h - foot else w / 2 * max(0.0, 1 - ((yy - h + foot) / foot) ** 1.7); top = 1.0 + 2.4 * (dx / (w / 2)) ** 2
            if dx > half + 0.9 or yy < top - 1 or yy > h + 1: continue
            on[y, x] = True; e = min(half - dx, yy - top, (h - yy) * 0.8); left = x + 0.5 < cx
            if e < 0: col = c["rim"]
            elif e < 1.9: col = c["hi"] if left and (yy < h * 0.62) or yy < top + 0.9 else c["edge"]
            elif e < 2.9: col = c["rim"]
            elif dx < 0.9: col = c["lit"] if left else c["mid"]
            elif abs(yy - h * 0.40) < 1.6: col = c["hi"] if yy < h * 0.40 - 0.6 else c["edge"]
            else: col = c["mid"] if left and dx > w * 0.2 else c["dark"] if left or dx < w * 0.22 else c["deep"]
            if (dx / (w * 0.21)) ** 2 + ((yy - h * 0.40) / (w * 0.21)) ** 2 < 1: col = c["hi"] if left and yy < h * 0.40 else c["edge"] if left or yy < h * 0.40 else c["rim"]
            im[y, x] = col
    for fy in (0.16, 0.62):
        for sx in (-1, 1): y, x = int(h * fy), int(cx + sx * w * 0.29); im[y, x] = c["hi"]; im[y + 1, x] = c["rim"]
    for k in range(4): y = int(h * (0.22 + 0.14 * k)); x = int(cx - w * 0.3 + (k * 5) % 4); im[y, x:x + 3] = c["lit"] if k % 2 else c["deep"]                                                # old blows
    return im, on


def blit(f, pic, cx, bottom, k=1.0, white=False, clip=GY):
    im, on = pic; h, w = on.shape; hh, ww = max(1, int(round(h * k))), max(1, int(round(w * k))); ys, xs = (np.arange(hh) / k).astype(int).clip(0, h - 1), (np.arange(ww) / k).astype(int).clip(0, w - 1)
    im, on = im[ys][:, xs], on[ys][:, xs]; x0, y0 = int(round(cx - ww / 2)), int(round(bottom - hh)); a, b, c, d = max(0, x0), min(W, x0 + ww), max(0, y0), min(H, y0 + hh, clip + 1)
    if a >= b or c >= d: return
    s = (slice(c - y0, d - y0), slice(a - x0, b - x0)); m = on[s]; tgt = f.a[c:d, a:b]; tgt[m] = np.concatenate([np.full((m.sum(), 3), 255, np.uint8) if white else im[s][m], np.full((m.sum(), 1), 255, np.uint8)], 1)


def spear(f, x, y, ang, l, out):
    """out 0..1: how far it has run out of the seam."""
    q = math.radians(ang); c, s = math.cos(q), math.sin(q); L = l * out; tx, ty = x + c * L, y + s * L
    if L < 4: return
    f.line(x, y, tx - c * 6, ty - s * 6, 3.4, 3.4, (20, 16, 22)); f.line(x, y, tx - c * 6, ty - s * 6, 1.7, 1.7, (122, 82, 56)); f.line(x, y - 0.6, tx - c * 6, ty - 0.6 - s * 6, 0.7, 0.7, (172, 124, 84))
    f.line(tx - c * 9, ty - s * 9, tx + c * 1.4, ty + s * 1.4, 7.4, 0.6, (20, 18, 26)); f.line(tx - c * 8, ty - s * 8, tx, ty, 5.2, 0.5, (150, 158, 170)); f.line(tx - c * 8, ty - s * 8 - 0.6, tx, ty - 0.4, 2.0, 0.4, (236, 240, 244))


def rows(sets, spears, hot, seed, frames=82):
    """sets: (picture, x, foot, when it falls, when it leaves); drawn in this order."""
    rng = np.random.default_rng(seed); out = []; FALL = 0.075; P = []; sp = []
    for pic, x, foot, b, _ in sets:
        w = pic[1].shape[1]; P += [(x + rng.uniform(-w / 2, w / 2), b + FALL, s * rng.uniform(12, 70), rng.uniform(0, 9), rng.uniform(1.2, 3.0)) for s in (-1, 1) for _ in range(4)]
        if hot: sp += [(x + rng.uniform(-3, 3), b + FALL, rng.uniform(-165, -15), rng.uniform(90, 300), rng.uniform(0.14, 0.34)) for _ in range(9)]
    for i in range(frames):
        t = i / 60; f = Frame(W, H)
        for x, y, ang, l, b in spears:
            u = (t - b) / 0.055; back = max(0.0, (t - STAY + 0.05) / 0.06); spear(f, x, y, ang, l, min(1.0, max(0.0, u)) ** 0.5 * (1 + 0.10 * math.sin(math.pi * min(1.0, max(0.0, (u - 1) / 1.5)))) * max(0.0, 1 - back))
        for pic, x, foot, b, go in sets:
            u = (t - b) / FALL; v = (t - go) / 0.13
            if u <= 0 or v >= 1: continue
            if v > 0:
                k = 1 - 0.72 * v; e = v ** 1.6; blit(f, pic, x + (SHIELD[0] - x) * e, foot + (SHIELD[1] + 8 - foot) * e, k, v > 0.55, H)
                f.line(x + (SHIELD[0] - x) * max(0, e - 0.3), foot - 24, x + (SHIELD[0] - x) * e, foot - 24, 0.3, 2.2 * (1 - v) + 0.4, STEEL); continue
            y = foot - 74 * (1 - min(1.0, u)) ** 1.0 + (1.4 * math.sin(min(1.0, max(0.0, (u - 1) / 0.9)) * math.pi) if u > 1 else 0); blit(f, pic, x, y, 1.0, False, H)
            if u < 1:
                for d in (-5, 0, 5): f.line(x + d, y - 74 * 0.5 - 14, x + d, y - pic[1].shape[0], 0.3, 1.6, WHITE if d == 0 else STEEL)
            elif u < 2.6: z = (u - 1) / 1.6; f.line(x - 9 - 6 * z, foot + 0.5, x + 9 + 6 * z, foot + 0.5, 2.4 * (1 - z) + 0.4, 2.4 * (1 - z) + 0.4, WHITE if z < 0.35 else GOLD if z < 0.7 else ORANGE)
        for x, b, a, v, life in sp:
            z = t - b
            if 0 <= z < life: q = math.radians(a); g = lambda z: (x + math.cos(q) * v * z, min(GY, GY + math.sin(q) * v * z + 380 * z * z)); u = z / life; f.line(*g(z), *g(max(0, z - 0.032)), 1.4, 0.3, WHITE if u < 0.25 else GOLD if u < 0.55 else ORANGE if u < 0.8 else RUST)
        for x, y, ang, l, b in spears:                                                               # a gleam on each point as it stops
            u = (t - b - 0.05) / 0.12
            if 0 <= u < 1: q = math.radians(ang); f.cross(x + math.cos(q) * (l - 1), y + math.sin(q) * (l - 1), 6.5 * (1 - u) + 1, WHITE)
        dust(f, t, P, GY, 0.5); out.append(f)
    return out, (OX, float(GY))


def iron_far():
    p = great(20, 66, FAR); return rows([(p, OX + 8 + 17.5 * k, GY - 1, 0.0 + 0.016 * k, STAY + 0.02 * abs(k - 2.6)) for k in range(7)], [], False, 3)


def iron_near():
    a, b = great(17, 56, MID), great(18, 47, NEAR); mid = [(a, OX + 75 + 15 * k, GY - 1, 0.05 + 0.025 * k, STAY + 0.03 + 0.02 * k) for k in range(3)]; near = [(b, OX + 67 + 15 * k, GY + 4, 0.11 + 0.03 * k, STAY + 0.02 * k) for k in range(4)]
    return rows(mid + near, [(OX + 70, GY - 40, -11, 80, 0.27), (OX + 80, GY - 33, -5, 74, 0.255), (OX + 86, GY - 25, -2, 70, 0.285), (OX + 78, GY - 17, 3, 77, 0.265), (OX + 92, GY - 10, 5, 60, 0.295), (OX + 84, GY - 49, -17, 66, 0.30)], True, 7)


def slant():
    """The cut: one slim sickle from over his helm down across the enemy. Origin: the enemy's feet."""
    W1, H1, ox, gy = 140, 122, 96.0, 110.0; T, P, d = path("slant", ox, gy, 35.0 + B_WAY + STOP); out = []
    for i in range(22):
        t = 0.485 + i / 60; f = Frame(W1, H1); head = float(np.interp(t + 0.02, T, d)); u = min(1.0, max(0.0, (t - 0.56) / 0.18)); tail = 0.95 * u ** 0.8
        if head - tail > 0.08: streak(f, P, tail, head, 4.4 * (1 - u) ** 0.7 + 0.3, ((RUST if u > 0.5 else ORANGE, 1.0), (GOLD, 0.76), (WHITE if u < 0.55 else GOLD, 0.48)))
        out.append(f)
    return out, (ox, gy)


def skid():
    """Both boots grind the stones as he slides back, sparks flying after the enemy. Origin: his place at home."""
    import os
    sys.path.insert(0, os.path.join(str(HERE), "../rig/tools")); import aldric_phalanx as K
    rng = np.random.default_rng(29); W1, H1, ox, gy = 150, 50, 12.0, 40.0; out = []; t0, t1 = 0.66, 0.93; ts = np.linspace(t0, t1, 26); rowsx = ((20, 1.0), (-14, -1.0)); jag = rng.uniform(-0.7, 0.7, (2, 26)); col = lambda a: WHITE if a < 0.035 else GOLD if a < 0.10 else ORANGE if a < 0.24 else RUST if a < 0.46 else DARK
    sp = [(rng.integers(0, 2), b, rng.uniform(-70, -8), rng.uniform(70, 260), rng.uniform(0.14, 0.34)) for b in np.linspace(t0, t1, 70)]; P = [(ox + K.body(b) + rng.choice((20, -14)), b - t0, rng.uniform(0, 70), rng.uniform(0, 10), rng.uniform(1.2, 2.8)) for b in np.linspace(t0, t1, 34)]
    for i in range(int((t1 - t0 + 0.6) * 60)):
        t = t0 + i / 60; f = Frame(W1, H1); fade = max(0.0, (t - t1 - 0.25) / 0.32)
        for r, (x, dy) in enumerate(rowsx):
            for k in range(25):
                a = t - ts[k]
                if a >= 0 and k / 25 >= fade: f.line(ox + x + K.body(ts[k]), gy + dy + jag[r, k], ox + x + K.body(ts[k + 1]), gy + dy + jag[r, k + 1], 1.8, 1.8, col(a))
        for r, b, a, v, life in sp:
            s = t - b
            if 0 <= s < life: x, dy = rowsx[r]; q = math.radians(a); x0 = ox + x + K.body(b); g = lambda s: (x0 + math.cos(q) * v * (s - 0.8 * s * s), min(gy + dy, gy + dy + math.sin(q) * v * s + 330 * s * s)); u = s / life; f.line(*g(s), *g(max(0, s - 0.03)), 1.4, 0.3, WHITE if u < 0.2 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        dust(f, t - t0, P, gy, 0.45); out.append(f)
    return out, (ox, gy)


if __name__ == "__main__":
    for name in ("iron_far", "iron_near", "slant", "skid"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
