"""Moontide, one cell = one art px: python -I moontide.py <source dir> <out dir> [names]     T = 0 is 1.2 s before the first hit; hits at 1.2, 1.88, 3.3
  moon_big    the dead moon comes up behind him, streaming water; in the silence its light goes out from both ends of the rim, then it burns once and runs down into the sea (30 fps; pivot = his feet)
  moon_sea    the sea comes in over the whole floor, swells, goes flat as glass with the moon in it, and is dragged back into the wall (30 fps; pivot = hero_home; the sheet is as wide as the screen)
  moon_wall   the wall of water: it rises at his side, crosses the floor, hangs over the hero and breaks (60 fps; pivot = hero_home; its first picture is 0.55 s before the third hit)"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import fxkit as fk  # noqa: E402
import tide_wave as tw  # noqa: E402
from tide_states import ABYSS, FOAM, INK, MOON, SURGE, TIDE, grain  # noqa: E402

OUT = Path(sys.argv[2]); TAU = 2 * math.pi
sm = lambda a, b, t: float(np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1)))


def big() -> None:
    W, H, PX, PY, R = 104, 122, 52.0, 118.0, 29.0; fr = []; rng = np.random.default_rng(8); seas = [(rng.uniform(-19, 19), rng.uniform(-19, 19), rng.uniform(2.5, 7.5)) for _ in range(9)]; END = 4.0
    for k in range(int(END * 30)):
        f, T = fk.Frame(W, H), k / 30; up = 1 - (1 - min(1.0, T / 0.95)) ** 2.4; cx, cy = PX + 1.0, PY + 30 - (30 + 66) * up + 0.8 * math.sin(T * 2.2); gone = max(0.0, (T - 3.25) / 0.7); dx, dy = f.x - cx, f.y - cy; rad = np.hypot(dx, dy); ang = np.arctan2(dy, dx); lit = 1 - sm(1.95, 2.45, T); burn = sm(2.8, 2.95, T); TT = k // 2 * 2 / 30
        L = 9.0 * min(1.0, T / 0.9) * (0.25 + 0.75 * max(lit, burn)) * (1 - gone) + 7 * burn * (1 - gone)
        for g, col in ((0.8, INK), (0.0, ABYSS), (-0.8, TIDE)):                 # the water that turns round it
            for i in range(9):
                l2 = max(0.1, L * (1 + 0.35 * math.sin(TT * 3 + i * 2.1))); s = np.clip((rad - R + 1) / l2, 0, 1.3); c = -TT * 0.9 + i * TAU / 9 - 0.55 * s; off = (ang - c + math.pi) % TAU - math.pi; w = 6.6 * np.clip(1 - s, 0, None) ** 0.8 + g; f.put((rad > R - 1) & (s < 1) & (np.abs(off) * rad <= w), col)
                if g < 0: f.put((rad > R) & (s < 0.75) & (off * rad < w + 1.0) & (off * rad >= w - 0.3), SURGE)
        f.put(rad <= R + 1.2, INK); f.put(rad <= R, (7, 7, 15)); face = rad <= R - 2.4
        for x, y, q in seas: f.put(face & (np.hypot(dx - x, (dy - y) * 1.2) < q + 0.8 * np.sin(ang * 5)), (14, 15, 32))
        f.put(face & (rad > R - 6) & (grain(f.x, f.y) > 0.86), ABYSS)
        a0 = 2.45; d = np.abs((ang - a0 + math.pi) % TAU - math.pi); span = math.pi * 0.98 * lit; full = burn > 0.05; ring = (rad <= R) & ((d <= span) | full)   # the lit rim, thick at the lower left; the dark eats it from both ends
        th = (1.0 + 3.0 * np.clip(1 - d / 2.4, 0, 1) ** 1.2) * (1 + 0.5 * burn); f.put(ring & (rad > R - th - 1.1), SURGE); f.put(ring & (rad > R - th), MOON); f.put(ring & (rad > R - th * 0.62), FOAM); f.put((rad <= R) & (rad > R - 0.9) & ~ring, TIDE)
        for i in range(7):                                                       # what it brought up runs off its lower edge
            if T < 0.25: break
            x = cx - 20 + i * 6.6 + 1.5 * math.sin(i * 5); y0 = cy + math.sqrt(max(0.0, R * R - (x - cx) ** 2)) - 1; n = (26 * max(0.0, 1 - (T - 0.3) / 1.6) + 5 + 40 * gone) * (0.5 + 0.5 * float(grain(np.float64(i * 7), np.float64(1)))); y1 = min(PY, y0 + n); m = (np.abs(f.x - x) < 1.4 - 0.8 * (f.y - y0) / max(n, 1)) & (f.y >= y0) & (f.y < y1) & (grain((f.y - T * 80) / 5, i) > 0.22); f.put(m, TIDE if i % 2 else ABYSS); f.put(m & (np.abs(f.x - x) < 0.6) & (grain((f.y - T * 80) / 4, i + 9) > 0.7), MOON)
        if gone > 0:                                                             # it runs down into the sea, from the top
            sag = f.y < cy - R - 10 + (2 * R + 30) * gone ** 1.2 + 7 * grain(f.x / 2.5, 4) + 3 * np.sin(f.x * 0.5 + T * 9); f.a[sag] = 0
        f.a[f.y > PY] = 0; fr.append(f)
    fk.save(OUT, "moon_big", fr, 30, (PX, PY))


def sea() -> None:
    W, H, PX, PY = 222, 42, 54.0, 32.0; fr = []; MX = 113.0
    for k in range(int(3.36 * 30)):
        f, T = fk.Frame(W, H), k / 30; x, y = f.x - PX, f.y - PY; still = sm(1.95, 2.35, T) * (1 - sm(2.72, 2.85, T)); level = 9.0 * sm(0.25, 1.05, T); amp = 1.7 * (1 - still) * min(1.0, T / 0.8)
        left = 120 - 190 * (1 - (1 - min(1.0, max(0.0, T - 0.12) / 0.5)) ** 2); pull = max(0.0, (T - 2.74) / 0.52); dry = -58 + 190 * pull ** 1.5 if pull > 0 else -999          # it comes in from him; at the end it is dragged back to him
        hump = np.exp(-((x - 100) / 26.0) ** 2) * 16 * pull ** 1.6; e = np.clip((x - max(left, dry)) / 26, 0, 1) ** 0.6; run = T * (38 if pull <= 0 else -30) + (90 * pull ** 1.5 if pull > 0 else 0)
        top = 2 - (level + 2 + hump + amp * (np.sin(x * 0.115 + T * 5.2) + 0.55 * np.sin(x * 0.26 - T * 7 + 1))) * e; m = (y >= top) & (y < 7.0) & (x > max(left, dry)); f.put(m, INK); f.put(m & (y > top + 1.0), ABYSS)
        s = grain((x + run) / 13.0, np.floor(y / 1.2) + 7); s2 = grain((x + run * 0.6) / 7.0, np.floor(y) + 31); f.put(m & (y > top + 1.5) & (s > 0.74 + 0.2 * still), TIDE); f.put(m & (y > top + 2) & (s2 > 0.93 + 0.06 * still), SURGE)
        line = m & (y < top + 1.0); f.put(line, SURGE); f.put(line & ((grain((x + run) / 6, 3) > 0.55 - 0.2 * still)), MOON); f.put(line & (np.sin(x * 0.115 + T * 5.2) > 0.75) & (still < 0.5) & (grain((x + run) / 3, 8) > 0.3), FOAM)
        rim = m & (x < max(left, dry) + 6) & ((T < 0.7) | (pull > 0)); f.put(rim & (grain(x / 1.4, y + k) > 0.35), MOON); f.put(rim & (grain(x / 1.4, y + k) > 0.65), FOAM)
        if T > 0.7 and pull < 0.3:                                               # the moon in the water
            sway = (1 - still) * 3.0 * np.sin(np.floor(y) * 1.9 + T * 6); wd = (9.5 - 0.45 * (y - top)) * (0.6 + 0.4 * still); q = np.abs(x - MX - sway); f.put(m & (y > top + 1.5) & (np.floor(y) % 2 == 0) & (q < wd) & (q > wd - 3.4 - 2 * still) & (1 - sm(1.95, 2.45, T) * 0.8 > grain(x / 2, y)), MOON)
        if still > 0.9:                                                          # one drop falls into the silence, by the hero
            z = (T - 2.42) / 0.36
            if 0 < z < 1: rr = np.hypot(x - 40, (y - top - 3) * 5); f.put(m & (np.abs(rr - 3 - 30 * z) < 1.6 * (1 - z) + 0.5), FOAM if z < 0.4 else MOON)
        for cx0 in (0.0,):                                                       # it parts round the hero's shins
            if left < -4 and dry < 0: a = np.abs(x - cx0); f.put(line & (a > 9) & (a < 13 + 2 * math.sin(T * 6) * (1 - still)), FOAM)
        fr.append(f)
    fk.save(OUT, "moon_sea", fr, 30, (PX, PY))


def wall() -> None:
    W, H, PX, PY = 222, 108, 54.0, 98.0; fr = []; SIZE = 88.0
    for k in range(int(1.66 * 60)):
        f, t = fk.Frame(W, H), k / 60; u = min(1.0, t / 0.55); late = t - 0.55
        if t < 0.71: tw.wave(f, PX + 118 * (1 - u ** 1.5) + 10 - max(0.0, late) * 26, PY, SIZE * (0.34 + 0.66 * min(1.0, u * 1.35) ** 0.9), min(1.0, max(0.0, u - 0.35) / 0.6) ** 1.4 + min(0.22, max(0.0, late) * 1.4), t, 77)
        else:
            a = t - 0.71; v = a / 0.27; keep = (tw.PX, tw.PY); tw.PX, tw.PY = PX, PY; q = min(1.0, a / 0.9); lvl = 8.0 * (1 - q) ** 1.1; x = f.x - PX; top = PY + 1 - lvl * (0.8 + 0.4 * np.sin(x * 0.12 - a * 14)); m = (f.y >= top) & (f.y < PY + 5 * (1 - q) + 1) & (grain((x + a * 40) / 6, f.y / 1.5) > q * 1.05 - 0.1)       # the sea it was runs out over the whole floor
            f.put(m, INK); f.put(m & (f.y > top + 1), ABYSS); f.put(m & (grain((x + a * 70) / 9, np.floor(f.y) + 3) > 0.8), TIDE); f.put(m & (f.y < top + 1) & (grain((x + a * 60) / 4, 5) > 0.5), MOON if q < 0.5 else SURGE)
            if v < 1: tw.wave(f, PX + 5 - 40 * a, PY, SIZE, 1.22, t, 77, 0.95 * v, 1 - 0.55 * v)
            tw.plume(f, PX + 30, PY, a - 0.05, 52.0, 23, -0.1); tw.plume(f, PX - 1, PY, a - 0.01, 86.0, 15); tw.PX, tw.PY = keep
        fr.append(f)
    fk.save(OUT, "moon_wall", fr, 60, (PX, PY))


for n in sys.argv[3:] or ["big", "sea", "wall"]: globals()[n]()
