"""What Veyrath does to the stones, 60 fps, one cell = 4 rig px: python -I ground.py <out dir>
  wing_gust      one beat of the wings: the ash is pressed down and rolls away in a ring round his feet (0.7 s; pivot = the ground under him)
  wing_skim      ash whirled up behind him as he glides over the floor (0.6 s; pivot on the ground)
  cleft_back / cleft_front   the scythe comes down: the floor splits under the hero, far wall and tall soul fire behind him, near lip, slabs and low fire in
                 front (1.5 s; pivot = the hero's feet)
  reap_back / reap_front     the scythe is ripped out: the fire is torn upward in a twisting column round him, skulls screaming out of it (0.9 s; same pivot)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import INK, Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
WHITE, PALE, PINK, MAG, VIO, DEEP, ABYSS = (255, 240, 255), (248, 196, 255), (240, 110, 220), (190, 48, 170), (118, 34, 138), (54, 16, 74), (22, 8, 34)
ASH = ((48, 42, 58), (86, 76, 98), (134, 120, 144))
S0, S1, S2 = (40, 38, 50), (76, 74, 90), (136, 130, 148)
FIRE = ((DEEP, 1.0, 1.0), (VIO, 0.82, 0.93), (MAG, 0.62, 0.8), (PINK, 0.4, 0.62), (WHITE, 0.2, 0.4))


def ball(f, x, y, rad, u, noise, grow, col):
    r = rad + grow
    if r > 0.5: f.put(((f.x - x) ** 2 + ((f.y - y) / 0.68) ** 2 <= r * r) & (noise[:f.a.shape[0], :f.a.shape[1]] > u * 1.25 - 0.3), col)


def wing_gust():
    r = np.random.default_rng(41)
    W, H, cx, gy = 250, 74, 125.0, 52.0
    puffs = [(2 * math.pi * i / 34 + r.uniform(-0.1, 0.1), r.uniform(0.75, 1.1), r.uniform(3.0, 8.0), r.uniform(0, 0.06), r.uniform(2, 12)) for i in range(34)]
    puffs.sort(key=lambda p: math.sin(p[0]))
    lines = [(r.uniform(0, 2 * math.pi), r.uniform(0.5, 1.15), r.uniform(0, 0.1)) for _ in range(26)]
    noise = r.uniform(0, 1, (H, W))
    fr = []
    for k in range(42):
        f, t = Frame(W, H), (k + 1) / FPS
        for a, d, t0 in lines:                       # the wind itself: thin streaks running outward
            u = (t - t0) / 0.24
            if 0 < u < 1:
                R0, R1 = 100 * d * max(0, u - 0.3), 100 * d * u
                f.line(cx + R0 * math.cos(a), gy + 0.17 * R0 * math.sin(a), cx + R1 * math.cos(a), gy + 0.17 * R1 * math.sin(a), 0.6, 1.4, ASH[2] if u < 0.6 else ASH[1])
        for grow, up, col in ((1.0, 0, INK), (0.0, 0, ASH[0]), (-1.6, 1.2, ASH[1]), (-3.8, 2.4, ASH[2])):
            for a, d, R, t0, rise in puffs:
                u = (t - t0) / 0.6
                if not 0 < u < 1 or (col == INK and u > 0.55): continue
                q = 104 * d * (1 - (1 - u) ** 2.6)
                ball(f, cx + q * math.cos(a), gy + 0.17 * q * math.sin(a) - R * 0.4 - rise * u - up, R * (0.35 + 0.65 * min(1, u * 4)), u, noise, grow, col)
        fr.append(f)
    save(OUT, "wing_gust", fr, FPS, (cx, gy))


def wing_skim():
    r = np.random.default_rng(43)
    W, H, cx, gy = 130, 52, 40.0, 44.0
    puffs = [(r.uniform(-8, 10), r.uniform(12, 74), r.uniform(2.6, 6.5), r.uniform(0, 0.12), r.uniform(4, 20)) for _ in range(20)]
    bits = [(r.uniform(0, 60), r.uniform(30, 130), r.uniform(50, 150), i % 3) for i in range(16)]
    noise = r.uniform(0, 1, (H, W))
    fr = []
    for k in range(36):
        f, t = Frame(W, H), (k + 1) / FPS
        for grow, up, col in ((0.0, 0, ASH[0]), (-1.5, 1.2, ASH[1]), (-3.4, 2.2, ASH[2])):
            for x0, d, R, t0, rise in puffs:
                u = (t - t0) / 0.46
                if 0 < u < 1: ball(f, cx + x0 + d * (1 - (1 - u) ** 2.2), gy - R * 0.4 - rise * u - up, R * (0.4 + 0.6 * min(1, u * 4)), u, noise, grow, col)
        for x0, vx, vy, c in bits:
            y = vy * t - 330 * t * t
            if y > 0: f.put((np.abs(f.x - cx - x0 * 0.3 - vx * t) < 1.0) & (np.abs(f.y - gy + y) < 1.0), (ASH[2], S2, MAG)[c])
        f.put(f.y > gy + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "wing_skim", fr, FPS, (cx, gy))


def tongue(f, x, y, h, w, lean, ph, t):
    """A tongue of soul fire: an S that thins upward, hollow dark edge, white heart."""
    n = 9
    X = lambda v: x + lean * v * v + (1.4 + 0.05 * h) * math.sin(v * 5.2 - t * 17 + ph) * v
    f_ = lambda v: max(0.0, 1 - v) ** 0.75 * (0.72 + 0.5 * math.sin(min(1.0, v * 2.2 + 0.25) * math.pi * 0.62))
    for col, ww, m in ((INK, 1.24, 1.03),) + FIRE:
        for q in range(n):
            a, b = q / n, (q + 1) / n
            f.line(X(a * m), y - h * m * a, X(b * m), y - h * m * b - 0.6, w * ww * f_(a) + 0.2, w * ww * f_(b) + 0.2, col)


def slab(f, x, y, r, a, k, hot):
    n = 5
    pts = [(x + r * (0.75 + 0.35 * ((i * 37 + k * 13) % 10) / 10) * math.cos(a + 2 * math.pi * i / n), y + 0.8 * r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]

    def inside(grow):
        m = np.ones(f.x.shape, bool)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            m &= ((f.x - x0) * (y1 - y0) - (f.y - y0) * (x1 - x0)) / math.hypot(x1 - x0, y1 - y0) <= grow
        return m
    f.put(inside(1.0), INK)
    m = inside(0.0)
    f.put(m, S0); f.put(m & (f.y - y < 0.25 * r), S1); f.put(m & (f.y - y + 0.4 * (f.x - x) < -0.35 * r), S2)
    f.put(m & (f.y - y > 0.45 * r), hot)


R0 = np.random.default_rng(47)
CW, CH, CX, CY = 210, 130, 105.0, 112.0
XS = np.linspace(-78, 78, 27)
TOP = [-(0.4 + 6.4 * (1 - (x / 80) ** 2) ** 0.8) * R0.uniform(0.62, 1.15) for x in XS]        # the far lip
BOT = [(0.4 + 6.0 * (1 - (x / 80) ** 2) ** 0.8) * R0.uniform(0.62, 1.15) for x in XS]         # the near lip
VEINS = [(x, sg, R0.uniform(9, 24), R0.uniform(-0.9, 0.9), R0.integers(0, 99)) for x in (-58, -34, -12, 16, 38, 60) for sg in (-1, 1)]


def chasm(f, t, end, near):
    """near False: the hole with its far wall; True: only the near lip and the stones pushed up along it."""
    op = 1 - (1 - min(1.0, t / 0.07)) ** 2
    shut = max(0.0, (t - end + 0.4) / 0.4)
    g = op * (1 - 0.92 * shut)
    run = 78 * min(1.0, t / 0.05)                                 # it opens from him (right) to the left
    u = f.x - CX
    top, bot = np.interp(u, XS, TOP) * g, np.interp(u, XS, BOT) * g
    on = (u > 78 - 2 * run) & (np.abs(u) < 78)
    y = f.y - CY
    heat = 1 - 0.75 * min(1.0, t / end)
    if not near:
        f.put(on & (y > top - 1.6) & (y < bot + 1.2), INK)
        f.put(on & (y > top - 0.8) & (y < bot), ABYSS)
        wall = on & (y > top) & (y < top + (bot - top) * 0.55)     # the far wall, lit from below
        f.put(wall, S0); f.put(wall & ((np.floor(u / 5 + np.sin(u)) % 2) == 0), S1)
        f.put(on & (np.abs(y - top + 1.0) < 0.8), S2)
        for col, a, b in ((DEEP, 0.4, 1.0), (VIO, 0.55, 1.0), (MAG, 0.68, 0.97), (PINK, 0.8, 0.95)):
            f.put(on & (y > top + (bot - top) * (a + 0.2 * (1 - heat))) & (y < top + (bot - top) * b) & (bot - top > 1.5), col)
    else:
        f.put(on & (y > bot - 0.5) & (y < bot + 1.6), INK)
        f.put(on & (np.abs(y - bot - 0.3) < 0.7), S2)
        f.put(on & (np.abs(y - bot + 0.6) < 0.5) & (heat > 0.35), MAG)
    for x, sg, L, a, seed in VEINS:
        if (sg > 0) != near or x < 78 - 2 * run: continue
        r = np.random.default_rng(int(seed))
        px, py = CX + x, CY + float(np.interp(x, XS, BOT if near else TOP)) * g
        for i in range(4):
            nx, ny = px + L / 4 * math.sin(a + r.uniform(-0.6, 0.6)) * 1.5, py + sg * L / 4 * 0.3
            w = 1.6 * (1 - i / 5)
            f.line(px, py, nx, ny, w + 0.9, w * 0.7 + 0.9, INK)
            if heat > 0.4: f.line(px, py, nx, ny, w * 0.7, w * 0.5, PINK if t < 0.2 else MAG if t < 0.6 else VIO)
            px, py = nx, ny


def cleft():
    r = np.random.default_rng(53)
    END = 1.5
    tall = [(x, r.uniform(0.7, 1.0) * (1 - abs(x) / 130), r.uniform(0, 0.09), r.uniform(0, 6), r.uniform(-8, 8)) for x in (-62, -47, -33, -19, -5, 9, 23, 37, 52, 65)]
    small = [(x, r.uniform(0.6, 1.0), r.uniform(0, 0.12), r.uniform(0, 6), r.uniform(-4, 4)) for x in (-66, -50, -36, -20, -6, 12, 27, 42, 58)]
    stones = [(r.uniform(-150, -30), r.uniform(150, 350), r.uniform(2.4, 5.6), r.uniform(0, 6), r.uniform(-11, 11)) for _ in range(13)]
    motes = [(r.uniform(-60, 60), r.uniform(18, 66), r.uniform(0, 1.0), r.uniform(0.3, 0.6), r.uniform(0, 6)) for _ in range(40)]
    puffs = [(sg, r.uniform(20, 80), r.uniform(3, 7.5), r.uniform(0.02, 0.12), r.uniform(4, 18)) for sg in (-1, 1) for _ in range(12)]
    noise = r.uniform(0, 1, (CH, CW))
    bk, ft = [], []
    for k in range(int(END * 60)):
        t = (k + 1) / FPS
        b, f = Frame(CW, CH), Frame(CW, CH)
        env = lambda t0: max(0.0, min(1.0, (t - t0) / 0.13)) * (1 - 0.58 * max(0.0, min(1.0, (t - 0.32) / 0.3))) * (1 - max(0.0, (t - 1.05) / 0.38) if t > 1.05 else 1.0)
        chasm(b, t, END, False)
        for x, g, t0, ph, ln in tall:
            h = 74 * g * env(t0) * (0.88 + 0.12 * math.sin(t * 23 + ph))
            if h > 3: tongue(b, CX + x, CY - 2 + 0.5 * float(np.interp(x, XS, TOP)), h, 9.5 * (0.45 + 0.55 * g) * min(1.0, h / 18), ln, ph, t)
        chasm(f, t, END, True)
        for x, g, t0, ph, ln in small:
            h = 21 * g * env(t0 + 0.02) * (0.82 + 0.18 * math.sin(t * 27 + ph))
            if h > 2.5: tongue(f, CX + x, CY + 2 + 0.6 * float(np.interp(x, XS, BOT)), h, 5.6 * min(1.0, h / 9), ln, ph + 2, t)
        for grow, up, col in ((0.0, 0, ASH[0]), (-1.6, 1.2, ASH[1]), (-3.6, 2.2, ASH[2])):
            for sg, d, R, t0, rise in puffs:
                u = (t - t0) / 0.6
                if 0 < u < 1: ball(f, CX + sg * (26 + d * (1 - (1 - u) ** 2.4)), CY + 8 - R * 0.4 - rise * u - up, R * (0.4 + 0.6 * min(1, u * 4)), u, noise, grow, col)
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a); x, y = CX + v * t * math.cos(q) * 0.8, CY + 4 + v * t * math.sin(q) + 560 * t * t
            if y < CY + 6: slab(f if i % 2 else b, x, y, z, a0 + w * t, i, PINK if t < 0.16 else MAG if t < 0.34 else VIO)
        for i, (x, v, t0, life, ph) in enumerate(motes):
            u = (t - t0) / life
            if 0 < u < 1:
                X, Y = CX + x + 3 * math.sin(t * 7 + ph), CY - 4 - v * 1.4 * u
                (f if i % 3 == 0 else b).put((np.abs((f if i % 3 == 0 else b).x - X) < 1.0) & (np.abs(b.y - Y) < 1.0), PALE if u < 0.3 else PINK if u < 0.65 else VIO)
        bk.append(b); ft.append(f)
    save(OUT, "cleft_back", bk, FPS, (CX, CY)); save(OUT, "cleft_front", ft, FPS, (CX, CY))


SKULL = ("...#####...", "..#LLLll#..", ".#LLLllld#.", "#LLLllllld#", "#leelleeld#", "#eeeleeeld#", "#leelleedd#", ".#lleelld#.", "..#llldd#..", "..#eeee##..", "..#l#l#d#..", "...#.#.#...")
SK = {"#": INK, "L": WHITE, "l": PALE, "d": PINK, "e": DEEP}


def skull(f, x, y):
    X, Y = int(round(x)) - 5, int(round(y)) - 6
    for j, row in enumerate(SKULL):
        for i, ch in enumerate(row):
            if ch != ".": f.put((np.floor(f.x) == X + i) & (np.floor(f.y) == Y + j), SK[ch])


def reap():
    r = np.random.default_rng(59)
    W, H, cx, gy = 190, 176, 95.0, 160.0
    END = 0.9
    strands = [(2 * math.pi * i / 7, r.uniform(0.82, 1.08), r.uniform(0, 0.05), r.uniform(4.6, 7.6)) for i in range(7)]
    drops = [(r.uniform(-140, -40), r.uniform(150, 420), r.uniform(1.0, 2.4), r.uniform(0.25, 0.6)) for _ in range(40)]
    heads = [(0.02, 0.6, -1), (0.09, 2.6, 1), (0.16, 4.4, -1)]
    bk, ft = [], []
    for k in range(int(END * 60)):
        t = (k + 1) / FPS
        b, f = Frame(W, H), Frame(W, H)
        fade = max(0.0, (t - 0.3) / (END - 0.3))
        for a0, g, t0, w in strands:                       # ribbons of fire wound round him: the half behind goes to the back sheet
            head = 1 - (1 - min(1.0, max(0.0, t - t0) / 0.24)) ** 2
            tail = min(1.0, max(0.0, t - t0 - 0.2) / 0.5) ** 1.3
            n = 46
            P = []
            for j in range(n + 1):
                v = tail + (head - tail) * j / n
                q = a0 + 5.2 * v + 5.5 * t
                R = (31 - 13 * v) * g * (1 + 0.5 * fade)
                P.append((cx + R * math.cos(q), gy - 136 * v * g + 0.2 * R * math.sin(q), math.sin(q), j / n))
            if head - tail < 0.02: continue
            for col, m, e in ((INK, 1.3, 1.0),) + FIRE:
                for (x0, y0, s0, u0), (x1, y1, s1, u1) in zip(P, P[1:]):
                    ww = lambda u: w * m * math.sin(math.pi * min(1.0, max(0.0, u)) ** 0.8) * (1 - 0.6 * fade) + 0.2
                    if u1 < 1 - e: continue
                    if s0 < 0 and col == WHITE: continue
                    (b if s0 < 0 else f).line(x0, y0, x1, y1, ww(u0), ww(u1), col)
        for i, (a, v, z, life) in enumerate(drops):
            if t > life: continue
            q = math.radians(a); g = f if i % 2 else b
            p = lambda s: (cx + v * s * (1 - 0.5 * s) * math.cos(q), gy + v * s * (1 - 0.5 * s) * math.sin(q) + 260 * s * s)
            (x1, y1), (x0, y0) = p(t), p(max(0.0, t - 0.03))
            if y1 < gy: g.line(x1, y1, x0, y0, z * (1 - 0.5 * t / life) + 0.5, 0.5, WHITE if t < 0.06 else PINK if t < life * 0.5 else MAG)
        for t0, a0, sg in heads:
            u = (t - t0) / 0.62
            if 0 < u < 1 and not (u > 0.75 and k % 2):
                at = lambda c: (cx + 30 * math.sin(a0 + 4.4 * c) * (1 + 0.4 * c), gy - 14 - 132 * (1 - (1 - c) ** 1.7))
                for col, m, e in ((INK, 1.25, 1.0),) + FIRE[:4]:
                    for j in range(10):
                        c = u - 0.025 * j
                        if c > 0: x, y = at(c); f.disc(x, y + 2, max(0.3, 5.2 * m * (1 - j / 10)), col)
                skull(f, *at(u))
        for g in (b, f): g.put(g.y > gy + 9, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "reap_back", bk, FPS, (cx, gy)); save(OUT, "reap_front", ft, FPS, (cx, gy))


if __name__ == "__main__":
    todo = sys.argv[2:] or ["wing_gust", "wing_skim", "cleft", "reap"]
    for n in todo: globals()[n]()
