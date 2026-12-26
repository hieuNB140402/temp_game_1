"""Falling Pyre. Usage: python -I leap.py <vfx dir> <rig dir> [names]
leap_up / leap_fall: he himself (his own rig's picture, 3.1 pt a cell), leaving the field and coming down on it   kick: the stone he leaves
doom: his shadow grows round the hero's feet, the floor glows through it   crash_back / crash_front: the blow   seams: the cracks fill with fire
pyres_back / pyres_front: they burst   scorch: on the hero"""
import copy
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
from kit import ASH, COAL, FINE, FIRE, GOLD, INK, LIGHT, RED, SLAG, TILE, WIDE, WINE, Fire, Frame, heat, save, sparks  # noqa: E402

FLAT = 0.30                                                                # how flat the floor is seen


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


def himself(rig: Path) -> tuple:
    a = sys.argv; sys.argv = ["pose", str(rig)]; sp = importlib.util.spec_from_file_location("pose", HERE / "pose.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sys.argv = a; A = m.R["anims"]; A["_d"] = copy.deepcopy(A["atk_leap_1"])
    for k in A["_d"]["tracks"]: k["keys"] = [[*q[:4], 1.0, 1.0, q[-1]] for q in k["keys"]]
    return m.draw("atk_leap_1", 0.683), m.draw("_d", 1.78)                   # 250 x 250, his place at (125, 215)


def stamp(f: Frame, pic, dx: int, dy: int) -> None:
    H, W = f.a.shape[:2]; h, w = pic.shape[:2]; y0, y1, x0, x1 = max(0, dy), min(H, dy + h), max(0, dx), min(W, dx + w)
    if y0 < y1 and x0 < x1: s = pic[y0 - dy:y1 - dy, x0 - dx:x1 - dx]; m = s[..., 3] > 0; f.a[y0:y1, x0:x1][m] = s[m]


W1, H1, PX1, PY1, FAR = 200, 560, 100, 552, 420


def flights(o: Path, rig: Path, names) -> None:
    up, down = himself(rig); r = np.random.default_rng(4)
    for name, pic, n in (("leap_up", up, 30), ("leap_fall", down, 24)):
        if name not in names: continue
        F = Fire(5); L = []; rise = name == "leap_up"; T = 0.30
        y = (lambda t: -FAR * (0.75 * (t / T) + 0.25 * (t / T) ** 2)) if rise else (lambda t: -FAR * (1 - (t / T) ** 1.5))
        for i in range(90):
            b = i / 90 * T; cy = PY1 + y(b) - (44 if rise else 120); F.add(b, r.uniform(0.09, 0.2), PX1 + r.uniform(-26, 24), cy, r.uniform(-14, 14), 160 if rise else -60, r.uniform(4, 8.5), 2.0, 0, 3)
        sp = [(b, r.uniform(0.12, 0.3), PX1 + r.uniform(-34, 34), PY1 + y(b) - r.uniform(20, 110), r.uniform(-30, 30), 120 if rise else -140) for b in np.linspace(0, T, 40)]
        T = 0.30
        for k in range(n):
            t = k / 60 + (0.0167 if rise else 0.0); f = Frame(W1, H1); F.paint(f, t, tear=0.8, climb=-60 if rise else 90, smoke=False); sparks(f, t, sp, 0)
            if rise or t < T - 0.001: stamp(f, pic, PX1 - 125, int(round(PY1 - 215 + y(min(t, 1.6 * T)))))
            L.append(f)
        save(o, name, L, (PX1, PY1))


def kick(o: Path) -> None:
    """Where he pushed off: two clawed holes, stones and dust thrown out along the floor."""
    r = np.random.default_rng(8); W, H, px, py, n = 150, 74, 75, 56, 40; F = Fire(8); C = [Cracks(3, 7, 9, 22, px - 13, py), Cracks(5, 7, 9, 22, px + 13, py + 1)]; L = []
    for i in range(44): s = r.choice([-1, 1]); a = r.uniform(0.02, 0.42); v = r.uniform(60, 190); F.add(r.uniform(0, 0.05), r.uniform(0.28, 0.55), px + s * 12, py - 2, s * math.cos(a) * v, -math.sin(a) * v, 3.5, r.uniform(5, 9), 14, 5)
    rk = [(math.radians(r.uniform(-165, -15)), r.uniform(60, 170), r.uniform(1.2, 2.8), r.uniform(-12, 12)) for _ in range(16)]
    for k in range(n):
        t = k / 60; f = Frame(W, H); g = max(0.0, 1 - t / 0.55); [c.draw(f, t / 0.05, 2.6, INK) or (g > 0.2 and c.draw(f, t / 0.05, 1.3, heat(g * 0.8))) for c in C]; t < 0.5 and dust(f, F, t)
        for a, v, s, w in rk: e = (1 - math.exp(-2.4 * t)) / 2.4; y = py + math.sin(a) * v * e + 190 * t * t; y < py + 6 and f.rock(px + math.cos(a) * v * e, y, w * t, s, 0.7 - t * 2)
        fade(f, max(0, (t - 0.42) / 0.24)); L.append(f)
    save(o, "kick", L, (px, py))


def fade(f: Frame, q: float) -> None:
    """goes to pieces, cell by cell"""
    if q > 0: f.a[FINE[np.floor(f.y * 5).astype(int) % TILE, np.floor(f.x * 7).astype(int) % TILE] < 0.12 + q * 0.9] = 0


def doom(o: Path) -> None:
    """1.0 s before the blow: the shadow under the hero, from a spot to a pit; the floor starts to glow through and embers fall out of the sky, faster and faster."""
    r = np.random.default_rng(2); W, H, px, py, n = 136, 250, 68, 226, 63; C = Cracks(9, 11, 22, 46, px, py); L = []; em = [(1.0 - (1 - u) ** 1.0 * 1.0, px + r.uniform(-36, 36), py + r.uniform(-7, 7), r.uniform(0.14, 0.24)) for u in r.uniform(0.12, 1.0, 34) ** 0.7]
    for k in range(n):
        t = k / 60; q = min(1.0, t / 1.0); f = Frame(W, H); e = 0.22 + 0.78 * q ** 1.7; b = 0.5 + 0.5 * math.sin(2 * math.pi * (2.0 * q + 4.0 * q * q))
        rag(f, px, py, 50 * e + 2, 15 * e + 1, WINE if q < 0.55 else RED, k // 6, 0.22); rag(f, px, py, 50 * e, 15 * e, INK, k // 6, 0.22)
        if q > 0.35: u = (q - 0.35) / 0.65; C.draw(f, u * 0.95, 2.4, WINE if b < 0.4 else RED); b > 0.35 and C.draw(f, u * 0.8, 1.2, FIRE if u < 0.75 else GOLD)
        for land, x, y, d in em:
            a = (t - land + d) / d
            if 0 <= a < 1: z = (1 - a) * 200; f.line(x, y - z - 9, x, y - z, 0.9, 1.3, FIRE); f.dot(x, y - z, GOLD, 2, 2)
            elif 1 <= a < 1.6: [f.dot(x + s * (a - 1) * 9, y - 5 * math.sin((a - 1) * 5), RED) for s in (-1, 1)]
        L.append(f)
    save(o, "doom", L, (px, py))


W2, H2, PX2, PY2 = 230, 150, 115, 118


def crash(o: Path, names) -> None:
    r = np.random.default_rng(21); C = Cracks(9, 15, 34, 84, PX2, PY2); n = 66; L = []
    st = []
    for i in range(17):
        a = 2 * math.pi * (i + r.uniform(-0.3, 0.3)) / 17; R = r.uniform(33, 50); st.append((PX2 + math.cos(a) * R, PY2 + math.sin(a) * R * FLAT, r.uniform(8, 15), r.uniform(10, 25) * (1.0 - 0.25 * math.sin(a)), math.cos(a) * 0.55, abs(math.cos(a)) * 0.02 + r.uniform(0, 0.03), math.sin(a)))
    D = Fire(22); E = Fire(23)
    for i in range(80): s = r.choice([-1, 1]); a = r.uniform(0.0, 0.55); v = r.uniform(90, 330); D.add(r.uniform(0, 0.06), r.uniform(0.35, 0.8), PX2 + s * r.uniform(8, 34), PY2 + r.uniform(-6, 5), s * math.cos(a) * v, -math.sin(a) * v, 4.5, r.uniform(7, 14), 16, 5)
    for i in range(46): a = math.radians(r.uniform(-168, -12)); v = r.uniform(110, 330); E.add(r.uniform(0, 0.04), r.uniform(0.14, 0.32), PX2 + math.cos(a) * 14, PY2 - 2, math.cos(a) * v, math.sin(a) * v, 6.5, 2.5, 0, 7)
    if "crash_back" in names:
        for k in range(n):
            t = k / 60; f = Frame(W2, H2); q = min(1.0, t / 0.06); g = max(0.0, 1.0 - t / 0.9); C.draw(f, q, 4.4, INK); C.draw(f, q, 2.0, heat(0.35 + 0.65 * g)) if g > 0.05 else None
            rag(f, PX2, PY2, 44 * q + 2, 13 * q + 1, SLAG, 3, 0.25); rag(f, PX2, PY2 + 1, 42 * q, 12 * q, INK, 3, 0.25); rag(f, PX2, PY2 + 2, 30 * q, 7 * q, heat(g * 0.6), k // 5, 0.5) if g > 0.3 else None
            dust(f, D, t); [slab(f, x, y, w, h * out(t - b) * (1 - max(0, t - 0.75) * 1.2), l, g) for x, y, w, h, l, b, s in sorted(st, key=lambda q: q[1]) if s < 0.1]; fade(f, max(0, (t - 0.8) / 0.3)); L.append(f)
        save(o, "crash_back", L, (PX2, PY2))
    if "crash_front" in names:
        rk = [(math.radians(r.uniform(-160, -20)), r.uniform(120, 330), r.uniform(1.6, 4.4), r.uniform(-14, 14), PX2 + r.uniform(-26, 26)) for _ in range(30)]; sp = [(0.0, r.uniform(0.25, 0.6), PX2, PY2 - 3, math.cos(a) * v, math.sin(a) * v) for a, v in ((math.radians(r.uniform(-172, -8)), r.uniform(120, 420)) for _ in range(50))]; L = []
        for k in range(n):
            t = k / 60; f = Frame(W2, H2); E.paint(f, t, tear=0.8, smoke=False)
            for x, y, w, h, l, b, s in st: s >= 0.1 and slab(f, x, y, w, h * 0.62 * out(t - b) * (1 - max(0, t - 0.75) * 1.2), l, 0.8 - t)
            for a, v, s, w, x in rk:
                e = (1 - math.exp(-2.0 * t)) / 2.0; y = PY2 + math.sin(a) * v * e + 250 * t * t
                if y < PY2 + 10: f.rock(x + math.cos(a) * v * e, y, w * t, s, 1 - t * 2.2)
            sparks(f, t, sp, 190); fade(f, max(0, (t - 0.8) / 0.3)); L.append(f)
        save(o, "crash_front", L, (PX2, PY2))


def out(t: float) -> float: q = max(0.0, min(1.0, t / 0.09)); return 1 - (1 - q) ** 3 + 0.12 * math.sin(math.pi * q)


def seams(o: Path) -> None:
    """0.6 s: from under his fists the fire runs back out through every crack, beats twice and swells."""
    C = Cracks(9, 15, 34, 84, PX2, PY2); L = []; r = np.random.default_rng(6); F = Fire(6)
    for i in range(60): p, _ = C.L[i % len(C.L)]; j = r.integers(1, len(p)); b = 0.12 + 0.42 * r.uniform(0.3, 1); F.add(b, r.uniform(0.12, 0.22), *p[j], 0, -r.uniform(20, 60) * (0.6 + b), 2.6, 1.4, 20, 3)
    for k in range(38):
        t = k / 60; f = Frame(W2, H2); q = t / 0.30; b = 0.5 - 0.5 * math.cos(2 * math.pi * t / 0.2); C.draw(f, q, 4.6 + t * 3, INK); C.draw(f, q, 2.6 + 3.2 * t + b, RED); C.draw(f, q, 1.4 + 2.4 * t, FIRE); t > 0.16 and C.draw(f, (t - 0.16) / 0.3, 1.0 + 1.6 * t, GOLD); t > 0.42 and C.draw(f, (t - 0.42) / 0.12, 1.4, LIGHT); F.paint(f, t, tear=0.7, smoke=False); L.append(f)
    save(o, "seams", L, (PX2, PY2))


W3, H3, PX3, PY3 = 220, 250, 110, 224


def pyres(o: Path, names) -> None:
    """Seven pyres stand up out of the cracks, one after the other from the middle outward; in the tallest the dead lift their arms."""
    from states import body
    place = [(0, -5, 1.0, 0.0), (-30, -2, 0.72, 0.035), (33, -3, 0.78, 0.05), (-14, 8, 0.8, 0.02), (17, 9, 0.7, 0.045), (-60, 2, 0.5, 0.09), (62, 3, 0.5, 0.10)]
    for name, back in (("pyres_back", True), ("pyres_front", False)):
        if name not in names: continue
        r = np.random.default_rng(31 + back); F = Fire(31 + back); C = Cracks(9, 15, 34, 84, PX3, PY3); sp = []; rk = []; mine = [q for q in place if (q[1] < 5) == back]
        for dx, dy, s, b in mine:
            for i in range(int(64 * s)): u = r.uniform(0, 1); t0 = b + 0.40 * u ** 1.3; F.add(t0, r.uniform(0.26, 0.46) * (0.7 + 0.3 * s), PX3 + dx + r.uniform(-5, 5) * s, PY3 + dy, r.uniform(-16, 16), -r.uniform(220, 620) * s * (1 - u * 0.5), 6.8 * s + 1.5, r.uniform(2, 4.5), 60, 2.6)
            sp += [(b + r.uniform(0, 0.3), r.uniform(0.4, 0.8), PX3 + dx, PY3 + dy - 8, r.uniform(-60, 60), r.uniform(-260, -90)) for _ in range(int(16 * s))]; rk += [(b, PX3 + dx, PY3 + dy, r.uniform(-80, 80), -r.uniform(120, 260) * s, r.uniform(1.4, 3.2), r.uniform(-12, 12)) for _ in range(int(5 * s))]
        men = [(0.12, 0, 0.9, 0.0), (0.2, -31, 0.7, 2.0), (0.22, 33, 0.75, 4.0)] if back else []; L = []
        for k in range(60):
            t = k / 60; f = Frame(W3, H3)
            if back: g = max(0.0, 1 - t / 0.75); C.draw(f, 1, 4.4, INK); g > 0.05 and C.draw(f, 1, 2.6 * g + 0.8, heat(0.25 + 0.75 * g))
            for b, x, y, vx, vy, s, w in rk: a = t - b; yy = y + vy * a + 260 * a * a; 0 <= a and yy < y + 3 and f.rock(x + vx * a, yy, w * a, s, 1 - a)
            F.paint(f, t, tear=0.9, climb=150, smoke=t > 0.3, gain=1.05)
            for b, dx, s, ph in men: a = t - b; 0 < a < 0.5 and body(f, PX3 + dx, PY3 - 62 * s - 110 * a * s, 1.7 * s, t, ph, 1 - a / 0.5)
            sparks(f, t, sp, -20); fade(f, max(0, (t - 0.72) / 0.28)); L.append(f)
        save(o, name, L, (PX3, PY3))


def scorch(o: Path) -> None:
    """On the hero when the fire takes him: it wraps him from the feet up and tears off over the shoulder."""
    r = np.random.default_rng(14); W, H, px, py = 84, 100, 44, 62; F = Fire(14); L = []; sp = [(r.uniform(0, 0.2), r.uniform(0.3, 0.5), px, py, r.uniform(-90, 60), r.uniform(-130, 10)) for _ in range(24)]
    for i in range(52): b = r.uniform(0, 0.24); F.add(b, r.uniform(0.16, 0.34), px + r.uniform(-11, 11), py + 24 - 40 * r.uniform(0, 1) * min(1, b * 6 + 0.3), r.uniform(-50, 6), -r.uniform(50, 150), 5.0, 2.0, 50, 3)
    for k in range(38): t = k / 60; f = Frame(W, H); F.paint(f, t, tear=1.05, climb=110, smoke=False); sparks(f, t, sp, 30); L.append(f)
    save(o, "scorch", L, (px, py))


ALL = ("leap_up", "leap_fall", "kick", "doom", "crash_back", "crash_front", "seams", "pyres_back", "pyres_front", "scorch")
if __name__ == "__main__":
    O, names = Path(sys.argv[1]), sys.argv[3:] or ALL
    if {"leap_up", "leap_fall"} & set(names): flights(O, Path(sys.argv[2]), names)
    crash(O, names); pyres(O, names)
    for g in (kick, doom, seams, scorch): g.__name__ in names and g(O)
