"""The Lantern Warlock's state effects, 60 fps, one cell = one art px: python -I states.py <out dir> <full.png>   (out: assets/sprites/vfx/enemy_lantern_warlock)
  soul_hit    a blow on him: a blue star, sparks of soul fire and black rags thrown back (0.45 s)
  robe_dust   his knees or feet come down: a low roll of dust (0.6 s)
  stun_wisps  three will-o'-the-wisps with red eyes circling the hood (1.6 s loop)
  lamp_flare  the lantern's fire leaping out of its cage (0.8 s loop; pivot = rig point "lamp")
  lamp_crash  the lantern breaks on the stones: glass flies and the fire runs out of it towards him (1.0 s)
  hell_claim  the freed fire round his knees, black demon hands rising in it: they take hold and drag him under (1.95 s; pivot on the ground)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from soulfire import *  # noqa: E402,F403

OUT = Path(sys.argv[1])
sys.path.insert(0, str(Path(__file__).parent.parent / "rig" / "tools"))
import cut_parts  # noqa: E402


def soul_hit():
    r = np.random.default_rng(4); fr = []; cx, cy = 42.0, 40.0
    sp = [(r.uniform(-65, 45), r.uniform(80, 220), r.uniform(0.2, 0.44), r.uniform(0.8, 1.7), r.uniform(0, 6)) for _ in range(14)]
    rags = [(r.uniform(-50, 40), r.uniform(60, 150), r.uniform(1.6, 3.0), r.uniform(0, 6), r.uniform(-14, 14)) for _ in range(8)]
    for k in range(27):
        f, t = Frame(104, 84), k / FPS
        for a, v, z, a0, w in rags:
            if t > 0.4 and k % 2: continue
            q = math.radians(a); d = 4 + v * t * (1 - 0.7 * t); x, y, b = cx + d * math.cos(q), cy + d * math.sin(q) + 90 * t * t, a0 + w * t; dx, dy = z * math.cos(b), z * 0.7 * math.sin(b)
            f.line(x - dx, y - dy, x + dx, y + dy, 3.0, 2.2, INK); f.line(x - dx, y - dy, x + dx, y + dy, 1.2, 0.9, FLESH_L)
        for a, v, life, z, w in sp:
            if t > life: continue
            d, q, left = 4 + v * t * (1 - 0.8 * t), math.radians(a), 1 - t / life; x, y = cx + d * math.cos(q) + 1.5 * math.sin(w + t * 30), cy + d * math.sin(q) - 26 * t * t
            f.put((np.abs(f.x - x) < z * left + 0.6) & (np.abs(f.y - y) < z * left + 0.6), FIRE[1]); f.put((np.abs(f.x - x) < z * left) & (np.abs(f.y - y) < z * left * 0.7), FIRE[3])
        if k < 9:
            g = [0.6, 1.0, 1.0, 0.85, 0.7, 0.5, 0.36, 0.24, 0.14][k]
            for i, ang in enumerate((-20, 38, 97, 155, 214, 285)):
                L, q = 17 * g * (1.0 if i % 2 else 0.7), math.radians(ang)
                f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), 3.0 * g, 0.3, FIRE[2]); f.line(cx, cy, cx + L * 0.7 * math.cos(q), cy + L * 0.7 * math.sin(q), 1.6 * g, 0.3, FIRE[4])
            f.disc(cx, cy, 4.0 * g, FIRE[4])
        fr.append(f)
    save(OUT, "soul_hit", fr, FPS, (cx, cy))


def robe_dust():
    r = np.random.default_rng(6); puffs = [(sg, r.uniform(3, 30), r.uniform(1.8, 4.4), r.uniform(0, 0.12), r.uniform(2, 8)) for sg in (-1, 1) for _ in range(10)]; hole = r.uniform(0, 1, (30, 96)); fr = []
    for k in range(36):
        f, t = Frame(96, 30), k / FPS
        for col, grow, up in ((ASH_D, 0.0, 0.0), (ASH, -1.0, 0.8), (ASH_L, -2.2, 1.5)):
            for sg, d, R, t0, rise in puffs:
                u = (t - t0) / 0.46
                if not 0 < u < 1: continue
                q = R * (0.4 + 0.6 * min(1.0, u * 4)) + grow
                if q > 0.5: x, y = 48 + sg * (8 + d * ease(u)), 26 - q * 0.5 - rise * u - up; f.put(((f.x - x) ** 2 + ((f.y - y) / 0.7) ** 2 <= q * q) & (hole > u * 1.3 - 0.35), col)
        f.put(f.y > 27, (0, 0, 0), 0); fr.append(f)
    save(OUT, "robe_dust", fr, FPS, (48, 26))


def stun_wisps():
    fr, N = [], 96
    for k in range(N):
        f = Frame(52, 34); cx, cy = 26.0, 22.0; st = []
        for i in range(3): q = 2 * math.pi * (k / N + i / 3); st.append((math.sin(q), cx + 17 * math.cos(q), cy + 4.5 * math.sin(q), i))
        for dep, x, y, i in sorted(st):
            z = 1.0 + 0.16 * dep; tail = 1.0 if dep > 0 else -1.0; wob = math.sin(2 * math.pi * 4 * (k // 4 * 4) / N + i * 2.1)
            for grow, col in ((1.0, INK), (0.0, FIRE[1]), (-0.9, FIRE[2]), (-1.8, FIRE[3])):
                for j in range(7):
                    u = j / 6; q = (3.1 * (1 - u) ** 0.8 + 0.2) * z + grow
                    if q > 0.3: f.disc(x + tail * 3 * u * u + wob * 0.9 * u, y - 8.5 * z * u, q, col)
            if dep > -0.35: ex, ey = math.floor(x), math.floor(y); f.put(((f.x == ex - 0.5) | (f.x == ex + 1.5)) & (f.y == ey + 0.5), RED_D); f.put(((f.x == ex - 0.5) | (f.x == ex + 1.5)) & (f.y == ey - 0.5), RED)
        fr.append(f)
    save(OUT, "stun_wisps", fr, FPS, (cx, cy), True)


def lamp_flare():
    no, fr, N = Noise(9, 8, 8), [], 48; bars = cut_parts.cut(Path(sys.argv[2]))[2]["lantern"][9:55, :32, 3] > 0        # the cage stays in front of its fire
    for k in range(N):
        f = Frame(34, 46); cage = np.zeros((46, 34), bool); cage[:, 2:34] = bars; step = k // 3 * 3 / N; dx, up = f.x - 17, 38 - f.y; s = np.clip(up / 32, 0, 1.3)
        n = no.at(f.x / 5.0, f.y / 6.0 + step * 8); sway = 2.4 * np.sin(up / 6 - step * 2 * math.pi) * s
        h = 1.22 - s * 1.05 - (np.abs(dx + sway) / (8.4 * (1.12 - 0.75 * np.clip(s, 0, 1)))) ** 2 * 0.95 + (n - 0.5) * (0.6 + 0.7 * s)
        heat(f, np.where((up > 0) & ~cage, h, -1)); fr.append(f)
    save(OUT, "lamp_flare", fr, FPS, (17.8, 34), True)


def lamp_crash():
    r = np.random.default_rng(8); no = Noise(12, 12, 30); fr = []; cx, gy = 22.0, 48.0
    gl = [(r.uniform(-1, 0.9), r.uniform(20, 75), r.uniform(40, 110), r.uniform(0, 6)) for _ in range(14)]
    for k in range(60):
        f, t = Frame(92, 54), k / FPS; run = 34 * ease((t - 0.06) / 0.5, 1.6); fade = max(0.0, (t - 0.55) / 0.45)
        mid = cx + 4 + run * 0.62; half = 8 + run * 0.55; dx, up = f.x - mid, gy - f.y; pop = max(0.0, 1 - t / 0.3)
        tall = (7 + 13 * (1 - fade)) * (0.7 + 0.6 * no.at(f.x / 6.0 + 3, np.full(f.x.shape, t * 6.0))) + 24 * pop * np.exp(-((f.x - cx) / 8) ** 2)
        s = np.clip(up / np.maximum(tall, 1), 0, 2); h = 1.15 - s - (np.abs(dx) / half) ** 4 * 0.7 + (no.at(f.x / 5.0, f.y / 6.0 + t * 13) - 0.5) * (0.6 + 0.7 * s) - fade * 0.95
        heat(f, np.where(up > -1, h, -1))
        for sx, vx, vy, a in gl:
            y = vy * t - 260 * t * t
            if y > -1 and t > 0.01: x = cx + sx * (3 + vx * t); yy = gy - max(0, y); f.put((np.abs(f.x - x) < 1.4) & (np.abs(f.y - yy) < 1.4), INK); f.put((np.abs(f.x - x) < 0.8) & (np.abs(f.y - yy) < 0.8), FIRE[4] if (k + int(a * 3)) % 6 < 2 else FIRE[2])
        f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "lamp_crash", fr, FPS, (cx, gy))


def hell_claim():
    no, r = Noise(33, 12, 40), np.random.default_rng(3); fr = []; cx, gy, D = 50.0, 60.0, 1.95
    hands = [(-24, 0.16, 27, 12, 0.92, 1), (22, 0.24, 31, -11, 1.0, -1), (-9, 0.36, 20, 5, 0.8, 1), (33, 0.32, 22, -15, 0.85, -1)]           # x, starts at, height, bend, size, side
    sp = [(r.uniform(-30, 32), r.uniform(0.1, 1.5), r.uniform(20, 50), r.uniform(0, 6)) for _ in range(30)]
    for k in range(int(D * FPS)):
        f, t = Frame(100, 66), k / FPS; size = ease(t / 0.4) * (1 - max(0.0, (t - 1.35) / 0.6) ** 1.6)
        def flames(gain, wide, seed):
            dx, up = f.x - cx - 2, gy - f.y; tall = 3 + gain * size * (0.6 + 0.8 * no.at(f.x / 7.0 + seed, np.full(f.x.shape, t * 5.0 + seed))); s = np.clip(up / np.maximum(tall, 1), 0, 2)
            h = 1.2 - s - (np.abs(dx) / wide) ** 4 * 0.8 + (no.at(f.x / 5.0 + seed, f.y / 6.0 + t * 13) - 0.5) * (0.65 + 0.6 * s) - 0.7 * (1 - size); heat(f, np.where((up > -1) & (size > 0.03), h, -1))
        flames(17, 38, 0)
        for x, t0, H, bend, z, side in hands:
            u = ease((t - t0) / 0.3); pull = max(0.0, min(1.0, (t - 0.98) / 0.62)); grip = max(0.0, min(1.0, (t - 0.42 - t0 * 0.3) / 0.12)); h = H * u * (1 - pull ** 1.7) + (1.2 * math.sin(t * 34 + x) if 0.5 < t < 1.0 else 0)
            claw(f, cx + x * (1 - 0.12 * pull), gy, h, bend * u, grip, z, side, 1.0 if t < 1.0 else 0.4)
        flames(6, 40, 5)
        for x, t0, v, w in sp:
            u = t - t0
            if 0 < u < 0.45: X, Y = cx + x + 2 * math.sin(w + u * 9), gy - 5 - v * u * 1.6; f.put((np.abs(f.x - X) < 0.8) & (np.abs(f.y - Y) < 0.8), FIRE[4] if u < 0.12 else FIRE[3] if u < 0.28 else FIRE[1])
        f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "hell_claim", fr, FPS, (cx, gy))


soul_hit(); robe_dust(); stun_wisps(); lamp_flare(); lamp_crash(); hell_claim()
