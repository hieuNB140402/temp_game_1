"""What the Half-Given's attacks share: his points read off the rig, the blade's way through the air, stone that breaks (after the Pyre Eater's leap.py). Cells are the hero's pixel, places from the hero's feet."""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools"))
from kit import ASH, COAL, EDGE, FINE, FIRE, GOLD, INK, LIGHT, RED, SLAG, STEEL, TILE, WIDE, WINE, Fire, Frame, glow, heat, save, sparks  # noqa: E402

FLAT = 0.3; K = 0.775 / 4.96; SPAN = 561.6 / 4.96                         # where he stands at home


def stage(rig: Path, body):
    """at(clip, t, point) -> cells from the hero's feet; body(clip, t) = where he stands then (cells)"""
    a = sys.argv; sys.argv = ["pose", str(rig)]; sp = importlib.util.spec_from_file_location("pose", HERE / "pose.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sys.argv = a
    tr = {c: {k["part"]: k["keys"] for k in v["tracks"]} for c, v in m.R["anims"].items()}
    def at(clip: str, t: float, name: str = "tip") -> tuple:
        part, (ox, oy) = m.R["fx_points"][name]; T = tr[clip]
        for ks in T.values():                                              # a turn counted off in one hard step (given_pose.tracks): never look into the step itself
            for a, b in zip(ks, ks[1:]): t = b[0] if a[0] < t < b[0] and b[0] - a[0] < 0.002 else t
        def world(n):
            p = m.P[n]; v = m.val(T[n], t) if n in T else [0, 0, 0]; par = p["parent"]; o = m.P[par]["pivot"] if par else (0, 0); lx, ly = p["pivot"][0] - o[0] + v[0], p["pivot"][1] - o[1] + v[1]
            if not par: return lx, ly, v[2]
            x, y, r = world(par); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); return x + lx * c - ly * s, y + lx * s + ly * c, r + v[2]
        x, y, r = world(part); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); return (x + ox * c - oy * s - 500) * K + body(clip, t), (y + ox * s + oy * c - 860) * K
    return at


def blade(f: Frame, at, clip: str, now: float, t0: float, t1: float, px, py, keep: float = 0.12, wide: float = 0.62, trail: float = 0.085, hot: float = 0.0, seed: int = 0) -> None:
    """The way the edge has cut: a black swath, deepest at the blade and running out to a point behind it, torn on its inner side; one bright line where the point went. hot 0..1: how much that line glows.
    now: clip time; the cut goes from t0 to t1, and closes from its tail within `keep` s after that."""
    n = 72; end = min(now, t1); tail = max(t0, end - trail) + max(0.0, now - t1) / keep * trail
    if end - tail < 0.004: return
    P = [tail + (end - tail) * i / n for i in range(n + 1)]; Q = [(at(clip, q), at(clip, q, "eye")) for q in P]; thin = 1.0 - 0.75 * max(0.0, now - t1) / keep
    def pt(i, w): (ax, ay), (bx, by) = Q[i]; return px + ax + (bx - ax) * w, py + ay + (by - ay) * w
    rim = [(0.0, 0.10, glow(hot)), (0.03, 0.06, LIGHT)] if hot > 0.1 else [(0.0, 0.10, EDGE), (0.02, 0.055, (226, 222, 226))]
    body = [(0.02, 1.0, INK), (0.05, 0.74, WINE), (0.05, 0.50, RED), (0.05, 0.30, FIRE), (0.04, 0.17, GOLD)] if hot > 0.9 else [(0.02, 1.0, INK), (0.08, 0.55, COAL), (0.10, 0.26, SLAG if hot < 0.1 else WINE)] + [(0.05, 0.16, RED)] * (hot > 0.55)
    for lo, hi, col in body + rim:
        for i in range(n):
            u = (i + 0.5) / n; w = wide * u ** 0.75 * thin; k = 1.0 if hi <= 0.1 else 0.62 + 0.55 * FINE[(i * 2 + seed * 31) % TILE, (seed * 13 + int(hi * 50)) % TILE]; a, b = w * lo, w * hi * k
            if hi <= 0.1:                                                  # the line keeps its width
                if u < 0.12: continue
                a, b = 0.015 * lo * 10, 0.012 + 0.03 * (hi / 0.1) * u
            q = [pt(i, a), pt(i + 1, a), pt(i + 1, b), pt(i, b)]
            if abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))) > 0.02: f.poly(q, col)


def out(t: float) -> float: q = max(0.0, min(1.0, t / 0.09)); return 1 - (1 - q) ** 3 + 0.12 * math.sin(math.pi * q)


def dust(f: Frame, F: Fire, t: float, climb: float = 14.0) -> None:
    H, S = F.field(f, t, 1.0, 4.0, climb); X, Y = np.floor(f.x).astype(int), np.floor(f.y + climb * t).astype(int); n = 0.6 * WIDE[Y % TILE, X % TILE] + 0.4 * FINE[(Y + 9) % TILE, X % TILE]; k = S - (n - 0.2) * 1.05
    for lo, col in ((0.10, INK), (0.24, COAL), (0.46, SLAG), (0.74, ASH)): f.put((k > lo) & (S > 0), col)


class Cracks:
    """Jagged cracks out of (cx, cy) over the floor; draw(q) shows the share q of them, col the fire inside, w how wide."""
    def __init__(self, seed: int, n: int, r0: float, r1: float, cx: float, cy: float):
        r = np.random.default_rng(seed); self.L = []
        for i in range(n):
            a = 2 * math.pi * (i + r.uniform(-0.3, 0.3)) / n; L = r.uniform(r0, r1); p = [(cx, cy)]; d = 0.0
            while d < L: d += r.uniform(4, 8); b = a + r.uniform(-0.2, 0.2) * min(1, d / 12); p.append((cx + math.cos(b) * d, cy + math.sin(b) * d * FLAT))
            self.L.append((p, L))
            if L > (r0 + r1) / 2: k = len(p) // 2; b = a + r.choice([-0.8, 0.8]); q = [p[k]]; [q.append((q[-1][0] + math.cos(b) * 6, q[-1][1] + math.sin(b) * 6 * FLAT + r.uniform(-0.8, 0.8))) for _ in range(3)]; self.L.append((q, L))

    def draw(self, f: Frame, q: float, w: float, col, back: float = 0.0) -> None:
        for p, _ in self.L:
            n = (len(p) - 1) * min(1.0, q)
            for i in range(len(p) - 1):
                if i < back * (len(p) - 1) or i >= n: continue
                u = min(1.0, n - i)
                if u < 0.15: continue
                (ax, ay), (bx, by) = p[i], p[i + 1]; k = 1 - i / len(p); f.line(ax, ay, ax + (bx - ax) * u, ay + (by - ay) * u, max(1.0, w * k), max(1.0, w * k * 0.8), col)


def rag(f: Frame, cx, cy, rx, ry, col, seed=0, tear=0.35) -> None:
    a = np.arctan2((f.y - cy) / ry, (f.x - cx) / rx); n = FINE[((a / math.pi + 1) * 60 + seed * 17).astype(int) % TILE, seed % TILE]; f.put(np.hypot((f.x - cx) / rx, (f.y - cy) / ry) < 1 - tear * n, col)


def slab(f: Frame, x, y, w, h, lean, hot) -> None:
    """A stone of the floor stood on end: (x, y) its foot, h how far it is out of the ground."""
    if h < 1.5: return
    a, b = x - w / 2, x + w / 2; tx = lean * h; f.poly([(a, y), (a + tx, y - h), (b + tx, y - h * 0.82), (b, y + 1)], INK); f.poly([(a + 1, y), (a + tx + 1, y - h + 1), (b + tx - 1, y - h * 0.82 + 1), (b - 1, y)], COAL); f.poly([(a + 1, y - 1), (a + tx + 1, y - h + 1), (a + tx + w * 0.42, y - h * 0.92 + 1), (a + w * 0.36, y - 1)], SLAG)
    f.line(a + tx + 1, y - h + 1, b + tx - 1, y - h * 0.82 + 1, 1, 1, ASH); hot > 0.1 and f.line(a, y, b, y + 1, 1.4, 1.4, heat(hot))


def fade(f: Frame, q: float) -> None:
    """goes to pieces, cell by cell"""
    if q > 0: f.a[FINE[np.floor(f.y * 5).astype(int) % TILE, np.floor(f.x * 7).astype(int) % TILE] < 0.12 + q * 0.9] = 0


