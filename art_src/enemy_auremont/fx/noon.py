"""The Sun That Never Sets: python -I noon.py <out dir> [sheet ...]. Times are king_noon's (0 = the first blow). Pivot: the hero's place on the floor; the hero's pixel. All of it flows (fluid.py).
  noon_rise   the sun comes up out of the stone (behind the fighters)    noon_day   it hangs there, a loop    noon_close  the dark goes over it    noon_dark  black, a loop; noon_draw  the light of the field goes into it
  noon_lash_1..3 a rope of its fire comes down on him, noon_lash_4 three at once; noon_lash_5..8 the same out of the black sun, black with a burning rim
  noon_fall   the whole sun pulled down on him, what is left of the light thrown out, and drawn home into the king's chest    noon_floor  the stones under it"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import reveal  # noqa: E402
from fluid import TONES, Fluid, drift  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, save  # noqa: E402

SX, SY, R = 57.0, -58.0, 23.0      # the sun: cells from the hero's place on the floor
W, H, CX, CY = 240, 135, 66, 124
CHEST = (CX + 110, CY - 42)
VOID = ((0.13, WINE), (0.22, RED), (0.32, FIRE), (0.42, (26, 12, 14)), (0.56, (8, 6, 10)))      # black fire: it burns only at its rim
smooth = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))


def paint(f, tones, heat=None) -> np.ndarray:
    a = np.zeros((f.h, f.w, 4), np.uint8); q = (f.q if heat is None else heat) * f.edge
    for lim, col in tones: a[q > lim] = (*col, 255)
    return a


def black(a, X, Y, x, y, r) -> None:
    q = np.hypot(X - x, Y - y); ang = np.arctan2(Y - y, X - x); on = q <= r; a[on] = (7, 5, 9, 255); a[on & (q > r - 1.2)] = (*LIGHT, 255); a[on & (q <= r - 1.2) & (q > r - 2.3)] = (*FIRE, 255); a[on & (q <= r - 2.3) & (q > r - 3.4 - 0.9 * np.sin(ang * 9))] = (*WINE, 255)


# ---- the sun in its place: its corona is one simulation, S x S around it
S = 116


def corona(n: int, mix: int, fps: int, dark: bool, seed: int) -> list:
    f = Fluid(S, S, seed, cool=3.0 if dark else 3.3, lift=8, curl=22); c = S / 2; ang = np.arctan2(f.y + 0.5 - c, f.x + 0.5 - c); q = np.hypot(f.x + 0.5 - c, f.y + 0.5 - c); ring = np.exp(-((q - R) / 1.8) ** 2); heat = []; w = 0 if mix else 40; pre = 36
    for k in range(pre + n + mix):
        t = k / fps
        for _ in range(max(1, round(48 / fps))):
            jet = 0.3 + 0.35 * np.sin(ang * 3 + 0.6 * t + 0.8) + 0.5 * np.sin(ang * 8 - 1.5 * t) + 0.55 * np.sin(ang * 13 + 2.0 * t + 2) + 0.4 * np.sin(ang * 21 - 3 * t); f.q = np.maximum(f.q, ring * np.clip((0.44 if dark else 0.62) + 0.4 * jet, 0, 1.1)); push = ring * np.clip(jet, -0.3, 2) * (34 if dark else 50)
            f.u += push * np.cos(ang) + ring * f.r.normal(0, 3, f.u.shape); f.v += push * np.sin(ang) + ring * f.r.normal(0, 3, f.u.shape); f.step(1 / 48)
        if k >= pre: heat.append(f.q * f.edge)
    if not mix: return heat
    return [heat[k + mix] if k < n - mix else heat[k + mix] * (1 - (k - n + mix + 1) / (mix + 1)) + heat[k - n + mix] * ((k - n + mix + 1) / (mix + 1)) for k in range(n)]


def disc(h: np.ndarray, ph: float, cover: float = 0.0, tones=TONES) -> np.ndarray:
    """The sun with its corona h, boiling (ph goes round); cover 0..1: how far the dark has come over it"""
    a = np.zeros((S, S, 4), np.uint8); c = S / 2; Y, X = np.mgrid[0:S, 0:S] + 0.5
    for lim, col in tones: a[h > lim] = (*col, 255)
    if cover < 1:
        reveal.SUN = 17.0; reveal.face(S, S, c, c, R, ph, a)
        if cover > 0: d = (1 - cover) * 2.15 * R; m = np.hypot(X - c - d * 0.80, Y - c + d * 0.60) <= R + 0.4; on = m & (np.hypot(X - c, Y - c) <= R); a[on] = (7, 5, 9, 255); e = on & (np.hypot(X - c - d * 0.80, Y - c + d * 0.60) > R - 1.0); a[e] = (*RED, 255)
    if cover >= 1: black(a, X, Y, c, c, R)
    return a


def day() -> list: return [disc(h, k / 40) for k, h in enumerate(corona(40, 12, 16, False, 3))]
def dark() -> list: return [disc(h, 0, 1.0, TONES[:4]) for h in corona(32, 10, 16, True, 5)]


def close() -> list:
    H1, H2 = corona(33, 0, 30, False, 3), corona(33, 0, 30, True, 5); out = []
    for k in range(33): u = smooth(0.02, 0.86, k / 32); w = smooth(0.45, 0.95, k / 32); out.append(disc(H1[k] * (1 - w) + H2[k] * w, k / 75, 1.0 if u > 0.985 else u, TONES))
    return out


RW, RH, RX, RY = 126, 128, 63, 118      # noon_rise: pivot = the floor under the sun


def rise() -> list:
    """It breaks the floor first: a line of fire, stones pushed up; then it climbs, and the fire of the edge runs off it."""
    n = 80; hs = corona(n, 0, 30, False, 3); out = []; f = Fluid(RW, RH, 9, cool=3.4, lift=130, curl=20); X, Y = f.x + 0.5 - RX, f.y + 0.5 - RY; r = np.random.default_rng(2); st = [(r.uniform(-34, 34), r.uniform(0, 1.0), r.uniform(40, 120), r.uniform(1.0, 2.8), r.uniform(0, 6)) for _ in range(26)]
    for k in range(n):
        t = k / 30; y = 27 + (SY - 27) * smooth(0.18, 2.55, t); half = math.sqrt(max(0.0, (R + 2) ** 2 - y * y)) if abs(y) < R + 2 else 0.0; crack = 34 * smooth(0.0, 0.3, t) * (1 - smooth(1.7, 2.3, t)); L = max(half, crack * 0.8)
        for _ in range(2):
            if L > 1: src = (np.abs(X) < L) & (np.abs(Y + 1.5) < 1.6); f.q = np.maximum(f.q, src * np.clip(0.5 + 0.35 * drift(RH, RW, r, 2.0), 0, 1) * (0.9 if half < 1 else 1.05)); f.u += src * np.sign(X) * 26
            f.step(1 / 60); f.q[Y > 0] = 0
        a = np.zeros((RH, RW, 4), np.uint8); im = disc(hs[k], k / 48); ox, oy = RX - S // 2, RY + round(y) - S // 2
        for j in range(S):
            q = j + oy
            if 0 <= q < RY - 1: row = im[j]; m = row[:, 3] > 0; a[q, ox:ox + S][m] = row[m]
        g = f.q * f.edge
        for lim, col in TONES: a[g > lim] = (*col, 255)
        cr = crack * (0.75 + 0.25 * np.sin(X * 0.9) * np.sin(X * 0.37 + 1)); a[(np.abs(X) < cr) & (np.abs(Y - 0.6 * np.sin(X * 0.7)) < 1.4)] = (*GOLD, 255)
        for x0, t0, v, z, sp in st:
            s = t - 0.05 - t0
            if s > 0: x, yy = x0 + x0 * 0.5 * s, -v * s + 150 * s * s; m = np.abs(X - x) + np.abs(Y - yy) * (0.8 + 0.4 * math.sin(sp + 7 * s)) < z; m &= yy < 2; a[m] = (*INK, 255); a[m & (Y > yy)] = (*FIRE, 255)
        out.append(a)
    return out


# ---- the ropes of fire
RIM = lambda a: (SX + (R - 2) * math.cos(a), SY + (R - 2) * math.sin(a))
ON = (0.0, -30.0)
WAYS = {1: [(2.75, (6, -92), 1.0)], 2: [(2.05, (40, 6), 1.0)], 3: [(3.45, (-34, -100), 1.25)], 4: [(3.7, (-44, -96), 1.0), (2.9, (18, -58), 1.5), (1.9, (34, 14), 1.0)], 5: [(3.3, (-6, -96), 1.1)], 6: [(2.1, (24, 10), 1.0)], 7: [(2.8, (30, -62), 1.0)], 8: [(3.6, (-40, -86), 1.25)]}
LEAD, TAIL = 0.26, 0.55


def lash(k: int) -> list:
    """The head runs from the rim of the sun along a bow, winding, the rope behind it hangs on to the sun until it is spent; it goes into him and out over the floor."""
    f = Fluid(W, H, 30 + k, cool=2.9, lift=46, curl=24); X, Y = f.x + 0.5 - CX, f.y + 0.5 - CY; r = np.random.default_rng(k); floor = Y > 1.5; out = []; tones = TONES if k < 5 else VOID; ways = [(RIM(a), c, z, r.uniform(0, 6)) for a, c, z in WAYS[k]]; big = k in (4, 8)

    def head(w, u): (x0, y0), (cx, cy), _, ph = w; v = 1 - u; s = math.sin(u * 9 + ph) * 5 * math.sin(math.pi * u); return v * v * x0 + 2 * v * u * cx + u * u * ON[0] + s * 0.5, v * v * y0 + 2 * v * u * cy + u * u * ON[1] + s
    n = round((LEAD + TAIL) * 60)
    for i in range(n):
        t = i / 60 - LEAD; f.cool = 0.7 if t < 0.02 else 2.5; f.lift = 14 if t < 0.02 else 44; torn, gust = drift(H, W, r, 2.4), drift(H, W, r, 5.0); sub = 8 if t < 0.02 else 3
        for j in range(sub):
            tt = t + (j + 1) / sub / 60 - 1 / 60; u = max(0.0, min(1.0, (tt + LEAD) / LEAD)) ** 1.7
            for w in ways:
                z = w[2]
                if tt <= 0.0:
                    x, y = head(w, u); xo, yo = head(w, u - 0.02); d = math.hypot(x - xo, y - yo) + 1e-6; ax, ay = (x - xo) / d, (y - yo) / d; al, sd = -((X - x) * ax + (Y - y) * ay), -(X - x) * ay + (Y - y) * ax; wide = z * (6.4 - 3.4 * np.clip(al / 13, 0, 1)) + 0.6
                    m = (al > -4 * z) * (al < 12) * np.exp(-(sd / wide) ** 4) * np.clip(0.72 + 0.45 * torn - np.clip(-al, 0, 9) * 0.1, 0, 1.15); f.q = np.maximum(f.q, m); f.u += m * (ax * 22 + gust * -ay * 34); f.v += m * (ay * 22 + gust * ax * 34)
                    q = np.hypot(X - w[0][0], Y - w[0][1]); f.q = np.maximum(f.q, np.exp(-(q / (3.6 * z)) ** 2) * 0.95)
                elif tt < 0.10:
                    x, y = ON; b = np.exp(-(((X - x) / (6.5 * z)) ** 2 + ((Y - y) / (6.5 * z)) ** 2)); xo, yo = head(w, 0.9); d = math.hypot(x - xo, y - yo); ax, ay = (x - xo) / d, (y - yo) / d; s = 1 - tt / 0.10; sd = -(X - x) * ay + (Y - y) * ax; pw = (560 if big else 400) * s
                    f.q = np.maximum(f.q, b * 1.15); f.u += b * (ax * pw * 0.5 + np.sign(sd) * -ay * pw * 0.32); f.v += b * (ay * pw * 0.5 + np.sign(sd) * ax * pw * 0.32)
            f.step(1 / 60 / sub); f.q[floor] = 0; f.v[floor] = np.minimum(0, f.v[floor])
        out.append(paint(f, tones))
    return out


def draw() -> list:
    """While he holds it, everything that still shines goes up into the black sun."""
    n = 48; r = np.random.default_rng(12); L = [(r.uniform(0, 6.28), r.uniform(56, 110), r.uniform(0, 1), r.uniform(0.8, 1.5)) for _ in range(64)]; Y, X = np.mgrid[0:H, 0:W] + 0.5; X -= CX; Y -= CY; out = []
    for k in range(n):
        a = np.zeros((H, W, 4), np.uint8)
        for an, d0, p, z in L:
            u = (k / n + p) % 1.0
            for back in (0.0, 0.035, 0.07):
                v = max(0.0, u - back); d = R + (d0 - R) * (1 - v ** 2.2); w = an + 1.5 * v; x, y = SX + d * math.cos(w), SY + d * math.sin(w) * 0.9
                if y < 0 and u < 0.97: a[(np.abs(X - x) < z * (1 - back * 7)) & (np.abs(Y - y) < z * (1 - back * 7))] = (*(WINE if u < 0.35 or back > 0.05 else RED if u < 0.65 or back else GOLD), 255)
        out.append(a)
    return out


F0 = -0.30; F1 = 1.35


def fall() -> list:
    f = Fluid(W, H, 77, cool=2.0, lift=20, curl=24); X, Y = f.x + 0.5 - CX, f.y + 0.5 - CY; floor = Y > 1.5; out = []; r = np.random.default_rng(6); q0 = np.hypot(X, Y + 30); ang = np.arctan2(Y + 30, X); teeth = np.clip(0.45 + 0.5 * np.sin(ang * 5 + 0.6) + 0.5 * np.sin(ang * 11 + 2) + 0.4 * np.sin(ang * 17), 0, 2)
    cd = np.hypot(X + CX - CHEST[0], Y + CY - CHEST[1]); st = [(r.uniform(0, 6.28), r.uniform(70, 200), r.uniform(1.2, 3.4), r.uniform(0, 6)) for _ in range(54)]

    def at(t): u = max(0.0, min(1.0, (t - F0) / -F0)); u = u ** 2.4; return SX + (0 - SX) * u + 10 * math.sin(math.pi * u), SY + (-29 - SY) * u - 8 * math.sin(math.pi * u)
    old = at(F0)
    for i in range(round((F1 - F0) * 60)):
        t = F0 + i / 60; torn = drift(H, W, r, 2.0); gust = drift(H, W, r, 4.0); f.cool = 1.5 if t < 0.3 else 1.25 if t < 0.8 else 3.0; x1, y1 = at(t); rr = R if t < 0 else R * (1.0 + 0.25 * smooth(0, 0.06, t)) if t < 0.13 else R * 1.25 * max(0.0, 1 - ((t - 0.13) / 0.24) ** 1.5) if t < 0.37 else 0.0; sub = 5 if -0.12 < t < 0.2 else 3
        for j in range(sub):
            u = (j + 1) / sub; x, y = old[0] + (x1 - old[0]) * u, old[1] + (y1 - old[1]) * u; q = np.hypot(X - x, Y - y); an = np.arctan2(Y - y, X - x); sink = None
            if t < 0.13:
                ring = np.exp(-((q - rr) / 1.9) ** 2); jet = 0.4 + 0.5 * np.sin(an * 7 - 6 * t) + 0.5 * np.sin(an * 12 + 8 * t); f.q = np.maximum(f.q, ring * np.clip(0.62 + 0.4 * jet, 0, 1.1) * np.clip(0.8 + 0.3 * torn, 0, 1.2)); f.u += ring * np.clip(jet, -0.2, 2) * np.cos(an) * 26; f.v += ring * np.clip(jet, -0.2, 2) * np.sin(an) * 26
            if 0.0 <= t < 0.20: s = (1 - t / 0.20) ** 0.6; tt2 = teeth * np.clip(0.75 + 0.75 * torn, 0, 2.2); b = np.exp(-((q0 - R * 1.0) / 6) ** 2); f.q = np.maximum(f.q, b * np.clip(0.15 + 0.75 * tt2, 0, 1.2)); f.u += b * (tt2 * np.cos(ang) * 420 - np.sin(ang) * gust * 150) * s; f.v += b * (tt2 * np.sin(ang) * 330 + np.cos(ang) * gust * 150) * s
            if t > 0.40: k = smooth(0.34, 0.52, t) * (1 - smooth(1.15, 1.32, t)); sink = -np.exp(-(cd / 6.0) ** 2) * 60 * k; dx, dy = CHEST[0] - CX - X, CHEST[1] - CY - Y; d = cd + 6; hot = np.clip(f.q, 0, 1); f.u += (dx / d * 62 - dy / d * 22) * hot * k; f.v += (dy / d * 62 + dx / d * 22) * hot * k; f.q *= 1 - 0.010 * smooth(0.8, 1.2, t) * 3
            f.step(1 / 60 / sub, sink); f.q[floor] = 0; f.v[floor] = np.minimum(0, f.v[floor])
        old = (x1, y1); a = paint(f, TONES)
        if rr > 1.5: black(a, X, Y + 0.0, x1, y1, rr); a[Y > 1.5] = 0
        if t > 0:
            for w, v, z, sp in st:      # splinters of the black sun
                d = R * 0.7 + v * t * (1 - 0.35 * t); x, y = d * math.cos(w), -30 + d * math.sin(w) * 0.8 + 120 * t * t
                if t < 0.85 and y < 1 and d > rr: m = np.abs(X - x) + np.abs(Y - y) * (0.8 + 0.4 * math.sin(sp + 12 * t)) < z * (1 - t * 0.7); a[m] = (*INK, 255); a[m & (Y > y + z * 0.2)] = (*(GOLD if t < 0.25 else FIRE if t < 0.5 else RED), 255)
        out.append(a)
    return out


def ground() -> list:
    """The floor under it goes down like a dish: broken rings and torn cracks, alight, and they cool."""
    r = np.random.default_rng(8); Y, X = np.mgrid[0:70, 0:W] + 0.5; X -= CX; Y -= 44; out = []; q = np.hypot(X, Y * 3.4); an = np.arctan2(Y * 3.4, X); wob = 3.0 * np.sin(an * 5 + 1) + 2.0 * np.sin(an * 11); brk = np.sin(an * 7 + 2) + np.sin(an * 13 + 0.5); arms = []
    for _ in range(13):
        a0 = r.uniform(0, 6.28); p = [(16 * math.cos(a0), 16 * math.sin(a0) / 3.4)]; d = 16.0; L = r.uniform(40, 78)
        while d < L: s = r.uniform(4, 8); d += s; a0 += r.uniform(-0.35, 0.35); p.append((p[-1][0] + s * math.cos(a0), p[-1][1] + s * math.sin(a0) / 3.4))
        arms.append(p)
    for k in range(80):
        t = k / 60; a = np.zeros((70, W, 4), np.uint8); g = min(1.0, t / 0.10); fade = smooth(0.9, 1.32, t); glow = max(0.0, 1 - t / 0.75)
        for rad, b in ((17, -9), (31, -0.7), (47, 0.1)):
            if rad < 60 * g and fade < 0.8 - rad / 120: m = np.abs(q - rad - wob) < 1.9; m &= brk > b; a[m] = (12, 9, 10, 255); a[np.roll(m, 1, 0) & ~m] = (74, 64, 54, 255); h = glow * 1.15 - rad / 90; a[m & (np.abs(q - rad - wob) < 1.0) & (h > 0)] = (*(GOLD if h > 0.6 else FIRE if h > 0.3 else RED), 255)
        for p in arms:
            for i, ((x0, y0), (x1, y1)) in enumerate(zip(p, p[1:])):
                f = i / len(p)
                if f > g or fade > 1 - f * 0.8: continue
                d = math.hypot(x1 - x0, y1 - y0) + 1e-6; w = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / d / d, 0, 1); e = np.hypot(X - x0 - w * (x1 - x0), (Y - y0 - w * (y1 - y0)) * 1.5); th = 1.8 * (1 - f) + 0.6; a[e < th] = (12, 9, 10, 255); h = glow * 1.2 - f; a[(e < th * 0.55) & (h > 0)] = (*(GOLD if h > 0.7 else FIRE if h > 0.35 else RED), 255)
        out.append(a)
    return out


JOBS = {"noon_rise": (rise, (RX, RY), False, 30), "noon_day": (day, (S // 2, S // 2), True, 16), "noon_close": (close, (S // 2, S // 2), False, 30), "noon_dark": (dark, (S // 2, S // 2), True, 16), "noon_draw": (draw, (CX, CY), True, 30),
        **{"noon_lash_%d" % k: ((lash, k), (CX, CY), False, 60) for k in range(1, 9)}, "noon_fall": (fall, (CX, CY), False, 60), "noon_floor": (ground, (CX, 44), False, 60)}


def run(a) -> None: out, n = a; j = JOBS[n]; fr = j[0][0](j[0][1]) if isinstance(j[0], tuple) else j[0](); save(out, n, fr, j[1], j[2], j[3])


if __name__ == "__main__":
    Path(sys.argv[1]).mkdir(parents=True, exist_ok=True)
    with Pool(4) as p: p.map(run, [(Path(sys.argv[1]), n) for n in (sys.argv[2:] or JOBS)], chunksize=1)
