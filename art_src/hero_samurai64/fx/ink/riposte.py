"""Reverse Scale Riposte: fire catches where his foot digs in and runs after him; the rising cut is one great brush stroke of ink with fire pouring off its
back, a column of fire goes up behind the enemy and burning scales are torn off upwards.
  python -I riposte.py <out root> [preview.png]   riposte_ink_run (his feet at home, start 0.26), riposte_ink_cut and riposte_ink_back (the enemy's feet, start 0.415; back goes behind it)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from step import *

RAMPS = ((0, 1), (0.11, 2), (0.30, 3), (0.57, 4), (0.86, 5))
def flame(im, v):
    for lo, i in RAMPS: fill(im, v > lo, DARK[i])

def run():
    S, C = (56, 132), (24.0, 48.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; r = random.Random(3); out = []; X = xx - C[0]; R = 84.0
    way = [(0.0, 0), (0.0733, 0.054), (0.09, 0.23), (0.107, 0.39), (0.123, 0.62), (0.14, 0.86), (0.157, 0.977), (0.173, 1.0)]     # the skill's "march" from 0.26 s on
    born = np.interp(np.clip(X, 0, R) / 93.0, [w for _, w in way], [t for t, _ in way]); born = np.where(X < 6, 0.0, born)
    big, mid, fine = noise((700, S[1] + 80), 10, 5), noise((700, S[1] + 80), 5, 6), noise((700, S[1] + 80), 3, 7); cl = np.clip(0.55 * noise((4, S[1] + 40), 12, 24)[1, :S[1]] + 0.65 * noise((4, S[1] + 40), 4, 25)[1, :S[1]] - 0.1, 0, 1)
    base = C[1] + 0.8 * np.sin(X / 7.0); up = base - yy; ends = np.clip((X + 12) / 10, 0, 1) * np.clip((R - X) / 22, 0, 1); first = np.exp(-((X + 1) / 9.0) ** 2); e = [(r.uniform(0.0, 0.4), C[0] + r.uniform(-8, R), C[1] - r.uniform(1, 8), r.uniform(-6, 22), r.uniform(-100, -35), r.uniform(0.18, 0.4)) for _ in range(70)]
    spit = [(r.uniform(0.0, 0.05), C[0], C[1] - 2, r.uniform(-150, -40), r.uniform(-120, -30), r.choice((1, 2, 2)), r.uniform(0.18, 0.34)) for _ in range(16)]
    for f in range(38):
        t = f * DT; im = canvas(S); a = t - born; on = (a > 0) & (ends > 0); wind = np.clip(1 - a / 0.22, 0, 1) * 1.3 - 0.1; sx = np.clip((xx - wind * np.clip(up, 0, 50) + 40).astype(int), 0, S[1] + 79); sy = np.clip((yy * 0.55).astype(int) + int(t * 105), 0, 699)
        n = 0.5 * big[sy, sx] + 0.32 * mid[sy, sx] + 0.18 * fine[sy, sx]; H = (9 + 24 * cl + 16 * first) * np.clip(a / 0.05, 0, 1) ** 0.7 * np.clip(1 - (a - 0.06) / (0.26 + 0.24 * cl), 0, 1) ** 0.7 * ends + 0.01
        q = np.clip(up, 0, None) / H; v = np.where(on & (up > -3) & (H > 2), 1.24 - q - (1 - n) * (0.8 + 1.5 * q) - np.clip(-up, 0, 9) * 0.25, -1)
        sc = on & (np.abs(yy - base - 1) < 1.4 * ends) & (a < 0.42); fill(im, sc, INK); fill(im, sc & (fine[20, np.arange(S[1])][None, :] > 0.45 + a), DARK[2]); flame(im, v); drops(im, t, spit, DARK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

CS, CC = (172, 148), (66.0, 160.0); P0, P1, P2 = (-30.0, -2.0), (50.0, -14.0), (38.0, -116.0)
def arc():
    """Per pixel: the nearest place on the stroke (0 where the blade starts .. 1 its tip) and the signed distance (+ on the outer, leading side)."""
    yy, xx = np.mgrid[0:CS[0], 0:CS[1]] + 0.5; k = np.linspace(0, 1, 260); bx = CC[0] + (1 - k) ** 2 * P0[0] + 2 * k * (1 - k) * P1[0] + k ** 2 * P2[0]; by = CC[1] + (1 - k) ** 2 * P0[1] + 2 * k * (1 - k) * P1[1] + k ** 2 * P2[1]
    d2 = (xx[..., None] - bx) ** 2 + (yy[..., None] - by) ** 2; i = d2.argmin(-1); tx, ty = np.gradient(bx), np.gradient(by); L = np.hypot(tx, ty); s = (xx - bx[i]) * -ty[i] / L[i] + (yy - by[i]) * tx[i] / L[i]; ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(bx), np.diff(by)))])
    return yy, xx, k[i], s, ln[i], np.sqrt(d2.min(-1))

def scales(im, t, L):
    """Burning scales: small plates that spin as they fly (seen from the front, edge on, from behind)."""
    for t0, x, y, vx, vy, life, ph, k in L:
        a = t - t0
        if not 0 <= a < life: continue
        cx, cy = x + vx * a, y + vy * a + 190 * a * a; an = ph + a * (9 if vx > 0 else -9); c = 5 if a < 0.05 else 4 if a < 0.35 * life else 3 if a < 0.7 * life else 2; w, h = max(0.7, 2.6 * abs(math.cos(ph * 2 + a * 13))) * k, 4.6 * k
        yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]] + 0.5; dx, dy = xx - cx, yy - cy; X, Y = (dx * math.cos(an) + dy * math.sin(an)) / w, (-dx * math.sin(an) + dy * math.cos(an)) / h; Y2 = np.where(Y > 0, Y, Y * 1.9)      # a plate torn off: long point one way, short the other, a ridge down it
        g = np.abs(X) + np.abs(Y2); fill(im, g < 1.0 + 0.9 / k / 3, INK); fill(im, g < 0.95, DARK[max(1, c - 2)]); fill(im, (g < 0.95) & (X > 0), DARK[c])

def cut():
    yy, xx, u, s, ln, dist = arc(); out = []; r = random.Random(5); st = noise((60, 400), 3, 8); lo = noise((60, 400), 14, 9); big, mid, fine = noise((900, 400), 11, 41), noise((900, 400), 5, 42), noise((900, 400), 3, 43); F1 = noise(CS, 10, 6) * 0.6 + noise(CS, 4, 8) * 0.4
    al = np.clip(ln.astype(int), 0, 399); W = 8.8 * np.clip(u / 0.42, 0, 1) ** 0.75 * np.clip((1 - u) / 0.50, 0, 1) ** 0.62; outer = W * 0.55 + (lo[10, al] - 0.5) * 2.0; inner = -W * (0.9 + 0.7 * (st[np.clip((s + 30).astype(int), 0, 59), np.clip(al // 3, 0, 399)] - 0.5)); HIT = (CC[0] + 2, CC[1] - 44); tp = np.clip(W / 3.2, 0, 1)
    sc = [(0.02 + r.uniform(0, 0.05), HIT[0] + r.uniform(-10, 14), HIT[1] + r.uniform(-24, 22), r.uniform(-75, 120), r.uniform(-250, -90), r.uniform(0.32, 0.62), r.uniform(0, 6), r.uniform(0.7, 1.35)) for _ in range(20)]
    dr = [(r.uniform(0, 0.04), CC[0] + r.uniform(0, 34), CC[1] - r.uniform(10, 110), r.uniform(-40, 170), r.uniform(-230, -20), r.choice((1, 2, 2, 3)), r.uniform(0.2, 0.42)) for _ in range(30)]; e = [(r.uniform(0.02, 0.4), CC[0] + r.uniform(-14, 38), CC[1] - r.uniform(0, 118), r.uniform(-20, 20), r.uniform(-130, -40), r.uniform(0.2, 0.45)) for _ in range(110)]
    for f in range(46):
        t = f * DT; im = canvas(CS); hd = (0.30, 0.72, 1.0)[f] if f < 3 else 1.01; tail = np.clip((t - 0.17) / 0.32, 0, 1); body = (u < hd) & (u > 0.004) & (u < 0.996) & (W > 0.4)
        # the fire off its back: along the inner side, leaning up
        sy = np.clip((ln * 0.7 + 200 - t * 120).astype(int) + int(t * 40), 0, 899); sx = np.clip((s * 1.0 + 200 + t * 190).astype(int), 0, 399); n = 0.45 * big[sy, sx] + 0.35 * mid[sy, sx] + 0.20 * fine[sy, sx]
        H = (5 + 33 * np.clip(W / 8.8, 0, 1) * (0.45 + 1.1 * lo[40, al])) * np.clip(t / 0.10, 0, 1) ** 0.6 * (1 - 0.45 * tail) + 0.01; q = np.clip(-(s + W * 0.5), 0, None) / H; v = np.where(body & (s < W * 0.3) & (dist < 60), 1.25 - q - (1 - n) * (0.7 + 1.2 * q) - tail * 1.6, -1); flame(im, v)
        eaten = F1 < tail * 1.15; rim = (F1 < tail * 1.15 + 0.10) & (tail > 0); ink = body & (s < outer) & (s > inner) & ~eaten; fill(im, ink, INK); fill(im, ink & (st[np.clip((s * 1.5 + 30).astype(int), 0, 59), np.clip(al // 5, 0, 399)] > 0.66), DARK[0]); fill(im, ink & (st[np.clip((s * 1.5 + 34).astype(int), 0, 59), np.clip(al // 6, 0, 399)] > 0.78), DARK[1]); fill(im, ink & rim, DARK[3])
        edge = body & (s < outer + 1.7 * tp) & (s > outer - 1.0 * tp) & ~eaten; hot = 5 if t < 0.13 else 4 if t < 0.24 else 3; fill(im, body & (s < outer + 2.7 * tp) & (s > outer) & ~eaten & (t < 0.2), DARK[max(2, hot - 2)]); fill(im, edge, DARK[hot])
        if f < 4: fill(im, body & (s < outer + 2 * tp) & (s > -W * (1.0, 0.95, 0.6, 0.25)[f]), DARK[5])
        if f < 12: z = canvas(CS); splash(z, HIT, 50, 1 - (1 - min(1, (f + 1) / 4)) ** 2, 31, spikes=19, ramp=DARK, squash=0.85, hollow=0.25 + max(0, (f - 3) / 9)); k = (z[..., 3] > 0) & (im[..., 3] == 0); im[k] = z[k]
        if 1 <= f < 4: z = canvas(CS); splash(z, HIT, (0, 24, 32, 18)[f], 1, 63, spikes=12); fill(im, z[..., 3] > 0, DARK[5])
        drops(im, t, dr, DARK); scales(im, t, sc); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, CC

def back():
    S, C = (166, 124), (62.0, 158.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; X = xx - C[0] - 3; out = []; big, mid, fine = noise((900, 190), 12, 51), noise((900, 190), 6, 52), noise((900, 190), 3, 53); r = random.Random(9); e = [(r.uniform(0.05, 0.4), C[0] + r.uniform(-26, 26), C[1] - r.uniform(10, 90), r.uniform(-14, 14), r.uniform(-150, -50), r.uniform(0.2, 0.42)) for _ in range(70)]
    for f in range(42):
        t = f * DT; im = canvas(S); up = C[1] - yy; top = 122 * (1 - (1 - min(1, t / 0.13)) ** 2.2); die = np.clip((t - 0.16) / 0.46, 0, 1); h = np.clip(up / max(top, 1), 0, 1.4); wd = (33 - 9 * np.clip(h, 0, 1)) * (1 - 0.35 * die) * min(1, (t + 0.03) / 0.08); sway = (big[np.clip((yy * 0.5 + t * 90).astype(int), 0, 899), 60] - 0.5) * 16 * np.clip(h, 0, 1)
        sy = np.clip((yy * 0.55).astype(int) + int(t * 210), 0, 899); sx = np.clip((X + 80).astype(int), 0, 189); n = 0.45 * big[sy, sx] + 0.35 * mid[sy, sx] + 0.20 * fine[sy, sx]; q = np.abs(X - sway) / np.maximum(wd, 1); v = np.where((up > -2) & (h < 1.2), 1.42 - q * 0.95 - (1 - n) * (0.75 + 1.35 * h) - np.clip(h - 0.5, 0, 1) * 1.0 - die * (1.3 + 1.0 * h) - np.clip((2 - up) / 4, 0, 1) * 0.5, -1)
        flame(im, v - 0.12); fill(im, (v > 0.12) & (v < 0.17) & (t > 0.12), INK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    o = sys.argv[1]
    with Pool(3) as pool: J = {n: pool.submit(globals()[n]) for n in ("run", "cut", "back")}; R = {n: j.result() for n, j in J.items()}
    for k, (fr, c) in R.items(): write(o, "riposte_ink_" + k, fr, c)
    if len(sys.argv) > 2: g = lambda k, *i: [R[k][0][j] for j in i if j < len(R[k][0])]; preview(sys.argv[2], [g("run", 2, 6, 10, 16, 24), g("cut", 0, 1, 3, 5, 9, 14), g("cut", 18, 23, 28, 36), g("back", 2, 5, 9, 16, 24, 32)], 2)
