"""The Half-Given's effects in his states, on the rig (EnemyRigLoops): a cell is one of his own pixels. Usage: python -I states.py <vfx dir> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from kit import ASH, FINE, FIRE, GOLD, INK, LIGHT, RED, SLAG, TILE, WIDE, WINE, Frame, Gore, glow, save, skin  # noqa: E402

FLOOR = 45                                                                   # from the cut down to the stone as he crouches (cells)


def drip(o: Path) -> None:
    """The cut does not close (2.4 s loop): a drop swells at its foot, stretches, falls, and lies flat on the stone before it sinks in. Twice, never at the same beat."""
    n = 144; W, H, px, py = 40, 70, 20, 10; fl = py + FLOOR; L = []
    for k in range(n):
        t = k / 60; f = Frame(W, H); m = np.zeros(f.x.shape, bool)
        for b, x, r in ((0.0, -1.0, 1.35), (1.35, 1.5, 1.1)):
            a = (t - b) % 2.4; hang, g = 0.55, 520.0
            if a < hang: q = a / hang; m |= np.hypot((f.x - px - x) / (r * (0.45 + 0.4 * q)), (f.y - py - 2 - 3.2 * q * q) / (r * (0.6 + 1.3 * q))) < 1; m |= (np.abs(f.x - px - x) < 0.6) & (f.y > py) & (f.y < py + 2 + 3 * q * q); continue
            a -= hang; y = py + 5.2 + g * a * a / 2; fall = math.sqrt(2 * (fl - py - 5.2) / g)
            if a < fall: m |= np.hypot((f.x - px - x) / (r * 0.75), (f.y - y) / (r * (1.3 + 1.5 * a / fall))) < 1; continue
            a -= fall; q = min(1.0, a / 0.08); z = max(0.0, 1 - a / 0.9); m |= np.hypot((f.x - px - x) / max(0.1, r * (1 + 2.6 * q) * (0.35 + 0.65 * z)), (f.y - fl) / (0.8 * z + 0.01)) < 1
            if a < 0.14:
                for s in (-1, 1): m |= np.hypot(f.x - px - x - s * (2 + 34 * a), f.y - fl + 34 * a - 330 * a * a) < 0.8
        p = np.pad(m, 1); ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m; f.put(ring, INK); f.put(m, RED); f.put(m & ~p[:-2, 1:-1] & ~p[1:-1, :-2], glow(0.5)); L.append(f)
    save(o, "drip", L, (px, py), True)


def spray(o: Path, name: str = "spray", floor: int = FLOOR) -> None:
    """A blow opens the cut (0.75 s): black blood thrown towards the one who struck, a few heavy drops and the thread between them; it lies down on the stone."""
    n = 45; W, H, px, py = 96, 92, 62, 32; g = Gore(py + floor, 460.0); rng = np.random.default_rng(11); L = []
    for a, v, r, b in ((192, 168, 2.3, 0.0), (196, 150, 3.4, 0.0), (199, 131, 3.0, 0.005), (205, 119, 2.0, 0.0), (203, 96, 3.6, 0.01), (214, 84, 2.4, 0.01), (228, 118, 1.6, 0.0), (236, 66, 2.8, 0.015), (252, 92, 1.4, 0.0), (186, 74, 1.9, 0.02), (270, 52, 1.8, 0.02), (176, 116, 1.3, 0.0)): g.add(b, 0.74 - b, px, py, v * math.cos(math.radians(a)), v * math.sin(math.radians(a)), r)
    for k in range(9): a = math.radians(rng.uniform(172, 262)); v = rng.uniform(40, 175); g.add(0.01, rng.uniform(0.4, 0.7), px, py, v * math.cos(a), v * math.sin(a), rng.uniform(0.7, 1.2))
    for k in range(n):
        t = k / 60; f = Frame(W, H); g.draw(f, t, 0.75 if t < 0.2 else 0.5)
        if t < 0.1:
            r = 7 * (1 - t / 0.1)
            for a, q in ((200, 1.6), (238, 1.0), (165, 0.8), (290, 0.6)): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); f.line(px, py, px + c * r * 2 * q, py + s * r * 2 * q, 3.4, 0.6, FIRE if t > 0.05 else LIGHT)
        L.append(f)
    save(o, name, L, (px, py))


def spray_low(o: Path) -> None: spray(o, "spray_low", 24)                    # the same when he is down on his hands


def slam(o: Path) -> None:
    """He comes down on both hands (0.7 s): chips of the floor go up where the fist and the claw land, dust runs out low, and the blood he brought with him splashes."""
    n = 42; W, H, px, py = 130, 46, 78, 40; g = Gore(py, 520.0); rng = np.random.default_rng(5); chips, L = [], []
    for cx in (-36, -4):
        for k in range(6): a = math.radians(rng.uniform(205, 335)); v = rng.uniform(60, 135); chips.append((px + cx, v * math.cos(a), v * math.sin(a), rng.uniform(1.1, 2.4), rng.uniform(0, 6), rng.uniform(-14, 14)))
        for k in range(4): a = math.radians(rng.uniform(200, 340)); v = rng.uniform(50, 100); g.add(0.0, 0.65, px + cx + rng.uniform(-3, 3), py - 1, v * math.cos(a), v * math.sin(a), rng.uniform(1.0, 1.9))
    for k in range(n):
        t = k / 60; f = Frame(W, H); q = t / 0.45
        if q < 1:
            for cx in (-36, -4):
                for s in (-1, 1): d = 26 * (1 - (1 - q) ** 2.4); m = np.hypot((f.x - px - cx - s * d) / (8 * (1 - 0.5 * q)), (f.y - py) / (5.0 * (1 - q) + 0.1)) < 0.6 + 0.7 * WIDE[np.floor(f.y + 40 * t).astype(int) % TILE, np.floor(f.x).astype(int) % TILE]; f.put(m & (f.y <= py), SLAG); f.put(m & (f.y <= py - 1) & (f.y > py - 2.4), ASH) if q < 0.5 else None
        for x, vx, vy, r, a, w in chips:
            y = py + vy * t + 260 * t * t
            if y < py + 1: f.rock(x + vx * t, min(y, py - 0.5), a + w * t, r, 0)
        g.draw(f, t, 0.5); L.append(f)
    save(o, "slam", L, (px, py))


def slit(f: Frame, cx, cy, h, w, t, light: float = 1.0, lean: float = 0.0) -> np.ndarray:
    """A cut standing open: torn lips, white at the very edge, red round it, and nothing at all inside but a little red far down. h, w half sizes in cells. -> the mask of its inside."""
    u = (f.y - cy) / max(0.5, h); jag = (WIDE[np.floor(f.y * 1.0).astype(int) % TILE, 9] - 0.5) * 1.1 + (FINE[np.floor(f.y * 1.7).astype(int) % TILE, np.where(f.x < cx, 21, 77)] - 0.5) * 1.05 + (FINE[np.floor(f.y).astype(int) % TILE, np.floor(t * 14).astype(int) % TILE] - 0.5) * 0.35
    half = w * np.clip(1 - np.abs(u) ** 1.6, 0, 1) ** 0.8 * (1 + 0.35 * jag); d = np.abs(f.x - cx - lean * (f.y - cy) - 1.2 * jag); on = np.abs(u) < 1
    f.put(on & (d < half + 2.4), WINE); f.put(on & (d < half + 1.5), FIRE if light > 0.5 else RED); hot = on & (d < half + 0.6); f.put(hot, FIRE if light > 0.4 else RED); f.put(hot & (WIDE[np.floor(f.y * 1.3 + 40 * t).astype(int) % TILE, 50] > (0.42 if light > 0.7 else 0.62)), LIGHT if light > 0.7 else GOLD); ins = on & (d < half - 0.5); f.put(ins, INK)
    X = np.floor(f.x).astype(int); k = WIDE[np.floor(f.y * 0.55 + 26 * t).astype(int) % TILE, (X * 2) % TILE]; f.put(ins & (d < half * 0.62) & (k > 0.6), (40, 10, 22)); f.put(ins & (d < half * 0.4) & (k > 0.72), WINE); return ins


def gape(o: Path) -> None:
    """The cut torn open on his chest (1.2 s loop): the lips work, and threads of him are drawn into it."""
    n = 72; W, H, px, py = 40, 40, 20, 20; L = []
    for k in range(n):
        t = k / 60; f = Frame(W, H); s = 0.5 - 0.5 * math.cos(math.tau * t / 1.2)
        for i in range(5):
            q = (t / 1.2 + i / 5) % 1; a = 0.7 + i * 1.26; r = 15 * (1 - q); x, y = px + math.cos(a + 0.8 * q) * r, py + math.sin(a + 0.8 * q) * r; r2 = max(0.0, r - 4.5); f.line(x, y, px + math.cos(a + 0.95 * q) * r2, py + math.sin(a + 0.95 * q) * r2, 0.8, 1.6, RED if q < 0.55 else FIRE)
        slit(f, px, py, 11.5 + 1.0 * s, 0.9 + 0.8 * s, round(t * 15) / 15 % 1.2, 0.6, -0.35); L.append(f)
    save(o, "gape", L, (px, py), True)


def taken(o: Path) -> None:
    """The half that was owed (1.18 s, from 0.62 of his death): the cut runs up to his throat and down to the floor, opens as a door as tall as he is, and shuts on him. The threads that reach out of it go round sword and arms
    and haul them in; it closes to a line, the line goes out from both ends, and his blood drops where he stood."""
    n = 71; W, H, px, py = 150, 158, 78, 88; fl = py + 62; g = Gore(fl, 520.0); rng = np.random.default_rng(3); L = []; cl = lambda q: min(1.0, max(0.0, q)); ez = lambda q: q * q * (3 - 2 * q)
    for k in range(12): g.add(0.58 + 0.006 * k, 0.58, px + rng.uniform(-3, 3), py - 26 + 6.0 * k, rng.uniform(-40, 40), rng.uniform(20, 90), rng.uniform(1.3, 2.9))
    for k in range(n):
        t = k / 60; f = Frame(W, H); up = ez(cl(t / 0.26)); op = ez(cl((t - 0.26) / 0.18)); sh = cl((t - 0.54) / 0.12) ** 2; out = cl((t - 0.68) / 0.12); h = (9 + 59 * up) * (1 - out); w = (1.2 + 2.0 * up + 23 * op) * (1 - sh) + 0.2; cy = py - 3 * up
        if 0.2 < t < 0.62:                                                  # hands of thread: out fast, a grip, and home
            q = (t - 0.2) / 0.42; reach = ez(cl(q / 0.36)) * (1 - ez(cl((q - 0.45) / 0.55)))
            for x1, y1, b in ((-62, 8, 10), (-56, 17, -8), (-30, -10, 9), (34, 4, 10), (30, 26, -9), (20, -34, -7), (-18, 40, 8)):
                ex, ey = x1 * reach, y1 * reach; P = [(px + ex * u - b * 0.5 * math.sin(math.pi * u) * (y1 / 40), cy + ey * u + b * math.sin(math.pi * u) * reach) for u in np.linspace(0, 1, 10)]
                for wd, col in ((3.2, RED), (1.7, INK)):
                    for i in range(9): f.line(*P[i], *P[i + 1], wd * (1 - i / 11), wd * (1 - (i + 1) / 11), col)
        if t < 0.80: slit(f, px, cy, h, w, t, 1.0 if t < 0.72 else 0.6)
        if 0.64 < t < 0.71: f.line(px - 26 * (1 - (t - 0.64) / 0.07), cy, px + 26 * (1 - (t - 0.64) / 0.07), cy, 1.6, 1.6, LIGHT)
        g.draw(f, t, 0.55); L.append(f)
    save(o, "taken", L, (px, py))


if __name__ == "__main__":
    o = Path(sys.argv[1]); names = [q for q in sys.argv[2:] if q in globals()] or ["drip", "spray", "spray_low", "slam", "gape", "taken"]
    for q in names: globals()[q](o)
