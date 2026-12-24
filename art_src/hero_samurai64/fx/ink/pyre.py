"""Heavenfire Pyre: a crack tears its way through the stones to the enemy, four pillars of rolling fire break out round him, ink clouds open over his head and
a great column of fire falls out of them into the fire below.
  python -I pyre.py <out root> [preview.png]   pyre_ink_vein (hero's feet, 0.37), pyre_ink_p1..p4 (0.507, 0.627, 0.747, 0.867), pyre_ink_sky_b / sky_f (enemy's feet, 0.76; the fall lands at 1.08)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from step import *

RAMPS = ((0, 1), (0.12, 2), (0.34, 3), (0.66, 4), (1.0, 5))
def flame(im, v, rim=0.07):
    fill(im, (v > -rim) & (v <= 0), INK)
    for lo, i in RAMPS: fill(im, v > lo, DARK[i])

ct = lambda n, k=1.75: np.clip((n - 0.5) * k + 0.5, 0, 1)

def vein():
    """The crack: it starts at the sword (24 px before him), forks, runs under the enemy; light and low fire come out of it."""
    S, C = (60, 184), (4.0, 46.0); r = random.Random(12); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; pts = [(20.0, 0.0)]; x = 20.0
    while x < 148: x += r.uniform(5, 13); pts.append((x, r.uniform(-3.4, 3.4) * min(1, (x - 14) / 30)))
    segs = [(a, b, 1.0, (a[0] - 20) / 138, (b[0] - 20) / 138) for a, b in zip(pts, pts[1:])]
    for i in range(1, len(pts) - 1):
        p = pts[i]; n = r.choice((1, 1, 2))
        for _ in range(n):
            sg = r.choice((-1, 1)); q = p; k0 = (p[0] - 20) / 138
            for j in range(r.choice((1, 2, 2))): w = (q[0] + r.uniform(4, 9), q[1] + sg * r.uniform(1.0, 3.4)); segs.append((q, w, 0.5 - 0.2 * j, k0 + 0.03 * j, k0 + 0.03 * (j + 1))); q = w
    D = np.full(S, 99.0); K = np.zeros(S); WD = np.zeros(S)
    for (ax, ay), (bx, by), w, k0, k1 in segs:
        dx, dy = bx - ax, (by - ay) * 1.0; u = np.clip(((xx - C[0] - ax) * dx + (yy - C[1] - ay) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot(xx - C[0] - ax - u * dx, yy - C[1] - ay - u * dy); m = d - w * 1.6 < D - WD * 1.6; D = np.where(m, d, D); K = np.where(m, k0 + (k1 - k0) * u, K); WD = np.where(m, w, WD)
    main = np.interp(xx[0] - C[0], [p[0] for p in pts], [p[1] for p in pts]); big, mid, fine = noise((700, 260), 9, 21), noise((700, 260), 5, 22), noise((700, 260), 3, 23); cl = np.clip(noise((4, 260), 9, 24)[1, :S[1]] * 1.9 - 0.45, 0, 1.2); out = []
    e = [(0.02 + k * 0.17 + r.uniform(0, 0.75), C[0] + 20 + k * 138, C[1] + r.uniform(-3, 2), r.uniform(-8, 8), r.uniform(-90, -25), r.uniform(0.2, 0.5)) for k in (r.random() for _ in range(130))]; dr = [(0.015 + k * 0.17, C[0] + 20 + k * 138, C[1] - 1, r.uniform(-20, 90), r.uniform(-150, -50), r.choice((1, 1, 2)), r.uniform(0.2, 0.36)) for k in (r.random() for _ in range(26))]
    for f in range(88):
        t = f * DT; im = canvas(S); head = min(1.06, t / 0.17); a = t - K * 0.17; op = np.clip(a / 0.05, 0, 1); die = np.clip((t - 0.95) / 0.45, 0, 1); w = WD * (2.0 + 0.7 * np.exp(-((K - head) / 0.1) ** 2)) * op * (1 - die); on = (a > 0) & (w > 0.3)
        fill(im, on & (D < w + 1.1), INK); fill(im, on & (D < w * 0.95), DARK[2]); fill(im, on & (D < w * 0.62), DARK[3 if a.mean() > 0.6 else 4]); hot = (a < 0.10) | (np.sin(K * 40 - t * 22) > 0.55); fill(im, on & (D < w * 0.36) & hot & (die < 0.4), DARK[5])
        bx = np.clip((xx[0] - C[0] - 20) / 138, 0, 1); ab = t - bx * 0.17; H = ((0.5 + 11 * cl[None, :]) * np.clip(ab / 0.07, 0, 1) * np.clip((xx[0] - C[0] - 19) / 4, 0, 1) * np.clip((150 - xx[0] + C[0]) / 12, 0, 1) * (1 - die) ** 0.7 + 12 * np.exp(-((bx - head) / 0.045) ** 2) * (head < 1.05)) + 0.01; up = C[1] + main[None, :] - yy
        q = np.clip(up, 0, None) / H; sy = np.clip((yy * 0.6).astype(int) + int(t * 120), 0, 699); sx = xx.astype(int) + 20; n = ct(0.40 * big[sy, sx] + 0.35 * mid[sy, sx] + 0.25 * fine[sy, sx]); v = np.where((ab > 0) & (H > 3.0) & (up > -0.5), 1.12 - q - (1 - n) * (0.8 + 1.4 * q), -1)
        for lo, i in ((0, 1), (0.12, 2), (0.34, 3), (0.70, 4)): fill(im, v > lo, DARK[i])
        drops(im, t, dr, DARK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def pillar(h, w, life, seed):
    """A burst of rolling fire out of the crack: a broad root, a leaning body that breaks up into tongues."""
    S, C = (int(h * 1.32) + 14, int(w * 4.4) + 26), (int(w * 2.2) + 13.0, h * 1.32 + 6.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, up = xx - C[0], C[1] - yy; big, mid, fine = noise((1100, 220), 11, seed), noise((1100, 220), 6, seed + 1), noise((1100, 220), 3, seed + 2); r = random.Random(seed); lean = r.uniform(-0.10, 0.10); out = []
    e = [(r.uniform(0.02, life * 0.8), C[0] + r.uniform(-w, w), C[1] - r.uniform(2, h * 0.8), r.uniform(-16, 16), r.uniform(-150, -50), r.uniform(0.2, 0.45)) for _ in range(int(h * 0.9))]; dr = [(r.uniform(0, 0.03), C[0] + r.uniform(-3, 3), C[1] - 2, r.uniform(-90, 90), r.uniform(-230, -80), r.choice((1, 2, 2)), r.uniform(0.22, 0.4)) for _ in range(12)]
    for f in range(int(life * 60) + 30):
        t = f * DT; im = canvas(S); top = h * (1 - (1 - min(1, (t + DT) / 0.11)) ** 2.4); top *= 1 - 0.18 * np.clip((t - 0.11) / 0.12, 0, 1); die = np.clip((t - life * 0.45) / (life * 0.6), 0, 1); y = np.clip(up / max(top, 1), 0, 1.5); wd = w * (1.25 - 0.75 * np.clip(y, 0, 1) + 0.9 * np.exp(-np.clip(up, 0, None) / 5.0)) * min(1, (t + 0.04) / 0.09) * (1 - 0.3 * die)
        c = lean * up + (big[np.clip((yy * 0.45 + t * 110).astype(int), 0, 1099), 110] - 0.5) * w * 1.5 * np.clip(y, 0, 1); sy = np.clip((yy * 0.62).astype(int) + int(t * 190), 0, 1099); sx = np.clip((X * (1 + 0.25 * y) + 110).astype(int), 0, 219); n = ct(0.42 * big[sy, sx] + 0.36 * mid[sy, sx] + 0.22 * fine[sy, sx]); q = np.abs(X - c) / np.maximum(wd, 1)
        v = np.where((up > -1.5) & (y < 1.3), 1.50 - q * 0.90 - (1 - n) * (0.95 + 1.15 * y) - np.clip(y - 0.55, 0, 1) * 0.9 - die * (1.25 + 0.9 * y), -1); flame(im, v); drops(im, t, dr, DARK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

SS, SC, T0, HIT = (200, 188), (94.0, 180.0), 0.76, 0.305          # from the start of the sheet the fall lands at HIT
def puffs(im, t, P, n1, n2):
    """Rolling ink smoke: lumps that swell, roll and are eaten away; a little red light on the side of the fire."""
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]] + 0.5
    for t0, x, y, vx, vy, R, life, k in P:
        a = t - t0
        if not 0 <= a < life: continue
        g = a / life; e = 1 - (1 - g) ** 2.5; cx, cy = x + vx * e, y + vy * e - 8 * g * g; rr = R * (0.45 + 0.55 * min(1, a / 0.12)) * (1 + 0.25 * g); dx, dy = xx - cx, yy - cy; ro = a * 3.0 * (1 if vx > 0 else -1); u, w = dx * math.cos(ro) + dy * math.sin(ro), -dx * math.sin(ro) + dy * math.cos(ro)
        n = n1[(w + 60 + k * 31).astype(int) % 400, (u + 60 + k * 17).astype(int) % 400] * 0.65 + n2[(w + 60 + k * 13).astype(int) % 400, (u + 60 + k * 29).astype(int) % 400] * 0.35; n = ct(n, 1.9); d = np.hypot(dx, dy * 1.12) / rr; v = 0.92 - d + (n - 0.5) * 1.35 - np.clip(g - 0.22, 0, 1) * 1.75
        fill(im, v > 0, INK); lit = (-np.sign(vx) * dx - dy * 0.4) / rr; fill(im, (v > 0.12) & (n > 0.52), INK2); fill(im, (v > 0.08) & (lit > 0.25) & (n > 0.50) & (g < 0.6), DARK[0]); fill(im, (v > 0.10) & (lit > 0.42) & (n > 0.56) & (g < 0.42), DARK[1])

def sky(front):
    yy, xx = np.mgrid[0:SS[0], 0:SS[1]] + 0.5; X, up = xx - SC[0], SC[1] - yy; big, mid, fine = noise((1500, 260), 15, 71), noise((1500, 260), 7, 72), noise((1500, 260), 3, 73); n1, n2 = noise((400, 400), 6, 74), noise((400, 400), 3, 75); r = random.Random(17); out = []; TOP = 126.0
    clouds = [(0.0 + abs(x) / 420 + r.uniform(0, 0.05), SC[0] + x * 0.45, SC[1] - TOP + r.uniform(-5, 7) - abs(x) * 0.05, x * 0.55, r.uniform(-3, 3), r.uniform(12, 19), r.uniform(0.85, 1.05), i) for i, x in enumerate([-62, -48, -36, -24, -12, 1, 13, 26, 38, 50, 63, -30, 30, 0])]
    smoke = [(HIT + 0.02 + i * 0.012, SC[0] + s * r.uniform(8, 16), SC[1] - r.uniform(2, 9), s * r.uniform(22, 66), -r.uniform(2, 34), r.uniform(6, 11), r.uniform(0.35, 0.65), i + 20) for i, s in enumerate([-1, 1] * 9)]
    e = [(HIT + r.uniform(0, 0.55), SC[0] + r.uniform(-34, 34), SC[1] - r.uniform(0, 110), r.uniform(-26, 26), r.uniform(-120, -30), r.uniform(0.25, 0.55)) for _ in range(150)] + [(r.uniform(0.1, HIT), SC[0] + r.uniform(-30, 30), SC[1] - TOP + r.uniform(0, 8), r.uniform(-10, 10), r.uniform(20, 90), r.uniform(0.2, 0.4)) for _ in range(40)]
    dr = [(HIT + r.uniform(0, 0.03), SC[0] + r.uniform(-8, 8), SC[1] - 3, r.uniform(-230, 230), r.uniform(-330, -70), r.choice((1, 2, 2, 3)), r.uniform(0.28, 0.55)) for _ in range(44)]
    for f in range(76):
        t = f * DT; im = canvas(SS); a = t - HIT; swirl = np.clip(t / 0.2, 0, 1)
        if not front:
            puffs(im, t, clouds, n1, n2); gl = np.clip((t - 0.10) / 0.18, 0, 1) * np.clip(1 - (t - 0.66) / 0.12, 0, 1); q = np.hypot(X / (30 * gl + 1), (up - TOP + 6) / (7.5 * gl + 0.5)); nn = mid[np.clip((yy + 200).astype(int), 0, 1499), np.clip((X + 130 + t * 60).astype(int), 0, 259)]      # the mouth in the clouds glows
            v = 1.25 - q - (1 - nn) * 0.8
            if gl > 0: flame(im, np.where(q < 1.4, v, -1), 0.0)
        tip = TOP * (1 - np.clip((t - 0.235) / (HIT - 0.235), 0, 1) ** 1.5)          # how high the falling head still is
        if t > 0.235:
            tail = np.clip((t - HIT - 0.28) / 0.24, 0, 1); hi = TOP - TOP * 1.05 * tail ** 1.4; y = up / TOP; grow = np.clip((t - 0.235) / 0.12, 0, 1); W = (18 - 3 * np.clip(y, 0, 1) + 15 * np.exp(-np.clip(up, 0, None) / 11.0) * (a > 0)) * (0.55 + 0.45 * grow) * (1 + 0.10 * math.sin(t * 60)) * (1 - 0.45 * tail); W = W * np.clip((up - tip) / 26 + 0.02, 0, 1) ** 0.55 if a < 0 else W
            sway = (big[np.clip((yy * 0.4 + 400 - t * 160).astype(int), 0, 1499), 130] - 0.5) * 9; bend = (mid[np.clip((yy * 0.7 + 700 - t * 330).astype(int), 0, 1499), 60] - 0.5) * 9; sy = np.clip((yy * 0.30).astype(int) + 700 - int(t * 300), 0, 1499); sx = np.clip((X + bend + 130).astype(int), 0, 259); n = ct(0.26 * big[sy, sx] + 0.42 * mid[sy, sx] + 0.32 * fine[sy, sx], 2.1); q = np.abs(X - sway) / np.maximum(W, 0.6)
            v = np.where((up > max(tip, -1.5)) & (W > 0.8), 1.70 - q * 0.80 - (1 - n) * (0.85 + 0.75 * np.clip(q, 0, 1.3)) - np.clip((up - hi) / 22, 0, 2) - np.clip((up - TOP + 4) / 8, 0, 2) - tail * 0.25, -1)
            if front: v = np.where((q > 0.62 + 0.25 * n) | (up < 5 + 8 * n) | ((a > -0.01) & (a < 0.05)), v, -1)       # in front of him only its rags, its foot, and the blinding moment
            flame(im, v)
            if front and -0.01 < a < 0.05: fill(im, (q < (0.62, 0.72, 0.42, 0.2)[min(3, int((a + 0.01) * 60))]) & (up > 0) & (up < TOP - 3 + 5 * n), DARK[5])
        if a > 0:                                                     # it bursts outwards along the ground and climbs back up
            if front: puffs(im, t, smoke, n1, n2)
            rr = 66 * (1 - (1 - min(1, a / 0.16)) ** 2); d = np.clip((a - 0.25) / 0.42, 0, 1); edge = np.abs(X) / max(rr, 1); hh = (10 + 30 * np.clip(big[40, np.clip((X + 130).astype(int), 0, 259)] * 1.7 - 0.35, 0, 1) + 12 * np.exp(-((edge - 0.85) / 0.2) ** 2)) * np.clip(a / 0.06, 0, 1) * (1 - 0.6 * d); q = np.clip(up, 0, None) / hh; sy = np.clip((yy * 0.6).astype(int) + int(t * 170), 0, 1499); sx = np.clip((X + 130 - np.sign(X) * a * 40).astype(int), 0, 259); n = ct(0.36 * big[sy, sx] + 0.38 * mid[sy, sx] + 0.26 * fine[sy, sx])
            v = np.where((edge < 1) & (up > -2), 1.30 - q * 0.9 - (1 - n) * (0.8 + 1.2 * q) - np.clip(edge - 0.75, 0, 1) * 2.2 - d * 1.5 - (0.35 if front else 0), -1); flame(im, v); 
            if front: drops(im, t, dr, DARK)
        if front: sparks(im, t, e, DARK)
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, SC

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    o = sys.argv[1]
    with Pool(7) as p:
        J = {"vein": p.submit(vein), "p1": p.submit(pillar, 56, 8.5, 0.62, 101), "p2": p.submit(pillar, 68, 10, 0.56, 111), "p3": p.submit(pillar, 80, 11, 0.52, 121), "p4": p.submit(pillar, 94, 12.5, 0.48, 131), "sky_b": p.submit(sky, False), "sky_f": p.submit(sky, True)}
        for k, j in J.items(): fr, c = j.result(); write(o, "pyre_ink_" + k, fr, c)
