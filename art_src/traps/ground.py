"""Burning Floor (Infernal Ground): the stone floor splits, lava shows in the cracks, black spikes and three fires burst out. Same pixel and same rules as traps.py.
  <venv python> -I art_src/traps/ground.py assets/sprites/vfx/traps [preview dir]   then   pack.py
ground_warn: 57 frames, stretched to the eruption's lead. ground_back / ground_front: behind and before the hero. All stays right of a hero who dodged."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import traps as T  # noqa: E402
from fxkit import Frame, save  # noqa: E402

T.W, T.CX = 108, 54
W, H, CX, FY, FPS, FIRE, INK, rect, ease = T.W, T.H, T.CX, T.FY, T.FPS, T.FIRE, T.INK, T.rect, T.ease
WARN = 57
ROCK_D, ROCK, ROCK_L = (24, 20, 28), (46, 40, 50), (82, 74, 84)


def walk(seed, x, y, ang, n, step, turn, squash=0.36):
    r = np.random.default_rng(seed); p = [(x, y)]; a = ang
    for _ in range(n): a = ang + r.uniform(-turn, turn); L = step * r.uniform(0.7, 1.3); x += L * math.cos(math.radians(a)); y += L * math.sin(math.radians(a)) * squash; p.append((x, y))
    return p


MAIN_L, MAIN_R = walk(2, 0, 0, 180, 7, 5.0, 55), walk(8, 0, 0, 0, 8, 5.4, 55)
CRACKS = [(MAIN_L, 2.6), (MAIN_R, 2.8), (walk(4, *MAIN_L[2], 140, 4, 4.6, 40), 1.5), (walk(5, *MAIN_L[3], 235, 3, 4.6, 40), 1.4), (walk(6, *MAIN_R[2], 40, 5, 4.8, 40), 1.6), (walk(7, *MAIN_R[4], -50, 4, 4.8, 40), 1.5), (walk(9, 0, 0, 80, 3, 5, 40), 1.6), (walk(12, *MAIN_R[1], -80, 3, 4.6, 40), 1.4)]


def cracks(f, grow, hot, t=0.0):
    """Every crack opened as far as `grow` (cells from the middle); hot 0..1 from black to white lava."""
    d = np.full_like(f.x, 99.0)
    for pts, w in CRACKS:
        n = len(pts) - 1
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
            if abs(x0) > grow: continue
            L = max(1e-6, math.hypot(x1 - x0, y1 - y0)); q = np.clip(((f.x - CX - x0) * (x1 - x0) + (f.y - FY - y0) * (y1 - y0)) / L / L, 0, 1)
            e = np.hypot(f.x - CX - x0 - q * (x1 - x0), (f.y - FY - y0 - q * (y1 - y0)) * 1.25) - w * (1 - 0.6 * (i + q) / n) * min(1.0, (grow - abs(x0)) / 9.0); d = np.minimum(d, e)
    f.put(d < 1.0, INK); f.put((d < 1.0) & (d >= 0.0) & (np.roll(d, 1, 0) < 0.0), ROCK_L)
    if hot <= 0: return
    p = hot * 5.0 - np.abs(f.x - CX) / 26.0 + 1.1 * (T.N1.at(f.x * 0.13, f.y * 0.2 + t * 3.0) - 0.5)
    for n, col in enumerate(FIRE): f.put((d < 0.1 - 0.32 * n * (1 - 0.3 * hot)) & (p > n), col)


def spike(f, x, y, h, lean, w, hot):
    """A black stone spike thrust out of the floor: faceted, lit red from below, lava in its split."""
    if h < 2: return
    k = (y - f.y) / h; ok = (k > 0) & (k < 1); c = x + lean * k * h; half = w * np.clip(1 - k, 0, 1) ** 0.8 * (1 + 0.12 * np.sign(np.sin(k * 9 + x)))
    o = (k > -0.02) & ((y - f.y) < h + 1.4) & (np.abs(f.x - c) < np.maximum(half, 0) + 1.1); f.put(o, INK); m = ok & (np.abs(f.x - c) < half)
    f.put(m, ROCK_D); f.put(m & (f.x < c - 0.1 * half), ROCK); f.put(m & (f.x < c - 0.55 * half), ROCK_L)
    g = k + 0.25 * np.sin(f.x * 1.7); f.put(m & (g < 0.42 * hot), FIRE[0]); f.put(m & (g < 0.24 * hot), FIRE[1]); f.put(m & (np.abs(f.x - c - 0.2 * half * np.sin(k * 11)) < 0.6) & (k < 0.7 * hot), FIRE[2 if hot > 0.5 else 1])


def slabs(f, u):
    """The plates between the cracks heave up before the blast."""
    if u <= 0: return
    for x, w, s in ((-14, 5, 1), (-4, 4, -1), (7, 5, 1), (17, 6, -1), (26, 4, 1)):
        y = FY + (1 if s > 0 else -2) - 3.0 * u; f.put((np.abs(f.x - CX - x) < w) & (f.y > y - 1 - 0.18 * s * (f.x - CX - x)) & (f.y < y + 3.5 - 0.18 * s * (f.x - CX - x)), INK)
        m = (np.abs(f.x - CX - x) < w - 1) & (f.y > y - 0.18 * s * (f.x - CX - x)) & (f.y < y + 2.6 - 0.18 * s * (f.x - CX - x)); f.put(m, T.STONE); f.put(m & (f.y < y + 1 - 0.18 * s * (f.x - CX - x)), T.STONE_L)


R = np.random.default_rng(31)
CHUNKS = [(R.uniform(-13, 24), R.uniform(-22, 60), R.uniform(-250, -120), int(R.integers(2, 6)), R.uniform(0.0, 0.05), R.uniform(0, 6)) for _ in range(16)]
#          x, y (from the floor line), height, lean, half width, frame it starts
BACK_SP = [(-10, -2, 20, -0.22, 4.0, 1), (3, -3, 38, 0.06, 5.2, 0), (14, -3, 27, 0.2, 4.6, 2), (25, -2, 16, 0.42, 3.6, 4)]
FRONT_SP = [(-4, 4, 11, -0.3, 2.8, 2), (9, 5, 15, 0.16, 3.4, 1), (20, 4, 10, 0.4, 2.8, 3)]


def chunk(f, x, y, s, a, hot):
    dx, dy = f.x - x, f.y - y; c, q = math.cos(a), math.sin(a); u, v = dx * c + dy * q, -dx * q + dy * c      # a splinter: a long uneven triangle, one corner cut off
    s *= 1.25; r = np.maximum(np.maximum(-u * 1.5, 0.45 * u + 1.05 * v), np.maximum(0.55 * u - 1.0 * v, u * 0.62)); s *= 0.92
    f.put(r < s / 2 + 1, INK); f.put(r < s / 2, ROCK); f.put((r < s / 2) & (dy < -0.2 * s), ROCK_L); f.put((r < s / 2) & (dy > 0.15 * s), FIRE[1] if hot else ROCK_D)


def up(i, start, n):
    """How far a spike stands: out in 4 frames past its height, then settled, then drawn back."""
    k = i - start
    if k < 0: return 0.0
    if k < 4: return (0.45, 0.95, 1.14, 1.06)[k]
    return 1.0 if i < n - 22 else max(0.0, 1 - ((i - n + 22) / 15) ** 1.6)


def make(out):
    fr = []
    for i in range(WARN + 4):
        f = Frame(W, H); t = i / WARN; hot = min(1.0, max(0.0, (t - 0.12) / 0.8)) ** 1.2; heave = max(0.0, (t - 0.7) / 0.27)
        slabs(f, min(1.0, heave) * (1 if i % 4 < 2 else 0.75)); cracks(f, 6 + 36 * ease(t / 0.55), hot, t)
        lick = 15 * max(0.0, (t - 0.4) / 0.5) ** 1.3 * (1 - max(0.0, min(1.0, (t - 0.88) / 0.09))); T.licks(f, i / FPS, lick, 25, 11.0, 0.0, True); T.embers(f, t * 0.75, 14, 16, 0.5 + 0.3 * t, 60)
        if t >= 0.97: T.flame(f, 0.1, 34, 13, 0, 0.0, x0=3)
        fr.append(f)
    save(out, "ground_warn", fr, FPS, (CX, FY))
    n = 56; back, front = [], []
    for i in range(n):
        t = i / FPS; f = Frame(W, H); gone = max(0.0, (t - 0.55) / 0.36); go = max(0.0, (t - 0.26) / 0.4); hot = max(0.0, 1 - max(0.0, t - 0.25) * 1.7)
        cracks(f, 42 * (1 - gone ** 1.5), hot, t)
        for x0, hh, w, sd, d in ((-9, 58, 8.0, 4.0, 3), (17, 80, 9.5, 9.0, 2), (3, 116, 12.5, 0.0, 0)):
            q = t - d / FPS + 0.02
            if q > 0: T.flame(f, t + 0.1 + sd, hh * (ease(q / 0.08, 2.2) + 0.04 * math.sin(t * 38 + sd)), w * (1.2 if q < 0.08 else 1.0), 55 * go ** 1.5, sd, go * 1.35, x0=x0)
        for x, y, h, ln, w, s in BACK_SP: spike(f, CX + x, FY + y, h * up(i, s, n), ln, w, hot)
        T.embers(f, t, 17, 34, 1.0, 2); back.append(f)
        g = Frame(W, H); T.licks(g, t + 0.4, 26 * ease((t + 0.02) / 0.06) * (1 - ease(max(0.0, t - 0.16) / 0.3)), 24, 13.0, -4.0, True)
        for x, y, h, ln, w, s in FRONT_SP: spike(g, CX + x, FY + y, h * up(i, s, n), ln, w, hot)
        for x, vx, vy, s, born, a in CHUNKS:
            q = t - born; y = FY - 4 + vy * q + 620 * q * q
            if 0 <= q and y < FY + 5: chunk(g, CX + x + vx * q, y, s, a + q * 7, q < 0.25)
        front.append(g)
    save(out, "ground_back", back, FPS, (CX, FY)); save(out, "ground_front", front, FPS, (CX, FY))


if __name__ == "__main__":
    o = Path(sys.argv[1]); make(o)
    if len(sys.argv) > 2:
        import json
        from PIL import Image
        S = {"ground_warn": (4, 14, 26, 38, 48, 60), "ground_back": (0, 2, 6, 14, 24, 40), "ground_front": (0, 2, 6, 14, 24, 40)}; im = Image.new("RGB", (W * 6 * 3, H * 3 * 3), (86, 98, 108))
        for r, (nme, ks) in enumerate(S.items()):
            j = json.loads((o / nme / "sheet.json").read_text())["frames"]; s = Image.open(o / nme / "sheet.png")
            for q, k in enumerate(ks): b = j[k]["frame"]; c = s.crop((b["x"], b["y"], b["x"] + W, b["y"] + H)).resize((W * 3, H * 3), 0); im.paste(c, (q * W * 3, r * H * 3), c)
        im.save(Path(sys.argv[2]) / "ground.png")
