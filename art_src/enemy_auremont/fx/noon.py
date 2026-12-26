"""The Sun That Never Sets: python -I noon.py <out dir> [sheet ...]. Times are king_noon's (0 = the first blow). Pivot: the hero's place on the floor; the hero's pixel. The sun he bought: all the gold there is (aurum.py).
  noon_rise   it wells up out of the stone, a body of liquid gold (behind the fighters)    noon_day   it hangs there and drips, a loop    noon_close  he shuts his fist: it sets, black    noon_dark  a black crust, gold alive in its cracks, a loop
  noon_draw  what lies about goes up into it    noon_lash_1..3 a rope of it is flung down on him, noon_lash_4 three at once; noon_lash_5..8 the same out of the black sun, black with a bright edge
  noon_fall   the whole of it pulled down on him: the crust bursts, the gold inside goes out in a wave, and is drawn home into the king's chest    noon_floor  the stones under it"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import aurum as au  # noqa: E402
from aurum import Gold  # noqa: E402
from kit import save  # noqa: E402

RED, FIRE, GOLD, INK = au.TONES[3], au.TONES[4], au.TONES[6], au.TONES[0]
SX, SY, R = 57.0, -58.0, 23.0      # the sun: cells from the hero's place on the floor
W, H, CX, CY = 240, 135, 66, 124
CHEST = (CX + 110, CY - 42)
NOIR = np.array([(8, 6, 9), (8, 6, 9), (22, 16, 16), (40, 27, 18), (92, 58, 24), (212, 160, 52), (255, 244, 196)], np.uint8)      # aurum.TONES for gold that has gone black
smooth = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))


def noir(a):
    o = a.copy()
    for c, d in zip(au.PAL, NOIR): o[(a[..., :3] == c[:3]).all(-1) & (a[..., 3] > 0), :3] = d
    return o


# ---- the sun in its place, S x S round it
S = 116
_Y, _X = np.mgrid[0:S, 0:S] + 0.5 - S / 2; _Q = np.hypot(_X, _Y); _A = np.arctan2(_Y, _X)


TONGUE = [(k * math.tau / 17 + 0.10 * math.sin(k * 2.3), (k * 0.382) % 1.0, 0.27 + 0.05 * math.sin(k * 1.7), 6.0 + 3.5 * math.sin(k * 2.9) ** 2, 0.42) for k in range(17)]
def tongues(a: np.ndarray, ph: float, r: float, on: float = 1.0) -> None:
    """its fire: licks of liquid gold that swell out of the rim, bend over to a point and sink back"""
    if on <= 0: return
    m = np.zeros((S, S), bool); up = _Q - (r - 2.0)
    for an, p, w, hi, lean in TONGUE:
        u = 0.5 + 0.5 * math.sin(math.tau * (ph + p)); h = (4.5 + hi * u) * on; v = np.clip(up / h, 0, 1); sway = lean * v ** 1.6 * (0.8 + 0.5 * math.sin(math.tau * (ph + p) + 1.2)); d = (_A - an - sway + math.pi) % math.tau - math.pi; m |= (up > 0) & (up < h) & (np.abs(d) < w * (1 - v) ** 1.1)
    b = au.metal(m | (_Q < r - 1), 0.72, 0.0, thick=5.0, ripple=0.0); m &= _Q > r - 1.5; a[m] = b[m]


def sun(ph: float, cover: float = 0.0, r: float = R, burst: float = 0.0) -> np.ndarray:
    """ph goes round (0..1): the same picture comes back. cover 0..1: how far the crust has come over it, from the side of his fist; burst: its cracks open"""
    f = ph * math.tau; w = lambda i, z: au.waves((S, S), i, z); lump = math.cos(f) * w(41, 6.4) + math.sin(f) * w(42, 6.4) + 0.7 * (math.cos(2 * f + 1) * w(43, 4.2) + math.sin(2 * f + 1) * w(44, 4.2)); lump = np.roll(lump, 0, 0)
    q = _Q / (r * (1 + 0.022 * np.sin(_A * 3 + f) + 0.016 * np.sin(_A * 5 - 2 * f) + 0.010 * np.sin(_A * 8 + 3 * f))); m = q < 1; u = np.sqrt(np.maximum(0, 1 - q * q)); d = (_X * 0.80 - _Y * 0.60) / r; over = np.clip((cover * 2.5 - 1.25 + d + 0.22 * w(45, 3.4)) / 0.28, 0, 1) if cover > 0 else np.zeros((S, S))
    hot = au.metal(m, 0.555 + 0.20 * u ** 2, 0.0, high=r * u + 2.6 * lump * (0.35 + 0.65 * u), ripple=0.0); tongues(hot, ph, r, max(0.0, 1 - cover * 1.6))
    if cover < 1: b = hot[..., 3] > 0; rim = ~b & (np.roll(b, 1, 0) | np.roll(b, -1, 0) | np.roll(b, 1, 1) | np.roll(b, -1, 1)); hot[rim] = au.PAL[2]; low = b & ~(np.roll(b, -1, 0) & np.roll(b, -1, 1)); hot[low] = au.PAL[2]      # a dark edge: it hangs before a bright sky
    if cover <= 0: return hot
    stone = 2.6 * w(46, 4.8); cold = noir(au.metal(m, 0.40, 0.0, high=r * u + stone * (0.4 + 0.6 * u), ripple=0.0)); a = hot.copy(); on = m & (over >= 0.5); a[on] = cold[on]
    crack = np.minimum(np.abs(w(48, 7.5)), 1.3 * np.abs(w(49, 5.5))); live = 0.5 + 0.5 * np.sin(f * 2 + 1.7 * w(50, 9.0)); wide = 0.075 + 0.07 * live + 0.35 * burst
    for k, c in ((1.9, au.TONES[1]), (1.35, au.TONES[3]), (0.9, au.TONES[4]), (0.45 + 0.4 * burst, au.TONES[6])): a[on & (crack < wide * k) & (q < 0.96)] = (*c, 255)
    edge = m & (over > 0.02) & (over < 0.98); a[edge] = (*au.TONES[6], 255); a[on & (q > 0.93)] = (*NOIR[4], 255); a[on & (q > 0.93) & (_X * 0.5 + _Y * 0.85 < -r * 0.35)] = (*NOIR[5], 255); return a


DRIPS = ((-9.0, 0.10, 1.9), (3.5, 0.52, 2.5), (12.5, 0.80, 1.6))
def drip(a: np.ndarray, ph: float, slow: float = 2.5, sites=DRIPS) -> None:
    """under it the gold gathers, hangs, lets go and falls to the floor; slow: seconds a round takes"""
    m = np.zeros((S, S), bool)
    for x, p, z in sites:
        u = (ph + p) % 1.0; y0 = math.sqrt(R * R - x * x) - 1.0
        if u < 0.62: l = 9 * (u / 0.62) ** 2.2; al = np.clip((_Y - y0) / max(0.5, l), 0, 1); m |= (_Y > y0 - 1) & (np.hypot(_X - x, np.maximum(0, _Y - y0 - l)) < z * (0.55 + 0.55 * al ** 3) * min(1, u * 6))
        else: t = (u - 0.62) * slow; y = y0 + 9 + 0.5 * 150 * t * t; k = min(0.8, t); m |= ((_X - x) / (z * (1 - 0.25 * k))) ** 2 + ((_Y - y) / (z * (1.3 + 0.9 * k))) ** 2 < 1
    m &= _Y < 57; b = au.metal(m, 0.85, 0.0, thick=3.0, ripple=0.0); q = b[..., 3] > 0; q &= ~((a[..., 3] > 0) & (_Q < R - 2)); a[q] = b[q]


def day() -> list:
    out = []
    for k in range(40): a = sun(k / 40); drip(a, k / 40); out.append(a)
    return out


def dark() -> list:
    out = []
    for k in range(32): a = sun(k / 32, 1.0); drip(a, k / 32, 2.0, ((-6.0, 0.3, 1.3),)); out.append(a)
    return out


def close() -> list: return [sun(k / 75, max(1e-3, smooth(0.02, 0.92, k / 32))) for k in range(33)]


RW, RH, RX, RY = 126, 128, 63, 118      # noon_rise: pivot = the floor under the sun


def rise() -> list:
    """The floor cracks, gold wells up through it, and out of the pool climbs a body of it, streaming."""
    n = 80; out = []; g = Gold(-RX, RW - RX, RH + 20, seed=9, cool=0.30, g=640, soak=5.0); Y, X = np.mgrid[0:RH, 0:RW] + 0.5; X -= RX; Y -= RY; r = np.random.default_rng(2); st = [(r.uniform(-34, 34), r.uniform(0, 0.9), r.uniform(50, 130), r.uniform(1.2, 3.2), r.uniform(0, 6)) for _ in range(30)]
    for k in range(n):
        t = k / 30; y = 27 + (SY - 27) * smooth(0.18, 2.55, t); crack = 34 * smooth(0.0, 0.3, t) * (1 - smooth(1.9, 2.5, t)); up = -y      # up: height of its middle
        for _ in range(2):
            if t < 1.1: 
                for _ in range(2): g.blob(r.uniform(-1, 1) * crack * 0.85, 1.4, 1.5, 1.4, (r.uniform(-22, 22), r.uniform(30, 190) * (1 - t / 1.5)), n=4)
            if t > 0.7 and r.random() < 0.75 * (1 - smooth(1.9, 2.6, t)): a0 = r.uniform(-2.3, -0.85); h = up + R * math.sin(a0); (h > 2) and g.blob(R * math.cos(a0), h, 1.5, 2.0, (0, -12), n=4)
            g.step(1 / 60)
        a = np.zeros((RH, RW, 4), np.uint8); im = sun(k / 75); ox, oy = RX - S // 2, RY + round(y) - S // 2
        for j in range(S):
            q = j + oy
            if 0 <= q < RY + 1: row = im[j]; m = row[:, 3] > 0; a[q, ox:ox + S][m] = row[m]
        cr = crack * (0.75 + 0.25 * np.sin(X * 0.9) * np.sin(X * 0.37 + 1)); lip = 0.6 * np.sin(X * 0.7); a[(np.abs(X) < cr + 2) & (np.abs(Y - lip) < 2.4) & (a[..., 3] == 0)] = (*INK, 255); a[(np.abs(X) < cr) & (np.abs(Y - lip) < 1.4)] = (*FIRE, 255)
        au.over(a, au.flow(g, t, RW, RH, RX, RY, smooth(2.35, 2.65, t)))
        for x0, t0, v, z, sp in st:
            s_ = t - 0.05 - t0
            if s_ > 0: x, yy = x0 + x0 * 0.5 * s_, -v * s_ + 170 * s_ * s_; m = np.abs(X - x) + np.abs(Y - yy) * (0.8 + 0.4 * math.sin(sp + 7 * s_)) < z; m &= yy < 2; a[m] = (40, 34, 38, 255); a[m & (Y < yy - 0.2 * z)] = (92, 79, 74, 255)
        out.append(a)
    return out


# ---- the ropes of fire
RIM = lambda a: (SX + (R - 2) * math.cos(a), SY + (R - 2) * math.sin(a))
ON = (0.0, -30.0)
WAYS = {1: [(2.75, (6, -92), 1.0)], 2: [(2.05, (40, 6), 1.0)], 3: [(3.45, (-34, -100), 1.25)], 4: [(3.7, (-44, -96), 1.0), (2.9, (18, -58), 1.5), (1.9, (34, 14), 1.0)], 5: [(3.3, (-6, -96), 1.1)], 6: [(2.1, (24, 10), 1.0)], 7: [(2.8, (30, -62), 1.0)], 8: [(3.6, (-40, -86), 1.25)]}
LEAD, TAIL = 0.26, 0.55


def lash(k: int) -> list:
    """The head runs from the rim of the sun along a bow, winding; behind it hangs a rope of gold; it bursts on him and runs out over the floor."""
    g = Gold(-CX, W - CX, H + 40, seed=30 + k, cool=1.5 if k < 5 else 1.0, g=560, soak=9); r = np.random.default_rng(k); out = []; ways = [(RIM(a), c, z, r.uniform(0, 6)) for a, c, z in WAYS[k]]; big = k in (4, 8)

    def head(w, u): (x0, y0), (cx, cy), _, ph = w; v = 1 - u; s = math.sin(u * 9 + ph) * 5 * math.sin(math.pi * u); return v * v * x0 + 2 * v * u * cx + u * u * ON[0] + s * 0.5, v * v * y0 + 2 * v * u * cy + u * u * ON[1] + s
    for i in range(round((LEAD + TAIL) * 60)):
        t = i / 60 - LEAD; run = lambda tt: max(0.0, min(1.0, (tt + LEAD) / LEAD)) ** 1.7
        for w in ways:
            z = w[2]
            if t <= 0.001:
                u0, u1 = run(t - 1 / 60), run(t); a, b = head(w, u0), head(w, u1); d = math.dist(a, b); m = max(1, int(d / 1.9)); vx, vy = (b[0] - a[0]) * 60, -(b[1] - a[1]) * 60
                for j in range(m): v = (j + 1) / m; x, y = head(w, u0 + (u1 - u0) * v); g.blob(x, -y, z * (1.9 + 0.9 * u1), z * (1.9 + 0.9 * u1), (vx * 0.16 + r.normal(0, 14), vy * 0.16 + r.normal(0, 14)), n=3)
                (t < -0.06) and g.blob(w[0][0], -w[0][1], 2.6 * z, 2.6 * z, (0, 0), n=2)
            elif t < 0.05:
                x0, y0 = head(w, 0.88); an0 = math.atan2(-(ON[1] - y0), ON[0] - x0)
                for _ in range(6 if big else 5): an = an0 + r.normal(0, 0.95); sp = r.uniform(110, 330) * z ** 0.5; g.blob(2 * math.cos(an), -ON[1] + 2 * math.sin(an), 1.8, 1.8, (sp * math.cos(an), sp * math.sin(an)), n=4)
        g.step(1 / 120); g.step(1 / 120); a = au.flow(g, t, W, H, CX, CY, smooth(0.32, 0.54, t)); x0, y0 = [], []
        if t <= 0.001:
            for w in ways: x, y = head(w, run(t)); xo, yo = head(w, run(t) - 0.03); au.ball(a, CX + x, CY + y, 4.8 * w[2] * min(1.0, (t + LEAD) / 0.08 + 0.2), 0.9, t, ((x - xo) * 30, (y - yo) * 30))
        out.append(a if k < 5 else noir(a))
    return out


def draw() -> list:
    """While he holds it, every drop of it that lies about goes up into the black sun."""
    n = 48; r = np.random.default_rng(12); L = [(r.uniform(0, 6.28), r.uniform(56, 110), r.uniform(0, 1), r.uniform(1.1, 2.3)) for _ in range(46)]; Y, X = np.mgrid[0:H, 0:W] + 0.5; X -= CX; Y -= CY; out = []
    for k in range(n):
        m = np.zeros((H, W), bool)
        for an, d0, p, z in L:
            u = (k / n + p) % 1.0; at = lambda v: (SX + (R - 3 + (d0 - R + 3) * (1 - v ** 2.2)) * math.cos(an + 1.5 * v), SY + (R - 3 + (d0 - R + 3) * (1 - v ** 2.2)) * math.sin(an + 1.5 * v) * 0.9)
            if u > 0.97: continue
            x, y = at(u); xo, yo = at(max(0.0, u - 0.04)); d = math.hypot(x - xo, y - yo) + 1e-6; ax, ay = (x - xo) / d, (y - yo) / d; al, sd = (X - x) * ax + (Y - y) * ay, -(X - x) * ay + (Y - y) * ax; st = 1 + min(2.2, d / 2.5); zz = z * min(1.0, u * 6 + 0.2)
            if y < 0: m |= (al / (zz * st)) ** 2 + (sd / (zz * 0.9)) ** 2 < 1
        out.append(au.metal(m, 0.86, k / n, thick=3.0, ripple=0.05))
    return out


F0 = -0.30; F1 = 1.35


def fall() -> list:
    g = Gold(-CX, W - CX, H + 50, seed=77, cool=0.55, g=620, soak=2.2); r = np.random.default_rng(6); Y, X = np.mgrid[0:H, 0:W] + 0.5; X -= CX; Y -= CY; out = []; C = (CHEST[0] - CX, CY - CHEST[1])
    slabs = [(r.uniform(0, 6.28), r.uniform(80, 250), r.uniform(2.0, 6.0), r.uniform(0, 6), r.uniform(-9, 9)) for _ in range(34)]

    def at(t): u = max(0.0, min(1.0, (t - F0) / -F0)); u = u ** 2.4; return SX + (0 - SX) * u + 10 * math.sin(math.pi * u), SY + (-29 - SY) * u - 8 * math.sin(math.pi * u)
    old = at(F0)
    for i in range(round((F1 - F0) * 60)):
        t = F0 + i / 60; x1, y1 = at(t); vx, vy = (x1 - old[0]) * 60, -(y1 - old[1]) * 60
        if -0.001 <= t < 0.10:      # the crust is gone; what was inside goes out in a crown and a wave along the floor
            for _ in range(20): an = math.radians(r.uniform(-20, 200)); k = r.uniform(0.35, 1.0) * (1 - t * 4); g.blob((R - 4) * math.cos(an) * 0.8, 24 + (R - 8) * math.sin(an), 2.6, 2.6, (430 * k * math.cos(an), 40 + 330 * k * max(0, math.sin(an))), n=4)
        if t > 0.36 and len(g.p):      # and it all goes home
            k = smooth(0.36, 0.62, t); dx, dy = C[0] - g.p[:, 0], C[1] - g.p[:, 1]; d = np.hypot(dx, dy) + 1e-6; sp = 90 + 330 * k; tw = 0.35 * np.clip((d - 8) / 30, 0, 1); want = np.stack([dx / d - tw * dy / d, dy / d + tw * dx / d + 0.25 * np.clip(d / 60, 0, 1)], 1) * sp
            for _ in range(2): g.v += (want - g.v) * 0.10 * k; g.v[:, 1] -= g.g * (1 - k) / 120; g.p = g.p + g.v / 120; g.p[:, 1] = np.maximum(0.3, g.p[:, 1])
            g.streak = np.clip(g.streak + 0.6 * k / 60, 0, 1); g.age += 1 / 60; g.keep(d > 5.0)
        else: g.step(1 / 120); g.step(1 / 120)
        a = np.zeros((H, W, 4), np.uint8); a = au.over(a, au.flow(g, t, W, H, CX, CY, smooth(1.12, 1.33, t)))
        if t < 0.0:
            im = sun(0.2 + t, 1.0, R, smooth(-0.22, 0.0, t)); ox, oy = round(CX + x1) - S // 2, round(CY + y1) - S // 2; ys, xs = np.nonzero(im[..., 3]); Yy, Xx = ys + oy, xs + ox; ok = (Yy >= 0) & (Yy < H) & (Xx >= 0) & (Xx < W) & (Yy <= CY + 1); a[Yy[ok], Xx[ok]] = im[ys[ok], xs[ok]]
        elif t < 0.30: au.ball(a, CX, CY - 29, R * (1.0 + 0.30 * smooth(0, 0.05, t)) * max(0.05, 1 - max(0.0, (t - 0.07) / 0.23) ** 1.6), 1.0, t, clip=Y < 2)
        if t > 0:
            for w, v, z, sp, tr in slabs:      # slabs of the black crust, gold still along one edge
                d = R * 0.8 + v * t * (1 - 0.30 * t); x, y = d * math.cos(w), -30 + d * math.sin(w) * 0.8 + 190 * t * t
                if t < 0.80 and y < 1:
                    c, s_ = math.cos(sp + tr * t), math.sin(sp + tr * t); p, q = (X - x) * c + (Y - y) * s_, -(X - x) * s_ + (Y - y) * c; k = z * (1 - 0.5 * t); m = (np.abs(p) + 0.35 * np.abs(q) < k) & (np.abs(q) < k * 0.62); a[m] = (*NOIR[2], 255); a[m & (Y < y - 0.15 * k)] = (*NOIR[3], 255); a[m & (q > k * 0.62 - 1.0)] = (*(au.TONES[6] if t < 0.22 else au.TONES[4] if t < 0.45 else au.TONES[2]), 255)
            got = smooth(0.50, 0.66, t) * (1 - smooth(1.12, 1.33, t))
            if got > 0: au.ball(a, CHEST[0], CHEST[1], (3.4 + 0.7 * math.sin(t * 40)) * got, 1.0, t)
        old = (x1, y1); out.append(a)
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
