"""Blood Stands Up. Usage: python -I blood.py <vfx dir> <rig dir> [names]     anchor of all but the wounds: the hero's feet
fling_front: it comes off the blade and lands round him   pool: it lies, and what is about to rise trembles and lights up   row1_*, row2_*, great_*: it stands   pierced, impaled: on the hero"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig" / "tools"))
from given_blood import FLING, G2, G3, HIT_1  # noqa: E402
from kit import COAL, FINE, FIRE, INK, LIGHT, RED, TILE, WIDE, WINE, Frame, Gore, glow, save  # noqa: E402
from loose import wound  # noqa: E402
from world import SPAN, fade, stage  # noqa: E402

W, H, PX, PY = 220, 170, 104, 150; LAND = 0.24                               # how long it flies
#        x, y (depth), half width, height, lean to the hero, delay
ROW1 = [(47, 1, 7, 34, -14, 0.0), (33, 5, 8, 44, -17, 0.018), (19, -3, 9, 55, -20, 0.036), (27, -7, 6, 38, -12, 0.028), (10, 7, 7, 40, -15, 0.05)]
ROW2 = [(-45, 2, 7, 36, 14, 0.0), (-32, -5, 9, 50, 18, 0.018), (-19, 5, 9, 58, 21, 0.036), (-26, 9, 6, 34, 12, 0.03), (-9, -4, 7, 44, 13, 0.05)]
GREAT = [(0, -1, 15, 112, 0, 0.0), (-15, -4, 8, 62, -9, 0.02), (16, -3, 8, 66, 9, 0.02), (-10, 7, 7, 42, -7, 0.035), (12, 8, 7, 46, 8, 0.035)]


def thorn(f: Frame, x, y, w, h, lean, up, melt, hot, seed) -> None:
    """One blade of blood: a broad foot in its pool, a waist, an edge that runs out into a point, bent towards the hero. up 0..1.1 how far it stands, melt 0..1 how far it has run down again."""
    hh = h * up * (1 - melt) ** 1.4
    if hh < 1.5: return
    v = (y - f.y) / hh; on = (v >= 0) & (v <= 1); r = FINE[np.floor(f.y * 0.8 + seed * 9).astype(int) % TILE, seed * 7 % TILE] - 0.5
    ww = w * (1 + 0.9 * melt) * (np.clip(1 - v, 0, 1) ** 0.72 * (0.62 + 0.25 * np.clip(v * 3, 0, 1)) + 0.75 * np.clip(1 - v * 5.5, 0, 1) ** 2) * (1 + 0.28 * r); cx = x + lean * np.clip(v, 0, 1) ** 1.7 + 1.3 * r * (1 - melt); d = f.x - cx; m = on & (np.abs(d) < ww)
    s = -1 if lean > 0 or (lean == 0 and seed % 2) else 1                                     # the side the light is on: away from where it leans
    q = np.pad(m, 1); L, R, T = m & ~q[1:-1, :-2], m & ~q[1:-1, 2:], m & ~q[:-2, 1:-1]; a, b = (L, R) if s < 0 else (R, L)
    f.put(m, INK); f.put(m & (d * s > ww * 0.1) & (d * s < ww * 0.45) & (v < 0.8), COAL); f.put(b | T, WINE); q = np.pad(a, 1); f.put(m & (q[1:-1, 2:] | q[1:-1, :-2]), WINE if hot < 0.35 else RED); f.put(a, glow(hot)); f.put((a | T) & (v > 0.86), LIGHT if hot > 0.6 else glow(hot + 0.1))


def lie(f: Frame, x, y, w, q, glow_: float, seed: int, t: float) -> None:
    """The pool a blade comes out of; glow_ 0..1: it is about to."""
    a = np.arctan2((f.y - y) * 3, f.x - x); n = FINE[((a / math.pi + 1) * 50 + seed * 13).astype(int) % TILE, seed % TILE]; e = np.hypot((f.x - x) / (w * 1.9), (f.y - y) / (w * 0.42 + 0.6)); m = e < q * (0.78 + 0.4 * n); f.put(m, INK); p = np.pad(m, 1); f.put(m & ~p[:-2, 1:-1], RED if glow_ < 0.3 else FIRE)
    if glow_ > 0.05: k = WIDE[np.floor(f.x * 1.4 + 30 * t).astype(int) % TILE, np.floor(f.y * 3).astype(int) % TILE]; f.put(m & (e < 0.75) & (k > 0.74 - 0.27 * glow_), RED if glow_ < 0.6 else FIRE)


ALL = [(r, i, *b) for r, R in enumerate((ROW1, ROW2, GREAT)) for i, b in enumerate(R)]


def fling(o: Path, at) -> None:
    """From FLING - 0.02: one long rope of it leaves the blade and comes apart on the way; every lump falls where a blade will stand."""
    tx, ty = at("atk_blood_1", FLING, "tip"); ex, ey = at("atk_blood_1", FLING - 0.03, "tip"); L = []; w, px = 270, 104; r = np.random.default_rng(81); small = [(r.uniform(0, 0.05), r.uniform(-60, 62), r.uniform(-5, 9), r.uniform(0.7, 1.5), r.uniform(12, 30)) for _ in range(20)]
    lumps = [(0.012 * i, x, y, 0.36 * wd, 10 + 5 * (k % 3)) for i, (row, k, x, y, wd, *_) in enumerate(sorted(ALL, key=lambda b: -b[2]))]
    for k in range(34):
        t = k / 60; f = Frame(w, H); F = np.zeros(f.x.shape); splash = []
        for i, (b, x1, y1, rr, arc) in enumerate(lumps + small):
            u = (t - b) / LAND; g = min(1.0, i / 15); x0, y0 = tx + (ex - tx) * g, ty + (ey - ty) * g
            if 0 <= u < 1:
                x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u * u - arc * 4 * u * (1 - u) * 0.6; vx, vy = x1 - x0, 2 * (y1 - y0) * u - arc * 2.4 * (1 - 2 * u); n = math.hypot(vx, vy); cx, cy = vx / n, vy / n; dx, dy = f.x - px - x, f.y - PY - y; al, ov = dx * cx + dy * cy, dy * cx - dx * cy
                F += np.clip(1.35 - np.hypot(al / (1 + 2.6 * (1 - u)), ov * (1 + 0.25 * np.clip(-al / rr, 0, 2))) / max(1.0, rr), 0, 1.35) ** 2
            elif 1 <= u < 1.9 and rr > 1.6: splash.append((x1, y1, (u - 1) / 0.9, rr))
        m = F > 0.14; q = np.pad(m, 1); up = m & ~q[:-2, 1:-1]; f.put(m, INK); f.put(m & ~q[2:, 1:-1], WINE); f.put(up, RED); f.put(up & (FINE[np.floor(f.y).astype(int) % TILE, np.floor(f.x).astype(int) % TILE] > 0.45), FIRE)
        for x, y, z, rr in splash:
            for j, a in enumerate((-2.7, -2.1, -1.4, -0.9, -0.4)): d = rr * 4.2 * z; f.disc(px + x + math.cos(a) * d, PY + y + math.sin(a) * d * 1.3 + 9 * z * z, 1.5 * (1 - z) + 0.3, INK if j % 2 else RED)
        L.append(f)
    save(o, "fling_front", L, (px, PY))


def pool(o: Path) -> None:
    """20 fps, from FLING + 0.16 to after the last blow. A pool is there from the moment its lump lands, and gone when its blade has stood."""
    T0 = FLING + 0.16; rise = (HIT_1, HIT_1 + G2, HIT_1 + G2 + G3); L = []; order = {(b[0], b[1]): 0.012 * i for i, b in enumerate(sorted(ALL, key=lambda b: -b[2]))}
    for k in range(int((rise[2] + 0.75 - T0) * 20)):
        t = T0 + k / 20; f = Frame(W, H)
        for row, i, x, y, w, h, lean, dl in sorted(ALL, key=lambda b: b[3]):
            q = min(1.0, max(0.0, (t - FLING - 0.02 - order[(row, i)] - LAND) / 0.07)); g = min(1.0, max(0.0, 1 - (rise[row] - t) / 0.42)); end = max(0.0, (t - rise[row] - 0.42) / 0.3)
            if q > 0 and end < 1: lie(f, PX + x, PY + y, w * (0.78 if row < 2 else 0.9), q * (1 - end) * (1 + 0.12 * g * math.sin(t * 40 + i)), g if t < rise[row] + 0.1 else 0.0, row * 5 + i, t)
        L.append(f)
    save(o, "pool", L, (PX, PY), fps=20.0)


def stand(o: Path, name: str, row: list, seed: int, big: float) -> None:
    """From HIT - 0.07: up in four frames, past its height and back, stands, and runs down into its pool. Blades nearer than his feet are in the front sheet."""
    L, M = [], []; r = np.random.default_rng(seed); g = Gore(PY + 9, 420.0); hold = 0.30 + 0.14 * big
    for x, y, w, h, lean, dl in row:
        for _ in range(4 + int(4 * big)): a = math.radians(r.uniform(235, 305)); v = r.uniform(70, 150 + 60 * big); g.add(0.06 + dl + r.uniform(0, 0.03), r.uniform(0.35, 0.6), PX + x + r.uniform(-4, 4) + lean * 0.4, PY + y - h * r.uniform(0.2, 0.8), v * math.cos(a), v * math.sin(a), r.uniform(0.7, 1.9))
        for _ in range(4): g.add(0.07 + dl + hold + r.uniform(0, 0.12), r.uniform(0.2, 0.35), PX + x + lean * r.uniform(0.2, 0.7), PY + y - h * r.uniform(0.2, 0.6), r.uniform(-14, 14), 10, r.uniform(0.9, 2.0))
    for k in range(int((0.07 + hold + 0.5) * 60)):
        t = k / 60; f, q = Frame(W, H), Frame(W, H)
        for i, (x, y, w, h, lean, dl) in sorted(enumerate(row), key=lambda b: b[1][1]):
            u = (t - 0.01 - dl) / 0.065; up = 0 if u < 0 else (1 - (1 - min(1, u)) ** 2) * (1 + 0.10 * math.sin(math.pi * min(1.0, max(0.0, (u - 0.7) / 1.8)))); melt = min(1.0, max(0.0, (t - 0.07 - dl - hold) / 0.26)); thorn(q if y > 0 else f, PX + x, PY + y + 1, w, h, lean, up, melt, max(0.3, 1 - t / 0.34), seed + i)
        g.draw(q, t, 0.55); L.append(f); M.append(q)
    save(o, name + "_back", L, (PX, PY)); save(o, name + "_front", M, (PX, PY))


if __name__ == "__main__":
    o, rig = Path(sys.argv[1]), Path(sys.argv[2]); names = sys.argv[3:] or ["fling", "pool", "row1", "row2", "great", "pierced", "impaled"]
    if "fling" in names: fling(o, stage(rig, lambda c, t: SPAN))
    if "pool" in names: pool(o)
    if "row1" in names: stand(o, "row1", ROW1, 82, 0.0)
    if "row2" in names: stand(o, "row2", ROW2, 83, 0.0)
    if "great" in names: stand(o, "great", GREAT, 84, 1.0)
    if "pierced" in names: wound(o, "pierced", [(16, 18, -10, -14, 6.0, -3), (12, 30, -12, 4, 5.0, -3)], 85, (190, 260))
    if "impaled" in names: wound(o, "impaled", [(0, 36, 0, -36, 11.0, 2)], 86, (235, 305))
