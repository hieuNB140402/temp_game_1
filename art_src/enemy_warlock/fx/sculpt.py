"""Clay: a body sculpted from overlapping muscles and bones instead of drawn as strokes. Every blob is an ellipsoid with a height; the nearest one wins, its slope gives one of
5 flat tones, a fold is drawn where one muscle passes over another, and the skin (mottling, red cracks) sticks to the blob it is on."""
import numpy as np
from soulfire import *  # noqa: F401,F403

SKIN = [(11, 9, 20), (23, 19, 36), (42, 35, 60), (66, 58, 92), (98, 92, 134)]
RAMS = [(40, 40, 58), (80, 84, 108), (120, 127, 154), (174, 182, 206), (238, 244, 250)]
PLATE = [(24, 22, 36), (52, 50, 72), (86, 86, 114), (128, 130, 160), (184, 190, 214)]
RIM = (44, 90, 130)          # the cold light of the dead (Task 20.182; it was neon blue)
SK = Noise(97, 32, 32)
LIGHT = np.array([-0.52, -0.70, 0.49])


class Part(Frame):
    """A window on a frame: the same drawing calls, only the pixels near the thing are touched."""
    def __init__(self, f, x0, y0, x1, y1, blank=False):
        h, w = f.x.shape; ox, oy = int(f.x[0, 0]), int(f.y[0, 0]); q = slice(max(0, int(y0) - oy), max(0, min(h, int(y1) - oy + 1))), slice(max(0, int(x0) - ox), max(0, min(w, int(x1) - ox + 1))); self.x, self.y, self.q = f.x[q], f.y[q], q; self.a = np.zeros_like(f.a[q]) if blank else f.a[q]


class Clay:
    def __init__(self, f):
        self.f = f; s = f.x.shape; self.z = np.full(s, -1e9); self.t = np.zeros(s); self.r = np.zeros(s); self.u = np.zeros(s); self.v = np.zeros(s); self.id = np.full(s, -1); self.mat = np.zeros(s, int); self.hot = np.zeros(s, bool); self.n = 0

    def blob(self, x, y, a, b, ang=0.0, z=0.0, h=None, mat=0, hot=False, lift=0.0, sides=6, bevel=0.62):
        """A chipped block: an uneven polygon with flat bevelled sides, not a ball."""
        R = 1.45 * max(a, b); f = Part(self.f, x - R, y - R, x + R, y + R); S = f.q; q = math.radians(ang); c, s = math.cos(q), math.sin(q); dx, dy = f.x - x, f.y - y; u, v = (dx * c + dy * s) / a, (-dx * s + dy * c) / b; self.n += 1; rg = np.random.default_rng(self.n * 7 + sides); d = np.full(f.x.shape, -9.0); nu = np.zeros_like(d); nv = np.zeros_like(d)
        if f.x.size == 0: return
        near = (np.abs(u) < 1.4) & (np.abs(v) < 1.4)
        if not near.any(): return
        for i in range(sides):
            w = 2 * math.pi * (i + rg.uniform(-0.28, 0.28)) / sides + 0.4; cu, cv = math.cos(w), math.sin(w); e = (u * cu + v * cv) / rg.uniform(0.80, 1.0); m = e > d; d[m] = e[m]; nu[m] = cu; nv[m] = cv
        d = d + (SK.at(u * a / 1.7 + self.n * 3.1, v * b / 1.7 + self.n) - 0.5) * min(0.34, 1.5 / min(a, b)); m = near & (d < 1); h = h or min(a, b); k = np.clip((1 - d) / bevel, 0, 1); zz = z + h * k; m &= zz > self.z[S]; top = k >= 1
        nu, nv, nz = np.where(top, 0, nu * 0.95 / a * min(a, b)), np.where(top, 0, nv * 0.95 / b * min(a, b)), np.where(top, 1.0, 0.42); L = np.sqrt(nu ** 2 + nv ** 2 + nz ** 2) + 1e-9; nx, ny, nz = (nu * c - nv * s) / L, (nu * s + nv * c) / L, nz / L
        self.z[S][m] = zz[m]; self.t[S][m] = (nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2])[m] + lift; self.r[S][m] = (nx * 0.86 + ny * 0.40)[m]; self.u[S][m] = (u * a)[m]; self.v[S][m] = (v * b)[m]; self.id[S][m] = self.n; self.mat[S][m] = mat; self.hot[S][m] = hot

    def bone(self, p, q, parts, z=0.0, hot=False):
        """Muscles along p -> q: (where 0..1, sideways, half length as a share of the bone, half width, height)."""
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx)); nx, ny = -dy / L, dx / L
        for u, o, l, w, up in parts: self.blob(p[0] + dx * u + nx * o, p[1] + dy * u + ny * o, max(l * L, w), w, a, z + up, hot=hot)

    def horn(self, pts, w, z=0.0, step=2.6, tip=0.7):
        """A ridged horn: rings that swell and pinch, thinner to the tip."""
        P = [np.array(p, float) for p in pts]; seg = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]; T = sum(seg); n = max(4, int(T / step))
        for i in range(n):
            d = T * i / (n - 1); j = 0
            while j < len(seg) - 1 and d > seg[j]: d -= seg[j]; j += 1
            e = (P[j + 1] - P[j]) / max(1e-6, seg[j]); c = P[j] + e * d; k = 1 - i / (n - 1); r = (tip + (w / 2 - tip) * k ** 0.8) * (1.05 if i % 2 == 0 and k > 0.18 else 0.96); self.blob(c[0], c[1], max(step * 1.7, r * 1.1), r, math.degrees(math.atan2(e[1], e[0])), z + i * 0.02 + (0.75 if i % 2 == 0 else 0), h=r, mat=1, sides=5, bevel=0.8)

    def render(self, rim=True, ink=INK):
        f = self.f; on = self.id >= 0
        if not on.any(): return
        o = np.zeros_like(on); o[1:] |= on[:-1]; o[:-1] |= on[1:]; o[:, 1:] |= on[:, :-1]; o[:, :-1] |= on[:, 1:]; f.put(o & ~on, ink)
        n1 = SK.at(self.u / 2.6 + self.id * 3.7, self.v / 2.2 + self.id * 1.9); t = self.t + (n1 - 0.5) * np.where(self.mat == 0, 0.30, 0.16); lv = np.digitize(t, (0.02, 0.34, 0.64, 0.87))
        fold = np.zeros_like(on)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): z2, i2 = np.roll(self.z, sh, ax), np.roll(self.id, sh, ax); fold |= on & (i2 != self.id) & (i2 >= 0) & (z2 - self.z > np.where(self.mat == 0, 1.1, 0.55))
        lv = np.where(fold, np.maximum(0, lv - 2), lv)
        for mt, ramp in ((0, SKIN), (1, RAMS), (2, PLATE)):
            for i, col in enumerate(ramp): f.put(on & (self.mat == mt) & (lv == i), col)
        if rim: edge = on & ((np.roll(on, -1, 1) == 0) | (np.roll(on, -1, 0) == 0)); f.put(edge & (self.r > 0.55), RIM)


def vein(f, pts, w=1.0, seed=0, glow=True, over=False):
    """A glowing crack in the skin through pts, jagged, with short side cracks; it only shows on skin."""
    r = np.random.default_rng(seed); m = np.zeros(f.x.shape, bool)
    for col in SKIN: m |= (f.a[..., 0] == col[0]) & (f.a[..., 1] == col[1]) & (f.a[..., 2] == col[2]) & (f.a[..., 3] > 0)
    if over: m = f.a[..., 3] > 0
    g = Frame(f.x.shape[1], f.x.shape[0]); path = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 4)); L = math.hypot(x1 - x0, y1 - y0) + 1e-6
        for i in range(1, n + 1): o = r.uniform(-1.6, 1.6) if i < n else 0; path.append((x0 + (x1 - x0) * i / n - (y1 - y0) / L * o, y0 + (y1 - y0) * i / n + (x1 - x0) / L * o))
    side = [(q, (q[0] + r.uniform(-4, 4), q[1] + r.uniform(-4, 4))) for q in path[1:-1:2]]
    for a, b in side: g.line(*a, *b, 1.1, 0.8, RED_D)
    for a, b in zip(path, path[1:]): g.line(*a, *b, w + 0.9, w + 0.9, RED_D)
    for a, b in list(zip(path, path[1:]))[:-1]: g.line(*a, *b, w, w, RED)
    if glow:
        for a, b in list(zip(path, path[1:]))[1:-1:3]: g.line(*a, *b, 0.8, 0.8, RED_H)
    on = m & (g.a[..., 3] > 0) & ~((f.a[..., 0] == INK[0]) & (f.a[..., 1] == INK[1]) & (g.a[..., 0] == RED_D[0])); f.a[on] = g.a[on]


def plate(f, pts, ridge=None, mat=PLATE, notch=0):
    """One shard of carapace: a jagged polygon, split by its ridge into a lit side and a dark side. pts clockwise; ridge = (point, point), default first corner -> the middle of the far side."""
    P = [tuple(p) for p in pts]; n = len(P); f = Part(f, min(p[0] for p in P) - 3, min(p[1] for p in P) - 3, max(p[0] for p in P) + 3, max(p[1] for p in P) + 3)
    if f.x.size == 0: return
    mask = lambda grow: _poly(f, P, grow); m = mask(0.0); f.put(mask(1.0), INK); a, b = ridge or (P[0], P[n // 2]); side = (b[0] - a[0]) * (f.y - a[1]) - (b[1] - a[1]) * (f.x - a[0]); up = (b[0] - a[0]) * -100 >= 0
    lit = (side > 0) if (b[0] - a[0]) < 0 else (side < 0); g = SK.at(f.x / 2.3 + notch * 3.0 - a[0] / 2.3, f.y / 2.0 - a[1] / 2.0); f.put(m & ~lit, mat[1]); f.put(m & ~lit & (g < 0.36), mat[0]); f.put(m & lit, mat[2]); f.put(m & lit & (g > 0.55), mat[3])
    for q, w in zip(P, P[1:] + P[:1]):
        if (q[1] + w[1]) / 2 < (a[1] + b[1]) / 2 + 0.5 and w[0] != q[0]: e = Part(f, -999, -999, 9999, 9999, True); e.line(*q, *w, 1.6, 1.4, (1, 1, 1)); f.put(m & (e.a[..., 3] > 0), mat[4])


def _poly(f, P, grow):
    inside = np.zeros(f.x.shape, bool); n = len(P)
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]; c = ((y0 > f.y) != (y1 > f.y)); inside ^= c & (f.x < (x1 - x0) * (f.y - y0) / ((y1 - y0) if y1 != y0 else 1e-9) + x0)
    if grow: o = inside.copy(); o[1:] |= inside[:-1]; o[:-1] |= inside[1:]; o[:, 1:] |= inside[:, :-1]; o[:, :-1] |= inside[:, 1:]; return o
    return inside


def rag(f, x, y, L, w, ang, sway=0.0, col=(20, 17, 32)):
    """A strip of torn hide hanging from (x, y)."""
    a = math.radians(ang); t = (x + L * math.cos(a) + sway, y + L * math.sin(a)); nx, ny = -math.sin(a) * w / 2, math.cos(a) * w / 2; m = (x + (t[0] - x) * 0.55 + nx * 0.5, y + (t[1] - y) * 0.55 + ny * 0.5); k = (x + (t[0] - x) * 0.42 - nx * 1.5, y + (t[1] - y) * 0.42 - ny * 1.5)
    P = [(x + nx, y + ny), m, t, k, (x - nx, y - ny)]; f = Part(f, min(p[0] for p in P) - 3, min(p[1] for p in P) - 3, max(p[0] for p in P) + 3, max(p[1] for p in P) + 3)
    if f.x.size: f.put(_poly(f, P, 1), INK); f.put(_poly(f, P, 0), col); f.line(x, y, *m, 1.0, 0.8, (44, 37, 64))


def talon(f, x, y, a, bend, L, w):
    """A nail like a sickle: a wide root, a needle point, a bright cutting edge."""
    n = 9; p = [(x, y)]; A = []; B = []
    for i in range(n): q = math.radians(a + bend * (i + 0.5) / n); p.append((p[-1][0] + L / n * math.cos(q), p[-1][1] + L / n * math.sin(q)))
    for i, (px, py) in enumerate(p): q = math.radians(a + bend * i / n); h = w / 2 * (1 - i / n) ** 0.75; A.append((px + math.sin(q) * h, py - math.cos(q) * h)); B.append((px - math.sin(q) * h, py + math.cos(q) * h))
    P = A + B[::-1]; g = Part(f, min(q[0] for q in P) - 3, min(q[1] for q in P) - 3, max(q[0] for q in P) + 3, max(q[1] for q in P) + 3)
    if g.x.size == 0: return
    g.put(_poly(g, P, 1), INK); g.put(_poly(g, P, 0), RAMS[2]); up = A if (A[1][1] + A[2][1]) < (B[1][1] + B[2][1]) else B; g.put(_poly(g, p + up[::-1], 0), RAMS[3])
    for i in range(1, n - 1): g.line(*p[i], *p[i + 1], 0.9, 0.9, RAMS[4])
    g.line(*p[-3], *p[-1], 1.2, 0.8, RAMS[4]); g.line(*p[0], *p[1], w * 0.7, w * 0.6, RAMS[1])
