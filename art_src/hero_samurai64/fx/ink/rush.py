"""Hell Rush: fire is torn along the ground behind his dash, a hair of a cut hangs in the air, and at the click of the guard it gapes open like a mouth of hell.
  python -I rush.py <out root> [preview.png]   rush_ink_comet (behind him), rush_ink_trail (both from the feet at home, start 0.14), rush_ink_line, rush_ink_cut (both on the enemy's chest)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from step import *
REACH, DASH = 133.0, 0.20                              # how far he goes (art px) and how long it takes

def fronts(t): return REACH * 2 ** (10 * (np.clip(t / DASH, 0, 1) - 1))      # the game's own dash curve (EXPO, EASE_IN)

def trail():
    S, C = (72, 196), (26.0, 62.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; r = random.Random(3); out = []; X = xx - C[0]
    big, mid, fine, cl = noise((700, S[1] + 80), 11, 5), noise((700, S[1] + 80), 5, 6), noise((700, S[1] + 80), 3, 7), np.clip(0.55 * noise((4, S[1] + 40), 13, 21)[1, :S[1]] + 0.65 * noise((4, S[1] + 40), 4, 22)[1, :S[1]] - 0.1, 0, 1)
    born = DASH * np.clip(1 + np.log2(np.clip(X, 0.2, REACH) / REACH) / 10, 0.55, 1); base = C[1] + 0.7 * np.sin(X / 9.0) + 0.6 * np.sin(X / 4.1 + 1); up = base - yy; ends = np.clip((X + 7) / 12, 0, 1) * np.clip((REACH + 9 - X) / 14, 0, 1)
    e = [(DASH + r.uniform(0.02, 0.55), C[0] + x, C[1] - r.uniform(2, 14), r.uniform(-4, 26), r.uniform(-120, -40), r.uniform(0.2, 0.5)) for x in (r.uniform(0, REACH) for _ in range(130))]
    for f in range(52):
        t = f * DT; im = canvas(S); a = t - born; on = (a > 0) & (ends > 0); wind = np.clip(1 - a / 0.25, 0, 1) * 1.5 - 0.15; sx = np.clip((xx - wind * np.clip(up, 0, 50) + 40).astype(int), 0, S[1] + 79); sy = np.clip((yy * 0.55).astype(int) + int(t * 105), 0, 699)
        n = 0.5 * big[sy, sx] + 0.32 * mid[sy, sx] + 0.18 * fine[sy, sx]; life = 0.40 + 0.34 * cl; H = (14 + 44 * cl) * np.clip(a / 0.07, 0, 1) ** 0.7 * np.clip(1 - (a - 0.10) / life, 0, 1) ** 0.7 * ends + 0.01
        q = np.clip(up, 0, None) / H; v = np.where(on & (up > -3), 1.24 - q - (1 - n) * (0.8 + 1.5 * q) - np.clip(-up, 0, 9) * 0.22, -1); v = np.where(H > 2, v, -1)
        scorch = on & (np.abs(yy - base - 1) < 1.7 * ends) & (a < 0.62); fill(im, scorch, INK); fill(im, scorch & (fine[20:20 + S[0], sx[0] * 0 + np.arange(S[1])] > 0.45 + a * 0.6), DARK[2])
        for lo, i in ((0, 1), (0.11, 2), (0.29, 3), (0.53, 4), (0.80, 5)): fill(im, v > lo, DARK[i])
        fill(im, (v > 0) & (v < 0.05) & (a > 0.2), INK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def comet():
    """The fire he drags along with his body: a bow wave of it before him, a long torn tail behind."""
    S, C = (96, 230), (44.0, 84.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; big, mid, fine = noise((160, 900), 12, 31), noise((160, 900), 6, 32), noise((160, 900), 3, 33); out = []; cy = C[1] - 21
    for f in range(24):
        t = f * DT; im = canvas(S); x0 = C[0] + fronts(t); s = max(0, t - DASH); back = x0 + 13 - xx; ln = min(18 + 78 * min(1, t / 0.12), x0 - C[0] + 26) * (1 - 0.5 * min(1, s / 0.17)); u = back / ln
        w = 23 * np.clip(back / 14, 0, 1) ** 0.5 * np.clip(1 - u, 0, 1) ** 0.7 * min(1, t / 0.05); oy = (big[70, np.clip((xx + 100 - t * 200).astype(int), 0, 899)] - 0.5) * 16 * np.clip(u, 0, 1); d = np.abs(yy - cy + 3 * u - oy); al = np.clip((xx * 0.75 + 300 - t * 260).astype(int), 0, 899); ro = np.clip((yy - oy).astype(int) + 20, 0, 159)
        n = 0.5 * big[ro, al] + 0.32 * mid[ro, al] + 0.18 * fine[ro, al]; q = d / np.maximum(w, 0.1); v = np.where((back > 0) & (u < 1) & (w > 0.5), 1.25 - q - (1 - n) * (0.8 + 1.0 * np.clip(u, 0, 1)) - s * 5.2, -1)
        for lo, i in ((0, 1), (0.10, 2), (0.30, 3), (0.60, 4), (0.90, 5)): fill(im, v > lo, DARK[i])
        r = random.Random(f)
        if t < DASH + 0.05:
            for _ in range(8):                           # ink torn along with him
                y, x, l = cy + r.uniform(-26, 22), x0 - r.uniform(5, 80), r.uniform(10, 32); fill(im, (np.abs(yy - y) < 0.6) & (xx > x - l) & (xx < x) & (xx > C[0] - 10), r.choice((INK, INK, DARK[2])))
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

CS, CC = (132, 214), (124.0, 76.0); AX = np.array([0.997, -0.075]); L0, L1 = -106.0, 44.0
def frame():
    yy, xx = np.mgrid[0:CS[0], 0:CS[1]] + 0.5; dx, dy = xx - CC[0], yy - CC[1]; return yy, xx, dx * AX[0] + dy * AX[1], -(dx * -AX[1] + dy * AX[0])     # along, above

def line():
    yy, xx, al, up = frame(); out = []; N = noise((30, 300), 5, 4); r = random.Random(8); e = [(r.uniform(0.1, 0.6), CC[0] + q * AX[0], CC[1] + q * AX[1], r.uniform(-4, 4), r.uniform(-26, -8), r.uniform(0.15, 0.4)) for q in (r.uniform(L0 + 8, L1 - 8) for _ in range(46))]
    for f in range(38):
        t = f * DT; im = canvas(CS); hd = min(L1, fronts(t + 0.10) - REACH + 32); sh = 0.8 * math.sin(t * 70) * np.clip((t - 0.4) / 0.2, 0, 1); d = np.abs(up - sh * np.sin(al / 11)); w = 1.7 * np.clip((al - L0) / 26, 0, 1) ** 0.6 * np.clip((L1 - al) / 22, 0, 1) ** 0.6; on = (al > L0) & (al < hd)
        fill(im, on & (d < w + 1.0) & (N[15, np.clip((al + 130).astype(int), 0, 299)] > 0.25), INK); fill(im, on & (d < w * 0.62), DARK[3]); fill(im, on & (d < w * 0.36) & ((al - L0 - t * 420) % 90 < 34), DARK[5]); fill(im, on & (al > hd - 14) & (d < w) & (f < 8), DARK[5]); sparks(im, t, e, DARK); out.append(im)
    return out, CC

def tear():
    """The crack as segments (x0, y0, x1, y1, half-width at both ends, distance from the blow, depth): a wandering line that splits and pinches, side cracks off it."""
    r = random.Random(23); seg = []; ys = 0.0; pts = []; x = L0
    while x < L1:
        ys = ys * 0.72 + r.uniform(-6.5, 6.5); pts.append((x, ys)); x += r.choice((4, 6, 8, 11, 14))
    pts.append((L1, ys * 0.4)); pts = [(px, py * min(1, (px - L0) / 25) * min(1, (L1 - px) / 18 + 0.25)) for px, py in pts]
    ws = [max(0.4, (1.5 + 5.4 * math.exp(-((px + 6) / 26) ** 2) + 2.2 * math.exp(-((px + 60) / 14) ** 2)) * r.uniform(0.35, 1.3)) * min(1, (px - L0) / 22 + 0.05) * min(1, (L1 - px) / 14 + 0.05) for px, _ in pts]
    seg += [(*pts[i], *pts[i + 1], ws[i], ws[i + 1], abs(pts[i][0]), 0) for i in range(len(pts) - 1)]
    for i in range(2, len(pts) - 2):                     # hair cracks: long, thin, kinked, away from the blow, forking once
        for side in ((1 if i % 2 else -1),) if pts[i][0] < 20 else ():
            px, py = pts[i]; near = math.exp(-((px + 6) / 40) ** 2); n = int(2 + 4 * near + r.random() * 2); lean = r.uniform(0.22, 0.62); an = side * lean if px > -8 else math.pi - side * lean; w = 0.75 + 0.5 * near; d = abs(px)
            for k in range(n):
                l = r.uniform(4, 10); a2 = an + r.uniform(-0.5, 0.5); qx, qy = px + math.cos(a2) * l, py + math.sin(a2) * l; w2 = 0.75 + 0.5 * near * (1 - (k + 1) / n) if k < n - 1 else 0.35; seg.append((px, py, qx, qy, w, w2, d, 1)); d += l
                if k == n // 2 and n > 3: a3 = a2 + side * r.choice((-0.9, 0.9)); l3 = r.uniform(5, 9); seg.append((qx, qy, qx + math.cos(a3) * l3, qy + math.sin(a3) * l3, 0.6, 0.35, d, 1))
                px, py, w = qx, qy, w2
    return seg

CATCH = 5
def cut():
    yy, xx, al, up = frame(); out = []; r = random.Random(5); big, mid, fine = noise((700, 300), 12, 41), noise((700, 300), 6, 42), noise((700, 300), 3, 43); seg = tear(); ax = np.clip((al + 130).astype(int), 0, 299); rag = (noise(CS, 3, 71) - 0.5) * 1.5; heal = noise(CS, 10, 72)
    pre = []                                            # per segment: distance to it, how far along, its data
    for x0, y0, x1, y1, w0, w1, d0, dep in seg:
        vx, vy = x1 - x0, y1 - y0; k = np.clip(((al - x0) * vx + (up - y0) * vy) / (vx * vx + vy * vy), 0, 1); pre.append((np.hypot(al - x0 - k * vx, up - y0 - k * vy), w0 + (w1 - w0) * k, d0, dep))
    dr = [(r.uniform(0, 0.03), CC[0] + r.uniform(-50, 22), CC[1], r.uniform(-150, 170), r.uniform(-190, 60), r.choice((1, 2, 2, 3)), r.uniform(0.2, 0.42)) for _ in range(40)]; e = [(r.uniform(0, 0.45), CC[0] + r.uniform(L0, L1), CC[1] + r.uniform(-14, 6), r.uniform(-14, 14), r.uniform(-130, -40), r.uniform(0.2, 0.45)) for _ in range(120)]
    for f in range(52):
        im = canvas(CS); first = f < CATCH                 # stage one: it splits half open and catches there (the game freezes on frame CATCH - 1); stage two: it bursts
        t = f * DT * 0.4 if first else 0.03 + (f - CATCH) * DT; run = 14 + f * 11 if first else 60 + (f - CATCH) * 42; k = (f - CATCH + 1) / 4; o = 0.36 * min(1, (f + 1) / 3) if first else (0.36 + 1.24 * (1 - (1 - min(1, k)) ** 2)) * (1 - 0.16 * min(1, max(0, k - 1) / 1.5)); sh = np.clip((t - 0.15) / 0.36, 0, 1); fade = np.clip((t - 0.18) / 0.44, 0, 1)
        B = np.full(CS, -99.0); M = np.full(CS, -99.0); shut = 1 - np.clip((t - 0.13) / 0.33, 0, 1) ** 1.4
        for d, w, d0, dep in pre:
            if d0 > run: continue
            if dep: B = np.maximum(B, w - d)
            else: M = np.maximum(M, w * o * shut - d)
        M = M + rag * o * shut - np.clip(sh * 1.6 - heal, 0, 1) * 5; F = M; B = B - np.clip((t - 0.07) / 0.24, 0, 1) * (0.7 + 1.9 * heal)
        # fire: it climbs out of the wide places only, licking upwards in tongues
        open_ = M > 0; cols = np.where(open_.any(0), open_.argmax(0), CS[0]); hw = open_.sum(0).astype(float); hw = np.convolve(np.pad(hw, 4, mode="edge"), np.ones(9) / 9, "valid"); topy = np.convolve(np.pad(np.where(cols < CS[0], cols, CC[1] - (np.arange(CS[1]) - CC[0]) * 0.075), 2, mode="edge"), np.ones(5) / 5, "valid")
        H = (hw * 3.9 * (0.35 + 1.1 * big[90, 20:20 + CS[1]]) + 3) * (0 if first else np.clip((t - 0.02) / 0.07, 0, 1) ** 0.7) * (hw > 1) + 0.01; upf = topy[None, :] - yy; sy = np.clip((yy * 0.6).astype(int) + int(t * 150), 0, 699); sx = np.clip((xx - np.clip(upf, 0, 60) * 0.12 + 30).astype(int), 0, 299); n = 0.45 * big[sy, sx] + 0.35 * mid[sy, sx] + 0.20 * fine[sy, sx]
        q = np.clip(upf, 0, None) / H; v = np.where((H > 2.5) & (upf > -hw[None, :] - 3), 1.26 - q - (1 - n) * (0.8 + 1.4 * q) - fade * 1.2, -1); v = np.where(upf < 0, np.minimum(v, 0.5 + F * 0.12), v)
        for lo, i in ((0, 1), (0.12, 2), (0.31, 3), (0.60, 4), (0.90, 5)): fill(im, v > lo, DARK[i])
        hot = 5 if t < 0.10 else 4 if t < 0.24 else 3 if t < 0.36 else 2
        fill(im, B > -0.75, DARK[1]); fill(im, B > 0, DARK[5 if t < 0.05 else 4 if t < 0.09 else 3 if t < 0.2 else 2]); fill(im, F > -1.9, DARK[1]); fill(im, F > -1.2, DARK[max(1, hot - 1)]); fill(im, F > -0.5, DARK[hot]); hole = F > 0.45; fill(im, hole, INK)
        sw = mid[np.clip((up * 1.7 + 330 + al * 0.3).astype(int), 0, 699), np.clip((al * 0.8 + 130 - t * 170).astype(int) % 300, 0, 299)]; fill(im, (F > 1.5) & (sw > 0.50), DARK[0]); fill(im, (F > 2.2) & (sw > 0.62), DARK[1]); fill(im, (F > 3.0) & (sw > 0.72), DARK[2])
        if f == CATCH: z = canvas(CS); splash(z, CC, 40, 1, 64, spikes=15); m = (z[..., 3] > 0) & ~hole; fill(im, m, DARK[4])
        if f < 2: th = np.abs(up) < (2.5, 4.5, 2.5)[f] * np.clip((al - L0) / 40, 0, 1) ** 0.7 * np.clip((L1 - al) / 22, 0, 1) ** 0.7; fill(im, th, DARK[5]); z = canvas(CS); splash(z, CC, (32, 38, 22)[f], 1, 63, spikes=11); fill(im, z[..., 3] > 0, DARK[5])
        if not first: drops(im, t - 0.03, dr, DARK); sparks(im, t - 0.03, e, DARK)
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, CC

def pit(): return gate(True)
def grip(): return hands(0, True)
def grip_f(): return hands(1, True)

if __name__ == "__main__":
    o = sys.argv[1]; from concurrent.futures import ProcessPoolExecutor as Pool
    with Pool(4) as pool: J = {n: pool.submit(globals()[n]) for n in ("trail", "comet", "line", "cut", "pit", "grip", "grip_f")}; R = {n: j.result() for n, j in J.items()}
    for k, (fr, c) in R.items(): write(o, "rush_ink_" + k, fr, c)
    if len(sys.argv) > 2: g = lambda k, *i: [R[k][0][j] for j in i if j < len(R[k][0])]; preview(sys.argv[2], [g("trail", 4, 9, 14, 24, 36), g("comet", 3, 7, 11, 15), g("line", 3, 8, 30), g("cut", 0, 2, 4, 5), g("cut", 7, 10, 16, 26), g("pit", 1, 4, 10, 30, 42), g("grip", 8, 14, 20, 24, 29)], 2)
