"""Skill 1, Emberstring Shot. On the rig (one cell = his art px): nock (a thread of fire on the string becomes the arrow), loose (the string lets go), foot_plant. In the fight (4.96 pt): arrow_fly, arrow_hit, arrow_break (parried).
The arrow's head is a small eclipse, black with a burning rim, like the ring in his chest. Usage: python -I shot.py <vfx dir> <source dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig/tools")]
import fxkit  # noqa: E402
from archer_attacks import NOCK_AT, SHOT_LOOSE, draw_pull  # noqa: E402
from fires import DEEP, F, FIRE, GOLD, RED, WHITE  # noqa: E402
from states import ASH, DUST, dot, puffs, streak  # noqa: E402

COAL = (22, 12, 14); TONES = ((1.0, DEEP), (0.8, RED), (0.56, FIRE), (0.32, GOLD), (0.14, WHITE))


def smooth(seed: int, w: int, h: int, s: int) -> np.ndarray:
    """Tiling noise in blobs of `s` cells, 0..1."""
    r = np.random.default_rng(seed).random((h // s + 1, w // s + 1)); r[-1], r[:, -1] = r[0], r[:, 0]; y, x = np.mgrid[0:h, 0:w] / s; i, j = y.astype(int), x.astype(int); u, v = y - i, x - j; a = lambda di, dj: r[np.minimum(i + di, r.shape[0] - 1), np.minimum(j + dj, r.shape[1] - 1)]
    return (a(0, 0) * (1 - u) + a(1, 0) * u) * (1 - v) + (a(0, 1) * (1 - u) + a(1, 1) * u) * v


def tongue(f: F, x: float, y: float, ang: float, L: float, wid: float, start: float, grit: np.ndarray, wave: float = 0.0, ph: float = 0.0, cool: float = 0.0, bend: float = 0.0) -> None:
    """A torn blade of fire from (x, y) along ang: `start` 0..1 is how much of its root has gone out, cool 0..1 takes the hot tones away."""
    c, s = math.cos(ang), math.sin(ang); u = ((f.x - x) * c + (f.y - y) * s) / max(1.0, L); w = -(f.x - x) * s + (f.y - y) * c - bend * L * u * u - wave * np.sin(u * 7 - ph) * np.clip(u, 0, 1); lim = 1 - 0.34 * grit; half = wid * np.power(np.clip(u, 0, 1), 0.35) * np.sqrt(np.clip(1 - u / lim, 0, 1)) * (0.55 + 0.8 * grit); d = np.abs(w) / np.maximum(0.05, half); m = (u > start * (0.75 + 0.5 * grit)) & (u < lim)
    for k, col in TONES: f.put(m & (d < k * (1 - cool * (0.0 if k > 0.7 else 0.9))), col)


def nock(out: Path) -> None:
    """From the pinch of fire at the string a thread runs to the bow hand and past it, thickens, and the head catches; embers of the bow are drawn along it to the tip."""
    rng = np.random.default_rng(3); W, H, px, py = 108, 46, 56, 23; n = int((SHOT_LOOSE - NOCK_AT) * 30); fr = []; em = [(rng.uniform(-46, 30), rng.uniform(-19, 19), rng.uniform(0.05, 0.36)) for _ in range(20)]
    for i in range(n):
        t = i / 30; T = NOCK_AT + t; p = draw_pull(T); f = F(W, H); nx, tip = px + 14.5 + 20 * p, px - 44 + 20 * p; g = min(1.0, t / 0.2); g = g * g * (3 - 2 * g); head = nx + (tip - nx) * g; y0 = py - 0.5
        if T < 0.63: m = (f.x > head) & (f.x < nx + 1); f.put(m & (np.abs(f.y - y0) < 0.6 + 0.9 * (np.sin(f.x * 0.9 + i * 2) > 0.5)), RED); f.put(m & (np.abs(f.y - y0) < 0.6), GOLD if i % 2 else FIRE)
        for dx, dy, r in ((0, 0, 2.6),): b = np.hypot(f.x - head, f.y - y0); f.put(b < r * (0.6 + 0.4 * g), FIRE); f.put(b < r * 0.6, WHITE)
        for ex, ey, late in em:   # drawn in to the head
            q = (t - late) / 0.16
            if 0 < q < 1: x, y = px + ex + (tip - px - ex) * q * q, y0 + ey * (1 - q * q); streak(f, x, y, tip - px - ex, -ey, 1 + 3 * q, 1.4 + 3.2 * q)
        if T > 0.63:   # the head burns: a flame that is pulled back over the shaft, stronger as he holds
            k = min(1.0, (T - 0.63) / 0.22)
            for j in range(3): L = (6 + 9 * k) * (0.7 + 0.5 * rng.random()); tongue(f, tip + 1, y0, (j - 1) * 0.42 - 0.12, L, 2.2 + 1.2 * k, 0.0, rng.random((H, W)) * 0.6 + 0.2)
            f.put(np.hypot(f.x - tip, f.y - y0) < 1.2 + 1.3 * k, GOLD); f.put(np.hypot(f.x - tip, f.y - y0) < 0.8 + 0.7 * k, WHITE)
        fr.append(f)
    fxkit.save(out, "nock", fr, 30, (px, py))


def loose(out: Path) -> None:
    """The string snaps home: its fire is thrown forward off both limbs, a short torn jet follows the arrow, sparks spray from the thread."""
    rng = np.random.default_rng(6); W, H, px, py, n = 120, 110, 72, 55, 15; fr = []; g = smooth(4, W, H, 4); sp = [(rng.uniform(-38, 38), math.radians(180 + rng.uniform(-34, 34)), rng.uniform(80, 250), rng.uniform(0.12, 0.36)) for _ in range(26)]
    for i in range(n):
        t = i / 30; f = F(W, H); q = t / 0.3
        if q < 1:
            L = 50 * (1 - (1 - min(1, (i + 1) / 3)) ** 2); tongue(f, px + 2, py - 0.5, math.pi, L, 5.5 * (1 - 0.6 * q), q * 1.1, np.roll(g, -5 * i, 1), 1.5, i, q)
            for s in (-1, 1): tongue(f, px + 14 - 6 * min(1, i / 2), py + s * 34, math.pi + s * (0.55 - 0.25 * q), 22 * min(1, (i + 1) / 3), 2.6 * (1 - 0.5 * q), q * 1.2, np.roll(g, -4 * i, 1), 1.0, i, q)
        for y, a, v, life in sp:
            if t < life: k = t / life; streak(f, px + 12 + math.cos(a) * v * t, py + y * (1 - 0.3 * k) + math.sin(a) * v * t + 90 * t * t, math.cos(a) * v, math.sin(a) * v, 6 * (1 - k), 4.6 - 4.2 * k)
        fr.append(f)
    fxkit.save(out, "loose", fr, 30, (px, py))


def plant(out: Path) -> None:
    rng = np.random.default_rng(27); W, H, px, py, n = 64, 22, 30, 18, 15; grit = rng.random((H, W)); it = [(rng.uniform(-5, 5), s * rng.uniform(5, 22), rng.uniform(1, 8), rng.uniform(1.0, 2.4), rng.uniform(0.25, 0.48)) for s in (-1, 1) for _ in range(6)]; fr = []
    for i in range(n): f = F(W, H); puffs(f, i / 30, it, grit, px, py); fr.append(f)
    fxkit.save(out, "foot_plant", fr, 30, (px, py))


def fly(out: Path) -> None:
    """Flying left. Black head in a burning rim, the shaft a dark line in fire; behind it three threads of flame that drift apart, thin out and break. arrow_fly: the wake is still growing out of the bow; arrow_past: the whole of it, a loop."""
    W, H, px, py, m_ = 104, 30, 9, 15, 8; g = smooth(8, 96, H, 4)
    for name, n in (("arrow_fly", 10), ("arrow_past", m_)):
        fr = []
        for i in range(n):
            f = F(W, H); far = 88.0 * (min(1.0, 0.02 + i * 0.27) if name == "arrow_fly" else 1.0); u = (f.x - px) / far; roll = np.roll(np.pad(g, ((0, 0), (0, W - 96)), "wrap"), 12 * i, 1)
            for amp, ph, wid, end, sg in ((3.6, 0.0, 2.6, 0.95, 1), (4.2, 2.3, 2.1, 0.8, -1), (1.4, 4.1, 3.2, 0.66, 1)):
                c = py + sg * amp * np.sin((f.x - px) / 88 * 7.5 - i * 2 * math.pi / m_ + ph) * np.clip((f.x - px) / 58, 0, 1); half = wid * np.power(np.clip(u, 0, 1), 0.25) * np.power(np.clip(1 - u / end, 0, 1), 0.6); d = np.abs(f.y - c) / np.maximum(0.05, half); m = (u > 0) & (u < end) & (roll > u * 0.85 - 0.05)
                for k, col in ((1.0, DEEP), (0.75, RED), (0.5, FIRE), (0.26, GOLD)): f.put(m & (d < k) & (u < end * (0.5 + 0.5 * k)), col)
            f.put((f.x > px) & (f.x < px + 26) & (np.abs(f.y - py) < 1.1), GOLD); f.put((f.x > px + 4) & (f.x < px + 24) & (np.floor(f.y) == py), COAL)
            r = np.hypot((f.x - px - 3) * 0.72, f.y - py); nose = (f.x < px + 3) & (np.abs(f.y - py) < (f.x - px + 7) * 0.42); f.put((r < 4.3) | nose, FIRE); f.put(r < 3.6, GOLD); f.put(nose & (np.abs(f.y - py) < (f.x - px + 6) * 0.25), WHITE); f.put(r < 2.2, COAL)
            fr.append(f)
        fxkit.save(out, name, fr, 30, (px, py), name == "arrow_past")


def bite(out: Path) -> None:
    """The head goes in: the little eclipse opens on him and drinks the light and the last of its own wake, until the blow is settled (arrow_hit, arrow_break or nothing)."""
    rng = np.random.default_rng(40); W, H, px, py, n = 64, 44, 26, 22, 9; g = smooth(8, W, H, 4); fr = []; em = [(math.radians(rng.uniform(0, 360)), rng.uniform(12, 20), rng.uniform(0, 0.12)) for _ in range(12)]
    for i in range(n):
        t = i / 30; f = F(W, H); L = 34 * max(0.0, 1 - i / 5)
        if L > 2: tongue(f, px + 3, py, -0.09, L, 3.2 * (1 - i / 8), 0.0, np.roll(g, 6 * i, 1), 1.2, i)
        for a, R, late in em:
            q = (t - late) / 0.14
            if 0 < q < 1: rr = R * (1 - q * q) + 5; streak(f, px + math.cos(a) * rr, py + math.sin(a) * rr, -math.cos(a), -math.sin(a), 1 + 3 * q, 1.5 + 3 * q)
        R = (5, 7, 8.5, 9, 9.4, 9, 9.5, 9, 9.5)[i]; a = np.arctan2(f.y - py, f.x - px); r = np.hypot((f.x - px) * 1.12, f.y - py) + 0.45 * np.sin(3 * a + i * 0.9) + 0.4 * np.sin(8 * a - i * 1.7); f.put(r < R, RED); f.put(r < R - 0.8, FIRE); f.put(r < R - 1.6, GOLD); f.put(r < R - 2.7, COAL); fr.append(f)
    fxkit.save(out, "arrow_bite", fr, 30, (px, py))


def hit(out: Path) -> None:
    """It goes through him: the eclipse on his chest (arrow_bite) gives way and the fire bursts out of his back in torn blades, sparks and coals after it."""
    rng = np.random.default_rng(14); W, H, px, py, n = 128, 92, 82, 44, 24; g = smooth(5, W, H, 5); fr = []; sp = [(math.radians(180 + rng.uniform(-40, 34)), rng.uniform(120, 330), rng.uniform(0.25, 0.7)) for _ in range(26)]; co = [(math.radians(180 + rng.uniform(-70, 30)), rng.uniform(60, 170), rng.uniform(0.45, 0.78), int(rng.integers(1, 4))) for _ in range(11)]; bl = [(0.0, 70, 9.5, 0.0), (0.34, 46, 6.5, -0.10), (-0.36, 52, 7.0, 0.12), (0.72, 27, 4.2, -0.1), (-0.78, 30, 4.4, 0.16)]
    for i in range(n):
        t = i / 30; f = F(W, H); q = t / 0.38
        if 0 <= q < 1:
            grow = 1 - (1 - min(1.0, (i + 1) / 4)) ** 2
            for a, L, w, b in bl: tongue(f, px - 2, py, math.pi + a, L * grow * (1 + 0.15 * q), w * (1 - 0.45 * q), max(0.0, q * 1.35 - 0.3), np.roll(g, -4 * i, 1), 2.0, i * 0.9 + a, max(0.0, q - 0.25), b)
            if q < 0.45: tongue(f, px, py, 0.5, 15 * grow, 3.0, q, g, 0, 0, q); tongue(f, px, py, -0.6, 18 * grow, 3.0, q, g, 0, 0, q)
        if i < 5: r = np.hypot((f.x - px) * 1.15, f.y - py); R = (10, 8.5, 6.5, 4, 2)[i]; f.put(r < R, FIRE); f.put(r < R - 1.1, GOLD if i < 3 else FIRE); f.put(r < R - 2.4, COAL)
        for a, v, life in sp:
            if t < life: k = t / life; streak(f, px + math.cos(a) * v * t * (1 - 0.35 * k), py + math.sin(a) * v * t + 150 * t * t, math.cos(a) * v, math.sin(a) * v + 300 * t, 6 * (1 - k), 4.7 - 4.4 * k)
        for a, v, life, z in co:
            if t < life and i > 1:
                k = t / life; x, y = px + math.cos(a) * v * t * (1 - 0.3 * k), py + math.sin(a) * v * t + 210 * t * t
                for j in range(z): dot(f, x + (j if (i // 2 + z) % 2 else 0), y + (0 if (i // 2 + z) % 2 else j), (GOLD if k < 0.2 else FIRE if k < 0.4 else RED) if j == 0 and k < 0.6 else ASH[1 if k < 0.7 else 0])
        fr.append(f)
    fxkit.save(out, "arrow_hit", fr, 30, (px, py))


def broken(out: Path) -> None:
    """Parried: the head bursts on the blade, its fire is split along the edge, up over him and down past his knee; the shaft flies back in three burning splinters."""
    rng = np.random.default_rng(31); W, H, px, py, n = 104, 104, 40, 56, 22; g = smooth(9, W, H, 4); fr = []; sp = [(math.radians(rng.uniform(-128, 40)), rng.uniform(110, 300), rng.uniform(0.2, 0.55)) for _ in range(28)]; pc = [(math.radians(a), v, w, L) for a, v, w, L in ((-62, 190, 22, 9), (-30, 150, -17, 7), (-96, 140, 26, 5))]
    for i in range(n):
        t = i / 30; f = F(W, H); q = t / 0.3
        if q < 1:
            e = 1 - (1 - min(1.0, (i + 1) / 4)) ** 2
            for a, L, w, b in ((-1.9, 48, 6.0, 0.22), (-1.25, 40, 5.0, -0.15), (1.95, 30, 4.4, -0.2), (0.95, 22, 3.4, 0.1)): tongue(f, px, py, a, L * e, w * (1 - 0.4 * q), max(0.0, q * 1.3 - 0.2), np.roll(g, 3 * i, 0), 1.4, i, max(0.0, q - 0.3), b)
        for a, v, life in sp:
            if t < life: k = t / life; streak(f, px + math.cos(a) * v * t * (1 - 0.3 * k), py + math.sin(a) * v * t + 170 * t * t, math.cos(a) * v, math.sin(a) * v + 340 * t, 6 * (1 - k), 4.7 - 4.3 * k)
        for a, v, w, L in pc:
            if t < 0.62:
                x, y, r = px + math.cos(a) * v * t, py + math.sin(a) * v * t + 330 * t * t, a + w * t
                for j in range(L): c = j - L / 2; dot(f, x + math.cos(r) * c, y + math.sin(r) * c, (GOLD if t < 0.14 else FIRE if t < 0.3 else RED) if j < 2 or (t < 0.1 and j < 4) else COAL if t < 0.45 or j % 2 else ASH[1])
        fr.append(f)
    fxkit.save(out, "arrow_break", fr, 30, (px, py))


if __name__ == "__main__":
    o = Path(sys.argv[1])
    for fn in (nock, loose, plant, fly, bite, hit, broken): fn(o)
