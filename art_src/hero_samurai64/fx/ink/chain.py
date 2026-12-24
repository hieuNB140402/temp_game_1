"""Crimson Chain Slash: every cut drags a burning chain of ink after it; each one closes round the enemy, after the third they pull tight, glow and burst apart.
  python -I chain.py <out root> [preview.png]   chain_ink_front, chain_ink_back (behind him): both from the enemy's feet, start 0.36"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from step import *

S, C, START, SNAP = (136, 200), (100.0, 116.0), 0.36, 1.00
ss = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(float(np.clip((t - a) / (b - a), 0, 1)))
# born, flown out, starts to close, closed; the way of the cut (start, bend, end); the turn round him: height, rx, ry, tilt, where it begins
CH = [(0.370, 0.425, 0.485, 0.575, ((-62, -4), (18, -8), (-10, -80)), (-27, 20.0, 5.0, 0.30, 2.6), 14),
      (0.545, 0.600, 0.655, 0.740, ((-74, -30), (-24, -14), (30, -36)), (-38, 21.0, 5.0, -0.26, 3.4), 14),
      (0.735, 0.790, 0.835, 0.905, ((-66, -66), (12, -86), (4, -4)), (-16, 19.0, 5.0, 0.10, 2.9), 13)]

def link(im, x, y, ang, face, k, heat, thin=1.0):
    """One link seen from the front (a ring) or on edge (a bar): ink, with the fire showing along its upper side and in its hollow."""
    r = int(7 * k) + 2; x0, x1, y0, y1 = max(0, int(x) - r), min(im.shape[1], int(x) + r + 1), max(0, int(y) - r), min(im.shape[0], int(y) + r + 1)
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5; dx, dy = xx - x, yy - y; ca, sa = math.cos(ang), math.sin(ang); u, v = (dx * ca + dy * sa) / k, (-dx * sa + dy * ca) / k; P = im[y0:y1, x0:x1]; h = int(np.clip(round(heat), 0, 5)); up = -dy
    if face:
        a = np.maximum(np.abs(u) - 2.2, 0); d = np.hypot(a, v / thin); fill(P, (d < 3.7) & (d > 1.05), INK); fill(P, (d < 2.95) & (d > 1.75), DARK[max(1, h - 1)]); fill(P, (d < 2.95) & (d > 1.75) & (up > 0.6), DARK[h])
    else:
        a = np.maximum(np.abs(u) - 3.1, 0); d = np.hypot(a, v); fill(P, d < 1.75, INK); fill(P, d < 1.05, DARK[max(1, h - 1)]); fill(P, (d < 1.05) & (up > -0.2), DARK[h])

def curve(c, t, n):
    """The n places of the chain's links at t, which of them are in front, and how closed it is."""
    b, o, w0, w1, P, (hy, rx, ry, tilt, th0), _ = c; q = np.linspace(0, 1, n); (ax, ay), (bx, by), (ex, ey) = P; hang = max(0.0, t - o)
    fx = (1 - q) ** 2 * ax + 2 * q * (1 - q) * bx + q * q * ex; fy = (1 - q) ** 2 * ay + 2 * q * (1 - q) * by + q * q * ey; wave = np.sin(q * 8 - t * 30) * 3.2 * min(1, hang / 0.03) * np.sin(np.pi * q) ; fy = fy + wave + 60 * hang * np.sin(np.pi * q); fx = fx + wave * 0.6
    m = ss(w0, w1, t); pull = ss(0.90, 0.965, t); jerk = math.sin(t * 150 + hy) * 1.1 * pull; R = rx * (1.30 - 0.30 * m) * (1 - 0.20 * pull); th = th0 + q * 2 * math.pi * 1.08; X, Y = R * np.cos(th), ry * (1 - 0.15 * pull) * np.sin(th); wx, wy = X * math.cos(tilt) - Y * math.sin(tilt) + jerk, hy + X * math.sin(tilt) + Y * math.cos(tilt) + 2.0 * (1 - pull) * np.sin(th * 2 + t * 14) * m
    # it closes link after link, from the end that has struck him
    mm = np.clip(m * 1.7 - (1 - q) * 0.7, 0, 1); mm = mm * mm * (3 - 2 * mm); front = (np.sin(th) > -0.05) | (mm < 0.55); return fx * (1 - mm) + wx * mm, fy * (1 - mm) + wy * mm, front, m, pull

def draw(front):
    out = []; r = random.Random(4); E = []; big = noise((500, 400), 7, 61); fine = noise((500, 400), 3, 62)
    shards = []
    for ci, c in enumerate(CH):
        n = c[6]; x, y, fr, _, _ = curve(c, SNAP, n)
        for j in range(n):
            a = math.atan2(y[j] - c[5][0], x[j]) + r.uniform(-0.5, 0.5); sp = r.uniform(70, 230); shards.append((ci, j, x[j], y[j], math.cos(a) * sp * 1.15, math.sin(a) * sp - r.uniform(30, 130), r.uniform(-16, 16), r.uniform(0.24, 0.52), fr[j]))
    e = [(c[1] + r.uniform(-0.03, 0.30), ci, r.random(), r.uniform(-16, 16), r.uniform(-80, -26), r.uniform(0.15, 0.34)) for ci, c in enumerate(CH) for _ in range(26)] + [(SNAP + r.uniform(0, 0.12), -1, r.random(), r.uniform(-130, 130), r.uniform(-190, -10), r.uniform(0.18, 0.42)) for _ in range(70)]
    yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5
    for f in range(74):
        t = START + f * DT; im = canvas(S)
        if t < SNAP:
            for ci, c in enumerate(CH):
                if t < c[0]: continue
                n = c[6]; x, y, fr, m, pull = curve(c, t, n); seen = int(np.ceil(n * min(1, (t - c[0] + DT) / (c[1] - c[0])))); first = 0
                # fire licking up off the links
                H = np.zeros(S[1]); top = np.full(S[1], 1e9)
                for j in range(first, seen):
                    if fr[j] != front: continue
                    for ix in range(int(x[j] + C[0] - 2), int(x[j] + C[0] + 3)):
                        if 0 <= ix < S[1] and y[j] < top[ix]: top[ix] = y[j]
                ok = top < 1e8; base = np.where(ok, top + C[1], 0)[None, :]; up = base - yy; h = (1.5 + 8 * np.clip(big[60 + ci * 40, :S[1]] * 1.8 - 0.4, 0, 1) + 5 * pull)[None, :]; q = np.clip(up, 0, None) / h; sy = np.clip((yy * 0.6).astype(int) + int(t * 150), 0, 499); sx = np.clip(xx.astype(int) + ci * 70, 0, 399); nn = 0.55 * big[sy, sx] + 0.45 * fine[sy, sx]; v = np.where(ok[None, :] & (up > -1), 1.16 - q - (1 - nn) * (0.8 + 1.4 * q), -1)
                for lo, i in ((0, 1), (0.14, 2), (0.38, 3), (0.72, 4)): fill(im, v > lo, DARK[i])
                for par in (1, 0):                         # the bars lie over the rings they run through
                    for j in range(first, seen):
                        if fr[j] != front or j % 2 != (0 if par else 1): continue
                        a, b = max(0, j - 1), min(n - 1, j + 1); ang = math.atan2(y[b] - y[a], x[b] - x[a]); flow = 1.2 * math.sin(j * 1.3 - t * 26); born = max(0, 1 - (t - c[0] - (c[1] - c[0]) * j / n) / 0.08); link(im, C[0] + x[j], C[1] + y[j], ang, j % 2 == 0, 1.0 if front else 0.92, (3 if front else 2) + flow * 0.6 + 2 * born + 2.2 * pull)
        else:
            a = t - SNAP
            if front:
                for hy in (-38, -27, -16):
                    if a < 0.19: z = canvas(S); splash(z, (C[0] + (hy + 27) * 0.3, C[1] + hy), 46 if hy == -27 else 30, 1 - (1 - min(1, (a + DT) / 0.06)) ** 2, 70 - hy, spikes=17 if hy == -27 else 11, ramp=DARK, squash=0.8, hollow=0.2 + max(0, (a - 0.05) / 0.14)); m = z[..., 3] > 0; im[m] = z[m]
                if a < 0.05: z = canvas(S); splash(z, (C[0], C[1] - 27), (24, 34, 18)[min(2, int(a * 60))], 1, 88, spikes=12); fill(im, z[..., 3] > 0, DARK[5])
            for ci, j, x, y, vx, vy, w, life, fr in shards:
                if fr != front or a >= life: continue
                g = 1 - a / life; link(im, C[0] + x + vx * a, C[1] + y + vy * a + 330 * a * a, w * a + j, j % 2 == 0, 0.75 + 0.25 * g, 5 if a < 0.05 else 0.6 + 3.2 * g * g, max(0.35, abs(math.cos(w * a * 1.4))))
        if front:
            P = []
            for t0, ci, q, vx, vy, li in e:
                if ci >= 0:
                    if t0 >= SNAP: continue
                    x, y, _, _, _ = curve(CH[ci], t0, 40); k = int(q * 39); P.append((t0, C[0] + x[k], C[1] + y[k], vx, vy, li))
                else: P.append((t0, C[0] + (q - 0.5) * 30, C[1] - 27 + (q * 7 % 1 - 0.5) * 30, vx, vy, li))
            sparks(im, t, P, DARK)
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    o = sys.argv[1]
    with Pool(2) as pool: a, b = pool.submit(draw, True), pool.submit(draw, False); R = {"front": a.result(), "back": b.result()}
    for k, (fr, c) in R.items(): write(o, "chain_ink_" + k, fr, c)
