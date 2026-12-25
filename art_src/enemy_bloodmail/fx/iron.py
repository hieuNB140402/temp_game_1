"""Blood as thick as iron out of the furnace: large clear shapes, black inside, red under the skin, a glowing rim; no loose drops. And the armour's own parts, drawn away from the body on the same grid.
Everything in cells (one art px), x to the right and y down from the floor under him ("base")."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import blood as B  # noqa: E402

G = 6
BLACK, WINE, RED, RIM, GLOW, WHITE = (17, 9, 14), (58, 14, 24), (134, 24, 32), (222, 52, 42), (255, 134, 84), (255, 226, 190)


class Sheet:
    def __init__(self, w, h, x0, y0): self.w, self.h, self.x0, self.y0 = w, h, x0, y0; y, x = np.mgrid[0:h, 0:w]; self.X, self.Y = x + 0.5 - x0, y + 0.5 - y0
    def new(self): return np.zeros((self.h, self.w, 4), np.uint8)


def near(m):                                                                                 # cells of a mask that touch its outside, and the second ring
    p = np.pad(m, 1); e = m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); q = np.pad(m & ~e, 1); r = m & ~e & ~(q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]); return e, r


def skin(a, m, heat=1.0, lit=None):
    """Fills a mask as hot iron: rim, red, dark, black. heat 1 fresh .. 0 cold; `lit` a mask that glows (the edge that does the work)."""
    e, r = near(m); a[m] = (*BLACK, 255); a[r] = (*(RED if heat > 0.5 else WINE), 255); a[e] = (*(RIM if heat > 0.35 else RED), 255)
    if lit is not None: a[m & lit] = (*(GLOW if heat > 0.55 else RIM), 255)


def capsule(sh, p, q, r0, r1):
    d = np.array(q, float) - p; L = float(d @ d); u = np.clip(((sh.X - p[0]) * d[0] + (sh.Y - p[1]) * d[1]) / L, 0, 1) if L > 1e-6 else np.zeros_like(sh.X); return np.hypot(sh.X - p[0] - d[0] * u, sh.Y - p[1] - d[1] * u) < r0 + (r1 - r0) * u


def cord(sh, a, pts, r0, r1, t, tight=1.0, thorn=True, heat=1.0):
    """A cord of blood through the points: it hangs when slack and shivers when tight; thorns stand on it."""
    P = [np.array(p, float) for p in pts]; L = [0.0]
    for p, q in zip(P, P[1:]): L.append(L[-1] + math.dist(p, q))
    n = max(6, int(L[-1] / 3)); Q = []
    for i in range(n + 1):
        s = L[-1] * i / n; k = max(j for j in range(len(P) - 1) if L[j] <= s + 1e-9); u = (s - L[k]) / max(1e-6, L[k + 1] - L[k]); p = P[k] + (P[k + 1] - P[k]) * u; v = 4 * u * (1 - u); span = L[k + 1] - L[k]
        sag = (1 - tight) * span * 0.22 * v; wob = v * (1.1 * tight * math.sin(s * 0.55 + t * 95) * 0.5 + (1 - tight) * 2.4 * math.sin(s * 0.13 - t * 14)); Q.append(p + np.array([0, sag + wob]))
    m = np.zeros((sh.h, sh.w), bool)
    for i in range(n): u = i / n; m |= capsule(sh, Q[i], Q[i + 1], r0 + (r1 - r0) * u, r0 + (r1 - r0) * (u + 1 / n))
    if thorn:
        for i in range(3, n - 1, 4): d = Q[i + 1] - Q[i]; d = d / (np.hypot(*d) + 1e-6); s = 1 if (i // 4) % 2 else -1; b = Q[i]; m |= capsule(sh, b, b + np.array([d[0] * -2.6 - d[1] * s * 3.6, d[1] * -2.6 + d[0] * s * 3.6]), 1.1, 0.35)
    skin(a, m, heat); return Q


def swath(sh, a, tip, neck, tm, now, life, width=1.0, seed=1, heat=1.0):
    """What the blade leaves: one heavy black blade of blood, glowing along the cut, pointed at both ends. It does not spatter: it cracks across into a few long splinters that thin out and are gone."""
    N = len(tm) - 1; rng = np.random.default_rng(seed); arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(tip, axis=0).T))]); fr = int(np.clip(np.searchsorted(tm, now), 0, N))
    if fr < 1: return
    S = np.full((sh.h, sh.w), 9.0); A = np.zeros((sh.h, sh.w)); C = np.zeros((sh.h, sh.w)); cut = np.sort(rng.uniform(0.08, 0.95, 7))
    for i in range(fr):
        q = (now - tm[i]) / life
        if q >= 1: continue
        c = arc[i] / arc[-1]; back = (arc[fr] - arc[i]) / max(1e-6, arc[fr]); w = width * math.sin(math.pi * min(1, (0.04 + 0.92 * c))) ** 0.7 * (1 - q) ** 0.8 * (0.35 + 0.65 * (1 - back) ** 0.5)
        g = max(0.0, q - 0.3) * 0.16; k = int(np.argmin(np.abs(cut - c)))
        if abs(cut[k] - c) < g: continue
        p0, p1, n0, n1 = tip[i], tip[i + 1], neck[i], neck[i + 1]; m = max(2, int(math.dist(p0, p1) * 2.2)); u = np.arange(m)[:, None] / m; T, K = p0 + (p1 - p0) * u, n0 + (n1 - n0) * u; ln = max(1.0, math.dist(p0, n0)) * w; sharp = max(0.0, 1 - g / 0.02) if g and abs(cut[k] - c) < g * 1.8 else 1.0
        for s in np.arange(0, 1.0, 0.45 / max(ln, 0.5)):
            if s > 0.35 + 0.65 * sharp: break
            pt = T + (K - T) * s * w; X, Y = (sh.x0 + pt[:, 0]).astype(int), (sh.y0 + pt[:, 1]).astype(int); ok = (X >= 0) & (X < sh.w) & (Y >= 0) & (Y < sh.h); X, Y = X[ok], Y[ok]; b = s * ln < S[Y, X]; S[Y[b], X[b]] = s * ln; A[Y[b], X[b]] = q
    m = S < 9 * 9; m = S < 8.99e0 if False else (S != 9.0)
    if not m.any(): return
    b = sh.new(); q = A[m].mean(); skin(b, m, heat * (1 - q), S < 1.05); hot = m & (S < 0.75) & (A < 0.3); b[hot] = (*WHITE, 255); on = b[..., 3] > 0; a[on] = b[on]


def spike(sh, p, ang, L, w, bent=0.0):
    """A thorn of blood: a mask. ang in degrees, 0 right, -90 up."""
    L = max(L, 0.01); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); u = (sh.X - p[0]) * c + (sh.Y - p[1]) * s; v = -(sh.X - p[0]) * s + (sh.Y - p[1]) * c; r = np.clip(u / L, 0, 1); return (u > -0.6) & (u < L) & (np.abs(v - bent * r * r * L) < np.maximum(w * (1 - r) ** 0.85, 0.5))


def star(sh, a, p, k, size, seed, heat=1.0, squash=1.0):
    """Where a blow lands: a crown of thorns stands out of it, k 0..1 of its life; the thorns shoot out and then thin away from the root."""
    if not 0 <= k < 1: return
    rng = np.random.default_rng(seed); m = np.zeros((sh.h, sh.w), bool); out = min(1.0, k / 0.16); thin = max(0.0, (k - 0.25) / 0.75)
    for i in range(9):
        g = i * 40 + rng.uniform(-14, 14); L = size * rng.uniform(0.5, 1.15) * out; c, s = math.cos(math.radians(g)), math.sin(math.radians(g)) * squash; st = L * thin * 0.85; w = (2.6 * rng.uniform(0.7, 1.2)) * (1 - thin) ** 0.7
        if w > 0.3 and L - st > 1: m |= spike(sh, (p[0] + c * st, p[1] + s * st), math.degrees(math.atan2(s, c)), L - st, w)
    skin(a, m, heat * (1 - thin * 0.8))
    if k < 0.14: e = np.hypot(sh.X - p[0], sh.Y - p[1]) < size * 0.3 * (1 - k / 0.2); a[e] = (*WHITE, 255)


def torn(sh, a, p, k, ang, fan, n, size, seed, thick=4.2):
    """What a cut drives out of the body on its far side: a sheaf of heavy curved thorns along the cut, black with a glowing rim; it shoots out, holds a beat and wears away from the root."""
    if not 0 <= k < 1: return
    rng = np.random.default_rng(seed); out = 1 - (1 - min(1.0, k / 0.2)) ** 2; thin = max(0.0, (k - 0.35) / 0.65); m = np.zeros((sh.h, sh.w), bool)
    for i in range(n):
        u = (i / (n - 1) - 0.5) * 2 if n > 1 else 0.0; g = ang + u * fan + rng.uniform(-5, 5); L = size * (1 - 0.45 * abs(u)) * rng.uniform(0.75, 1.1) * out; c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); st = -3 + (L + 3) * thin; w = thick * (1 - 0.35 * abs(u)) * (1 - thin) ** 0.8
        if w > 0.4 and L - st > 1.5: m |= spike(sh, (p[0] + c * st, p[1] + s * st), g, L - st, w, 0.16 * (u if abs(u) > 0.1 else 0.3))
    skin(a, m, 1 - thin * 0.8, spike(sh, p, ang, size * out, thick * 0.4) if k < 0.14 else None)


class Armour:
    """The rig's own pictures (one step before the game: Scale3x, doubled), set down anywhere."""
    def __init__(self, folder):
        self.f = Path(folder); self.d = json.loads((self.f / "rig.json").read_text()); self.P = {p["name"]: p for p in self.d["parts"]}; self.T = {}
        self.g = self.d["ground"]
    def pic(self, n):
        if n not in self.T: self.T[n] = Image.open(self.f / self.P[n]["texture"]).convert("RGBA")
        return self.T[n]
    def draw(self, sh, a, n, at, turn, about=None):
        """part `n` with its point `about` (rest place in art px of the drawing, default its joint) at the cell `at`, turned by `turn` degrees"""
        p = self.P[n]; q = p["pivot"] if about is None else (self.g[0] + (about[0] - 33.0) * G, self.g[1] + (about[1] - 61.0) * G); ox, oy = p["origin"][0] - q[0], p["origin"][1] - q[1]; r = math.radians(turn); c, s = math.cos(r), math.sin(r); px, py = (sh.x0 + at[0]) * G, (sh.y0 + at[1]) * G
        M = np.linalg.inv(np.array([[c, -s, c * ox - s * oy + px], [s, c, s * ox + c * oy + py], [0, 0, 1]])); im = self.pic(n); X, Y = np.floor(sh.X + sh.x0) * G + 3.006, np.floor(sh.Y + sh.y0) * G + 3.006
        u, v = M[0, 0] * X + M[0, 1] * Y + M[0, 2], M[1, 0] * X + M[1, 1] * Y + M[1, 2]; ok = (u >= 0) & (v >= 0) & (u < im.width) & (v < im.height); z = np.asarray(im); t = np.zeros((sh.h, sh.w, 4), np.uint8); t[ok] = z[v[ok].astype(int), u[ok].astype(int)]; on = t[..., 3] > 127; a[on] = t[on]; a[on, 3] = 255
        return on


    def put(self, sh, a, n, G, w, tone=None):
        """part n that stands at w (x, y, turn: cells, world) moved by the cell matrix G (3 x 3: turns, mirrors)"""
        p = self.P[n]; o = np.array([[1, 0, (p["origin"][0] - p["pivot"][0]) / 6], [0, 1, (p["origin"][1] - p["pivot"][1]) / 6], [0, 0, 1.0]]); M = np.linalg.inv(G @ mat(*w) @ o @ np.diag([1 / 6, 1 / 6, 1.0])); im = self.pic(n); u, v = M[0, 0] * sh.X + M[0, 1] * sh.Y + M[0, 2] + 0.006, M[1, 0] * sh.X + M[1, 1] * sh.Y + M[1, 2] + 0.006
        ok = (u >= 0) & (v >= 0) & (u < im.width) & (v < im.height); z = np.asarray(im); t = np.zeros((sh.h, sh.w, 4), np.uint8); t[ok] = z[v[ok].astype(int), u[ok].astype(int)]; on = t[..., 3] > 127; a[on] = t[on]; a[on, 3] = 255; return on


def mat(x, y, turn=0.0, flip=False): r = math.radians(turn); c, s = math.cos(r), math.sin(r); f = -1 if flip else 1; return np.array([[c * f, -s, x], [s * f, c, y], [0, 0, 1.0]])


def poly(sh, pts):
    """a mask from corners in cells"""
    im = Image.new("1", (sh.w * 3, sh.h * 3)); ImageDraw.Draw(im).polygon([((x + sh.x0) * 3, (y + sh.y0) * 3) for x, y in pts], fill=1); return np.asarray(im)[1::3, 1::3].copy()


def ease(u, e="s"):
    u = max(0.0, min(1.0, u)); return {"l": u, "i": u ** 3, "q": u * u, "o": 1 - (1 - u) ** 3, "s": u * u * (3 - 2 * u)}[e]


def path(keys, t):
    """keys: (t, value or tuple, ease)"""
    if t <= keys[0][0]: return np.array(keys[0][1], float)
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]: u = ease((t - a[0]) / (b[0] - a[0]), b[2]); return np.array(a[1], float) + (np.array(b[1], float) - np.array(a[1], float)) * u
    return np.array(keys[-1][1], float)
