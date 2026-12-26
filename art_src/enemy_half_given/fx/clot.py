"""Blood Stands Up since Task 20.183. Usage: python -I clot.py <vfx dir> <rig dir> [fling pool rows hits]     anchor: the hero's feet
clot_fling (from FLING - 0.02): his blood leaves the blade in strands   clot_pool (20 fps, from FLING + 0.16): it lies, and shivers before it gets up   clot_one, clot_two, clot_all (_back, _front; from HIT - 0.07): it stands
up hardened, broken black shards with raw edges, wet blood running off them; they crack, the upper half topples, the rest sinks   clot_pierced, clot_impaled: the cuts in the hero"""
import math
import sys
from pathlib import Path

import numpy as np

H0 = Path(__file__).resolve().parent; sys.path[:0] = [str(H0), str(H0.parent / "rig" / "tools"), str(H0.parents[1] / "enemy_welltaster" / "fx"), str(H0.parents[1] / "enemy_gravelayer" / "fx")]
import earth as ea  # noqa: E402
import gore as go  # noqa: E402
from gash import FINE, Gash  # noqa: E402
from given_blood import FLING, G2, G3, HIT_1  # noqa: E402
from maul import HOLD, Page, film  # noqa: E402
from world import SPAN, stage  # noqa: E402

#        x, y (depth), half width, height, lean to the hero, delay
ROW1 = [(47, 1, 7, 34, -14, 0.0), (33, 5, 8, 44, -17, 0.018), (19, -3, 9, 55, -20, 0.036), (27, -7, 6, 38, -12, 0.028), (10, 7, 7, 40, -15, 0.05)]
ROW2 = [(-45, 2, 7, 36, 14, 0.0), (-32, -5, 9, 50, 18, 0.018), (-19, 5, 9, 58, 21, 0.036), (-26, 9, 6, 34, 12, 0.03), (-9, -4, 7, 44, 13, 0.05)]
GREAT = [(0, -1, 15, 112, 0, 0.0), (-15, -4, 8, 62, -9, 0.02), (16, -3, 8, 66, 9, 0.02), (-10, 7, 7, 42, -7, 0.035), (12, 8, 7, 46, 8, 0.035)]
CLOT = [(9, 7, 10), (22, 12, 18), (33, 15, 23), (50, 17, 28), (80, 20, 34), (192, 52, 58)]
W, H, X0, Y0 = 220, 176, 106, 152; LAND = 0.24; ALL = [(r, i, *b) for r, R in enumerate((ROW1, ROW2, GREAT)) for i, b in enumerate(R)]


PUD = [(float(a), float(b), float(c)) for a, b, c in zip(*(lambda q: (q.uniform(-1.3, 1.3, 23), q.uniform(-1, 1, 23), q.uniform(.22, .62, 23)))(np.random.default_rng(8)))]


class Shard(ea.Solid):
    """A blade of hardened blood: a broad foot, faces that run together to a broken point; lo / hi: the part of it that is there (a crack goes slantwise)."""
    def __init__(self, r, w, h, lo=None, hi=None, form=None):
        if form is None:
            form = []
            for s in (-1, 1):
                for k, (a, b) in enumerate(((1.0, 0.50), (0.78, 0.10))): x0, x1 = w * a * r.uniform(0.9, 1.1), w * b * r.uniform(0.7, 1.2); n = np.array([s * 2 * h, (x0 - x1) * -1.0, s * r.uniform(-0.3, 0.3) * h]); n[1] = -(x0 - x1); n /= np.linalg.norm(n); form.append((n, float(n[0] * s * x0 + n[1] * h)))
            ridge = r.uniform(-0.25, 0.25) * w                                          # two faces that meet in a crooked ridge, in front and behind
            for z in (-1, 1):
                for s in (-1, 1): n = np.array([s * r.uniform(0.75, 1.15), r.uniform(-0.10, 0.02), z * 1.0]); n /= np.linalg.norm(n); form.append((n, float(n[0] * ridge + n[1] * -h * 0.6 + abs(n[2]) * w * 0.55)))
            for _ in range(3): n = np.array([r.choice([-1, 1]) * 1.0, r.uniform(-0.25, 0.1), r.choice([-1, 1]) * r.uniform(0.6, 1.4)]); n /= np.linalg.norm(n); y = r.uniform(-0.4, 0.8) * h; form.append((n, float(abs(n[0]) * w * (0.66 + 0.3 * y / h) + n[1] * y)))
            n = np.array([r.choice([-1, 1]) * 0.80, -0.60, 0.1]); n /= np.linalg.norm(n); form.append((n, float(-n[1] * h * r.uniform(0.74, 0.86))))
        self.form = form; N, D = [f[0] for f in form] + [np.array([0, 1.0, 0]), np.array([0, -1.0, 0])], [f[1] for f in form] + [h, h]
        if lo is not None: N.append(np.array(lo[0])); D.append(lo[1])
        if hi is not None: N.append(np.array(hi[0])); D.append(hi[1])
        self.N, self.D, self.h = np.array(N, float), np.array(D, float), np.array([w, h, w]); self.mossy = False; self.name = None; self.tone = CLOT; self.o = int(r.integers(0, 200))


def spurs(r, w, h) -> list:
    """What has grown out of its sides, broken off short: (shard, its place, its turn, how high up it sits)."""
    out = []
    for i in range(int(r.integers(4, 7))):
        f = r.uniform(-0.72, 0.62); s = 1 if (i + int(r.integers(0, 2))) % 2 else -1; a = s * math.radians(r.uniform(18, 46)); hh = h * r.uniform(0.10, 0.24) * (1.15 - 0.4 * f); ww = max(1.5, w * r.uniform(0.26, 0.46)); half = w * (0.72 - 0.42 * f); ax = np.array([math.sin(a), -math.cos(a), 0]); out.append((Shard(r, ww, hh), np.array([s * half * 0.55, -f * h, r.uniform(0, 0.4) * w]) + ax * hh * 0.55, ea.rot((0, 0, 1), a), -f * h))
    return out


def fling(o, at) -> None:
    (tx, ty), (ex, ey) = at("atk_blood_1", FLING, "tip"), at("atk_blood_1", FLING - 0.03, "tip"); r = np.random.default_rng(81); w = 280; L = []
    for i, (row, k, x, y, wd, *_) in enumerate(sorted(ALL, key=lambda b: -b[2])):                         # each strand lands where a blade will stand
        g = min(1.0, i / 15); a = (tx + (ex - tx) * g, ty + (ey - ty) * g); L.append([(0.012 * i + 0.010 * j, *a, x + (3.0 + wd * .3) * j * .8, y, 7 + 4 * (k % 3) + r.uniform(-2, 2), (0.26 * wd + .5) * (1 - .15 * j) * r.uniform(.6, 1.1)) for j in range(5)])
    def spot(b, t):
        t0, x0, y0, x1, y1, arc, rr = b; u = (t - t0) / LAND; return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u * u - arc * 2.4 * u * (1 - u), rr, u)
    def draw(a, ink, t, k):
        ink.clear()
        for S in L:
            Q = [spot(b, t) for b in S]
            for (x, y, rr, u), (x2, y2, r2, u2) in zip(Q, Q[1:]):
                if 0 <= u < 1 and 0 <= u2 < 1 and math.hypot(x2 - x, y2 - y) < 30 * (1.1 - u): ink.cap((x, y), (x2, y2), max(.5, rr * .6 * (1 - .5 * u)), max(.5, r2 * .5 * (1 - .5 * u)))
            for x, y, rr, u in Q:
                if 0 <= u < 1: ink.dot((x, y), rr)
                elif 1 <= u < 1.5: z = (u - 1) / .5; [ink.dot((x + s * rr * (1 + 5 * z), y - 9 * z * (1 - z) * rr), rr * .5 * (1 - z)) for s in (-1, 1)]
        ink.paint(a)
    film(o, "clot_fling", 34, w, H, X0, Y0, lambda t, dt: None, draw)


def pool(o) -> None:
    import json
    from PIL import Image
    T0 = FLING + 0.16; rise = (HIT_1, HIT_1 + G2, HIT_1 + G2 + G3); n = int((rise[2] + 0.75 - T0) * 20); order = {(b[0], b[1]): 0.012 * i for i, b in enumerate(sorted(ALL, key=lambda b: -b[2]))}
    def draw(a, ink, k_t, k):
        t = T0 + k / 20; ink.clear(); lift = []
        for row, i, x, y, w, h, lean, dl in ALL:
            q = min(1.0, max(0.0, (t - FLING - 0.02 - order[(row, i)] - LAND) / 0.07)); g = min(1.0, max(0.0, 1 - (rise[row] - t) / 0.40)) if t < rise[row] else 0.0; end = max(0.0, (t - rise[row] - 0.50) / 0.3)
            if q > 0 and end < 1: rr = w * (1.25 if row < 2 else 1.4) * q * (1 - end); [ink.dot((x + rr * PUD[(i * 5 + row * 3 + j) % 23][0], y + rr * .30 * PUD[(i * 5 + row * 3 + j) % 23][1]), rr * PUD[(i * 5 + row * 3 + j) % 23][2], .30) for j in range(6)]; g > 0 and lift.append((x, y, w, g, i))
        for x, y, w, g, i in lift:                                                                        # what is about to stand up works under the skin
            for s in (-.5, .1, .6): z = 2.8 * g * abs(math.sin(k * 2.1 + i + s * 7)); ink.cap((x + s * w, y), (x + s * w * .9, y - z), 1.5, .7)
        ink.paint(a)
    film(o, "clot_pool", n, W, H, X0, Y0, lambda t, dt: None, draw, fps=20)


def rows(o, name, row, seed, big) -> None:
    A = 0.07; hold = 0.24 + 0.10 * big; r = np.random.default_rng(seed); B = []
    for x, y, w, h, lean, dl in row:
        hh = h * 0.56; ww = w * 0.92; whole = Shard(r, ww, hh); yc = r.uniform(-0.30, 0.0) * hh; n = np.array([r.uniform(-0.55, 0.55), 1.0, r.uniform(-0.2, 0.2)]); n /= np.linalg.norm(n); c = float(n[1] * yc); up = Shard(r, ww, hh, (n, c), form=whole.form); low = Shard(r, ww, hh, None, (-n, -c), whole.form); up.o = low.o = whole.o
        s = 1 if lean > 0 or (lean == 0 and seed % 2) else -1; B.append(dict(spurs=spurs(r, ww, hh), x=x, y=y, w=w, h=hh, a=math.atan2(lean, h) * 1.0, t=dl, S=whole, up=up, low=low, s=s, crack=A + dl + hold + r.uniform(0, .05), yc=yc, spin=s * r.uniform(2.0, 3.6), off=r.uniform(-.25, .25)))
    F = [go.Fling(r, 3 + int(2 * big), b["x"], b["y"] - 3, -math.pi / 2 + b["a"] * .6, .42, (90, 200 + 90 * big), t0=.03 + b["t"], r=(.9, 2.2), beads=8, spread=.06) for b in B]; crumbs = []
    for b in B:
        C = ea.Fall(r, [(b["crack"] + r.uniform(.0, .08), (b["x"] + r.uniform(-.7, .7) * b["w"], -b["h"] * r.uniform(.3, 1.2), b["y"] * 2), (r.uniform(-40, 40), -r.uniform(0, 60), r.uniform(-20, 20)), r.uniform(.9, 2.3, 3)) for _ in range(5)], b["crack"] + .30, CLOT, 4, 0.0); crumbs.append(C)
    def step(t, dt): [f.step(t, dt) for f in F]; [c.step(t, dt) for c in crumbs]
    def paint(front):
        def draw(a, ink, t, k):
            p = Page(a, ink)
            for b, f, c in sorted(zip(B, F, crumbs), key=lambda q: q[0]["y"]):
                if (b["y"] >= 0) != front: continue
                u = (t - .01 - b["t"]) / .065
                if u <= 0: continue
                e = (1 - (1 - min(1, u)) ** 2) * (1 + .07 * math.sin(math.pi * min(1.0, max(0.0, (u - .7) / 1.8)))); g = t - b["crack"]; R = ea.rot((0, 0, 1), b["a"]); wz = b["y"] / ea.SN * .55; ax = R @ np.array([0, -1.0, 0]); foot = np.array([b["x"], 0, wz])
                if g < 0:
                    shake = .5 * math.sin(t * 170) if g > -.05 else 0; C0 = foot + ax * (b["h"] * (2 * e - 1)) + (shake, 0, 0); b["S"].draw(p, 0, X0, Y0, C0, R, buried=True); [S.draw(p, 0, X0, Y0, C0 + R @ c, R @ q0, buried=True) for S, c, q0, _ in b["spurs"]]
                    ink.clear(); q = min(1.0, max(0, u - 1) / 3)                                         # it runs off the flanks of what has stood up
                    for j, s in enumerate((-.45, .2, .5)):
                        top = foot + ax * b["h"] * (1.5 - .35 * j - .5 * q) + R @ np.array([s * b["w"] * .7, 0, 0]); end = foot + ax * b["h"] * max(.05, 1.1 - .4 * j - 1.4 * q) + R @ np.array([s * b["w"], 0, 0])
                        if u > .8 and q < .95: ink.cap(top[:2] + (0, wz * ea.SN), end[:2] + (0, wz * ea.SN), .5, 1.1 * (1 - q) + .4)
                    ink.paint(a)
                else:
                    sink = foot + ax * (b["h"] - 2.0 * b["h"] * ea_in(g / .34)); b["low"].draw(p, 0, X0, Y0, sink, R, 1 - .7 * max(0, g - .2) / .2, buried=True); [S.draw(p, 0, X0, Y0, sink + R @ c, R @ q0, 1 - .7 * max(0, g - .2) / .2, buried=True) for S, c, q0, y0 in b["spurs"] if y0 > b["yc"]]; ang = b["spin"] * g + 9 * b["s"] * g * g; q = foot + ax * (b["h"]) + np.array([b["s"] * 26 * g, 330 * g * g, 0]); keep = 1.0 if g < .22 else 1 - (g - .22) / .14
                    if keep > 0: RR = ea.rot((0, 0, 1), ang) @ R; C1 = q + (R - RR) @ np.array([0, b["yc"], 0]); b["up"].draw(p, 0, X0, Y0, C1, RR, keep, buried=True); [S.draw(p, 0, X0, Y0, C1 + RR @ c, RR @ q0, keep, buried=True) for S, c, q0, y0 in b["spurs"] if y0 <= b["yc"]]
                c.draw(p, 0, X0, Y0, t); ink.clear(); f.draw(ink, t, .15); ink.paint(a)
        return draw
    n = int((A + hold + .52) * 60)
    film(o, name + "_back", n, W, H, X0, Y0, step, paint(False))
    r2 = np.random.default_rng(seed + 50); F[:] = [go.Fling(r2, 3 + int(2 * big), b["x"], b["y"] - 3, -math.pi / 2 + b["a"] * .6, .42, (90, 200 + 90 * big), t0=.03 + b["t"], r=(.9, 2.2), beads=8, spread=.06) for b in B]
    crumbs[:] = [ea.Fall(r2, [(b["crack"] + r2.uniform(.0, .08), (b["x"] + r2.uniform(-.7, .7) * b["w"], -b["h"] * r2.uniform(.3, 1.2), b["y"] * 2), (r2.uniform(-40, 40), -r2.uniform(0, 60), r2.uniform(-20, 20)), r2.uniform(.9, 2.3, 3)) for _ in range(5)], b["crack"] + .30, CLOT, 4, 0.0) for b in B]
    film(o, name + "_front", n, W, H, X0, Y0, step, paint(True))


def ea_in(x) -> float: x = min(1.0, max(0.0, x)); return x * x


def hits(o) -> None:
    S = [(t * .82, s) for t, s in HOLD]
    for name, seed, cuts, ang, fl in (("clot_pierced", 111, [([(14, -20), (4, -31), (-9, -47)], 3.6, 0.0), ([(15, -34), (4, -41), (-10, -55)], 2.8, .02)], -150, (2, -36, math.radians(48), 26)), ("clot_impaled", 115, [([(3, -10), (-2, -27), (3, -45), (0, -64)], 6.0, 0.0)], -90, (1, -36, math.radians(90), 44))):
        r = np.random.default_rng(seed); G = [Gash(seed + i, p, w, [(t + d, s) for t, s in (S if len(cuts) > 1 else HOLD)], (d, .05 + d), 3 if len(cuts) > 1 else 5, snap=(.09, .30), lip=1.8, peak=.42, belly=.9) for i, (p, w, d) in enumerate(cuts)]; D = go.Fling(r, 4, 0, -38, math.radians(ang), .5, (110, 230), t0=.04, r=(.8, 1.9), beads=8, spread=.05)
        def draw(a, ink, t, k, G=G, D=D, fl=fl): ink.clear(); D.draw(ink, t, .12); ink.paint(a); [g.draw(a, ink, t, hot=max(0, 1 - t / .065)) for g in G]; go.flash(a, ink, *fl, k)
        film(o, name, 38, 150, 108, 75, 88, lambda t, dt, D=D: D.step(t, dt), draw)


if __name__ == "__main__":
    o, rig = Path(sys.argv[1]), Path(sys.argv[2]); names = sys.argv[3:] or ["fling", "pool", "one", "two", "all", "hits"]
    if "fling" in names: fling(o, stage(rig, lambda c, t: SPAN))
    if "pool" in names: pool(o)
    if "one" in names: rows(o, "clot_one", ROW1, 121, 0.0)
    if "two" in names: rows(o, "clot_two", ROW2, 122, 0.0)
    if "all" in names: rows(o, "clot_all", GREAT, 123, 1.0)
    if "hits" in names: hits(o)
