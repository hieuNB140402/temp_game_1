"""The Spearman's attacks in the iron of his gate (2026-12-27): python -I iron.py <rig dir> <out dir> [names]    then pack.py. 60 fps, 1 px = 4.96 pt.
  iron_drive   the long point goes in: one thin black bar of a wake that sheds rust, a dull spark (frame 2 = the touch). Pivot = the point, on the hero's chest.
  iron_out     ... when it lands ("on": "HIT"): the bars of the gate stand out of his back (drawn "behind" him), hold, and fall to rust. Pivot = the same point.
  iron_sweep   Twin Spear, the chop: the wake of the blade, laid on the way it really goes (run again after changing the clip). Pivot = the rig point "stones".
  iron_gate    ... and what it pulls down with it: a row of pointed bars that strikes the paving behind him, stands, and rusts away ("behind"). Pivot on the ground.
  iron_fence   the low bars that fall in front of him with it, so that he stands caged and is still seen.
Strands, dust and stones come from ../../enemy_gargoyle/fx/gritkit.py."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1] / "enemy_gargoyle" / "fx"), str(HERE.parents[1] / "enemy_gargoyle" / "rig" / "tools")]
import gritkit as gk  # noqa: E402
from gritkit import Chips, Frame, dust, lattice, save, spark  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), set(sys.argv[3:])
INK, DARK, MID, LIT = (15, 14, 18), (44, 42, 48), (82, 78, 80), (138, 131, 126)
RUST = ((66, 29, 20), (116, 53, 30), (168, 90, 48))
gk.INK, gk.DARK, gk.MID, gk.LIT, gk.PALE = INK, INK, DARK, MID, LIT           # the strands of iron: darker than the Gargoyle's stone


def flakes(r, n, at, spread, way, v, g=210.0, life=(0.2, 0.55), size=(0, 2)):
    """Rust: thin scales that turn over as they fall (one or two px wide, now edge on, now flat)."""
    return [(at[0] + r.uniform(*spread[0]), at[1] + r.uniform(*spread[1]), math.radians(r.uniform(*way)), r.uniform(*v), r.uniform(0, 0.05), r.uniform(*life), int(r.integers(0, 3)), r.uniform(7, 17), int(r.integers(*size)), g * r.uniform(0.6, 1.2)) for _ in range(n)]


def shed(f: Frame, fl: list, t: float, floor: float = 1e9) -> None:
    for x0, y0, a, v, t0, life, c, w, z, g in fl:
        u = t - t0
        if u < 0 or u > life: continue
        x, y = x0 + v * u * math.cos(a) * (1 - 0.6 * u) + 1.3 * math.sin(w * u), min(floor, y0 - v * u * math.sin(a) * (1 - 0.6 * u) + g * u * u / 2); flat = abs(math.sin(w * u + c)) > 0.5
        f.put((np.abs(f.x - x) < (1.1 if flat and z else 0.6)) & (np.abs(f.y - y) < 0.6), RUST[c])


def bar(f: Frame, x0, y0, x1, y1, w, eat, grain, point=5.0) -> None:
    """A square gate bar from its root (x0, y0) to its point (x1, y1): lit along the upper or left side, rust in the pits; `eat` 0..1 of it is gone."""
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1.5: return
    c, s = (x1 - x0) / L, (y1 - y0) / L; u, v = (f.x - x0) * c + (f.y - y0) * s, -(f.x - x0) * s + (f.y - y0) * c; h = np.where(u > L - point, w * np.clip((L - u) / point, 0, 1), w); lit = v if abs(c) > abs(s) and c > 0 else -v if abs(c) > abs(s) else (v if s < 0 else -v)
    keep = grain > eat; f.put((u > -0.5) & (u < L + 1) & (np.abs(v) < h + 0.95) & keep, INK); m = (u > 0) & (u < L) & (np.abs(v) < h) & keep; f.put(m, DARK); f.put(m & (lit < 0.25 * w), MID); f.put(m & (lit < -0.45 * w), LIT); f.put(m & (grain < eat + 0.2) & (grain < 0.5 + eat), RUST[1]); f.put(m & (grain < eat + 0.07) & (grain < 0.3 + eat), RUST[2])


def iron_drive() -> None:
    r = np.random.default_rng(61); W, H, cx, cy = 128, 58, 44.0, 27.0; grain = 0.6 * lattice(r, H, W, 3.0) + 0.4 * lattice(r, H, W, 1.2)
    fl = flakes(r, 46, (cx, cy), ((0, 62), (-2.5, 2.5)), (-60, 150), (6, 48), life=(0.18, 0.46)); sp = [(r.uniform(120, 240), r.uniform(60, 150), r.uniform(3, 6), r.uniform(0.06, 0.13)) for _ in range(7)]; fr = []
    for k in range(30):
        f, t = Frame(W, H), (k - 2) / 60
        for dy, L, w, late in ((0.0, 74, 1.7, 0.0), (-3.6, 40, 0.8, 0.012), (3.4, 52, 0.9, 0.006)):
            q = min(1.0, max(0.0, (t + 0.05 - late) / 0.05)); head = cx + abs(dy) * 1.4 + 36 * (1 - q) ** 1.6; tail = cx + L * min(1.0, 0.4 + q) - max(0.0, t - 0.03) * 150
            if q <= 0 or tail - head < 3: continue
            u = np.linspace(0, 1, 40); gk.strand(f, np.stack([head + (tail - head) * u, cy + dy * (1 - 0.5 * u) + 0.5 * np.sin(7 * u + dy)], 1), np.maximum(0.45, w * (1 - u) ** 0.35), 1, grain, 0.08 + max(0.0, t - 0.03) * 3.6)
        shed(f, fl, t)
        if t >= -0.001:
            for a, v, L, life in sp:
                if t < life: q = 1 - t / life; d = 2 + v * t; spark(f, cx + d * math.cos(math.radians(a)), cy - d * math.sin(math.radians(a)) + 200 * t * t, a - 60 * t, L * q, 1.0, 0.65 * q)
            if t < 0.06: z = (3.0, 4.5, 3.5, 2.0)[min(3, k - 2)]; f.line(cx - z, cy, cx + z, cy, 1.6, 0.6, gk.FLINT[1]); f.line(cx, cy - z * 0.7, cx, cy + z * 0.7, 1.6, 0.6, gk.FLINT[1]); f.put((np.abs(f.x - cx) < z * 0.45) & (np.abs(f.y - cy) < z * 0.45), gk.FLINT[2])
        fr.append(f)
    save(OUT, "iron_drive", fr, 60.0, (cx, cy))


def iron_out() -> None:
    r = np.random.default_rng(67); W, H, cx, cy = 112, 72, 84.0, 36.0; gy = cy + 29; grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2)
    B = [(-15, 34, 1.5, 0.02), (-7.5, 44, 1.8, 0.008), (0, 54, 2.1, 0.0), (7.5, 41, 1.8, 0.01), (15, 31, 1.5, 0.024)]       # height, length, half width, delay: the bars of one grate
    fl = flakes(r, 90, (cx, cy), ((-50, -6), (-17, 17)), (60, 220), (5, 60), life=(0.22, 0.6)); fl = [(x, y, a, v, 0.16 + 3 * t0, *q) for x, y, a, v, t0, *q in fl]; first = flakes(r, 24, (cx, cy), ((-10, 4), (-9, 9)), (110, 250), (60, 190), life=(0.14, 0.32), size=(0, 1)); fr = []
    for k in range(46):
        f, t = Frame(W, H), k / 60; eat = max(0.0, (t - 0.15) / 0.22) ** 1.3; back = max(0.0, t - 0.15) * 26
        for x in (-19, -34):                                                       # the two flat ties across them
            q = min(1.0, max(0.0, (t - 0.018) / 0.05))
            if q > 0 and eat < 1: h = (17 if x > -30 else 12) * q; bar(f, cx + x + back * 0.3, cy - h, cx + x + back * 0.3, cy + h, 1.3, eat, grain, 0.1)
        for dy, L, w, late in B:
            q = min(1.0, max(0.0, (t + 0.022 - late) / 0.04)); q = 1 - (1 - q) ** 2.2; over = 3.0 * math.sin(min(1.0, max(0.0, (t - 0.03) / 0.07)) * math.pi)
            if q > 0 and eat < 1: bar(f, cx + 2, cy + dy * 0.8, cx - 9 - (L + over) * q, cy + dy, w, eat, grain, 6.5)
        shed(f, first, t, gy); shed(f, fl, t, gy); f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "iron_out", fr, 60.0, (cx, cy))


def iron_sweep() -> None:
    import gargoyle_pose as vp
    rig = json.loads((RIG / "rig.json").read_text()); R = vp.Rig({p["name"]: p for p in rig["parts"]}); G = rig["grid"]; clip = rig["anims"]["atk_scombo_2"]; hit = clip["hit"]; W, H, PX, PY = 124, 108, 92.0, 98.0; sx, sy = rig["fx_points"]["stones"][1]; ox, oy = rig["ground"][0] + sx, rig["ground"][1] + sy
    def pose(t):
        out = {}
        for tr in clip["tracks"]:
            ks = tr["keys"]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); a, b = ks[j - 1], ks[j]; u = max(0.0, min(1.0, (t - a[0]) / max(1e-6, b[0] - a[0]))); out[tr["part"]] = tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
        return out
    def edge(t):
        p = pose(t); q = [R.point(p, *rig["fx_points"][n]) for n in ("spear_tip", "spear_mid")]; return [(PX + (x - ox) / G, PY + (y - oy) / G) for x, y in q]
    r = np.random.default_rng(71); grain = 0.6 * lattice(r, H, W, 3.0) + 0.4 * lattice(r, H, W, 1.2); tm = np.linspace(-0.09, 0.06, 140); P = np.array([edge(hit + t) for t in tm]); fl = []
    for _ in range(80): i = int(r.integers(10, 139)); d = r.uniform(0, 0.7); p = P[i, 0] * (1 - d) + P[i, 1] * d; v = P[i, 0] - P[i - 3, 0]; q = flakes(r, 1, p, ((0, 0), (0, 0)), (math.degrees(math.atan2(-v[1], v[0])) - 25, math.degrees(math.atan2(-v[1], v[0])) + 25), (10, 80), life=(0.16, 0.5))[0]; fl.append((*q[:4], tm[i], *q[5:]))
    fr = []
    for k in range(int((0.1 + 0.06 + 0.17 + 0.3) * 60)):
        now = -0.1 + k / 60; f = Frame(W, H)
        for depth, wid, own, torn in ((0.7, 0.8, 0.09, 0.3), (0.32, 1.0, 0.12, 0.2), (0.0, 1.9, 0.17, 0.05)):
            m = (tm <= now) & (tm > now - own)
            if m.sum() < 4: continue
            age = (now - tm[m]) / own; n = np.arange(m.sum()); gk.strand(f, P[m, 0] * (1 - depth) + P[m, 1] * depth, np.maximum(0.45, wid * (1 - age) ** 0.6 * np.minimum(1, (n + 2) / 12)), 1, grain, torn + 0.66 * age ** 1.4)
        shed(f, fl, now, PY); f.put(f.y > PY + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "iron_sweep", fr, 60.0, (PX, PY))


def gate(name: str, seed: int, X: tuple, T: tuple, ties: tuple, wid: float, low: float) -> None:
    """Frame 6 = the points strike. `low`: the front row stands so much nearer (lower on the screen)."""
    r = np.random.default_rng(seed); W, H, cx, gy = 118, 112, 59.0, 100.0; grain = 0.6 * lattice(r, H, W, 3.6) + 0.4 * lattice(r, H, W, 1.2); gy += low; N = len(X)
    stones = Chips(r, 26, (cx, gy - 1), (30, 150), (60, 210), (0.5, 2.0), g=640.0, ground=gy + 2, life=(0.3, 0.65)); stones.p = [(cx + r.uniform(-26, 26), *q[1:]) for q in stones.p]
    puffs = [(cx + x, gy - 1, x * 0.55 + r.uniform(-8, 8), -r.uniform(3, 13), r.uniform(3, 6.5), r.uniform(0, 0.04), r.uniform(0.3, 0.6)) for x in r.uniform(-30, 30, 26)]
    fl = [(cx + X[i % N] + r.uniform(-2, 2), gy - r.uniform(2, T[i % N]), math.radians(r.uniform(0, 360)), r.uniform(2, 22), 0.24 + r.uniform(0, 0.16), r.uniform(0.22, 0.5), int(r.integers(0, 3)), r.uniform(7, 17), int(r.integers(0, 2)), r.uniform(150, 260)) for i in range(18 * N)]; fr = []
    for k in range(58):
        f, t = Frame(W, H), (k - 6) / 60; up = 62 * max(0.0, -t / 0.1) ** 1.25; jolt = 1.6 * math.sin(t * 95) * math.exp(-t / 0.05) if t > 0 else 0.0; eat = max(0.0, (t - 0.24) / 0.2) ** 1.2
        if eat < 1:
            for h in ties: bar(f, cx + X[0] - 3, gy - h - up + jolt, cx + X[-1] + 3, gy - h - up + jolt, 1.1, eat, grain, 0.1)
            for x, h in zip(X, T): bar(f, cx + x, gy - h - up + jolt, cx + x, gy + 2 - up + jolt, wid, eat, grain, 6.0)
        if t >= 0:
            for x in X:
                g = min(1.0, 0.4 + t / 0.03); f.line(cx + x - 2.5 * g, gy + 1.6, cx + x + 3 * g, gy + 1.6 + (x % 3) * 0.4, 1.0, 1.0, INK)
            dust(f, puffs, t, grain, 0.08); stones.draw(f, t)
        shed(f, fl, t, gy + 1); f.put(f.y > gy + 4, (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, 60.0, (cx, gy - low))


def iron_gate() -> None: gate("iron_gate", 73, (-26, -17, -8, 1, 10, 19, 28), (50, 57, 61, 63, 60, 56, 48), (18, 36), 1.6, -2)
def iron_fence() -> None: gate("iron_fence", 79, (-23, -8, 8, 24), (27, 30, 29, 25), (13,), 1.5, 3)


for fn in (iron_drive, iron_out, iron_sweep, iron_gate, iron_fence):
    if not ONLY or fn.__name__ in ONLY: fn()
