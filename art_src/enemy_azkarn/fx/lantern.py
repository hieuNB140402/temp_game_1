"""The Lamps with real fire, iron and ash (2026-12-27): python -I lantern.py <rig dir> <out dir> [names]. 60 fps, px 4.96. Pivots: the hero's feet; a lamp's flame; the wounds: his chest. Clock: 0 = the blow.
Fire is simulated (Air of shroud.py, quick to rise and quick to cool); the four lamps are iron cages on chains.
  cl_give     four lights leave his chest, trail fire through the air, and an iron cage comes down on its chain over each      cl_lamp_k  a lamp hangs (a loop)
  cl_out_k    a draught bends the flame, it is gone, the wick smokes, the iron rusts to ash and runs down
  cl_melt     the dark eats him from the edges, his ash goes with it, his eyes last      cl_reach_1..3  he comes out of the dark where the lamp was; what the blade tears along is ash and coal
  cl_loom     two eyes, close; he is there round them      cl_reap  the blow upwards: ash, stones, and the four lights that get away
  cl_burn_k   the cut along the bow of the blade burns like a wick: fire stands out of it, gutters, and only smoke is left"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from blade import Blade, figure  # noqa: E402
import azkarn_frost as fz  # noqa: E402
import azkarn_lamps as mv  # noqa: E402
import azkarn_wind as wi  # noqa: E402
from cinder import ASHES, EDGE, FACET, FPS, HOT, PITCH, PLATE, VOID, Embers, Fissure, Statue, clamp, dragged, field, glow, lump, out3, soot  # noqa: E402
from kit import Frame, save  # noqa: E402
from shroud import Air  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); HOME = 561.6 / 4.96; SPOT = {1: (42, -20), 2: (-33, -64), 3: (37, -80), 4: (1, -86)}; GUT = 0.30
RUST, WARM = (74, 48, 40), (150, 84, 42)


def fire(w, h, seed, up=-330.0): return Air(w, h, seed, None, up=up, curl=10.0, thin=6.5, drag=2.6, stir=34.0)


def burn(f, a, k=1.0, over=None) -> None:
    """The fire in the air a: from dark red at its torn border to white in its heart."""
    d = a.d * k + 0.10 * a.grain * np.clip(a.d * 4, 0, 1)
    for lo, c in zip((0.13, 0.22, 0.36, 0.56, 0.80), HOT): m = d > lo; f.put(m if over is None else m & over, c)


def cage(f, x, y, lit, chain=11, part="all") -> None:
    """x, y: the middle of the flame, whole cells. lit: how strongly the fire inside shows on the iron."""
    x, y = int(round(x)), int(round(y)); P = lambda a, b, c: f.a.__setitem__((slice(max(0, y + b), max(0, y + b + 1)), slice(max(0, x + a), max(0, x + a + 1))), (*c, 255)); inn = glow(lit) or RUST; warm = WARM if lit > 0.45 else RUST
    if part != "front":
        for i in range(chain):
            b = -15 - i * 2; c = PLATE if i < 5 else PITCH
            if i % 2: P(0, b, c); P(0, b - 1, VOID)
            else: P(-1, b, c); P(1, b, c); P(-1, b - 1, VOID); P(1, b - 1, VOID)
        return
    P(0, -14, FACET); P(-1, -13, PLATE); P(1, -13, PLATE); P(0, -12, PITCH)
    for j, w in enumerate((1, 2, 4, 5)):      # the roof: a cone of four plates, lit on its left, its lower rim warm
        for a in range(-w, w + 1): P(a, -11 + j, FACET if a < -w * 0.2 and j < 3 else PITCH if a > w * 0.4 else PLATE)
    for a in range(-5, 6): P(a, -7, warm if abs(a) < 5 and a % 2 else VOID)
    P(-6, -8, PITCH); P(6, -8, PITCH)
    for b in range(-6, 6):
        P(-5, b, VOID); P(-4, b, inn); P(5, b, VOID); P(4, b, warm)
        if b % 6 == 0: [P(a, b, PITCH) for a in range(-4, 5) if abs(a) > 2 or lit < 0.3]
    for b in (-6, -5, 4, 5): P(0, b, PITCH)
    for a in range(-5, 6): P(a, 6, warm if abs(a) < 4 else PLATE); P(a, 7, FACET if a < -1 else PLATE); P(a, 8, VOID) if abs(a) < 5 else None
    P(-6, 7, PITCH); P(6, 7, PITCH); P(-5, 9, PITCH); P(5, 9, PITCH); P(0, 9, PLATE); P(0, 10, PITCH)


def halo(f, x, y, p, i, seed) -> None:
    """The air close round a flame is a little lit, in single grains."""
    if p > 0.2: g = field(seed * 9 + i // 4 % 5, f.x.shape[0], f.x.shape[1], 0.9); d = np.hypot(f.x - x, (f.y - y) * 0.9); f.put((d < 15 * p) & (g > 0.9 + d / 13), HOT[0]); f.put((d < 10 * p) & (g > 1.2 + d / 14), HOT[1])


def hung(k) -> None:
    W, H, x, y = 48, 72, 24, 46; a = fire(W, H, 30 + k); fr = []
    for i in range(150):
        a.blow(x + 0.7 * math.sin(i * 0.37 + k), y + 4, 2.7, 1.25 + 0.15 * math.sin(i * 0.9), 8 * math.sin(i * 0.21 + k), -30, 0.8); a.step()
        if i >= 30: f = Frame(W, H); halo(f, x, y, 1.0 + 0.1 * math.sin(i * 0.5), i, k); cage(f, x, y, 1, part="back"); burn(f, a, over=f.y > y - 13); cage(f, x, y, 0.72 + 0.12 * math.sin(i * 0.8 + k), part="front"); fr.append(f)
    sig = np.array([f.a[..., :3].astype(float).sum(-1).ravel() for f in fr[::3]]); best = min(((np.abs(sig[i] - sig[i + 24]).mean(), i) for i in range(len(sig) - 24)))[1]      # the 1.2 s whose end is most like its beginning
    save(OUT, "cl_lamp_%d" % k, fr[::3][best:best + 24], (x, y), True, 20)


def out(k) -> None:
    W, H, x, y = 64, 104, 32, 78; a, s = fire(W, H, 40 + k), Air(W, H, 45 + k, None, up=-34.0, curl=15.0, thin=1.5, drag=1.5, stir=26.0); E = Embers(48 + k); fr = []; side = -1 if k in (1, 3) else 1; st = None
    for i in range(-24, 74):
        t = i / FPS - GUT; u = clamp((t + GUT) / GUT); dead = t > -0.02; gust = side * 260 * math.sin(math.pi * clamp((t + 0.26) / 0.26)) ** 2
        if not dead: p = 1 - 0.45 * u + 0.35 * math.sin(i * 1.9 + k) * u; a.blow(x, y + 4, 2.7 - 0.7 * u, 1.3 * max(0.25, p), gust * 0.25, -30, 0.8); a.u += gust * 0.05 * (a.d > 0.05)
        if -0.05 < t < 0.0: a.thin = 26.0; E.burst(x, y, 3, 120, -math.pi / 2 + side * 0.7, 0.6, (0.15, 0.4))
        if 0 < t < 0.34: s.blow(x + math.sin(i * 0.4), y + 3, 1.7, 0.95, side * 14, -46, 0.8)
        a.step(); s.step(); E.step(s)
        if i < 0: continue
        f = Frame(W, H); sw = side * 1.6 * math.sin(clamp((t + 0.22) / 0.9) * 13) * math.exp(-max(0, t + 0.1) * 3) if t > -0.22 else 0; lit = clamp(0.8 - 0.4 * u) if not dead else 0.42 * math.exp(-t * 9)
        if t < 0.30: halo(f, x, y, (1 - u) * 0.9, i, k); cage(f, x + sw * 0.4, y, 1, part="back"); burn(f, a, over=f.y > y - 15); cage(f, x + sw, y, lit, part="front"); f.disc(x + sw, y + 5, 0.9, glow(1.0 - 2.4 * t) or HOT[0]) if dead else None
        else:
            if st is None: g = Frame(W, H); cage(g, x, y, 0, part="back"); cage(g, x, y, 0, part="front"); st = Statue(g.a, H + 40, 60 + k, wind=side * 10.0, first="bottom")
            st.draw(f, t - 0.30, 0.34, 0.32 * (1 - (t - 0.3) / 0.5))
        S = Frame(W, H); soot(S, s, bite=max(0.0, (t - 0.45) / 0.4) * 1.2); m = (S.a[..., 3] > 0) & (f.a[..., 3] == 0); f.a[m] = S.a[m]; E.draw(f); fr.append(f)
    save(OUT, "cl_out_%d" % k, fr, (x, y))


def give() -> None:
    W, H, O = 204, 142, (60, 130); src = np.array([HOME - 3, -40.0]); a = fire(W, H, 21, up=-150.0); a.thin = 5.0; E = Embers(22); fr = []; n = 66
    for i in range(n):
        t = i / FPS; f = Frame(W, H); L = []
        for k, p in SPOT.items():
            t0 = 0.02 + 0.07 * (k - 1); e = np.array(p, float); c = (src + e) / 2 + ((0, -38) if k > 1 else (0, 26)); way = lambda u: src * (1 - u) ** 2 + c * 2 * u * (1 - u) + e * u * u; z = lambda s: (lambda u: u * u * (3 - 2 * u))(clamp((s - t0) / 0.55))
            if t < t0: continue
            u = z(t)
            for s in (t - 1 / 120, t):
                q, b = way(z(s)), way(z(s - 0.01)); v = (q - b) / 0.01
                if u < 0.999: a.blow(*(q + O), 2.9, 1.35, *(v * 0.45), 0.9); E.add(*(q + O), *(v * 0.3 + E.r.uniform(-30, 30, 2)), E.r.uniform(0.15, 0.4)) if E.r.random() < 0.35 else None
            if u >= 0.999: a.blow(e[0] + O[0], e[1] + O[1] + 4, 2.7, 1.3, 0, -34, 0.8)
            L.append((k, e, clamp((t - t0 - 0.46) / 0.10), t - t0 - 0.56))
        a.step(); a.v -= 90 / FPS * np.clip(a.d, 0, 1); E.step(a)
        for k, e, g, s in L:
            if g > 0: cage(f, e[0] + O[0], e[1] + O[1] - round(34 * (1 - g ** 2)) + (1 if 0 < s < 0.04 else 0), 0.75, part="back")
        burn(f, a)
        for k, e, g, s in L:
            if g > 0: cage(f, e[0] + O[0], e[1] + O[1] - round(34 * (1 - g ** 2)) + (1 if 0 < s < 0.04 else 0), 0.45 + 0.4 * g, part="front"); E.burst(e[0] + O[0], e[1] + O[1] + 5, 9, 130, -math.pi / 2, 1.3, (0.12, 0.35)) if 0 <= s < 1 / FPS else None
        E.draw(f); fr.append(f)
    save(OUT, "cl_give", fr, O)


def shade(f, a, ox, oy, c, R, seed, flip=False, heat=1.0) -> np.ndarray:
    """His picture out of the dark: within R cells of c, eaten at its border; dark plates, lit only on the sides that look towards c, and what burns on him burns."""
    if flip: a = a[:, ::-1]
    h, w = f.x.shape; X, Y = np.floor(f.x - ox).astype(int), np.floor(f.y - oy).astype(int); ok = (X >= 0) & (Y >= 0) & (X < a.shape[1]) & (Y < a.shape[0]); p = a[np.clip(Y, 0, a.shape[0] - 1), np.clip(X, 0, a.shape[1] - 1)]; full = ok & (p[..., 3] > 127); n = field(seed, h, w, 2.4) * 7 + field(seed + 1, h, w, 0.9) * 2.5
    d = np.hypot(f.x - c[0], f.y - c[1]) + n; m = full & (d < R); L = p[..., :3].astype(int).sum(-1); hot = (p[..., 0].astype(int) > 150) & (p[..., 0].astype(int) - p[..., 2] > 60)
    f.put(m, VOID); f.put(m & (L > 80), PITCH); f.put(m & (L > 150), PLATE); f.put(m & (L > 230), FACET); f.put(m & (L > 330), EDGE)
    b = nd.gaussian_filter(full.astype(float), 1.0); gy, gx = np.gradient(b); D = np.hypot(f.x - c[0], f.y - c[1]) + 1e-3; to = (gx * (f.x - c[0]) + gy * (f.y - c[1])) / D; rim = m & ~nd.binary_erosion(full) & (to > 0.10); near = np.clip(1 - D / 62, 0, 1) * heat
    f.put(rim & (near > 0.10), HOT[0]); f.put(rim & (near > 0.38), HOT[1]); f.put(rim & (near > 0.66), HOT[2]); f.a[m & hot] = p[m & hot]; f.put(m & (d > R - 2.2) & (R < 60), glow(0.3 * heat) or PITCH); return m


def eyes(f, x, y, p, s=1) -> None:
    if p > 0.1:
        for dx in (-3, 2): f.line(x + dx * s, y + abs(dx) * 0.3, x + (dx + 2.2) * s, y - 0.6, 2.6 * p, 2.0 * p, HOT[1]); f.line(x + dx * s, y + abs(dx) * 0.3, x + (dx + 2) * s, y - 0.6, 1.3 * p, 1.0 * p, HOT[3] if p < 0.8 else HOT[4])


class Reach(Blade):
    def __init__(s, clip, path, t0, dx, dy, flip): super().__init__(RIG, clip, path); s.t0, s.dx, s.dy, s.flip = t0, dx, dy, flip
    def at(s, t, point): x, y = super().at(t + s.t0, point); return (-x if s.flip else x) + s.dx, y + s.dy


WAY = {1: ("atk_frost_1", fz.PATH1, fz.LAY[0] + 0.015, 6, 6, False), 2: ("atk_wind_1", wi.PATH1, -0.01, 5, -2, True), 3: ("atk_frost_1", fz.PATH1, fz.LAY[2] + 0.03, 2, -14, False)}


def reach(k) -> None:
    clip, path, t0, dx, dy, flip = WAY[k]; b = Reach(clip, path, t0, dx, dy, flip); W, H, O = 216, 172, (84.0, 160.0); T0 = -0.10; tr = dragged(b, W, H, O, T0, 0.055, 70 + k, coals=0.45, tail=0.26, n=40, sparks=0.28, floor=k != 3); fr = []; s = -1 if flip else 1; lx, ly = SPOT[k]
    for i in range(66):
        t = -0.48 + i / FPS; f = Frame(W, H); tp = max(-0.13, min(t, 0.16))
        if t > -0.16:
            R = 74 * out3((t + 0.15) / 0.13) * (1 - clamp((t - 0.10) / 0.30) ** 1.2)
            if R > 1: a, g = figure(RIG, clip, b.a["hit"] + t0 + tp, "none"); x = b.x(tp + t0) / 4.96; x = (-x if flip else x) + dx; ox = O[0] + x - (a.shape[1] - g[0] if flip else g[0]); e = b.at(tp, "blade_eye"); shade(f, a, ox, O[1] + dy - g[1], (e[0] + O[0], e[1] + O[1]), R, 80 + k, flip, clamp(1.1 - 2.6 * max(0, t)))
        j = i - round((T0 + 0.48) * FPS)
        if 0 <= j < len(tr): m = tr[j].a[..., 3] > 0; f.a[m] = tr[j].a[m]
        if t < -0.10: p = clamp((t + 0.34) / 0.10) * (1 if i % 23 > 1 else 0.2); m = clamp((t + 0.16) / 0.06); eyes(f, lx + O[0] + 3 * s * m, ly + O[1] - 3, p * (1 - m), s)
        fr.append(f)
    save(OUT, "cl_reach_%d" % k, fr, O)


def melt() -> None:
    a, g = figure(RIG, "atk_lamps_1", mv.GONE + 2.6 - 0.002, "none"); W, H = 190, 150; hx, hy = g[0] - 5, g[1] - 58; s = Air(W, H, 90, int(g[1]) + 1, up=-20.0, curl=15.0, thin=2.4, drag=1.6, stir=30.0); E = Embers(91); fr = []; r = np.random.default_rng(92); last = None
    for i in range(44):
        t = i / FPS; f = Frame(W, H); R = 108 * (1 - out3(t / 0.40)); G = Frame(W, H); m = shade(G, a, 0, 0, (hx, hy), R, 93, heat=0.7) if R > 2 else np.zeros((H, W), bool)
        if last is not None:
            ys, xs = np.nonzero(last & ~m)
            for q in r.permutation(len(ys))[:26]: s.blow(xs[q], ys[q], 2.3, 0.8, r.uniform(20, 90), r.uniform(-60, 10), 1.1); E.add(xs[q], ys[q], r.uniform(0, 90), r.uniform(-70, 10), r.uniform(0.1, 0.4), fall=-20.0) if q % 3 == 0 else None
        last = m; s.step(); E.step(s); soot(f, s, bite=max(0.0, (t - 0.34) / 0.3) * 1.2, light=0.7); f.a[m] = G.a[m]; E.draw(f)
        if t > 0.12: eyes(f, hx, hy, 1 - clamp((t - 0.42) / 0.18))
        fr.append(f)
    save(OUT, "cl_melt", fr, (g[0] - HOME, g[1]))


def loom() -> None:
    n = 0.40; a, g = figure(RIG, "atk_lamps_4", 0.62 + mv.HERE + 0.002, "halo"); W, H = 190, 150; x0 = (mv.NEAR + 28) / 4.96; fr = []; hx, hy = g[0] + 5, g[1] - 53
    for i in range(round((n + 0.03) * 60)):
        t = i / FPS - n; f = Frame(W, H); R = 112 * clamp((t + 0.26) / 0.26) ** 1.5; shade(f, a, 0, 0, (hx, hy), R, 95, heat=0.9) if R > 2 else None
        if t < -0.05: eyes(f, hx, hy, 1.25 * out3((t + n) / 0.1))
        fr.append(f)
    save(OUT, "cl_loom", fr, (g[0] - x0, g[1]))


def reap() -> None:
    b = Blade(RIG, "atk_lamps_4", mv.PATH4); W, H, O = 216, 184, (84.0, 172.0); tr = dragged(b, W, H, O, -0.06, 0.13, 97, coals=0.9, tail=0.5, n=66, sparks=0.6); r = np.random.default_rng(98); a = fire(W, H, 99, up=-110.0); a.thin = 5.0; E = Embers(100); fr = []
    li = [(np.array(p, float), (-40, 36, -10, 64)[j], (-1, 1, 0.7, -0.8)[j], 0.03 + 0.05 * j) for j, p in enumerate(((4, -30), (10, -44), (-4, -54), (16, -62)))]; F = Fissure((O[0] - 36, O[1] + 3), (O[0] + 62, O[1] + 1), 101, 2.6, jag=2.4, step=9.0, twigs=9, twig=11.0); G = field(102, H, W, 1.5)
    S = [(np.array([O[0] + r.uniform(-14, 38), O[1]]), np.array([r.uniform(-95, 70), -r.uniform(90, 230)]), r.uniform(1.8, 4.8), r.uniform(0, 6), r.uniform(-9, 9), 900 + j, r.uniform(0.45, 0.8)) for j in range(24)]
    for i in range(86):
        t = -0.06 + i / FPS; f = Frame(W, H)
        if 0 < t < 0.6: h = math.exp(-t * 4.5); q, _ = F.sdf(f, clamp(t / 0.06), 1 - 0.6 * clamp((t - 0.3) / 0.3)); f.put(q > -1.3, PITCH); F.fill(f, q, h, G); F.twigs(f, out3(t / 0.1), glow(h * 0.7) or PITCH, 1.0) if t < 0.45 else None
        if i < len(tr): m = tr[i].a[..., 3] > 0; f.a[m] = tr[i].a[m]
        for p, v, R, an, w, sd, life in S:
            z = t / life
            if 0 < z < 1: q = p + v * t + (0, 300 * t * t); dn = q[1] > O[1]; lump(f, q[0], min(q[1], O[1]), R * (1 - 0.5 * max(0, z - 0.6) / 0.4), an + w * t * (0.4 if dn else 1), clamp(0.8 - 1.6 * z), sd)
        heads = []
        for p, vx, w, t0 in li:
            P = lambda s: p + (vx * s + 4 * w * math.sin(s * 9), -118 * out3(s * 0.9)) + O; u = (t - t0) / (1.15 - t0)
            if 0 < u < 1:
                for du in (0.012, 0.0): q, e = P(u - du), P(u - du - 0.01); a.blow(*q, 2.9 - 1.1 * u, 1.35, *((q - e) / 0.01 / (1.15 - t0) * 0.4), 0.9)
                heads.append((P(u), u)); E.add(*P(u), r.uniform(-30, 30), r.uniform(-20, 40), r.uniform(0.2, 0.5)) if r.random() < 0.35 else None
        a.step(); E.step(a); burn(f, a); E.draw(f); [f.disc(*q, 1.5 * (1 - 0.6 * u), HOT[4]) for q, u in heads]; fr.append(f)
    save(OUT, "cl_reap", fr, O)


def wick(k) -> None:
    """The blade is a bow and so is the cut: from a, bent out through m, to c."""
    A, M, C, wide = {1: ((22, 17), (4, 11), (-20, -15), 3.0), 2: ((-16, -26), (-7, 6), (13, 23), 3.0), 3: ((25, -19), (4, -14), (-24, 5), 3.2), 4: ((13, 36), (19, -6), (-9, -40), 4.8)}[k]; big = k == 4; W, H = (128, 128) if not big else (136, 156); o = np.array([64.0, 74.0] if not big else [68.0, 92.0])
    A, M, C = (np.array(p, float) + o for p in (A, M, C)); F = Fissure(A, C, 110 + k, wide, jag=1.6, step=5.0, twigs=5 if not big else 9, twig=8.0 if not big else 13.0); u = F.u[:, None]; line = A + (C - A) * u; bow = A * (1 - u) ** 2 + (2 * M - (A + C) / 2) * 2 * u * (1 - u) + C * u * u; sh = bow - line; F.pts = F.pts + sh
    F.tw = [(v, p + d, m + d, e + d, g) for v, p, m, e, g in F.tw for d in [sh[int(np.argmin(np.abs(F.u - v)))]]]; G, Q = field(120 + k, H, W, 1.5), field(125 + k, H, W, 3.0); a = fire(W, H, 130 + k, up=-620.0 if not big else -760.0); s = Air(W, H, 135 + k, None, up=-34.0, curl=15.0, thin=1.9, drag=1.6, stir=28.0); E = Embers(140 + k); fr = []; n = len(F.pts); dur = 0.20 if not big else 0.30; r = np.random.default_rng(145 + k); d = (C - A) / np.hypot(*(C - A))
    S = [(F.pts[r.integers(1, n - 1)], d * r.uniform(60, 240) + r.uniform(-70, 70, 2), r.uniform(1.7, 3.8 if not big else 4.8), r.uniform(0, 6), r.uniform(-11, 11), 950 + 20 * k + j, r.uniform(0.28, 0.55)) for j in range(8 if not big else 18)]
    for i in range(46 if not big else 58):
        t = (i + 0.5) / FPS; f = Frame(W, H); run = clamp((t + 0.012) / 0.05); fuel = clamp(1.15 - t / dur) ; gone = clamp((t - 0.30) / 0.36); heat = max(math.exp(-max(0.0, t - 0.05) * 4.4), 0)
        for j in range(1, n - 1):
            if F.u[j] > run: break
            if fuel > 0 and (j + i) % 2 == 0: a.blow(*(F.pts[j] + r.uniform(-1.5, 1.5, 2)), (2.4 if not big else 3.3) * (0.6 + 0.4 * fuel), 1.35 * min(1, fuel + 0.35), *(d * 40 * fuel + (r.uniform(-30, 30), -70 * fuel)), 1.1)
            if dur * 0.7 < t < dur + 0.16 and (j + i) % 3 == 0: s.blow(*F.pts[j], 2.2, 0.8, r.uniform(-14, 14), -30, 1.1)
        if t < 0.07: E.burst(*F.pts[min(n - 1, int(run * (n - 1)))], 12 if not big else 20, 340, math.atan2(d[1], d[0]), 0.55, (0.14, 0.5))
        a.step(); s.step(); E.step(a); soot(f, s, bite=max(0.0, (t - 0.42) / 0.3) * 1.2); g, al = F.sdf(f, run, 1 - 0.55 * clamp((t - 0.2) / 0.4)); g = g + 0.4 * G; keep = Q * 0.32 + 0.5 > gone * 1.25; f.put((g > -2.0) & (g > -6) & keep, PITCH); f.put((g > -1.4) & (g < -0.7) & keep, glow(heat * 0.6) or PLATE)
        if gone < 0.5: F.twigs(f, out3((t - 0.01) / 0.09), glow(heat * 0.8) or PITCH, 1.0)
        F.fill(f, np.where(keep, g, -9), heat, G); burn(f, a, 0.92)
        for p, v, R, an, w, sd, life in S:
            z = t / life
            if z < 1: lump(f, *(p + v * t + (0, 230 * t * t)), R * (1 - 0.5 * z), an + w * t, clamp(1.1 - 1.6 * z), sd)
        E.draw(f); fr.append(f)
    save(OUT, "cl_burn_%d" % k, fr, tuple(o))


JOBS = {"cl_give": give, "cl_melt": melt, "cl_loom": loom, "cl_reap": reap, **{"cl_%s_%d" % (n, k): (lambda g=g, k=k: g(k)) for n, g, q in (("lamp", hung, 4), ("out", out, 4), ("reach", reach, 3), ("burn", wick, 4)) for k in range(1, q + 1)}}
if __name__ == "__main__":
    for n in sys.argv[3:] or JOBS: JOBS[n]()
