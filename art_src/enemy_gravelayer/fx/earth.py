"""Grave earth and heavy stone (Task 20.183): blocks are real solids (convex, cut by planes) that turn and fall under their weight; earth is thrown in grains and clods and lies in a heap; dust billows and is eaten
away. World: x right, y down (the floor is y = 0), z to the viewer, in cells of the hero's pixel; the camera looks a little down on it, so a slab shows its top and a grave its far wall."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter

import stone as st

SOIL = [(24, 18, 15), (46, 35, 27), (72, 56, 42), (104, 83, 61)]
ROCK = [st.LINE, (44, 41, 36), (70, 64, 55), (104, 95, 81), (143, 131, 113), (182, 169, 148)]
HAZE = [(52, 49, 46), (84, 78, 71), (122, 114, 103)]
PITCH = math.radians(27); CS, SN = math.cos(PITCH), math.sin(PITCH); CAM = np.array([[1, 0, 0], [0, CS, SN], [0, -SN, CS]]); LIGHT = np.array([-0.46, -0.78, 0.42]); G = 700.0


def rot(ax, a) -> np.ndarray:
    ax = np.array(ax, float); ax /= np.linalg.norm(ax) + 1e-9; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def cloth(seed: int, w: float) -> np.ndarray:
    g = gaussian_filter(np.random.default_rng(seed).random((256, 256)), w, mode="wrap"); return g.ravel().argsort().argsort().reshape(256, 256) / 65535.0


FINE, SOFT, WIDE = cloth(3, 0.7), cloth(4, 1.7), cloth(5, 3.2)


class Solid:
    """A block of half sizes h, its corners knocked off. mossy: green on its top; name: a cut letter on its front."""
    def __init__(self, r, h, cuts=5, mossy=False, name=None, tone=ROCK):
        h = np.array(h, float); N = [s * np.eye(3)[i] for i in range(3) for s in (1, -1)]; D = [h[i] for i in range(3) for _ in (0, 1)]
        for _ in range(cuts):
            n = r.normal(0, 1, 3) / h; n = np.sign(n) * np.maximum(np.abs(n), 0.25 * np.abs(n).max()); n /= np.linalg.norm(n); N.append(n); D.append(float(np.abs(n * h).sum()) * r.uniform(0.70, 0.88))
        self.N, self.D, self.h, self.mossy, self.name, self.tone, self.o = np.array(N), np.array(D), h, mossy, name, tone, int(r.integers(0, 200))

    def draw(self, s, k, cx, cy, pos, R, keep=1.0, lit=0.0, buried=False) -> None:
        M = CAM @ R; c = CAM @ np.array(pos, float); rad = float(np.linalg.norm(self.h)) + 2; x0, x1 = int(max(0, cx + c[0] - rad)), int(min(s.w, cx + c[0] + rad + 1)); y0, y1 = int(max(0, cy + c[1] - rad)), int(min(s.h, cy + c[1] + rad + 1))
        if x0 >= x1 or y0 >= y1: return
        X, Y = s.x[y0:y1, x0:x1] - cx - c[0], s.y[y0:y1, x0:x1] - cy - c[1]; n = self.N @ M.T; up = np.full(X.shape, 1e6); lo = np.full(X.shape, -1e6); f = np.zeros(X.shape, int); ok = np.ones(X.shape, bool)
        for i in range(len(n)):
            q = self.D[i] - n[i, 0] * X - n[i, 1] * Y
            if n[i, 2] > 1e-3: z = q / n[i, 2]; b = z < up; up[b] = z[b]; f[b] = i
            elif n[i, 2] < -1e-3: lo = np.maximum(lo, q / n[i, 2])
            else: ok &= q >= 0
        m = ok & (up > lo); P = np.stack([X, Y, up], -1) @ M; u = (P[..., 0] + self.o).astype(int) % 256; v = ((P[..., 1] + P[..., 2] * 1.7) + self.o * 3).astype(int) % 256; g = FINE[v, u]; w = SOFT[v, u]
        if keep < 1: m &= SOFT[(Y.astype(int) + 60) % 256, (X.astype(int) + self.o) % 256] < keep
        if buried: m &= CS * (Y + c[1]) - SN * (np.clip(up, -1e3, 1e3) + c[2]) <= 0.3      # what is still in the ground is not seen
        if not m.any(): return
        lam = (n @ LIGHT)[f] + (w - 0.5) * 0.24; T = np.full(X.shape, 2); T[lam < -0.05] = 1; T[lam > 0.34] = 3; T[lam > 0.66] = 4; T[(g < 0.07) & (T > 1)] -= 1; e = np.zeros_like(m); e[1:, 1:] = f[1:, 1:] != f[:-1, :-1]; T[e & (lam > 0.3)] = 5     # a worn edge catches the light
        A = s.f[k][y0:y1, x0:x1]; rim = np.zeros_like(m); rim[1:] |= m[:-1]; rim[:-1] |= m[1:]; rim[:, 1:] |= m[:, :-1]; rim[:, :-1] |= m[:, 1:]
        if rad > 4.4 and keep >= 1: A[rim & ~m] = (*self.tone[0], 255)
        C = np.array(self.tone, np.uint8)[np.minimum(T, len(self.tone) - 1)]
        if self.mossy: q = m & (P[..., 1] < -self.h[1] * 0.45 + (w - 0.5) * 6) & (g > 0.2); C[q] = np.where((lam > 0.4)[..., None], st.LEAF, st.MOSS)[q]
        if self.name is not None and lit > 0:
            a, b = np.floor((P[..., 0] + 2.5)).astype(int), np.floor((P[..., 1] + 4)).astype(int); H, W = len(self.name), len(self.name[0]); q = m & (P[..., 2] > self.h[2] * 0.6) & (a >= 0) & (a < W) & (b >= 0) & (b < H); L = np.array([[c_ == "1" for c_ in row] for row in self.name]); z = np.zeros_like(m); z[q] = L[b[q], a[q]]; C[z] = st.NAME if lit > 0.6 else st.DEEP
        A[m, :3] = C[m]; A[m, 3] = 255


class Fall:
    """Blocks in the air: (born, position, speed, half size) and what becomes of them: a heavy landing, one low hop, rest, then they go to dust."""
    def __init__(self, r, bits, end, tone=ROCK, cuts=5, moss=0.25, g=G):
        self.b = []
        for t0, p, v, h, *late in bits:
            h = np.array(h, float); self.b.append(dict(t=t0, p=np.array(p, float), v=np.array(v, float), S=Solid(r, h, cuts, r.random() < moss, None, tone), R=rot(r.normal(0, 1, 3), r.uniform(0, 6)), ax=np.array([r.uniform(-0.5, 0.5), r.uniform(-0.25, 0.25), 1.0]), w=(1 if v[0] > 0 else -1) * r.uniform(3, 9) / max(1.0, h.mean() ** 0.5), h=float(np.sort(h)[:2].mean()), hop=0, end=(late[0] if late else end) + r.uniform(-0.08, 0.08), down=None))
        self.g = g; self.hits = []

    def step(self, t, dt):
        for b in self.b:
            if t < b["t"] or b["hop"] > 2: continue
            b["v"][1] += self.g * dt; b["p"] += b["v"] * dt; b["R"] = rot(b["ax"], b["w"] * dt) @ b["R"]
            if b["p"][1] > -b["h"] and b["v"][1] > 0:
                b["p"][1] = -b["h"]; b["hop"] += 1; self.hits.append((t, b["p"][0], b["p"][2], b["h"]) if b["hop"] == 1 else None); b["v"] *= (0.42, -0.2, 0.4); b["w"] *= 0.35
                if b["hop"] > 2 or b["h"] < 1.2: b["hop"] = 3; b["down"] = t

    def draw(self, s, k, cx, cy, t, front=None):
        for b in sorted(self.b, key=lambda q: q["p"][2]):
            if t < b["t"] or (front is not None and (b["p"][2] >= 0) != front): continue
            keep = 1.0 if t < b["end"] else 1 - (t - b["end"]) / 0.22
            if keep > 0: b["S"].draw(s, k, cx, cy, b["p"], b["R"], keep)


class Grains:
    """Thrown earth: crumbs of one or two cells that fly, fall and lie where they fell."""
    def __init__(self, r, n, x, z, vx, vy, vz=(-30, 30), t0=(0, 0.02), y=(-1, 0), end=(0.5, 0.9), big=0.3, moss=0.06, tone=SOIL):
        self.p = np.stack([r.uniform(*x, n), r.uniform(*y, n), r.uniform(*z, n)], 1); self.v = np.stack([r.uniform(*vx, n), -r.uniform(*vy, n), r.uniform(*vz, n)], 1); self.t = r.uniform(*t0, n); self.end = r.uniform(*end, n); self.w = np.where(r.random(n) < big, 2, 1); self.c = r.integers(1, 4, n); self.m = r.random(n) < moss; self.tone = tone

    def step(self, t, dt):
        on = (self.t <= t) & (self.p[:, 1] < 0.5); self.v[on, 1] += G * dt; self.v[on] *= math.exp(-1.1 * dt); self.p[on] += self.v[on] * dt; self.p[:, 1] = np.minimum(self.p[:, 1], 0.5)

    def draw(self, s, k, cx, cy, t, front=None):
        for p, v, t0, e, w, c, m in zip(self.p, self.v, self.t, self.end, self.w, self.c, self.m):
            if not t0 <= t < e or (front is not None and (p[2] >= 0) != front): continue
            q = CAM @ p; fly = p[1] < 0; s.dot(k, cx + q[0], cy + q[1], (st.LEAF if m else self.tone[c]), w, 2 if fly and abs(v[1]) > 150 else 1)


def puffs(s, k, cx, cy, t, L, tone=HAZE, thin=0.0) -> None:
    """L: (born, x, y, vx, rise, radius, life) on the screen, off (cx, cy). A billow: round heads lit from the upper left, eaten from the thin places until nothing is left."""
    H = np.zeros((s.h, s.w)); GX = np.zeros_like(H); GY = np.zeros_like(H); K = np.zeros_like(H)
    for b, x, y, vx, up, r, life in L:
        a = t - b
        if not 0 <= a < life: continue
        e = 1 - math.exp(-4.5 * a); q = a / life; R = r * (0.45 + 0.85 * e); dx, dy = (s.x - cx - x - vx * e) / (R * 1.25), (s.y - cy - y + up * e) / R; d2 = dx * dx + dy * dy; z = np.sqrt(np.clip(1 - d2, 0, 1)) * (1 - 0.35 * q); n = z > H; H[n] = z[n]; GX[n] = dx[n]; GY[n] = dy[n]; K[n] = q
    if not H.any(): return
    X, Y = (s.x + t * 9).astype(int) % 256, (s.y + t * 22).astype(int) % 256; N = SOFT[Y, X]; m = (H > 0) & (N < 1.12 - K * 1.05 - thin) & (H > 0.12 + 0.5 * K * WIDE[Y, X]); lam = -GX * 0.5 - GY * 0.85 + (N - 0.5) * 0.7
    s.put(k, m, tone[0]); s.put(k, m & (lam > 0.02) & (K < 0.8), tone[1]); s.put(k, m & (lam > 0.5) & (K < 0.55), tone[2])


def pit(s, k, cx, cy, x0, x1, z0, z1, deep, soil=True) -> None:
    """A grave let into the floor: the far wall lit a little, the bottom dark, its edge broken."""
    if deep < 0.4: return
    X, Y = s.x - cx, s.y - cy; n = (FINE[(Y * 3).astype(int) % 256, (X // 2).astype(int) % 256] - 0.5) * 3; z = Y / SN; lean = X - z * 0.25; m = (lean > x0 + n) & (lean < x1 + n) & (z > z0 + n * 1.2) & (z < z1 + n); far = (Y - deep * CS) / SN < z0; g = SOFT[(Y * 2).astype(int) % 256, X.astype(int) % 256]; c = SOIL if soil else ROCK
    s.put(k, m, c[0]); s.put(k, m & far, c[1]); s.put(k, m & far & (g > 0.6), c[2]); s.put(k, m & ~far & (g > 0.72), c[1]); lip = np.zeros_like(m); lip[1:] = m[:-1]; s.put(k, lip & ~m & (z > 0), ROCK[4])


def heap(s, k, cx, cy, x0, x1, h, seed=0, run=0.0) -> None:
    """Earth lying in a low heap between x0 and x1, h cells high in its middle."""
    if h < 0.6: return
    X, Y = s.x - cx, s.y - cy; u = np.clip((X - x0) / (x1 - x0), 0, 1); top = h * np.sin(u * math.pi) ** 0.6 * (0.62 + 0.6 * WIDE[seed, (X + seed).astype(int) % 256]) + (FINE[seed, (X * 1.0).astype(int) % 256] - 0.5) * 1.6; m = (u > 0) & (u < 1) & (Y > -top) & (Y < 1.5 + 2.2 * np.sin(u * math.pi)); g = FINE[(Y + run).astype(int) % 256, X.astype(int) % 256]
    s.put(k, m, SOIL[1]); s.put(k, m & (g > 0.52), SOIL[2]); s.put(k, m & (g < 0.12), SOIL[0]); s.put(k, m & (Y < -top + 1.5), SOIL[3]); s.put(k, m & (g > 0.95), ROCK[4]); s.put(k, m & (Y < -top + 2) & (WIDE[seed + 9, X.astype(int) % 256] > 0.86), st.LEAF)


def film(n, w, h, pivot, step, draw, fps=60, sub=4):
    """n frames; step(t, dt) runs `sub` times a frame, draw(sheet, k, t) once"""
    s = st.Sheet(w, h, n, fps)
    for k in range(n):
        t = k / fps; draw(s, k, t)
        for i in range(sub): step(t + (i + 1) / fps / sub, 1 / fps / sub)
    return s
