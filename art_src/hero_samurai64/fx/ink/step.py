"""Netherworld Step: a pit opens and hands of ink draw him down; a brush stroke drives through the enemy; every stack goes off as thorns and solid dark fire, the last of six or more as an Oni.
  python -I step.py <out root> [preview.png]   step_ink_gate, step_ink_hands / _hands_f, step_ink_stab, step_ink_brand, step_ink_burst_a/b/c, step_ink_burst_big"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oni import *
DARK = [(34, 8, 14), (74, 10, 18), (134, 16, 22), (196, 36, 24), (240, 100, 36), FIRE[5]]
DT = 1 / 60

def tongues(val, base, t, tg, n, grow, die, bow=0.0):
    """Solid flames: (x, height, half width, phase, speed) standing on base, into the field val."""
    yy, xx = np.mgrid[0:val.shape[0], 0:val.shape[1]] + 0.5
    for x, h, w, ph, sp in tg:
        H = h * grow * (0.88 + 0.12 * math.sin(t * sp * 2 + ph)) * (1 - 0.2 * die)
        if H < 3: continue
        u = np.clip((base[1] - bow * x * x - yy) / H, -1, 2); cx = base[0] + x * (1 - 0.2 * u) + 2.4 * u * np.sin(u * 4.5 - t * sp + ph)
        hw = w * np.clip(1 - u, 0, 1) ** 0.65 * (1 - 0.75 * die) * np.clip((u - die) * 8 + (0.15 if bow else 0.8), 0, 1) ** 0.5; m = (u > die - 0.1) & (u > 0) & (u < 1) & (hw > 0.5) & (np.abs(xx - cx) < hw)
        np.maximum(val, np.where(m, (1 - np.abs(xx - cx) / np.maximum(hw, 0.1)) * 0.75 + 0.42 * (1 - u), -1), out=val)
    val[val > 0] += (n[val > 0] - 0.5) * 0.16

def bands(im, val, b=((-0.05, 1), (0.17, 2), (0.46, 3), (0.86, 4))):
    for lo, i in b: fill(im, val > lo, DARK[i])

def poly(shape, pts):
    im = Image.new("L", (shape[1], shape[0]), 0); ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=1); return np.array(im) > 0

def limb(im, a, b, ra, rb, lit, dim=0):
    """One bone with its flesh from a to b: ink, a dull plane, a sinew, and the pool's red light along the side `lit`."""
    h, w = im.shape[:2]; x0, x1 = int(max(0, min(a[0], b[0]) - 7)), int(min(w, max(a[0], b[0]) + 8)); y0, y1 = int(max(0, min(a[1], b[1]) - 7)), int(min(h, max(a[1], b[1]) + 8))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) + 1e-6; u = ((xx - a[0]) * dx + (yy - a[1]) * dy) / L / L; sd = ((xx - a[0]) * -dy + (yy - a[1]) * dx) / L * (1 if (-dy) * lit > 0 else -1)
    r = ra + (rb - ra) * np.clip(u, 0, 1); m = (u > -0.6 / L) & (u < 1 + 0.6 / L) & (np.abs(sd) < r); q = sd / np.maximum(r, 0.1); v = im[y0:y1, x0:x1]; D = lambda i: DARK[max(0, i - dim)]
    fill(v, m, INK)
    if ra > 1.7:
        fill(v, m & (q > 0.05), DARK[0]); fill(v, m & (q > 0.42), D(1)); fill(v, m & (np.abs(q + 0.25) < 0.16) & (u > 0.12) & (u < 0.9), D(1)); fill(v, m & (r - sd < 1.05), D(3)); fill(v, m & (r + sd < 0.9), D(1))
    else: fill(v, m & (q > 0.0), D(2 if rb > 0.6 else 3))

def hand(im, x, y, h, lean, close, sg, k=1.0, dim=0):
    """An arm out of the pool: a bent elbow, a wrist, the palm, a thumb and four jointed fingers with claws; close 0..1 hooks them."""
    lit = -sg; ex, ey = x + lean * h * 0.35 - sg * 2.6 * k, y - h * 0.52; wx, wy = x + lean * h + sg * 0.8, y - h
    limb(im, (x, y + 2), (ex, ey), 3.9 * k, 2.7 * k, lit, dim); limb(im, (ex, ey + 1), (wx, wy), 3.0 * k, 1.9 * k, lit, dim)
    ang = math.atan2(wx - ex, ey - wy) + sg * 0.30 * close; ca, sa = math.cos(ang), math.sin(ang); P = lambda u, v: (wx + (u * ca + v * sa) * k, wy + (u * sa - v * ca) * k)
    def finger(u, v, a, segs, w0):
        p = P(u, v); aa = ang + a
        for i, l in enumerate(segs):
            aa += (0.12 + 0.72 * close) * sg * (1 if i else 0.4) if abs(a) < 0.9 else 0.5 * close * sg
            q = (p[0] + math.sin(aa) * l * k, p[1] - math.cos(aa) * l * k); last = i == len(segs) - 1; limb(im, p, q, (w0 - 0.22 * i) * k, (0.45 if last else w0 - 0.1 - 0.22 * i) * k, lit, dim)
            if last and 0 <= int(q[1]) < im.shape[0] and 0 <= int(q[0]) < im.shape[1]: im[int(q[1]), int(q[0])] = (*DARK[max(1, 4 - dim)], 255)
            p = q
    finger(-3.0 * sg, 1.5, -1.05 * sg, (4.0, 3.4), 1.35)
    limb(im, P(0, -0.5), P(0.2 * sg, 5.6), 2.3 * k, 3.5 * k, lit, dim)
    for u, v, a, segs in ((-2.9, 5.0, -0.34, (4.2, 3.4, 3.0)), (-1.0, 5.9, -0.10, (5.0, 4.0, 3.2)), (1.1, 5.8, 0.12, (4.8, 3.8, 3.2)), (3.0, 4.8, 0.36, (3.8, 3.0, 2.6))): finger(u, v, a, segs, 1.35)

GS, GC = (76, 116), (58.0, 60.0)
def gate(slow=False):
    """Stage one, on both sides: the ground cracks red, tears open into a pit with ink curling off its lip, stays, and closes."""
    S, C = GS, GC; yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; n1, n2 = noise((500, S[1] + 200), 9, 5), noise((500, S[1] + 200), 4, 6); r = random.Random(3); out = []
    a = np.degrees(np.arctan2((yy - C[1]) * 4.6, xx - C[0])) % 360; sw = noise((60, 760), 7, 11)
    tg = [(q, r.uniform(7, 15), r.uniform(3.2, 5.0), r.uniform(0, 6.28), r.uniform(9, 13)) for q in np.linspace(-35, 35, 12)]
    e = [(r.uniform(0.03, 0.28), C[0] + r.uniform(-34, 34), C[1] - r.uniform(0, 8), r.uniform(-8, 8), r.uniform(-120, -45), r.uniform(0.15, 0.34)) for _ in range(46)]
    k_open, k_shut, k_close, wide, deep, crack = (0.10, 0.66, 0.18, 42, 10.5, 0.055) if slow else (0.05, 0.27, 0.12, 38, 8.5, 0.03)     # slow: Hell Rush, long enough to look into it
    if slow: e += [(b + r.uniform(0.2, 0.4), x, y, vx, vy, l) for b, x, y, vx, vy, l in e]
    for f in range(52 if slow else 33):
        t = f * DT; im = canvas(S); w = 1 - (1 - min(1, (t + DT) / k_open)) ** 2; o = np.clip((t - k_open * 0.32) / k_open, 0, 1); o = 1 - (1 - o) ** 2; cl = np.clip((t - k_shut) / k_close, 0, 1) ** 1.6; W, H = wide * w * (1 - 0.75 * cl) + 0.5, deep * o * (1 - cl) + 0.8
        d = np.hypot((xx - C[0]) / W, (yy - C[1]) / H) + (n2[20:20 + S[0], int(t * 30):int(t * 30) + S[1]] - 0.5) * 0.16 * o
        if o > 0 and cl < 1:                            # ink curling off the far lip
            val = np.full(S, -1.0); tongues(val, (C[0], C[1] - H * 0.55), t, [(x * W / 38, h, ww, ph, sp) for x, h, ww, ph, sp in tg], n1[int(t * 100):int(t * 100) + S[0], :S[1]], o * (1 - cl) + 1e-3, 0, -0.0035)
            fill(im, val > -0.05, DARK[2]); fill(im, val > 0.12, DARK[0]); fill(im, val > 0.30, INK)
        fill(im, d < 1.0, INK); sp = sw[np.clip((d * 30).astype(int), 0, 59), np.clip((a + 220 * d + t * 260).astype(int) % 380, 0, 759)]      # the depth turns, its light red
        fill(im, (d < 0.80) & (sp > 0.50), DARK[0]); fill(im, (d < 0.74) & (sp > 0.60), DARK[1]); fill(im, (d < 0.60) & (sp > 0.70), DARK[2])
        fill(im, (d < 1.0) & (d > 0.86), DARK[2]); fill(im, (d < 1.02) & (d > 0.94), DARK[3]); fill(im, (d < 1.02) & (d > 0.92) & (yy > C[1]) & (sp > 0.45), DARK[4])
        if t < crack: fill(im, d < 1.0, DARK[5] if f < 1 else DARK[4])                                      # the crack
        sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

HS, HC = (104, 104), (52.0, 90.0); PULL = 0.13       # he starts to sink 0.13 s after the pit starts to open
def hands(front, slow=False):
    """Stage two, only where he stands: a few hands come up, take hold of him and draw him down with them."""
    S, C = HS, HC; yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; out = []
    # x, foot, height, lean, birth, way, size, dim
    rows = [(-19, 4, 27, 0.26, 0.05, 1, 1.12, 0), (20, 5, 22, -0.30, 0.058, -1, 1.12, 0)] if front else [(6, -4, 58, -0.04, 0.05, -1, 0.82, 1), (-27, -1, 45, 0.24, 0.035, 1, 1.0, 0), (28, -1, 40, -0.26, 0.048, -1, 1.0, 0)]
    late, rise, grip, close, pull, sink = (2.6, 0.13, 0.12, 0.07, 0.40, 0.18) if slow else (1.0, 0.06, 0.045, 0.035, PULL - 0.01, 0.075)
    for f in range(38 if slow else 20):
        t = f * DT; im = canvas(S)
        for x, fy, h, l, b, sg, k, dim in rows:
            b *= late; strain = slow and b + grip + close < t < pull; h += 1.6 * math.sin(t * 60 + x) * strain; l += 0.035 * math.sin(t * 45 + x) * strain
            z = min(1, max(0, t - b) / rise); down = min(1, max(0, t - pull) / sink) ** 1.25; up = h * (1 - (1 - z) ** 2.2) * (1 - down); cl = min(1, max(0, t - b - grip) / close)
            if up > 4:
                L = canvas(S); hand(L, C[0] + x, C[1] + fy, up, l, cl, sg, k, dim); m = (L[..., 3] > 0) & (yy < C[1] + fy - 1 + 1.5 * np.sin(xx)); im[m] = L[m]
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def stab():
    """The thrust: a white-hot needle inside ink, and fire that is dragged along by it, curls up off it and thins out."""
    S, C = (130, 196), (150.0, 86.0); d = np.array([-0.981, -0.193]); r = random.Random(5); out = []; yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5
    al = (xx - C[0]) * d[0] + (yy - C[1]) * d[1]; sd = -((xx - C[0]) * -d[1] + (yy - C[1]) * d[0]); N = noise((160, 700), 9, 3) * 0.5 + noise((160, 700), 5, 4) * 0.32 + noise((160, 700), 3, 5) * 0.18; W = noise((160, 700), 16, 9)
    ix = lambda a, o: np.clip((a + o).astype(int), 0, 699)
    dr = [(r.uniform(0, 0.04), C[0] - r.uniform(0, 14), C[1] + r.uniform(-3, 3), -math.cos(q) * v, math.sin(q) * v - 50, r.choice((1, 1, 2, 2, 3)), r.uniform(0.18, 0.42)) for q, v in ((r.gauss(-0.19, 0.42), r.uniform(120, 420)) for _ in range(44))]
    e = [(r.uniform(0.03, 0.42), C[0] + d[0] * q, C[1] + d[1] * q, r.uniform(-60, 0), r.uniform(-70, -15), r.uniform(0.15, 0.4)) for q in (r.uniform(0, 118) for _ in range(90))]
    for f in range(38):
        t = f * DT; im = canvas(S); L = 130 * (1 - (1 - min(1, (f + 2) / 6)) ** 2.4); age = np.clip(t - 0.10 * np.clip(al / 130, 0, 1), 0, 9)      # older near him
        wob = (W[60, ix(al, 20 + t * 120)] - 0.5) * (3 + 26 * t) * np.clip(al / 40, 0, 1); lift = 34 * age ** 1.35 * (0.35 + 1.3 * W[90, ix(al, 60)]); s2 = sd + wob * 0.6
        up0 = np.clip(-s2, 0, 60); prof = np.clip((al + 16) / 30, 0, 1) ** 0.7 * np.clip(1 - al / L, 0, 1) ** 0.55; n = N[np.clip((s2 * 1.1 + 80 + lift * 0.4).astype(int), 0, 159), ix(al * 0.72 - up0 * 0.5, 330 - t * 400)]                # the noise runs along the blade
        up = np.clip(-s2, 0, None); w = (6.5 + 4.5 * n) * prof + 0.1; wu = w + (6 + 16 * np.clip(t / 0.12, 0, 1) * n + lift * 1.1) * prof; q = np.where(s2 > 0, s2 / w, up / wu)
        v = 1.18 - q - (1 - n) * (0.75 + 1.0 * q) - np.clip((t - 0.13) / 0.36, 0, 2) * (0.75 + 0.35 * np.clip(1 - al / 130, 0, 1)) * 1.05 + 0.10; on = (al > -16) & (al < L)
        for lo, i in ((0, 1), (0.10, 2), (0.27, 3), (0.52, 4)): fill(im, on & (v > lo), DARK[i])
        k = np.clip(1 - max(0, t - 0.12) / 0.16, 0, 1)                                                                    # the blade's own line: ink round a needle of light
        if k > 0:
            c = np.abs(sd + wob * 0.25); b2 = 3.6 * prof * k; dry = N[np.clip((sd * 3 + 80).astype(int), 0, 159), ix(al * 0.4, 100)] > 0.40 + 0.25 * (1 - k); fill(im, on & (c < b2) & dry, INK); fill(im, on & (c < b2 * 0.42), DARK[4]); fill(im, on & (c < b2 * 0.26) & (k > 0.4), DARK[5])
        if f < 9:                                      # air and ink torn along with it
            for i in range(9):
                o = r.uniform(-13, 13); a0 = r.uniform(0, L * 0.8); ln = r.uniform(10, 34); fill(im, on & (np.abs(sd - o * (0.4 + al / 130)) < 0.6) & (al > a0) & (al < a0 + ln), r.choice((INK, INK, DARK[3])))
        if f < 4: z = canvas(S); splash(z, C, (26, 40, 34, 20)[f], 1, 33 + f, spikes=9); fill(im, (z[..., 3] > 0) & (al > -22), DARK[5] if f < 3 else DARK[4])
        drops(im, t, dr, DARK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def fireball(shape, c, k, seed, n=30):
    """Balls of burning gas thrown out from c, slowing, swelling, rising and burning out: returns field(t) with the heat of every pixel."""
    r = random.Random(seed); yy, xx = np.mgrid[0:shape[0], 0:shape[1]] + 0.5; W1, W2 = noise((shape[0] + 400, shape[1]), 8, seed + 5), noise((shape[0] + 400, shape[1]), 8, seed + 6); N = noise((shape[0] + 400, shape[1]), 5, seed + 7) * 0.62 + noise((shape[0] + 400, shape[1]), 3, seed + 8) * 0.38
    P = [(q, r.uniform(10, 235) * k, r.uniform(5.0, 9.0) * k, r.uniform(0.20, 0.40), r.uniform(0, 0.03), r.uniform(50, 120) * k ** 0.5) for q in (r.uniform(0, 6.283) for _ in range(n))]
    def field(t):
        o = int(t * 130); a, b = W1[o:o + shape[0]] - 0.5, W2[o:o + shape[0]] - 0.5; X, Y = xx + a * (5 + 26 * t) * k ** 0.5, yy + b * (5 + 26 * t) * k ** 0.5; h = np.zeros(shape)
        for q, v, ra, life, born, rise in P:
            s = t - born
            if not 0 <= s < life: continue
            z = s / life; go = v * (1 - math.exp(-9 * s)) / 9; x, y = c[0] + math.cos(q) * go, c[1] + math.sin(q) * go * 0.85 - rise * s ** 1.5 * 1.9; R = ra * (0.55 + 1.0 * min(1, s / 0.09)) * (1 - 0.55 * z ** 2); dd = ((X - x) ** 2 + ((Y - y) * (0.72 if t > 0.08 else 0.9)) ** 2) / R ** 2
            h = h + np.clip(1 - dd, 0, 1) * (1.15 - z)
        return np.where(h > 0.02, (1 - np.exp(-1.5 * h)) * (1.45 - 1.5 * t) - (1 - N[o:o + shape[0]]) * (0.95 + 1.1 * t) + 0.12, -1)
    return field

def burst(seed, big=False):
    S, C = ((190, 200), (100.0, 112.0)) if big else ((116, 124), (62.0, 72.0)); r = random.Random(seed); k = 1.45 if big else 1.0; out = []
    e = [(r.uniform(0, 0.25), C[0] + r.uniform(-16, 16) * k, C[1] - r.uniform(-6, 30) * k, r.uniform(-60, 60), r.uniform(-130, -30), r.uniform(0.15, 0.4)) for _ in range(80 if big else 34)]
    dr = [(0, C[0], C[1], math.cos(q) * v, math.sin(q) * v - 40, r.choice((1, 2, 2, 3)), r.uniform(0.15, 0.35)) for q, v in ((r.uniform(0, 6.28), r.uniform(90, 260) * k ** 0.5) for _ in range(34 if big else 14))]
    M = Oni(S, (C[0], C[1] + 4), 0.64, 2) if big else None; F1 = noise(S, 9, 6) * 0.65 + noise(S, 4, 8) * 0.35; N = 34 if big else 27; fb = fireball(S, C, k, seed * 7, 44 if big else 28)
    for f in range(N):
        t = f * DT; im = canvas(S); g = 1 - (1 - min(1, (f + 1) / 5)) ** 2; die = min(1, max(0, (t - 0.24) / (N * DT - 0.26)))
        if f < (15 if big else 10): splash(im, C, 42 * k, g, seed + 20, spikes=23 if big else 15, ramp=DARK, hollow=max(0, (f - 2) / (12 if big else 8)) * 1.2)
        h = fb(t); cool = t * 1.1
        for lo, i in ((0.0, 1), (0.13, 2), (0.34, 3), (0.71 + cool * 0.5, 4), (0.97 + cool, 5)): fill(im, h > lo, DARK[i])
        fill(im, (h > 0.0) & (h < 0.07) & (t > 0.10), INK)                                                               # soot at the rim of the dying fire
        if big and 0.03 < t:
            mk = canvas(S); M.paint(mk, t, high=20, ramp=DARK, eyes=1.9 if t < 0.2 else 1.2)
            if t < 0.10: burn_away(mk, F1, (0.10 - t) / 0.07 * 0.7, DARK)
            if die > 0: burn_away(mk, F1, die * 1.02, DARK)
            m = mk[..., 3] > 0; im[m] = mk[m]
        if f < 2: z = canvas(S); splash(z, C, 28 * k, (0.8, 1)[f], seed + 40, spikes=11); fill(im, z[..., 3] > 0, DARK[5])
        drops(im, t, dr, DARK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def brand():
    S, C = (30, 22), (11.0, 22.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; out = []
    for f in range(12):
        ph = f / 12 * 2 * math.pi; im = canvas(S); u = (C[1] + 5 - yy) / (20 + 2 * math.sin(ph)); cx = C[0] + 2.0 * np.clip(u, 0, 1) * np.sin(u * 4 - ph); hw = 6.4 * np.clip(u * 5 + 0.3, 0, 1) ** 0.6 * np.clip(1 - u, 0, 1) ** 0.8; q = np.abs(xx - cx) / np.maximum(hw, 0.1); m = (u > 0) & (u < 1) & (hw > 0.5) & (q < 1)
        for lim, i in ((1, 2), (0.8, 3), (0.55, 4)): fill(im, m & (q < lim), DARK[i])
        fill(im, m & (q < 0.42) & (u < 0.45), INK); fill(im, m & (q < 0.3) & (u > 0.45) & (u < 0.7), DARK[5]); out.append(im)
    return out, C

if __name__ == "__main__":
    o = sys.argv[1]; R = {"gate": gate(), "hands": hands(0), "hands_f": hands(1), "stab": stab(), "brand": brand(), "burst_a": burst(1), "burst_b": burst(2), "burst_c": burst(3), "burst_big": burst(4, True)}
    for k, (fr, c) in R.items(): write(o, "step_ink_" + k, fr, c)
    if len(sys.argv) > 2:
        g = lambda k, *i: [R[k][0][j] for j in i if j < len(R[k][0])]; al = lambda A, B: [np.where(b[..., 3:] > 0, b, a) for a, b in zip(A, B)]
        preview(sys.argv[2], [g("gate", 0, 2, 4, 6, 10, 18, 26, 29), al(g("hands", 5, 7, 9, 11, 13, 15, 17), g("hands_f", 5, 7, 9, 11, 13, 15, 17)), g("stab", 1, 4, 8, 13, 19), g("burst_a", 1, 3, 5, 8, 12, 16, 20) + g("burst_b", 6), g("burst_big", 1, 4, 8, 14, 22)], 2)
