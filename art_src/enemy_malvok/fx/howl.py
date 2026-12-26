"""The howl that opens his frenzy, 60 fps, one cell = 4 rig px: python -I howl.py <out dir>
  howl_ring    one sound ring leaving his mouth to the left: a tall warped hoop seen from the side, white bone front, blood red rim, it swells and tears apart
               (0.5 s; pivot = its middle; the game carries it from the mouth to the hero)
  howl_breath  the blast at the jaws: short hot tongues and spittle of embers thrown forward, shivering (0.7 s; pivot = the mouth)
  howl_gust    dust, grit and embers torn along the floor by the sound, the front running left (0.8 s; pivot = under his feet, on the ground)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402
from ground import D0, D1, D2, DARKRED, EMBER, GOLD, HOT, RED  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0


def howl_ring():
    r = np.random.default_rng(3)
    W, H, cx, cy = 70, 130, 38.0, 65.0
    noise = np.repeat(np.repeat(r.uniform(0, 1, (H // 2 + 1, W // 2 + 1)), 2, 0), 2, 1)[:H, :W]
    fr = []
    for k in range(30):
        f, u = Frame(W, H), (k + 1) / 30
        R = 7 + 52 * (1 - (1 - u) ** 1.7)
        a = np.arctan2(f.y - cy, (f.x - cx) / 0.34)
        warp = 1 + 0.05 * np.sin(5 * a + k * 0.9) + 0.035 * np.sin(11 * a - k * 1.4)
        d = np.hypot((f.x - cx) / 0.34, f.y - cy) / warp - R
        front = np.clip(-np.cos(a) * 0.5 + 0.5, 0, 1)             # the side that runs ahead is thick, the far side thin
        th = (2.0 + 7.5 * front) * (1 - 0.55 * u)
        alive = noise > max(0.0, (u - 0.45) / 0.55) * 1.02
        for col, w, off in ((DARKRED, 1.5, 1.8), (RED, 1.0, 0.9), (EMBER, 0.62, 0.2), (HOT, 0.34, -0.6)):
            if col is HOT and u > 0.72: continue
            f.put((np.abs(d - off) < th * w * 0.8) & alive, col)
        fr.append(f)
    save(OUT, "howl_ring", fr, FPS, (cx, cy))


def howl_breath():
    r = np.random.default_rng(8)
    W, H, cx, cy = 96, 90, 88.0, 45.0
    sp = [(r.uniform(0, 0.5), r.uniform(152, 208), r.uniform(120, 330), r.uniform(0.12, 0.3)) for _ in range(60)]
    fr = []
    for k in range(42):
        f, t = Frame(W, H), k / FPS
        g = min(1.0, t / 0.05) * (1 - max(0.0, t - 0.5) / 0.2)
        for i, ang in enumerate((154, 163, 172, 180, 188, 197, 206)):
            L = g * ((34, 46, 58, 66, 58, 46, 34)[i] * (0.78 + 0.22 * math.sin(k * 1.9 + i * 2.1)))
            q = math.radians(ang + 2.5 * math.sin(k * 1.3 + i))
            s0 = 8 + 5 * ((k * 3 + i * 5) % 7)
            if L <= s0: continue
            for col, w, m in ((RED, 4.6, 1.0), (EMBER, 3.0, 0.88), (HOT, 1.4, 0.68)):
                f.line(cx + s0 * math.cos(q), cy + s0 * math.sin(q), cx + L * m * math.cos(q), cy + L * m * math.sin(q), w * g * 0.5, 0.5, col)
        for t0, a, v, life in sp:
            s = t - t0
            if s < 0 or s > life: continue
            q = math.radians(a)
            f.put((np.abs(f.x - cx - v * s * math.cos(q)) < 1.0) & (np.abs(f.y - cy - v * s * math.sin(q) - 60 * s * s) < 1.0), HOT if s < 0.06 else GOLD if s < 0.15 else EMBER)
        fr.append(f)
    save(OUT, "howl_breath", fr, FPS, (cx, cy))


def howl_gust():
    r = np.random.default_rng(12)
    W, H, cx, gy = 230, 60, 214.0, 54.0
    V = 214 / 0.42
    puffs = [(d := r.uniform(0, 205), d / V + r.uniform(0, 0.07), r.uniform(2.5, 8.0), r.uniform(3, 20), r.uniform(8, 34)) for _ in range(64)]
    streaks = [(r.uniform(0, 0.3), r.uniform(3, 34), r.uniform(9, 30), i % 3) for i in range(26)]
    emb = [(d := r.uniform(0, 200), d / V, r.uniform(40, 150), r.uniform(30, 130), r.uniform(0.2, 0.45)) for _ in range(44)]
    noise = r.uniform(0, 1, (H, W))
    fr = []
    for k in range(48):
        f, t = Frame(W, H), k / FPS
        for col, grow, up in ((D0, 0.0, 0.0), (D1, -1.4, 1.1), (D2, -3.2, 2.0)):
            for d, t0, R, rise, blow in puffs:
                u = (t - t0) / 0.38
                if u <= 0 or u >= 1: continue
                rad = R * (0.4 + 0.6 * min(1.0, u * 4)) + grow
                if rad < 0.6: continue
                x, y = cx - d - blow * u, gy - rad * 0.4 - rise * u - up
                f.put(((f.x - x) ** 2 + ((f.y - y) / 0.6) ** 2 <= rad * rad) & (noise > u * 1.25 - 0.3), col)
        for t0, h, L, c in streaks:
            x = cx - (t - t0) * V * 0.9
            if t < t0 or x < 4: continue
            f.line(x, gy - h, min(cx, x + L), gy - h, 1.6, 0.5, (D2, HOT, EMBER)[c])
        for d, t0, vx, vy, life in emb:
            s = t - t0
            if s < 0 or s > life: continue
            y = vy * s - 210 * s * s
            if y > 0: f.put((np.abs(f.x - cx + d + vx * s) < 1.0) & (np.abs(f.y - gy + y) < 1.0), HOT if s < 0.06 else GOLD if s < 0.5 * life else EMBER)
        f.put(f.y > gy + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "howl_gust", fr, FPS, (cx, gy))


if __name__ == "__main__":
    if "--old" not in sys.argv: sys.exit("replaced by molten.py (Task 20.182); --old draws the old sheets anyway")
    howl_ring(); howl_breath(); howl_gust()
