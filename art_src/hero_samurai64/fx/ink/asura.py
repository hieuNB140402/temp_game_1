"""Unseal: Asura Realm. Fire gathers under him and throws him up; behind him, out of ink smoke, a giant oni rises with one great katana over its head. He falls and
it chops with him: one giant brush stroke. The great one tears the air open, and the floor cracks from the blow to both ends of the hall and seals again.
  python -I asura.py <out root>   asura_ink_gather (his feet, 0.0), asura_ink_body (his feet at home + 80 px, 0.46), asura_ink_cut (0.985), asura_ink_tear (1.07, behind him),
  asura_ink_split (1.04), asura_ink_close (asura_ink_floor, a loop, is unused since Task 20.230: name it to draw it): the last four from the enemy's feet"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oni import *
from pyre import DARK, DT, flame, ct, puffs
from brush import slash
from step import limb, tongues
from PIL import ImageDraw
rad = math.radians

def gather():
    S, C = (74, 128), (64.0, 66.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, up = xx - C[0], C[1] - yy; big, mid, fine = noise((900, 200), 9, 11), noise((900, 200), 5, 12), noise((900, 200), 3, 13); r = random.Random(3); n1, n2 = noise((400, 400), 6, 14), noise((400, 400), 3, 15); out = []; J = 0.38
    e = [(r.uniform(0.05, 0.42), C[0] + r.uniform(-34, 34), C[1] - r.uniform(0, 8), 0, r.uniform(-120, -40), r.uniform(0.2, 0.4)) for _ in range(60)]; e = [(a, x, y, (C[0] - x) * 1.6, vy, l) for a, x, y, _, vy, l in e]
    dr = [(J, C[0] + r.uniform(-6, 6), C[1] - 2, r.uniform(-210, 210), r.uniform(-260, -60), r.choice((1, 2, 2)), r.uniform(0.2, 0.36)) for _ in range(22)]; sm = [(J + 0.01 * i, C[0] + s * 8, C[1] - 3, s * r.uniform(16, 42), -r.uniform(0, 12), r.uniform(5, 9), r.uniform(0.3, 0.5), i) for i, s in enumerate([-1, 1] * 5)]
    for f in range(54):
        t = f * DT; im = canvas(S); g = np.clip(t / 0.32, 0, 1); a = t - J; puffs(im, t, sm, n1, n2); ring = 40 * (1 - 0.55 * g) if a < 0 else 56 * (1 - (1 - min(1, a / 0.16)) ** 2); die = np.clip((a - 0.06) / 0.28, 0, 1)
        H = (4 + 17 * g ** 1.5) * np.exp(-((np.abs(X) - ring) / (10 - 3 * g)) ** 2) + (0 if a >= 0 else 9 * g * np.exp(-(X / 18) ** 2)); H = H * (1 - die) + (0 if a < 0 else 46 * np.exp(-(X / 7.5) ** 2) * np.clip(1 - a / 0.20, 0, 1)) + 0.01; q = np.clip(up, 0, None) / H; sy = np.clip((yy * 0.6).astype(int) + int(t * 170), 0, 899); sx = np.clip((X * (1 if a > 0 else 1 + 0.3 * g) + 100).astype(int), 0, 199); n = ct(0.4 * big[sy, sx] + 0.36 * mid[sy, sx] + 0.24 * fine[sy, sx])
        flame(im, np.where((H > 2.2) & (up > -1.5), 1.25 - q - (1 - n) * (0.65 + 1.2 * q) - die * 0.7, -1))
        if 0 <= a < 0.1: z = canvas(S); splash(z, (C[0], C[1] - 6), 46, 1 - (1 - min(1, (a + DT) / 0.05)) ** 2, 19, spikes=17, ramp=DARK, squash=0.45, hollow=0.3 + a * 5); k = (z[..., 3] > 0) & (im[..., 3] == 0); im[k] = z[k]
        drops(im, t, dr, DARK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

# ---- the Asura ----------------------------------------------------------------------------------------------------------------
import oni3d
S, C, T0, SW0, SW1 = (200, 292), (124.0, 170.0), 0.46, 0.90 - 0.46, 1.02 - 0.46      # C: the feet of the hero under the place he hangs over
HX, HY = -16.0, -94.0                                                                    # between its eyes: it stands right behind him and over him, turned the way he looks
FF = noise(S, 11, 7) * 0.65 + noise(S, 4, 8) * 0.35

def pose(t):
    """The chop: the fists go up behind the head, hang there, then come over and down while it throws its weight forward. Hands and sword live in the plane it faces along."""
    p = float(np.clip((t - SW0) / (SW1 - SW0), 0, 1) ** 1.5); w = float(np.clip((t - 0.28) / 0.15, 0, 1) * (1 - np.clip((t - SW0) / 0.05, 0, 1))); up = float(np.clip((t - 0.08) / 0.17, 0, 1)); up = up * up * (3 - 2 * up)
    way = [(-17 - 2.5 * w, -16 - 6 * w), (-44, 6), (-18, 56), (37, 45)]; q = [(1 - p) ** 3, 3 * p * (1 - p) ** 2, 3 * p * p * (1 - p), p ** 3]; y, z = (sum(a * b[i] for a, b in zip(q, way)) for i in (0, 1)); y, z = y + 30 * (1 - up), z + 34 * (1 - up)
    a = 176 + 14 * w - 70 * (1 - up) - 210 * p; bend = -13 * w + 40 * p; U = oni3d.rot(0, bend).T; d, f = U @ np.array((0, -math.sin(rad(a)), math.cos(rad(a)))), U @ np.array((0, math.cos(rad(a)), math.sin(rad(a)))); h = U @ np.array((0, y, z))     # the hands and the sword keep their way while the trunk throws itself after them
    B = oni3d.Block(S); B.M = oni3d.rot(35 - 7 * w + 17 * p, bend); B.s = 1.22; B.o = np.array((C[0] + HX + 46 * p - 12 * w, C[1] + HY + 27 * p + 2 * w, 0.0)); B.look = 8 * w - 26 * p
    return B, h + np.array((-3.0, 0, 0)) + d * 3.4, h + np.array((3.0, 0, 0)) - d * 3.4, d, f, p

def body():
    yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; out = []; r = random.Random(8); n1, n2 = noise((400, 400), 7, 74), noise((400, 400), 3, 75); NN = (noise((700, 292), 7, 5), noise((700, 292), 4, 6)); M1 = noise((700, 292), 5, 9); T = noise((400, 400), 2, 5)
    e = [(r.uniform(0.02, 0.55), C[0] + HX + r.uniform(-54, 54), C[1] + r.uniform(-120, -20), r.uniform(-14, 14), r.uniform(-90, -30), r.uniform(0.2, 0.45)) for _ in range(80)]; sm = [(r.uniform(0, 0.10), C[0] + HX + s * r.uniform(2, 14), C[1] - 14 - r.uniform(0, 18), s * r.uniform(12, 32), -r.uniform(-4, 14), r.uniform(9, 15), r.uniform(0.62, 0.8), i) for i, s in enumerate([-1, 1] * 6)]
    for f in range(50):
        t = f * DT; im = canvas(S); g = np.clip((t - 0.02) / 0.17, 0, 1); fade = np.clip((t - SW1 - 0.02) / 0.17, 0, 1); heat = 3 if t < 0.20 else 4 if t < 0.27 else 5; puffs(im, t, sm, n1, n2); fig = canvas(S); B, h1, h2, d, fe, p = pose(t); L = 64
        if pose(t - 1.8 * DT)[5] < p:                                                 # the way the blade has just come: one great sweep
            o, i1, i2, i3 = [], [], [], []
            for u in np.linspace(0, 1, 26):
                K, k1, k2, kd, kf, _ = pose(t - 1.8 * DT * (1 - u)); m_ = (k1 + k2) / 2; q = lambda l: tuple(K.at(m_ + kd * (11 + l) - kf * 10 * (l / L) ** 2)[:2]); o.append(q(L)); i1.append(q(L - 26 * u)); i2.append(q(L - 15 * u)); i3.append(q(L - 6 * u))
            for col, inner in ((DARK[2], i1), (DARK[3], i2), (DARK[5], i3)): m = Image.new("L", (S[1], S[0]), 0); ImageDraw.Draw(m).polygon(o + inner[::-1], fill=1); fill(fig, np.array(m) > 0, col)
        fw = canvas(S); M0, o0, s0 = B.M, B.o, B.s; oni3d.oni(B, t, h1, h2, d, fe, look=B.look); B.M, B.o, B.s = M0, o0, s0; my = min(o0[1] + 66, 146.0); melt = (yy > my) & (M1[(yy.astype(int) + int(t * 80)) % 700, xx.astype(int)] > 1.15 - (yy - my) / 34); B.paint(fw, t, T, melt, 0.0 if t < 0.17 else 1.0); oni3d.blade3(fw, B, (h1 + h2) / 2, d, fe, L, heat)
        fw = oni3d.glow(fw, t, NN[0][:600], NN[1][:600], 6 + 8 * g); k = fw[..., 3] > 0; fig[k] = fw[k]
        if g < 1: burn_away(fig, FF * 0.65 + 0.35 * np.clip((yy - 40) / 110, 0, 1), (1 - g) * 0.98, DARK)
        if fade > 0: burn_away(fig, FF, fade * 1.05 + 0.05, DARK)
        k = fig[..., 3] > 0; im[k] = fig[k]; sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

# ---- the blow -----------------------------------------------------------------------------------------------------------------
KS, KC, GREAT = (176, 212), (132.0, 152.0), ((-92, -112), (22, -138), (-3, -1))
def cut_part(j):
    if j == 0: return slash(KS, KC, GREAT, 11.0, side=1, hit=0.80, fl=30, burst=52, seed=5, hold=0.12, fade=0.30, peak=0.66, n_e=110)[0]
    d, w, up_ = ((-34, 3.2, 4), (-19, 4.2, 2), (15, 4.4, 6), (29, 3.4, 12), (41, 2.6, 20))[j - 1]; return slash(KS, KC, ((-92 + d * 1.1, -106 + abs(d) * 0.35 + up_), (22 + d, -128 + up_), (-3 + d, -1 - up_ * 0.2)), w, side=1, fl=9, seed=20 + j, hold=0.05, fade=0.18, n_e=26)[0]

def cut():
    from concurrent.futures import ThreadPoolExecutor as TP
    L = [(cut_part(j), (0, 0, 1, 1, 2, 3)[j]) for j in (0,)]; r = random.Random(6); n1, n2 = noise((400, 400), 6, 84), noise((400, 400), 3, 85); yy, xx = np.mgrid[0:KS[0], 0:KS[1]] + 0.5; X, up = xx - KC[0] + 6, KC[1] - yy; big, mid, fine = noise((900, 260), 11, 86), noise((900, 260), 5, 87), noise((900, 260), 3, 88); out = []; L = [(a, {0: 1, 1: 0, 2: 1, 3: 2, 4: 1, 5: 0}[j]) for j, (a, _) in zip((0,), L)]
    H0 = 3 * DT; dr = [(H0, KC[0] - 4 + r.uniform(-8, 8), KC[1] - 3, r.uniform(-280, 280), r.uniform(-360, -80), r.choice((1, 2, 2, 3)), r.uniform(0.26, 0.55)) for _ in range(46)]; sm = [(H0 + 0.02 + i * 0.01, KC[0] - 4 + s * r.uniform(6, 16), KC[1] - r.uniform(2, 9), s * r.uniform(24, 62), -r.uniform(2, 30), r.uniform(7, 12), r.uniform(0.4, 0.7), i) for i, s in enumerate([-1, 1] * 8)]
    for f in range(62):
        t = f * DT; im = canvas(KS); a = t - H0; puffs(im, t, sm, n1, n2)
        for fr, d in L:
            if 0 <= f - d < len(fr): k = fr[f - d][..., 3] > 0; im[k] = fr[f - d][k]
        if a >= 0:
            R = 72 * (1 - (1 - min(1, a / 0.18)) ** 2); d = np.clip((a - 0.10) / 0.34, 0, 1); hh = (6 + 34 * np.exp(-((np.abs(X) - R + 9) / 11.0) ** 2) + 20 * np.exp(-(X / 13) ** 2)) * np.clip((R - np.abs(X)) / 8, 0, 1) * (1 - 0.6 * d) + 0.01; q = np.clip(up, 0, None) / hh; sy = np.clip((yy * 0.6).astype(int) + int(t * 180), 0, 899); sx = np.clip((X + 130 - np.sign(X) * a * 50).astype(int), 0, 259); n = ct(0.38 * big[sy, sx] + 0.36 * mid[sy, sx] + 0.26 * fine[sy, sx]); flame(im, np.where((hh > 2) & (up > -2), 1.25 - q - (1 - n) * (0.75 + 1.3 * q) - d * 1.9, -1))
            if a < 0.17: z = canvas(KS); splash(z, (KC[0] - 4, KC[1] - 5), 86, 1 - (1 - min(1, (a + DT) / 0.07)) ** 2, 41, spikes=31, ramp=DARK, squash=0.5, hollow=0.3 + max(0, (a - 0.03) / 0.2)); k = z[..., 3] > 0; im[k] = z[k]
            if a < 0.05: z = canvas(KS); splash(z, (KC[0] - 4, KC[1] - 6), (48, 62, 34)[min(2, int(a * 60 + 0.01))], 1, 45, spikes=15, squash=0.6); fill(im, z[..., 3] > 0, DARK[5])
        drops(im, t, dr, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, KC

def tear():
    """Where the great stroke went the air stands open: a ragged hole with hell behind it, its lips burning; it closes from both ends."""
    k = np.linspace(0, 1, 400); (x0, y0), (x1, y1), (x2, y2) = GREAT; bx = KC[0] + (1 - k) ** 2 * x0 + 2 * k * (1 - k) * x1 + k ** 2 * x2; by = KC[1] + (1 - k) ** 2 * y0 + 2 * k * (1 - k) * y1 + k ** 2 * y2; yy, xx = np.mgrid[0:KS[0], 0:KS[1]] + 0.5; d2 = (xx[..., None] - bx) ** 2 + (yy[..., None] - by) ** 2; i = d2.argmin(-1); tx, ty = np.gradient(bx), np.gradient(by); s = ((xx - bx[i]) * ty[i] - (yy - by[i]) * tx[i]) / np.hypot(tx, ty)[i]; u = k[i]; ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(bx), np.diff(by)))])[i]; al = np.clip(ln.astype(int), 0, 599)
    J1, J2 = noise((4, 600), 9, 91)[1] - 0.5, noise((4, 600), 4, 92)[1] - 0.5; J3, J4 = noise((4, 600), 8, 93)[1] - 0.5, noise((4, 600), 3, 94)[1] - 0.5; big, mid, fine = noise((900, 260), 10, 95), noise((900, 260), 5, 96), noise((900, 260), 3, 97); r = random.Random(3); out = []; cx = xx.astype(int) + 10
    e = [(r.uniform(0.02, 0.5), bx[j], by[j], r.uniform(-20, 20), r.uniform(-110, -20), r.uniform(0.2, 0.45)) for j in (r.randrange(30, 370) for _ in range(90))]
    for f in range(46):
        t = f * DT; im = canvas(KS); op = 1 - (1 - min(1, (t + DT) / 0.12)) ** 2; sh = np.clip((t - 0.34) / 0.30, 0, 1); W = 13.5 * np.clip(np.sin(np.pi * np.clip((u - 0.02 - 0.42 * sh) / (0.96 - 0.62 * sh), 0, 1)), 0, 1) ** 0.7 * op * (1 - sh ** 2 * 0.9); jag = np.clip(W / 5, 0, 1); hi = W * 0.9 + (J1[al] * 9 + J2[al] * 5) * jag; lo = -W * 0.9 + (J3[al] * 9 + J4[al] * 5) * jag; on = (W > 0.5)
        H = 2 + 17 * np.clip(W / 13, 0, 1); sy = np.clip((yy * 0.6).astype(int) + int(t * 150), 0, 899); n = ct(0.4 * big[sy, cx] + 0.36 * mid[sy, cx] + 0.24 * fine[sy, cx]); q = np.clip(np.where(s > hi, s - hi, lo - s), 0, None) / H; q = np.where(s > 0, q * 0.8, q * 1.25); flame(im, np.where(on & (q < 1.4), 1.16 - q - (1 - n) * (0.75 + 1.2 * q) - sh * 0.3, -1))
        inn = on & (s < hi) & (s > lo); fill(im, inn, INK); sw = ct(big[np.clip((yy * 0.8 + 300 - t * 60).astype(int), 0, 899), np.clip((xx * 0.8 + t * 50).astype(int), 0, 259)] * 0.6 + mid[np.clip((yy + 300 - t * 90).astype(int), 0, 899), cx] * 0.4, 2.0); fill(im, inn & (sw > 0.62), DARK[0]); fill(im, inn & (sw > 0.78), DARK[1]); edge = inn & ((hi - s < 1.5) | (s - lo < 1.2)); fill(im, edge, DARK[5 if t < 0.10 else 4 if t < 0.34 else 3]); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, KC

# ---- the floor ----------------------------------------------------------------------------------------------------------------
GS, GC, GX = (62, 236), (174.0, 34.0), -5.0            # GX: where the blow landed, from the feet of the enemy
def per(shape, cell, seed):
    """Value noise that comes round again: rows wrap."""
    h, w = shape; r = np.random.default_rng(seed); ny = h // cell; g = r.random((ny, w // cell + 3)); y, x = np.mgrid[0:h, 0:w] / cell; yi, xi = y.astype(int), x.astype(int); fy, fx = y - yi, x - xi; fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx); y1 = (yi + 1) % ny; yi = yi % ny
    return (g[yi, xi] * (1 - fx) + g[yi, xi + 1] * fx) * (1 - fy) + (g[y1, xi] * (1 - fx) + g[y1, xi + 1] * fx) * fy

def cracks():
    r = random.Random(23); yy, xx = np.mgrid[0:GS[0], 0:GS[1]] + 0.5; segs = []; line = [(GX, 0.0)]
    for sg, far in ((-1, 172), (1, 64)):
        x, y, pts = GX, 0.0, [(GX, 0.0)]
        while abs(x - GX) < far:
            x += sg * r.uniform(6, 14); y = float(np.clip(y + r.uniform(-4.6, 4.8), -3.5, 9)); pts.append((x, y))
        for a, b in zip(pts, pts[1:]): segs.append((a, b, 1.0 * (1 - 0.45 * abs(b[0] - GX) / far), abs(a[0] - GX) / 180, abs(b[0] - GX) / 180))
        line += pts[1:]
        for i in range(1, len(pts) - 1):
            for _ in range(r.choice((0, 1, 1, 2))):
                s2, q, k0 = r.choice((-1, 1)), pts[i], abs(pts[i][0] - GX) / 180
                for j in range(r.choice((1, 2, 3))): w = (q[0] + sg * r.uniform(4, 10), q[1] + s2 * r.uniform(1.2, 4.2)); segs.append((q, w, 0.48 - 0.14 * j, k0 + 0.03 * j, k0 + 0.03 * (j + 1))); q = w
    D, K, W = np.full(GS, 99.0), np.zeros(GS), np.zeros(GS)
    for (ax, ay), (bx, by), w, k0, k1 in segs:
        dx, dy = bx - ax, by - ay; u = np.clip(((xx - GC[0] - ax) * dx + (yy - GC[1] - ay) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot(xx - GC[0] - ax - u * dx, yy - GC[1] - ay - u * dy); m = d - w * 1.9 < D - W * 1.9; D, K, W = np.where(m, d, D), np.where(m, k0 + (k1 - k0) * u, K), np.where(m, w, W)
    line.sort(); return yy, xx, D, K, W, np.interp(xx[0] - GC[0], [p[0] for p in line], [p[1] for p in line])

def paint(im, G, t, w, heat, H, cap, P, scroll, pulse):
    """The crack at one moment: w its width, heat what glows in it, H the height of the fire column by column, cap its hottest tone."""
    yy, xx, D, K, W, main = G; on = w > 0.3; fill(im, on & (D < w + 1.0), INK); fill(im, on & (D < w * 0.95), DARK[1]); fill(im, on & (D < w * 0.70) & (pulse > 0.25), DARK[2]); fill(im, on & (D < w * 0.50) & (pulse > 0.62 - heat), DARK[3]); fill(im, on & (D < w * 0.40) & (pulse > 1.05 - heat), DARK[4]); fill(im, on & (D < w * 0.36) & (pulse > 1.55 - heat), DARK[5])
    up = GC[1] + main[None, :] - yy; h = H[None, :] + 0.01; q = np.clip(up, 0, None) / h; sy = (((yy * 0.7).astype(int) + scroll) % P[0].shape[0]); sx = xx.astype(int); n = ct(0.45 * P[0][sy, sx] + 0.55 * P[1][sy, sx]); v = np.where((h > 2.2) & (up > -0.6), 1.10 - q - (1 - n) * (0.8 + 1.3 * q), -1)
    for lo, i in ((0, 1), (0.14, 2), (0.36, 3), (0.70, 4)): fill(im, v > lo, DARK[min(i, cap)])

CL = np.clip(noise((4, 260), 10, 63)[1, :236] * 2.2 - 0.95, 0, 1)            # where flames stand
def split():
    G = cracks(); K, W = G[3], G[4]; P = (per((240, 236), 8, 61), per((240, 236), 4, 62)); r = random.Random(5); out = []; bk = np.abs(G[1][0] - GC[0] - GX) / 180; e = [(k * 0.28 + r.uniform(0, 0.6), GC[0] + GX + sg * k * 180, GC[1] + r.uniform(-2, 8), r.uniform(-10, 10), r.uniform(-100, -30), r.uniform(0.2, 0.5)) for k, sg in ((r.random(), r.choice((-1, -1, -1, 1))) for _ in range(150))]
    for f in range(66):
        t = f * DT; im = canvas(GS); a = t - K * 0.28; b = t - bk * 0.28; g = np.clip(a / 0.05, 0, 1); calm = np.clip((t - 0.45) / 0.55, 0, 1); w = W * (2.5 + 1.6 * np.exp(-a / 0.12) * (a > 0)) * g; pulse = 0.5 + 0.5 * np.sin(K * 26 - t * 11.7); heat = 1.1 * (1 - calm) + 0.25
        H = np.clip(b / 0.05, 0, 1) * ((5 + 22 * np.clip(noise((4, 260), 9, 66)[1, :236] * 1.6 - 0.3, 0, 1)) * np.exp(-np.clip(b, 0, None) / 0.30) + 7 * CL); paint(im, G, t, w, heat, H, 4, P, int(t * 90), pulse); sparks(im, t, e, DARK); out.append(im)
    return out, GC

def floor():
    G = cracks(); K, W = G[3], G[4]; N = 24; P = (per((112, 236), 8, 61), per((112, 236), 4, 62)); r = random.Random(9); out = []; E = [(r.randrange(N), GC[0] + r.uniform(-168, 56), r.uniform(-12, -5), r.randrange(8, 15)) for _ in range(13)]; ph = np.sin(np.arange(236) * 0.21) * 6
    for f in range(N):
        im = canvas(GS); z = f / N; pulse = 0.5 + 0.5 * np.sin(K * 26 - 2 * math.pi * 2 * z); H = 8.5 * CL * (0.62 + 0.38 * np.sin(2 * math.pi * z + ph)); paint(im, G, z, W * 2.5, 0.25, H, 3, P, int(round(112 * z)), pulse)
        for b, x, v, l in E:
            q = (f - b) % N
            if q < l: y = int(GC[1] + G[5][int(x)] - 1 + v * q / 4); im[max(1, y), int(x + math.sin(q + x))] = (*DARK[3 if q < l * 0.5 else 2], 255)
        out.append(im)
    return out, GC

def close():
    G = cracks(); K, W = G[3], G[4]; P = (per((240, 236), 8, 61), per((240, 236), 4, 62)); r = random.Random(4); out = []; e = [(r.uniform(0, 0.4), GC[0] + r.uniform(-168, 56), GC[1] + r.uniform(-1, 7), r.uniform(-10, 10), r.uniform(-80, -25), r.uniform(0.2, 0.45)) for _ in range(80)]
    for f in range(46):
        t = f * DT; im = canvas(GS); end = np.clip((t - 0.10 - (1 - np.clip(K, 0, 1)) * 0.26) / 0.18, 0, 1); fl = math.sin(min(1, t / 0.2) * math.pi); H = (8.5 * CL + 9 * fl) * np.clip(1 - (t - 0.12) / 0.3, 0, 1); paint(im, G, t, W * 2.5 * (1 - end), 0.25 + 1.0 * fl, H, 4, P, int(t * 90), 0.5 + 0.5 * np.sin(K * 26 - t * 11.7)); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, GC

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    o = sys.argv[1]; names = sys.argv[3].split(",") if len(sys.argv) > 3 else ["gather", "body", "cut", "tear", "split", "close"]
    with Pool(7) as p:
        J = {k: p.submit(globals()[k]) for k in names}
        for k, j in J.items(): fr, c = j.result(); write(o, "asura_ink_" + k, fr, c, 67 if k == "floor" else 1000 / 60)
