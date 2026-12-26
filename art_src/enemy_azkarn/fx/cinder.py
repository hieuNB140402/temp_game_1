"""Real coal and ash for Azkarn's attacks (2026-12-27), 60 fps, the hero's pixel (4.96 pt). Coal is black and broken into flat faces, only its cracks and its fresh breaks glow; ash is grey, light, and goes with the air
(Air of shroud.py, copied from Veyrath's: a small fluid simulation); embers are carried by the same air, go from white to dark red, and end as flakes of ash.
  lump(...)      a broken coal        soot(...)   the air's smoke in flat tones       Embers    sparks and flakes in that air
  Statue         a picture turned to ash: it glows in its cracks, then runs down grain by grain and lies in a heap
  Fissure        a jagged line of the air (or of a body) that splits like a log in the fire"""
import math

import numpy as np
from scipy import ndimage as nd

from kit import Frame

FPS = 60
VOID, PITCH, PLATE, FACET, EDGE = (9, 7, 11), (17, 13, 18), (31, 25, 32), (52, 43, 50), (82, 70, 74)
ASHES = ((40, 34, 40), (66, 58, 62), (98, 88, 88), (136, 124, 118), (178, 166, 154))
HOT = ((92, 18, 14), (176, 42, 16), (238, 104, 26), (255, 190, 84), (255, 242, 206))                 # cold to white
clamp = lambda u, a=0.0, b=1.0: max(a, min(b, u))
out3 = lambda u: 1 - (1 - clamp(u)) ** 3


def field(seed: int, h: int, w: int, s: float) -> np.ndarray:
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((h, w)), s, mode="wrap"); return a / a.std()


def glow(h: float):
    """The colour of something at heat 0..1 (None = black)."""
    return None if h < 0.12 else HOT[min(4, int(h * 5))]


def lump(f: Frame, x, y, R, a, heat, seed, clip=None) -> None:
    """Five to seven flat faces round one ridge point, lit from the upper left; its cracks glow by heat, and one face is the fresh break."""
    if R < 1.5: f.disc(x, y, max(0.71, R * 0.8), glow(heat) or PLATE); return
    r = np.random.default_rng(seed); n = 5 + seed % 3; an = np.sort(r.uniform(-0.28, 0.28, n) + np.arange(n) * math.tau / n) + a; rad = R * r.uniform(0.72, 1.12, n); P = [(x + q * math.cos(t), y + 0.86 * q * math.sin(t)) for q, t in zip(rad, an)]; c = (x + R * 0.22 * math.cos(a + 1), y - R * 0.18); hot = seed % n
    G = Frame(f.a.shape[1], f.a.shape[0]) if clip is not None else f
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]; m = (an[i] + an[(i + 1) % n] + (math.tau if i == n - 1 else 0)) / 2; lit = -math.sin(m) * 0.8 - math.cos(m) * 0.6; col = EDGE if lit > 0.82 else FACET if lit > 0.35 else PLATE if lit > -0.35 else PITCH
        if i == hot and heat > 0.3: col = glow(heat * 0.86)
        G.poly([p, q, c], col)
    if R > 2.6 and heat > 0.15:
        for i in range(0, n, 2): G.line(*c, *P[i], 1.0, 0.9, glow(heat) or HOT[0])
    for i in range(n): G.line(*P[i], *P[(i + 1) % n], 0.8, 0.8, VOID) if R > 3.4 and i != hot else None
    if clip is not None: m = (G.a[..., 3] > 0) & clip; f.a[m] = G.a[m]


def soot(f: Frame, air, bite=0.0, tones=(0.18, 0.36, 0.64), light=1.0) -> np.ndarray:
    """Ash smoke: grey where it is thin and lit, black in its heart."""
    n = 0.12 * air.grain * (1 + bite * 2); d = air.d + n * np.clip(air.d * 3, 0, 1) - bite * 0.55 * (0.6 + 0.4 * air.noise[0]); lo, a, b = tones; on = (d > lo) & (air.d > lo * 0.7); s = nd.gaussian_filter(air.d, 0.9); lit = (s - nd.shift(s, (2.0, 2.0), order=1)) * light
    f.put(on, ASHES[0]); f.put(on & (d > a), PLATE); f.put(on & (d > b), PITCH); f.put(on & (lit > 0.10), ASHES[1]); f.put(on & (lit > 0.20), ASHES[2]); return on


class Embers:
    """n sparks; add() lights one; step() lets the air take them, draw() shows them: a streak while quick, white to dark red, then a grey flake that goes on drifting."""

    def __init__(s, seed): s.r = np.random.default_rng(seed); s.p = []

    def add(s, x, y, vx, vy, life, size=1.0, ash=0.35, fall=120.0): s.p.append([x, y, vx, vy, 0.0, life, size, ash, fall, x, y])

    def burst(s, x, y, n, speed, ang, wide, life=(0.25, 0.6), size=(0.7, 1.3), **k):
        for _ in range(n): a = ang + s.r.normal(0, wide); v = speed * s.r.uniform(0.25, 1.0); s.add(x + s.r.normal(0, 1.5), y + s.r.normal(0, 1.5), v * math.cos(a), v * math.sin(a), s.r.uniform(*life), s.r.uniform(*size), **k)

    def step(s, air=None, floor=None, dt=1 / FPS):
        for q in s.p:
            q[9], q[10] = q[0], q[1]; cold = q[4] > q[5]; k = 1 - math.exp(-(7.0 if cold else 2.4) * dt)
            if air is not None and 0 < q[0] < air.w - 1 and 0 < q[1] < air.h - 1: u, v = air.wind(q[0], q[1]); q[2] += (u - q[2]) * k; q[3] += (v - q[3]) * k
            q[3] += (18.0 if cold else q[8]) * dt; q[0] += q[2] * dt; q[1] += q[3] * dt; q[4] += dt
            if floor is not None and q[1] > floor: q[1] = floor; q[2] *= 0.5; q[3] = -abs(q[3]) * 0.25
        s.p = [q for q in s.p if q[4] < q[5] + q[7]]

    def draw(s, f):
        for x, y, vx, vy, t, life, size, ash, _, x0, y0 in s.p:
            if t < life:
                h = 1 - 0.86 * t / life; v = math.hypot(x - x0, y - y0)
                if v > 1.6: f.line(x - (x - x0) * 1.5, y - (y - y0) * 1.5, x, y, 0.5, size, glow(h * 0.62) or HOT[0])
                f.disc(x, y, 0.71 * max(1.0, size), glow(h) or HOT[0])
            elif (t * 9 + x) % 1.6 < 1.25: f.disc(x, y, 0.71, ASHES[2 if t < life + ash * 0.5 else 1])


class Statue:
    """rgba: his picture in cells; foot: the row he stands on. loose(t): how much has let go, 0..1. Each grain falls where it was, slides off the heap and lies there; the heap sinks at the end."""

    def __init__(s, rgba, foot, seed, wind=0.0, first="top"):
        a = rgba; s.m = a[..., 3] > 127; H, W = s.m.shape; s.H, s.W, s.foot, s.wind = H, W, foot, wind; L = a[..., :3].astype(float) @ (0.3, 0.59, 0.11); L = L / max(1, np.percentile(L[s.m], 97)); hot = (a[..., 0].astype(int) > 170) & (a[..., 1] > 70)
        n = field(seed, H, W, 1.1); s.tone = np.clip(np.round(L * 3.4 + 0.25 * n), 0, 4).astype(int); s.vein = np.abs(field(seed + 1, H, W, 2.6)) + 0.12 * np.abs(n); s.was = hot & s.m; yy, xx = np.mgrid[0:H, 0:W]; ys = np.nonzero(s.m)[0]; top, bot = ys.min(), ys.max(); up = (yy - top) / max(1, bot - top); up = up if first == "top" else 1 - up
        s.t0 = 0.62 * up + 0.16 * (field(seed + 2, H, W, 4.0) * 0.5 + 0.5) + 0.05 * n; s.t0 -= s.t0[s.m].min(); s.t0 /= s.t0[s.m].max(); s.yy, s.xx = yy, xx; r = np.random.default_rng(seed); s.j = r.uniform(-1, 1, (H, W)); s.k = r.uniform(0, 1, (H, W)); s.heap = None

    def draw(s, f, t, dur, heat, sink=0.0):
        """t: seconds since it began to let go (negative = whole); dur: how long until the last grain has let go."""
        u = t - s.t0 * dur; whole = s.m & (u <= 0)
        for i in range(5): f.put(whole & (s.tone == i), ASHES[i] if i else PLATE)
        f.put(whole & s.was & (heat > 0.15), glow(heat) or PLATE); f.put(whole & (s.vein < 0.05 + 0.16 * heat), glow(heat * 0.8) or PITCH); f.put(whole & (s.vein < 0.07 * heat), glow(min(1.0, heat * 1.15)) or PITCH)
        edge = whole & (u > -0.035) & (t > 0); f.put(edge, glow(max(0.45, heat)) or HOT[1])
        go = s.m & (u > 0); y = s.yy[go]; x = s.xx[go]; q = u[go]; j, k = s.j[go], s.k[go]; ny = y + 34 * q + 210 * q * q; nx = x + j * 9 * q + s.wind * q * (0.4 + k); land = ny >= s.foot - 1; keep = (~land) | (k > 0.55 + sink); pile = np.minimum(5.0, 6.5 * np.exp(-((nx - np.median(s.xx[s.m])) / 17.0) ** 2) * k); ny = np.where(land, s.foot - 1 - pile * (1 - sink) + 1.5 * j, ny); nx = np.where(land, nx + j * 7, nx)
        i, l = np.round(ny[keep]).astype(int), np.round(nx[keep]).astype(int); ok = (i >= 0) & (i < s.H) & (l >= 0) & (l < s.W); T = np.clip(s.tone[go][keep], 0, 4); fresh = q[keep] < 0.05 + 0.08 * k[keep]
        A = np.array(ASHES, np.uint8); c = A[np.clip(T, 0, 3)]; c[fresh] = np.array(HOT[2] if heat > 0.3 else HOT[1], np.uint8); f.a[i[ok], l[ok], :3] = c[ok]; f.a[i[ok], l[ok], 3] = 255


class Fissure:
    """From a to b (cells), jagged, with `twigs` side cracks. at(...) draws it: open 0..1 its width, heat 0..1 what burns inside."""

    def __init__(s, a, b, seed, wide, jag=5.0, step=7.0, twigs=6, twig=18.0):
        r = np.random.default_rng(seed); s.r = r; a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a) / L; q = np.array([-d[1], d[0]]); s.d, s.q, s.L, s.wide = d, q, L, wide; n = max(4, int(L / step)); u = np.linspace(0, 1, n + 1); u[1:-1] += r.uniform(-0.3, 0.3, n - 1) / n
        off = np.where(np.arange(n + 1) % 2, 1, -1) * r.uniform(0.25, 1.0, n + 1) * jag * np.sin(np.pi * np.clip(u, 0.06, 0.94)) ** 0.5; off[0] = off[-1] = 0; s.pts = a + np.outer(u * L, d) + np.outer(off, q); s.u = u; s.w = wide * np.sin(np.pi * np.clip(u, 0, 1)) ** 0.7 * r.uniform(0.6, 1.25, n + 1); s.tw = []
        for i in range(twigs):
            j = 1 + int((i + r.uniform(0.2, 0.8)) / twigs * (n - 1)); g = (1 if i % 2 else -1); p = s.pts[min(n, j)]; e = d * r.uniform(-0.2, 0.9) + q * g; e /= np.hypot(*e); l = twig * r.uniform(0.5, 1.1); m = p + e * l * 0.5 + d * r.uniform(-4, 4); s.tw.append((u[min(n, j)], p, m, p + e * l + d * r.uniform(-5, 5), g))

    def sdf(s, f, run=1.0, grow=1.0):
        """For every cell: how deep inside the gap it is (positive = inside), measured across; and where along it."""
        best = np.full(f.x.shape, -99.0); along = np.zeros(f.x.shape); P, w = s.pts, s.w * grow
        for i in range(len(P) - 1):
            if s.u[i] > run: break
            a, b = P[i], P[i + 1]; e = b - a; l2 = max(1e-6, e @ e); t = np.clip(((f.x - a[0]) * e[0] + (f.y - a[1]) * e[1]) / l2, 0, 1); d = np.hypot(f.x - a[0] - t * e[0], f.y - a[1] - t * e[1]); g = w[i] + (w[i + 1] - w[i]) * t - d; m = g > best; best[m] = g[m]; along[m] = (s.u[i] + (s.u[i + 1] - s.u[i]) * t)[m]
        return best, along

    def twigs(s, f, grow, tone, w=1.1):
        for u, p, m, e, g in s.tw:
            k = clamp(grow * 1.3 - abs(u - 0.5) * 0.5)
            if k > 0: a = p + (m - p) * min(1, k * 2); f.line(*p, *a, w * 1.5, w, tone); f.line(*m, *(m + (e - m) * clamp(k * 2 - 1)), w, 0.8, tone) if k > 0.5 else None

    def fill(s, f, g, heat, grain, clip=None):
        """The inside: white in the middle, cooler to the lips, plates of coal swimming on it as it cools."""
        inn = g > 0; inn = inn & clip if clip is not None else inn; q = heat * (0.62 + 0.42 * np.clip(g / max(1.0, s.wide * 0.55), 0, 1)) + 0.10 * grain; f.put(inn, PITCH)
        for i, k in enumerate((0.14, 0.30, 0.48, 0.66, 0.84)): f.put(inn & (q > k), HOT[i])
        f.put(inn & (heat < 0.8) & (grain > 0.35 + heat), PITCH)


def dots(f: Frame, P, size: float, cols, m=None) -> None:
    """A curve through the points P, stamped cell by cell: size 1 = one cell, 2 = two; cols(u) gives the colour at u 0..1 (None = nothing there)."""
    d = np.hypot(*np.diff(P, axis=0).T); L = np.concatenate([[0], np.cumsum(d)]); n = max(2, int(L[-1] * 1.6)); s = np.linspace(0, L[-1], n); x, y = np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1]); h, w = f.x.shape
    for i in range(n):
        c = cols(i / (n - 1))
        if c is None: continue
        z = size(i / (n - 1)) if callable(size) else size; k = 0 if z < 1.5 else 1; a, b = int(x[i]), int(y[i])
        if 0 <= a < w and 0 <= b < h: f.a[b:b + 1 + k, a:a + 1 + k] = (*c, 255)


def dragged(b, W, H, o, T0, T1, seed, edge=("spear", "blade_tip"), coals=0.55, tail=0.45, n=56, sparks=0.5, floor=True):
    """What the blade tears along behind it: ash in the air's own whirl, embers, coals, and a thin white thread on the edge itself. Returns the frames, the first at T0."""
    from shroud import Air
    ox, oy = o; r = np.random.default_rng(seed); air = Air(W, H, seed, int(oy) + 2, up=-18.0, curl=16.0, thin=2.0, drag=1.9, stir=34.0); E = Embers(seed + 1); P = lambda t, k: np.array(b.at(float(t), k)) + (ox, oy); C, fr = [], []
    for k in range(n):
        t = T0 + k / FPS; f = Frame(W, H)
        for s in (t - 0.012, t - 0.006, t):
            if T0 <= s <= T1:
                a0, a1, v0, v1 = P(s, edge[0]), P(s, edge[1]), P(s - 0.008, edge[0]), P(s - 0.008, edge[1])
                for u in np.linspace(0.05, 0.95, 6):
                    q = a0 + (a1 - a0) * u; v = (q - (v0 + (v1 - v0) * u)) / 0.008; w = min(1.0, np.hypot(*v) / 300); air.blow(*q, 2.9, 1.05 * w, *(np.clip(v, -650, 650) * 0.5), 1.3)
                    if w > 0.4 and r.random() < sparks: E.add(*q, *(np.clip(v, -500, 500) * r.uniform(0.15, 0.7) + r.uniform(-40, 40, 2)), r.uniform(0.15, 0.55), 1.0, 0.4)
                if r.random() < coals and s > T0 + 0.03: u = r.random(); q = a0 + (a1 - a0) * u; v = (q - (v0 + (v1 - v0) * u)) / 0.008; C.append((s, q, np.clip(v, -420, 420) * r.uniform(0.2, 0.55) + r.uniform(-30, 30, 2), r.uniform(1.8, 4.4), r.uniform(0, 6), r.uniform(-12, 12), len(C) + 5, r.uniform(0.35, 0.6)))
        air.step(); E.step(air, oy + 1); soot(f, air, bite=max(0.0, (t - T1 - 0.1) / tail) * 1.2)
        for i in range(9):
            s1 = min(t, T1) - i * 0.0062; s0 = s1 - 0.0062
            if s0 > T0 and t < T1 + 0.03: f.line(*P(s0, edge[1]), *P(s1, edge[1]), 2.4 - 0.2 * i, 2.6 - 0.2 * i, HOT[max(0, 4 - i // 2)])
        for s, q, v, R, a, w, i, life in C:
            u = (t - s) / life
            if 0 <= u < 1: d = t - s; p = q + v * d + (0, 220 * d * d); down = p[1] > oy; p[1] = min(p[1], oy); lump(f, *p, R * (1 - 0.4 * max(0, u - 0.6) / 0.4), a + w * d * (0.3 if down else 1), clamp(1.0 - 1.6 * u), i)
        E.draw(f); fr.append(f)
    return fr
