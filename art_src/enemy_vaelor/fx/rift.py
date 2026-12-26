"""Void Wave's effects with depth: everything stands on the tilted floor and is split where the hero stands (_back is drawn behind him, _front over him).
  abyssal_fissure                    a chasm torn open to the left: far wall, lava on its bed, broken slabs tipped up along both lips (1.0 s)
  abyssal_swell_<s|l>_<back|front>   the floor under the hero heaves up in blocks inside a burning seal, light in the gaps (0.45 s; the tell)
  abyssal_spike_<s|l>_<back|front>   two beats: the floor breaks and short rocks close round his feet (the first STRIKE s, from the impact), then, at frame
                                     STRIKE x 60 (VaelorRiftFx.STRIKE_FRAME: the moment the game settles the hit), the tall three-sided rocks run him through
Usage: python -I rift.py <assets/sprites/vfx/enemy_vaelor>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import Frame, save  # noqa: E402

FPS, TILT = 60.0, 0.32                     # the floor's circles are this flat
OUT = Path(sys.argv[1])
STRIKE = 0.25
INK, WINE, BLOOD, RED = (11, 7, 14), (54, 9, 18), (105, 14, 26), (219, 44, 42)
ORANGE, GOLD, WHITE = (255, 138, 42), (255, 198, 74), (255, 242, 192)
DARK, VIOLET, LILAC = (44, 14, 70), (98, 36, 142), (178, 104, 214)
FLOOR = [(112, 122, 132), (92, 101, 111), (74, 82, 92)]
SIDE, SIDE2 = (46, 50, 60), (30, 31, 40)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32.0
FRONT = [0.0, 20.0, 55.0, 80.0, 115.0, 143.0]      # how far the fissure has run after 0, 83, 166 ... ms (VaelorRiftFx.gd)
# light, middle and shadow side of a rock: the far ones sink into violet haze, the near ones are clear
TONES = {"far": ((74, 60, 84), (50, 40, 60), (29, 23, 38)), "mid": ((132, 112, 108), (86, 71, 76), (43, 35, 44)), "near": ((160, 138, 126), (106, 88, 88), (54, 43, 51))}


def dither(f: Frame) -> np.ndarray:
    h, w = f.x.shape
    return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


def ease(u: float, p: float = 2.4) -> float: return 1 - (1 - max(0.0, min(1.0, u))) ** p


def slab(f: Frame, x: float, y: float, w: float, d: float, h: float, lean: float, hot: float, tone: int = 0) -> None:
    """A broken floor plate standing out of the ground at (x, y): its top (w wide, d deep), its thickness h below, tipped by lean."""
    top = y - h
    for k in range(int(round(h)), 0, -1):                      # the side, lit red from below
        m = (abs(f.x - x - lean * (h - k) * -1) < w / 2 - 0.4) & (abs(f.y - (y - h + d / 2 + k)) < 0.6)
        f.put(m, (RED if hot > 0.5 else BLOOD) if k > h - 1.6 and hot > 0.15 else SIDE if k < h * 0.55 else SIDE2)
    skew = (f.x - x) * lean * 0.35
    m = (abs(f.x - x - (f.y - top) * 0.7) < w / 2) & (abs(f.y - top - skew) < d / 2)
    f.put(m, FLOOR[tone])
    f.put(m & (f.y - top - skew < -d / 2 + 1.0), (150, 160, 168))
    f.put(m & (f.x - x - (f.y - top) * 0.7 > w / 2 - 1.2), FLOOR[2])


def fissure() -> None:
    r = np.random.default_rng(11)
    W, H, px, py = 160, 52, 152.0, 32.0
    y, mid, gap_f, gap_n = 0.0, [], [], []
    a = b = 3.0
    for i in range(148):
        if i % 6 == 0: goal = r.uniform(-3.0, 3.0)
        if i % 4 == 0: a = r.uniform(5.5, 9.5)
        if i % 5 == 0: b = r.uniform(3.2, 5.4)
        y += (goal - y) * 0.3
        mid.append(y); gap_f.append(a); gap_n.append(b)
    strata = r.uniform(0, 1, (148, 14))
    slabs = sorted([(int(i + r.uniform(-3, 3)), s, r.uniform(6, 13), r.uniform(2.4, 4.0), r.uniform(3.5, 8.0) * (1.0 if s < 0 else 0.6), r.uniform(-0.5, 0.5), int(r.integers(0, 3)))
                    for s in (-1, 1) for i in range(10, 140, 17)], key=lambda q: q[1])
    grit = [(r.uniform(4, 140), r.uniform(-20, 20), r.uniform(40, 105), r.uniform(0.25, 0.5), r.uniform(1.0, 2.6)) for _ in range(46)]
    mist = [(r.uniform(6, 138), r.uniform(0, 6.28), r.uniform(7, 15), r.uniform(0.0, 0.2)) for _ in range(20)]
    fr = []
    for k in range(60):
        f, t = Frame(W, H), (k + 1) / FPS
        d = dither(f)
        when = lambda i: float(np.interp(i, FRONT, [q * 0.083 for q in range(6)]))
        front, gone = float(np.interp(t / 0.083, range(6), FRONT)), max(0.0, (t - 0.68) / 0.3)
        glow = Frame(W, H)
        for i in range(int(front)):
            x = int(px - i)
            if x < 0: break
            age, taper = t - when(i), min(1.0, (front - i) / 22.0) * min(1.0, (i + 5) / 12.0)
            o = ease(age / 0.12) * taper * (1 - 0.55 * gone)
            c = py + mid[i]
            y0, y1 = c - gap_f[i] * o, c + gap_n[i] * o
            cool = max(0.0, min(1.0, (age - 0.1) / 0.6))
            spill = (3 + 8 * (1 - cool)) * taper                # its light on the floor
            for yy in range(int(y0 - spill), int(y1 + spill * 0.8) + 1):
                if 0 <= yy < H and d[yy, x] < 0.52 * (1 - (max(y0 - yy, yy - y1, 0) / (spill + 0.1))) * (1 - gone): f.a[yy, x] = (*(RED if cool < 0.4 else BLOOD), 255)
            wall = (y1 - y0) * 0.52
            for yy in range(int(round(y0)), int(round(y1)) + 1):
                if not 0 <= yy < H or d[yy, x] < gone * 1.2 - 0.12: continue
                q = yy - y0
                if q < 1.0: col = (150, 160, 168)                # the far lip catches the light
                elif q < wall:
                    v, n = q / wall, strata[i, min(13, int(q))]
                    col = (SIDE if n > 0.35 else SIDE2) if v < 0.45 else (BLOOD if n > 0.4 else WINE) if v < 0.8 else RED
                else:
                    v = (yy - y0 - wall) / max(1.0, y1 - y0 - wall)
                    hot = (WHITE, GOLD, ORANGE) if age < 0.09 else (GOLD, ORANGE, RED) if cool < 0.35 else (ORANGE, RED, BLOOD) if cool < 0.8 else (RED, BLOOD, WINE)
                    n = strata[(i + int(t * 40)) % 148, 3]
                    col = hot[0] if 0.2 < v < 0.65 and n > 0.3 else hot[1] if v < 0.8 else hot[2]
                    if yy >= int(round(y1)): col = INK           # the near lip hides the bed
                f.a[yy, x] = (*col, 255)
            yy = int(round(y1)) + 1
            if o > 0.5 and yy < H and d[yy, x] > gone: f.a[yy, x] = (*FLOOR[0], 255)
        for i, s, w, dp, h, lean, tone in slabs:
            age = t - when(i)
            if age <= 0 or i > front - 4: continue
            up = ease(age / 0.1) * (1 + 0.25 * math.sin(min(age, 0.3) * 24) * math.exp(-age * 12)) * max(0.0, 1 - 1.4 * gone)
            if up < 0.12: continue
            slab(f, px - i, py + mid[i] + (-gap_f[i] - 1.0 if s < 0 else gap_n[i] + 3.0), w, dp, h * up, lean, 1 - age * 1.6, tone)
        for i, ph, h, dl in mist:                                # void haze out of the depth
            age = t - when(i) - dl
            if age < 0: continue
            u = age / 0.55
            if u > 1: continue
            x, yy, rad = px - i + 3 * math.sin(ph + age * 8), py + mid[int(i)] - 2 - h * u, 3.4 * math.sin(math.pi * min(1.0, u + 0.12))
            m = ((f.x - x) / 1.5) ** 2 + (f.y - yy) ** 2 < rad * rad
            f.put(m & (d > 0.35 + 0.6 * u), DARK)
            f.put(m & (d > 0.7 + 0.25 * u) & (f.y < yy), VIOLET)
        for i, vx, vy, life, z in grit:
            q = t - when(i)
            if 0 < q < life and i < front:
                x, yy = px - i + vx * q, py - 3 - vy * q + 260 * q * q
                f.put((abs(f.x - x) < z / 2) & (abs(f.y - yy) < z / 2), GOLD if q < 0.07 else FLOOR[1] if z > 1.8 else ORANGE)
        fr.append(f)
    save(OUT, "abyssal_fissure", fr, FPS, (px, py))


def polar(f: Frame, cx: float, cy: float) -> tuple:
    fx, fy = f.x - cx, (f.y - cy) / TILT
    return np.hypot(fx, fy), np.arctan2(fy, fx)


def seal(f: Frame, m: np.ndarray, d, cx: float, cy: float, rx: float, rot: float, heat: float, keep: float) -> None:
    """The burning seal round the spot: two rings, marks and wedges between them, turning slowly. heat 0..1 colours it, keep 1..0 breaks it up."""
    rad, th = polar(f, cx, cy)
    m = m & (d < keep * 1.15)
    q = (th + rot) / 6.2832 * 16
    a, k = q % 1.0, np.floor(q).astype(int) % 16
    dim, mid, hot = (DARK, VIOLET, LILAC) if heat < 0.35 else (BLOOD, RED, ORANGE) if heat < 0.7 else (RED, ORANGE, WHITE)
    f.put(m & (rad > rx * 1.0) & (rad < rx * 1.34) & (d < 0.24), dim)                    # its glow on the stones
    line = 0.75 + 1.15 * abs(np.sin(th))                                                # a line lying on the floor is as thin near us as at the sides
    f.put(m & (abs(rad - rx * 1.31) < line), mid)
    f.put(m & (abs(rad - rx * 1.05) < line * 0.8), dim)
    band = m & (rad > rx * 1.1) & (rad < rx * 1.27)
    f.put(band & (k % 2 == 0) & (abs(a - 0.5) < 0.16), hot)                              # a mark between two wedges
    f.put(band & (k % 2 == 1) & (abs(a - 0.5) < 0.46 * (rad / rx - 1.08) / 0.2), mid)
    f.put(m & (abs(rad - rx * 1.31) < line) & (k % 4 == 1), hot)


def swell(tag: str, rx: float, seed: int) -> None:
    r = np.random.default_rng(seed)
    W, H = int(rx * 2.7 + 14), int(rx * TILT * 2.7 + rx * 0.62 + 16)
    cx, cy = W / 2.0, H - rx * TILT * 1.3 - 5.0
    pts = [(0.0, 0.0)] + [(math.cos(q) * rad, math.sin(q) * rad) for n, rad, o in ((5, 0.4, 0.2), (9, 0.8, 0.5)) for q in [6.283 * (j + o + r.uniform(-0.18, 0.18)) / n for j in range(n)]]
    P = np.array(pts) * rx
    jig, amp, tone, crack = r.uniform(0, 6.28, len(P)), r.uniform(0.6, 1.35, len(P)), r.integers(0, 3, len(P)), r.uniform(0, 3.14, len(P))
    grain = r.uniform(0, 1, (H + 40, W))
    pebbles = [(r.uniform(0, 6.283), r.uniform(0.2, 1.0), r.uniform(4, 13), r.uniform(0, 1), r.uniform(1.0, 2.4)) for _ in range(16)]
    beams = [(r.uniform(0, 6.283), r.uniform(0.15, 0.92), r.uniform(0.5, 1.0), r.uniform(0.25, 0.8)) for _ in range(15)]
    backs, fronts = [], []
    for k in range(27):
        B, F = Frame(W, H), Frame(W, H)
        u = (k + 1) / 27.0
        d = dither(B)
        fx, fy = B.x - cx, (B.y - cy) / TILT
        D = np.stack([np.hypot(fx - p[0], fy - p[1]) for p in P])
        order = np.sort(D, 0)
        cell, gap = D.argmin(0), order[1] - order[0]
        R = np.hypot(fx, fy)
        reach = rx * (0.4 + 0.6 * ease(u * 1.5, 1.8))
        inside = R < reach
        pulse = 0.5 + 0.5 * math.sin(u * 26 + u * u * 22)
        flow = np.sin(fx * 0.5 + k * 0.9) + np.sin(fy * 0.3 - k * 0.7)
        for f, half in ((B, B.y < cy), (F, B.y >= cy)):
            seal(f, half, d, cx, cy, rx, u * 0.9, u * 1.05, ease(u * 2.2))
            f.put(half & inside, BLOOD if u < 0.3 else RED if u < 0.7 else ORANGE)       # the lava moving in the gaps
            f.put(half & inside & (R < reach * 0.94) & (flow > 0.5 - 1.6 * u), RED if u < 0.3 else ORANGE if u < 0.7 else GOLD)
            f.put(half & inside & (R < reach * 0.9) & (flow > 1.5 - 1.7 * u) & (u > 0.35), GOLD if pulse < 0.5 and u < 0.88 else WHITE)
        for j in sorted(range(len(P)), key=lambda j: P[j][1]):
            rad = math.hypot(*P[j]) / rx
            if rad * rx > reach: continue
            f = B if P[j][1] < 0 or j == 0 else F
            h = max(0.0, (1.0 + 7.0 * u ** 1.6 * (1.2 - rad)) * amp[j] * (rx / 44 + 0.3) + 1.3 * u * math.sin(u * 60 + jig[j]))
            m = (cell == j) & (gap > 2.2 + 2.6 * u) & (R < reach * 0.97)
            if not m.any(): continue
            n = int(round(h))
            for q in range(n):                                   # its side: rock, then red-hot towards the lava
                f.put(np.roll(m, -q, 0), (GOLD if u > 0.8 else ORANGE if u > 0.45 else RED) if q == 0 else (RED if u > 0.5 else BLOOD) if q == 1 else BLOOD if q < 2 + 2 * u else SIDE2 if q < n - 1 else SIDE)
            s = np.roll(m, -n, 0)
            f.put(s, FLOOR[tone[j]])
            g = np.roll(grain[:H], -n, 0)
            f.put(s & (g > 0.9), FLOOR[(tone[j] + 1) % 3])
            ca, sa = math.cos(crack[j]), math.sin(crack[j])     # a crack across it that begins to glow
            lx, ly = fx - P[j][0], (B.y + n - cy) / TILT - P[j][1]
            f.put(s & (abs(lx * sa - ly * ca + 1.4 * np.sin((lx * ca + ly * sa) * 0.9)) < 1.0) & (lx * ca + ly * sa > rx * 0.02) & (j % 2 == 0), SIDE2 if u < 0.5 else BLOOD if u < 0.8 else ORANGE)
            f.put(s & ~np.roll(s, -1, 0), SIDE)                  # shadow under its near edge, light along the far and the left one
            f.put(s & ~np.roll(s, 1, 0), (168, 178, 186))
            f.put(s & ~np.roll(s, 1, 1), (138, 148, 157))
        for a, rr, wd, dl in beams:                              # light standing up out of the gaps
            if u < dl: continue
            v = (u - dl) / (1 - dl)
            x, y0, hh = cx + math.cos(a) * rr * rx, cy + math.sin(a) * rr * rx * TILT, (6 + rx * 0.62 * v) * wd
            f = B if math.sin(a) < 0 else F
            up = y0 - f.y
            z = np.clip(up / hh, 0, 1)
            on = (up > 0) & (up < hh) & (d > 0.25 + 0.75 * z)
            f.put(on & (abs(f.x - x) < 1.7), RED); f.put(on & (abs(f.x - x) < 0.8), GOLD if z.any() and v > 0.4 else ORANGE)
        for a, rr, hop, ph, z in pebbles:
            x, y0 = cx + math.cos(a) * rr * rx * 1.15, cy + math.sin(a) * rr * rx * 1.15 * TILT
            y1 = y0 - abs(math.sin(u * 17 + ph * 6)) * hop * u - 3 * u
            f = B if math.sin(a) < 0 else F
            x, y1, n = int(x), int(y1), 2 if z > 1.7 else 1        # a chip: lit on top, dark below
            if 1 <= y1 < H - 1 and 0 <= x < W - 2:
                f.a[y1, x:x + n] = (*((168, 178, 186) if ph > 0.3 else ORANGE), 255); f.a[y1 + 1, x:x + n] = (*SIDE2, 255)
        backs.append(B); fronts.append(F)
    save(OUT, "abyssal_swell_%s_back" % tag, backs, FPS, (cx, cy))
    save(OUT, "abyssal_swell_%s_front" % tag, fronts, FPS, (cx, cy))


def make_dust(r, n: int, k0: float) -> list:
    return [(6.2832 * (j + r.uniform(-0.4, 0.4)) / n, r.uniform(0.86, 1.1), r.uniform(3.2, 6.4) * k0, r.uniform(0.3, 1.0), r.uniform(0, 6.28)) for j in range(n)]


def dust_ring(B: Frame, F: Frame, d, cx: float, cy: float, rad: float, u: float, puffs: list, warm: bool = True) -> None:
    """A wave of dust rolling outwards over the floor: a bright shock line ahead, round billows behind it (lit above, dark below), grit thrown over it."""
    if not 0 < u < 1: return
    R, th = polar(B, cx, cy)
    for f, m in ((B, B.y < cy), (F, B.y >= cy)):
        f.put(m & (abs(R - rad - 3) < 1.5 * (1 - u) + 0.4) & (d > u * 1.1 - 0.15), WHITE if u < 0.3 and warm else (190, 182, 176))
        f.put(m & (R < rad) & (R > rad - 9 * (1 - u)) & (d < 0.42 * (1 - u)), RED if warm else (120, 112, 116))
    for a, off, sz, hop, ph in sorted(puffs, key=lambda q: math.sin(q[0])):
        z = math.sin(a)
        f = B if z < 0 else F
        s = sz * (0.7 + 0.7 * u) * (1 + 0.28 * z)               # nearer billows are larger
        x, y = cx + math.cos(a) * rad * off, cy + z * rad * off * TILT - s * 0.55 - 5 * hop * math.sin(math.pi * min(1.0, u * 1.2))
        e = ((f.x - x) / 1.2) ** 2 + (f.y - y) ** 2
        keep = d > u * 1.25 - 0.3
        f.put((e < s * s) & keep, (62, 56, 66))
        f.put((e < s * s) & keep & ((f.x - x + s * 0.2) ** 2 + (f.y - y + s * 0.34) ** 2 < s * s * 0.72), (112, 105, 112))
        f.put((e < s * s) & keep & ((f.x - x + s * 0.32) ** 2 + (f.y - y + s * 0.5) ** 2 < s * s * 0.26), (176, 168, 166))
        if warm and u < 0.4: f.put((e < s * s) & keep & (f.y - y > s * 0.55), RED)
        gx, gy = cx + math.cos(a + 0.1) * rad * (off + 0.12), y - 16 * hop * u + 34 * u * u
        f.put((abs(f.x - gx) < 1.0) & (abs(f.y - gy) < 1.0) & (u < 0.8), FLOOR[0] if ph > 2 else (GOLD if warm else FLOOR[2]))


def scars(r, n: int, R: float) -> list:
    """Cracks running out over the floor from the hole: [[(x, z)] per crack]."""
    out = []
    for j in range(n):
        a, p, pts = 6.2832 * (j + r.uniform(-0.3, 0.3)) / n, R * 0.95, []
        for _ in range(int(r.uniform(16, 30))):
            pts.append((math.cos(a) * p, math.sin(a) * p)); p += R / 28 + 0.5; a += r.uniform(-0.09, 0.09)
        out.append(pts)
    return out


class Rock:
    def __init__(self, r, x, z, h, w, lean, delay, tone):
        self.x, self.z, self.h, self.w, self.lean, self.delay, self.tone = x, z, h, w, lean, delay, tone
        n = int(h // 5 + 3)
        self.out = r.uniform(-0.13, 0.13, (2, n)); self.ridge = r.uniform(-0.12, 0.12, (2, n)); self.vein = r.uniform(-0.3, 0.3, n)
        self.grain = np.kron(r.uniform(0, 1, (80, 60)), np.ones((3, 2)))
        self.fall = np.kron(r.uniform(0, 1, (80, 60)), np.ones((3, 3)))
        self.chips = [(r.uniform(0.15, 0.8), r.uniform(-0.6, 0.3)) for _ in range(int(h // 14) + 1)]

    def draw(self, f: Frame, d, cx: float, cy: float, t: float) -> None:
        q = t - self.delay - (0.0 if self.tone == "near" else STRIKE)
        if q <= 0: return
        g = ease(q / 0.06) * (1 + 0.06 * math.sin(max(0.0, q - 0.06) * 48) * math.exp(-max(0.0, q - 0.06) * 18))
        gone = max(0.0, (t - STRIKE - 0.34) / 0.26)
        if self.tone == "near" and t < STRIKE: g *= 0.62 + 0.03 * math.sin(t * 90 + self.x)
        g *= 1 - 0.3 * gone * gone
        gy = cy + self.z * TILT
        tip = gy - self.h * g
        up = gy - f.y
        s = np.clip((f.y - tip) / self.h, 0, 1)                  # 0 at the point, along the rock itself: its marks rise with it
        row = s * self.h / 5.0
        at = lambda a: a[np.clip(row.astype(int), 0, len(a) - 1)]
        lean = self.lean * (1 + 0.02 * math.sin(q * 60) * math.exp(-q * 9))
        mid = cx + self.x + lean * up
        half = self.w * np.maximum(s, 0.0) ** 0.72 * (1 + at(self.out[0])) + 0.7
        u = (f.x - mid) / np.maximum(half, 0.5)
        gx, gyy = np.clip(((f.x - mid) + 50).astype(int), 0, 119), np.clip((s * self.h).astype(int), 0, 239)
        body = (f.y > tip) & (up > -self.w * TILT * 0.5 * np.sqrt(np.clip(1 - u * u, 0, 1))) & (abs(u) < 1)
        body &= self.fall[gyy, gx] * 0.55 + s * 0.6 > gone * 1.25 - 0.1
        ring = np.zeros_like(body)
        ring[:, 1:] |= body[:, :-1]; ring[:, :-1] |= body[:, 1:]; ring[:-1] |= body[1:]
        f.put(ring & ~body & (up > -1), INK)
        L, M, S = TONES[self.tone]
        r1, r2 = -0.22 + at(self.ridge[0]) + 0.12 * (1 - s), 0.42 + at(self.ridge[1])
        n = self.grain[gyy, gx]
        f.put(body, M)
        f.put(body & (n > 0.8) & (u > r1), tuple(int(a * 0.55 + b * 0.45) for a, b in zip(L, M)))
        f.put(body & (u < r1), L)
        f.put(body & (u < r1) & (n < 0.24), M)
        f.put(body & (u > r2), S)
        f.put(body & (u > r2) & (n > 0.86), M)
        f.put(body & (abs(u - r1) * half < 0.6) & (n > 0.2), tuple(min(255, c + 46) for c in L))         # the front edge
        f.put(body & (u * half < -half + 1.3) & (n > 0.35), tuple(min(255, c + 26) for c in L))
        for c, off in self.chips:                                # ledges broken out of the face: a lit top, a shadow under it
            m = body & (abs(u - off) < 0.34)
            f.put(m & (abs(s * self.h - c * self.h) < 0.6), tuple(min(255, v + 34) for v in L))
            f.put(m & (abs(s * self.h - c * self.h - 1.3) < 0.8), S)
        heat = np.clip(1 - up / (self.h * (0.42 if q < 0.3 else 0.3)), 0, 1) * max(0.0, 1 - 0.8 * gone)     # the crater lights it from below
        far = self.tone == "far"
        f.put(body & (d < heat * 1.05) & (u > r1), BLOOD if far else RED if q < 0.4 else BLOOD)
        f.put(body & (d < heat * 1.3 - 0.62) & (u > r1 - 0.2), RED if far else ORANGE if q < 0.4 else RED)
        f.put(body & (d < heat * 1.6 - 1.15), GOLD if q < 0.18 else ORANGE if q < 0.4 else RED)
        if not far:                                              # lava in one crack, thin, under the edge
            v = r1 + 0.3 + at(self.vein)
            wd = (0.55 + 1.0 * s) * (self.w / 16.0) ** 0.5
            hot = (WHITE, GOLD) if q < 0.12 else (GOLD, ORANGE) if q < 0.34 else (ORANGE, RED) if q < 0.5 else (RED, BLOOD)
            m = body & (s > 0.16)
            f.put(m & (abs(u - v) * half < wd + 0.9), hot[1])
            f.put(m & (abs(u - v) * half < wd * 0.6), hot[0])


def spike(tag: str, k0: float, seed: int, tall: list) -> None:
    """tall: rocks (x, z, height, half width, lean, delay, tone): z < 0 stands behind the hero."""
    r = np.random.default_rng(seed)
    top = max(q[2] for q in tall)
    W, H = int(150 * k0 + 24), int(top + 34 * k0 + 16)
    cx, cy = W / 2.0, H - 28 * k0 - 5
    rocks = sorted([Rock(r, *q) for q in tall], key=lambda o: o.z)
    R = 28 * k0
    smoke = [(r.uniform(-1, 1), r.uniform(-1, 0.1), r.uniform(6, 13) * k0, r.uniform(26, 74) * k0, r.uniform(0.02, 0.2), r.uniform(-14, 14)) for _ in range(17)]
    plates = [(r.uniform(0, 6.283), r.uniform(0.5, 1.5), r.uniform(150, 330) * k0 ** 0.5, r.uniform(3, 8) * k0 ** 0.5, r.uniform(0.35, 0.62), r.uniform(0, 6)) for _ in range(20)]
    lips = [(6.283 * (j + r.uniform(-0.2, 0.2)) / 16, r.uniform(5, 10) * k0, r.uniform(3, 7) * k0, int(r.integers(0, 3))) for j in range(16)]
    rim = r.uniform(-0.12, 0.12, 24)
    puffs, cracks = make_dust(r, 30, k0), scars(r, 13, R)
    backs, fronts = [], []
    for k in range(54):
        B, F, t = Frame(W, H), Frame(W, H), (k + 1) / FPS
        b = max(0.0, t - STRIKE)
        d = dither(B)
        gone, op = max(0.0, (b - 0.4) / 0.25), 0.72 * ease(t / 0.06) + 0.28 * ease(b / 0.05)
        fx, fy = B.x - cx, (B.y - cy) / TILT
        rad, th = np.hypot(fx, fy), np.arctan2(fy, fx)
        far = B.y < cy
        for f, m in ((B, far), (F, ~far)):
            if b < 0.2: seal(f, m & (rad > R), d, cx, cy, R * (1.0 + 0.5 * ease(b / 0.2, 2.0)), 0.95 + t * 2.4, 1.0 if t < 0.1 or b > 0 else 0.6, 1 - b / 0.2)
            f.put(m & (rad < R * 1.9) & (d < 0.75 * (1 - rad / (R * 1.9)) * max(0.0, 1 - b / 0.5)), RED if b > 0.16 else ORANGE)      # light on the floor
        for n, pts in enumerate(cracks):                         # scars left in the floor, cooling
            m0 = int(len(pts) * min(1.0, 0.35 * ease(t / 0.1) + 0.8 * ease(b / 0.12)))
            for q, (x0, z0) in enumerate(pts[:m0]):
                x1, y1 = int(cx + x0), int(cy + z0 * TILT)
                if not (0 <= x1 < W and 0 <= y1 < H - 1) or d[y1, x1] < gone * 1.2 - 0.1: continue
                f = B if z0 < 0 else F
                f.a[y1, x1] = (*(GOLD if b < 0.12 and q < m0 * 0.6 else ORANGE if b < 0.24 else RED if b < 0.4 else BLOOD), 255)
                if q < m0 * 0.5: f.a[y1 + 1, x1] = (*INK, 255)
        for x, z, sz, rise, dl, vx in smoke:                     # smoke with a lit underside, all of it behind him
            q = (b - dl) / 0.55
            if not 0 < q < 1: continue
            x0, y0, s = cx + x * R * 1.1 + vx * q, cy + z * 8 * k0 - rise * ease(q, 1.7) - 4, sz * (0.55 + 0.6 * q)
            e = ((B.x - x0) ** 2 + (B.y - y0) ** 2) / (s * s)
            keep = (e < 1) & (d > q * 1.15 - 0.2)
            B.put(keep, DARK if z < -0.4 else (38, 28, 46))
            B.put(keep & ((B.x - x0 + s * 0.3) ** 2 + (B.y - y0 + s * 0.35) ** 2 < s * s * 0.36), VIOLET if q < 0.5 else DARK)
            B.put(keep & (B.y - y0 > s * 0.5) & (q < 0.45), BLOOD)
        edge = R * op * (1 + rim[((th + math.pi) / 6.2832 * 23.99).astype(int)])
        pit = (rad < edge) & (d > gone * 1.2 - 0.15)
        deep = (B.y - (cy - edge * TILT * np.sqrt(np.clip(1 - (fx / np.maximum(edge, 1)) ** 2, 0, 1))))      # px below the far lip
        wall = 6.0 * k0
        for f, m in ((B, pit & far), (F, pit & ~far & (rad > edge * 0.55))):
            f.put(m, ORANGE if b < 0.2 else RED if b < 0.45 else BLOOD)
            f.put(m & (rad < edge * 0.72), WHITE if t < 0.05 or 0 < b < 0.05 else GOLD if b < 0.2 else ORANGE if b < 0.4 else RED)
            f.put(m & far & (deep < wall), RED if b < 0.45 else BLOOD)
            f.put(m & far & (deep < wall * 0.7), SIDE2)
            f.put(m & far & (deep < wall * 0.45), SIDE)
            f.put(m & far & (deep < 1.1), (156, 166, 174))
            f.put(m & ~far & (rad > edge - 3.4), INK)
        up = (0.55 * ease(t / 0.08) + 0.45 * ease(b / 0.06)) * max(0.0, 1 - 1.3 * gone)
        for a, w, h, tone in sorted(lips, key=lambda q: math.sin(q[0])):      # the floor's edge tipped up round the hole
            z = math.sin(a)
            if up > 0.1 and z < 0: slab(B, cx + math.cos(a) * R * 1.08, cy + z * R * 1.08 * TILT + 1, w, 2.6, h * up, math.cos(a) * 0.5, 1 - b * 1.8, tone)
        for o in rocks: o.draw(B if o.z < 0 else F, d, cx, cy, t)
        for a, w, h, tone in sorted(lips, key=lambda q: math.sin(q[0])):
            z = math.sin(a)
            if up > 0.1 and z >= 0: slab(F, cx + math.cos(a) * R * 1.08, cy + z * R * 1.08 * TILT + 2, w, 3.0, h * 0.7 * up, math.cos(a) * 0.5, 1 - b * 1.8, tone)
        for a, v, vy, z, life, spin in plates:                   # blocks of the floor thrown up, growing as they come nearer
            if b <= 0 or b > life: continue
            zz = math.sin(a) * v
            x0, y0 = cx + math.cos(a) * (R * 0.8 + v * 66 * k0 * b / 0.5), cy + zz * (R * 0.8 + 40 * k0 * b / 0.5) * TILT - vy * b + 520 * b * b
            s = z * (1 + 0.55 * zz) * (1 - 0.3 * b / life)
            if s < 1.2: continue
            f, turn = (B if zz < 0 else F), spin + b * (9 if spin > 3 else -9)
            ca, sa = math.cos(turn), math.sin(turn)
            px, py = f.x - x0, f.y - y0
            a1, bb = px * ca + py * sa, -px * sa + py * ca       # a tumbling splinter: a wedge with a lit face, a dark face and an edge
            wedge = (abs(a1) < s * 0.72) & (abs(bb) < s * 0.36 * (1.1 - a1 / (s * 0.9)))
            ring = np.zeros_like(wedge)
            ring[:, 1:] |= wedge[:, :-1]; ring[:, :-1] |= wedge[:, 1:]; ring[1:] |= wedge[:-1]; ring[:-1] |= wedge[1:]
            f.put(ring & ~wedge, INK)
            f.put(wedge, SIDE if zz < 0 else FLOOR[2])
            f.put(wedge & (py + px * 0.4 < 0), FLOOR[2] if zz < 0 else FLOOR[0])
            f.put(wedge & (py > s * 0.2) & (b < 0.3), RED)
        dust_ring(B, F, d, cx, cy, 26 * k0 + 44 * k0 * ease(b / 0.45, 2.0), b / 0.45, puffs)
        backs.append(B); fronts.append(F)
    save(OUT, "abyssal_spike_%s_back" % tag, backs, FPS, (cx, cy))
    save(OUT, "abyssal_spike_%s_front" % tag, fronts, FPS, (cx, cy))


if __name__ == "__main__":
    if "--old" not in sys.argv: sys.exit("replaced by pull.py (Task 20.182); --old draws the old sheets anyway")
    fissure()
    swell("s", 23.0, 3); swell("l", 31.0, 8)
    # the "mid" rocks before him (z > 0) go through him: from his feet up across the chest
    spike("s", 0.8, 5, [(-12, -22, 58, 9.5, -0.12, 0.02, "far"), (13, -20, 70, 10.5, 0.12, 0.0, "far"), (15, 5, 62, 10.5, -0.2, 0.0, "mid"),
                        (-19, 9, 24, 6.5, -0.2, 0.03, "near"), (20, 13, 27, 7, 0.2, 0.02, "near"), (-6, 24, 18, 6.5, -0.08, 0.045, "near"), (8, 26, 15, 6, 0.1, 0.0, "near")])
    spike("l", 1.06, 9, [(-18, -28, 78, 12, -0.15, 0.02, "far"), (21, -27, 92, 13, 0.14, 0.01, "far"), (0, -30, 126, 17, 0.0, 0.0, "far"), (20, 4, 100, 15, -0.2, 0.0, "mid"), (-17, 7, 70, 10.5, 0.17, 0.03, "mid"),
                         (-26, 12, 33, 8.5, -0.2, 0.035, "near"), (27, 15, 38, 9, 0.2, 0.025, "near"), (-9, 28, 23, 7.5, -0.12, 0.05, "near"), (11, 30, 25, 8, 0.1, 0.01, "near")])
