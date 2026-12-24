"""Broken Verse, 60 fps, one cell = one art px: python -I verse.py <source dir> <out dir>
  verse_call         the signs of the verse close round the staff's moon one by one; the last is wrong, burns red and all of them break (0.55 s; on the moon)
  swing_1, swing_2   the wake of the staff's moon, drawn along its real way (cantor_attacks.py SWING; pivot = the ground under him)
  verse_blade_1, _2  the black crescents on their way, flying left (loops)
  verse_cut          it goes through the hero (HIT)      verse_split  it breaks on his blade (PARRY)      verse_pass_1, _2  it flies on where he was (DODGE); pivot = hero_home"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools"))
import build_cantor as bc  # noqa: E402
import cantor_attacks as ca  # noqa: E402
import cantor_pose as cp  # noqa: E402
import cut_parts  # noqa: E402
from soulfire import FPS, Frame, Noise, ease, save  # noqa: E402

OUT = Path(sys.argv[2])
INK, DEEP, VIOLET, BRIGHT, PINK, WHITE = (10, 8, 16), (30, 15, 52), (62, 30, 100), (118, 68, 170), (196, 122, 196), (246, 238, 255)
WRONG, WRONG_L = (150, 18, 48), (255, 92, 104)
NO = Noise(17, 16, 16)


def blade(f, cx, cy, R, tilt, t, wake=1.0, part=0, die=0.0):
    """A crescent of black moon flying left: white along its front, its back torn into streaks. part 1 / -1: only its upper / lower half; die 0..1: it goes to pieces."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); X, Y = f.x - cx, f.y - cy; x, y = X * c + Y * s, -X * s + Y * c; side = np.ones(x.shape, bool) if not part else (y * part < -0.6)
    out = np.hypot(x - R * 0.3, y / 1.42); inn = np.hypot(x - R * 0.86, y / 1.36); body = (out <= R) & (inn > R) & (x < R * 0.6 - 0.8) & side; edge = R - out; thin = 1 - np.clip(np.abs(y) / (R * 1.42), 0, 1) ** 2.4
    if wake > 0:                                                             # streaks off the back: long in the middle, moving with the noise, thinning out
        k = np.clip(1 - (y / (R * 1.02)) ** 2, 0, 1); back = R * 0.86 - np.sqrt(np.clip(R ** 2 - (y / 1.36) ** 2, 0, None)); u = x - back
        n = NO.at(np.floor(y) * 0.55 + 7, (u * 0.05) - t * 7 + 40); L = R * (0.5 + 1.9 * n) * k * wake; m = (u >= -1) & (u < L) & (k > 0.03) & side; w = u / np.maximum(L, 0.1); pick = NO.at(np.floor(y) * 0.8 + 3, np.full(y.shape, 2.5))
        f.put(m & (n > 0.28 + w * 0.34), DEEP); f.put(m & (n > 0.4 + w * 0.4), VIOLET); f.put(m & (n > 0.56 + w * 0.4) & (pick > 0.45), BRIGHT)
    hole = NO.at(x * 0.45 + 9, y * 0.45 + 5) if die > 0 else 1.0; body = body & (hole > die)
    f.put(body, INK); f.put(body & (edge < 3.6 * thin + 0.9), VIOLET); f.put(body & (edge < 2.5 * thin + 0.3), BRIGHT); f.put(body & (edge < 1.6 * thin), WHITE)
    f.put(body & (inn < R + 0.8) & (edge > 2.5), DEEP)


def shard(f, x, y, L, a, col, lit=None):
    q = math.radians(a); dx, dy = L * math.cos(q), L * math.sin(q); f.line(x - dx, y - dy, x + dx, y + dy, 2.6, 0.6, col)
    if lit: f.line(x - dx * 0.6, y - dy * 0.6, x + dx, y + dy, 1.0, 0.8, lit)


def verse_call():
    r = np.random.default_rng(23); fr = []; cx = cy = 26.0; signs = []
    for i in range(8):
        g = np.zeros((7, 5), bool); g[1:6, 2] = True
        for _ in range(3): y, h, z = int(r.integers(1, 6)), int(r.choice([-1, 1])), int(r.integers(-1, 2)); g[y, 2 + h] = True; g[max(0, min(6, y + z)), 2 + 2 * h] = True
        signs.append(g)
    for k in range(33):
        f, t = Frame(52, 52), k / FPS; brk = max(0.0, (t - 0.4) / 0.15); red = t > 0.3
        for i, g in enumerate(signs):
            t0 = i * 0.036
            if t < t0: continue
            a = -math.pi / 2 + i * math.pi / 4 + 0.25 * t; new = t - t0 < 0.05; R = 17.0 + 4 * (1 - ease((t - t0) / 0.1)) + 9 * brk; x, y = math.floor(cx + R * math.cos(a)), math.floor(cy + R * math.sin(a)); bad = i == 7
            col = (WRONG_L if k % 4 < 2 else WRONG) if bad and red else WHITE if new else PINK if red and brk == 0 and k % 6 < 2 else (150, 92, 206)
            for j, i2 in zip(*np.nonzero(g)):
                if brk > 0 and (j * 7 + i2 * 3 + i) % 5 / 5 < brk: continue
                ox = round((i2 - 2) * (1 + 2.2 * brk)); oy = round((j - 3) * (1 + 1.4 * brk)); f.put((np.floor(f.x) == x + ox) & (np.floor(f.y) == y + oy), col)
        fr.append(f)
    save(OUT, "verse_call", fr, FPS, (cx, cy))


def swing(name):
    keys, t0, t1 = ca.SWING[name]; parts = {}
    for n in ["ground", "hip"] + [z for z in cut_parts.Z if z != "orb"]: par, j = bc.JOINTS[n]; parts[n] = {"pivot": bc.to_rig(*j), "parent": par}
    rig = cp.Rig(parts); g0 = bc.JOINTS["staff"][1]

    def ends(t):
        p = cp.solve(rig, cp.sample(keys, t), {}); x, y, a = rig.world(p, "staff"); o = []
        for px, py in ((9.0, 7.5), (11.6, 20.5)): vx, vy = cp.rot((px - g0[0]) * 6, (py - g0[1]) * 6, a); o += [(x + vx - bc.ANCHOR[0]) / 6 + 64, (y + vy - bc.ANCHOR[1]) / 6 + 73]
        return o
    LIFE, fr = 0.13, []; n = int(round((t1 - t0 + LIFE) * FPS)); no = np.random.default_rng(5).uniform(0, 1, (92, 110))
    for k in range(n):
        f, now = Frame(110, 92), t0 + k / FPS; tone = np.zeros(f.x.shape, int); m = 60
        for i in range(m):                                                 # oldest first: the wake narrows towards the outer edge and cools
            old = 1 - i / m; t = now - old * LIFE
            if t < t0 or t > t1: continue
            x0, y0, x1, y1 = ends(t); v = math.dist(ends(t)[:2], ends(t - 1 / 60)[:2]); w = (1 - old) ** 0.8 * min(1.0, v / 3.5)
            if w < 0.06: continue
            for q in np.linspace(0, w, 16):
                col = 4 if q < 0.1 and old < 0.5 else 3 if q < 0.3 * (1 - old) + 0.08 else 2 if q < 0.65 * w else 1; x, y = int(x0 + (x1 - x0) * q), int(y0 + (y1 - y0) * q)
                if 0 <= x < 110 and 0 <= y < 92 and no[y, x] > old * 0.75 - 0.15: tone[y, x] = col
        for c, col in ((1, DEEP), (2, VIOLET), (3, BRIGHT), (4, WHITE)): f.put(tone == c, col)
        fr.append(f)
    save(OUT, name, fr, FPS, (64, 73))


SHAPE = {1: (11.5, -20.0), 2: (14.5, 22.0)}
CHEST = 38.0


def flight(n):
    R, tilt = SHAPE[n]; W, H = 76, 56; fr = []
    for k in range(24): f = Frame(W, H); blade(f, 22, 28, R, tilt, k // 2 * 2 / 24 * 16 / 7); fr.append(f)      # noise of 16 rows: comes round
    save(OUT, "verse_blade_%d" % n, fr, FPS, (22, 28), True)


def passing(n):
    R, tilt = SHAPE[n]; fr = []
    for k in range(20): f, t = Frame(150, 70), k / FPS; blade(f, 112 - 300 * t, 32 - 6 * t, R, tilt, t, 1.0, 0, max(0.0, (t - 0.12) / 0.2)); fr.append(f)
    save(OUT, "verse_pass_%d" % n, fr, FPS, (112, 32 + CHEST))


def cut():
    r = np.random.default_rng(8); fr = []; cx, cy = 56.0, 36.0; sp = [(r.uniform(120, 240), r.uniform(70, 230), r.uniform(0.16, 0.4), r.uniform(2.4, 5.0), int(r.integers(0, 3))) for _ in range(20)]
    for k in range(26):
        f, t = Frame(104, 84), k / FPS
        if t < 0.24:                                                        # the scar: a long black sickle, lit, opening from the middle and burning off from its ends
            g = ease(t / 0.05); u = max(0.0, (t - 0.07) / 0.17); X, Y = f.x - cx, f.y - cy; c, s = math.cos(math.radians(-24)), math.sin(math.radians(-24)); x, y = X * c + Y * s, -X * s + Y * c; H = 27 * g; q = np.clip(1 - (y / max(H, 1)) ** 2, 0, 1); bow = -7 * (1 - (y / 27) ** 2); d = np.abs(x - bow)
            for w, col in ((5.6, DEEP), (4.4, INK), (3.0, BRIGHT), (1.7, WHITE)): f.put((np.abs(y) < H * (1 - 0.35 * u)) & (d < w * q * (1 - u) + 0.0), col)
        for a, v, life, L, c in sp:
            if t > life: continue
            q = math.radians(a); d = 4 + v * t * (1 - 0.9 * t); shard(f, cx + d * math.cos(q), cy + d * math.sin(q) + 60 * t * t, L * (1 - 0.6 * t / life), a, (INK, DEEP, VIOLET)[c], (WHITE, PINK, BRIGHT)[c] if t < life * 0.7 else None)
        if k < 6:
            z = (0.7, 1.0, 0.9, 0.65, 0.4, 0.2)[k]
            for w, col, m in ((4.6, VIOLET, 1.0), (2.6, BRIGHT, 0.85), (1.3, WHITE, 0.7)):
                for i, a in enumerate((12, 75, 130, 192, 255, 318)): L = 20 * z * m * (1 if i % 2 else 0.6); q = math.radians(a); f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), w * z, 0.3, col)
        fr.append(f)
    save(OUT, "verse_cut", fr, FPS, (cx, cy + CHEST))


def split():
    r = np.random.default_rng(3); fr = []; cx, cy = 74.0, 40.0; sp = [(r.uniform(-80, 80), r.uniform(60, 200), r.uniform(0.15, 0.36), r.uniform(2.0, 4.0), int(r.integers(0, 3))) for _ in range(14)]
    for k in range(24):
        f, t = Frame(132, 84), k / FPS; e = max(0.0, (t - 0.06) / 0.26)
        for p in (1, -1): blade(f, cx - 150 * t, cy - p * (3 + 88 * t), 12.5, p * 60 * t * 2, t, 0.7, p, e)      # both halves fly past him, over and under
        for a, v, life, L, c in sp:
            if t > life: continue
            q = math.radians(a); d = 3 + v * t; shard(f, cx + 8 + d * math.cos(q), cy + d * math.sin(q) + 80 * t * t, L * (1 - 0.6 * t / life), a, (INK, DEEP, VIOLET)[c], (WHITE, PINK, WHITE)[c])
        fr.append(f)
    save(OUT, "verse_split", fr, FPS, (cx - 6, cy + CHEST))


ALL = {"verse_call": verse_call, "swing_1": lambda: swing("swing_1"), "swing_2": lambda: swing("swing_2"), "verse_blade_1": lambda: flight(1), "verse_blade_2": lambda: flight(2), "verse_pass_1": lambda: passing(1), "verse_pass_2": lambda: passing(2), "verse_cut": cut, "verse_split": split}
for n in sys.argv[3:] or ALL: ALL[n]()
