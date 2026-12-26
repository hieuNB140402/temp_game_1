"""The Gargoyle's attacks in stone (2026-12-26): python -I grit.py <out dir> [names]    then pack.py. 60 fps, 1 px = 4.96 pt.
  grit_drive   Blade Thrust, the stone point goes in: torn strands of ground stone dragged in behind the blade, flint where it meets the plate (frame 2 = the touch). Pivot = the point, on the hero's chest.
  grit_out     ... and what it knocks out of his back when it lands ("on": "HIT"): long flakes of stone thrown on in the way of the thrust, chips and dust to the left, falling to the floor 27 px below. Pivot = the same point.
  grit_kick    a clawed foot tears off the paving: a low kick of dust and gravel to the right. Pivot on the ground.
  grit_gash_up, grit_gash_down   Twin Cut lands (on HIT): the cut stands open across him in flakes. Pivot = his chest.
  grit_split   Twin Cut, last blow: the paving cracks and stands up. The wakes of the two cuts are in grit_trail.py (they follow the rig)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from gritkit import Chips, Frame, dust, lattice, save, spark, splinter, star, strand  # noqa: E402

CRACK, LIT_EDGE = (16, 15, 19), (120, 112, 104)
OUT = Path(sys.argv[1]); ONLY = set(sys.argv[2:])


def grit_drive() -> None:
    r = np.random.default_rng(41); W, H, cx, cy = 118, 76, 50.0, 37.0; grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.3)
    S = [(0.6, 0.0, 42, 2.9, 0.0, 0.8, 1), (-4.0, -7.0, 25, 1.0, 0.012, 1.7, 1), (5.5, 5.0, 31, 1.2, 0.006, 2.6, -1), (9.0, 15.0, 15, 0.8, 0.018, 3.9, -1)]      # dy at the tail, at the tip, length, half width, delay, phase
    crumbs = [(r.uniform(2, 46), r.uniform(-1, 1) * r.uniform(1, 9), r.uniform(-50, 10), r.uniform(-40, 25), r.uniform(0, 0.05), r.uniform(0.16, 0.4)) for _ in range(64)]
    sp = [(r.uniform(-28, 74), r.uniform(70, 210), r.uniform(4, 9), r.uniform(0.07, 0.17)) for _ in range(9)] + [(r.uniform(110, 250), r.uniform(60, 130), r.uniform(3, 5), r.uniform(0.05, 0.1)) for _ in range(5)]
    fr = []
    for k in range(28):
        f, t = Frame(W, H), (k - 2) / 60
        for d0, d1, L, w, late, ph, up in S:
            q = min(1.0, max(0.0, (t + 0.05 - late) / 0.05)); head = cx + abs(d1) * 0.9 + 34 * (1 - q) ** 1.6; tail = cx + L * min(1.0, 0.35 + q); tail -= max(0.0, t - 0.03) * 95
            if q <= 0 or tail - head < 3: continue
            u = np.linspace(0, 1, 40); x = head + (tail - head) * u; y = cy + d1 * 0.4 * (1 - u) + d0 * u ** 0.8 + (1.6 * np.sin(4.0 * u + ph) + 0.7 * np.sin(13 * u + 3 * ph)) * u
            strand(f, np.stack([x, y], 1), w * np.sin(np.pi * np.minimum(1, 0.08 + u ** 0.62 * 0.95)) ** 0.8 * (1 + 0.6 * np.sin(17 * u + 7 * ph)) * (1 - 0.45 * u), 1, grain, 0.18 + 0.1 * (q >= 1) + max(0.0, t - 0.03) * 3.8)
        for x0, dy, vx, vy, t0, life in crumbs:
            u = t - t0
            if 0 <= u < life: f.put((np.abs(f.x - cx - x0 - vx * u) < 0.6) & (np.abs(f.y - cy - dy - vy * u - 150 * u * u) < 0.6), (206, 197, 180) if u < 0.08 else (146, 137, 126) if u < 0.2 else (96, 90, 88))
        if t >= -0.001:
            for a, v, L, life in sp:
                if t < life: q = 1 - t / life; d = 3 + v * t * (1 - 0.8 * t); spark(f, cx + d * math.cos(math.radians(a)), cy - d * math.sin(math.radians(a)) + 170 * t * t, a - 70 * t, L * q, 1.5, q)
            if k - 2 < 6: star(f, cx, cy, (4.5, 6.5, 5.0, 3.5, 2.4, 1.6)[k - 2], r)
        fr.append(f)
    save(OUT, "grit_drive", fr, 60.0, (cx, cy))


def grit_out() -> None:
    r = np.random.default_rng(17); W, H, cx, cy = 124, 66, 98.0, 34.0; gy = cy + 27; grain = 0.65 * lattice(r, H, W, 3.6) + 0.35 * lattice(r, H, W, 1.2)
    big = Chips(r, 9, (cx - 7, cy), (128, 206), (85, 200), (1.3, 2.7), ground=gy, life=(0.42, 0.72)); small = Chips(r, 22, (cx - 6, cy), (110, 235), (60, 230), (0.4, 1.2), ground=gy, life=(0.25, 0.6))
    puffs = [(cx - 6, cy + r.uniform(-3, 3), -r.uniform(8, 46) * 1.0, r.uniform(-13, 9), r.uniform(3, 7.5), r.uniform(0, 0.05), r.uniform(0.3, 0.56)) for _ in range(15)]
    knock = Chips(r, 20, (cx, cy), (95, 255), (50, 165), (0.5, 1.7), g=300, t0=0.05, life=(0.14, 0.36)); veil = [(cx, cy, 24 * math.cos(q) * r.uniform(0.5, 1.2) - 3, 20 * math.sin(q) * r.uniform(0.5, 1.1), r.uniform(3, 6), r.uniform(0.02, 0.06), r.uniform(0.2, 0.34)) for q in np.linspace(0, 6.0, 11)]
    flakes = [(a, L, w, r.uniform(0, 0.012)) for a, L, w in ((104, 13, 2.0), (128, 27, 3.0), (157, 17, 2.3), (186, 22, 2.6), (214, 12, 1.8), (238, 20, 2.4), (62, 9, 1.6), (-64, 8, 1.5))]      # thrown on in the way of the thrust, uneven: no flower
    fr = []
    for k in range(44):
        f, t = Frame(W, H), k / 60
        dust(f, puffs, t, grain); dust(f, veil, t, grain, 0.1); small.draw(f, t); big.draw(f, t)
        for a, L, w, t0 in flakes:                                                               # the stone stands out of the blow, holds three frames, breaks from its root
            u = t - t0 + 0.012
            if u <= 0 or u > 0.115: continue
            g = min(1.0, 0.45 + u / 0.036); off = max(0.0, u - 0.055) * 150; k2 = max(0.0, 1 - max(0.0, u - 0.05) / 0.07); splinter(f, cx + (2.5 + off) * math.cos(math.radians(a)), cy - (2.5 + off) * math.sin(math.radians(a)), a, L * g * k2, w * (0.4 + 0.6 * k2))
        knock.draw(f, t)
        if k < 6: star(f, cx, cy, (8.0, 10.5, 9.0, 6.0, 3.6, 2.0)[k], r)
        f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "grit_out", fr, 60.0, (cx, cy))


def grit_kick() -> None:
    r = np.random.default_rng(9); W, H, cx, gy = 84, 34, 14.0, 30.0; grain = 0.65 * lattice(r, H, W, 3.4) + 0.35 * lattice(r, H, W, 1.2)
    puffs = [(cx + r.uniform(-3, 5), gy - 1, r.uniform(4, 46), -r.uniform(1, 11), r.uniform(2.2, 5.4), r.uniform(0, 0.06), r.uniform(0.24, 0.42)) for _ in range(13)]; bits = Chips(r, 12, (cx, gy - 1), (18, 72), (55, 150), (0.4, 1.5), ground=gy, life=(0.25, 0.42))
    fr = []
    for k in range(27):
        f, t = Frame(W, H), k / 60
        dust(f, puffs, t, grain); bits.draw(f, t); f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "grit_kick", fr, 60.0, (cx, gy))


def gash(name: str, seed: int, way: float, flakes: list, fall: float) -> None:
    """The cut opened across him: flakes of stone stand along its line, thrown on in the way (deg) the edge went, then chips and dust."""
    r = np.random.default_rng(seed); W, H, cx, cy = 116, 84, 74.0, 46.0; gy = cy + 32; grain = 0.65 * lattice(r, H, W, 3.6) + 0.35 * lattice(r, H, W, 1.2); c, s = math.cos(math.radians(way)), -math.sin(math.radians(way))
    big = Chips(r, 8, (cx - 3, cy), (way - 30, way + 42), (90, 205), (1.2, 2.6), ground=gy, life=(0.4, 0.7)); small = Chips(r, 26, (cx, cy), (way - 45, way + 60), (60, 220), (0.4, 1.2), ground=gy, life=(0.22, 0.55))
    puffs = [(cx + c * q, cy + s * q, 22 * c * r.uniform(0.3, 1.2) - 12, 22 * s * r.uniform(0.3, 1.2) + fall, r.uniform(3, 6.5), r.uniform(0, 0.05), r.uniform(0.26, 0.5)) for q in np.linspace(-17, 17, 13)]
    fr = []
    for k in range(42):
        f, t = Frame(W, H), k / 60
        dust(f, puffs, t, grain); small.draw(f, t); big.draw(f, t)
        for q, a, L, w in flakes:                                     # q = place along the cut; it opens in the way of the edge
            u = t - 0.010 * (q + 18) / 18 + 0.016
            if u <= 0 or u > 0.12: continue
            g = min(1.0, 0.45 + u / 0.036); off = max(0.0, u - 0.055) * 150; k2 = max(0.0, 1 - max(0.0, u - 0.05) / 0.07); splinter(f, cx + c * q + off * math.cos(math.radians(a)), cy + s * q - off * math.sin(math.radians(a)), a, L * g * k2, w * (0.4 + 0.6 * k2))
        if k < 5: star(f, cx, cy, (6.5, 9.0, 7.0, 4.5, 2.5)[k], r)
        f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, 60.0, (cx, cy))


def grit_gash_up() -> None: gash("grit_gash_up", 23, 112, [(-15, 146, 11, 1.7), (-8, 128, 18, 2.4), (-1, 152, 14, 2.0), (5, 112, 25, 3.0), (10, 78, 13, 1.9), (13, 133, 19, 2.4), (-4, 40, 8, 1.5)], -4)
def grit_gash_down() -> None: gash("grit_gash_down", 29, 246, [(-16, 214, 12, 1.8), (-9, 236, 20, 2.6), (-2, 204, 17, 2.3), (4, 249, 27, 3.2), (9, 286, 12, 1.9), (12, 222, 20, 2.6), (0, 160, 9, 1.6)], 6)


def grit_split() -> None:
    """Twin Cut, the last blow goes on into the paving: it cracks towards the hero, slabs of it stand up and drop, stones and dust. Pivot = where the blade goes in, on the ground."""
    r = np.random.default_rng(53); W, H, cx, gy = 168, 84, 104.0, 68.0; grain = 0.65 * lattice(r, H, W, 3.8) + 0.35 * lattice(r, H, W, 1.2)
    runs = []                                                          # the cracks: (points, delay): long ones to the left, short ones to the right, flat as the floor is seen
    for x1, y1, n, late in ((-70, 3, 14, 0.0), (-40, 10, 9, 0.02), (-30, -5, 8, 0.015), (28, 5, 7, 0.01), (-13, 11, 5, 0.03)):
        q = np.linspace(0, 1, n); P = np.stack([cx + x1 * q, gy + 1 + y1 * q], 1); P[1:-1] += np.stack([r.uniform(-2.6, 2.6, n - 2), r.uniform(-2.6, 2.6, n - 2)], 1); runs.append((P, late))
    slabs = [(-9, 11, 5.0, -0.5, 0.0), (9, 9, 4.2, 0.55, 0.0), (-24, 9, 4.0, -0.38, 0.018), (-39, 7, 3.2, -0.42, 0.034), (22, 6, 3.0, 0.4, 0.02), (-54, 5, 2.4, -0.3, 0.05)]      # x, width, height, tilt, delay
    big = Chips(r, 13, (cx, gy - 2), (52, 142), (130, 270), (1.4, 3.0), g=640.0, ground=gy + 2, life=(0.5, 0.85)); small = Chips(r, 34, (cx - 4, gy - 2), (30, 155), (80, 270), (0.4, 1.3), g=640.0, ground=gy + 3, life=(0.3, 0.7))
    puffs = [(cx + q, gy - 1, q * 0.5 + r.uniform(-9, 9), -r.uniform(4, 20) * max(0.25, 1 - abs(q) / 70), r.uniform(3.5, 8), 0.012 + abs(q) / 1100 + r.uniform(0, 0.03), r.uniform(0.36, 0.72)) for q in np.concatenate([r.uniform(-60, 34, 20), r.uniform(-14, 14, 8)])]
    fr = []
    for k in range(58):
        f, t = Frame(W, H), k / 60; gone = max(0.0, (t - 0.55) / 0.4)
        for P, late in runs:
            g = min(1.0, max(0.0, (t - late + 0.02) / 0.07)); n = len(P) - 1
            for i in range(n):
                e = min(1.0, g * n - i)
                if e <= 0 or (gone > 0 and i / n > 1 - gone): continue
                a, b = P[i], P[i] + (P[i + 1] - P[i]) * e; w = (1.9 if i < n * 0.3 else 1.0)
                f.line(a[0], a[1] + 1.1, b[0], b[1] + 1.1, w, max(0.8, w - 0.3), LIT_EDGE); f.line(a[0], a[1], b[0], b[1], w, max(0.8, w - 0.3), CRACK)
        dust(f, [q for q in puffs if q[1] and q[0] % 2 < 1], t, grain)
        for x, w, h, tilt, late in slabs:
            u = t - late
            if u <= 0 or u > 0.3: continue
            up = min(1.0, u / 0.045) * (1.0 if u < 0.16 else max(0.0, 1 - (u - 0.16) / 0.12)); a = tilt * up; X, Y = cx + x, gy - h * 1.25 * up; c, s = math.cos(a), math.sin(a); U, V = (f.x - X) * c + (f.y - Y) * s, -(f.x - X) * s + (f.y - Y) * c
            f.put((np.abs(U) < w / 2 + 1) & (np.abs(V) < h / 2 + 1) & (f.y <= gy + 1), CRACK); m = (np.abs(U) < w / 2) & (np.abs(V) < h / 2) & (f.y <= gy); f.put(m, (96, 90, 88)); f.put(m & (V < -h / 2 + 1.5), (206, 197, 180) if u < 0.2 else (146, 137, 126)); f.put(m & (V > 0.5), (54, 51, 56)); f.put(m & (grain < 0.36) & (V > -h / 2 + 1.5), (54, 51, 56))
        dust(f, [q for q in puffs if q[0] % 2 >= 1], t, grain, 0.05); small.draw(f, t); big.draw(f, t)
        if k < 5: star(f, cx, gy - 2, (6.0, 8.5, 6.5, 4.0, 2.2)[k], r)
        fr.append(f)
    save(OUT, "grit_split", fr, 60.0, (cx, gy))


for fn in (grit_drive, grit_out, grit_kick, grit_gash_up, grit_gash_down, grit_split):
    if not ONLY or fn.__name__ in ONLY: fn()
