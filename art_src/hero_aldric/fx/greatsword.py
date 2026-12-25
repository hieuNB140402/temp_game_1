"""The giant's own sword (story round; the owner asked for more detail): worked out pixel by pixel in the sword's own axes, so every edge and letter is clean at any
angle. draw(shape, pommel, point, ...) -> h x w x 4. u runs from the pommel (0) to the point (L), v across it, positive on the side that faces the light."""
import math

import numpy as np

INK = (14, 12, 20)
ST = np.array(((30, 31, 42), (56, 59, 74), (84, 89, 105), (116, 122, 138), (152, 159, 173), (190, 197, 208), (228, 233, 238)), float)      # steel
BZ = np.array(((46, 28, 28), (84, 52, 42), (126, 80, 56), (172, 116, 76), (214, 160, 106), (246, 210, 156)), float)                          # bronze
LE = np.array(((30, 20, 24), (58, 36, 36), (86, 54, 48), (116, 78, 64)), float)                                                              # leather
NAMES = ["#.#.#", "#####", "..#..", "", "####.", "#.#.#", "", "#####", "#...#", "", "..###", "###..", "", "#.###", "#.#.#", "###.#", "", "#####", "..#..", "", "#..##", "##..#", "", "#####", "#.#..", "", "###..", "..###", "",
         "#####", "#...#", "#...#", "", "..#..", "#####", "", "##.##", "..#..", "", "#.#.#", "#####"]                                                             # strokes of their names, one row a step along the blade
U1, U2, U3 = 13.0, 39.0, 48.0                                                                          # pommel | grip | guard | blade


def draw(shape, p0, p1, seed=5):
    H, W = shape; r = np.random.default_rng(seed); L = float(np.hypot(*(np.subtract(p1, p0)))); d = np.subtract(p1, p0) / L; n = np.array((d[1], -d[0])); n = -n if n @ (-0.35, -0.94) < 0 else n
    Y, X = np.mgrid[0:H, 0:W].astype(float); X += 0.5 - p0[0]; Y += 0.5 - p0[1]; u = X * d[0] + Y * d[1]; v = X * n[0] + Y * n[1]; a = np.abs(v); rgb = np.zeros((H, W, 3)); on = np.zeros((H, W), bool)

    def put(m, c): rgb[m] = c[m] if isinstance(c, np.ndarray) and c.ndim == 3 else c; on[m] = True

    def ramp(R, k): return R[np.clip(k, 0, len(R) - 1).astype(int)]
    # ---- the blade: edges ground bright, a flat, a deep groove with their names in it, forged bands, nicks
    k = np.clip((u - U3) / (L - U3), 0, 1); half = 12.6 * (1 - 0.18 * k) * np.where(k < 0.83, 1.0, np.clip((1 - k) / 0.17, 0, 1) ** 0.78); nick = np.zeros_like(u)
    for _ in range(9): c, w, s, q = r.uniform(U3 + 16, L - 16), r.uniform(1.2, 2.6), r.choice((-1, 1)), r.uniform(1.2, 2.6); nick += q * (np.abs(u - c) < w) * (1 - np.abs(u - c) / (w + 0.6)) * (v * s > 0)
    half = half - nick; B = (u > U3 - 3) & (u < L) & (a <= half); rel = a / np.maximum(half + nick, 0.1); lit = v > 0
    tone = np.where(lit, 4.0, 2.0) + 0.75 * np.sin(u * 0.34 + 1.7 * np.sin(v * 0.55 + u * 0.06)) * (rel < 0.78)                                       # the bands of the forging
    tone = np.where(rel > 0.74, np.where(lit, 6.0, 3.6), tone); tone = np.where((rel > 0.70) & (rel <= 0.78), np.where(lit, 3.0, 1.0), tone); tone += (nick > 0.3) * 1.2
    groove = (a < 3.6) & (u > U3 + 13) & (k < 0.76); tone = np.where(groove, np.where(v > 2.3, 0.4, np.where(v < -2.3, 4.6, 1.3)), tone); ridge = (k >= 0.76) & (a < 0.8); tone = np.where(ridge, 5.6, tone)
    for _ in range(12): c, q, s, w = r.uniform(U3 + 12, L - 12), r.uniform(0.25, 0.7) * 12, r.choice((-1, 1)), r.uniform(5, 13); m = (np.abs((v - s * q) - 0.22 * (u - c)) < 0.55) & (np.abs(u - c) < w / 2) & ~groove; tone = np.where(m, tone + s * -1.2, tone)      # cuts of old fights
    put(B, ramp(ST, np.round(tone)))
    row = np.floor((u - U3 - 17) / 1.45).astype(int); col = np.floor((v + 2.5)).astype(int); ok = B & groove & (row >= 0) & (row < len(NAMES)) & (col >= 0) & (col < 5); T = np.array([[ch == "#" for ch in s.ljust(5, ".")] for s in NAMES]); m = np.zeros_like(ok); m[ok] = T[row[ok], col[ok]]; put(m, (206, 192, 210))
    ric = B & (u < U3 + 11); band = (np.floor(u - U3).astype(int) % 4 == 0); put(ric, ramp(LE, np.where(band, 0, np.where(v > 5, 3, np.where(v > -4, 2, 1)))))                 # leather above the guard, for the second hand
    c = u - (U3 + 12.5); lug = (np.abs(c) < 2.6) & (a < 12.6 + 4.6 - np.abs(c) * 1.1) & (a > 8); put(lug, ramp(ST, np.where(lit, 5, 2) - (np.abs(c) > 1.6)))                      # parrying lugs
    # ---- the grip: leather over cord, wire wound along it
    hg = 3.7 + 1.0 * np.exp(-((u - (U1 + U2) / 2) / 5.0) ** 2); G = (u > U1 - 3) & (u < U2 + 2) & (a <= hg); w = np.floor(u + v * 0.7).astype(int) % 5; put(G, ramp(LE, np.where(w == 0, 0, np.where(v > 1.4, 3, np.where(v > -1.4, 2, 1))))); put(G & (w == 2) & (v > -1), BZ[4])
    for c in (U1 + 1.5, (U1 + U2) / 2, U2 - 0.5): m = (np.abs(u - c) < 1.3) & (a <= hg + 0.9); put(m, ramp(BZ, np.where(v > 1.5, 5, np.where(v > -1.5, 3, 1))))
    # ---- the guard: two arms bent toward the blade, carved, ending in leaves
    e = a / 21.0; mid = U2 + 4.4 + 5.2 * e ** 2.2; th = 3.9 - 1.5 * e + 2.3 * np.exp(-((a - 18.2) / 2.0) ** 2); g = u - mid; GU = (a <= 21.4) & (np.abs(g) <= th); t = np.where(g < -th * 0.35, 4, np.where(g < th * 0.3, 3, 2)) + np.where(lit, 0, -1); t = np.where((np.floor(a).astype(int) % 5 == 2) & (a < 16) & (a > 7), t - 2, t); t = np.where((np.abs(a - 18.2) < 0.7), 5, t); put(GU, ramp(BZ, t))
    q = np.hypot(u - (U2 + 4.6), v); M = q <= 7.0; arm = ((np.abs(v) < 1.1) & (np.abs(u - U2 - 4.6) < 4.4)) | ((np.abs(u - U2 - 3.6) < 1.1) & (a < 3.6)); put(M, ramp(BZ, np.where(q > 5.6, np.where(v > 0, 5, 2), 0))); put(M & (q > 5.0) & (q <= 5.6), INK); put(M & arm & (q < 5), (232, 206, 170))   # the order's cross
    # ---- the pommel: a wheel, its rim beaded, a violet stone in it
    q = np.hypot(u - 6.8, v); P = q <= 7.0; an = np.floor(np.degrees(np.arctan2(v, u - 6.8)) / 30).astype(int); put(P, ramp(BZ, np.where(q > 5.2, np.where(an % 2 == 0, 3, 1) + (v > 0), np.where(v > 1, 4, 2)))); put(q < 3.4, INK); put(q < 2.6, (118, 88, 134)); put((q < 2.6) & (v > 0.6), (190, 168, 204))
    o = np.pad(on, 1); edge = ~on & (o[:-2, 1:-1] | o[2:, 1:-1] | o[1:-1, :-2] | o[1:-1, 2:]); rgb[edge] = INK; on |= edge
    for a0, a1 in ((U2 - 0.8, U2 + 0.2),): m = on & (u > a0) & (u < a1) & (a < 3.6); rgb[m] = INK
    return np.concatenate([np.clip(rgb, 0, 255).astype(np.uint8), (on * 255).astype(np.uint8)[..., None]], 2)


def like(old, longer=15.0):
    """The same place, angle and length as an old picture of a sword (h x w x 4): the wide guard tells which end is the pommel."""
    y, x = np.nonzero(old[..., 3]); Q = np.stack([x, y], 1) + 0.5; c = Q.mean(0); _, e = np.linalg.eigh(np.cov((Q - c).T)); d, n = e[:, 1], e[:, 0]; q, w = (Q - c) @ d, (Q - c) @ n; far = q[np.abs(w - np.median(w)) > np.abs(w - np.median(w)).max() - 3].mean(); off = np.median(w[np.abs(q - far) > 14]) if (np.abs(q - far) > 14).any() else 0
    a, b = c + d * q.min() + n * off, c + d * q.max() + n * off
    a, b = (a, b) if far - q.min() < q.max() - far else (b, a); return draw(old.shape[:2], a, b + (b - a) / np.hypot(*(b - a)) * longer)


if __name__ == "__main__":
    from PIL import Image
    import sys
    Z = np.load("giant.npz"); ims = [Image.fromarray(like(Z["blade"][k])) for k in (1, 9, 16)]; o = Image.new("RGB", (900, 1500), (70, 74, 84)); y = 0
    for m in ims: b = m.getbbox(); m = m.crop(b); m = m.resize((m.width * 5, m.height * 5), 0) if m.width > m.height else m.rotate(-90, expand=True).resize((m.height * 5, m.width * 5), 0); o.paste(m, (10, y + 5), m); y += m.height + 10
    o.save(sys.argv[1])
