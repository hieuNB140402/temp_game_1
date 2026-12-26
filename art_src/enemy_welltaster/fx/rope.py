"""The Well Rope: his own tail, running out long. The picture's tail is laid straight once (a strip: along it, across it) and bent along a new line in every frame; its root and its barb keep their
size, the rings between them are repeated. Own cells (3.31 pt), from the point between his feet. Usage: python -I rope.py <rig.json> <vfx dir> (needs out/matte.png of the build: argv[3])"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1] / "rig/tools")]
import cut_parts as cp  # noqa: E402
import fel  # noqa: E402
import wt_attacks as wa  # noqa: E402
from rigpath import RigPath  # noqa: E402

FPS = 30
W, H, CX, CY = 330, 206, 236, 170        # the sheet; the point between his feet in it
HERO = -561.6 / 3.31                     # the hero's place
N = 9                                    # control points of a line
TIP = 1.7                                # the barb is seen from far off: larger there
ROOT, BARB, HALF = 22.0, 80.0, 9


def spline(P: np.ndarray, step: float = 0.3) -> np.ndarray:
    """a smooth line through the points, evenly walked"""
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(len(P) - 1): a, b, c, d = Q[i:i + 4]; u = np.linspace(0, 1, 40, endpoint=False)[:, None]; out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    L = np.vstack(out + [P[-1:]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; n = int(s[-1] / step); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, L[:, 0]), np.interp(t, s, L[:, 1])], 1)


def strip(matte: str) -> tuple:
    _, pics = cp.cut(Path(matte)); A = np.zeros((128, 128, 4), np.uint8)
    for n in cp.TAIL: m = pics[n][..., 3] > 0; A[m] = pics[n][m]
    L = spline(np.array(cp.PATH, float) + 0.5, 0.25); d = np.gradient(L, axis=0); d /= np.hypot(*d.T)[:, None]; v = np.arange(-HALF, HALF + 0.01, 0.25); X = L[:, None, 0] - d[:, None, 1] * v; Y = L[:, None, 1] + d[:, None, 0] * v; X, Y = (np.clip(q, 0, 127).astype(int) for q in (X, Y)); T = A[Y, X]
    wide = np.array([max(1.5, np.abs(v[t[:, 3] > 0]).max() if (t[:, 3] > 0).any() else 1.5) for t in T]); return T, np.convolve(np.pad(wide, 12, "edge"), np.ones(25) / 25, "valid"), len(L) * 0.25


def along(s: np.ndarray, total: float, own: float) -> np.ndarray:
    """Where in the strip a place on the long tail takes its picture from."""
    mid = BARB - ROOT; run = max(1e-6, total - ROOT - (own - BARB) * TIP); q = (s - ROOT) % (2 * mid * 0.5); half = mid * 0.5; tri = np.where(q < half, q, 2 * half - q); return np.where(s < ROOT, s, np.where(s > total - (own - BARB) * TIP, own - (total - s) / TIP, ROOT + half * 0.5 + tri if run > mid * 1.15 else ROOT + (s - ROOT) / run * mid))


BONE = ((34, 24, 26), (66, 48, 40), (108, 82, 60), (158, 126, 88))      # his claws and horns
BLADE = 21.0                             # the hook at its end


class Tail:
    def __init__(self, matte: str): self.T, self.w, self.own = strip(matte)

    def draw(self, s: fel.Sheet, k: int, P: np.ndarray, clock: float, front: fel.Sheet = None, cut: float = 1e9, hot: float = 1.0, wave: float = 0.0, true: float = 0.0) -> np.ndarray:
        """Bends it along the points P (cells from his ground point); from `cut` (cells before its end) on it goes to the sheet `front`. A wave runs down it to the tip. true = 1: as the picture has
        it (no hook, no spikes, its own thickness), for the moment it is his own again. Returns the line."""
        L = spline(P); n = len(L); at = np.arange(n) * 0.3; total = n * 0.3; d = np.gradient(L, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; f = at / total
        off = wave * np.sin(at * 0.072 - clock * 24) * np.clip(f * 2.2, 0, 1) * np.clip((1 - f) * 5, 0.25, 1); L = L + np.stack([-d[:, 1], d[:, 0]], 1) * off[:, None]; L[:, 1] = np.minimum(L[:, 1], 2.5); d = np.gradient(L, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        src = np.clip(along(at, total, self.own), 0, self.own - 0.3); i = np.clip((src * 4).astype(int), 0, len(self.T) - 1); own = self.w[i]; thin = np.interp(at, [0, ROOT, total * 0.55, total - BLADE * 0.5, total], [own[0], self.w[int(ROOT * 4)], 4.3, 2.3, 1.7]); half = thin * (1 - true) + own * true
        v = np.arange(-HALF, HALF + 0.01, 0.3); X = L[:, None, 0] - d[:, None, 1] * v + CX; Y = L[:, None, 1] + d[:, None, 0] * v + CY; j = np.clip(((v * (own / half)[:, None] + HALF) * 4).astype(int), 0, self.T.shape[1] - 1); C = self.T[i[:, None], j].copy(); C[np.abs(v)[None] > half[:, None] + 0.4] = 0
        run = 2.6 * (fel.noise(at * 0.13 - clock * 9 + 60, np.full_like(at, clock * 2 + 9)) - 0.42) + 0.5 * np.sin(at * 0.083 - clock * 17 + 2); side = 1.0 * np.sin(at * 0.31); on = (np.abs(v[None] - side[:, None]) < 0.75) & (run[:, None] > 0.62 / max(hot, 0.05)) & (C[..., 3] > 0) & (at[:, None] > 10) & (at[:, None] < total - BLADE); C[on, :3] = fel.MID; C[on & (run[:, None] > 1.1 / max(hot, 0.05)), :3] = fel.LIGHT
        ok = (C[..., 3] > 0) & (X >= 0) & (X < W) & (Y >= 0) & (Y < H); fr = np.broadcast_to((at > total - cut)[:, None], ok.shape) if front is not None else np.zeros_like(ok)
        for sheet, m in ((s, ok & ~fr), (front, ok & fr)):
            if sheet is not None: sheet.f[k][Y[m].astype(int), X[m].astype(int)] = C[m]
        if true < 0.5: self.bones(s, front, k, L, d, at, total, half, cut)
        return L

    def bones(self, s, front, k: int, L, d, at, total: float, half, cut: float) -> None:
        """Spikes along its back, laid towards the root as thorns are, smaller and smaller; at the end the hook: a blade bent back on itself, with one barb behind it. All of the bone of his claws."""
        up = -1.0 if np.interp(total * 0.5, at, d[:, 0]) > 0 else 1.0; sh = lambda a: front if front is not None and cut > 1 and a > total - cut else s
        def put(sheet, x, y, c):
            x, y = int(math.floor(x + CX)), int(math.floor(y + CY))
            if 0 <= x < W and 0 <= y < H: sheet.f[k][y, x] = (*c, 255)
        a = ROOT * 0.6
        while a < total - BLADE - 3:
            i = min(len(L) - 1, int(a / 0.3)); size = 6.2 - 2.6 * a / total; t, nrm = d[i], np.array([-d[i][1], d[i][0]]) * up; base = L[i] + nrm * (half[i] - 1.2)
            for u in np.arange(0, size, 0.35):
                w = (1 - u / size) * 1.9
                for q in np.arange(-w, w + 0.01, 0.45): p = base + nrm * u + t * (q - 0.55 * u); put(sh(a), *p, BONE[0] if q > w - 0.6 and w > 0.7 else BONE[1] if u < size * 0.4 else BONE[2] if u < size * 0.8 else BONE[3])
            a += 11.5 - 3.5 * a / total
        i = min(len(L) - 1, int((total - 2) / 0.3)); t, nrm = d[i], np.array([-d[i][1], d[i][0]]) * up; o = L[i]; sheet = sh(total)
        for turn, reach, wide, bend in ((-1.0, 9.0, 1.7, -0.13), (1.0, BLADE, 2.7, 0.112)):                 # the barb behind, then the blade
            p = o - t * (3.0 if turn < 0 else 0.0); g = math.atan2(t[1], t[0]) + (math.pi * 0.72 * -up if turn < 0 else -0.35 * up)
            for u in np.arange(0, reach, 0.3):
                g += bend * up * 0.3 * (1 if turn > 0 else -1); q0 = np.array([math.cos(g), math.sin(g)]); p = p + q0 * 0.3; m = np.array([-q0[1], q0[0]]) * up; w = wide * math.sin(math.pi * min(1.0, 0.32 + 0.68 * u / reach)) ** 0.8 + 0.35
                nick = turn > 0 and w > 1.4 and (u * 0.9) % 5.2 < 0.8                                    # notched and grooved, old bone; a thin edge that still cuts
                for q in np.arange(-w, w - (0.9 if nick else 0) + 0.01, 0.4): put(sheet, *(p + m * q), BONE[0] if q < -w + 0.8 and w > 1.2 else BONE[1] if q < -w * 0.1 or abs(q - w * 0.35 + 0.5 * math.sin(u * 1.7)) < 0.35 else BONE[2] if q < w - 0.7 else BONE[3])


def own_line(rp, clip: str, t: float) -> np.ndarray:
    """the tail as the rig holds it, as N points"""
    J = [rp.world(clip, n, t) for n in cp.TAIL]; g = rp.r["ground"]; P = [((x - g[0]) / rp.G, (y - g[1]) / rp.G) for x, y, _ in J]; P.append(rp.point(clip, "tail_tip", t)); L = spline(np.array(P)); return L[np.linspace(0, len(L) - 1, N).astype(int)]


def ease(u: float, e: str) -> float: return {"l": u, "q": u * u, "i": u ** 3, "o": 1 - (1 - u) ** 3, "s": u * u * (3 - 2 * u)}[e]


def line(keys: list, t: float, lag: float) -> np.ndarray:
    """Every point of the line follows its keys, the later the nearer to the tip: that is what makes it whip."""
    out = []
    for i in range(N):
        q = t - lag * i / (N - 1); a = b = keys[0]
        for k in keys:
            if k[0] <= q + 1e-6: a = b = k
            else: b = k; break
        u = 0.0 if b[0] <= a[0] else ease((q - a[0]) / (b[0] - a[0]), b[2]); out.append(np.array(a[1][i]) * (1 - u) + np.array(b[1][i]) * u)
    return np.array(out, float)


def WAVE(clip: str, t: float) -> float:
    """how high the wave stands that runs down it"""
    return float(np.interp(t, [-1.0, -0.7, -0.45, -0.2, -0.08, 0.0, 0.12, 0.25], [0.5, 2.0, 5.5, 5.0, 2.0, 0.6, 2.5, 5.0]) if clip == "atk_rope_1" else np.interp(t, [-0.62, -0.4, -0.15, 0.0, 0.08, 0.2, 0.5, 0.65], [5.0, 5.0, 2.5, 1.5, 4.5, 4.0, 2.5, 0.0]))


def film(rp, tail: Tail, o) -> None:
    h = HERO; hip = lambda c, t: np.array(rp.world(c, "tail_00", t)[:2]) - np.array(rp.r["ground"]); root = lambda c, t: hip(c, t) / rp.G; c1, c2 = "atk_rope_1", "atk_rope_2"; T0 = wa.OUT_2
    coil = [(16, -44), (28, -30), (40, -42), (40, -62), (26, -74), (10, -72), (6, -88), (18, -102), (34, -104)]
    drop = [(14, -42), (28, -26), (34, -8), (18, -1), (0, 0), (-16, -2), (-30, -8), (-42, -18), (-52, -30)]
    out = [(12, -42), (24, -22), (20, -4), (-10, 0), (-45, -3), (-80, 0), (-112, -3), (-140, -4), (-160, -12)]
    behind = [(12, -42), (22, -22), (12, -5), (-28, -2), (-72, -4), (-118, -3), (h + 14, -7), (h - 14, -10), (h - 30, -22)]
    wrap = [(12, -42), (20, -22), (8, -6), (-36, -4), (-84, -3), (-126, -5), (h - 2, -12), (h - 29, -8), (h - 13, 6)]
    taut = [(14, -44), (22, -30), (10, -16), (-28, -13), (-72, -12), (-114, -12), (h + 12, -15), (h - 14, -10), (h + 10, 5)]
    torn = [(16, -46), (30, -34), (30, -16), (4, -6), (-30, -10), (-64, -18), (-92, -30), (-112, -44), (-124, -60)]
    over = [(16, -46), (34, -44), (48, -64), (44, -96), (18, -116), (-14, -120), (-44, -112), (-66, -124), (-74, -140)]
    high = [(16, -48), (36, -52), (44, -82), (28, -112), (0, -128), (-34, -132), (-62, -122), (-76, -104), (-72, -88)]
    whip = [(14, -46), (24, -50), (18, -72), (-6, -92), (-40, -108), (-80, -112), (-120, -100), (h + 16, -74), (h + 2, -52)]
    laid = [(12, -44), (20, -34), (10, -26), (-24, -30), (-66, -34), (-108, -26), (-140, -12), (h + 8, -2), (h - 16, 2)]
    lax = [(12, -44), (22, -24), (12, -8), (-20, -6), (-50, -10), (-78, -4), (-104, -6), (-124, -2), (-140, -4)]
    n1 = int(round((wa.JOIN_2 - T0) * FPS)) + 1; back, front = fel.Sheet(W, H, n1, FPS), fel.Sheet(W, H, n1, FPS); f = fel.Spray(W, H, n1, 5); q = f.q; prev = None
    K1 = [(T0, own_line(rp, c1, wa.START_2 + T0), "l"), (-0.98, coil, "s"), (-0.84, [(x + 2, y - 3) for x, y in coil], "l"), (-0.66, drop, "q"), (-0.44, out, "l"), (-0.22, behind, "o"), (-0.10, wrap, "s"), (-0.07, wrap, "l"), (0.0, taut, "i"), (0.07, [(x + 4, y - 2) for x, y in taut], "o"), (0.3, torn, "s")]
    def step(k, t, clip, tc, keys, lag, sh, fr, cut, sp):
        nonlocal prev
        P = line(keys, t, lag); d0 = P[0].copy(); P[0] = root(clip, tc); P[1] += (P[0] - d0) * 0.6; L = tail.draw(sh, k, P, t, fr, cut, 1.4 if t > -0.1 else 1.0, WAVE(clip, t), 1.0 if (clip == "atk_rope_1" and t < wa.OUT_2 + 0.1) or (clip == "atk_rope_2" and t > wa.BACK_2 - 0.1) else 0.0); tip = L[max(0, len(L) - 45)]
        if prev is not None:
            vx, vy = tip - prev; sp0 = math.hypot(vx, vy)
            for _ in range(int(min(20, sp0 * 1.1))): u = q.random(); f.add(k - u, tip[0] - vx * u + CX + q.normal(), tip[1] - vy * u + CY + q.normal(), vx * 0.12 * q.random(), vy * 0.12 * q.random(), q.uniform(0.8, 2.2), q.uniform(4, 10))
        prev = tip; return L
    for k in range(n1):
        t = T0 + k / FPS; step(k, t, c1, min(wa.START_2 + t, wa.START_2 + wa.JOIN_2), K1, 0.05, back, front, 36.0 if -0.16 < t < 0.12 else 1e-6, f)
        if -0.62 < t < -0.12:
            for _ in range(3): x = -10 - (t + 0.62) / 0.5 * 165 + q.normal() * 8; f.add(k, x + CX, CY, q.normal() * 1.2, -q.uniform(0.2, 1.4), q.uniform(0.6, 1.4), q.uniform(3, 8))
    F = f.film(0.12, 0.88, 0.7, 1.8, floor=CY + 1)
    for k in range(n1): (front if k / FPS + T0 > -0.12 else back).heat(k, F[k], (0.18, 0.45, 0.95, 1.8, 3.2))
    fel.save(o, "rope_1", back, (CX, CY)); fel.save(o, "rope_1_front", front, (CX, CY))
    T2 = wa.JOIN_2; hit = wa.LEAD_2; n2 = int(round((hit + wa.BACK_2) * FPS)) + 1; s = fel.Sheet(W, H, n2, FPS); f = fel.Spray(W, H, n2, 6); q = f.q; prev = None; shift = wa.LEAD_2 + wa.JOIN_2
    K2 = [(a - shift, b, e) for a, b, e in K1 if a <= 0.31] + [(-0.34, over, "s"), (-0.13, high, "s"), (-0.045, whip, "q"), (0.0, laid, "l"), (0.2, [(x, y + 1) for x, y in laid], "o"), (0.42, lax, "s"), (wa.BACK_2, own_line(rp, c2, hit + wa.BACK_2), "s")]
    for k in range(n2): t = -hit + k / FPS; step(k, t, c2, hit + t, K2, 0.05 * min(1.0, max(0.0, (wa.BACK_2 - t) / 0.2)), s, None, 0, f)
    F = f.film(0.14, 0.88, 0.7, 1.8, floor=CY + 1)
    for k in range(n2): s.heat(k, F[k], (0.18, 0.45, 0.95, 1.8, 3.2))
    fel.save(o, "rope_2", s, (CX, CY))


def splashes(o) -> None:
    """What the blows do to the hero, on his own pixel: caught by the calves (from behind and below), and the lash across the shoulder that ends in the stones."""
    n = 16; s = fel.Sheet(110, 80, n, FPS); cx, cy = 48, 66; f = fel.Spray(110, 80, n, 31); q = f.q
    for a0, v0, m in ((-25, 7.0, 34), (-52, 5.5, 24), (-8, 6.0, 20), (-100, 3.4, 12)):
        for _ in range(m): a = math.radians(a0 + q.normal() * 8); v = v0 * q.uniform(0.25, 1); f.add(q.uniform(0, 1.5), cx + q.normal() * 4, cy - 4 + q.normal() * 2, v * math.cos(a), v * math.sin(a), q.uniform(0.9, 2.6), q.uniform(6, 14))
    F = f.film(0.4, 0.9, 0.6, 2.0, floor=cy + 1)
    for k in range(n): s.heat(k, F[k], (0.15, 0.42, 1.0, 2.1, 4.2))
    fel.save(o, "rope_hook", s, (cx, cy))
    n = 20
    for name, seed, share in (("rope_slam_back", 32, 1.0), ("rope_slam", 33, 0.45)):
        s = fel.Sheet(150, 110, n, FPS); cx, cy = 75, 96; f = fel.Spray(150, 110, n, seed); q = f.q
        for a0, v0, m in ((-90, 9.5, 40), (-62, 8.0, 34), (-118, 8.0, 34), (-28, 8.5, 34), (-152, 8.5, 34)):
            for _ in range(int(m * share)): a = math.radians(a0 + q.normal() * 9); v = v0 * q.uniform(0.2, 1); f.add(q.uniform(0, 1.8), cx + q.normal() * 5, cy - 1, v * math.cos(a), v * math.sin(a), q.uniform(1.0, 3.2), q.uniform(7, 18))
        F = f.film(0.42, 0.9, 0.8, 1.9, floor=cy + 1)
        for k in range(n): s.heat(k, F[k], (0.15, 0.45, 1.2, 2.6, 5.0))
        fel.save(o, name, s, (cx, cy))


if __name__ == "__main__":
    R = RigPath(sys.argv[1]); film(R, Tail(str(Path(sys.argv[1]).parents[1] / "matte.png")), sys.argv[2]); splashes(sys.argv[2])
