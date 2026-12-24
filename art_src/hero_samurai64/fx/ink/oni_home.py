"""Hellfire Mark on a clean target: the brand's fire comes home as an Oni mask of ink and hellfire with a solid tail of flame, strikes into the hilt and wraps him in thick fire.
  python -I oni_home.py <out root> [preview.png]   mark_ink_oni (in front), mark_ink_wrap_b / _f (behind / in front of him); all stand on the samurai's feet"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oni import *
GOLD = [(34, 8, 14), (74, 10, 18), (134, 16, 22), (196, 36, 24), (240, 100, 36), FIRE[5]]      # the burning character's colours, a step darker
DT = 1 / 60
S, F = (186, 190), (42.0, 160.0)                       # the feet
MARK, HILT = np.array([F[0] + 108.7, F[1] - 82.0]), np.array([F[0] + 7.0, F[1] - 32.0])
YY, XX = np.mgrid[0:S[0], 0:S[1]] + 0.5
MS, MC = (90, 80), (40.0, 52.0)
MASKS = [Oni(MS, MC, k, 2) for k in (0.34, 0.42, 0.50, 0.58, 0.64)]

def path():
    s = np.linspace(0, 1, 420)[:, None]
    a, b, c, d = MARK, MARK + (-20, -20), HILT + (52, -74), HILT
    p = (1 - s) ** 3 * a + 3 * (1 - s) ** 2 * s * b + 3 * (1 - s) * s ** 2 * c + s ** 3 * d
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    return p, t, float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())

def mask():
    P, T, L = path(); N = np.stack([-T[:, 1], T[:, 0]], 1); r = random.Random(4); nz = noise((80, 900), 6, 3); out = []; em = []
    for i in range(120):
        q = r.random(); k = int(q * 419); em.append((0.33 * q ** 0.8 + r.uniform(0, 0.10), P[k, 0] + r.uniform(-8, 8), P[k, 1] + r.uniform(-8, 8), r.uniform(-14, 14), r.uniform(-60, 12), r.uniform(0.15, 0.42)))
    D = ((XX[..., None] - P[:, 0]) ** 2 + (YY[..., None] - P[:, 1]) ** 2)
    for f in range(38):
        t = f * DT; im = canvas(S); z = t / 0.33; head = min(1, z) ** 1.35; size = 0.55 + 0.45 * min(1, z * 1.5)
        tail = max(0.0, head - 0.55 * min(1, z * 1.7)) if z <= 1 else 0.45 + 0.55 * min(1, (z - 1) / 0.30)
        i0, i1 = int(tail * 419), int(head * 419)
        if i1 - i0 > 4:                                # the tail: one solid mass of fire, ragged only at its rim
            k = D[..., i0:i1 + 1].argmin(-1) + i0; dx, dy = XX - P[k, 0], YY - P[k, 1]; ad = np.abs(dx * N[k, 0] + dy * N[k, 1]); over = np.abs(dx * T[k, 0] + dy * T[k, 1]); al = k / 419 * L
            u = (i1 - k) / max(1, i1 - i0); w = 15.0 * size * np.clip(1 - u, 0, 1) ** 0.75
            n = nz[np.clip(ad.astype(int), 0, 79), ((al * 1.2 + t * 230) % 900).astype(int)]; saw = np.clip(1 - ((al + ad * 0.9) % 12.0) / 12.0, 0, 1)
            top = w * (0.72 + 0.28 * n) + 6.0 * saw * n * (1 - u) ** 0.4; m = (over < 1.6) & (ad < top) & (top > 0.8); q = ad / np.maximum(top, 0.1)
            for lim, col in ((1.0, GOLD[1]), (0.90, GOLD[2]), (0.68, GOLD[3]), (0.26, GOLD[4])): fill(im, m & (q < lim), col)
            fill(im, m & (q < 0.80) & (np.abs(((al * 0.5 + ad * 1.7 + t * 90) % 17) - 8) < 1.1) & (u > 0.10), INK)              # strands of ink drawn out in it
        if z < 1.03:
            a = P[min(419, i1)]; o = MASKS[min(4, int(size * 4.99 * min(1, 0.4 + z * 0.75)))]; mk = canvas(MS)
            o.paint(mk, t, high=15, ramp=GOLD, eyes=1.7 if z > 0.25 else 1.0)
            y0, x0 = int(round(a[1] - MC[0 + 1])), int(round(a[0] - MC[0])); ys, xs = np.nonzero(mk[..., 3]); ok = (ys + y0 >= 0) & (ys + y0 < S[0]) & (xs + x0 >= 0) & (xs + x0 < S[1])
            im[ys[ok] + y0, xs[ok] + x0] = mk[ys[ok], xs[ok]]
        s = t - 0.32                                    # it strikes into the hilt
        if 0 <= s < 0.15:
            splash(im, HILT, 46, 0.45 + 0.55 * min(1, s / 0.05), 22, spikes=17, ramp=GOLD, hollow=0 if s < 0.05 else 0.75)
            if s < 0.05: z2 = canvas(S); splash(z2, HILT, 34, 1, 23, spikes=11); fill(im, z2[..., 3] > 0, GOLD[5])
        sparks(im, t, em, GOLD); out.append(im)
    return out

def wrap(front):
    """Thick fire round him: a solid wall of tongues behind, low ones in front of his legs."""
    r = random.Random(12 + front); out = []; big = noise((900, S[1]), 7, 5 + front)
    xs = np.linspace(-20, 22, 7) if front else np.linspace(-29, 31, 14)
    tg = [(x + r.uniform(-1.5, 1.5), (r.uniform(12, 21) if front else 42 + 46 * (1 - (abs(x - 1) / 33) ** 1.8) * r.uniform(0.82, 1.1)), r.uniform(5.0, 6.5) if front else r.uniform(8.0, 10.5), r.uniform(0, 6.28), r.uniform(8, 12), r.uniform(0, 0.04)) for x in xs]
    em = [(r.uniform(0, 0.4), F[0] + r.uniform(-26, 26), F[1] - r.uniform(5, 60), r.uniform(-10, 10), r.uniform(-120, -50), r.uniform(0.2, 0.45)) for _ in range(20 if front else 60)]
    for f in range(46):
        t = f * DT; im = canvas(S); val = np.full(S, -1.0); n = big[(YY.astype(int) + int(t * 160)) % 900, XX.astype(int)]
        for x, h, w, ph, sp, b in tg:
            g = 1 - (1 - min(1, max(0, t - b) / 0.10)) ** 2; die = min(1, max(0, (t - 0.32 - b * 2) / 0.34)); H = h * g * (0.88 + 0.12 * math.sin(t * sp * 2 + ph)) * (1 - 0.25 * die)
            if H < 3: continue
            base = F[1] + (4 if front else 1) - (0.004 if front else -0.002) * x * x; u = np.clip((base - YY) / H, -1, 2)
            cx = F[0] + 1 + x * (1 - 0.22 * u) + 3.0 * u * np.sin(u * 4.5 - t * sp + ph); hw = w * np.clip(1 - u, 0, 1) ** 0.62 * (1 - 0.8 * die) * np.clip((u - die) * 8 + 0.8, 0, 1)
            m = (u > die - 0.1) & (u > 0) & (u < 1) & (hw > 0.5) & (np.abs(XX - cx) < hw)
            val = np.maximum(val, np.where(m, (1 - np.abs(XX - cx) / np.maximum(hw, 0.1)) * 0.75 + 0.42 * (1 - u), -1))
        val = np.where(val > 0, val + (n - 0.5) * 0.16, val)
        for lo, col in ((-0.05, GOLD[1]), (0.17, GOLD[2]), (0.46, GOLD[3]), (0.90, GOLD[4])): fill(im, val > lo, col)
        sparks(im, t, em, GOLD); out.append(im)
    return out[1:-2]

if __name__ == "__main__":
    A, B, G = mask(), wrap(0), wrap(1); o = sys.argv[1]
    write(o, "mark_ink_oni", A, F); write(o, "mark_ink_wrap_b", B, F); write(o, "mark_ink_wrap_f", G, F)
    if len(sys.argv) > 2: preview(sys.argv[2], [[A[i] for i in (4, 9, 13, 16, 19)], [B[i] for i in (3, 9, 18, 24, 32)]], 2)
