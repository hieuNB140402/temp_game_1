"""Soulsever, in cold soul fire: he springs straight up off a burst of blue fire and draws two tenths of the steel: the light that breaks out of the mouth flares, he is
gone in it, and it is the cut: one thin stroke from there down through the enemy to the stones, that opens at the hit, blue fire climbing off all of it and the soul torn out in streamers; then he is there again. Home through the gate of hell, burning blue.
  python -I sever.py <out root> [preview.png]
  sever_ink_jump (his feet, 0.30), sever_ink_draw (the scabbard's mouth while he hangs, 0.75), sever_ink_cut / _cut_big (0.965, from the enemy's feet; big: he has lost much),
  sever_ink_soul / _soul_big (1.07, the enemy's chest), sever_ink_land (where he appears), sever_ink_gate, sever_ink_hands / _hands_f: Netherworld Step's, blue"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from step import *
import step

COLD = [(12, 16, 46), (22, 38, 104), (34, 78, 178), (74, 146, 236), (162, 218, 255), (242, 252, 255)]
step.DARK = COLD                                   # the pit, the hands and the tongues burn blue here
def flame(im, v):
    for lo, i in ((0, 1), (0.12, 2), (0.32, 3), (0.60, 4), (0.90, 5)): fill(im, v > lo, COLD[i])

def bez(p0, p1, p2, c, n=300):
    k = np.linspace(0, 1, n); return k, c[0] + (1 - k) ** 2 * p0[0] + 2 * k * (1 - k) * p1[0] + k ** 2 * p2[0], c[1] + (1 - k) ** 2 * p0[1] + 2 * k * (1 - k) * p1[1] + k ** 2 * p2[1]

def near(S, bx, by):
    yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; d2 = (xx[..., None] - bx) ** 2 + (yy[..., None] - by) ** 2; i = d2.argmin(-1); tx, ty = np.gradient(bx), np.gradient(by); L = np.hypot(tx, ty); s = ((xx - bx[i]) * ty[i] - (yy - by[i]) * tx[i]) / L[i]; ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(bx), np.diff(by)))]); return yy, xx, i / (len(bx) - 1), s, ln[i], np.sqrt(d2.min(-1))      # s > 0: the upper right side

MX, MY = -111.0, -96.0          # the mouth of the scabbard while he hangs, from the feet of the enemy
PATH = ((MX, MY), (-24.0, -68.0), (21.5, 0.0))          # from there down through him to where he lands
def cut(big_=0):
    """One thin stroke the whole way, from the flash to the stones: it is there in a twentieth of a second, opens at the hit, and blue fire climbs off all of it."""
    K = 1.35 if big_ else 1.0; HIT = 4; S, C = (170, 182), (126.0, 142.0); k, bx, by = bez(*PATH, C, 420); yy, xx, u, s, ln, dist = near(S, bx, by); LL = float(ln.max()); out = []; st, lo = noise((90, 500), 3, 8), noise((90, 400), 11, 9); N1, N2, N3 = noise((900, 300), 10, 41), noise((900, 300), 5, 42), noise((900, 300), 3, 43); F1 = noise(S, 10, 6) * 0.6 + noise(S, 4, 8) * 0.4; r = random.Random(5)
    im_ = int(np.abs(bx - C[0] + 3).argmin()); MID = (float(bx[im_]), float(by[im_])); al = np.clip(ln.astype(int), 0, 499); prof = lambda q: np.clip(q / 0.62, 0, 1) ** 0.75 * np.clip((1 - q) / 0.20, 0, 1) ** 0.6; base = 3.9 * K * prof(u); cols = np.arange(S[1]) + 0.5; ytop = np.interp(cols, bx, by, left=-1, right=-1); bc = prof(np.interp(cols, bx, np.linspace(0, 1, len(bx))))
    dr = [(r.uniform(0, 0.03), MID[0] + r.uniform(-14, 14), MID[1] + r.uniform(-16, 14), r.uniform(-170, 170), r.uniform(-190, 60), r.choice((1, 2, 2, 3)), r.uniform(0.2, 0.40)) for _ in range(int(26 * K))]; e = [(r.uniform(0.10, 0.62), bx[i], by[i], r.uniform(-14, 14), r.uniform(-110, -36), r.uniform(0.2, 0.5)) for i in (r.randrange(10, 410) for _ in range(int(130 * K)))]
    for f in range(60):
        t = f * DT; im = canvas(S); hd = min(1.01, ((f + 1) / 3) ** 1.1); o = 0.42 + 0.58 * (1 - (1 - np.clip((f - HIT + 1) / 5, 0, 1)) ** 2); tail = np.clip((t - 0.31) / 0.42, 0, 1); W = base * o * (np.clip((hd - u) / 0.35, 0, 1) ** 0.8 if f < 3 else 1); tp = np.clip(W / 2.2, 0, 1); on = (u > 0.002) & (u < 0.998) & (u < hd)
        # soul fire climbing off the upper side, all along it
        up = ytop[None, :] - yy; H = (3 + 34 * K * (0.30 + 0.70 * bc) * np.clip(lo[40, 20:20 + S[1]] * 1.9 - 0.25, 0.2, 1.3)) * np.clip((t - 0.05) / 0.16, 0, 1) ** 0.7 * (1 - 0.25 * tail) * (ytop > 0) + 0.01; q = np.clip(up, 0, None) / H; sx = np.clip((xx - np.clip(up, 0, 70) * 0.10 + 30).astype(int), 0, 299); sy = np.clip((yy * 0.5).astype(int) + int(t * 160), 0, 899); n = 0.45 * N1[sy, sx] + 0.35 * N2[sy, sx] + 0.20 * N3[sy, sx]
        v = np.where((up > -W * 1.2) & (H > 2) & on, 1.22 - q - (1 - n) * (0.70 + 1.5 * q) - tail * 1.15, -1); fill(im, (v > -0.06) & (v <= 0), INK); flame(im, v)
        rag = st[np.clip((s + 45).astype(int), 0, 89), al // 3] - 0.5; hi, lw = W * 0.8 + rag * 1.6 * tp, -W * 0.8 + rag * 2.0 * tp; eaten = F1 < tail * 1.15; core = on & (s < np.maximum(hi, 0.6)) & (s > np.minimum(lw, -0.6)) & ~eaten
        fill(im, on & (s < hi + 1.1) & (s > lw - 1.1) & ~eaten, COLD[1] if t > 0.05 else COLD[3]); opened = np.clip((f - HIT - 4) / 6, 0, 1); hot = 5 if t < 0.25 else 4 if t < 0.41 else 3
        fill(im, core, COLD[hot]); fill(im, core & (np.abs(s - (hi + lw) / 2) < (hi - lw) * 0.5 * opened - 1.0 * tp), INK); fill(im, core & (F1 < tail * 1.15 + 0.09) & (tail > 0), COLD[3])
        if HIT <= f < HIT + 12: z = canvas(S); splash(z, MID, 46 * K, 1 - (1 - min(1, (f - HIT + 1) / 4)) ** 2, 33, spikes=19, ramp=COLD, squash=0.9, hollow=0.22 + max(0, (f - HIT - 3) / 9)); kk = (z[..., 3] > 0) & (im[..., 3] == 0); im[kk] = z[kk]
        if HIT <= f < HIT + 3: z = canvas(S); splash(z, MID, (22, 30, 16)[f - HIT] * K, 1, 63, spikes=12); fill(im, z[..., 3] > 0, COLD[5])
        if f > HIT: drops(im, t - HIT * DT, dr, COLD)
        sparks(im, t, e, COLD); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def soul(big_=0):
    """Streamers of soul: a head of cold flame with a long tail still hanging in the cut; it stretches, comes loose and goes up."""
    K = 1.2 if big_ else 1.0; S, C = (int(236 * K), int(140 * K)), (70.0 * K, 178.0 * K); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; out = []; N2, N3 = noise((900, 200), 5, 52), noise((900, 200), 3, 53); L = [(-34, -32, 0.00, 1.0, 0.0, -8), (-10, -14, 0.05, 1.15, 2.1, 6), (8, 8, 0.11, 0.85, 4.0, 15)] + ([(-34, -52, 0.09, 0.8, 1.2, -16), (10, 4, 0.17, 0.95, 5.2, -2)] if big_ else [])
    for f in range(54):
        t = f * DT; im = canvas(S)
        for x0, y0, t0, k, ph, drift in L:
            a = t - t0
            if a <= 0: continue
            rise = 118 * K * (1 - (1 - min(1, a / 0.62)) ** 1.9); loose = np.clip((a - 0.24) / 0.40, 0, 1) ** 1.2; die = np.clip((a - 0.40) / 0.26, 0, 1)
            if die >= 1: continue
            top, bot = rise, max(rise - 58 * k * K, 0) * 0 + (rise + 14) * loose; ln = max(top - bot, 1.0); up = C[1] + y0 * K - yy; q = np.clip((up - bot) / ln, -0.2, 1.25); hx = C[0] + x0 * K + drift * (up / (118 * K)) + (4.6 * np.sin(up / 14 - t * 13 + ph) + 1.6 * np.sin(up / 5 - t * 21 + ph)) * np.clip(up / 26, 0, 1); w = 8.2 * k * K * np.clip(q / 0.35, 0, 1) ** 0.8 * np.clip((1.12 - q) / 0.75, 0, 1) ** 0.75 * min(1, a / 0.08); sy = np.clip((yy * 0.6).astype(int) + int(t * 150), 0, 899); sx = np.clip((xx - hx + 100).astype(int), 0, 199); n = 0.6 * N2[sy, sx] + 0.4 * N3[sy, sx]
            v = np.where((q > 0) & (q < 1.12) & (w > 0.4), 1.42 - np.abs(xx - hx) / np.maximum(w, 0.3) - (1 - n) * (1.15 + 0.5 * np.clip(q, 0, 1)) - die * 1.2, -1); fill(im, (v > -0.12) & (v <= 0), INK); flame(im, v)
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def ground(k, seed, life):
    """Soul fire thrown up off the stones under his feet, with a flat ring of ink."""
    S, C = (int(82 * k) + 14, int(150 * k)), (75.0 * k, 70.0 * k + 6); r = random.Random(seed); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; N1, N2, N3 = noise((700, S[1]), 12, seed), noise((700, S[1]), 6, seed + 1), noise((700, S[1]), 3, seed + 2); lo = noise((200, S[1] + 60), 8, seed + 3); out = []; e = [(r.uniform(0, 0.16), C[0] + r.uniform(-44, 44) * k, C[1] - r.uniform(0, 5), r.uniform(-60, 60), r.uniform(-190, -60), r.uniform(0.16, 0.4)) for _ in range(int(60 * k))]
    for f in range(int(life * 60)):
        t = f * DT; im = canvas(S); g = 1 - (1 - min(1, (f + 1) / 5)) ** 2; die = np.clip((t - 0.07) / (life - 0.09), 0, 1); W = (30 + 26 * g) * k; d = np.abs(xx - C[0]) / W
        z = canvas(S); splash(z, C, 62 * k, g, seed, spikes=26, ramp=COLD, squash=0.17, hollow=0.3 + f / 14); m = z[..., 3] > 0; im[m] = z[m]
        H = (5 + 74 * k * g * np.clip(1 - d ** 2, 0, 1) ** 0.6 * np.clip(lo[60 + int(t * 90), None, 30:30 + S[1]] * 2.0 - 0.35, 0.28, 1.25)) * (1 - 0.6 * die); up = C[1] + 4.5 * k * np.sqrt(np.clip(1 - d ** 2, 0, 1)) + 2.5 * (lo[5, 30:30 + S[1]] - 0.5) - yy; q = np.clip(up, 0, None) / H; sy = np.clip((yy * 0.42).astype(int) + int(t * 150), 0, 699); X = np.clip((xx + 3 * np.sin(yy / 9 + t * 14)).astype(int), 0, S[1] - 1); n = 0.45 * N1[sy, X] + 0.35 * N2[sy, X] + 0.20 * N3[sy, X]
        v = np.where((up > 0) & (d < 1), 1.22 - q - (1 - n) * (0.80 + 1.7 * q) - die * 1.25 - 0.62 * np.exp(-up / 3.2), -1); fill(im, (v > -0.06) & (v <= 0), INK); flame(im, v)
        sparks(im, t, e, COLD); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def line(im, a, b, col):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for q in np.linspace(0, 1, n + 1):
        x, y = int(a[0] + (b[0] - a[0]) * q), int(a[1] + (b[1] - a[1]) * q)
        if 0 <= y < im.shape[0] and 0 <= x < im.shape[1]: im[y, x] = (*col, 255)

T0 = 0.215                      # the light lets go: he is the cut
def draw():
    """The bared steel at the mouth of the scabbard, the light that breaks out of it, and the star that swallows him; from the mouth."""
    S, C = (80, 124), (62.0, 40.0); Y, X = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, Y = X - C[0], Y - C[1]; ca, sa = 0.95, 0.31; U, V = X * ca + Y * sa, -X * sa + Y * ca; out = []
    for f in range(18):
        t = f * DT; im = canvas(S); out_ = np.clip(t / 0.10, 0, 1); g = np.clip((t - 0.09) / 0.05, 0, 1); fl = np.clip((t - 0.135) / 0.08, 0, 1) ** 1.6; off = np.clip((t - T0) / 0.07, 0, 1); k = (1 - off) ** 1.3
        if off < 1:
            for R_, W_, c in ((1.0, 1.0, COLD[2]), (0.86, 0.72, COLD[3]), (0.74, 0.48, COLD[4]), (0.62, 0.30, COLD[5])):
                a1, a2, b1 = (7 * g + 48 * fl) * R_ * k + 0.6, (4 * g + 22 * fl) * R_ * k + 0.6, (1.6 * g + 4.6 * fl) * W_ * k + 0.35
                fill(im, (np.abs(V) < b1 * np.clip(1 - np.abs(U) / a1, 0, 1) ** 1.5) | (np.abs(U) < b1 * np.clip(1 - np.abs(V) / a2, 0, 1) ** 1.5) | (np.hypot(X, Y) < (1.8 * g + 8 * fl) * W_ * k), c)
            if t < T0:                                 # the bared steel, a hand's breadth between the mouth and the guard
                x0, x1 = -2.6, -2.6 + 6.5 * out_; fill(im, (X > x0 - 1) & (X < x1 + 1) & (np.abs(Y) < 2.1), COLD[1] if t < 0.09 else COLD[3]); fill(im, (X > x0) & (X < x1) & (np.abs(Y) < 1.1), COLD[5]); r = random.Random(f // 2)
                for j in range(7 if t > 0.09 else 0): th = r.uniform(0, 6.28); d0 = 5 + 20 * fl * r.random() + r.uniform(0, 5); d1 = d0 + 3 + 9 * fl; line(im, (C[0] + math.cos(th) * d0, C[1] + math.sin(th) * d0), (C[0] + math.cos(th) * d1, C[1] + math.sin(th) * d1), COLD[4 + j % 2])
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

if __name__ == "__main__":
    o = sys.argv[1]
    R = {"cut_big": cut(1), "cut": cut(), "soul_big": soul(1), "soul": soul(), "jump": ground(0.8, 4, 0.36), "land": ground(0.9, 9, 0.42), "draw": draw(), "gate": gate(), "hands": hands(0), "hands_f": hands(1)}
    for k, (fr, c) in R.items(): write(o, "sever_ink_" + k, fr, c)
    if len(sys.argv) > 2: g = lambda k, *i: [R[k][0][j] for j in i if j < len(R[k][0])]; preview(sys.argv[2], [g("jump", 1, 4, 9, 15), g("draw", 5, 11, 13), g("cut", 2, 5), g("cut", 9, 14), g("cut", 22, 34), g("land", 1, 4, 9, 15), g("gate", 4, 10) + g("hands", 9, 13) + g("hands_f", 9)], 2)
