"""The iron wall of Ironwall Counter: the fallen of his legion (ash.py) get up out of the ash that runs from his plate, one rank behind him in the haze and two
between him and the enemy; each sets a great shield on the stones, their spears run out over the rims, then they are ash again and go home. Origin: his place.
Usage: python -I phalanx.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ash as ASH  # noqa: E402
from castle import GY, H, OX  # noqa: E402
from cuts3 import B_WAY, DARK, GOLD, GREY, ORANGE, RUST, STEEL, STOP, WHITE, Frame, dust, path, save, streak  # noqa: E402

W = 240                                                                                              # room for the points
FAR = dict(rim=(31, 36, 48), deep=(48, 55, 69), dark=(62, 70, 85), mid=(80, 89, 104), lit=(104, 114, 128), edge=(98, 92, 94), hi=(128, 122, 120))
MID = dict(rim=(20, 19, 27), deep=(37, 34, 47), dark=(50, 46, 61), mid=(66, 61, 77), lit=(92, 87, 103), edge=(122, 72, 46), hi=(168, 108, 70))
NEAR = dict(rim=(18, 16, 24), deep=(43, 37, 52), dark=(59, 51, 69), mid=(80, 71, 90), lit=(124, 114, 132), edge=(168, 98, 58), hi=(232, 166, 110))
SH, HOME, CHEST, STAY = (H, W), (OX + 53.0, GY - 21.0), (OX + 36.0, GY - 40.0), 0.63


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


INKED = (17, 15, 22)
SPEAR = dict(edge=(238, 242, 246), lit=(186, 194, 206), rib=(222, 228, 236), mid=(128, 136, 152), deep=(78, 84, 102), band=(196, 134, 82), bandd=(104, 62, 46), wood=(146, 100, 66), woodl=(182, 134, 92), woodd=(92, 60, 46), wrap=(62, 40, 44), wrapl=(98, 66, 62))
GHOST = {k: tuple(int(v) for v in ASH.ashen(c)) for k, c in SPEAR.items()}


def spear(f, x, y, ang, l, out, c=SPEAR):
    """A winged war spear: a leaf blade with its rib and ground edges, an iron socket with two collars and lugs, two rivets, an ash shaft with its grain and a
    leather grip. out 0..1: how far it has run out over the rim."""
    q = math.radians(ang); cs, sn = math.cos(q), math.sin(q); L = l * out
    if L < 4: return
    s = L - ((f.x - x) * cs + (f.y - y) * sn); v = -(f.x - x) * sn + (f.y - y) * cs; av = np.abs(v); on = (s >= -0.4) & (s <= L)      # s: back from the point; v: across, under it positive
    k = np.clip(s / 18.0, 0, 1); blade = np.where(k < 0.72, 0.2 + 2.9 * np.sin(np.clip(k / 0.72, 0, 1) * math.pi / 2) ** 1.25, 1.0 + 2.1 * np.cos(np.clip((k - 0.72) / 0.28, 0, 1) * math.pi / 2) ** 0.9)
    half = np.where(s < 18, blade, np.where(s < 26, 1.75, 1.35)); lug = (s >= 20.4) & (s < 22.8); half = np.where(lug, 3.9 - np.abs(s - 21.4) * 0.9, half); collar = (np.abs(s - 18.6) < 0.9) | (np.abs(s - 25.2) < 0.9); half = np.where(collar, 2.2, half)
    f.put(on & (av <= half + 1.0), INKED); b = on & (av <= half)
    f.put(b & (s > 26), c["wood"]); f.put(b & (s > 26) & (v < -0.45), c["woodl"]); f.put(b & (s > 26) & (v > 0.45), c["woodd"]); f.put(b & (s > 26) & (np.floor(s * 0.55 + v * 0.4) % 7 == 0) & (v > -0.5), c["woodd"])
    g = b & (s > 36) & (s < 47); f.put(g, c["wrap"]); f.put(g & (np.floor(s + v * 1.4) % 4 == 0), c["wrapl"])
    m = b & (s >= 18) & (s <= 26); f.put(m, c["mid"]); f.put(m & (v < -0.5), c["lit"]); f.put(m & (v > 0.6), c["deep"]); f.put(b & collar, c["band"]); f.put(b & collar & (v > 0.4), c["bandd"]); f.put(b & lug & (av > 1.7), c["lit"]); f.put(b & lug & (v > 1.7), c["deep"])
    m = b & (s < 18); f.put(m, c["lit"]); f.put(m & (v > 0), c["deep"]); f.put(m & (v > 0) & (half - av < 1.0), c["mid"]); f.put(m & (v <= 0) & (half - av < 1.0), c["edge"]); f.put(m & (av < 0.55) & (s > 2.5), c["rib"]); f.put(b & (s < 2.2), c["edge"])


def bearer(x, foot, pic, rank, born, plant, go, pike, seed):
    """One of the fallen: he gets up out of the ash with a great shield before him, sets it on the stones at plant, and levels his spear over its rim.
    rank 0..2: how deep in the haze; pike: (angle, length, when it runs out, how high he holds it) or None (held upright)."""
    deep, con = ((0.56, 0.6), (0.34, 0.8), (0.14, 1.0))[rank]; up = lambda t: foot + 13 * (1 - min(1.0, max(0.0, (t - born) / 0.17))) ** 2; man = ASH.still(SH, x, up, lambda t: int(t * 9 + seed) % 4, deep, con, kind="guard"); im, on = pic; h, w = on.shape; im = im * 0.72 + ASH.ashen(im) * 0.28

    def draw(t):
        rgb, o = man(t); f = Frame(W, H); o = o & (f.y < foot + 1); f.a[o] = np.concatenate([np.clip(rgb[o], 0, 255).astype(np.uint8), np.full((o.sum(), 1), 255, np.uint8)], 1); u = min(1.0, max(0.0, (t - plant) / 0.045)); y = up(t)
        if pike is None: spear(f, x - 9, y - 4, -88.5, 84, 1.0, GHOST)
        else: spear(f, x + 2, y - pike[3], pike[0], pike[1], min(1.0, max(0.0, (t - pike[2]) / 0.055)) ** 0.5 * (1 + 0.10 * math.sin(math.pi * min(1.0, max(0.0, ((t - pike[2]) / 0.055 - 1) / 1.5)))))
        x0, y0 = int(round(x + 7 - w / 2)), int(round(y - h - 13 * (1 - u ** 2))); a, b = max(0, y0), min(H, int(foot) + 2, y0 + h); m = on[a - y0:b - y0]; g = f.a[a:b, x0:x0 + w]; q = m[:, :g.shape[1]]; g[q] = np.concatenate([im[a - y0:b - y0][:, :g.shape[1]][q].astype(np.uint8), np.full((q.sum(), 1), 255, np.uint8)], 1)
        return f.a[..., :3].astype(float), f.a[..., 3] > 0
    return ASH.Body(SH, draw, (x - 14, foot - 56, x + 16, foot), born, 0.15, go, 0.17, seed, 4, 3, 0.0, 1)


def ranks(men, plants, hot, seed, frames=88):
    """The bearers from the back to the front, sparks where a shield strikes the stones."""
    r = np.random.default_rng(seed); sp = [(x + 7 + r.uniform(-4, 4), y, b + 0.045, r.uniform(-165, -15), r.uniform(80, 250), r.uniform(0.12, 0.28)) for x, y, b in plants for _ in range(9 if hot else 0)]; P = [(x + 7 + r.uniform(-7, 7), b + 0.045, s * r.uniform(12, 60), r.uniform(0, 7), r.uniform(1.0, 2.6)) for x, y, b in plants for s in (-1, 1) for _ in range(4)]

    def extra(f, t):
        for x, y, b in plants:
            z = (t - b - 0.045) / 0.12
            if hot and 0 <= z < 1: f.line(x - 1 - 5 * z, y + 0.5, x + 15 + 5 * z, y + 0.5, 2.2 * (1 - z) + 0.4, 2.2 * (1 - z) + 0.4, WHITE if z < 0.35 else GOLD if z < 0.7 else ORANGE)
        for x, y, b, a, v, life in sp:
            z = t - b
            if 0 <= z < life: q = math.radians(a); g = lambda z: (x + math.cos(q) * v * z, min(y, y + math.sin(q) * v * z + 380 * z * z)); u = z / life; f.line(*g(z), *g(max(0, z - 0.032)), 1.4, 0.3, WHITE if u < 0.25 else GOLD if u < 0.55 else ORANGE if u < 0.8 else RUST)
        dust(f, t, P, GY, 0.5)
    return ASH.run(SH, men, HOME, CHEST, frames, Frame, ASH.pool(SH, seed, OX - 20, OX + 118, GY, 0.05, STAY + 0.2, 60), extra), (OX, float(GY))


def iron_far():
    p = great(18, 40, FAR); X = [OX - 24 + 21 * k for k in range(6)]; return ranks([bearer(x, GY - 7, p, 0, 0.03 + 0.012 * abs(k - 2), 0.20 + 0.012 * k, STAY + 0.02 * abs(k - 2), None, 20 + k) for k, x in enumerate(X)], [(x, GY - 7, 0.20 + 0.012 * k) for k, x in enumerate(X)], False, 3)


def iron_near():
    a, b = great(17, 40, MID), great(18, 41, NEAR); men, pl = [], []
    for k in range(3): x = OX + 72 + 17 * k; men.append(bearer(x, GY - 2, a, 1, 0.03 + 0.02 * k, 0.20 + 0.02 * k, STAY + 0.03 + 0.02 * k, ((-19, 82, 0.36, 40), (-12, 66, 0.385, 38), (-24, 54, 0.40, 40))[k], 30 + k))
    for k in range(4): x = OX + 60 + 17 * k; men.append(bearer(x, GY + 4, b, 2, 0.05 + 0.025 * k, 0.225 + 0.022 * k, STAY + 0.02 * k, ((-5, 90, 0.355, 30), (3, 75, 0.37, 30), (9, 61, 0.38, 24), (2, 41, 0.395, 14))[k], 40 + k)); pl.append((x, GY + 4, 0.225 + 0.022 * k))
    return ranks(men, pl, True, 7)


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
