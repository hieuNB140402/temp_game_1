"""The feather attacks' effects: python -I feathers.py <out dir>   (out: assets/sprites/vfx/enemy_skullbeak)
  feather_dart   one thrown plume flying left, its quill glowing, air lines behind it (loop)
  wing_arc       the crescent a wing leaves: sweeps counter-clockwise from under the body out to the left (0.33 s); drawn round its pivot
  wing_arc_down  the front wing's: from the right, down under it and out to the left
  feather_hit    plumes strike: red cuts fanned open, a pale core, splinters and torn plumes (0.4 s)
  lift_gust      the downbeat of a take-off: air driven down and rolled out along the stones, grit in it (0.5 s)
  dive_streak    the plunge's wake: speed lines drawn in from the upper right to the pivot (the beak), then gone (0.4 s)
  dive_impact    the beak runs the hero through along the same line: a long red spike, a star, a shock ring, splinters and plumes (0.6 s)
  ground_crack   the stones split under the blow, chips and dust (0.9 s)
  feather_stuck  three plumes quivering in the stones, then gone (0.9 s)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import (BLOOD, EMBER, HOT, INK, MIST, PALE, ROSE, SLATE, STEEL, WINE, Frame, save)  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 30.0


def feather_dart() -> None:
    fr = []
    for k in range(4):
        f = Frame(52, 13)
        for q, (dy, x0, L) in enumerate([(-3.0, 24, 22), (0.0, 26, 25), (3.0, 25, 18)]):
            L2 = L - (k * 5 + q * 7) % 9
            f.line(x0, 6.5 + dy, x0 + L2, 6.5 + dy, 1.6 if q == 1 else 1.0, 0.6, MIST if q == 1 else STEEL)
        f.feather(14, 6.5, 180, 25, 7.0, True, curve=0.8 if k % 2 else 0.4)
        f.put((f.x < 5) & (np.abs(f.y - 6.5) < 0.6) & (f.x > 1), HOT)
        fr.append(f)
    save(OUT, "feather_dart", fr, FPS, (12, 6.5), True)


def arc(name: str, a0: float, a1: float, r: float, squash: float, n: int = 11) -> None:
    """A crescent swept from a0 to a1 (deg, 90 = down) round the pivot: a bright front, feather-ragged streaks behind it."""
    rg = np.random.default_rng(9)
    rag = rg.uniform(0, 1, 64)
    S = int(r * 2 + 12)
    fr = []
    for k in range(n):
        f = Frame(S, S)
        head = min(1.0, (k + 1) / 4.0)
        tail = max(0.0, (k - 2.0) / (n - 2.0)) ** 0.9
        dx, dy = f.x - S / 2, (f.y - S / 2) / squash
        rr = np.hypot(dx, dy)
        an = np.degrees(np.arctan2(dy, dx))
        u = ((an - a0 + 720 * (1 if a1 > a0 else -1)) % 360 if a1 > a0 else -((a0 - an) % 360)) / (a1 - a0)
        on = (u >= tail) & (u <= head)
        w = np.clip((u - tail) / max(1e-6, head - tail), 0, 1)
        band = ((r - rr) / 1.0)
        thick = 2 + 17 * w * (1 - tail * 0.75)
        lane = np.floor(band / 2.0).astype(int) % 64
        ragged = u > tail + (head - tail) * rag[lane] * 0.55
        torn = (rag[(lane * 7 + np.floor(u * 11).astype(int) * 13) % 64] < 0.34) & (w < 0.8) & (band > 3)   # gaps between the plumes
        ragged &= ~torn
        m = on & (band >= 0) & (band <= thick) & ragged
        f.put(on & (band >= -1.2) & (band <= thick + 1.2) & ragged, INK)
        f.put(m, SLATE)
        f.put(m & (band < thick * 0.62), STEEL)
        f.put(m & (band < thick * 0.3), MIST)
        f.put(m & (band < 2.0) & (w > 0.35), PALE)
        f.put(m & (band > thick * 0.8), ROSE)
        fr.append(f)
    save(OUT, name, fr, FPS, (S / 2, S / 2))


def feather_hit() -> None:
    r = np.random.default_rng(21)
    cuts = [(-24, 1.0), (4, 1.15), (31, 0.9)]
    sp = [(r.uniform(120, 260), r.uniform(60, 170), r.integers(1, 4)) for _ in range(16)]
    pl = [(r.uniform(100, 280), r.uniform(50, 110), r.uniform(0, 360), r.uniform(-500, 500)) for _ in range(5)]
    fr = []
    for k in range(13):
        f, t = Frame(88, 80), k / FPS
        for a, v, a0, w in pl:
            if t > 0.3 and k % 2: continue
            d = v * t * (1.1 - t)
            f.feather(50 + d * math.cos(math.radians(a)), 40 + d * math.sin(math.radians(a)) + 90 * t * t, a0 + w * t, 13, 4.8)
        for q, (a, g) in enumerate(cuts):   # the plumes tear through from right to left
            j = k - q * 0.7
            if j < 0 or j > 6.5: continue
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            L = 34 * g
            x1, x0 = L * (1 - 2 * min(1, (j + 1) / 2.0)), L * (1 - 2 * max(0, (j - 2.2) / 4.4) ** 0.8)
            for col, wd in ((INK, 7.4), (BLOOD, 5.4), (EMBER, 3.4), (PALE, 1.4)):
                xm, wd = (x0 + x1) / 2, wd * (1 - max(0, j - 2) / 5)
                f.line(44 + xm * c, 40 + xm * s, 44 + x0 * c, 40 + x0 * s, wd, 0.4, col)
                f.line(44 + xm * c, 40 + xm * s, 44 + x1 * c, 40 + x1 * s, wd, 0.4, col)
        if k < 4: f.cross(44, 40, [9, 15, 11, 6][k], HOT if k < 2 else EMBER)
        if k < 3: f.cross(44, 40, [5, 8, 5][k], PALE)
        for a, v, z in sp:
            if t > 0.12 + v / 600: continue
            d = 8 + v * t * 1.5
            f.put((np.abs(f.x - 44 - d * math.cos(math.radians(a))) < z / 2 + .05) & (np.abs(f.y - 40 - d * math.sin(math.radians(a)) - 120 * t * t) < z / 2 + .05), EMBER if z > 1 else HOT)
        fr.append(f)
    save(OUT, "feather_hit", fr, FPS, (44, 40))


def feather_stuck() -> None:
    fr = []
    for k in range(27):
        f, t = Frame(64, 34), k / FPS
        for x, tilt, L, t0 in ((14, 118, 21, 0.0), (31, 104, 24, 0.04), (47, 126, 19, 0.08)):
            u = t - t0
            if u < 0 or (t > 0.7 and k % 2): continue
            q = tilt + 13 * math.exp(-6 * u) * math.sin(48 * u)
            f.feather(x - L * 0.42 * math.cos(math.radians(q)), 30 - L * 0.42 * math.sin(math.radians(q)), q, L, 6.0, t < 0.12)
            f.put(f.y > 30.0, (0, 0, 0), 0)
            if u < 0.2:
                for sgn in (-1, 1): f.put((np.abs(f.x - x - sgn * (3 + 34 * u)) < 1.1) & (np.abs(f.y - 28 + 26 * u * (1 - 4 * u)) < 1.1), STEEL)
        fr.append(f)
    save(OUT, "feather_stuck", fr, FPS, (32, 30))


feather_dart()
arc("wing_arc", 75, 205, 56, 0.92)
arc("wing_arc_down", 5, 172, 62, 0.95)
feather_hit()
feather_stuck()


def lift_gust() -> None:
    fr = []
    for k in range(15):
        f, t = Frame(150, 60), (k + 1) / 15
        for q in range(9):   # the air driven down
            x = 75 + (q - 4) * 11
            y0, y1 = 2 + 60 * max(0.0, t * 1.7 - 0.45), 2 + 60 * min(0.9, t * 2.2) - abs(q - 4) * 2
            if y1 > y0 and t < 0.6: f.line(x, y0, x + (q - 4) * 1.5, y1, 0.8, 1.8, MIST if q % 2 else STEEL)
        if t > 0.22:   # rolled out along the ground
            u = (t - 0.22) / 0.78
            for sg in (-1, 1):
                for q in range(4):
                    d, R = 10 + (58 - q * 9) * (1 - (1 - u) ** 2), (7.5 - q) * (1 - u ** 1.6) + 0.5
                    if R > 1:
                        f.disc(75 + sg * d, 54 - R * 0.55, R + 1, INK, 0.7)
                        f.disc(75 + sg * d, 54 - R * 0.55, R, SLATE, 0.7)
                        f.disc(75 + sg * d - sg * 0.8, 53.2 - R * 0.7, R * 0.6, STEEL, 0.7)
                for q in range(6):
                    d, h = (20 + q * 9) * u * 1.6 + 6, math.sin(math.pi * min(1, u * 1.2)) * (6 + (q * 37 % 13))
                    if u < 0.8: f.put((np.abs(f.x - 75 - sg * d) < 1.1) & (np.abs(f.y - 53 + h) < 1.1), MIST)
        f.put(f.y > 57, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "lift_gust", fr, FPS, (75, 55))


C45, S45 = math.cos(math.radians(45)), math.sin(math.radians(45))   # the plunge comes from the upper right


def dive_streak() -> None:
    r = np.random.default_rng(4)
    ln = [(o, r.uniform(0, 0.25), r.uniform(0.55, 1.0), r.choice([1.7, 2.2, 3.0])) for o in np.linspace(-21, 21, 11)]
    fr = []
    for k in range(12):
        f, t = Frame(150, 150), k / 11
        for o, d0, ln_, w in ln:
            a = 196 * (1 - min(1.0, max(0.0, t * 2.8 - d0)))          # the front end runs in to the beak
            b = 196 * ln_ * (1 - max(0.0, t * 1.5 - 0.45) / 1.05) ** 1.5   # the far end follows
            if b - a < 3: continue
            taper = 1 - 0.55 * abs(o) / 21
            a = max(a, 14 + abs(o) * 1.6)
            ox, oy = 12 + o * S45, 138 + o * C45
            for col, g in ((INK, 2.0), (STEEL if abs(o) > 8 else MIST, 0.0), (PALE, -1.4)):
                if w + g > 0.5 and (g >= 0 or abs(o) < 9): f.line(ox + a * C45, oy - a * S45, ox + b * C45, oy - b * S45, (w + g) * taper, 0.5, col)
            if abs(o) > 15: f.line(ox + a * C45, oy - a * S45, ox + (a + (b - a) * 0.5) * C45, oy - (a + (b - a) * 0.5) * S45, 1.0, 0.5, ROSE)
        fr.append(f)
    save(OUT, "dive_streak", fr, FPS, (12, 138))


def dive_impact() -> None:
    r = np.random.default_rng(31)
    sp = [(r.uniform(95, 255), r.uniform(90, 300), int(r.integers(1, 4))) for _ in range(26)]
    pl = [(r.uniform(-120, 60), r.uniform(60, 150), r.uniform(0, 360), r.uniform(-500, 500)) for _ in range(9)]
    fr = []
    for k in range(18):
        f, t = Frame(150, 130), k / FPS
        cx, cy = 75.0, 62.0
        if 1 <= k < 9:   # the shock ring, square to the blow
            R, th = 14 + 46 * (1 - (1 - k / 9) ** 2), 6.5 * (1 - k / 9)
            u, v = (f.x - cx) * C45 - (f.y - cy) * S45, (f.x - cx) * S45 + (f.y - cy) * C45
            rr = np.hypot(u / 0.42, v)
            for col, g in ((INK, 1.4), (BLOOD, 0.0), (EMBER, -1.6)):
                if th + g > 0.6: f.put(np.abs(rr - R) < (th + g) / 2, col)
        for a, v, a0, w in pl:
            if t > 0.4 and k % 2: continue
            d = v * t * (1.2 - t)
            f.feather(cx + d * math.cos(math.radians(a)), cy + d * math.sin(math.radians(a)) + 110 * t * t, a0 + w * t, 16, 5.4)
        if k < 9:   # the spike, straight through along the plunge
            g = 1 - max(0, k - 2) / 7
            L0, L1 = 62 * (1 - max(0, k - 3) / 6) + 4, 58 * min(1, (k + 1) / 2)
            for col, wd in ((INK, 15), (BLOOD, 12), (EMBER, 8), (HOT, 4.6), (PALE, 2.2)):
                f.line(cx, cy, cx + L0 * C45, cy - L0 * S45, wd * g, 0.5, col)
                f.line(cx, cy, cx - L1 * C45, cy + L1 * S45, wd * g, 0.5, col)
            for a in (18, -66, 160, 250):
                L = 30 * g
                for col, wd in ((INK, 6), (EMBER, 4), (PALE, 1.6)): f.line(cx, cy, cx + L * math.cos(math.radians(a)), cy + L * math.sin(math.radians(a)), wd * g, 0.4, col)
        if k < 4: f.disc(cx, cy, [9, 13, 9, 5][k], PALE); f.disc(cx, cy, [5, 8, 4, 0][k], (255, 255, 255))
        for a, v, z in sp:
            if t > 0.16 + v / 900: continue
            d = 10 + v * t * 1.35
            f.put((np.abs(f.x - cx - d * math.cos(math.radians(a))) < z / 2 + .05) & (np.abs(f.y - cy - d * math.sin(math.radians(a)) - 160 * t * t) < z / 2 + .05), EMBER if z > 1 else HOT)
        fr.append(f)
    save(OUT, "dive_impact", fr, FPS, (75, 62))


def ground_crack() -> None:
    r = np.random.default_rng(8)
    cr = []
    for a, L in ((-6, 44), (14, 36), (172, 47), (193, 34), (150, 25), (38, 24)):
        pts, x, y = [(60.0, 22.0)], 60.0, 22.0
        for _ in range(5):
            b = math.radians(a + r.uniform(-30, 30))
            x, y = x + L / 5 * math.cos(b), y + L / 5 * math.sin(b) * 0.42
            pts.append((x, y))
        cr.append(pts)
    ch = [(r.uniform(-90, 90), r.uniform(60, 135), int(r.integers(1, 4))) for _ in range(18)]
    fr = []
    for k in range(27):
        f, t = Frame(120, 44), k / FPS
        grow, gone = min(1.0, (k + 1) / 4), max(0.0, (t - 0.55) / 0.35)
        for pts in cr:
            n = max(1, int(round(5 * grow)))
            for q in range(n):
                if q / 5 > 1 - gone: break
                (x0, y0), (x1, y1) = pts[q], pts[q + 1]
                w = 3.4 * (1 - q / 5.5)
                f.line(x0, y0 + 1.2, x1, y1 + 1.2, w + 0.6, w * 0.6, SLATE)
                f.line(x0, y0, x1, y1, w, w * 0.7, INK)
                if k < 9: f.line(x0, y0, x1, y1, w * 0.45, 0.6, EMBER if k < 5 else BLOOD)
        for vx, vy, z in ch:
            x, y = 60 + vx * t, 21 - vy * t + 260 * t * t
            if y < 24 and t < 0.62:
                f.put((np.abs(f.x - x) < z / 2 + 1.05) & (np.abs(f.y - y) < z / 2 + 1.05), INK)
                f.put((np.abs(f.x - x) < z / 2 + .05) & (np.abs(f.y - y) < z / 2 + .05), STEEL)
        fr.append(f)
    save(OUT, "ground_crack", fr, FPS, (60, 22))


for fn in (lift_gust, dive_streak, dive_impact, ground_crack): fn()
