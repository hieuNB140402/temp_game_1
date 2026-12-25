"""Bastion Verdict (story round): no sun of his own; the sky darkens and ash falls like snow, as in that night (ash_snow). The ash on his plate raises the legion's
citadel, and its men climb on one another until they are one knight, three times his size (bastion, behind the fighters; bastion_near, a tower before them), who
strikes with him (verdict_fall); then stone and men are ash again and go home.
vrip and vcut are his own cuts. Origin: the enemy's feet at home. The giant is Aldric himself, enlarged by giant.py (giant.npz).
Usage: python -I bastion.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ash as ASH  # noqa: E402
import greatsword as GREAT  # noqa: E402
import ruin as RUIN  # noqa: E402
from castle import Part, banner, crown, masonry, slit  # noqa: E402
from cuts3 import GOLD, ORANGE, RUST, WHITE, Frame, save, streak  # noqa: E402
from sky import CM, ease, grain, paste  # noqa: E402

W, OX, TOP = 268, 204.0, 178
CITY, CUT, BURST = 1.66, 2.55, 2.90
Z = np.load(HERE / "giant.npz"); STEEL = [GREAT.like(a) for a in Z["blade"]]
FARN = ((24, 27, 40), (34, 38, 53), (44, 49, 65), (55, 61, 77), (72, 76, 92)); MIDN = ((16, 16, 26), (32, 33, 46), (48, 50, 66), (68, 71, 88), (104, 104, 118)); NEARN = ((9, 9, 16), (20, 20, 31), (31, 31, 45), (45, 45, 61), (70, 69, 84))
LIT, LIT2 = (150, 132, 158), (84, 72, 94)                                                             # the pale of the falling ash along their tops


def lamp(p, low=LIT2, high=LIT, k=1.0):
    """Ash lies on them: a thin pale rim along the tops, a duller one down the sides."""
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


def ash_snow(frames=67):
    """Ash comes down like snow, as in that night; it lies along the floor, and at the end it is drawn off."""
    H, gy = TOP + 6, TOP; r = np.random.default_rng(3); S = []; out = []
    for _ in range(460): d = r.uniform(0, 1); S.append((r.uniform(-20, W + 20), r.uniform(0, gy), 20 + 48 * d, r.uniform(-9, -2) * (0.5 + d), r.uniform(2, 6), r.uniform(0, 6.3), r.uniform(0.02, 0.62), r.uniform(2.92, 3.30), 2 + int(r.random() < 0.3 + 0.7 * d) + int(2.2 * d * r.random()), 2 if d > 0.72 else 1))
    for i in range(frames):
        t = 0.05 + i / 20; f = Frame(W, H)
        for x, y, v, drift, sw, ph, b, e, tone, w in S:
            if b < t < e:
                Y = (y + v * t) % (gy + 1); X = int(x + drift * t + sw * math.sin(ph + Y * 0.06)); Y = int(Y)
                if 0 <= X < W - 1: f.a[Y:Y + 1 + (w > 1), X:X + w] = (*ASH.RAMP[min(5, tone)].astype(int), 255)
        out.append(f)
    return out, (OX, float(gy))


# ---- the citadel and its giant
FOOT = [(0, OX - 62, 46), (2.455, OX - 62, 46), (CUT, OX - 94, 9), (9, OX - 94, 9)]                     # the giant's feet: when, where, how deep under the floor; he leans over the wall as he strikes


def crowd(h, w):
    """The men he is made of: their stills over his whole canvas, to be worked into his surface."""
    f = np.zeros((h, w, 3)); on = np.zeros((h, w), bool); r = np.random.default_rng(6)
    for j, y in enumerate(range(30, h + 50, 27)):
        for x in range(-10 + (j % 2) * 14, w + 20, 28): a, b = ASH.still((h, w), x + r.uniform(-3, 3), y + r.uniform(-3, 3), int(r.integers(0, 3)), 0.1, 1.0, kind=("lift", "guard")[int(r.integers(0, 2))])(0); f[b] = a[b]; on |= b
    g = f @ (0.3, 0.5, 0.2); e = np.abs(np.diff(g, axis=0, prepend=0)) + np.abs(np.diff(g, axis=1, prepend=0)); return np.where(on, 0.80 + 0.34 * np.clip(g / 110, 0, 1.2) - 0.22 * (e > 46), 0.74)[..., None]


CROWD = crowd(*Z["im"][0].shape[:2])


def figure(t, front):
    """The giant's picture and where it goes: himself, or (front) only his sword."""
    q = t - (CUT - 1.50); q = 1.25 + 0.05 * math.sin((t - 1.9) * 9) if q < 1.33 else min(1.60, q); k = int(np.argmin(np.abs(Z["t"] - q))); im, sw = Z["im"][k].copy(), STEEL[k]; T, X, D = zip(*FOOT); x, d = float(np.interp(t, T, X)), float(np.interp(t, T, D))
    if front:
        im = sw.copy(); m = im[..., 3] > 0; im[m, :3] = (im[m, :3] * 0.82 + ASH.ashen(im[m, :3]) * 0.18).astype(np.uint8)
    else:
        hx, hy = Z["head"][k][:2]; b = 0.75 + 0.25 * math.sin(t * 31); e = Frame(im.shape[1], im.shape[0]); q0 = -5 if k > 12 else 0
        for x0, x1 in ((22, 30), (35, 39)): e.line(hx + x0 + q0, hy + 33.5, hx + x1 + q0, hy + 33.5, 1.9 * b, 1.7 * b, ASH.LAMP); e.line(hx + x0 + 1 + q0, hy + 33.5, hx + x1 - 1 + q0, hy + 33.5, 0.8, 0.8, (236, 226, 240))
        im[..., :3] = np.clip((im[..., :3] * 0.40 + ASH.ashen(im[..., :3]) * 0.60) * CROWD, 0, 255).astype(np.uint8); m = e.a[..., 3] > 0; im[m] = e.a[m]
        if t < 2.468: m = sw[..., 3] > 0; im[m, :3] = (sw[m, :3] * 0.82 + ASH.ashen(sw[m, :3]) * 0.18).astype(np.uint8); im[m, 3] = 255
    return im, x - Z["foot"][0], TOP + d - Z["foot"][1]


SRC, HOME = (OX - 36.0, TOP - 42.0), (OX - 68.0, TOP - 40.0)                                              # his plate as his sword goes up, and after the blow


def walls(SH, S, low):
    """All towers and walls of one distance in one picture."""
    f = Frame(SH[1], SH[0])
    for x, p, _ in S: h, w = p[1].shape; paste(f, p, x - w / 2, low - h + 1, low)
    rgb, on = f.a[..., :3].astype(float), f.a[..., 3] > 0; rgb = rgb * 0.80 + ASH.ashen(rgb) * 0.20; ys = np.nonzero(on)[0]; return (lambda t: (rgb, on)), (0, ys.min(), SH[1], low)


def giant(SH, front, y=lambda t: 0.0):
    def pic(t):
        q, X, Y = figure(t, front); return ASH.stone(SH, q[..., :3], q[..., 3] > 0, X, Y + y(t))(0)
    return pic


def flakes(bodies, src, dst):
    """bodies: (body, when its picture is read, which way: 0 in, 1 home, 2 both)."""
    G = []
    for b, mid, way in bodies: b.mid = mid; G += [g for g in b.grains(src, dst) if way == 2 or g[9] == way]
    return np.array(G, float)


def dust(f, D, t, c, low):
    for x, b, vx, up, r in D:
        z = (t - b) / 0.6
        if 0 <= z < 1: q = r * (1.15 - z); X, Y = x + vx * z * 0.6, low - 1 - up * (1 - (1 - z) ** 2); f.disc(X, Y, q, c[1]); f.disc(X - 0.8, Y - 1, q * 0.62, c[2]) if q > 1.4 else None


JOLT = lambda t: 3 * math.exp(-12 * (t - CUT)) if t > CUT else 0.0
HEAP = [(102, 38, 0.00), (126, 42, 0.03), (150, 40, 0.01), (174, 37, 0.05), (113, 70, 0.10), (138, 74, 0.12), (162, 71, 0.15), (126, 104, 0.21), (150, 106, 0.23), (138, 132, 0.29)]     # the men who climb on one another: x, how high, when


def bastion(frames=106, t0=1.62):
    """Out of the ash the last blow beats loose the legion's citadel settles; its men climb on one another behind the wall until they are one knight three times his size,
    who lifts his sword with him, strikes with him, and is ash again."""
    H, gy = TOP + 4, TOP; SH = (H, W); rng = np.random.default_rng(7); out = []
    pf, bf = walls(SH, FAR, gy - 4); pm, bm = walls(SH, MID, gy - 1); far = ASH.Body(SH, pf, bf, CITY, 0.24, BURST + 0.04, 0.24, 201, 6, 4, 0.0, 1); mid = ASH.Body(SH, pm, bm, CITY + 0.04, 0.24, BURST - 0.06, 0.26, 202, 6, 4, 0.0, 1)
    men = [ASH.Body(SH, ASH.still(SH, x, gy - up, lambda t, n=n: int(t * 11 + n) % 3, 0.26, 1.0, kind="lift"), (x - 24, gy - up - 54, x + 24, gy - up), CITY + 0.16 + d, 0.09, CITY + 0.60 + d * 0.2, 0.08, 210 + n, 3, 3, 0.0, 1) for n, (x, up, d) in enumerate(HEAP)]
    pic = giant(SH, False, JOLT); up = ASH.Body(SH, pic, (60, 14, 204, gy), CITY + 0.34, 0.27, 9.0, 0.1, 230, 5, 4, 0.0, 0); down = ASH.Body(SH, pic, (60, 30, 224, gy), -9.0, 0.1, BURST, 0.24, 231, 5, 4, 0.0, 1)
    G = flakes([(far, 2.4, 2), (mid, 2.4, 2), *((b, 2.0, 0) for b in men), (up, 2.4, 0), (down, 2.88, 1)], SRC, HOME); floor = ASH.pool(SH, 7, 0, W, gy, CITY, BURST + 0.2, 120)
    B = [(rng.uniform(OX - 110, OX + 62), rng.uniform(8, 50), rng.uniform(-150, 150), rng.uniform(60, 260), int(rng.integers(2, 5)), rng.uniform(0, 0.05)) for _ in range(44)]; D = [(rng.uniform(OX - 90, OX + 60), CUT + rng.uniform(0, 0.08), rng.uniform(-110, 110), rng.uniform(4, 30), rng.uniform(2, 5.4)) for _ in range(46)]
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H); far.draw(f, t)
        for b in men: b.draw(f, t)
        if t < CUT: up.draw(f, t)
        else: down.draw(f, t)
        mid.draw(f, t); dust(f, D, t, CM, gy)
        for x, h0, vx, vy, s, b in B:                                                                  # the walls shake, and shed
            z = t - CUT - b
            if z >= 0:
                X, Y = x + vx * z, gy - h0 - vy * z + 420 * z * z
                if Y < gy - s and 0 <= X < W - s and z < 0.62: a, c = int(X), int(Y); f.a[max(0, c):c + s, a:a + s] = (*MIDN[2], 255); f.a[max(0, c):max(0, c + 1), a:a + s] = (*MIDN[4], 255)
        floor(f, t); ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(gy))


def bastion_near(frames=88, t0=1.70):
    H, gy = 72, 68; SH = (H, W); p, b = walls(SH, NEAR, gy); q = ASH.Body(SH, p, b, t0 + 0.02, 0.22, CUT + 0.24, 0.22, 240, 5, 4, 0.0, 1); G = flakes([(q, 2.2, 2)], (OX - 50.0, gy - 42.0), (OX - 68.0, gy - 40.0)); out = []
    for i in range(frames): t = t0 + i / 60; f = Frame(W, H); q.draw(f, t); ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(gy))


HX = OX + 12


def verdict_fall(frames=60, t0=2.47):
    """Over them all: the giant's crescent, his blade through the enemy into the stones, the ash the blow throws off the floor, sparks of steel on stone."""
    H, gy = TOP + 14, TOP; rng = np.random.default_rng(41); out = []; SH = (H, W); A = ASH.RAMP; q = ASH.Body(SH, giant(SH, True, JOLT), (OX - 110, 60, OX + 64, gy), -9.0, 0.1, BURST - 0.02, 0.20, 250, 4, 3, 0.0, 1); G = flakes([(q, 2.88, 1)], SRC, HOME); tone = lambda n: tuple(int(v) for v in A[n]); cx, cy, R = OX - 58, gy - 66.0, 128.0
    T = np.linspace(-128, 33, 90); P = np.array([(cx + 90 * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in T]); ring = [(rng.uniform(0, 360), rng.uniform(220, 680), rng.uniform(0.18, 0.55)) for _ in range(110)]; bits = [(rng.uniform(0, 360), rng.uniform(140, 520), rng.uniform(0.2, 0.55), int(rng.choice((1, 2, 2, 3, 4)))) for _ in range(190)]
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H); q.draw(f, t)
        head = ease((t - 2.485) / 0.065) if t < CUT else 1.0; u = min(1.0, max(0.0, (t - CUT - 0.01) / 0.24)); tail = max(0.0, 0.97 * u ** 0.8)
        if head - tail > 0.04: streak(f, P, tail, head, 12.0 * (1 - u) ** 0.8 + 0.4, ((tone(2 if u > 0.5 else 3), 1.0), (tone(4), 0.78), ((236, 228, 240) if u < 0.6 else tone(5), 0.52)))
        f.a[int(gy) + 1:] = 0; z = t - CUT
        if z >= 0:
            c0 = gy - 5
            if z < 0.24:
                k = z / 0.24; r = 14 + 150 * (1 - (1 - k) ** 2); wd = 5.0 * (1 - k) + 0.4; Q = [(HX + r * (1 + 0.04 * math.sin(j * 5.3)) * math.cos(j * math.pi / 28), c0 + r * 0.22 * math.sin(j * math.pi / 28)) for j in range(57)]
                for (a, b), (c, d) in zip(Q, Q[1:]): f.line(a, b, c, d, wd, wd, tone(5 if k < 0.3 else 4 if k < 0.7 else 3))
            for a, v, life, n in bits:
                if z < life: k = math.radians(a); e = z / life; X, Y = HX + math.cos(k) * (10 + v * (z - 0.9 * z * z)), min(gy, c0 - abs(math.sin(k)) * (4 + v * 0.55 * z) + 70 * z * z); f.put((np.abs(f.x - X) < (1.6 if e < 0.5 else 0.8)) & (np.abs(f.y - Y) < (1.1 if e < 0.5 else 0.8)), tone(n))
            for a, v, life in ring:
                if z < life: k = math.radians(a); g = lambda s: (HX + math.cos(k) * (10 + v * (s - 0.7 * s * s)), min(gy, c0 - abs(math.sin(k)) * (4 + v * 0.8 * s) + 240 * s * s)); e = z / life; f.line(*g(z), *g(max(0, z - 0.036)), 2.0 * (1 - 0.4 * e), 0.3, WHITE if e < 0.2 else GOLD if e < 0.5 else ORANGE if e < 0.8 else RUST)
        ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(gy))


def vrip(): return RUIN._streak("vrip", 1.555, 1.665, 4.6)


def vcut(): return RUIN._streak("vcut", 2.49, 2.575, 4.6)


if __name__ == "__main__":
    for name in ("ash_snow", "bastion", "bastion_near", "verdict_fall", "vrip", "vcut"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 20.0 if name == "ash_snow" else 60.0, piv)
