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


if __name__ == "__main__":
    o = Path(sys.argv[1]); tear(o, Where(Path(sys.argv[3])))
    for fn in (quick, sun_nock): fn(o)
