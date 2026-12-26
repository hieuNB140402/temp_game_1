"""The Ninetieth Beat with a sun of coal and real fire (2026-12-27): python -I sun.py <rig dir> <out dir> [names]. 60 fps, px 4.96. Pivots: the hero's feet; the wounds: his chest. Clock: 0 = the blow (rise, sky: the first one).
The fire is simulated: it is fed all along the rim, driven outwards, rolls over and dies dark red (Air of shroud.py). The black sun is a crust of coal plates, bent like a ball, with the fire showing in its seams.
  cn_rise      the ring leaves his back, burning, and is the eclipse: the plates close from the rim inwards; its last frames run into
  cn_sky       the eclipse stands there (a loop without a seam)
  cn_shade_k   his shadow before it, S times as large, coal lit from behind (30 fps), and under it the beat of the sun: the seams glow, a wave of fire leaves the rim, then a smaller one; it stands up out of the floor, and falls to ash after the fifth       cn_cut_k  what the shadow's blade tears along
  cn_vein_k    the same crack in the hero's chest, opened further by every beat, and beating      cn_still  the heart stops: the fire falls in      cn_dead  a hair of ember (loop)
  cn_part      the sun in two: daylight between the halves, then they are coal and come down      cn_fall  in front: the blade, the broken floor      cn_split  the wound"""
import copy
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from blade import PX, SHOW, Blade, vp  # noqa: E402
from cinder import ASHES, EDGE, FACET, FPS, HOT, PITCH, PLATE, VOID, Embers, Fissure, clamp, dragged, field, glow, lump, out3, soot  # noqa: E402
import azkarn_ninety as mv  # noqa: E402
from kit import Frame, save  # noqa: E402
from shroud import Air  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); W, H, O = 230, 178, (58.0, 158.0); C = np.array(mv.SUN); R = 41.0; GX, S = 60.0, 1.5; HOME = mv.HOME / 4.96; CX, CY = C + O
Y, X = np.mgrid[0:H, 0:W].astype(float); X += 0.5; Y += 0.5


# ---- the crust: Voronoi plates on a ball
def crust(seed=9, n=74):
    r = np.random.default_rng(seed); a, q = r.uniform(0, math.tau, n), R * np.sqrt(r.uniform(0, 1.05, n)); P = np.stack([np.cos(a) * q, np.sin(a) * q], 1); N = int(R) + 3; y, x = np.mgrid[-N:N + 1, -N:N + 1].astype(float); x2, y2 = x + 2.0 * field(seed, *x.shape, 2.2), y + 2.0 * field(seed + 1, *x.shape, 2.2)
    d = np.stack([np.hypot(x2 - p[0], y2 - p[1]) for p in P]); o = np.sort(d, 0); near = d.argmin(0); seam = o[1] - o[0]; rr = np.hypot(x, y); z = np.sqrt(np.clip(1 - (rr / R) ** 2, 0, 1)); t = r.uniform(-0.45, 0.45, (n, 2)); lit = (-x / R + t[near, 0]) * 0.55 + (-y / R + t[near, 1]) * 0.75 + 0.15 * z
    return {"N": N, "r": rr, "lit": lit, "seam": seam, "side": lambda qx, qy: x * qx + y * qy, "g": field(seed + 2, *x.shape, 0.8)}


K = crust()


def ball(f, cx, cy, heat, shut=1.0, only=None, wear=0.0) -> np.ndarray:
    """The coal sun. heat: how the seams glow (from the rim inwards); shut 0..1: how far the plates have closed from the rim; only(K) -> mask; wear 0..1: eaten away."""
    N = K["N"]; ix, iy = int(math.floor(cx)), int(math.floor(cy)); y0, x0 = iy - N, ix - N; sy = slice(max(0, y0), min(f.a.shape[0], y0 + 2 * N + 1)); sx = slice(max(0, x0), min(f.a.shape[1], x0 + 2 * N + 1)); q = lambda a: a[sy.start - y0:sy.stop - y0, sx.start - x0:sx.stop - x0]
    m = K["r"] < R; m = m & (K["r"] + 3 * K["g"] > R * (1 - shut) * 1.1 - (4 if shut >= 1 else 0)); m = m & only(K) if only is not None else m; m = m & (K["g"] * 0.3 + 0.5 > wear * 1.3) if wear > 0 else m
    c = np.zeros((*m.shape, 3), np.uint8); L = K["lit"]; c[:] = VOID
    for k, t in ((-0.35, PITCH), (0.05, PLATE), (0.42, FACET), (0.85, EDGE)): c[L > k] = t
    s = K["seam"] < 1.5; c[s] = VOID; g = np.clip(heat * (0.25 + 1.15 * (K["r"] / R) ** 2.2) + 0.06 * K["g"], 0, 1); s2 = K["seam"] < 0.8 + 1.0 * np.clip(heat, 0, 1)
    for i, k in enumerate((0.16, 0.34, 0.52, 0.72, 0.9)): c[s2 & (g > k)] = HOT[i]
    hem = (K["r"] > R - 1.5) & (heat > 0.05); c[hem] = HOT[min(4, 1 + int(heat * 3.4))]
    T = f.a[sy, sx]; M = q(m); T[M, :3] = q(c)[M]; T[M, 3] = 255; return M


class Corona:
    """The fire round the sun, its own small weather."""

    def __init__(s, seed, thin=2.7, cx=CX, cy=CY):
        s.a = Air(W, H, seed, None, up=0.0, curl=11.0, thin=thin, drag=1.6, stir=30.0); s.c = (cx, cy); s.t = 0.0; r = np.random.default_rng(seed); s.ph = r.uniform(0, 6.28, 12); s.aim()

    def aim(s): dx, dy = X - s.c[0], Y - s.c[1]; s.d = np.hypot(dx, dy) + 1e-3; s.nx, s.ny = dx / s.d, dy / s.d; s.an = np.arctan2(dy, dx)

    def feed(s, amount=1.0, push=1.0, r=R, only=None, inward=0.0):
        t, p, a = s.t, s.ph, s.an; n = 0.5 + 0.17 * np.sin(7 * a + 1.9 * t + p[0]) + 0.15 * np.sin(11 * a - 2.7 * t + p[1]) + 0.12 * np.sin(19 * a + 4.1 * t + p[2]) + 0.10 * np.sin(31 * a - 6.0 * t + p[3]); big = 0.35 * np.maximum(0, np.cos(2.0 * a + 0.35 * math.sin(0.7 * t) + 0.6)) ** 5
        band = np.exp(-((s.d - r - 0.8) / (1.9 + 1.3 * big)) ** 2); w = band * np.clip(0.45 + 0.75 * n + 0.6 * big, 0, 1.5) * amount; w = w * only if only is not None else w; s.a.d = np.maximum(s.a.d, np.clip(w, 0, 1.45)); k = np.clip(band * 1.2, 0, 1) * min(1, amount + 0.2)
        k = k * only if only is not None else k; v = (26 + 60 * np.clip(n - 0.35, 0, 1) + 120 * big) * push; sw = 26 * np.sin(3 * a + p[4]) + 16 * np.sin(8 * a - 2 * t); s.a.u += ((s.nx * v - s.ny * sw) - s.a.u) * k * 0.5; s.a.v += ((s.ny * v + s.nx * sw) - s.a.v) * k * 0.5
        if inward: g = np.clip(s.a.d * 3, 0, 1); s.a.u -= s.nx * inward * g / FPS; s.a.v -= s.ny * inward * g / FPS

    def step(s, r=R, hollow=True, wind=1.0):
        """Besides its own whirls the fire is blown outwards for good, in some directions much further: tongues, not a rim."""
        s.a.step(); s.t += 1 / FPS; a, t, p = s.an, s.t, s.ph; w = 0.5 + 0.26 * np.sin(5 * a + 0.9 * t + p[5] + 0.05 * s.d) + 0.20 * np.sin(9 * a - 1.3 * t + p[6] - 0.07 * s.d) + 0.17 * np.sin(16 * a + 2.1 * t + p[7] + 0.09 * s.d) + 0.12 * np.sin(29 * a - 3.0 * t + p[8]); w = np.clip(w, 0, 1.15)
        V = wind * (12 + 105 * w ** 2.4) / FPS; lean = 0.32 * np.sin(2 * a + p[9]) + 0.22 * np.sin(5 * a - 0.8 * t); dx, dy = (s.nx - s.ny * lean) * V, (s.ny + s.nx * lean) * V; s.a.d = nd.map_coordinates(s.a.d, (Y - 0.5 - dy, X - 0.5 - dx), order=1, mode="constant") * (0.985 - 0.035 * (1 - np.clip(w, 0, 1)))
        if hollow: m = s.d < r - 1.5; s.a.d[m] = 0; s.a.u[m] *= 0.5; s.a.v[m] *= 0.5

    def draw(s, f, d=None, k=1.0, over=None):
        q = s.a.d if d is None else d; q = q * k + 0.09 * s.a.grain * np.clip(q * 4, 0, 1)
        for lo, c in zip((0.15, 0.27, 0.44, 0.66, 0.90), HOT): m = q > lo; f.put(m if over is None else m & over, c)


def ring(f, p, r, t, power) -> None:
    d = np.hypot(X - p[0], Y - p[1]); a = (np.arctan2(Y - p[1], X - p[0]) / math.tau * 8 + t * 1.1) % 1; tooth = np.maximum(0, 1 - np.abs(a - 0.5) * 9) * 7
    for c, k in ((HOT[1], 2.6), (HOT[2], 1.9), (HOT[3], 1.0)): k *= power; f.put((d > r - k * 0.6) & (d < r + k * 0.7 + tooth * k / 2.6), c)


def weather():
    """One run of the fire, from the ring's leaving to the loop: (frames of the rise, densities of the loop, the state in the loop where the heart stops)."""
    s = Corona(11); a0 = np.array([HOME + 6.0, -67.0]); way = lambda q: a0 * (1 - q) ** 2 + np.array([HOME - 2, -108.0]) * 2 * q * (1 - q) + C * q * q; fr, D = [], []; E = Embers(12)
    for i in range(66 + 76 + 6):
        t = i / FPS; u = clamp(t / 0.80); u = u * u * (3 - 2 * u); p = way(u) + O; r = 27 + (R - 27) * u; g = clamp((t - 0.62) / 0.40)
        if i < 66:
            s.c = tuple(p); s.aim(); s.feed(0.75 * clamp(t / 0.15) if g <= 0 else 0.75 + 0.55 * math.sin(math.pi * clamp((t - 0.66) / 0.5)) + 0.25 * g, 0.12 if g <= 0 else 0.3 + 1.6 * math.sin(math.pi * clamp((t - 0.66) / 0.5)) + 0.7 * g, r); s.a.v += -40 / FPS * np.clip(s.a.d, 0, 1) * (1 - g); s.step(r, g > 0.3, g)
            if g <= 0 and i % 2: q = E.r.uniform(0, 6.28); E.add(p[0] + r * math.cos(q), p[1] + r * math.sin(q), E.r.uniform(-20, 60), E.r.uniform(-20, 40), E.r.uniform(0.2, 0.6))
            E.step(); f = Frame(W, H); s.draw(f); ball(f, *p, 0.25 + 0.75 * math.sin(math.pi * clamp((t - 0.62) / 0.7)), out3(g)) if g > 0 else None; ring(f, p, r, t, 1 - g) if g < 1 else None; E.draw(f); fr.append(f)
        else: s.feed(1.0, 1.0); s.step()
        D.append(s.a.d.copy())
        if i == 66 + 56: stop = copy.deepcopy(s)
    L = D[66:142]
    for j in range(18): k = (j + 1) / 19; L[58 + j] = L[58 + j] * (1 - k) + D[66 - 18 + j] * k * 1.0 + 0.12 * np.minimum(L[58 + j], D[66 - 18 + j]) * math.sin(math.pi * k)      # its end is what came before its beginning
    return fr, L[::2], stop


def rise() -> None: save(OUT, "cn_rise", weather()[0], O)


def suns() -> list:
    _, L, s = weather(); fr = []
    for i, d in enumerate(L): f = Frame(W, H); s.draw(f, d); ball(f, CX, CY, 0.42 + 0.05 * math.sin(math.tau * i / len(L) * 2)); fr.append(f)
    return fr


def sky() -> None: save(OUT, "cn_sky", suns(), O, True, 30)


def still() -> None:
    s = weather()[2]; fr = []
    for i in range(30):
        t = i / FPS; s.feed(0.9 * clamp(1 - t / 0.12) + 1e-3, 0.4, inward=1500 * clamp(t / 0.1)); s.a.thin = 2.7 + 26 * t; s.step(wind=clamp(1 - t / 0.08)); f = Frame(W, H); s.draw(f); ball(f, CX, CY, 0.42 * clamp(1 - t / 0.4)); hair(f, i, clamp(t / 0.4)); fr.append(f)
    save(OUT, "cn_still", fr, O)


def hair(f, i, p=1.0) -> None:
    n = np.sin(X * 1.7 + Y * 2.3 + i // 5 * 1.9) + np.sin(X * 0.4 - Y * 0.7 + i // 5 * 2.6); d = np.hypot(X - CX, Y - CY); f.put((np.abs(d - R) < 0.6) & (n > -0.6 + (1 - p)), HOT[0]); f.put((np.abs(d - R) < 0.6) & (n > 0.7 + (1 - p)), HOT[1]); f.put((np.abs(d - R) < 0.6) & (n > 1.6), HOT[2])


def dead() -> None:
    fr = []
    for i in range(20): f = Frame(W, H); ball(f, CX, CY, 0.0); hair(f, i); fr.append(f)
    save(OUT, "cn_dead", fr, O, True, 12)


def beats() -> list:
    """One beat, 34 frames, drawn under his shadow in cn_shade_k."""
    s = Corona(21, thin=3.8); fr = []
    for i in range(34):
        t = i / FPS; k = 1.5 * max(0, 1 - t / 0.13) + 0.8 * max(0, 1 - abs(t - 0.17) / 0.05); s.feed(k, 3.4 if t < 0.1 else 2.0) if k > 0.02 else None; s.step(wind=2.2 * math.exp(-t * 3)); f = Frame(W, H); s.draw(f); h = max(math.exp(-t * 9), 0.75 * math.exp(-max(0, t - 0.17) * 9) * (t > 0.15))
        if t < 0.36: ball(f, CX, CY, 0.44 + 0.62 * h)
        fr.append(f)
    return fr


class Giant(Blade):
    def __init__(s, clip): super().__init__(RIG, clip, [[0, 0]])
    def at(s, t, point): x, y = super().at(t, point); return x * S + GX, y * S


IMG = {}
def giant(b, t) -> np.ndarray:
    d = b.d; P = {p["name"]: p for p in d["parts"]}; pose = vp.sample(b.a, min(b.a["duration"], max(0.0, t + b.a["hit"]))); Q = PX / SHOW / S; im = Image.new("RGBA", (W, H)); gx, gy = GX + O[0], O[1]
    for k in sorted(P, key=lambda k: P[k]["z"]):
        if k in d["swaps"]["halo"]: continue
        if k not in IMG: i = Image.open(RIG / P[k]["texture"]).convert("RGBA"); IMG[k] = i.crop((0, 0, i.width // d["flicker"]["frames"], i.height)) if k in d["flicker"]["parts"] else i
        a, c, e, g, x, y = b.rig.matrix(pose, k); o = P[k]["origin"]; ox, oy = o[0] - P[k]["pivot"][0], o[1] - P[k]["pivot"][1]; M = np.array([[a / Q, c / Q, (a * ox + c * oy + x - d["ground"][0]) / Q + gx], [e / Q, g / Q, (e * ox + g * oy + y - d["ground"][1]) / Q + gy], [0, 0, 1]])
        if abs(np.linalg.det(M)) > 1e-6: im.alpha_composite(IMG[k].transform((W, H), Image.AFFINE, tuple(np.linalg.inv(M)[:2].flatten()), Image.NEAREST))
    return np.asarray(im)


N1, N2 = field(31, H, W, 3.2), field(32, H, W, 1.0)


def shade(k) -> None:
    b = Giant("atk_ninety_%d" % k); L = mv.LEAD; t0 = mv.RISE if k == 1 else -L[k - 1]; t1 = mv.GAPS[k] - mv.GAPS[k - 1] - L[k] if k < 5 else 0.78; fr = []; air = Air(W, H, 33 + k, int(O[1]) + 1, up=-26.0, curl=14.0, thin=2.6, drag=1.7, stir=30.0); E = Embers(40 + k); r = np.random.default_rng(50 + k); last = None; BT = beats(); SK = suns() if k == 5 else [];      # the last one carries the sun itself: a parry holds this sheet back, and the sun with it
    gap = mv.GAPS[k - 1] - mv.GAPS[k - 2] if k > 1 else 9
    for i in range(round((t1 - t0) * 30) + 1):
        t = t0 + i / 30; f = Frame(W, H); a = giant(b, t); j = round((t if t >= 0 else t + gap) * FPS); f.a[:] = SK[i % len(SK)].a if SK and t < 0.63 else 0; q = BT[j].a if 0 <= j < len(BT) else None
        if q is not None: f.a[q[..., 3] > 0] = q[q[..., 3] > 0]
        full = a[..., 3] > 127; bt = max(0.0, 1 - t / 0.34) ** 1.6 if t >= 0 else 0.0; lum = a[..., :3].astype(int).sum(-1); hot = (a[..., 0].astype(int) > 170) & (a[..., 0].astype(int) - a[..., 2] > 70); m = full & (Y - O[1] + 2.2 * N1 < 1); n = 5 * N1 + 2 * N2; edge = None
        if k == 1: lvl = O[1] + 12 - 172 * out3((t - t0) / 0.66); edge = Y + n - lvl
        if k == 5 and t > 0.16: lvl = CY - 62 + 190 * clamp((t - 0.16) / 0.40) ** 1.2; edge = Y + n - lvl
        if edge is not None:
            m2 = m & (edge > 0); lip = m2 & (edge < 3.4); lo = last if last is not None else m2; fresh = (m2 & ~lo) if k == 1 else (lo & ~m2); ys, xs = np.nonzero(fresh); last = m2
            for q in r.permutation(len(ys))[:18]: air.blow(xs[q], ys[q], 2.8, 0.85, r.uniform(-30, 30), -40 if k == 1 else 30, 1.1); E.add(xs[q], ys[q], r.uniform(-30, 30), r.uniform(-50, 10), r.uniform(0.1, 0.4)) if q % 3 == 0 else None
            m = m2
        for _ in range(2): air.step(); E.step(air, O[1] + 1)
        f.put(nd.binary_dilation(m, iterations=2) & (Y < O[1] + 1), VOID); soot(f, air, bite=0.2 if t < t1 - 0.25 or k < 5 else (t - t1 + 0.25) * 4)
        f.put(m, VOID); f.put(m & (lum > 60), PITCH); f.put(m & (lum > 105), PLATE); f.put(m & (lum > 150), FACET); f.put(m & (lum > 215), EDGE)
        sm = nd.gaussian_filter(full.astype(float), 1.0); gy, gx = np.gradient(sm); D = np.hypot(X - CX, Y - CY) + 1e-3; e = m & ~nd.binary_erosion(full); nr = np.clip(1.25 - np.abs(D - R) / 46 + 0.5 * bt, 0, 1.6); f.put(e, HOT[1]); f.put(e & (nr > 0.70), HOT[2]); f.put(e & (nr > 1.12), HOT[3]); f.put(e & (nr > 1.45), HOT[4])
        if edge is not None: f.put(lip, HOT[1]); f.put(m & (edge < 1.6), HOT[3])
        f.a[m & hot] = a[m & hot]; E.draw(f); fr.append(f)
    save(OUT, "cn_shade_%d" % k, fr, O, fps=30)


def cut(k) -> None: save(OUT, "cn_cut_%d" % k, dragged(Giant("atk_ninety_%d" % k), W, H, O, -0.10, 0.085, 60 + k, coals=0.7, tail=0.30, n=42, sparks=0.35), O)


# ---- the crack that every beat opens further
def tree(depth_max=5):
    """[(level, a, b, width)] from the heart outwards; level = the beat that opens it"""
    r = np.random.default_rng(83); out = []; heart = np.array([1.0, -4.0])
    def grow(p, a, l, lv, w):
        if lv > depth_max: return
        q = p; n = 3
        for j in range(n): a2 = a + (0.75 if j % 2 else -0.6) * r.uniform(0.6, 1.2); q2 = q + np.array([math.cos(a2), math.sin(a2)]) * l / n; out.append((lv, q, q2, w * (1 - 0.16 * j), j / n)); q = q2
        grow(q, a + r.uniform(-0.5, 0.1), l * r.uniform(0.75, 1.0), lv + 1, w * 0.78)
        if r.random() < 0.8: grow(q, a + (1 if r.random() < 0.5 else -1) * r.uniform(0.7, 1.2), l * r.uniform(0.6, 0.9), lv + 1, w * 0.62)
    for a, l, lv, w in ((-1.95, 10.5, 1, 1.5), (1.15, 11.5, 1, 1.6), (-0.35, 8.0, 2, 1.1), (2.75, 7.5, 3, 1.0)): grow(heart, a, l, lv, w)
    return [s for s in out if abs(s[2][0]) < 25 and -40 < s[2][1] < 34]


def vein(k) -> None:
    T = [s for s in tree() if s[0] <= k]; W, H = 104, 116; o = np.array([52.0, 62.0]); air = Air(W, H, 84 + k, None, up=-30.0, curl=14.0, thin=2.8, drag=1.8, stir=28.0); E = Embers(90 + k); fr = []; r = np.random.default_rng(96 + k); new = [s for s in T if s[0] == k]
    C = [(new[r.integers(len(new))][2] + o, None, r.uniform(1.7, 3.6), r.uniform(0, 6), r.uniform(-11, 11), 1000 + 20 * k + j, r.uniform(0.28, 0.5)) for j in range(5 + 2 * k)]; C = [(p, (p - o) * r.uniform(3, 8) + r.uniform(-60, 60, 2), *q) for p, _, *q in C]
    for i in range(40):
        t = (i + 0.5) / FPS; f = Frame(W, H); h = max(math.exp(-t * 7.5), 0.85 * math.exp(-max(0, t - 0.17) * 6.5) * (t > 0.155)); gone = clamp((t - 0.38) / 0.24); op = (0.75 + 0.7 * h)
        if t < 0.05: [(E.burst(*(s[2] + o), 1, 260, math.atan2(*(s[2] - s[1])[::-1]), 0.6, (0.12, 0.42)), air.blow(*(s[2] + o), 2.6, 0.9, *((s[2] - s[1]) * 25), 1.1)) for s in new[::3 if k > 2 else 2]]
        air.step(); E.step(air); soot(f, air, bite=max(0.0, (t - 0.3) / 0.3) * 1.2)
        for ps in range(3):
            for lv, a, b, w, j in T:
                g = 1.0 if lv < k else clamp((t + 0.012) / 0.035 - j)
                if g <= 0 or (gone > 0 and (lv + j) / (k + 1) > 1.1 - gone * 1.15): continue
                e = a + (b - a) * g; z = w * op * (1.0 + 0.10 * k)
                if ps == 0: f.line(*(a + o), *(e + o), z + 1.6, z + 1.2, VOID)
                elif ps == 1: f.line(*(a + o), *(e + o), z + 0.4, z * 0.9, glow(h * 0.75) or HOT[0] if gone < 0.5 else PLATE)
                elif h > 0.3: f.line(*(a + o), *(e + o), max(0.8, z * 0.5), max(0.7, z * 0.4), glow(min(1.0, h * 1.15 - 0.07 * (lv - 1))) or HOT[1])
        if gone < 0.6: f.disc(*(o + (1, -4)), 1.0 + (0.7 + 0.25 * k) * h, glow(h * 0.8) or HOT[0]); f.disc(*(o + (1, -4)), 0.5 + (0.5 + 0.2 * k) * h, glow(min(1, h * 1.2)) or HOT[1])
        for p, v, rr, an, w, sd, life in C:
            z = t / life
            if z < 1: lump(f, *(p + v * t + (0, 220 * t * t)), rr * (1 - 0.5 * z), an + w * t, clamp(1.1 - 1.6 * z), sd)
        E.draw(f); fr.append(f)
    save(OUT, "cn_vein_%d" % k, fr, tuple(o))


D = C / np.hypot(*C); Q = np.array([-D[1], D[0]])      # the last cut: from beyond the sun, through its middle, to the hero


def part() -> None:
    r = np.random.default_rng(14); s = Corona(15, thin=5.0); s.a.up = -20.0; fr = []; E = Embers(16); side, along = (X - CX) * Q[0] + (Y - CY) * Q[1], (X - CX) * D[0] + (Y - CY) * D[1]; rag = field(17, H, W, 2.0); ch = []
    for _ in range(64): a, q = r.uniform(0, math.tau), R * math.sqrt(r.uniform(0.02, 1)); p = np.array([math.cos(a), math.sin(a)]) * q; ch.append((p, 1 if p @ Q > 0 else -1, r.uniform(2.0, 6.5), r.uniform(0, 6), r.uniform(-5, 5), 0.40 + 0.26 * r.random() + 0.10 * (1 - q / R), r.uniform(-14, 14), int(r.integers(1e6)), r.uniform(0.6, 0.95)))
    for i in range(100):
        t = i / FPS; f = Frame(W, H); o = 11 * out3(t / 0.35) + 9 * clamp(t / 0.9); z = 7 * out3(t / 0.4) + 10 * clamp(t / 0.9) ** 2; gone = clamp((t - 0.40) / 0.36); wide = (1.0 + 0.9 * o) * clamp(1 - (t - 0.34) / 0.44)
        if t < 0.42:      # daylight comes out of the cut: fire, driven along it and out to both sides
            k = clamp(1.3 - t / 0.36); w = np.exp(-(side / (1.6 + 0.5 * o)) ** 2) * (np.abs(along) < R + 30 * out3(t / 0.08)) * k; s.a.d = np.maximum(s.a.d, np.clip(w * (1.35 + 0.25 * rag), 0, 1.5)); sg = np.sign(along + 6 * rag); v = 210 * k; ss = np.sign(side) * 60 * k
            s.a.u += (D[0] * sg * v + Q[0] * ss - s.a.u) * np.clip(w, 0, 1) * 0.5; s.a.v += (D[1] * sg * v + Q[1] * ss - s.a.v) * np.clip(w, 0, 1) * 0.5
            [E.add(*(np.array([CX, CY]) + D * r.uniform(-R, R)), *(D * r.uniform(-260, 260) + Q * r.uniform(-120, 120)), r.uniform(0.2, 0.7)) for _ in range(5)]
        s.a.step(); E.step(s.a); s.draw(f)
        if wide > 0.4: tp = np.clip(1.1 - np.abs(along) / (R + 34), 0, 1) ** 0.6; q = np.abs(side) / wide / tp.clip(0.05) + 0.12 * rag; f.put((q < 1.0) & (tp > 0.12), HOT[3]); f.put((q < 0.78) & (tp > 0.12), HOT[4])
        for h in (1, -1):
            cx, cy = CX + Q[0] * h * o + D[0] * h * z, CY + Q[1] * h * o + D[1] * h * z
            if gone < 1:
                half = lambda K, h=h: K["side"](*Q) * h + 1.2 * K["g"] > 0; ball(f, cx, cy, clamp(1.0 - 0.9 * t), only=half, wear=gone)
                if t < 0.55: lip = lambda K, h=h: (np.abs(K["side"](*Q) * h + 1.2 * K["g"] - 1.2) < 1.3); M = Frame(W, H); ball(M, cx, cy, 0, only=lip, wear=gone); f.put(M.a[..., 3] > 0, HOT[4] if t < 0.25 else HOT[3])
        for p, h, zz, a, w, t0, vx, sd, life in ch:
            u = t - t0
            if 0 < u < life: q = p + Q * h * o + D * h * z + (vx * u + Q[0] * h * 26 * u, 200 * u * u); lump(f, q[0] + CX, min(q[1] + CY, O[1]), zz * (1 - 0.7 * max(0, u / life - 0.6) / 0.4), a + w * u, clamp(0.75 - 1.1 * u), sd)
        E.draw(f); fr.append(f)
    save(OUT, "cn_part", fr, O)


def fall() -> None:
    b = Blade(RIG, "atk_ninety_6", mv.PATH6); tr = dragged(b, W, H, O, -0.12, 0.08, 71, coals=0.8, tail=0.35, n=62, sparks=0.25); r = np.random.default_rng(15); E = Embers(18); air = Air(W, H, 19, int(O[1]) + 1, up=-20.0, curl=15.0, thin=2.0, drag=1.7, stir=32.0); fr = []; x0 = O[0] - 4; G = field(20, H, W, 1.5)
    F = [Fissure((x0, O[1] + 1), (x0 + x, O[1] + dy), 700 + j, w, jag=2.6, step=8.0, twigs=5, twig=10.0) for j, (x, dy, w) in enumerate(((-54, 5, 3.2), (-30, 11, 2.4), (36, 11, 2.6), (66, 4, 3.4), (8, 14, 2.0)))]; st = [(np.array([x0 + r.uniform(-32, 32), O[1]]), np.array([r.uniform(-130, 110), -r.uniform(80, 260)]), r.uniform(1.8, 6.0), r.uniform(0, 6), r.uniform(-9, 9), 1200 + j, r.uniform(0.5, 0.95)) for j in range(38)]
    for i in range(84):
        t = -0.12 + i / FPS; f = Frame(W, H)
        if 0 <= t < 0.12: [air.blow(x0 + s * (12 + 520 * t), O[1], 4.6, 1.1, s * 440, -60, 1.1) for s in (-1, 1)]; E.burst(x0, O[1] - 3, 9, 420, -math.pi / 2, 0.9, (0.25, 0.9))
        air.step(); E.step(air, O[1] + 1)
        if 0 < t < 0.95:
            h = math.exp(-t * 3.2); sh = clamp((t - 0.55) / 0.4)
            for q in F: g, al = q.sdf(f, clamp(t / 0.07), 1 - 0.8 * sh); f.put(g > -1.5 + sh, PITCH); q.fill(f, g - sh, h, G); q.twigs(f, out3(t / 0.12), glow(h * 0.7) or PITCH, 1.0) if t < 0.6 else None
        soot(f, air, bite=max(0.0, (t - 0.5) / 0.5) * 1.2)
        if -0.02 < t < 0.13:
            u = clamp((t + 0.02) / 0.15); a, e = C + D * 58, C * -0.06; w = 5.0 * (1 - u) ** 1.2
            for c, k in ((HOT[2], 1.5), (HOT[3], 1.0), (HOT[4], 0.6)): f.line(a[0] + O[0], a[1] + O[1], e[0] + O[0], e[1] + O[1], w * k * 0.5, w * k, c)
        if i < len(tr): m = tr[i].a[..., 3] > 0; f.a[m] = tr[i].a[m]
        for p, v, rr, an, w, sd, life in st:
            z = t / life
            if 0 < z < 1: q = p + v * t + (0, 330 * t * t); dn = q[1] > O[1]; lump(f, q[0], min(q[1], O[1]), rr * (1 - 0.6 * max(0, z - 0.6) / 0.4), an + w * t * (0.3 if dn else 1), clamp(0.95 - 1.5 * z), sd)
        E.draw(f); fr.append(f)
    save(OUT, "cn_fall", fr, O)


def split() -> None:
    """The whole crack bursts along the last cut; daylight stands in it for a moment."""
    W, H = 148, 156; o = np.array([74.0, 82.0]); T = tree(); F = Fissure(o + (30, -38), o + (-26, 33), 791, 6.0, jag=5.0, step=9.0, twigs=12, twig=20.0); G, N = field(792, H, W, 1.5), field(793, H, W, 3.0); a = Air(W, H, 794, None, up=-220.0, curl=11.0, thin=6.0, drag=2.2, stir=36.0); s = Air(W, H, 795, None, up=-34.0, curl=15.0, thin=1.9, drag=1.7, stir=30.0); E = Embers(796); r = np.random.default_rng(797); fr = []; d = np.array(F.d); q = np.array(F.q)
    S = [(F.pts[r.integers(1, len(F.pts) - 1)], q * r.choice([-1, 1]) * r.uniform(60, 260) + r.uniform(-60, 60, 2) - (0, 40), r.uniform(1.8, 5.2), r.uniform(0, 6), r.uniform(-11, 11), 1300 + j, r.uniform(0.35, 0.7)) for j in range(26)]
    for i in range(62):
        t = (i + 0.5) / FPS; f = Frame(W, H); run = clamp((t + 0.01) / 0.05); heat = math.exp(-max(0.0, t - 0.09) * 3.8); op = out3(t / 0.06) * (1 - 0.7 * clamp((t - 0.24) / 0.5)); gone = clamp((t - 0.38) / 0.42)
        for p in F.pts[1:-1]:
            if t < 0.16: a.blow(*p, 3.8, 1.4 * clamp(1.3 - t / 0.16), *(q * r.choice([-1, 1]) * 260 + (0, -60)), 1.1)
            if 0.16 < t < 0.34 and i % 3 == 0: s.blow(*p, 2.6, 0.85, r.uniform(-20, 20), -30, 1.1)
        if t < 0.08: [E.burst(*F.pts[r.integers(len(F.pts))], 5, 420, math.atan2(*(q * z)[::-1]), 0.6, (0.15, 0.6)) for z in (-1, 1)]
        a.step(); s.step(); E.step(a); soot(f, s, bite=max(0.0, (t - 0.45) / 0.4) * 1.2)
        for lv, p0, p1, w, j in T:
            if t < 0.55 and (lv + j) / 6 < 1.15 - gone * 1.2: f.line(*(p0 + o), *(p1 + o), w + 1.8, w + 1.4, VOID); f.line(*(p0 + o), *(p1 + o), w * 0.9, w * 0.7, glow(heat * (1.05 - 0.1 * lv)) or HOT[0])
        g, al = F.sdf(f, run, op); g = g + 0.5 * G; keep = N * 0.32 + 0.5 > gone * 1.25; f.put((g > -2.4 - 0.6 * N) & (g > -5) & keep, PITCH); f.put((g > -1.7) & (g < -0.8) & keep, glow(heat * 0.65) or PLATE); F.twigs(f, out3((t - 0.02) / 0.1), glow(heat * 0.85) or PITCH, 1.1) if gone < 0.6 else None; F.fill(f, np.where(keep, g, -9), heat, G)
        dd = a.d + 0.10 * a.grain * np.clip(a.d * 4, 0, 1); [f.put(dd > lo, c) for lo, c in zip((0.13, 0.22, 0.36, 0.56, 0.80), HOT)]
        for p, v, rr, an, w, sd, life in S:
            z = t / life
            if z < 1: lump(f, *(p + v * t + (0, 240 * t * t)), rr * (1 - 0.4 * z), an + w * t, clamp(1.1 - 1.5 * z), sd)
        E.draw(f); fr.append(f)
    save(OUT, "cn_split", fr, tuple(o))


JOBS = {"cn_rise": rise, "cn_sky": sky, "cn_still": still, "cn_dead": dead, "cn_part": part, "cn_fall": fall, "cn_split": split, **{"cn_%s_%d" % (n, k): (lambda g=g, k=k: g(k)) for n, g in (("shade", shade), ("cut", cut), ("vein", vein)) for k in range(1, 6)}}
if __name__ == "__main__":
    for n in sys.argv[3:] or JOBS: JOBS[n]()
