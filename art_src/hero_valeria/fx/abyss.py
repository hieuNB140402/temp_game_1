"""Ashen Awakening, the change: python -I abyss.py <built rig dir> <out dir>   (numpy, scipy, Pillow). Four sheets, all with their origin on her ground at home:
  abyss_rise_back   from 0.34 s of the clip: the stones split, blood and embers are drawn into her breast, violet fire climbs her from the feet (behind her)
  abyss_rise        the same moments before her: the burning line her armour turns black under (the clip's "creep" track follows LINE)
  abyss_burst_back  from 1.12 s: the fire that was sucked into her breaks out, runs along the cracks and dies away (behind her)
  abyss_burst       before her: the heart of it hides the change of pose for some 70 ms, then opens and leaves her standing in it
The fire is uneven tongues that grow and sink, bent and eaten by noise that runs along them; flat tones, no see-through copies."""
import math, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, label, binary_dilation
RIG, OUT = sys.argv[1], Path(sys.argv[2]); HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "rig/tools")]; sys.argv = ["x", RIG, *sys.argv[3:]]
import preview as p  # noqa: E402
from fxkit import Frame, Z, cells, save  # noqa: E402
from cuts import chip  # noqa: E402
p.K = 1.0
VOID, NIGHT, VIO, BLOOD, HEART, PALE = (20, 9, 34), (54, 20, 92), (112, 44, 164), (186, 34, 66), (255, 122, 104), (255, 222, 206)
START, HUSH, BURST, END = 0.34, 1.04, 1.12, 1.98
LINE = ((0.52, 0.0), (0.66, 0.24), (0.84, 0.56), (1.02, 1.04))   # s -> how much of her (from the feet) has turned
W, H, OX, GY = 294, 236, 125, 214   # units; NW, NH: cells
NW, NH = cells(W), cells(H)
rng = np.random.default_rng(31)


def line_at(t):
    if t <= LINE[0][0]: return LINE[0][1] - 0.05
    for (a, x), (b, y) in zip(LINE, LINE[1:]):
        if t <= b: return x + (y - x) * (t - a) / (b - a)
    return LINE[-1][1]


def noise(sx, sy, seed, h=1024):
    n = gaussian_filter(np.random.default_rng(seed).standard_normal((h, NW)), (sy / Z, sx / Z), mode="wrap"); return n / n.std()


BIG, FINE, SIDE = noise(6.0, 11.0, 1), noise(2.4, 5.0, 2), noise(9.0, 9.0, 3)
YY, XX = np.mgrid[0:NH, 0:NW] * Z


def slide(n, v): return n[(np.arange(NH) + int(v / Z)) % n.shape[0]]   # the noise goes up at v cells so far


def figure(t):
    c = OUT / "mask" / ("%.4f.npy" % t)   # drawn once
    if c.exists(): return np.load(c)
    im = np.asarray(p.draw(p.r["anims"]["ashen_awakening"], t)).astype(int); on = np.abs(im - (62, 66, 82)).sum(2) > 14; m = np.zeros((NH, NW), bool)
    gx, gy = (v / p.r["scale"] for v in p.r["ground"]); ys, xs = (gy + ((np.arange(NH) + 0.5) * Z - GY) * 6).astype(int), (gx + ((np.arange(NW) + 0.5) * Z - OX) * 6).astype(int); a, b = (ys >= 0) & (ys < on.shape[0]), (xs >= 0) & (xs < on.shape[1])
    m[np.ix_(a, b)] = on[np.ix_(ys[a], xs[b])]; c.parent.mkdir(parents=True, exist_ok=True); np.save(c, m); return m


def ridge(x, seed, t, wide):
    """Uneven peaks along x (0..1), each growing and sinking in its own time: where the tongues of a fire stand."""
    r = np.random.default_rng(seed); out = np.zeros_like(x); lo, hi = x.min() - wide, x.max() + wide; c = lo
    while c < hi:
        c += wide * r.uniform(0.55, 1.25); w = wide * r.uniform(0.55, 1.05); life = r.uniform(0.16, 0.30); q = (t / life + r.random()) % 1.0; gen = int(t / life + 0.5); tall = r.uniform(0.45, 1.0) * (0.35 + 0.65 * math.sin(math.pi * q) ** 0.8) * (0.8 + 0.2 * math.sin(gen * 2.3 + c))
        out = np.maximum(out, tall * np.clip(1 - np.abs(x - c - 0.12 * wide * math.sin(t * 9 + c)) / w, 0, 1) ** 0.75)
    return out


def flame(up, x, t, tall, seed, wide=9.0, sway=1.0, flow=130.0, sharp=1.0):
    """How deep in the fire a cell is (0 = its edge, 1 = its heart). up = cells over its foot, tall = how high it stands there."""
    u = np.clip(up / np.maximum(tall, 1.0), 0, 2.0); lean = sway * (2.6 * np.sin(up / 13.0 - t * 15 + seed) + 1.5 * np.sin(up / 5.5 - t * 27 + seed * 2)) * np.clip(u, 0, 1) ** 0.8
    peak = ridge(x + lean, seed, t, wide); n = 0.6 * slide(BIG, flow * t) + 0.4 * slide(FINE, flow * 1.45 * t); body = 0.20 / sharp + (1 - 0.20 / sharp) * peak ** sharp
    v = (1.0 - (u / body) ** 0.85) * (0.30 + 0.70 * peak) - 0.17 * n * np.clip(u * 2.2, 0, 1) - 0.75 * np.exp(-np.clip(up + 1.0 + 1.2 * n, 0, 99) / 2.4) + 0.05; v[up < -1.5] = -1; v[tall < 1.5] = -1; return v


TONES = ((0.0, VOID), (0.10, NIGHT), (0.24, VIO), (0.56, BLOOD), (0.78, HEART), (0.92, PALE))


def paint(f, v, tones=TONES, only=None):
    on = v > tones[0][0]
    if only is not None: on &= only
    lab, n = label(on)
    if n: size = np.bincount(lab.ravel()); on &= size[lab] >= 4   # no dust of single cells
    for lo, col in tones: f.put(on & (v > lo), col)


def crack_arms():
    arms = []; px = OX + 57.0
    for k in range(9):
        a = math.radians(k * 40 + rng.uniform(-14, 14)); L = rng.uniform(46, 100) * (1.0 if math.cos(a) < 0.5 else 0.8); x, y = px, GY + 2.0; pts = [(x, y)]; s = 0.0; side = []
        while s < L:
            d = rng.uniform(6, 13); b = a + rng.uniform(-0.75, 0.75); x += math.cos(b) * d; y += math.sin(b) * d * 0.20; s += d; pts.append((x, min(H - 3.0, max(GY - 9.0, y))))
            if rng.random() < 0.35: c = b + rng.choice((-1, 1)) * rng.uniform(0.7, 1.2); e = rng.uniform(7, 15); side.append((len(pts) - 1, (x + math.cos(c) * e, min(H - 3.0, max(GY - 9.0, y + math.sin(c) * e * 0.2)))))
        arms.append((pts, side, rng.uniform(0, 0.08)))
    return arms


ARMS = crack_arms()


def cracks(f, t):
    """The stones split from the sword's point as it goes in, gape as the fire breaks out, and go dark."""
    wide = 1.0 + 1.5 * max(0.0, min(1.0, (t - BURST) / 0.05)) * max(0.0, 1 - (t - BURST) / 0.75); gone = max(0.0, (t - 1.62) / 0.32)
    if gone >= 1: return
    for grow, cols in ((1.9, (VOID,) * 3), (0.9, (NIGHT, VIO, BLOOD)), (0.0, (VIO, BLOOD, HEART))):
        for pts, side, late in ARMS:
            g = max(0.0, min(1.0, (t - START - late) / (0.30 if t < 0.8 else 0.01))) ** 0.7 * (0.72 if t < BURST else 1.0) * (len(pts) - 1)
            for j in range(len(pts) - 1):
                if g <= j: break
                u = min(1.0, g - j); (a, b), (c, d) = pts[j], pts[j + 1]; w = ((2.3 - 1.7 * j / len(pts)) * wide + grow) * (1 - gone); heat = 1 if (t * 7 - j * 0.6) % 3 < 1.2 else 0; heat = min(2, heat + (1 if BURST < t < BURST + 0.25 else 0))
                if grow == 0.0 and w < 0.9: continue
                f.line(a, b, a + (c - a) * u, b + (d - b) * u, w, w * 0.8, cols[heat])
                for at, e in side:
                    if at == j and u >= 1: f.line(a, b, e[0], e[1], w * 0.7, 0.6, cols[max(0, heat - 1)])


DRAWN = [(rng.uniform(0.38, 0.86), rng.uniform(math.pi * 0.94, math.pi * 2.06), rng.uniform(52, 96), rng.uniform(0.18, 0.30), rng.uniform(-0.7, 0.7), rng.uniform(0.7, 1.7), rng.random()) for _ in range(74)]


def drawn_in(f, t, cx, cy):
    """Blood and embers out of the air, on bent roads into her breast, faster the nearer."""
    for born, a, r, life, bend, w, kind in DRAWN:
        q = (t - born) / life
        if not 0 <= q < 1.12: continue
        def at(u): u = min(1.0, max(0.0, u)); e = u ** 2.1; b = a + bend * u; return cx + math.cos(b) * r * (1 - e), cy + math.sin(b) * r * 0.86 * (1 - e)
        head, tail = at(q), at(q - 0.13); col = BLOOD if kind < 0.55 else VIO if kind < 0.8 else HEART
        f.line(*tail, *head, 0.7, 0.9 + w * min(1.0, q * 3), NIGHT if kind > 0.55 else (96, 14, 40)); f.line(*at(q - 0.05), *head, 0.7, 0.4 + w * min(1.0, q * 3), col)


def rise():
    back, front = [], []; n = int(round((BURST - START) * 60)); hot = ((0.0, VIO), (0.16, BLOOD), (0.42, HEART), (0.74, PALE))
    for i in range(n):
        t = START + i / 60; m = figure(t); ys = np.nonzero(m[:, cells(OX - 30):cells(OX + 20)].any(1))[0]; top, foot = ys.min() * Z, GY + 1.0; yl = foot - (foot - top) * line_at(t)
        body = m.copy(); body[:, cells(OX + 24):] = False; cx, cy = OX + 3.0, top + (foot - top) * 0.42; k = min(1.0, max(0.0, (t - 0.44) / 0.14)); f, g = Frame(W, H), Frame(W, H)
        cracks(f, t); drawn_in(f, t, cx, cy); u = max(0.0, (t - HUSH) / (BURST - HUSH)); z = max(0.12, 1 - u ** 1.3)
        X, Y = cx + (XX - cx) / z, cy + (YY - cy) / z   # the hush: all of it goes into her breast
        env = np.exp(-(np.abs(X - OX + 1) / 31.0) ** 2.4); high = (16 + 30 * k + (foot - yl) * 1.45) * k * env
        paint(f, flame(foot + 2 - Y, X, t, high * 2.1, 3, 13.0, 1.5, 150.0, 1.7) if k > 0 else np.full((NH, NW), -1.0))
        paint(f, flame(foot + 2 - Y, X, t + 0.37, high * 1.25, 8, 8.0, 1.2, 150.0, 1.5) if k > 0 else np.full((NH, NW), -1.0))
        near = binary_dilation(body, iterations=2)
        if u == 0 and line_at(t) > -0.02:   # the burning line, with its own short tongues ahead of it
            paint(g, flame(yl + 6 + 3.0 * slide(SIDE, 90 * t)[100:101] - YY, XX, t, np.where(near, 27.0, 0.0), 5, 7.0, 0.6), hot)
            for q in range(3): e = yl + 15 + q * 9 + 3.0 * slide(BIG, 70 * t)[50 * q:50 * q + 1]; paint(g, flame(e - YY, XX, t + 0.2 * q, np.where(body & (slide(SIDE, 40 * q + 60 * t)[0:1] > 0.35), 15.0 - 3 * q, 0.0), 20 + q, 6.0, 0.5), ((0.0, NIGHT), (0.18, VIO), (0.55, BLOOD)), only=YY <= foot)
        if u > 0:
            d = np.hypot(XX - cx, YY - cy) + 0.9 * slide(FINE, 200 * t); r = 2.0 + 7.0 * u
            for w, col in ((3.2, VIO), (1.6, BLOOD), (0.0, HEART), (-2.6, PALE)): g.put(d < r + w, col)
        back.append(f); front.append(g)
    return back, front


def burst():
    back, front = [], []; cx, cy = OX + 2.0, GY - 30.0; n = int(round((END - BURST) * 60)); dx, dy = XX - cx, YY - cy; d = np.hypot(dx, dy) + 1e-6; full = np.full((NH, NW), -1.0)
    rock = [(rng.uniform(-40, 40), rng.uniform(-170, 170), rng.uniform(130, 330), rng.uniform(1.6, 4.6), rng.uniform(0.5, 0.85)) for _ in range(22)]
    ash = [(rng.uniform(0.02, 0.34), rng.uniform(-math.pi, 0.1), rng.uniform(14, 40), rng.uniform(26, 96), rng.uniform(0.35, 0.75), rng.uniform(0.8, 2.0), rng.random()) for _ in range(90)]
    for i in range(n):
        s = i / 60; t = BURST + s; f, g = Frame(W, H), Frame(W, H); cracks(f, t); ease = 1 - math.exp(-s / 0.055); old = max(0.0, (s - 0.14) / 0.50)
        # the crown: tongues that run out of her on every side and bend upwards as they go
        ang = np.arctan2(dy + 0.42 * d * min(1.0, s / 0.18), dx); up = -np.sin(ang); reach = (24 + 84 * ease + 40 * s) * (0.80 + 0.70 * np.clip(up, 0, 1) ** 1.5) * (1 - 0.35 * max(0.0, old))
        turb = 0.6 * slide(BIG, 150 * s) + 0.4 * slide(FINE, 230 * s); arc = ang * 34.0; lean = 3.0 * np.sin(d / 12.0 - s * 26) + 1.6 * np.sin(d / 5.0 - s * 41)
        peak = np.maximum(ridge(arc + lean, 41, s * 0.7, 17.0), 0.75 * ridge(arc - lean, 43, s * 0.8, 9.0)); inner = -8 + 78 * max(0.0, s - 0.07) / 0.30   # hollow from the middle: it leaves her
        v = (1.0 - (d / (reach * (0.22 + 0.78 * peak ** 1.2))) ** 1.1) * (0.42 + 0.58 * peak) - 0.15 * turb; v = np.minimum(v, (d - inner) / 9.0 - 0.10 * turb); v = np.where(v > 0, v + 0.42 * np.exp(-np.clip(d - inner - 9, 0, 99) / 16.0) * max(0.0, 1 - 1.5 * old), v) - 0.60 * old ** 1.5; v[YY > GY + 3] = -1
        # the fire that runs out over the stones
        run = 122 * (1 - math.exp(-s / 0.13)); far = np.abs(XX - OX); low = np.clip((run - far) / 14.0, 0, 1) * np.clip((far - run + 30 + 130 * s) / 18.0, 0, 1) * 52 * max(0.0, 1 - s / 0.56) * (0.6 + 0.4 * min(1.0, s / 0.1)); w = flame(GY + 3 - YY, XX, t, low * 1.25, 9, 12.0, 1.0, 130.0, 1.5)
        for x, vx, vy, r, life in rock:
            q = s / life
            if q < 1: chip(f if r < 3.0 else g, OX + x + vx * s, min(GY + 5, GY - vy * s + 430 * s * s), r * (1 - 0.3 * q), vx * s * 0.1 + r * 9, (84, 76, 98) if r < 3.0 else (60, 52, 74))
        paint(f, w); paint(f, v if s < 0.66 else full)
        for born, a, r0, go, life, r, kind in ash:
            q = (s - born) / life
            if 0 <= q < 1: e = 1 - (1 - q) ** 2; f.disc(cx + math.cos(a) * (r0 + go * e), cy + math.sin(a) * (r0 + go * e) - 16 * q * q, r * (1 - q) + 0.35, HEART if q < 0.16 else BLOOD if kind < 0.45 else VIO if q < 0.7 else NIGHT)
        hole = -1.0 if s < 0.055 else 16 + 330 * (s - 0.055)   # before her: the heart hides the change of pose, then opens
        if s < 0.17: paint(g, np.maximum(v, 1.05 - d / ((34 + 230 * s) * (0.46 + 0.70 * ridge(arc + lean, 47, s, 11.0))) - 0.12 * turb), only=np.hypot(dx, dy * 0.60) > hole * (0.92 + 0.12 * turb))
        paint(g, flame(GY + 6 - YY, XX, t + 0.5, low * 0.5, 12, 11.0)); back.append(f); front.append(g)
    return back, front


if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else ""
    a, b = rise() if which != "burst" else ([], []); c, d = burst() if which != "rise" else ([], [])
    for name, fr in (("abyss_rise_back", a), ("abyss_rise", b), ("abyss_burst_back", c), ("abyss_burst", d)):
        if fr: save(OUT, name, fr, 60, (OX, GY))
