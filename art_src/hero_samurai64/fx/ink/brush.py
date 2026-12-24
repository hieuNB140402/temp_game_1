"""One thin brush stroke of a sword (shared by Twin Slash and Crimson Chain Slash): ink with a white-hot leading edge, a rag of dark fire torn off its back, eaten away from where it began."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from step import *

def flame(im, v, ramp):
    for lo, i in ((0, 1), (0.11, 2), (0.30, 3), (0.57, 4), (0.86, 5)): fill(im, v > lo, ramp[i])

def slash(S, C, P, w, side=1, hit=None, fl=12.0, sweep=3, hold=0.08, fade=0.20, burst=22, seed=5, ramp=DARK, peak=0.62, n_e=46):
    """P: start, bend, end from C; side: which side leads (1 = up / right of the way it runs); hit: how far along (0..1) it lands on the enemy; fl: the height of the fire."""
    k = np.linspace(0, 1, 300); (x0, y0), (x1, y1), (x2, y2) = P; bx = C[0] + (1 - k) ** 2 * x0 + 2 * k * (1 - k) * x1 + k ** 2 * x2; by = C[1] + (1 - k) ** 2 * y0 + 2 * k * (1 - k) * y1 + k ** 2 * y2
    yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; d2 = (xx[..., None] - bx) ** 2 + (yy[..., None] - by) ** 2; i = d2.argmin(-1); tx, ty = np.gradient(bx), np.gradient(by); L = np.hypot(tx, ty); s = side * ((xx - bx[i]) * ty[i] - (yy - by[i]) * tx[i]) / L[i]; u = k[i]; ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(bx), np.diff(by)))])[i]; dist = np.sqrt(d2.min(-1))
    st, lo = noise((60, 500), 3, seed), noise((60, 500), 13, seed + 1); big, mid, fine = noise((700, 500), 9, seed + 2), noise((700, 500), 5, seed + 3), noise((700, 500), 3, seed + 4); F1 = noise(S, 8, seed + 5) * 0.6 + noise(S, 3, seed + 6) * 0.4; r = random.Random(seed); al = np.clip(ln.astype(int), 0, 499); out = []
    W0 = w * np.clip(u / peak, 0, 1) ** 0.8 * np.clip((1 - u) / (1 - peak), 0, 1) ** 0.55; h_ = int((hit if hit is not None else 0.8) * 299); HX = (float(bx[h_]), float(by[h_])); e = [(r.uniform(0.02, 0.24), bx[j], by[j], r.uniform(-22, 22), r.uniform(-120, -30), r.uniform(0.15, 0.36)) for j in (r.randrange(30, 295) for _ in range(n_e))]; dr = [(sweep * DT, HX[0] + r.uniform(-5, 5), HX[1] + r.uniform(-7, 7), r.uniform(-60, 170), r.uniform(-150, 40), r.choice((1, 1, 2)), r.uniform(0.14, 0.30)) for _ in range(int(burst * 0.7))]
    for f in range(int((hold + fade + 0.16) * 60) + 4):
        t = f * DT; im = canvas(S); hd = min(1.02, ((f + 1) / sweep) ** 0.9); tail = np.clip((t - hold) / fade, 0, 1); gone = np.clip(tail * 1.35 - u * 0.35, 0, 1); W = W0 * np.clip((hd - u) / 0.16, 0, 1) ** 0.6 if f < sweep - 1 else W0; W = W * (1 - 0.35 * tail); on = (u < hd) & (u > 0.003) & (u < 0.997) & (W > 0.25); tp = np.clip(W / 2.0, 0, 1)
        if fl > 0:
            sy = np.clip((ln * 0.6 + 260 - t * 200).astype(int), 0, 699); sx = np.clip((s + 250 + t * 150).astype(int), 0, 499); n = 0.42 * big[sy, sx] + 0.36 * mid[sy, sx] + 0.22 * fine[sy, sx]; H = (1.5 + fl * np.clip(W0 / w, 0, 1) * np.clip(lo[30, al] * 2.0 - 0.35, 0.15, 1.3)) * np.clip((t + 0.01) / 0.07, 0, 1) * (1 - 0.3 * tail) + 0.01; q = np.clip(-(s + W * 0.4), 0, None) / H
            v = np.where(on & (s < W * 0.2) & (dist < fl * 1.5 + w), 1.22 - q - (1 - n) * (0.75 + 1.3 * q) - gone * 1.6, -1); fill(im, (v > -0.07) & (v <= 0), INK); flame(im, v, ramp)
        eaten = F1 < gone * 1.2; o = W * 0.55 + (lo[10, al] - 0.5) * 0.8 * tp; b = -W * (0.95 + 0.8 * (st[np.clip((s + 30).astype(int), 0, 59), al // 3] - 0.5)); ink = on & (s < np.maximum(o, 0.5)) & (s > np.minimum(b, -0.5)) & ~eaten; fill(im, ink, INK); fill(im, ink & (st[np.clip((s * 1.6 + 30).astype(int), 0, 59), al // 5] > 0.70), ramp[0]); fill(im, ink & (F1 < gone * 1.2 + 0.12) & (gone > 0), ramp[3])
        hot = 5 if t < hold + 0.02 else 4 if t < hold + 0.09 else 3; fill(im, on & (s < o + 1.9 * tp) & (s >= o) & ~eaten & (t < hold + 0.05), ramp[max(2, hot - 2)]); fill(im, on & (s < o + 0.9 * tp) & (s > o - 0.95 * tp) & ~eaten, ramp[hot])
        if f < sweep + 1: fill(im, on & (s < o + 1.0 * tp) & (s > -W * (0.8 if f < sweep else 0.3)), ramp[5])
        if hit is not None and burst and sweep - 1 <= f < sweep + 9: z = canvas(S); g = f - sweep + 1; splash(z, HX, burst, 1 - (1 - min(1, (g + 1) / 3)) ** 2, seed + 9, spikes=13, ramp=ramp, squash=0.8, hollow=0.2 + max(0, (g - 2) / 7)); kk = (z[..., 3] > 0) & (im[..., 3] == 0); im[kk] = z[kk]
        if hit is not None and burst and sweep - 1 <= f < sweep + 2: z = canvas(S); splash(z, HX, burst * (0.6, 0.75, 0.4)[f - sweep + 1], 1, seed + 20, spikes=8); fill(im, z[..., 3] > 0, ramp[5])
        if hit is not None: drops(im, t, dr, ramp)
        sparks(im, t, e, ramp); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C
