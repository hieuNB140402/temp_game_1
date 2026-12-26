"""Black Gale Wings, redone in black smoke, torn feathers and the dead (2026-12-27), 60 fps, px 4.96: python -I blackwind.py <rig dir> <out dir> [names]
  bw_gather             ash and feathers drawn in along the floor to his feet while the wings go up; pivot = the ground under him
  bw_wave_back / _front the beat: a wall of torn smoke driven flat across the field, faces in it; it reaches the hero 0.16 s in; pivot = the hero's feet
  bw_twist_back / _front  the whirl that closes round him, full at 0.42 s: ragged sheets wound round a leaning axis, no rings; same pivot
  bw_haul               it is all dragged back out of him towards the enemy; same pivot
  bw_cut                the dive, scythe first
  bw_fall_back / _front the dive lands: a broken star in the floor, soot rolled out along it, feathers coming down after; same pivot"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import reaper  # noqa: E402
from fxkit import Frame, save  # noqa: E402
from shroud import ASH, COAL, DUSK, FPS, RIM, SOOT, VOID, Air, arm, face, paint, smooth  # noqa: E402
from talon import slab  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]


def feather(f, x, y, a, z, turn=1.0, lit=True):
    """One black feather, z cells long, seen from its flat side (turn 1) to its edge (0): vane torn in places, a pale quill."""
    c, s = math.cos(a), math.sin(a); u, v = (f.x - x) * c + (f.y - y) * s, -(f.x - x) * s + (f.y - y) * c; k = u / z; v = v - 0.22 * z * (k * k - 0.1)
    g_ = np.clip(k + 0.5, 0, 1); w = np.where(np.abs(k) < 0.5, z * 0.135 * turn * np.clip(g_ * 5, 0, 1) ** 0.7 * np.clip((1 - g_) * 1.55, 0, 1) ** 0.8 + 0.45, -1); torn = (np.sin(u * 1.7 + v * 1.3 + z) > 0.80) & (np.abs(v) > 0.7); m = (np.abs(v) <= w) & ~torn
    f.put(nd.binary_dilation(m) & ~m & (f.a[..., 3] == 0), VOID); f.put(m, SOOT); f.put(m & (v < 0), COAL); f.put(m & (v < -w * 0.5), DUSK if lit else COAL); f.put((np.abs(v) < 0.5) & (np.abs(k) < 0.62) & (k < 0.3), ASH if lit else DUSK)


class Flock:
    """Feathers carried by a wind: each with its own drag, spin and size."""
    def __init__(self, n, r, z=(5.0, 10.0)): self.r, self.f = r, [dict(z=r.uniform(*z), a=r.uniform(0, 6.3), w=r.uniform(-13, 13), ph=r.uniform(0, 6), k=r.uniform(0.6, 1.0), p=None) for _ in range(n)]
    def set(self, i, x, y, vx, vy): self.f[i].update(p=np.array([x, y], float), v=np.array([vx, vy], float))

    def step(self, air=None, fall=30.0, drag=0.985, dt=1 / FPS):
        for q in self.f:
            if q["p"] is None: continue
            if air is not None: w = np.array(air.wind(*q["p"])); q["v"] += (w - q["v"]) * 0.10 * q["k"]
            q["v"] *= drag; q["v"][1] += fall * dt; q["p"] += q["v"] * dt; q["a"] += q["w"] * dt

    def draw(self, f, t, pick=lambda i: True, keep=1.0):
        for i, q in enumerate(self.f):
            if q["p"] is not None and pick(i) and (i * 0.618) % 1 < keep: feather(f, *q["p"], q["a"], q["z"], 0.35 + 0.65 * abs(math.sin(t * 9 + q["ph"])), i % 3 != 0)


def gather():
    W, H, cx, gy = 250, 80, 125, 68; r = np.random.default_rng(3); A = Air(W, H, 3, gy, up=-16.0, curl=15.0, thin=2.2, drag=1.6, stir=34.0); F = Flock(14, r, (7.0, 12.0)); fr = []
    for i in range(14): s = 1 if i % 2 else -1; F.set(i, cx + s * r.uniform(60, 112), gy - r.uniform(2, 34), -s * r.uniform(60, 130), r.uniform(-10, 20))
    st = [(s, r.uniform(62, 104), r.uniform(1.5, 20), r.uniform(0.0, 0.30), r.uniform(2.0, 3.6)) for s in (-1, 1) for _ in range(9)]
    for k in range(60):
        t = k / FPS
        for s, d, h, t0, w in st:
            u = (t - t0) / 0.34
            if 0 < u < 1: x = cx + s * d * (1 - 0.86 * u * u); A.blow(x, gy - h * (1 - 0.4 * u), w * (0.5 + 0.7 * u), 0.9, -s * d * 5.0 * u, -10, 1.3)
        A.step(); F.step(A, 10.0)
        for q in F.f: q["v"][0] += (cx - q["p"][0]) * 0.10
        f = Frame(W, H); paint(f, A, bite=max(0.0, (t - 0.45) / 0.5) * 1.2); F.draw(f, t, keep=1.0 - max(0.0, (t - 0.55) / 0.4)); f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "bw_gather", fr, FPS, (cx, gy))


def wave():
    W, H, cx, gy = 236, 134, 116, 120; r = np.random.default_rng(12); A, C = (Air(W, H, s, gy, up=-6.0, curl=15.0, thin=2.1, drag=1.0, stir=26.0) for s in (12, 15)); F = Flock(26, r, (10.0, 19.0)); bk, ft = [], []; L = 0.85
    rows = [(r.uniform(3, 88), r.uniform(0.75, 1.15), r.uniform(0, 0.05), r.uniform(2.2, 5.4)) for _ in range(30)]; souls = [(48, 0.03, 13.0, 0.92), (74, 0.075, 10.0, 0.86), (24, 0.10, 10.5, 1.0)]
    for i in range(26): F.set(i, cx + r.uniform(84, 112), gy - r.uniform(4, 88), -r.uniform(420, 720), r.uniform(-60, 40)); F.f[i]["k"] *= 0.4
    for k in range(int(L * 60)):
        t = k / FPS
        for i, (h, g, t0, w) in enumerate(rows):                                               # each strand of it runs at its own pace, so the front is torn
            q = t - t0
            if 0 <= q < 0.30:
                x = cx + 104 - 660 * g * q
                for j in range(3):
                    X = x + 9 * j
                    if 4 < X < cx + 108: (C if i % 4 == 0 else A).blow(X, gy - h - 5 * math.sin(X * 0.05 + i), w * (0.62 if i % 4 == 0 else 1.0) * (1 - 0.16 * j), 1.25, -470 * g, 34 * math.sin(X * 0.08 + i * 2), 0.9)
        A.step(); C.step(); F.step(A, 26.0, 0.97)
        for g_ in (A, C): g_.d *= np.clip((g_.x - 2) / 26, 0, 1) ** 0.35                       # it thins out before the edge of its sheet
        bite = max(0.0, (t - 0.22) / 0.5) * 1.25; b, f = Frame(W, H), Frame(W, H); on = paint(b, A, bite=bite); wide = nd.binary_dilation(on, iterations=4)
        for h, t0, z, g in souls:
            q = t - t0; x = cx + 92 - 560 * g * q * (1 - 0.42 * q); age = q / 0.46
            if 0 <= q and x > 8 and age < 1:
                y = gy - h - 6 * math.sin(q * 9 + h); d = 0 if age < 0.55 else 1 if age < 0.8 else 2
                for s in (-1, 1): arm(b, x + 9, y + 5 * s, math.pi - 0.18 * s, z * 2.5, 0.22, 2.4, 0.25 + 0.2 * math.sin(q * 20), d, wide, s, seed=int(h) + s)
                face(b, x, y, z, math.pi, 1.0, d, 1.4, None if age < 0.6 else wide, -1)
        paint(f, C, bite=min(1.3, bite * 1.3)); F.draw(b, t, lambda i: i % 3 != 0, 1.2 - max(0.0, (t - 0.4) / 0.4)); F.draw(f, t, lambda i: i % 3 == 0, 1.2 - max(0.0, (t - 0.4) / 0.4))
        for g_ in (b, f): g_.put(g_.y > gy + 2, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "bw_wave_back", bk, FPS, (cx, gy)); save(OUT, "bw_wave_front", ft, FPS, (cx, gy))


def twist():
    """Smoke wound on a leaning, breathing axis: a torn texture turned round it, near half in front, far half behind."""
    W, H, cx, gy = 180, 178, 90, 164; r = np.random.default_rng(21); L = 1.05; TW, TH = 360, 190; bk, ft = [], []
    big = nd.zoom(smooth(r, 48, 60, 1.5), (TH / 48, TW / 60), order=1, mode="grid-wrap")[:TH, :TW]; mid = smooth(r, TH, TW, 1.0); mid = nd.gaussian_filter(mid, (1.1, 7.0), mode="wrap"); mid /= mid.std(); fine = nd.gaussian_filter(r.standard_normal((TH, TW)), (0.7, 3.0), mode="wrap"); fine /= fine.std(); tex = 0.55 * big / big.std() + 0.75 * mid + 0.35 * fine
    A = Air(W, H, 25, gy, up=-30.0, curl=16.0, thin=2.0, drag=1.8, stir=34.0); riders = [("arm", 0.30, 0.2, 34), ("face", 0.52, 2.4, 11.0), ("arm", 0.66, 3.7, 32), ("face", 0.78, 5.2, 9.0), ("face", 0.36, 4.4, 9.5)]; fl = [(r.uniform(0.08, 0.98), r.uniform(0, 6.3), r.uniform(1.02, 1.28), r.uniform(10, 17), r.uniform(0, 6)) for _ in range(20)]
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); grow = 1 - (1 - min(1, t / 0.36)) ** 2.2; gone = max(0.0, (t - 0.50) / 0.55); top = 148 * grow; spin = 15.0 * t + 9.0 * t * t; h = gy - f.y; v = np.clip(h / 148, 0, 1.1)
        tight = 1 - 0.20 * min(1, max(0, (t - 0.30) / 0.12)) + 0.55 * gone; axis = cx + 7 * np.sin(v * 3.4 - t * 8) * v + 9 * v * v; R = (13 + 31 * v ** 1.25 + 3.0 * np.sin(v * 13 - t * 21)) * tight * (0.45 + 0.55 * grow); q = (f.x - axis) / np.maximum(R, 1); inside = (np.abs(q) < 1) & (h > 0) & (h < top + 7 * np.sin(f.x * 0.21 + t * 19))
        ang = np.arcsin(np.clip(q, -1, 1)); lim = 0.10 + 1.6 * gone + 0.9 * np.clip((h - top * 0.86) / 26, 0, 1) - 0.5 * np.clip(1 - v * 5, 0, 1)
        for g, near in ((b, False), (f, True)):
            phi = (ang if near else math.pi - ang) - spin; yy = f.y + (7.0 * np.cos(ang) * (1 if near else -1)); T = tex[(np.round(yy + phi * 5.5).astype(int)) % TH, (np.round((phi - 0.022 * h) / (2 * math.pi) * TW).astype(int)) % TW]
            on = inside & (T > lim + (0.02 if near else -0.75)); hem = on & ~nd.binary_erosion(on); light = q * -0.8 + 0.25 * T
            g.put(on, SOOT if near else VOID); g.put(on & (T > lim + 1.0), VOID); g.put(on & (light > 0.34), COAL); g.put(on & (light > 0.74), DUSK); g.put(hem & (light > 0.12), RIM); g.put(hem & (light > 0.8) & (T < lim + 0.3), ASH) if near else None
            for kind, h0, a0, z in riders:
                a = a0 + spin * 0.9; X = math.sin(a); C_ = math.cos(a)
                if (C_ > 0) != near or h0 * 148 > top or gone > 0.55: continue
                vv = h0 + 0.05 * math.sin(t * 7 + a0); RR = (13 + 31 * vv ** 1.25) * tight * 1.02; x = cx + 7 * math.sin(vv * 3.4 - t * 8) * vv + 9 * vv * vv + RR * X; y = gy - vv * 148 + 6 * C_; d = 0 if near and gone < 0.2 else 1 if gone < 0.35 else 2
                if kind == "arm": arm(g, x - 8 * C_, y, (0.0 if C_ > 0 else math.pi) - 0.35 * C_, z * (0.55 + 0.45 * abs(C_)), 0.25, 2.4, 0.3, d, None, 1 if a0 < 2 else -1, seed=int(z))
                else: face(g, x, y, z, -1.2 * C_ if C_ > 0 else math.pi + 1.2 * C_, 1.0, d, 1.35, None, 1 if X < 0 else -1)
            for i, (h0, a0, rr, z, ph) in enumerate(fl):
                a = a0 + spin * (0.8 + 0.3 * h0) ; vv = h0 + 0.10 * gone
                if (math.cos(a) > 0) == near and vv * 148 < top and (i * 0.618) % 1 > gone: x = cx + 9 * vv * vv + (13 + 31 * vv ** 1.25) * tight * rr * math.sin(a); feather(g, x, gy - vv * 148 + 5 * math.cos(a), 0.4 * math.sin(a) + (0 if math.cos(a) > 0 else math.pi), z, 0.4 + 0.6 * abs(math.cos(a)), near)
        if t < 0.5:
            for s in (-1, 1): A.blow(cx + s * (15 + 8 * math.sin(t * 40)), gy - 2, 3.4, 1.15, s * 190 * math.cos(t * 30), -36, 1.1)
        A.step(); paint(f, A, bite=max(0.0, (t - 0.45) / 0.5) * 1.2)
        for g in (b, f): g.put(g.y > gy + 7, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "bw_twist_back", bk, FPS, (cx, gy)); save(OUT, "bw_twist_front", ft, FPS, (cx, gy))


def haul():
    W, H, cx, gy = 200, 116, 60, 102; r = np.random.default_rng(31); A = Air(W, H, 31, gy, up=-8.0, curl=15.0, thin=2.4, drag=1.2, stir=30.0); F = Flock(12, r, (9.0, 15.0)); fr = []; rows = [(r.uniform(6, 74), r.uniform(0.7, 1.15), r.uniform(0, 0.10), r.uniform(2.0, 4.6)) for _ in range(18)]
    for i in range(12): F.set(i, cx + r.uniform(-10, 20), gy - r.uniform(8, 70), r.uniform(240, 520), r.uniform(-60, 60))
    for k in range(39):
        t = k / FPS
        for i, (h, g, t0, w) in enumerate(rows):
            q = t - t0
            if 0 <= q < 0.15: x = cx - 6 + 560 * g * q; A.blow(x, gy - h - (h - 40) * -0.9 * q * 2, w, 1.25, 430 * g, (h - 40) * 2.2, 1.0)
        A.step(); F.step(A, 20.0, 0.97); f = Frame(W, H); on = paint(f, A, bite=max(0.0, (t - 0.14) / 0.48) * 1.25); q = t / 0.5
        if q < 0.9:
            x, y = cx + 14 + 150 * t * (1 - 0.5 * t) * 1.5, gy - 44 - 10 * q; d = 0 if q < 0.45 else 1 if q < 0.7 else 2
            for s in (-1, 1): arm(f, x - 8, y + 5 * s, math.pi + 0.3 * s, 27, 0.25, 2.4, 0.2, d, None, -s, seed=9 + s)     # it still reaches back for him
            face(f, x, y, 9.5, 0.15, 1.0, d, 1.4, None, 1)
        F.draw(f, t, keep=1.2 - max(0.0, (t - 0.28) / 0.34)); f.put(f.y > gy + 2, (0, 0, 0), 0); fr.append(f)
    save(OUT, "bw_haul", fr, FPS, (cx, gy))


def land():
    W, H, cx, gy = 250, 140, 125, 120; L = 1.35; r = np.random.default_rng(41); A, C = Air(W, H, 41, gy, up=-34.0, curl=17.0, thin=1.35, drag=1.5, stir=36.0), Air(W, H, 43, gy + 7, up=-18.0, curl=16.0, thin=1.8, drag=1.4, stir=36.0); F = Flock(26, r, (10.0, 18.0)); bk, ft = [], []
    rays = [(a + r.uniform(-0.12, 0.12), r.uniform(46, 92), r.integers(0, 99)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]; stones = [(r.uniform(-168, -12), r.uniform(90, 240), r.uniform(2.0, 5.0), r.uniform(0, 6), r.uniform(-9, 9)) for _ in range(20)]; heads = [(-30, 0.03, 10.0), (26, 0.06, 11.5), (-4, 0.11, 9.0)]
    for i in range(26): a = r.uniform(-2.9, -0.25); v = r.uniform(180, 460); F.set(i, cx + r.uniform(-16, 16), gy - r.uniform(2, 14), v * math.cos(a), v * math.sin(a)); F.f[i]["k"] = 0.12
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); op = min(1, t / 0.05) * (1 - max(0.0, (t - 1.05) / 0.3))
        if t < 0.16:
            for s in (-1, 1):
                for g, h in ((1.0, 2.0), (0.8, 6.0), (0.55, 11.0)): A.blow(cx + s * (8 + 470 * g * t), gy - h * (1 + 4 * t), 5.6 - 1.2 * g, 1.35, s * 560 * g, -60 * h / 6, 1.0); C.blow(cx + s * (10 + 430 * g * t), gy + 5 - 0.3 * h, 3.6, 1.25, s * 520 * g, -20, 1.2)
            for x, g in ((-16, 0.8), (3, 1.15), (19, 0.7)): A.blow(cx + x * (1 + 3 * t), gy - 4 - 300 * g * t, 5.6 - 14 * t, 1.35, x * 6, -540 * g, 1.0)
        A.step(); C.step(); F.step(None, 120.0 if t > 0.25 else 40.0, 0.94 if t < 0.35 else 0.965)
        for a, ln, sd in rays:                                                                     # a broken star, flat on the stones
            rr = np.random.default_rng(int(sd)); n = 6; g = f if math.sin(a) > 0.15 else b; px, py = cx, gy + 1; reach = min(1, t / 0.07)
            for i in range(n):
                if i / n > reach or op < 0.25: break
                nx, ny = px + ln / n * math.cos(a + rr.uniform(-0.6, 0.6)), py + 0.24 * ln / n * math.sin(a + rr.uniform(-0.6, 0.6)); w = (1.9 - 0.26 * i) * op; g.line(px, py, nx, ny, w + 1.2, w * 0.8 + 1.0, VOID); g.line(px, py + 0.7, nx, ny + 0.7, w * 0.4, w * 0.3, (70, 34, 90) if t < 0.5 else SOOT); g.line(px, py - w * 0.5 - 0.6, nx, ny - w * 0.4 - 0.6, 0.6, 0.5, (98, 96, 110)); px, py = nx, ny
        bite = max(0.0, (t - 0.30) / 0.9) * 1.2; on = paint(b, A, bite=bite); wide = nd.binary_dilation(on, iterations=3)
        for x, t0, z in heads:
            u = (t - t0) / 0.6
            if 0 < u < 0.85: h = 70 * (1 - (1 - u) ** 2.3); face(b, cx + x * (1 + 0.9 * u), gy - 12 - h, z * min(1, 0.55 + 3 * u), -math.pi / 2 + x * 0.012, 1.0, 0 if u < 0.42 else 1 if u < 0.66 else 2, 1.4, wide, 1 if x > 0 else -1)
        paint(f, C, bite=max(0.0, (t - 0.1) / 0.7) * 1.25)
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a); x, y = cx + v * t * math.cos(q), gy + 1 + v * t * math.sin(q) + 360 * t * t
            if y < gy + 5: slab(f if i % 3 == 0 else b, x, y, z, a0 + w * t)
        for i, q in enumerate(F.f):
            if q["p"][1] > gy + 4 + (i % 5): q["p"][1] = gy + 4 + (i % 5); q["v"] *= 0; q["w"] = 0; q["a"] = 0.2 * math.sin(i); q["ph"] = 1.57 - t * 9
        kp = 1.05 - max(0.0, (t - 0.85) / 0.5); F.draw(b, t, lambda i: i % 3 != 0, kp); F.draw(f, t, lambda i: i % 3 == 0, kp)
        for g in (b, f): g.put(g.y > gy + 15, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "bw_fall_back", bk, FPS, (cx, gy)); save(OUT, "bw_fall_front", ft, FPS, (cx, gy))


reaper.RIG, reaper.OUT = RIG, OUT
JOBS = {"bw_gather": gather, "bw_wave": wave, "bw_twist": twist, "bw_haul": haul, "bw_fall": land,
        "bw_cut": lambda: reaper.cut("bw_cut", "atk_gale_3", -0.12, 0.045, 0.13, 0.44, 57, [(0.3, 0.3, 11.0, "face"), (0.55, 0.0, 32, "arm"), (0.7, 0.5, 12.5, "face"), (0.92, 0.2, 32, "arm")])}
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
