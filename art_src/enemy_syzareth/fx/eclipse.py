"""Syzygy: python -I eclipse.py <rig dir> <out dir> [names]. Pivot: the hero's feet. Cells of the hero's pixel; the arena is 218 wide, the hero 52 from its left edge.
  snuff   the arena going out, a piece with every blow (20 fps, from PULL)      rim_1 .. rim_6  the six likenesses of him      sky_eye  the eye (30 fps)
  the great eclipse, its shadow and the breaking of the dark: skies.py, umbral.py, ending.py"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure import SHOW, Figure, field  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import MOON, SUN, VOID, abyss, capsule, noise, west  # noqa: E402
import syzareth_eclipse as ec  # noqa: E402
from syzareth_halves import G_FLY, S_FLY  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
W, H, HX, HY = 222, 178, 54.0, 160.0
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, u)))
T = ec.IMPACT
SEED = [(196, 40), (190, 128), (120, 30), (24, 26), (138, 104), (88, 150), (44, 112)]      # the pieces, in the order they go out: the hero's own is the last
WHEN = [ec.PULL, T[1], T[2], T[3], T[4], T[5], T[6]]


def pieces() -> tuple:
    f = Frame(W, H); wx = f.x + 26 * (noise(f.x * 0.045, f.y * 0.045) - 0.5) + 8 * (noise(f.x * 0.17 + 9, f.y * 0.17) - 0.5); wy = f.y + 26 * (noise(f.x * 0.045 + 50, f.y * 0.045) - 0.5) + 8 * (noise(f.x * 0.17, f.y * 0.17 + 70) - 0.5)
    d = np.stack([np.hypot(wx - x, (wy - y) * 1.15) for x, y in SEED]); who = d.argmin(0); two = np.partition(d, 1, 0); return who, two[1] - two[0], d


def snuff() -> None:
    fps = 20.0; who, edge, dist = pieces(); fr = []
    for k in range(int((T[6] + 0.40 - ec.PULL) * fps)):
        t = ec.PULL + k / fps; f = Frame(W, H)
        for i, t0 in enumerate(WHEN):
            u = (t - t0 + 0.03) / 0.30
            if u <= 0: continue
            m = who == i; tn = SUN if i % 2 == 0 else MOON
            if u >= 1: f.put(m, VOID); near = m & (edge < 2.0) & (noise(f.x * 0.2, f.y * 0.2 + t * 2) > 0.62) & (t - t0 < 0.75); f.put(near, tn[1]); continue
            r = 74 * (1 - u ** 1.6); q = dist[i] - r + 14 * (noise(f.x * 0.12, f.y * 0.12 + t * 3) - 0.5); f.put(m & (q > 0), VOID)      # it closes like a pupil, on its own middle
            f.put(m & (q > -5) & (q <= 0), tn[1]); f.put(m & (q > -3) & (q <= 0), tn[3]); f.put(m & (q > -1.6) & (q <= 0), tn[4]); f.put(m & (edge < 1.6) & (q > 0), tn[2])
        fr.append(f)
    save(OUT, "snuff", fr, (HX, HY), fps=fps)


FIG = Figure(RIG, "twin")
LUNGE = dict(G_FLY, ty=0, ar=(96, 20, 10), rf=(96, -20, 60), head=16, tor=-26)
ARMS = dict(ec.RISE, ty=0)
DIVE = dict(ec.CUT_L, ty=0, al=(150, 14, 6), ar=(150, 14, 6), tor=-6, bel=-4, head=6, wing=20, lf=(20, 60, 40), rf=(-20, 70, -40))
SWEEP = dict(ec.CROSS_L, ty=0, al=(100, 0, 6), wing=20, wl=20)
# pose, turn (deg), mirrored, size, where his chest is at (from, at the blow, after), tones, the side the light comes from
RIM = {1: (LUNGE, -6, False, 1.75, ((150, -92), (44, -56), (8, -50)), SUN, (-0.9, -0.5)),
       2: (LUNGE, 6, True, 1.75, ((-104, -96), (-40, -58), (-2, -50)), MOON, (0.9, -0.5)),
       3: (DIVE, 172, False, 1.7, ((14, -236), (4, -118), (2, -92)), SUN, (-0.3, 0.95)),
       4: (ARMS, 0, False, 1.8, ((6, 74), (2, -14), (2, -36)), MOON, (0.2, -1.0)),
       5: (SWEEP, -14, False, 1.9, ((160, -60), (52, -66), (-10, -62)), SUN, (-1.0, 0.1)),
       6: (LUNGE, 0, False, 1.65, ((150, -70), (40, -56), (22, -54)), SUN, (-0.9, -0.4))}
LEAD = {1: 0.44, 2: 0.40, 3: 0.34, 4: 0.30, 5: 0.26, 6: 0.26}


def likeness(f: Frame, n: int, t: float, tn, turn, mir, light, way, past: list) -> None:
    spec, _, _, sc, _, _, _ = RIM[n]; lead = LEAD[n]; a, b, c = [np.array(p, float) for p in way]
    p = a + (b - a) * (0.42 * sm((t + lead) / (lead * 0.55)) + 0.58 * min(1, max(0, (t + 0.13) / 0.13)) ** 2.4) if t < 0 else b + (c - b) * (1 - math.exp(-t * 14))
    z = sc * (0.86 + 0.14 * min(1, (t + lead) / lead)) * SHOW; q = math.radians(turn); M = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]) @ np.diag([-1.0 if mir else 1.0, 1.0]) * z
    pose = FIG.pose(spec); chest = np.array(FIG.R.point(pose, "torso", (-4.0, -36.0))) - (FIG.gx, FIG.gy); o = p + (HX, HY) - M @ chest; m = FIG.mask(pose, f.a.shape[1], f.a.shape[0], M, *o, sup=2)
    if n == 4: m &= f.y < HY + 4
    if not m.any(): return
    d = field(m); gone = sm((t - 0.10) / 0.24); show = min(1, (t + lead) / 0.12); d = d - 12 * gone * noise(f.x * 0.12, f.y * 0.12 + t * 3) - 3 * gone; s = d > 0
    for j, back in ((6, 1), (3, 2)):      # where it was a moment ago: thinner and thinner rims, broken into streaks
        if len(past) > j and gone < 0.8:
            q = past[-j - 1]; br = noise(f.x * 0.05 + j, f.y * 0.30 + t * 3); e = (q > 0) & (q < 1.5) & (br > 0.46) & ~s; f.put(e, tn[back]); f.put(e & (br > 0.72), tn[min(4, back + 1)])
    past.append(d.copy())
    f.put(s, VOID); wx = 9 * noise(f.x * 0.04, f.y * 0.04); c = 0.6 * noise((f.x + wx) * 0.06 + n, (f.y - wx) * 0.08 + t * 1.2) + 0.4 * noise(f.x * 0.17, f.y * 0.21 + n); deep = s & (d > 2.5); st = (np.sin(np.floor(f.x - way[0][0] * t) * 12.9898 + np.floor(f.y) * 78.233) * 43758.5453) % 1
    f.put(deep & (c > 0.56), tn[0]); f.put(deep & (c > 0.64), tn[1]); f.put(deep & (c > 0.735), tn[2]); f.put(deep & (st > 0.988), tn[4]); f.put(deep & (st > 0.996), tn[5])
    gy, gx = np.gradient(d); L = np.hypot(gx, gy) + 1e-6; lit = -(gx * light[0] + gy * light[1]) / L; br = noise(f.x * 0.10 + n, f.y * 0.10 - t * 4); hot = max(0, 1 - abs(t) / 0.12)
    w = 1.0 + 1.5 * np.clip(lit, 0, 1) + 1.2 * hot; e = s & (d <= w); g = lit + 0.9 * (br - 0.5) - 1.2 * (1 - show); f.put(e & (g > -0.35), tn[1]); f.put(e & (g > 0.05), tn[3]); f.put(e & (g > 0.35), tn[4]); f.put(e & (g > 0.78 - 0.5 * hot), tn[5])
    at = lambda j, xy: (lambda v: (o[0] + v[0], o[1] + v[1]))(M @ (np.array(FIG.R.point(pose, j, xy)) - (FIG.gx, FIG.gy)))
    if gone < 0.7 and show >= 1:
        for xy in ((-24.0, -18.0), (-8.0, -17.0)): x, y = at("head", xy); r = 1.5 * (1 - gone); f.put((np.abs(f.x - x) / 1.7 + np.abs(f.y - y)) < r + 0.7, tn[3]); f.put((np.abs(f.x - x) / 1.7 + np.abs(f.y - y)) < r, tn[5])
        x, y = at("core", (0, 0)); rr = np.hypot(f.x - x, f.y - y); R = 3.6 * z / SHOW * 1.2; f.put((np.abs(rr - R) < 1.3) & (br > 0.35), tn[3]); f.put((np.abs(rr - R) < 0.8) & (br > 0.45), tn[5])


def burst(f: Frame, n: int, t: float) -> None:
    """The blow itself: a star of torn light on the hero, the floor split under him, slabs of the dark thrown up, all along the way the blow came."""
    if t < 0.008: return      # a line without length would fill the sheet
    r = np.random.default_rng(40 + n); tn = RIM[n][5]; two = MOON if n == 6 else tn; v = np.array(RIM[n][4][1], float) - RIM[n][4][0]; go = math.atan2(v[1], v[0]); big = 1.35 if n == 6 else 1.0; x0, y0 = HX, HY - 38
    if t < 0.24:
        for i in range(17):
            a = go + r.uniform(-0.85, 0.85) + (math.pi if i % 4 == 0 else 0); L = r.uniform(34, 92) * big * min(1, t / 0.05); z = 1 - t / 0.24; q = 10 + 60 * t; c = (tn if i % 2 else two)
            f.line(x0 + q * math.cos(a), y0 + q * math.sin(a), x0 + (q + L) * math.cos(a), y0 + (q + L) * math.sin(a), 3.6 * z * r.uniform(0.5, 1), 0.4, c[4]); f.line(x0 + q * math.cos(a), y0 + q * math.sin(a), x0 + (q + L * 0.7) * math.cos(a), y0 + (q + L * 0.7) * math.sin(a), 1.6 * z, 0.3, c[5])
    g = min(1, t / 0.07); die = sm((t - 0.18) / 0.18)
    for i in range(7):      # cracks of light in the stones
        sg = -1 if i % 2 else 1; x, y = HX + sg * 3, HY - 1 + r.uniform(-1, 3)
        for j in range(5):
            nx, ny = x + sg * r.uniform(5, 13) * big * g, y + r.uniform(-1.6, 2.2)
            if die < 1: f.line(x, y, nx, ny, 2.0 * (1 - die) * (1 - j / 6), 1.4 * (1 - die) * (1 - j / 6), (tn if sg < 0 else two)[5 if j < 2 and t < 0.12 else 4])
            x, y = nx, ny
    for i in range(int(13 * big)):
        vx, vy, z, sp = r.uniform(-150, 150), r.uniform(-260, -90), r.uniform(1.6, 4.2), r.uniform(-11, 11); x, y = HX + vx * t + r.uniform(-14, 14), HY - 3 + vy * t + 470 * t * t
        if y < HY + 2: f.shard(x, y, sp * t + i, z, VOID, tn[1], (tn if i % 2 else two)[4])


def rim(n: int) -> None:
    _, turn, mir, _, way, tn, light = RIM[n]; fr = []; h1, h2 = [], []
    for k in range(int((LEAD[n] + 0.36) * 60)):
        t = -LEAD[n] + (k + 1) / 60; f = Frame(W, H)
        if n == 6: likeness(f, 6, t, MOON, 4, True, (0.9, -0.4), tuple((-x * (0.72 if i == 0 else 1), y) for i, (x, y) in enumerate(way)), h2)
        likeness(f, n, t, tn, turn, mir, light, way, h1); burst(f, n, t); fr.append(f)
    save(OUT, "rim_%d" % n, fr, (HX, HY))


def corona() -> None:
    """Clock 0 = the start of the attack. The light of the whole arena runs in threads to the ring in his chest; it stands up behind him as a black sun with living fire round it, that leaps
    with every blow; at the end it, and every spark in the dark, falls back into him. 24 fps."""
    fps = 24.0; fr = []; r = np.random.default_rng(17); SX, SY = HX + 114, HY - 66; TH = []
    for i in range(46):
        a = r.uniform(0, math.tau); far = r.uniform(70, 190); TH.append((a, far, r.uniform(0.25, 0.80), r.uniform(0.22, 0.38), r.uniform(-0.9, 0.9), r.uniform(0.7, 1.7)))
    SP = [(r.uniform(0, math.tau), r.uniform(50, 200), r.uniform(0, 0.22), r.uniform(0.2, 0.34), r.uniform(-1.1, 1.1)) for _ in range(70)]
    for k in range(int(5.20 * fps)):
        t = (k + 0.5) / fps; f = Frame(W, H); up = sm((t - 0.42) / 0.5); down = sm((t - 4.62) / 0.42); y0 = SY + 16 * math.exp(-max(0, t - ec.PULL) * 5) * (t > ec.PULL)
        kick = sum(math.exp(-(t - T[n]) * 7) for n in range(1, 7) if t >= T[n]) + (1.3 * math.exp(-(t - ec.PULL) * 5) if t >= ec.PULL else 0); R = 40 * up * (1 - down) * (1 + 0.10 * min(1.5, kick)); q = np.hypot(f.x - SX, f.y - y0); an = np.arctan2(f.y - y0, f.x - SX); wst = west(f, SX, t * 0.4)
        if R > 1.5:
            fil = 0.55 * noise(an * 5.1 + 60 + 0.4 * np.sin(q * 0.06 - t * 3), q * 0.035 - t * 1.1) + 0.45 * noise(an * 15 + 200, q * 0.05 - t * 2.2); out = q - R; reach = (10 + 34 * np.clip(fil - 0.34, 0, 1) * 1.5) * (0.65 + 0.5 * min(1.6, kick)) * up * (1 - down) ** 0.5
            for tn, hf in ((SUN, wst), (MOON, ~wst)):
                e = hf & (out > -1); f.put(e & (out < reach) & (fil > 0.40), tn[0]); f.put(e & (out < reach * 0.78) & (fil > 0.46), tn[1]); f.put(e & (out < reach * 0.52) & (fil > 0.48), tn[2]); f.put(e & (out < reach * 0.30) & (fil > 0.44), tn[3]); f.put(e & (out < 1.6 + reach * 0.12) & (fil > 0.30), tn[4]); f.put(e & (out < 1.5 + 1.2 * min(1, kick)), tn[5])
            f.put(q < R - 0.6, VOID); c = noise(f.x * 0.06 + 9, f.y * 0.08 - t * 0.5); f.put((q < R - 3) & (c > 0.62), MOON[0]); f.put((q < R - 3) & (c > 0.72), MOON[1])
            b = 0.8 * t; bx, by = SX + R * math.cos(-2.3 + 0.25 * math.sin(b)), y0 + R * math.sin(-2.3 + 0.25 * math.sin(b)); L = (13 + 12 * min(1.5, kick)) * up * (1 - down)      # the last bead of the sun on its edge
            f.line(bx - L, by, bx + L, by, 1.6, 0.4, SUN[5]); f.line(bx, by - L * 0.8, bx, by + L * 0.8, 1.6, 0.4, SUN[5]); f.disc(bx, by, 2.6 * up * (1 - down), (255, 255, 245))
        def fall(a, far, u, bend, w):
            u0 = max(0, u - 0.30); pts = [(SX + far * (1 - v ** 2) * math.cos(a + bend * v), y0 + far * (1 - v ** 2) * math.sin(a + bend * v) * 0.8) for v in np.linspace(u0, min(1, u), 7)]; tn = SUN if math.cos(a) < 0 else MOON
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]): f.line(xa, ya, xb, yb, w * 1.7, w * 1.7, tn[3])
            for (xa, ya), (xb, yb) in list(zip(pts, pts[1:]))[2:]: f.line(xa, ya, xb, yb, w * 0.8, w * 0.8, tn[5])
        for a, far, t0, life, bend, w in TH:
            u = (t - t0) / life
            if 0 < u < 1.25: fall(a, far, u, bend, w)
        for a, far, t0, life, bend in SP:
            u = (t - 4.60 - t0) / life
            if 0 < u < 1.2: fall(a, far, u, bend, 1.0)
        if 5.0 < t < 5.2: z = 1 - (t - 5.0) / 0.2; f.line(SX - 46 * z, y0, SX + 46 * z, y0, 1.6 * z, 1.6 * z, (255, 252, 236)); f.line(SX, y0 - 22 * z, SX, y0 + 22 * z, 1.4 * z, 1.4 * z, (255, 252, 236))
        fr.append(f)
    save(OUT, "corona", fr, (HX, HY), fps=fps)


EX, EY = HX + 57, HY - 77      # the middle of the sky


def sky_eye() -> None:
    """From 1.10 s before the blow. A crack of light; it opens; it looks about; it finds him; it narrows; it opens wide."""
    fps = 30.0; fr = []; r = np.random.default_rng(3); r2 = np.random.default_rng(8); small = [(x, y, r2.uniform(5, 11), r2.uniform(-0.62, -0.30), r2.uniform(-0.35, 0.35)) for x, y in ((12, 60), (30, 24), (206, 66), (190, 22), (150, 142), (186, 122), (214, 148), (120, 158), (8, 128), (168, 164), (100, 134), (206, 98), (138, 122), (16, 96), (84, 160), (172, 96), (58, 172), (6, 24))]; vein = [(r.uniform(0, math.tau), r.uniform(0.62, 1.0), r.uniform(2, 6), r.uniform(0, 9)) for _ in range(26)]
    for k in range(int((1.10 + 0.86) * fps)):
        t = -1.10 + (k + 0.5) / fps; f = Frame(W, H); go = 0.10 * sm((t + 1.10) / 0.10) + 0.52 * sm((t + 0.90) / 0.16) + 0.16 * sm((t + 0.30) / 0.08) * (t < 0.6) + 0.26 * sm((t + 0.04) / 0.05); go *= 1 - sm((t - 0.42) / 0.16)
        if go < 0.01: fr.append(f); continue
        look = [(-1.10, (0, 0)), (-0.72, (0, 0)), (-0.66, (26, -2)), (-0.50, (26, -2)), (-0.44, (-24, 8)), (0.9, (-25, 9))]
        for (t0, a), (t1, b) in zip(look, look[1:]):
            if t0 <= t <= t1: u = sm((t - t0) / (t1 - t0)); ix, iy = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        jit = 0.7 * math.sin(t * 90) * (t > -0.36); ix, iy = EX + ix + jit, EY + iy * go; X = (f.x - EX) / 102.0; lid = np.clip(1 - np.abs(X) ** 1.9, 0, 1)
        up = 47 * go * lid ** 0.8; lo = 36 * go * lid ** 0.95; rag = 3.2 * (noise(f.x * 0.16, f.y * 0 + t * 1.5) - 0.5) + 1.6 * (noise(f.x * 0.5, f.y * 0 + 5) - 0.5); d = np.minimum(f.y - (EY - up - rag), (EY + lo + rag) - f.y); d = np.where(np.abs(X) < 1, d, -9)
        wst = west(f, ix, 0.0)
        for tn, half in ((SUN, wst), (MOON, ~wst)):
            for (a0, a1, i0) in ((-9, 0, 0),):      # rays of the lids outside
                ang = np.arctan2(f.y - EY, (f.x - EX) * 0.5); ray = noise(ang * 9 + 40, np.full_like(ang, t * 0.8)); lick = noise(ang * 21 + 7, d * 0.10 + t * 5); f.put(half & (d > -24 * ray * lick * go * 1.5 - 1) & (d <= 0) & (lick > 0.42) & (np.abs(X) < 0.985), tn[1]); f.put(half & (d > -15 * ray * lick * go * 1.5 - 1) & (d <= 0) & (lick > 0.50) & (np.abs(X) < 0.985), tn[3]); f.put(half & (d > -8 * ray * lick * go * 1.5 - 1) & (d <= 0) & (lick > 0.55) & (np.abs(X) < 0.985), tn[4]); f.put(half & (d > -13 * ray * go - 1) & (d <= 0) & (ray > 0.56) & (np.abs(X) < 0.985), tn[1]); f.put(half & (d > -6 * ray * go - 1) & (d <= 0) & (ray > 0.62) & (np.abs(X) < 0.985), tn[3])
            q = half & (d > 0); n = noise(f.x * 0.06 + 11, f.y * 0.11 + 3); f.put(q, tn[0]); f.put(q & (n + d * 0.012 > 0.70), tn[1])
        for a, l, w, ph in vein:      # veins from the lids to the iris
            x1, y1 = ix + 36 * math.cos(a), iy + 30 * math.sin(a); x0, y0 = EX + 104 * l * math.cos(a), EY + 46 * math.sin(a); tn = SUN if x0 < ix else MOON; px, py = x0, y0
            for j in range(1, 7): u = j / 6; nx, ny = x0 + (x1 - x0) * u + w * math.sin(u * 7 + ph) * (1 - u), y0 + (y1 - y0) * u + w * math.cos(u * 6 + ph) * (1 - u); on = (capsule(f, px, py, nx, ny, 0.9 - 0.3 * u, 0.8 - 0.3 * u) > 0) & (d > 1); f.put(on, tn[2]); px, py = nx, ny
        rr = np.hypot(f.x - ix, (f.y - iy) * 1.02); an = np.arctan2(f.y - iy, f.x - ix); fib = noise(an * 14 + 90, rr * 0.10 - t * 0.5) * 0.6 + noise(an * 34 + 300, rr * 0.05) * 0.4; IR = 33.0; pupil = 9 + 5 * math.sin(t * 9) * (t < -0.7) - 4 * sm((t + 0.46) / 0.06) + 17 * sm((t + 0.05) / 0.06); slit = 0.42 + 0.5 * sm((t + 0.05) / 0.06)
        for tn, half in ((SUN, wst), (MOON, ~wst)):
            q = half & (d > 0) & (rr < IR); f.put(q, tn[1]); f.put(q & (fib + (IR - rr) * 0.008 > 0.46), tn[2]); f.put(q & (fib + (IR - rr) * 0.012 > 0.62), tn[3]); f.put(q & (fib + (IR - rr) * 0.010 > 0.78), tn[4]); f.put(q & (rr > IR - 2.4), tn[0]); f.put(q & (rr > IR - 4.0) & (rr <= IR - 2.4) & (fib > 0.42), tn[4])
        pr = np.hypot((f.x - ix) / slit, (f.y - iy) / 1.28) - pupil - 2.4 * (noise(an * 6 + 7, np.full_like(an, t * 2)) - 0.5); on = d > 0
        for tn, half in ((SUN, wst), (MOON, ~wst)): f.put(half & on & (pr < 3.4), tn[3]); f.put(half & on & (pr < 2.0), tn[5])
        f.put(on & (pr < 0.4), VOID)
        for tn, half in ((SUN, wst), (MOON, ~wst)): sh = d - 7 * go; f.put(half & on & (sh < 0) & (f.y < EY) & (noise(f.x * 0.3, f.y * 0.3) > 0.35 + 0.08 * sh), VOID); f.put(half & (d > 0) & (d < 2.2), tn[3]); f.put(half & (d > 0) & (d < 1.3), tn[4])
        ring = np.abs(rr - 23.5) < 1.2; tick = (np.sin(an * 12 + t * 3.2) > 0.25); f.put((d > 2) & ring & tick & wst & (pr > 4), SUN[5]); f.put((d > 2) & ring & tick & ~wst & (pr > 4), MOON[5])
        for x, y, z, t0, tilt in small:      # they open one after another, and all of them look at him
            o = sm((t - t0) / 0.07) * (1 - sm((t - 0.40 - 0.1 * tilt) / 0.08)) * (0.72 if -0.10 < t < -0.03 else 1)
            if o < 0.05: continue
            u, v = (f.x - x) * math.cos(tilt) + (f.y - y) * math.sin(tilt), -(f.x - x) * math.sin(tilt) + (f.y - y) * math.cos(tilt); X2 = np.clip(1 - np.abs(u / z) ** 1.8, 0, 1); q = 0.52 * z * o * X2 - np.abs(v); inn = (q > 0) & (np.abs(u) < z); tn = SUN if x < EX else MOON; dx, dy = HX - x, HY - 40 - y; L = math.hypot(dx, dy) + 1e-6; px, py = x + dx / L * z * 0.36, y + dy / L * z * 0.20; rp = np.hypot(f.x - px, f.y - py)
            f.put(inn, tn[1]); f.put(inn & (rp < z * 0.44), tn[3]); f.put(inn & (rp < z * 0.36), tn[4]); f.put(inn & (np.abs(f.x - px) < z * 0.11 + 0.4) & (np.abs(f.y - py) < z * 0.38), VOID); f.put(inn & (q < 1.0), tn[5])
        fr.append(f)
    save(OUT, "sky_eye", fr, (HX, HY), fps=fps)


def dawn() -> None:
    """From 0.3 s after the blow: the dark holds; cracks of light run through it from where the hero stands; it breaks, and falls in great panes, each with a burning edge. 30 fps."""
    fps = 30.0; fr = []; r = np.random.default_rng(23); f = Frame(W, H); n = 12      # panes as glass breaks: long splinters from the blow, crossed by crooked arcs
    wx, wy = f.x - HX + 7 * (noise(f.x * 0.05, f.y * 0.05) - 0.5), f.y - HY + 40 + 7 * (noise(f.x * 0.05 + 40, f.y * 0.05) - 0.5); far = np.hypot(wx, wy); an = np.arctan2(wy, wx) % math.tau; rim = sorted((math.tau * (i + r.uniform(-0.34, 0.34)) / n) % math.tau for i in range(n)); gap = np.full_like(far, 99.0); who = np.zeros(far.shape, int); pts = []
    for i in range(n):
        a0, a1 = rim[i], rim[(i + 1) % n]; wide = (a1 - a0) % math.tau; u = ((an - a0) % math.tau); inside = u < wide; side = np.minimum(far * np.sin(np.minimum(u, 1.5)), far * np.sin(np.minimum(np.maximum(wide - u, 0), 1.5))); R = 0.0; gap = np.where(inside, side, gap)
        for lim in (r.uniform(16, 34), r.uniform(48, 74), r.uniform(92, 122), r.uniform(140, 170), 400):
            tilt = r.uniform(-0.35, 0.35); edge = lim * (1 + tilt * (u / wide - 0.5)); low = R if isinstance(R, float) else R; m = inside & (far >= low) & (far < edge); who[m] = len(pts); gap = np.where(m, np.minimum(gap, np.minimum(edge - far, far - low + (99 if isinstance(low, float) else 0))), gap); mid = (lim * 0.75); pts.append((HX + mid * math.cos(a0 + wide / 2), HY - 40 + mid * math.sin(a0 + wide / 2))); R = edge
    wst0 = f.x < HX + 40
    mv = [(r.uniform(-26, 26) + 0.30 * (x - HX), r.uniform(-60, 10), r.uniform(0.0, 0.10)) for x, y in pts]; cells = [who == i for i in range(len(pts))]; tone = [r.random() for _ in pts]
    for k in range(int(1.55 * fps)):
        t = (k + 0.5) / fps; f = Frame(W, H); crack = 230 * sm((t - 0.22) / 0.42) if t > 0.22 else 0; reach = far + 20 * (noise(f.x * 0.09, f.y * 0.09) - 0.5) < crack
        for i in sorted(range(len(pts)), key=lambda i: -math.hypot(pts[i][0] - HX, pts[i][1] - HY + 40)):
            t0 = 0.66 + 0.30 * min(1, math.hypot(pts[i][0] - HX, pts[i][1] - HY + 40) / 190) + mv[i][2]; z = t - t0; m, g, rc = cells[i], gap, reach
            if z > 0:
                dx, dy = int(round(mv[i][0] * z)), int(round(mv[i][1] * z + 430 * z * z)); shrink = 1.0 + 9 * z
                if dy > H: continue
                sh = lambda q, fill: np.pad(q, ((max(0, dy), max(0, -dy)), (max(0, dx), max(0, -dx))), constant_values=fill)[max(0, -dy):max(0, -dy) + H, max(0, -dx):max(0, -dx) + W]
                m = sh(m, False); g = sh(gap, 0.0); m = m & (g > shrink); g = g - shrink; f.put(m, VOID); tn = SUN if pts[i][0] < HX + 40 else MOON
                gl = m & (((f.x - dx) * 0.7 + (f.y - dy) + 60 * tone[i]) % 34 < 5); f.put(gl, tn[0]); f.put(m & (g < 2.6), tn[2]); f.put(m & (g < 1.5), tn[4]); f.put(m & (g < 0.8), tn[5])
            else:
                f.put(m, VOID); e = m & rc & (g < 1.1 + 1.0 * sm((t - 0.45) / 0.2))
                for tn, hf in ((SUN, wst0), (MOON, ~wst0)): f.put(e & hf, tn[3]); f.put(e & hf & (g < 1.1), tn[5])
        fr.append(f)
    save(OUT, "dawn", fr, (HX, HY), fps=fps)


def undone() -> None:
    """What the eye has looked at: the hero is not there. A hole in his place; then the light finds him again. Pivot: his chest. Clock 0 = the blow is taken."""
    w, h, cx, cy = 90, 100, 45, 48; fr = []
    for k in range(60):
        t = (k + 1) / 60; f = Frame(w, h); g = 1 - math.exp(-t * 34); u = max(0, (t - 0.62) / 0.30); q = np.hypot((f.x - cx) * 1.12, (f.y - cy - 4) * 0.84) + 7 * (noise(f.x * 0.13, f.y * 0.13 + t * 2) - 0.5) + 4 * (noise(f.x * 0.4, f.y * 0.4 + t * 5) - 0.5); s = np.minimum(36 * g - q, q - 44 * u ** 1.3 if u > 0 else 99); m = s > 0
        f.put(m, VOID); wst = west(f, cx, t); hot = max(0, 1 - t / 0.25) + (u > 0)
        for tn, hf in ((SUN, wst), (MOON, ~wst)): b = noise(f.x * 0.2 + 5, f.y * 0.2 - t * 5); f.put(m & hf & (s < 2.6) & (b + 0.4 * hot > 0.5), tn[1]); f.put(m & hf & (s < 1.8) & (b + 0.35 * hot > 0.6), tn[3]); f.put(m & hf & (s < 1.1) & (b + 0.35 * hot > 0.72), tn[5])
        fr.append(f)
    save(OUT, "undone", fr, (cx, cy))


def main() -> None:
    A = {"corona": corona, "snuff": snuff}; A.update({"rim_%d" % n: (lambda n=n: rim(n)) for n in RIM})
    for n in ONLY or A: A[n]()


if __name__ == "__main__": main()
