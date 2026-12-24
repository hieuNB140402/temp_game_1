"""Bastion Verdict (review round 3): the black sun rises (eclipse_dawn, eclipse, eclipse_dusk); at his call the citadel of the order stands up under it, a far
skyline, walls and gate, and between them a giant knight of old iron who lifts his sword with him (bastion, behind the fighters; bastion_near, two towers
before them); the giant's blade comes down with his own (verdict_fall: blade, crescent, rings, sparks); then stone and giant break into embers.
vrip and vcut are his own cuts. Origin: the enemy's feet at home. The giant is Aldric himself, enlarged by giant.py (giant.npz).
Usage: python -I bastion.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ruin as RUIN  # noqa: E402
from castle import Part, banner, crown, masonry, slit  # noqa: E402
from cuts3 import GOLD, ORANGE, RUST, WHITE, Frame, save, streak  # noqa: E402
from sky import CM, ease, grain, paste  # noqa: E402

W, OX, TOP = 268, 204.0, 178
CITY, CUT, BURST = 1.86, 2.55, 2.90
EX, EY, ER = OX - 54, 116.0, 37.0                                                                    # the sun: its middle, how high, its radius
Z = np.load(HERE / "giant.npz")
FARN = ((24, 27, 40), (34, 38, 53), (44, 49, 65), (55, 61, 77), (72, 76, 92)); MIDN = ((16, 16, 26), (32, 33, 46), (48, 50, 66), (68, 71, 88), (104, 104, 118)); NEARN = ((9, 9, 16), (20, 20, 31), (31, 31, 45), (45, 45, 61), (70, 69, 84))
LIT, LIT2 = (255, 204, 112), (198, 112, 58)


def lamp(p, low=LIT2, high=LIT, k=1.0):
    """The sun is behind: a thin burning rim along the tops, a duller one down the sides."""
    e = np.pad(p.on, 1); top = p.on & ~e[:-2, 1:-1]; side = p.on & (~e[1:-1, :-2] | ~e[1:-1, 2:]); p.im[side] = (np.array(p.im[side]) * (1 - 0.6 * k) + np.array(low) * 0.6 * k).astype(np.uint8); p.im[top] = (np.array(p.im[top]) * (1 - k) + np.array(high) * k).astype(np.uint8); return (p.im, p.on)


def keep(w, h, c, seed, spire=0, slits=(), flag=None, k=1.0):
    """One tower: round, crowned, or under a pointed roof."""
    p = Part(0, w + 6, h, 0, seed); a, b = 3, w + 3
    if spire:
        masonry(p, a, b, spire, c, seed, True); mid = (a + b) / 2
        for y in range(spire + 2):
            hw = (w / 2 + 2.5) * (y / spire) ** 1.15 + 0.4
            for x in range(p.im.shape[1]):
                u = x + 0.5 - mid
                if abs(u) <= hw: p.im[y, x] = c[0 if y > spire else 3 if u < -hw * 0.35 else 2 if u < hw * 0.35 and (y + int(u)) % 4 else 1]; p.on[y, x] = True
    else: masonry(p, a, b, 6, c, seed, True); crown(p, a, b, 0, c)
    for x, y in slits: slit(p, a + x, y, c)
    if flag: banner(p, a + flag[0], flag[1], flag[2], flag[3])
    return lamp(p, k=k)


def curtain(w, h, c, seed, slits=(), gate=None, flags=(), k=1.0):
    p = Part(0, w, h, 0, seed); masonry(p, 0, w, 6, c, seed); crown(p, 2, w - 2, 0, c)
    for x, y in slits: slit(p, x, y, c)
    for f in flags: banner(p, *f)
    if gate:
        cx, r = gate; y0 = h - r - 9
        for y in range(y0 - r - 4, h + 1):
            for x in range(cx - r - 4, cx + r + 5):
                d = math.hypot(x + 0.5 - cx, min(0, y - y0)) if y < y0 else abs(x + 0.5 - cx)
                if d > r + 4: continue
                bar = (x - cx) % 5 == 0 or (y - y0) % 6 == 0; ang = int(math.degrees(math.atan2(y0 - y, x + 0.5 - cx)) // 20) if y < y0 else y // 5
                p.im[y, x] = c[4 if ang % 2 else 3] if r < d <= r + 3 else c[0] if d > r else c[2] if bar else (12, 11, 18); p.on[y, x] = True
    return lamp(p, k=k)


FAR = [(6, keep(12, 74, FARN, 1, 18, ((5, 30),), k=0.55), 0.00), (30, keep(16, 58, FARN, 2, 0, ((7, 18),), k=0.55), 0.03), (56, keep(13, 90, FARN, 3, 24, ((5, 36), (5, 54)), k=0.55), 0.05), (80, keep(20, 66, FARN, 4, 0, ((5, 20), (13, 32)), k=0.55), 0.02), (222, keep(14, 86, FARN, 5, 22, ((6, 34),), k=0.55), 0.04),
       (244, keep(18, 64, FARN, 6, 0, ((8, 20),), k=0.55), 0.06), (264, keep(12, 78, FARN, 7, 20, k=0.55), 0.01), (200, keep(16, 70, FARN, 8, 0, ((7, 24),), k=0.55), 0.07), (OX - 100, curtain(150, 44, FARN, 9, k=0.55), 0.0)]
MID = [(38, curtain(78, 40, MIDN, 11, ((14, 16), (36, 16), (58, 16))), 0.03), (240, curtain(70, 38, MIDN, 12, ((14, 16), (40, 16))), 0.04), (142, curtain(116, 46, MIDN, 13, ((14, 18), (98, 18)), (58, 15), ((30, 14, 9, 22), (77, 14, 9, 22))), 0.08),
       (12, keep(20, 72, MIDN, 14, 22, ((9, 34), (9, 52))), 0.02), (76, keep(24, 66, MIDN, 15, 0, ((6, 22), (16, 40)), (8, 16, 9, 20)), 0.0), (212, keep(26, 72, MIDN, 16, 0, ((5, 22), (18, 44)), (9, 16, 9, 22)), 0.05), (254, keep(20, 82, MIDN, 17, 24, ((9, 36), (9, 56))), 0.06)]
NEAR = [(33, keep(38, 62, NEARN, 21, 0, ((9, 22), (26, 38)), k=0.8), 0.0)]


# ---- the black sun
def sun(t, corona, cover, seed=2):
    """corona: 0..1 how far its fire stands out; cover: 0..1 how much of the disc the dark has taken."""
    N = 176; f = Frame(N, N); c = N / 2; dx, dy = f.x - c, f.y - c; d = np.hypot(dx, dy); a = np.arctan2(dy, dx); w = 2 * math.pi * t / 0.8
    n = 0.5 + 0.5 * np.sin(a * 9 + 1.3 * math.sin(w)) * np.sin(a * 5 - 0.9 * math.cos(w)); m = 0.5 + 0.5 * np.sin(a * 23 + w) * np.sin(a * 14 - w + 2); g = np.maximum(0, np.cos(a * 3 + 0.5)) ** 12 + 0.8 * np.maximum(0, np.cos(a * 2 - 1.0)) ** 16
    if corona > 0:
        h = corona * (5 + 9 * n + 4.5 * m + 15 * g)
        for share, col in ((1.0, (104, 46, 44)), (0.78, (172, 82, 48)), (0.54, (236, 150, 66)), (0.30, (255, 214, 126)), (0.13, WHITE)): f.put((d > ER - 1) & (d < ER + h * share), col)
    f.put(d <= ER, (255, 238, 190)); f.put(d <= ER - 3, WHITE) if cover < 1 else None
    s = (1 - cover) * 2.1 * ER; dd = np.hypot(dx + s * 0.9, dy - s * 0.44); hole = (dd <= ER - 0.6) & (d <= ER + 0.5); f.put(hole, (9, 8, 16)); f.put(hole & (dd > ER - 5) & (np.sin(a * 7) * np.sin(a * 11 + 1) > 0.1), (22, 16, 28))
    return f


PIV = (88.0 + OX - EX, 88.0 + EY)


def eclipse_dawn():
    out = []
    for i in range(30):
        t = i / 60; k = ease(t / 0.42); f = sun(t, ease((t - 0.34) / 0.16), k); r = ER * ease(t / 0.14)
        if t < 0.14: f.a[np.hypot(f.x - 88, f.y - 88) > r] = 0
        z = (t - 0.36) / 0.14                                                                            # the diamond on its ring as the last light goes
        if 0 < z < 1: x, y = 88 + ER * 0.9, 88 - ER * 0.44; q = 20 * math.sin(math.pi * z); [f.line(x - ax * q, y - ay * q, x + ax * q, y + ay * q, 0.4, 0.4, WHITE) for ax, ay in ((1, 0), (0, 1))]; f.disc(x, y, q * 0.26, WHITE)
        out.append(f)
    return out, PIV


def eclipse(): return [sun(i / 30, 1.0, 1.0) for i in range(24)], PIV


def eclipse_dusk():
    out = []
    for i in range(24):
        z = i / 24; f = sun(i / 60, 1 - z * 0.7, 1.0); r = np.random.default_rng(5).random((59, 59)).repeat(3, 0).repeat(3, 1)[:176, :176]; e = 0.6 * r + 0.4 * (f.y / 176); on = f.a[..., 3] > 0; f.a[on & (e < z * 1.1 + 0.1)] = (*GOLD, 255); f.a[e < z * 1.1] = 0; out.append(f)
    return out, PIV


# ---- the citadel and its giant
FOOT = [(0, OX - 62, 46), (2.455, OX - 62, 46), (CUT, OX - 94, 9), (9, OX - 94, 9)]                     # the giant's feet: when, where, how deep under the floor; he leans over the wall as he strikes


def figure(t, front):
    """The giant's picture and where it goes: himself, or (front) only his sword."""
    q = t - (CUT - 1.50); q = 1.25 + 0.05 * math.sin((t - 1.9) * 9) if q < 1.33 else min(1.60, q); k = int(np.argmin(np.abs(Z["t"] - q))); im, sw = Z["im"][k].copy(), Z["blade"][k]; T, X, D = zip(*FOOT); x, d = float(np.interp(t, T, X)), float(np.interp(t, T, D))
    if front:
        im = sw.copy(); hot = 0.75 * math.exp(-12 * abs(t - CUT)); im[..., :3] = (im[..., :3] * (1 - hot) + np.array((255, 206, 112)) * hot).astype(np.uint8)
    else:
        hx, hy = Z["head"][k][:2]; b = 0.75 + 0.25 * math.sin(t * 31); e = Frame(im.shape[1], im.shape[0]); q0 = -5 if k > 12 else 0
        for x0, x1 in ((22, 30), (35, 39)): e.line(hx + x0 + q0, hy + 33.5, hx + x1 + q0, hy + 33.5, 1.9 * b, 1.7 * b, (238, 104, 44)); e.line(hx + x0 + 1 + q0, hy + 33.5, hx + x1 - 1 + q0, hy + 33.5, 0.8, 0.8, (255, 240, 184))
        m = e.a[..., 3] > 0; im[m] = e.a[m]
        if t < 2.468: m = sw[..., 3] > 0; im[m] = sw[m]
    return im, x - Z["foot"][0], TOP + d - Z["foot"][1]


def stand(f, S, t, seed, low, base, end, c, noise):
    for n, (x, p, lag) in enumerate(S):
        h, w = p[1].shape; z = (t - base - lag) / 0.26
        if z <= 0: continue
        y = low - (h - 1) * (1 - (1 - min(1, z)) ** 2.4) - (1.4 * math.exp(-9 * (z - 1)) * math.sin((z - 1) * 16) if z > 1 else 0); g = (t - end(x)) / 0.24
        if g < 1: paste(f, p, x - w / 2, y, low, g if g > 0 else None, noise[n])


def dust(f, D, t, c, low):
    for x, b, vx, up, r in D:
        z = (t - b) / 0.6
        if 0 <= z < 1: q = r * (1.15 - z); X, Y = x + vx * z * 0.6, low - 1 - up * (1 - (1 - z) ** 2); f.disc(X, Y, q, c[1]); f.disc(X - 0.8, Y - 1, q * 0.62, c[2]) if q > 1.4 else None


def bastion(frames=82, t0=1.84):
    H, gy = TOP + 4, TOP; rng = np.random.default_rng(7); nf, nm = [grain(p, rng, 3) for _, p, _ in FAR], [grain(p, rng, 4) for _, p, _ in MID]; out = []; nz = rng.random((112, 140)).repeat(3, 0).repeat(3, 1)
    D = [(rng.uniform(0, W), CITY + rng.uniform(-0.02, 0.22), rng.uniform(-26, 26), rng.uniform(3, 17), rng.uniform(1.6, 4.4)) for _ in range(70)] + [(rng.uniform(OX - 90, OX + 60), CUT + rng.uniform(0, 0.08), rng.uniform(-110, 110), rng.uniform(4, 30), rng.uniform(2, 5.4)) for _ in range(46)]
    B = [(rng.uniform(OX - 110, OX + 62), rng.uniform(8, 60), rng.uniform(-150, 150), rng.uniform(60, 300), int(rng.integers(2, 6)), rng.uniform(0, 0.05)) for _ in range(64)]; E = [(rng.uniform(OX - 130, OX + 10), rng.uniform(20, 130), rng.uniform(-22, 22), rng.uniform(30, 110), rng.uniform(0, 0.22), rng.uniform(0.6, 1.7)) for _ in range(90)]
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H); stand(f, FAR, t, 0, gy - 4, CITY - 0.02, lambda x: BURST + 0.02 + abs(x - OX) * 0.0004, FARN, nf)
        z = (t - CITY - 0.07) / 0.34
        if z > 0:                                                                                      # the giant
            up = 1 - (1 - min(1, z)) ** 2.2; y = 180 * (1 - up) + (2.0 * math.sin(t * 60) * (1 - min(1, z)) if z < 1 else 0) + (3 * math.exp(-12 * (t - CUT)) if t > CUT else 0); g = (t - BURST) / 0.22
            if g < 1: q, X, Y = figure(t, False); paste(f, (q[..., :3], q[..., 3] > 0), X, Y + y, gy, g if g > 0 else None, nz)
        stand(f, MID, t, 0, gy - 1, CITY, lambda x: CUT + 0.05 + abs(x - OX) * 0.0022, MIDN, nm); dust(f, D, t, CM, gy)
        for x, h0, vx, vy, s, b in B:                                                                  # the walls fly
            z = t - CUT - b
            if z >= 0:
                X, Y = x + vx * z, gy - h0 - vy * z + 420 * z * z
                if Y < gy - s and 0 <= X < W - s and z < 0.62: a, c = int(X), int(Y); f.a[max(0, c):c + s, a:a + s] = (*MIDN[2], 255); f.a[max(0, c):max(0, c + 1), a:a + s] = (*(LIT if z < 0.2 else MIDN[4]), 255)
        for x, h0, vx, vy, b, r in E:
            z = (t - BURST - b * 0.5) / 0.42
            if 0 <= z < 1: f.disc(x + vx * z, gy - h0 - vy * z, r * (1 - 0.5 * z), WHITE if z < 0.25 else GOLD if z < 0.6 else ORANGE)
        out.append(f)
    return out, (OX, float(gy))


def bastion_near(frames=78, t0=1.90):
    H, gy = 72, 68; rng = np.random.default_rng(17); n = [grain(p, rng, 4) for _, p, _ in NEAR]; out = []; D = [(x + rng.uniform(-24, 24), t0 + rng.uniform(0, 0.16), rng.uniform(-26, 26), rng.uniform(2, 13), rng.uniform(2, 4.6)) for x in (33,) for _ in range(16)]
    for i in range(frames): t = t0 + i / 60; f = Frame(W, H); stand(f, NEAR, t, 0, gy, t0, lambda x: CUT + 0.20, NEARN, n); dust(f, D, t, CM, gy); out.append(f)
    return out, (OX, float(gy))


HX = OX + 12


def verdict_fall(frames=48, t0=2.47):
    """Over them all: the giant's crescent, his blade through the enemy into the stones, the rings of the blow, iron and fire."""
    H, gy = TOP + 14, TOP; rng = np.random.default_rng(41); out = []; nz = rng.random((112, 140)).repeat(3, 0).repeat(3, 1); cx, cy, R = OX - 58, gy - 66.0, 128.0
    T = np.linspace(-128, 33, 90); P = np.array([(cx + 90 * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in T]); ring = [(rng.uniform(0, 360), rng.uniform(220, 680), rng.uniform(0.18, 0.55)) for _ in range(190)]
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H); y = (3 * math.exp(-12 * (t - CUT)) if t > CUT else 0); g = (t - BURST + 0.05) / 0.2
        if g < 1: q, X, Y = figure(t, True); paste(f, (q[..., :3], q[..., 3] > 0), X, Y + y, gy + 1, g if g > 0 else None, nz)
        head = ease((t - 2.485) / 0.065) if t < CUT else 1.0; u = min(1.0, max(0.0, (t - CUT - 0.01) / 0.24)); tail = max(0.0, 0.97 * u ** 0.8)
        if head - tail > 0.04: streak(f, P, tail, head, 12.0 * (1 - u) ** 0.8 + 0.4, ((RUST if u > 0.5 else ORANGE, 1.0), (GOLD, 0.78), (WHITE if u < 0.6 else GOLD, 0.52)))
        f.a[int(gy) + 1:] = 0; z = t - CUT
        if z >= 0:
            c0 = gy - 5
            for lag, big in ((0.0, 150), (0.05, 112), (0.11, 74)):
                if 0 <= z - lag < 0.24:
                    q = (z - lag) / 0.24; r = 14 + big * (1 - (1 - q) ** 2); wd = 5.0 * (1 - q) + 0.4; Q = [(HX + r * math.cos(j * math.pi / 28), c0 + r * 0.22 * math.sin(j * math.pi / 28)) for j in range(57)]
                    for (a, b), (c, d) in zip(Q, Q[1:]): f.line(a, b, c, d, wd, wd, WHITE if q < 0.3 else GOLD if q < 0.7 else ORANGE)
            for a, v, life in ring:
                if z < life: q = math.radians(a); G = lambda s: (HX + math.cos(q) * (10 + v * (s - 0.7 * s * s)), min(gy, c0 - abs(math.sin(q)) * (4 + v * 0.8 * s) + 240 * s * s)); e = z / life; f.line(*G(z), *G(max(0, z - 0.036)), 2.0 * (1 - 0.4 * e), 0.3, WHITE if e < 0.2 else GOLD if e < 0.5 else ORANGE if e < 0.8 else RUST)
        out.append(f)
    return out, (OX, float(gy))


def vrip(): return RUIN._streak("vrip", 1.555, 1.665, 4.6)


def vcut(): return RUIN._streak("vcut", 2.49, 2.575, 4.6)


if __name__ == "__main__":
    for name in ("eclipse_dawn", "eclipse", "eclipse_dusk", "bastion", "bastion_near", "verdict_fall", "vrip", "vcut"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 30.0 if name == "eclipse" else 60.0, piv, name == "eclipse")
