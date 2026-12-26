"""Tribute: python -I tribute.py <out dir>. The large hand (gauntlet.py) round the hero, four times, each a sheet behind him (_b) and one before him (_f):
  tribute_open_K_*   it comes and shuts; t from -LEAD[K]; the game takes it off when the blow is settled ("until": "defence")
  tribute_hit_K_*    it wrings him, then burns away;  tribute_river_K: the light runs out of him into the sun in the king's chest (king_tribute.chest)
  tribute_parry_K_*  thrown open, it flies to ash;  tribute_dodge_K_*: shut on nothing, it crumbles
  tribute_pit        the floor open under the last one. Pivot: the hero's place on the floor."""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import gauntlet as ga  # noqa: E402
from fluid import drift  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, save  # noqa: E402
import king_pose  # noqa: E402
import king_tribute as kt  # noqa: E402
from king_solve import solve  # noqa: E402

PX = 4.963; W, H, CX, CY = ga.W, ga.H, ga.CX, ga.CY; AMBER = (206, 128, 44)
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


def hand(k: int) -> None:
    o = Path(sys.argv[1]); r = np.random.default_rng(20 + k); big = drift(H, W * 3, r, 1.5); N = lambda t: np.roll(big, int(t * 26), 1)[:, :W]; L = LEAD[k]; sheets = {n: ([], []) for n in ("open", "hit", "parry", "dodge")}
    motes = [(r.uniform(-11, 11), r.uniform(-50, -6), r.uniform(0, 1), r.uniform(0.35, 0.7)) for _ in range(26)]
    def add(n, p):
        for i in (0, 1): sheets[n][i].append(p[i])
    for f in range(round((L + 0.17) * 60)):
        t = f / 60 - L; come = out((t + L) / (0.42 if k in (0, 3) else 0.30)); wait = max(0.0, t + L - 0.4); c = 0.10 + 0.05 * math.sin(wait * 9) + 0.05 * wait
        if t > -SHUT - 0.10: c -= 0.10 * min(1.0, (t + SHUT + 0.10) / 0.10)      # it opens wider for a moment before it shuts
        if t > -SHUT: u = min(1.0, (t + SHUT) / SHUT); c = c + (1 - c) * u ** 2.2
        shake = (0.5 if f % 4 < 2 else -0.5) * min(1.0, wait * 1.2) if t < -SHUT else (0.6 if f % 2 else -0.6) if t > 0 else 0.0
        b, a = paint(k, c, N(t), back=52 * (1 - come), dx=shake if k != 0 else 0, dy=shake if k == 0 else 0)
        if k == 3 and t < 0:      # the light already rises off him into the palm
            for x, y, p, s in motes:
                q = (wait * s + p) % 1.0; g = (np.abs(X - CX - x - 2 * math.sin(6 * q + p * 9)) < 0.8) & (np.abs(Y - CY - y + 26 * q) < 0.8 + (q < 0.5) * 0.6)
                if wait > p * 0.9: a[g] = (*(LIGHT if q < 0.35 else GOLD if q < 0.75 else AMBER), 255)
        add("open", (b, a))
    for f in range(32 if k < 3 else 58):
        t = f / 60; hold = 0.18 if k < 3 else 0.46; j = 0.9 if f % 4 < 2 else -0.9; w = 1 if t < hold else 0; add("hit", paint(k, 1.0, N(1 + t), dx=j * w, dy=-1.2 * w * (k == 3), eat=max(0.0, (t - hold) / (0.34 if k < 3 else 0.46)), burn=0.8, squeeze=1.0))
    ash = [(r.uniform(0, 6.28), r.uniform(20, 95), r.uniform(-14, 14), r.uniform(-16, 16), r.uniform(0.25, 0.55)) for _ in range(44)]
    for f in range(36):
        t = f / 60; b, a = paint(k, max(-0.0, 0.75 - t / 0.09), N(2 + t), back=5 * out(t / 0.12), eat=min(1.0, max(0.0, t - 0.05) / 0.36), burn=1.0, spread=1 + 0.9 * out(t / 0.1))
        for an, v, x0, y0, life in ash:
            if t < life: d = v * t * (1 - 0.7 * t); m = (np.abs(X - CX - x0 - d * math.cos(an)) < 1.0) & (np.abs(Y - CY + 27 - y0 - d * math.sin(an) - 60 * t * t) < 1.0); a[m] = (*(GOLD if t < 0.12 else FIRE if t < life * 0.6 else WINE), 255)
        add("parry", (b, a))
    for f in range(34):
        t = f / 60; u = min(1.0, 0.45 + t / 0.05); add("dodge", paint(k, u, N(3 + t), eat=min(1.0, max(0.0, t - 0.14) / 0.38), burn=0.6))
    for n, (b, a) in sheets.items(): save(o, "tribute_%s_%d_b" % (n, k + 1), b, (CX, CY)); save(o, "tribute_%s_%d_f" % (n, k + 1), a, (CX, CY))


def river(k: int) -> None:
    """Light, not fire: threads of pale gold drawn out of every part of him, waving loose at first, then twisted together into one stream that the king's chest swallows."""
    rig = king_pose.Rig({p["name"]: p for p in json.loads(Path(__import__("os").environ["KING_RIG"], "rig.json").read_text())["parts"]}); ex, ey = kt.chest(rig, solve, kt.GAPS[k] + 0.34); w, h, cx, cy = 156, 88, 24, 76; big = k == 3
    x, y = np.mgrid[0:h, 0:w][1] + 0.5, np.mgrid[0:h, 0:w][0] + 0.5; C = (cx + ex / PX, cy + ey / PX); r = np.random.default_rng(70 + k); up = (12, 20, 6, 15)[k]; threads = []; run, n = 0.30, 26 if big else 15; pour = 0.52 if big else 0.20
    for i in range(n):
        a, d = r.uniform(0, 6.28), r.uniform(0.2, 1) ** 0.6; A = (cx + 9.5 * d * math.cos(a), cy - 28 + 21 * d * math.sin(a)); t0 = pour * i / n + r.uniform(0, 0.03); threads.append((A, t0, r.uniform(0.16, 0.30), r.uniform(0.55, 1.35), r.uniform(0, 6.28), r.uniform(1.5, 4.5), up + r.uniform(-4, 4)))
    s = np.linspace(0, 1, 230); frames = []
    for f in range(round((pour + run + 0.42) * 60)):
        t = f / 60; ink = np.full((h, w), -9.0)
        for (A, t0, tail, fat, ph, amp, u_) in threads:
            head = (t - t0) / run; end = (t - t0 - tail) / run
            if head <= 0 or end >= 1: continue
            q = s[(s >= max(0, end) ** 1.5) & (s <= min(1.0, head) ** 1.5)]
            if len(q) < 2: continue
            lo, hi = q[0], q[-1]; M = ((A[0] * 0.55 + C[0] * 0.45), min(A[1], C[1]) - u_); px = (1 - q) ** 2 * A[0] + 2 * q * (1 - q) * M[0] + q * q * C[0]; py = (1 - q) ** 2 * A[1] + 2 * q * (1 - q) * M[1] + q * q * C[1]
            py = py + amp * np.sin(q * 11 - t * 15 + ph) * np.sin(np.pi * np.minimum(1, q * 1.02)) ** 0.8; px = px + 0.6 * amp * np.cos(q * 9 - t * 12 + ph) * (1 - q) * np.minimum(1, q * 6); v = (q - lo) / max(1e-6, hi - lo); wide = fat * (0.35 + 1.05 * v ** 0.7) * np.where(v > 0.93, (1 - v) / 0.07 * 0.6 + 0.4, 1)
            for X_, Y_, R in zip(px[::2], py[::2], wide[::2]):
                x0, x1, y0, y1 = max(0, int(X_ - 4)), min(w, int(X_ + 5)), max(0, int(Y_ - 4)), min(h, int(Y_ + 5))
                if x1 > x0 and y1 > y0: ink[y0:y1, x0:x1] = np.maximum(ink[y0:y1, x0:x1], R - np.hypot(x[y0:y1, x0:x1] - X_, y[y0:y1, x0:x1] - Y_))
        a = np.zeros((h, w, 4), np.uint8); a[ink > -0.95] = (*AMBER, 255); a[ink > -0.10] = (*GOLD, 255); a[ink > 0.62] = (*LIGHT, 255)
        got = max(0.0, min(1.0, (t - run + 0.02) / 0.10)) * max(0.0, 1 - max(0.0, t - run - pour - 0.05) / 0.28)
        if got > 0: g = (5.2 if big else 3.8) * got; q2 = np.hypot(x - C[0], y - C[1]); an = np.arctan2(y - C[1], x - C[0]); star = q2 / (1 + 0.22 * np.sin(5 * an + 19 * t) + 0.20 * np.sin(8 * an - 27 * t)); a[star < g + 1.6] = (*FIRE, 255); a[star < g + 0.4] = (*GOLD, 255); a[star < g * 0.55] = (*LIGHT, 255)
        frames.append(a)
    save(Path(sys.argv[1]), "tribute_river_%d" % (k + 1), frames, (cx, cy))


def pit(_=0) -> None:
    r = np.random.default_rng(4); big = drift(40, 240, r, 1.2); fr = []; w, h, cx, cy = 96, 40, 48, 18; x, y = np.mgrid[0:h, 0:w][1] + 0.5 - cx, np.mgrid[0:h, 0:w][0] + 0.5 - cy; n = round(2.45 * 60)
    for k in range(n):
        t = k / 60; g = out(t / 0.30) * (1 - max(0.0, (t - 2.05) / 0.38) ** 2); no = big[:, k // 3:k // 3 + w]; q = np.hypot(x / (31 * g + 0.01), y / (7.6 * g + 0.01)) + no * 0.05; a = np.zeros((h, w, 4), np.uint8); a[q < 1.30] = (*INK, 255); a[q < 1.13] = (*RED, 255); a[(q < 1.08) & (no > -0.5)] = (*FIRE, 255); a[(q < 1.03) & (no > 0.7)] = (*GOLD, 255); a[q < 0.97] = (8, 6, 10, 255); a[(q < 0.97) & (q > 0.80) & (no > 0.5)] = (*WINE, 255); fr.append(a)
    save(Path(sys.argv[1]), "tribute_pit", fr, (cx, cy))


def work(j): return {"h": hand, "r": river, "p": pit}[j[0]](j[1])


if __name__ == "__main__":
    want = sys.argv[2] if len(sys.argv) > 2 else "hrp"; jobs = [(c, k) for c in want for k in range(1 if c == "p" else 4)]
    with Pool(5) as p: p.map(work, jobs, 1)
