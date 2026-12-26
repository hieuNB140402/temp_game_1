"""Tribute: python -I tribute.py <out dir>. The large hand (gauntlet.py), cast in his own gold and still wet, round the hero, four times, each a sheet behind him (_b) and one before him (_f):
  tribute_open_K_*   it comes and shuts; t from -LEAD[K]; the game takes it off when the blow is settled ("until": "defence")
  tribute_hit_K_*    it wrings him, then melts off him;  tribute_river_K: what he owes, in liquid gold, runs out of him into the sun in the king's chest (king_tribute.chest)
  tribute_parry_K_*  thrown open, it breaks;  tribute_dodge_K_*: shut on nothing, it runs down
  tribute_pit        the pool of gold the last one stands in. Pivot: the hero's place on the floor."""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import gauntlet as ga  # noqa: E402
import aurum as au  # noqa: E402
from aurum import Gold  # noqa: E402
from fluid import drift  # noqa: E402
from kit import save  # noqa: E402
import king_pose  # noqa: E402
import king_tribute as kt  # noqa: E402
from king_solve import solve  # noqa: E402

GOLD, LIGHT, INK = au.TONES[5], au.TONES[6], au.TONES[0]; PX = 4.963; W, H, CX, CY = ga.W, ga.H, ga.CX, ga.CY; AMBER = (206, 128, 44)
WAY = [dict(rot=78, flip=-1, size=1.12), dict(rot=180, size=1.12), dict(rot=-76, size=1.12), dict(rot=0, size=1.36)]
LEAD = (0.95, 0.60, 0.50, 1.30); SHUT = 0.12
X, Y = np.mgrid[0:H, 0:W][1] + 0.5, np.mgrid[0:H, 0:W][0] + 0.5


def out(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3


def paint(k: int, curl: float, noise, back=0.0, eat=0.0, burn=0.35, spread=1.0, dx=0.0, dy=0.0, squeeze=0.0) -> tuple:
    P = ga.Place(CX + dx, CY - 27.0 + dy, back=back, **WAY[k]); v = ((X - P.x) * P.s - (Y - P.y) * P.c) / P.z + back; e = np.maximum(eat, np.clip((-v - 48) / 22, 0, 1)); res = []
    for a in ga.draw(P, curl, spread, squeeze):
        a = ga.ember(a, noise, burn, e)
        if k == 3: a[Y > CY + 3.5 - 0.04 * np.abs(X - CX) ** 1.2 * 0.5] = 0      # it stands in the pit
        res.append(a)
    return res


HOT = {}
def hotter(a, by: float):
    """the picture as it looks at a greater heat: every tone goes `by` steps (0..2) up"""
    if by < 0.5: return a
    pal = [ga.INK, ga.D, ga.M, ga.L, ga.HI, ga.TH, ga.TH]; o = a.copy(); n = int(round(by))
    for i, c in enumerate(pal[:5]): o[(a[..., :3] == c).all(-1) & (a[..., 3] > 0), :3] = pal[min(5, i + n)] if i else ga.D
    return o


class Melt:
    """A cast picture that runs: cell after cell (when: seconds, a picture) turns into liquid gold and falls."""
    def __init__(self, pic, when, seed, push=None): self.pic, self.when, self.g = pic, when, Gold(-CX, W - CX, H + 10, seed=seed, cool=0.75, g=640, soak=4.5); self.push = push; self.gone = np.zeros((H, W), bool)

    def frame(self, t: float, fade=0.0):
        m = (self.pic[..., 3] > 0) & (self.when <= t) & ~self.gone; ys, xs = np.nonzero(m); self.gone |= m
        if len(ys): r = self.g.rng; n = 3; p = np.stack([np.repeat(xs, n) + r.random(len(xs) * n) - CX, CY - np.repeat(ys, n) - r.random(len(ys) * n)], 1); p[:, 1] = np.maximum(0.2, p[:, 1]); v = np.zeros_like(p) if self.push is None else self.push(p, r); self.g.add(p, v, np.clip(0.75 + r.normal(0, 0.08, len(p)), 0, 1))
        for _ in range(2): self.g.step(1 / 120)
        a = au.flow(self.g, t, W, H, CX, CY, fade); q = self.pic.copy(); q[self.gone] = 0; return au.over(a, q)


def drips(a, g, r, rate) -> None:
    """wet gold lets go of the lower edges of the hand"""
    m = a[..., 3] > 0; low = m & ~np.roll(m, -1, 0); low[CY - 2:] = False; ys, xs = np.nonzero(low)
    if len(ys) and r.random() < rate: i = r.integers(len(ys)); g.blob(xs[i] + 0.5 - CX, CY - ys[i] - 1.0, 1.1, 1.7, (0, -8), n=6)
    for _ in range(2): g.step(1 / 120)


def hand(k: int) -> None:
    o = Path(sys.argv[1]); r = np.random.default_rng(20 + k); big = drift(H, W * 3, r, 1.5); N = lambda t: np.roll(big, int(t * 26), 1)[:, :W]; L = LEAD[k]; sheets = {n: ([], []) for n in ("open", "hit", "parry", "dodge")}; wet = Gold(-CX, W - CX, H + 10, seed=k, cool=0.6, g=640, soak=7)
    def add(n, p):
        for i in (0, 1): sheets[n][i].append(p[i])
    n01 = np.clip(0.5 + drift(H, W, r, 2.4) * 0.22, 0, 1)
    for f in range(round((L + 0.17) * 60)):
        t = f / 60 - L; come = out((t + L) / (0.42 if k in (0, 3) else 0.30)); wait = max(0.0, t + L - 0.4); c = 0.10 + 0.05 * math.sin(wait * 9) + 0.05 * wait; heat = 2.0 * max(0.0, 1 - (t + L) / 0.42)
        if t > -SHUT - 0.10: c -= 0.10 * min(1.0, (t + SHUT + 0.10) / 0.10)      # it opens wider for a moment before it shuts
        if t > -SHUT: u = min(1.0, (t + SHUT) / SHUT); c = c + (1 - c) * u ** 2.2
        shake = (0.5 if f % 4 < 2 else -0.5) * min(1.0, wait * 1.2) if t < -SHUT else (0.6 if f % 2 else -0.6) if t > 0 else 0.0
        b, a = paint(k, c, N(t), back=52 * (1 - come), dx=shake if k != 0 else 0, dy=shake if k == 0 else 0); drips(b if t < -SHUT else a, wet, r, 0.55); b, a = hotter(b, heat), hotter(a, heat); au.over(a, au.flow(wet, t, W, H, CX, CY)); add("open", (b, a))
    X01 = np.abs(X - CX) / 60; high = np.clip((CY - Y) / 90, 0, 1)
    n = 32 if k < 3 else 58; hold = 0.12 if k < 3 else 0.42; shut = [paint(k, 1.0, N(1 + f / 60), dx=0.9 if f % 4 < 2 else -0.9, dy=-1.2 * (k == 3), burn=0.6, squeeze=1.0) for f in range(round(hold * 60) + 1)]; run = [Melt(p, 0.02 + 0.16 * n01 + 0.05 * (1 - high), 90 + k * 4 + i) for i, p in enumerate(shut[-1])]
    for f in range(n):
        t = f / 60
        if t < hold: add("hit", shut[f])
        else: q = max(0.0, (t - (n / 60 - 0.22)) / 0.22); add("hit", [m.frame(t - hold, q) for m in run])
    p0 = paint(k, 0.55, N(2), burn=0.6, spread=1.5)      # it is thrown open and breaks
    def flung(p, r): q = np.hypot(p[:, 0], p[:, 1] - 27) + 1e-6; s = r.uniform(60, 300, len(p)); return np.stack([p[:, 0] / q * s, (p[:, 1] - 27) / q * s + 70], 1)
    brk = [Melt(p, 0.03 + 0.05 * n01, 60 + k * 4 + i, flung) for i, p in enumerate(p0)]
    for f in range(36): add("parry", [m.frame(f / 60, max(0.0, (f / 60 - 0.40) / 0.20)) for m in brk])
    first = [paint(k, min(1.0, 0.45 + f / 60 / 0.05), N(3 + f / 60), burn=0.6) for f in range(7)]; run = [Melt(p, 0.02 + 0.18 * n01 + 0.05 * (1 - high), 30 + k * 4 + i) for i, p in enumerate(first[-1])]
    for f in range(34): add("dodge", first[f] if f < 7 else [m.frame(f / 60 - 7 / 60, max(0.0, (f / 60 - 0.38) / 0.18)) for m in run])
    if k in (0, 2):      # on a wide screen the side of the sheet is in sight: there the arm is still running, not cut
        sd = np.minimum(np.arange(W) + 0.5, W - np.arange(W) - 0.5) / 9.0
        for b, a in sheets.values():
            for f, q in enumerate(b): q[np.roll(au.waves((H, W), 25, 1.5), f // 2, 0) > -1.6 + 3.8 * sd[None, :]] = 0
    for n, (b, a) in sheets.items(): save(o, "tribute_%s_%d_b" % (n, k + 1), b, (CX, CY)); save(o, "tribute_%s_%d_f" % (n, k + 1), a, (CX, CY))


def river(k: int) -> None:
    """What he owes: threads of liquid gold drawn out of every part of him, waving loose at first, then twisted together into one heavy stream that the king's chest swallows."""
    rig = king_pose.Rig({p["name"]: p for p in json.loads(Path(__import__("os").environ["KING_RIG"], "rig.json").read_text())["parts"]}); ex, ey = kt.chest(rig, solve, kt.GAPS[k] + 0.34); w, h, cx, cy = 156, 88, 24, 76; big = k == 3
    x, y = np.mgrid[0:h, 0:w][1] + 0.5, np.mgrid[0:h, 0:w][0] + 0.5; C = (cx + ex / PX, cy + ey / PX); r = np.random.default_rng(70 + k); up = (12, 20, 6, 15)[k]; threads = []; run, n = 0.30, 26 if big else 15; pour = 0.52 if big else 0.20
    for i in range(n):
        a, d = r.uniform(0, 6.28), r.uniform(0.2, 1) ** 0.6; A = (cx + 9.5 * d * math.cos(a), cy - 28 + 21 * d * math.sin(a)); t0 = pour * i / n + r.uniform(0, 0.03); threads.append((A, t0, r.uniform(0.16, 0.30), r.uniform(0.55, 1.35), r.uniform(0, 6.28), r.uniform(1.5, 4.5), up + r.uniform(-4, 4)))
    s = np.linspace(0, 1, 230); frames = []
    for f in range(round((pour + run + 0.42) * 60)):
        t = f / 60; ink = np.full((h, w), -9.0); r2 = np.random.default_rng(5)
        for (A, t0, tail, fat, ph, amp, u_) in threads:
            head = (t - t0) / run; end = (t - t0 - tail) / run
            if head <= 0 or end >= 1: continue
            q = s[(s >= max(0, end) ** 1.5) & (s <= min(1.0, head) ** 1.5)]
            if len(q) < 2: continue
            lo, hi = q[0], q[-1]; M = ((A[0] * 0.55 + C[0] * 0.45), min(A[1], C[1]) - u_); px = (1 - q) ** 2 * A[0] + 2 * q * (1 - q) * M[0] + q * q * C[0]; py = (1 - q) ** 2 * A[1] + 2 * q * (1 - q) * M[1] + q * q * C[1]
            py = py + amp * np.sin(q * 11 - t * 15 + ph) * np.sin(np.pi * np.minimum(1, q * 1.02)) ** 0.8; px = px + 0.6 * amp * np.cos(q * 9 - t * 12 + ph) * (1 - q) * np.minimum(1, q * 6); v = (q - lo) / max(1e-6, hi - lo); wide = 1.25 * fat * (0.35 + 1.05 * v ** 0.7) * (1 + 0.55 * np.sin(q * 26 - t * 21 + ph) ** 3) * np.where(v > 0.93, (1 - v) / 0.07 * 0.6 + 0.4, 1)
            for X_, Y_, R in zip(px[::2], py[::2], wide[::2]):
                x0, x1, y0, y1 = max(0, int(X_ - 4)), min(w, int(X_ + 5)), max(0, int(Y_ - 4)), min(h, int(Y_ + 5))
                if x1 > x0 and y1 > y0: ink[y0:y1, x0:x1] = np.maximum(ink[y0:y1, x0:x1], R - np.hypot(x[y0:y1, x0:x1] - X_, y[y0:y1, x0:x1] - Y_))
        body = ink > -0.55; a = au.metal(body, 0.72, t, high=np.clip(ink + 0.6, 0, 3) * 1.6, ripple=0.10)
        got = max(0.0, min(1.0, (t - run + 0.02) / 0.10)) * max(0.0, 1 - max(0.0, t - run - pour - 0.05) / 0.28)
        if got > 0: g = (5.2 if big else 3.8) * got; q2 = np.hypot(x - C[0], y - C[1]); an = np.arctan2(y - C[1], x - C[0]); star = q2 / (1 + 0.22 * np.sin(5 * an + 19 * t) + 0.20 * np.sin(8 * an - 27 * t)); a[star < g + 1.6] = (*au.TONES[3], 255); a[star < g + 0.4] = (*GOLD, 255); a[star < g * 0.55] = (*LIGHT, 255)
        frames.append(a)
    save(Path(sys.argv[1]), "tribute_river_%d" % (k + 1), frames, (cx, cy))


def pit(_=0) -> None:
    """a pool of it wells up through the floor, and sinks away again"""
    fr = []; w, h, cx, cy = 96, 40, 48, 18; x, y = np.mgrid[0:h, 0:w][1] + 0.5 - cx, np.mgrid[0:h, 0:w][0] + 0.5 - cy; n = round(2.45 * 60); wob = au.waves((h, w), 6, 4.0)
    for k in range(n):
        t = k / 60; g = out(t / 0.30) * (1 - max(0.0, (t - 2.05) / 0.38) ** 2); q = np.hypot(x / (33 * g + 0.01), y / (8.4 * g + 0.01)) + wob * 0.05; m = q < 1; ripple = np.sin(q * 13 - t * 10) * np.clip(1 - q, 0, 1) * 1.5; a = np.zeros((h, w, 4), np.uint8); a[q < 1.16] = au.PAL[0]; a[q < 1.08] = au.PAL[2]
        au.over(a, au.metal(m, 0.62, t, high=ripple + 1.2 * np.sqrt(np.clip(1 - q, 0, 1)) + 0.5 * np.roll(au.waves((h, w), 9, 2.6), int(t * 9), 1), ripple=0.05)); fr.append(a)
    save(Path(sys.argv[1]), "tribute_pit", fr, (cx, cy))


def work(j): return {"h": hand, "r": river, "p": pit}[j[0]](j[1])


if __name__ == "__main__":      # python -I tribute.py <out dir> [h0..h3|r0..r3|p ...]
    want = sys.argv[2:] or ["h0", "h1", "h2", "h3", "r0", "r1", "r2", "r3", "p0"]
    with Pool(min(5, len(want))) as p: p.map(work, [(j[0], int(j[1:] or 0)) for j in want], 1)
