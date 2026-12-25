"""Rising Tide, 60 fps, one cell = one art px: python -I tide_wave.py <source dir> <out dir> [names]
  swing_1, swing_2      the water the staff's moon drags along its real way (cantor_attacks.py SWING; pivot = the ground under him)
  wave_1, wave_2        a wave stands up out of his pool, runs over the stones and curls over the hero, whom it reaches in the last picture (ROLL s; pivot = hero_home)
  wave_crash_*          it breaks on him (HIT)     wave_split_*  his blade parts it: the crest goes over him, the rest runs out on both sides (PARRY)     wave_pass_*  it falls where he was (DODGE)"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools"))
import build_cantor as bc  # noqa: E402
import cantor_attacks as ca  # noqa: E402
import cantor_pose as cp  # noqa: E402
import cut_parts  # noqa: E402
import fxkit as fk  # noqa: E402
import tide_states as ts  # noqa: E402
from tide_states import ABYSS, FOAM, FPS, INK, MOON, SURGE, TIDE, drop, grain, throw  # noqa: E402

OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else None
ROLL = 0.45
SIZE = {1: 36.0, 2: 50.0}; START = {1: 74.0, 2: 80.0}
# the wave's outline in heights, from the foot of its hollow face round the lip and down its back (it runs to the left). LOW: still a swell; CURL: about to fall
CURL = [(-0.10, 0.0), (0.10, 0.10), (0.23, 0.28), (0.27, 0.48), (0.21, 0.66), (0.08, 0.76), (-0.10, 0.76), (-0.27, 0.68), (-0.40, 0.52), (-0.37, 0.74), (-0.22, 0.90), (0.02, 1.0), (0.26, 0.98), (0.52, 0.84), (0.82, 0.60), (1.18, 0.36), (1.6, 0.17), (2.1, 0.05), (2.5, 0.0)]
LOW = [(-0.16, 0.0), (0.04, 0.10), (0.14, 0.26), (0.19, 0.44), (0.20, 0.60), (0.20, 0.72), (0.18, 0.80), (0.16, 0.86), (0.15, 0.92), (0.18, 0.95), (0.23, 0.98), (0.30, 1.0), (0.42, 0.96), (0.60, 0.82), (0.88, 0.58), (1.22, 0.35), (1.62, 0.17), (2.1, 0.05), (2.5, 0.0)]


def smooth(P: list, n: int = 6) -> list:
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n): u = k / n; out.append(tuple(0.5 * (2 * q + (r - p) * u + (2 * p - 5 * q + 4 * r - s) * u * u + (3 * q - p - 3 * r + s) * u ** 3) for p, q, r, s in zip(a, b, c, d)))
    return out + [P[-1]]


def fill(f, pts: list) -> np.ndarray:
    im = Image.new("1", (f.x.shape[1] * 4, f.x.shape[0] * 4)); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=1); return np.asarray(im)[2::4, 2::4]


def wave(f, x0: float, base: float, H: float, curl: float, t: float, seed: int = 0, torn: float = 0.0, squash: float = 1.0) -> None:
    """The wave whose hollow face stands at x0. curl 0 a swell .. 1 the lip hangs over; torn 0..1 it comes apart in holes from its back; squash: how high of H it still stands."""
    if H < 2: return
    P = smooth([(a[0] + (b[0] - a[0]) * curl, a[1] + (b[1] - a[1]) * curl) for a, b in zip(LOW, CURL)]); at = lambda p: (x0 + p[0] * H, base - p[1] * H * squash); Q = [at(p) for p in P]; m = fill(f, Q)
    big = m.copy()
    big[1:] |= m[:-1]; big[:-1] |= m[1:]; big[:, 1:] |= m[:, :-1]; big[:, :-1] |= m[:, 1:]
    X, Y = (f.x - x0) / H, (base - f.y) / (H * squash); hole = grain((f.x + t * 60) / 3.0, f.y / 2.0 + seed) < torn * (0.55 + 0.4 * np.clip(X, 0, 1.6))
    f.put(big & ~hole & (f.y < base + 1), INK); f.put(m & ~hole, ABYSS); n = 9
    N = 6 * 8; top, face = Q[12 * 6:], Q[:9 * 6]                            # streaks: between the hollow face and the back, water climbing from foot to crest
    for i in range(1, n):
        u = i / n; L = [(q[0] + (p[0] - q[0]) * u, q[1] + (p[1] - q[1]) * u) for p, q in ((face[int(k / N * (len(face) - 14))], top[::-1][int(k / N * (len(top) - 1))]) for k in range(N))]
        for k, (a, b) in enumerate(zip(L, L[1:])):
            if grain((k / 5.0 - t * 14 + i * 3.7) , i + seed) < 0.46: continue
            f.line(a[0], a[1], b[0] + 0.01, b[1], 1.3, 1.3, TIDE if (i + int(k / 6)) % 3 else SURGE)
    f.a[~big | hole | (f.y >= base + 1)] = f.a[~big | hole | (f.y >= base + 1)]
    edge = Q[7 * 6 - 3:14 * 6]                                              # the lip and the crest: moonlit foam, thick at the lip, broken towards the back
    for k, (a, b) in enumerate(zip(edge, edge[1:])):
        u = k / len(edge); w = (2.6 if u < 0.55 else 2.6 * (1 - u) / 0.45 + 0.6) * min(1.0, H / 34) * (1 - 0.5 * torn)
        if grain(k / 2.0 + t * 20, seed + 5) < 0.12 + 0.5 * max(0, u - 0.5): continue
        f.line(a[0], a[1] + 0.8, b[0] + 0.01, b[1] + 0.8, w, w, MOON); f.line(a[0], a[1] + 0.1, b[0] + 0.01, b[1] + 0.1, w * 0.5, w * 0.5, FOAM)
    for i in range(7):                                                       # claws of foam that hang from the lip
        k = int((0.02 + 0.075 * i) * len(edge)); x, y = edge[k]; L = H * (0.17 - 0.012 * i) * (0.6 + 0.6 * grain(i + seed, int(t * 12))) * (0.3 + 0.7 * curl); q = math.radians(118 - 7 * i); f.line(x, y, x + L * math.cos(q) * 0.9, y + L * math.sin(q), 2.4, 0.5, MOON); f.line(x, y, x + L * 0.6 * math.cos(q), y + L * 0.6 * math.sin(q), 1.2, 0.5, FOAM)
    for i in range(10):                                                      # spray blown back off the crest
        u = (t * 2.6 + i * 0.37) % 1.0; x, y = Q[(10 + i % 4) * 6]; a, b = x + H * (0.1 + 0.75 * u) + i % 3, y - H * (0.22 * math.sin(math.pi * u * 0.8) * (0.5 + 0.5 * (i % 3))) + H * 0.2 * u * u
        f.put((np.abs(f.x - a) < 1.0 - 0.5 * u) & (np.abs(f.y - b) < 0.6), FOAM if i % 3 == 0 else MOON if u < 0.6 else SURGE)
    toe = (np.abs(f.y - base) < 1.0) & (f.x > x0 - 0.3 * H - 2) & (f.x < x0 + 1.9 * H); f.put(toe & (grain(f.x / 3 + t * 25, 2 + seed) > 0.45), SURGE); f.put(toe & (f.x < x0 + 0.1 * H) & (grain(f.x / 2 - t * 25, 9) > 0.3), FOAM)


W, HH, PX, PY = 224, 74, 44.0, 66.0


def roll(n: int) -> None:
    fr = []; N = int(ROLL * FPS) + 1
    for k in range(N + 14):                                                  # 14 more: a late press still finds it falling
        f, t = fk.Frame(W, HH), k / FPS; u = min(1.0, t / ROLL); go = u ** 1.25; x = PX + START[n] * (1 - go) + 9 - max(0.0, t - ROLL) * 32; H = SIZE[n] * min(1.0, 0.18 + 1.5 * u) ** 0.8 * (0.86 + 0.14 * u)
        wave(f, x, PY, H, min(1.0, max(0.0, u - 0.25) / 0.7) ** 1.3 + min(0.24, max(0.0, t - ROLL) * 1.2), t, n * 11, max(0.0, 0.10 - u * 0.4)); fr.append(f)
    fk.save(OUT, "wave_%d" % n, fr, FPS, (PX, PY))


def plume(f, x0: float, base: float, t: float, size: float, seed: int, lean: float = -0.35, life: float = 0.52) -> None:
    """Water thrown straight up off what it struck: one wall of joined spikes with foam on their tips; it stands, thins from below and comes down as rain."""
    if not 0 < t < life + 0.2: return
    u = t / life; up = (1 - (1 - min(1.0, t / 0.17)) ** 2.4); drop_ = max(0.0, u - 0.36) ** 2 * 1.5; body = np.zeros(f.x.shape, bool); tip = np.zeros(f.x.shape, bool); lit = np.zeros(f.x.shape, bool); core = np.zeros(f.x.shape, bool)
    for j, (c, w, h) in enumerate(((-15, 7, 0.46), (-11, 8, 0.80), (-7, 7, 0.55), (-4, 9, 1.0), (0, 8, 0.70), (4, 8, 0.92), (8, 7, 0.50), (12, 7, 0.66), (16, 6, 0.34))):
        h = h * size * up * (0.9 + 0.2 * float(grain(np.float64(seed), np.float64(j)))); w = w * (0.75 + 0.35 * up) * size / 44
        if h < 2: continue
        y = base - f.y + drop_ * size; k = np.clip(y / h, 0, 1.2); cx = x0 + c * size / 44 * (1 + 0.55 * u) + (lean * 12 + c * 1.25 * size / 44) * k ** 1.25 * h / size; wob = 0.8 * np.sin(f.y * 0.9 + j * 2 - t * 40); half = w * np.clip(1 - k, 0, None) ** 1.5 * (1 - 0.55 * max(0.0, u - 0.3)) + 0.35
        m = (np.abs(f.x - cx - wob) < half) & (k < 1) & (f.y < base + 1); body |= m; tip |= m & ((k > 0.88) | (k > 0.45) & (f.x - cx - wob < -half + 0.9) & (grain(f.y / 2 + j, 3) > 0.35)); lit |= m & (f.x - cx - wob < -half + 1.1) & (k > 0.2); core |= m & (grain(f.x / 1.6 + j, (f.y + t * 90) / 6.0) > 0.70)
    hollow = grain(f.x / 2.2 + seed, (f.y + t * 60) / 3.4) < np.clip((u - 0.30) * 2.2, 0, 1.2) * np.clip(1.25 - (base - f.y) / (size * 1.1), 0.25, 1.2); body &= ~hollow; edge = body.copy()
    for ax in (0, 1):
        for sg in (1, -1): edge |= np.roll(body, sg, ax)
    f.put(edge & ~body & (f.y < base + 1) & (u < 0.8), INK); f.put(body, ABYSS); f.put(body & core, TIDE); f.put(body & lit & (grain(f.y / 3 + t * 20, f.x) > 0.3), SURGE); f.put(body & tip, MOON); f.put(body & tip & (grain(f.x / 1.4, f.y / 1.4 + int(t * 20)) > 0.45), FOAM)
    for j in range(16):                                                       # the rain off the tips
        a = t - 0.09 - 0.006 * j
        if a <= 0: continue
        g = float(grain(np.float64(j * 3.1 + seed), np.float64(2))); vx = (j - 8.5) * 9.0 * size / 44 + lean * 26; x, y = x0 + (j - 8) * 1.6 + vx * a, base - size * (0.42 + 0.5 * g) - (70 + 70 * g) * a + 330 * a * a
        if y < base: r = 1.0 if j % 3 == 0 else 0.6; f.put((np.abs(f.x - x) < r) & (np.abs(f.y - y) < r + 0.5), FOAM if j % 3 == 0 else MOON if j % 3 == 1 else SURGE)


def fallen(f, n: int, t: float, reach: float, x1: float) -> None:
    """What is left of it on the stones: a sheet that runs on, thins and goes."""
    u = min(1.0, t / 0.5); a, b = PX - 6 - reach * (1 - (1 - u) ** 2), PX + x1 * (1 - 0.35 * u); h = 7.0 * (1 - u) ** 0.8 * SIZE[n] / 40; e = np.clip(np.minimum(f.x - a, b - f.x) / 16, 0, 1) ** 0.6; top = PY - h * e * (0.7 + 0.5 * grain(f.x / 4 - t * 12, n)); m = (f.y >= top) & (f.y <= PY + 1.6 * e) & (f.x > a) & (f.x < b) & (grain(f.x / 4, f.y / 1.5 + int(t * 15)) > u * 1.05 - 0.15)
    f.put(m, INK); f.put(m & (f.y > top + 1.2), ABYSS); f.put(m & (f.y < top + 1) & (grain(f.x / 3 - t * 20, 4) > 0.35 + 0.5 * u), MOON if u < 0.5 else SURGE)


def crash(n: int) -> None:
    fr = []; z = SIZE[n] / 40; cy = PY - 26
    for k in range(44):
        f, t = fk.Frame(W, HH), k / FPS; fallen(f, n, t, 34, 70 * z)
        if t < 0.2: u = t / 0.2; wave(f, PX + 3 - 110 * t, PY, SIZE[n], 1.24, ROLL + t, n * 11, 0.95 * u, 1 - 0.6 * u)
        plume(f, PX - 1, PY, t - 0.02, 50.0 if n == 1 else 60.0, n * 7)
        if k < 6: q = (0.8, 1.0, 1.0, 0.7, 0.4, 0.2)[k]; [f.line(PX + 3, cy, PX + 3 + L * q * math.cos(math.radians(a)), cy + L * q * math.sin(math.radians(a)), w * q, 0.4, c) for w, c, m in ((5.4, SURGE, 1.0), (3.2, MOON, 0.85), (1.8, FOAM, 0.7)) for a, L in ((-118, 24 * m), (62, 20 * m), (-20, 13 * m), (165, 15 * m))]
        fr.append(f)
    fk.save(OUT, "wave_crash_%d" % n, fr, FPS, (PX, PY))


def split(n: int) -> None:
    """The blade is at x = 9 in front of him: the crest is cut off and flies over his head, the body falls apart to both sides of the cut."""
    fr = []; z = SIZE[n] / 40; bx, by = PX + 10, PY - 27; UP = [(-138, 250, 4.8), (-152, 285, 5.2), (-124, 210, 4.4), (-164, 240, 4.0)]; BACK = [(-58, 170, 4.4), (-34, 195, 4.6), (-12, 175, 4.0)]
    for k in range(34):
        f, t = fk.Frame(W, HH), k / FPS; fallen(f, n, t, 14, 74 * z)
        if t < 0.13: u = t / 0.13; wave(f, PX + 11, PY, SIZE[n], 1.0, ROLL, n * 11, 0.3 + 0.75 * u, 1 - 0.6 * u)
        for i, (a, v, w) in enumerate(UP): throw(f, t, (bx + 2, by - 12), a, v * (0.7 + 0.3 * z), w * z, g=420.0, t0=0.005 * i, drag=1.2)
        for i, (a, v, w) in enumerate(BACK): throw(f, t, (bx + 5, by), a, v, w * z, g=520.0, t0=0.005 * i, drag=1.8)
        if k < 7: q = (0.8, 1.0, 1.0, 0.8, 0.55, 0.3, 0.15)[k]; [f.line(bx, by, bx + s * L * q * math.cos(math.radians(-72)), by + s * L * q * math.sin(math.radians(-72)), w * q, 0.3, c) for w, c, L in ((4.6, SURGE, 30), (2.8, MOON, 27), (1.4, FOAM, 24)) for s in (-1, 1)]
        fr.append(f)
    fk.save(OUT, "wave_split_%d" % n, fr, FPS, (PX, PY))


def passing(n: int) -> None:
    fr = []; z = SIZE[n] / 40
    for k in range(38):
        f, t = fk.Frame(W, HH), k / FPS; u = min(1.0, t / 0.24); fallen(f, n, max(0.0, t - 0.06), 36, 60 * z)
        if u < 1: wave(f, PX + 9 - 155 * t, PY, SIZE[n], 1.0, ROLL + t, n * 11, 1.05 * u ** 2, 1 - 0.7 * u ** 1.6)
        plume(f, PX - 14, PY, t - 0.12, 22.0 * z, n * 7 + 2, -0.5)
        fr.append(f)
    fk.save(OUT, "wave_pass_%d" % n, fr, FPS, (PX, PY))


def swing(name: str) -> None:
    keys, t0, t1 = ca.SWING[name]; parts = {}
    for n in ["ground", "hip"] + [z for z in cut_parts.Z if z != "orb"]: par, j = bc.JOINTS[n]; parts[n] = {"pivot": bc.to_rig(*j), "parent": par}
    rig = cp.Rig(parts); g0 = bc.JOINTS["staff"][1]; w0, h0, ox, oy = 128, 112, 70, 92; LIFE, fr = 0.15, []; n = int(round((t1 - t0 + LIFE) * FPS))

    def ends(t):
        x, y, a = rig.world(cp.solve(rig, cp.sample(keys, t), {}), "staff"); o = []
        for px, py in ((9.0, 6.0), (11.8, 21.5)): vx, vy = cp.rot((px - g0[0]) * 6, (py - g0[1]) * 6, a); o += [(x + vx - bc.ANCHOR[0]) / 6 + ox, (y + vy - bc.ANCHOR[1]) / 6 + oy]
        return o
    for k in range(n):
        f, now = fk.Frame(w0, h0), t0 + k / FPS; tone = np.zeros(f.x.shape, int); m = 70
        for i in range(m):                                                 # oldest first: the sheet of water narrows to its outer edge and tears
            old = 1 - i / m; t = now - old * LIFE
            if t < t0 or t > t1: continue
            x0, y0, x1, y1 = ends(t); v = math.dist(ends(t)[:2], ends(t - 1 / 60)[:2]); w = (1 - old) ** 0.7 * min(1.0, v / 3.0)
            if w < 0.06: continue
            for q in np.linspace(0, w, 20):
                x, y = int(x0 + (x1 - x0) * q), int(y0 + (y1 - y0) * q); g = float(grain(np.float64(int(t * 90)), np.float64(int(q * 9)))); col = 5 if q < 0.09 and old < 0.6 else 4 if q < 0.2 * (1 - old) + 0.06 else 3 if g > 0.8 else 2 if q < 0.8 * w else 1
                if 0 <= x < w0 and 0 <= y < h0 and g > old * 0.9 - 0.3: tone[y, x] = col
        for c, col in ((1, INK), (2, ABYSS), (3, TIDE), (4, MOON), (5, FOAM)): f.put(tone == c, col)
        for i in range(8):                                                  # drops that leave the moon on their own way
            t = t0 + (t1 - t0) * (0.25 + 0.1 * i); a = now - t
            if 0 < a < 0.3: x0, y0, _, _ = ends(t); x2, y2, _, _ = ends(t - 0.02); vx, vy = (x0 - x2) * 28, (y0 - y2) * 28; drop(f, x0 + vx * a, y0 + vy * a + 200 * a * a, vx, vy + 400 * a, 0.9 * (1 - a / 0.3))
        fr.append(f)
    fk.save(OUT, name, fr, FPS, (ox, oy))


ALL = {"swing_1": lambda: swing("swing_1"), "swing_2": lambda: swing("swing_2"), **{"%s_%d" % (a, n): (lambda g=g, n=n: g(n)) for a, g in (("wave", roll), ("wave_crash", crash), ("wave_split", split), ("wave_pass", passing)) for n in (1, 2)}}
if __name__ == "__main__":
    for q in sys.argv[3:] or ALL: ALL[q]()
