"""Skill 3, Shoot Down the Sun. On the rig (one cell = his art px): quick_nock (the fast arrows), sun_tear (fire stretched from the ring to his fist), sun_nock (the black sun at the arrow's tip). In the fight (4.96 pt): sky_stuck (an arrow
that missed, in the flagstones), sun_fly / sun_past, sun_bite, sun_hit. Usage: python -I sun.py <vfx dir> <source dir> <rig dir>"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig/tools")]
import fxkit  # noqa: E402
from archer_attacks import SUN_DRAW, SUN_LOOSE, TEAR  # noqa: E402
from fires import DEEP, F, FIRE, GOLD, RED, WHITE  # noqa: E402
from shot import COAL, smooth, tongue  # noqa: E402
from states import ASH, dot, streak  # noqa: E402

G = 4.0


class Where:
    """Where a point of the rig is in a clip, in rig px."""
    def __init__(self, rd: Path): self.r = json.loads((rd / "rig.json").read_text()); self.P = {p["name"]: p for p in self.r["parts"]}

    def pose(self, clip: str, t: float) -> dict:
        out = {}
        for tr in self.r["anims"][clip]["tracks"]:
            ks = []
            for k in tr["keys"]: v = list(k[1:-1] if isinstance(k[-1], str) else k[1:]); ks.append([k[0], *(v + [0, 0, 0, 1, 1][len(v):])])
            j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); p, q = ks[max(0, j - 1)], ks[j]; u = min(1.0, max(0.0, (t - p[0]) / max(1e-6, q[0] - p[0]))); out[tr["part"]] = tuple(p[i] + (q[i] - p[i]) * u for i in range(1, 6))
        return out

    def mat(self, pose: dict, n: str) -> np.ndarray:
        p = self.P[n]; q = self.P[p["parent"]]["pivot"] if p["parent"] else (0, 0); dx, dy, r, sx, sy = pose.get(n, (0, 0, 0, 1, 1)); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); m = np.array([[c * sx, -s * sy, p["pivot"][0] - q[0] + dx], [s * sx, c * sy, p["pivot"][1] - q[1] + dy], [0, 0, 1]]); return self.mat(pose, p["parent"]) @ m if p["parent"] else m

    def at(self, clip: str, t: float, point: str) -> tuple: n, (x, y) = self.r["fx_points"][point]; v = self.mat(self.pose(clip, t), n) @ (x, y, 1); return float(v[0]), float(v[1])


def corona(f: F, x: float, y: float, R: float, i: int, g: np.ndarray, reach: float = 1.0, lean: float = 0.0) -> None:
    """A dead sun: black, a thin white-gold rim, and a torn crown of fire that streams off it (lean: how much it is blown to the right)."""
    dx, dy = f.x - x, f.y - y; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); n = np.roll(g, (3 * i, -4 * i), (0, 1)); far = R + (1.2 + reach * (R * 0.75) * (0.35 + 0.65 * np.clip(np.cos(a), 0, 1) * lean + 0.5 * (1 - lean)) * np.clip(n * 1.7 - 0.25, 0, 1.2) * (0.75 + 0.25 * np.sin(5 * a + i * 0.8)))
    d = (r - R) / np.maximum(0.3, far - R)
    for k, col in ((1.0, DEEP), (0.72, RED), (0.42, FIRE), (0.2, GOLD)): f.put((d < k) & (r > R - 1), col)
    f.put(r < R + 0.5, GOLD); f.put((r < R + 0.5) & (np.sin(a * 2 + i * 0.7) > 0.55), WHITE); f.put(r < R - 0.6, COAL)


def quick(out: Path) -> None:
    W, H, px, py = 108, 46, 56, 23; rng = np.random.default_rng(9); fr = []
    for i in range(6):
        f = F(W, H); q = (i + 1) / 6; tip = px - 40 + 14 * q; y0 = py - 0.5; tongue(f, tip + 1, y0, -0.1, 12 * (1 - 0.4 * q), 3.0, 0.0, rng.random((H, W)) * 0.6 + 0.2)
        r = np.hypot(f.x - tip, f.y - y0); f.put(r < 3.4 * (1 - 0.5 * q), GOLD); f.put(r < 2.2 * (1 - 0.5 * q), WHITE)
        for j in range(4): streak(f, tip + rng.uniform(-3, 26), y0 + rng.uniform(-5, 5), 3, -1, 2.0, 4 - 3 * q)
        fr.append(f)
    fxkit.save(out, "quick_nock", fr, 30, (px, py))


def tear(out: Path, w: Where) -> None:
    """What the fist drags out of the ring: a rope of fire with a black core, torn into strands, and coals that fall from it; it snaps from the chest and runs into the fist."""
    W, H, px, py = 96, 76, 34, 44; rng = np.random.default_rng(12); g = smooth(6, W, H, 4); fr = []; n = 21; fps = 60; drops = [(rng.uniform(0, 1), rng.uniform(0.0, 0.16), rng.uniform(-30, 30), rng.uniform(0.2, 0.4)) for _ in range(16)]; path = []
    for i in range(n):
        t = TEAR[0] + (i + 0.5) / fps; rx, ry = w.at("atk_ssky_2", t, "ring_d"); hx, hy = w.at("atk_ssky_2", t, "nock"); vx, vy = (hx - rx) / G, (hy - ry) / G; f = F(W, H); path.append((round(vx), round(vy))); off = max(0.0, (t - 0.30) / 0.14); off = min(1.0, off * off); L = math.hypot(vx, vy)
        if off < 1 and L > 2:
            ux, uy = vx / L, vy / L; s = (f.x - px) * ux + (f.y - py) * uy; c = -(f.x - px) * uy + (f.y - py) * ux; u = s / L; sag = 4.0 * u * (1 - u) * 1.6 * math.sin(i * 0.6); c = c - sag; nz = np.roll(g, 3 * i, 1)
            for amp, wd, ph in ((3.0, 2.0, 0.0), (2.4, 1.6, 2.4), (0.6, 3.0, 1.0)):
                k0 = c - amp * np.sin(u * 8 - i * 0.7 + ph) * np.sin(np.pi * np.clip(u, 0, 1)); half = wd * (0.55 + 0.9 * nz) * (1.25 - 0.5 * u); m = (u > off) & (u < 1.0)
                for k, col in ((1.0, DEEP), (0.8, RED), (0.58, FIRE), (0.3, GOLD)): f.put(m & (np.abs(k0) < half * k), col)
            f.put((u > off + 0.05) & (u < 0.95) & (np.abs(c) < 0.8), COAL)
        q = max(0.0, 1 - i / 12)
        if q > 0:   # the ring gives way
            for a in (-2.4, -1.3, -0.5, 0.6, 1.9): tongue(f, px, py, a, 14 * min(1, (i + 1) / 4), 2.4 * q, 1 - q, g, 1.0, i, 1 - q)
        hr = np.hypot(f.x - px - vx, f.y - py - vy); f.put(hr < 3.6 + 0.6 * (i // 2 % 2), FIRE); f.put(hr < 2.8, GOLD); f.put(hr < 1.7, COAL)
        for a, late, v, life in drops:
            s = i / fps - late
            if 0 < s < life: j = min(len(path) - 1, int(late * fps)); streak(f, px + path[j][0] * a + v * s, py + path[j][1] * a + 150 * s * s, v, 300 * s, 3 * (1 - s / life), 4.5 - 4 * s / life)
        fr.append(f)
    print("tear path", path); fxkit.save(out, "sun_tear", fr, fps, (px, py))


def sun_nock(out: Path) -> None:
    """The fire in his fist runs up the shaft and closes round nothing: the black sun grows at the tip while he draws, and drinks embers from all round."""
    rng = np.random.default_rng(15); W, H, px, py = 124, 72, 70, 36; n = int((SUN_LOOSE - 0.51) * 30) + 1; g = smooth(7, W, H, 4); fr = []; em = [(math.radians(rng.uniform(0, 360)), rng.uniform(16, 30), rng.uniform(0.0, 0.22)) for _ in range(26)]
    for i in range(n):
        t = i / 30; u = max(0.0, min(1.0, (0.51 + t - SUN_DRAW[0]) / (SUN_DRAW[1] - SUN_DRAW[0]))); p = u * u * (3 - 2 * u); f = F(W, H); tip, y0 = px - 44 + 20 * p, py - 0.5; nx = px + 14.5 + 20 * p; g1 = min(1.0, t / 0.13); head = nx + (tip - nx) * g1
        m = (f.x > head) & (f.x < nx); f.put(m & (np.abs(f.y - y0) < 0.8 + 1.4 * np.roll(g, 6 * i, 1)), FIRE); f.put(m & (np.abs(f.y - y0) < 0.6), COAL if t > 0.2 else GOLD)
        for a, R, late in em:
            q = (t - late) / 0.13
            if 0 < q < 1: rr = R * (1 - q * q) + 3; streak(f, tip + math.cos(a) * rr, y0 + math.sin(a) * rr, -math.cos(a), -math.sin(a), 1 + 4 * q, 1.2 + 3.4 * q)
        if g1 >= 1: corona(f, tip, y0, 1.6 + 5.0 * p + 0.35 * (i % 2), i, g, 1.0, 0.35)
        fr.append(f)
    fxkit.save(out, "sun_nock", fr, 30, (px, py))


def stuck(out: Path) -> None:
    """The arrow that missed: it splits a flagstone, throws grit and fire straight up, quivers, burns down from the fletching and is ash."""
    rng = np.random.default_rng(22); W, H, px, py, n = 76, 64, 38, 58, 27; g = smooth(3, W, H, 4); fr = []; ax, ay = 0.0, -1.0
    gr = [(math.radians(rng.uniform(-160, -20)), rng.uniform(60, 190), rng.uniform(0.2, 0.5), int(rng.integers(1, 3))) for _ in range(20)]; cr = [(-1, 14, 0.2), (1, 12, 0.25), (-1, 7, 0.8), (1, 8, 0.7)]
    for i in range(n):
        t = i / 30; f = F(W, H); fade = max(0.0, (t - 0.5) / 0.4)
        for s, L, sl in cr:   # the split stone
            for j in range(int(L * min(1.0, (i + 1) / 2) * (1 - fade * 0.7))): dot(f, px + s * j, py + 1 + math.floor(j * sl * 0.4 + 0.6 * math.sin(j * 1.7)), (GOLD if j < 3 else FIRE if j < 6 else RED) if t < 0.3 else RED if j < 5 and t < 0.6 else COAL)
        q = t / 0.3
        if q < 1:
            for a, L, wd in ((math.atan2(ay, ax), 40, 5.0), (-2.4, 22, 3.6), (-0.7, 20, 3.4), (-2.95, 15, 2.4), (-0.2, 15, 2.4)): tongue(f, px, py, a, L * min(1, (i + 1) / 3), wd * (1 - 0.4 * q), max(0.0, q * 1.3 - 0.2), np.roll(g, -3 * i, 0), 1.4, i, max(0.0, q - 0.3))
        burn = max(0.0, (t - 0.32) / 0.48); shake = 1.6 * math.sin(i * 2.6) * max(0.0, 1 - t / 0.3)
        for j in range(int(26 * (1 - burn))): x, y = px + ax * j + shake * (j / 26) ** 2, py + ay * j; e = 26 * (1 - burn) - j; dot(f, x, y, WHITE if e < 1.5 else GOLD if e < 3 else FIRE if e < 5 or j < 3 else COAL); dot(f, x + 1, y, FIRE if e < 4 else RED)
        if 0.2 < t and burn < 1: tongue(f, px + ax * 26 * (1 - burn), py + ay * 26 * (1 - burn), -1.5 + 0.2 * math.sin(i), 11 * (1 - 0.4 * burn), 2.4, 0.0, np.roll(g, -3 * i, 0), 1.0, i)
        for a, v, life, z in gr:
            if t < life:
                x, y = px + math.cos(a) * v * t, py + math.sin(a) * v * t + 300 * t * t
                if y < py + 2:
                    for j in range(z): dot(f, x + j, y, ASH[1] if z > 1 else FIRE if t < life * 0.6 else RED)
        fr.append(f)
    fxkit.save(out, "sky_stuck", fr, 30, (px, py))


def fly(out: Path) -> None:
    """The black sun in flight: three times the head of the others, a wide torn wake with a hollow dark heart."""
    W, H, px, py, m_ = 138, 48, 15, 24, 8; g = smooth(8, 128, H, 4); g2 = smooth(18, W, H, 4)
    for name, n in (("sun_fly", 10), ("sun_past", m_)):
        fr = []
        for i in range(n):
            f = F(W, H); far = 118.0 * (min(1.0, 0.05 + i * 0.3) if name == "sun_fly" else 1.0); u = (f.x - px) / far; roll = np.roll(np.pad(g, ((0, 0), (0, W - 128)), "wrap"), 16 * i, 1)
            for amp, ph, wid, end, sg in ((7.0, 0.0, 4.0, 0.98, 1), (7.6, 2.3, 3.4, 0.86, -1), (3.0, 4.1, 5.2, 0.7, 1), (4.0, 1.0, 2.2, 0.6, -1)):
                c = py + sg * amp * np.sin((f.x - px) / 118 * 7.5 - i * 2 * math.pi / m_ + ph) * np.clip((f.x - px) / 70, 0, 1); half = wid * np.power(np.clip(u, 0, 1), 0.2) * np.power(np.clip(1 - u / end, 0, 1), 0.6); d = np.abs(f.y - c) / np.maximum(0.05, half); m = (u > 0) & (u < end) & (roll > u * 0.85 - 0.05)
                for k, col in ((1.0, DEEP), (0.75, RED), (0.5, FIRE), (0.26, GOLD)): f.put(m & (d < k) & (u < end * (0.5 + 0.5 * k)), col)
            f.put((u > 0) & (f.x < px + 44 * min(1.0, far / 60)) & (np.abs(f.y - py) < 1.6 - 0.02 * (f.x - px)), COAL); corona(f, px, py, 7.6, i % m_, g2, 0.9, 1.0); fr.append(f)
        fxkit.save(out, name, fr, 30, (px, py), name == "sun_past")


def bite(out: Path) -> None:
    """It opens on him as wide as his chest and drinks the light, until the blow is settled."""
    rng = np.random.default_rng(41); W, H, px, py, n = 92, 80, 42, 40, 9; g = smooth(28, W, H, 4); fr = []; em = [(math.radians(rng.uniform(0, 360)), rng.uniform(26, 40), rng.uniform(0, 0.16)) for _ in range(26)]
    for i in range(n):
        t = i / 30; f = F(W, H); L = 46 * max(0.0, 1 - i / 5)
        if L > 2: tongue(f, px + 6, py, 0.0, L, 7 * (1 - i / 8), 0.0, np.roll(g, 6 * i, 1), 1.6, i)
        for a, R, late in em:
            q = (t - late) / 0.14
            if 0 < q < 1: rr = R * (1 - q * q) + 12; streak(f, px + math.cos(a) * rr, py + math.sin(a) * rr, -math.cos(a), -math.sin(a), 2 + 4 * q, 1.4 + 3.2 * q)
        corona(f, px, py, (8, 12, 14.5, 15.6, 16, 15.5, 16.2, 15.6, 16.2)[i], i, g, 0.55, 0.0); fr.append(f)
    fxkit.save(out, "sun_bite", fr, 30, (px, py))


def hit(out: Path) -> None:
    """The black sun caves in and the whole day it swallowed goes out through his back: long torn blades, a spray of coals, sparks falling a long time."""
    rng = np.random.default_rng(44); W, H, px, py, n = 150, 120, 104, 58, 30; g = smooth(25, W, H, 5); fr = []; bl = [(0.0, 92, 15, 0.0), (0.3, 74, 10, -0.1), (-0.32, 80, 11, 0.12), (0.66, 48, 7, -0.12), (-0.7, 52, 7.4, 0.16), (1.15, 28, 4.6, -0.1), (-1.2, 32, 5.0, 0.14)]
    sp = [(math.radians(180 + rng.uniform(-62, 52)), rng.uniform(130, 420), rng.uniform(0.3, 0.9)) for _ in range(46)]; co = [(math.radians(180 + rng.uniform(-80, 30)), rng.uniform(70, 230), rng.uniform(0.5, 0.95), int(rng.integers(1, 5))) for _ in range(18)]
    for i in range(n):
        t = i / 30; f = F(W, H); q = t / 0.46
        if q < 1:
            grow = 1 - (1 - min(1.0, (i + 1) / 4)) ** 2
            for a, L, w, b in bl: tongue(f, px - 2, py, math.pi + a, L * grow * (1 + 0.15 * q), w * (1 - 0.45 * q), max(0.0, q * 1.35 - 0.3), np.roll(g, -5 * i, 1), 2.4, i * 0.9 + a, max(0.0, q - 0.25), b)
            if q < 0.5: [tongue(f, px, py, a, 22 * grow, 4.4, q, g, 0, 0, q) for a in (0.5, -0.6)]
            tongue(f, px - 4, py, math.pi, 60 * grow, 3.6 * (1 - q), min(0.9, q * 1.5), g * 0.4, 1.0, i); m = (np.abs(f.y - py) < 2.4 * (1 - q)) & (f.x < px) & (f.x > px - 58 * grow) & (f.x < px - 58 * q); f.put(m, COAL)
        if i < 6: corona(f, px, py, (14, 11.5, 8.5, 5.5, 3, 1.4)[i], i, np.roll(g, i, 0), 0.4, 0.0)
        for a, v, life in sp:
            if t < life: k = t / life; streak(f, px + math.cos(a) * v * t * (1 - 0.35 * k), py + math.sin(a) * v * t + 150 * t * t, math.cos(a) * v, math.sin(a) * v + 300 * t, 7 * (1 - k), 4.7 - 4.4 * k)
        for a, v, life, z in co:
            if t < life and i > 1:
                k = t / life; x, y = px + math.cos(a) * v * t * (1 - 0.3 * k), py + math.sin(a) * v * t + 210 * t * t
                for j in range(z): dot(f, x + (j if (i // 2 + z) % 2 else 0), y + (0 if (i // 2 + z) % 2 else j), (GOLD if k < 0.2 else FIRE if k < 0.4 else RED) if j == 0 and k < 0.6 else ASH[1 if k < 0.7 else 0])
        fr.append(f)
    fxkit.save(out, "sun_hit", fr, 30, (px, py))


if __name__ == "__main__":
    o = Path(sys.argv[1]); tear(o, Where(Path(sys.argv[3])))
    for fn in (quick, sun_nock, stuck, fly, bite, hit): fn(o)
