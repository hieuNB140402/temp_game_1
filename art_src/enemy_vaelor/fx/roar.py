"""Dragon Roar's effects, with depth (1 px = 1 art px, 3.31 px in battle):
  roar_ring_<m|l>_<back|front>   a tube of sound flying left, 8 stages of 6 frames (born, 4 in flight, 3 breaking up; VaelorRoarFx.gd places them). Its near
                                 limb passes before the hero, its far limb behind him; echoes run after it like a tunnel
  roar_wake                      what it does to the floor on its way: a furrow of dust and stones torn along under it (0.75 s)
  roar_quake_<back|front>        the stamp: a ring of dust rolls out from his feet, the stones crack (0.6 s)
  ash_ember_burst                black ash and embers thrown left out of the mouth (0.57 s)
Usage: python -I roar.py <assets/sprites/vfx/enemy_vaelor>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import Frame, save  # noqa: E402
from rift import BLOOD, DARK, FLOOR, FPS, GOLD, INK, LILAC, ORANGE, RED, WHITE, WINE, dither, dust_ring, ease, make_dust, scars  # noqa: E402

OUT = Path(sys.argv[1])
SOOT, PLUM, MAUVE = (24, 19, 24), (104, 32, 104), (168, 66, 158)


def hoop(B: Frame, F: Frame, d, noise, k: int, x0: float, cy: float, sx: float, sy: float, fat: float, ghost: float, seed: float, gone: float, flash: float) -> None:
    """One tube of the ring: fat is its half thickness at the near (left) limb; ghost > 0 is an echo, fading; the right limb goes on B, the left one on F."""
    th = np.arctan2((B.y - cy) / sy, (B.x - x0) / sx)
    near = 0.5 - 0.5 * np.cos(th)                                  # 1 at the left limb, towards us
    warp = 1 + 0.03 * np.sin(th * 5 + k * 0.7 + seed) + 0.018 * np.sin(th * 11 - k * 1.3 + seed)
    e = np.hypot((B.x - x0) / sx, (B.y - cy) / sy) / warp
    v = (e - 1) / np.sqrt((np.cos(th) / sx) ** 2 + (np.sin(th) / sy) ** 2)      # px outwards from the middle of the tube
    w = fat * (0.42 + 0.58 * near) * (1 - 0.5 * gone)
    w = w * (1.0 + 0.5 * np.clip(np.sin(th * 17 + k * 0.5 + seed), 0, 1) * (v > 0))      # torn outwards
    q = v / w
    keep = (0.45 * d + 0.55 * noise > gone * 1.1 - 0.02) & (d > ghost) & (e > 0.2)
    strand = np.sin(th * 9 + q * 2.2 - k * 0.8 + seed) + 0.6 * np.sin(th * 15 - q * 2.8 + k * 1.1)      # strands wound round it
    far, tube = near < 0.5, abs(q) < 1
    for f, side in ((B, B.x >= x0), (F, B.x < x0)):
        m = side & keep
        if ghost <= 0: f.put(m & (abs(v) < w + 1.1), INK)
        f.put(m & tube, WINE if ghost > 0 else BLOOD)
        f.put(m & tube & far, DARK)
        f.put(m & (abs(q + 0.1) < 0.72) & ~far, BLOOD if ghost > 0 else RED)
        f.put(m & (abs(q + 0.1) < 0.72) & far, PLUM)
        if ghost > 0: continue
        f.put(m & tube & (strand > 0.75) & ~far, ORANGE)
        f.put(m & tube & (strand > 0.75) & far, MAUVE)
        f.put(m & tube & (strand < -1.0), WINE)
        f.put(m & (abs(q + 0.22) < 0.34 + 0.2 * flash) & ~far, GOLD)
        f.put(m & (abs(q + 0.24) < 0.16 + 0.24 * flash) & (near > 0.62), WHITE)
        f.put(m & (abs(q + 0.2) < 0.2) & far, LILAC)


def ring(tag: str, k0: float) -> None:
    r = np.random.default_rng(3)
    W, H = int(104 * k0), int(112 * k0)
    cx, cy = W * 0.34, H / 2.0
    lines = [(r.uniform(-0.95, 0.95), r.uniform(6, 20), r.uniform(0, 1), int(r.integers(0, 3))) for _ in range(22)]
    shards = [(r.uniform(0, 6.283), r.uniform(2, 11), r.uniform(0.9, 2.1), r.uniform(0, 6.28)) for _ in range(20)]
    noise = np.kron(r.uniform(0, 1, (H // 3 + 1, W // 3 + 1)), np.ones((3, 3)))[:H, :W]
    backs, fronts = [], []
    for k in range(48):
        B, F = Frame(W, H), Frame(W, H)
        d, st = dither(B), k / 6.0
        g, gone = min(1.0, st / 5.0), max(0.0, (st - 5) / 3.0)
        ry, rx = (22 + 17 * g + 7 * gone) * k0, (8.5 + 7.0 * g + 3 * gone) * k0
        flash = max(0.0, 1 - abs(st - 4.8) / 0.8)
        for n, (dx, z) in reversed(list(enumerate(((11, 0.86), (21, 0.72), (30, 0.58))))):       # the echoes: a tunnel running back to his mouth
            if st >= 0.5 + n * 0.45:
                hoop(B, F, d, noise, k, cx + dx * k0 * min(1.0, st / 2.0), cy, rx * z, ry * z, (2.4 - 0.5 * n) * k0 ** 0.5, 0.34 + 0.16 * n + 0.3 * gone, n * 2.0, gone, 0.0)
        for v, ln, q, c in lines:                                  # the air streaming through it
            a = (st * 0.55 + q) % 1.0
            x0, y0 = cx + (4 + a * 44) * k0, cy + v * ry * (0.95 - 0.34 * a)
            f = B if c else F
            f.put((abs(f.y - y0) < 0.6) & (f.x > x0) & (f.x < x0 + ln * (1 - gone)) & (st > 0.5) & (d > a * 0.8 + gone * 0.5), (MAUVE, RED, ORANGE)[c])
        hoop(B, F, d, noise, k, cx, cy, rx, ry, 4.9 * k0 ** 0.6, 0.0, 0.0, gone, flash)
        for a, off, z, ph in shards:                               # splinters carried on its rim, flung out as it breaks
            aa = a + k * 0.035
            s = 1 + (off + 26 * gone * (1 + abs(off) * 0.08)) / ry
            x0, y0 = cx + math.cos(aa) * rx * s, cy + math.sin(aa) * ry * s
            f, size = (B if x0 >= cx else F), z * (1.25 if x0 < cx else 0.8) * (1 - 0.6 * gone)
            if size < 0.7: continue
            m = abs(f.x - x0) + abs(f.y - y0)
            f.put(m < size + 1.2, INK)
            f.put(m < size, (GOLD if math.sin(k * 0.9 + ph) > 0.3 else ORANGE) if x0 < cx else MAUVE)
        backs.append(B); fronts.append(F)
    save(OUT, "roar_ring_%s_back" % tag, backs, FPS, (cx, cy))
    save(OUT, "roar_ring_%s_front" % tag, fronts, FPS, (cx, cy))


def wake() -> None:
    r = np.random.default_rng(21)
    W, H, cx, cy = 118, 50, 34.0, 38.0
    puffs = [(r.uniform(0, 0.42), r.uniform(-7, 7), r.uniform(3.5, 7.5), r.uniform(6, 20), r.uniform(-16, 26)) for _ in range(40)]
    rocks = [(r.uniform(0, 0.42), r.uniform(-8, 8), r.uniform(60, 150), r.uniform(1.4, 3.4), r.uniform(-60, 30), r.uniform(0, 6)) for _ in range(20)]
    fr = []
    for k in range(45):
        f, t = Frame(W, H), (k + 1) / FPS
        d, out = dither(f), max(0.0, (t - 0.42) / 0.33)
        for q in range(3):                                         # its light on the stones, bent into arcs
            m = np.hypot(f.x - cx - q * 5, (f.y - cy) / 0.32) - (13 + q * 9)
            f.put((abs(m) < 2.4) & (d > 0.35 + 0.2 * q + 0.5 * out), (ORANGE, RED, PLUM)[q])
        for dl, z, sz, rise, vx in sorted(puffs, key=lambda p: p[1]):
            q = (t - dl) / 0.34
            if not 0 < q < 1: continue
            s = sz * (0.6 + 0.8 * q) * (1 + z * 0.03)
            x, y = cx + 58 * q + vx * 0.2, cy + z * 0.5 - rise * q * 0.7 - s * 0.4
            m = (((f.x - x) / 1.25) ** 2 + (f.y - y) ** 2 < s * s) & (d > q * 1.2 - 0.2)
            f.put(m, (62, 56, 66))
            f.put(m & ((f.x - x + s * 0.25) ** 2 + (f.y - y + s * 0.35) ** 2 < s * s * 0.66), (112, 105, 112))
            f.put(m & ((f.x - x + s * 0.4) ** 2 + (f.y - y + s * 0.5) ** 2 < s * s * 0.2), (176, 168, 166))
            if q < 0.3: f.put(m & (f.x - x < -s * 0.5), RED)
        for dl, z, vy, sz, vx, ph in rocks:
            q = t - dl
            if q < 0: continue
            x, y = cx + vx * 0.1 + 110 * q, cy + z * 0.5 - vy * q + 420 * q * q
            if y > cy + z * 0.5 + 1 or x > W: continue
            f.put(abs(f.x - x) + abs(f.y - y) < sz + 0.7, INK)
            m = abs(f.x - x) + abs(f.y - y) * (1.2 + 0.5 * math.sin(ph + q * 20)) < sz
            f.put(m, FLOOR[2]); f.put(m & (f.y < y), FLOOR[0])
        fr.append(f)
    save(OUT, "roar_wake", fr, FPS, (cx, cy))


def quake() -> None:
    r = np.random.default_rng(14)
    W, H = 190, 74
    cx, cy = W / 2.0, 42.0
    puffs, more, cracks = make_dust(r, 40, 1.15), make_dust(r, 26, 0.8), scars(r, 15, 20.0)
    backs, fronts = [], []
    for k in range(36):
        B, F, t = Frame(W, H), Frame(W, H), (k + 1) / FPS
        d, gone = dither(B), max(0.0, (t - 0.3) / 0.3)
        for pts in cracks:
            n = int(len(pts) * ease(t / 0.12))
            for q, (x0, z0) in enumerate(pts[:n]):
                x1, y1 = int(cx + x0), int(cy + z0 * 0.32)
                if not (0 <= x1 < W and 0 <= y1 < H - 1) or d[y1, x1] < gone * 1.2 - 0.1: continue
                f = B if z0 < 0 else F
                f.a[y1, x1] = (*(GOLD if t < 0.08 else ORANGE if t < 0.18 else RED if t < 0.36 else BLOOD), 255)
                if q < n * 0.6: f.a[y1 + 1, x1] = (*INK, 255)
        dust_ring(B, F, d, cx, cy, 16 + 34 * ease((t - 0.08) / 0.5, 2.0), (t - 0.08) / 0.5, more, False)
        dust_ring(B, F, d, cx, cy, 20 + 58 * ease(t / 0.5, 2.0), t / 0.5, puffs, True)
        backs.append(B); fronts.append(F)
    save(OUT, "roar_quake_back", backs, FPS, (cx, cy))
    save(OUT, "roar_quake_front", fronts, FPS, (cx, cy))


def ash() -> None:
    r = np.random.default_rng(9)
    W, H, cx, cy = 104, 96, 66.0, 48.0
    bits = [(r.uniform(128, 232), r.uniform(60, 330), r.uniform(1.5, 4.6), r.uniform(0.2, 0.55), r.uniform(0, 1)) for _ in range(46)]
    fr = []
    for k in range(34):
        f, t = Frame(W, H), (k + 1) / FPS
        d, u = dither(f), t / 0.2
        if u < 1:                                                  # a crescent of pressed air first
            R = 9 + 26 * (1 - (1 - u) ** 2)
            e, th = np.hypot((f.x - cx) * 1.15, f.y - cy), np.arctan2(f.y - cy, cx - f.x)
            band = 2.6 * (1 - u) * np.clip(1 - np.abs(th) / 1.05, 0, 1) ** 0.5
            for col, w in ((BLOOD, 1.7), (RED, 1.1), (WHITE if u < 0.4 else LILAC, 0.5)):
                f.put((np.abs(e - R) < band * w) & (np.abs(th) < 1.05) & (d > u - 0.25), col)
        for a, v, z, life, q in bits:
            if t > life: continue
            w, c = t / life, math.radians(a)
            s, size = v * t * (1 - 0.55 * w), z * (1 - 0.6 * w)
            x, y = cx + s * math.cos(c), cy + s * math.sin(c) + (90 * t * t if q < 0.6 else -46 * t * t)
            if q < 0.6:
                f.put((abs(f.x - x) < size / 2 + 0.5) & (abs(f.y - y) < size / 2 + 0.5), INK if q < 0.4 else SOOT)
                if w < 0.35: f.put((abs(f.x - x) < size / 4) & (abs(f.y - y) < size / 4), ORANGE)
            else: f.put((abs(f.x - x) < 0.8) & (abs(f.y - y) < 0.8), WHITE if w < 0.2 else GOLD if w < 0.45 else ORANGE if w < 0.75 else BLOOD)
        fr.append(f)
    save(OUT, "ash_ember_burst", fr, FPS, (cx, cy))


if __name__ == "__main__":
    if "--old" not in sys.argv: sys.exit("replaced by pull.py (Task 20.182); --old draws the old sheets anyway")
    ring("m", 1.0); ring("l", 1.18); wake(); quake(); ash()
