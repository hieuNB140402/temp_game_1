"""One-shot sheets of the Eclipsed Knight's states, one cell = one art px: python -I state_fx.py <out dir>
  chips       plate splinters and embers struck off the chest (to the right: the blow comes from the left)
  knee_dust   his knee on the stones     stab_crack  the sword's point splits a stone, embers in the crack
  sun_out     the eclipse passes: the ring swells, the disc closes on itself, dragging its fire in, a last bead burns out and its embers drop (pivot = the sun's centre)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from flames import F, RAMP, paint, tongue  # noqa: E402

IRON = [(26, 22, 26), (70, 64, 68), (134, 128, 130)]; DUST = [(58, 58, 62), (92, 94, 98), (132, 136, 140)]


def cell(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*[int(v) for v in c], 255)


def chips(out: Path) -> None:
    W, H, px, py, n = 64, 56, 18, 26, 27; rng = np.random.default_rng(3); fr = []
    bits = [(math.radians(rng.uniform(-75, 35)), rng.uniform(60, 150), rng.integers(1, 4), rng.uniform(.3, .85)) for _ in range(9)]; em = [(math.radians(rng.uniform(-90, 50)), rng.uniform(40, 170), rng.uniform(.25, .8)) for _ in range(16)]
    for i in range(n):
        t = i / 30; a = np.zeros((H, W, 4), np.uint8)
        if i < 4:   # the bite of the blow: a short torn star
            for k in range(7):
                an = -0.9 + k * 0.42; L = (5 + 4 * ((k * 5) % 3)) * (1 - i / 5)
                for q in np.arange(1 + i * 2, 1 + i * 2 + L, 0.5): cell(a, px + math.cos(an) * q, py + math.sin(an) * q, RAMP[5 if q < 4 + i * 2 else 4 if i < 2 else 2])
        for an, v, size, life in bits:
            if t > life: continue
            x, y = px + math.cos(an) * v * t * (1 - 0.35 * t), py + math.sin(an) * v * t + 150 * t * t
            for k in range(size): cell(a, x + k, y + (k + i // 3) % 2, IRON[2 if k == 0 else 1]); cell(a, x + k, y + 1 + (k + i // 3) % 2, IRON[0])
        for an, v, life in em:
            if t > life: continue
            x, y = px + math.cos(an) * v * t * (1 - 0.6 * t), py + math.sin(an) * v * t * (1 - 0.6 * t) + 40 * t * t; c = RAMP[max(0, int(4.9 - 5 * t / life))]; cell(a, x, y, c)
            if t < life * 0.4: cell(a, x - math.cos(an), y - math.sin(an), c)
        fr.append(F(a))
    fk.save(out, "chips", fr, 30, (px, py))


def knee_dust(out: Path) -> None:
    W, H, px, py, n = 72, 24, 36, 19, 24; rng = np.random.default_rng(8); fr = []; yy, xx = np.mgrid[0:H, 0:W]
    puffs = [(s * rng.uniform(4, 30), rng.uniform(2, 9), rng.uniform(2.5, 5), rng.uniform(.4, .8)) for s in (-1, 1) for _ in range(8)]; noise = rng.random((H // 2 + 1, W // 2 + 1)).repeat(2, 0).repeat(2, 1)[:H, :W]
    for i in range(n):
        t = i / 30; a = np.zeros((H, W, 4), np.uint8)
        for dx, dy, r, life in puffs:
            u = t / life
            if u >= 1: continue
            e = 1 - (1 - u) ** 2; x, y = px + dx * e, py - dy * e; m = ((xx + .5 - x) / 1.5) ** 2 + (yy + .5 - y) ** 2 < (r * (0.5 + 0.6 * e)) ** 2; m &= noise >= u * u * 1.2; m &= yy < py + 2
            a[m] = (*DUST[1 if u < .6 else 0], 255); m &= (yy + .5 < y - r * 0.2); a[m] = (*DUST[2 if u < .5 else 1], 255)
        fr.append(F(a))
    fk.save(out, "knee_dust", fr, 30, (px, py))


def stab_crack(out: Path) -> None:
    W, H, px, py, n = 56, 34, 28, 27, 33; rng = np.random.default_rng(5); fr = []; arms = []
    for an, L in ((-2.9, 17), (-0.25, 19), (2.7, 9), (0.5, 11), (-2.2, 5), (1.6, 3)):
        x, y, pts = 0.0, 0.0, []
        for k in range(L): x += math.cos(an + rng.uniform(-.8, .8)); y += 0.4 * math.sin(an + rng.uniform(-.8, .8)); pts.append((x, y))
        arms.append(pts)
    em = [(rng.uniform(-40, 40), rng.uniform(50, 130), rng.uniform(.3, .7), rng.integers(0, 2)) for _ in range(12)]
    for i in range(n):
        t = i / 30; a = np.zeros((H, W, 4), np.uint8); g = min(1.0, t / 0.08); die = max(0.0, (t - 0.65) / 0.42)
        for pts in arms:
            for k, (x, y) in enumerate(pts[:max(1, int(len(pts) * g))]):
                if k / len(pts) > 1 - die: continue
                cell(a, px + x, py + y, (16, 12, 16)); h = 4.4 - 5.5 * t - 2.2 * k / len(pts)
                if h > 0: cell(a, px + x, py + y - 1, RAMP[min(5, int(h))])
        for vx, vy, life, stone in em:
            if t > life: continue
            x, y = px + vx * t, py - vy * t + 190 * t * t; cell(a, x, y, IRON[1] if stone else RAMP[max(0, int(4.5 - 4 * t / life))])
        fr.append(F(a))
    fk.save(out, "stab_crack", fr, 30, (px, py))


def sun_out(out: Path) -> None:
    W, H, n = 104, 112, 48; cx, cy = 52.0, 52.0; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx + .5 - cx, yy + .5 - cy); th = np.arctan2(yy + .5 - cy, xx + .5 - cx); rng = np.random.default_rng(9); fr = []
    licks = [(k * 2 * math.pi / 17 + rng.uniform(-.15, .15), rng.uniform(9, 22), rng.uniform(0, 6)) for k in range(17)]; em = [(rng.uniform(0, 6.28), rng.uniform(4, 30), rng.uniform(.35, .75)) for _ in range(22)]
    for i in range(n):
        t = i / 30; v = np.zeros((H, W)); disc = 0.0
        if t < 0.2: q = t / 0.2; disc = 16.4 + 3.4 * math.sin(q * math.pi / 2); L = 0.35 + 0.65 * q; pull = 0.0
        elif t < 0.62: q = (t - 0.2) / 0.42; disc = 19.8 * (1 - q ** 2.2) + 0.4; L = 1.0; pull = q
        else: L = 0.0; pull = 1.0
        if disc > 0.9:
            wob = disc + 0.3 * np.sin(9 * th + 9 * t); ring = 2.2 + 1.2 * pull; m = (r < wob + ring) & (r >= wob - 0.6); v[m] = np.clip(5.2 - (r[m] - wob[m]) * 1.5, 0.6, 5.5)
            for a0, LL, seed in licks:   # first outward; as it closes they are dragged round and into it
                ang = a0 + 1.1 * pull ** 1.5; tongue(v, cx + (disc + 1) * math.cos(ang), cy + (disc + 1) * math.sin(ang), ang + 1.0 * pull, LL * L * (1 - 0.55 * pull), 1.4, 14 * t, seed, 3.4, 0.2 * (1 - pull), 0.0, 1.0)
        if 0.56 < t < 0.92:   # the last bead
            q = (t - 0.56) / 0.36; rad = 2.6 * (1 - q); m = r <= rad; v[m] = 5.5
            for k in range(-6, 7):
                if abs(k) <= 6 * (1 - q) ** 2: v[int(cy), int(cx) + k] = max(v[int(cy), int(cx) + k], 4.6 - abs(k) * 0.6)
        for a0, sp, life in em:
            q = (t - 0.66) / life
            if not 0 < q < 1: continue
            x, y = int(cx + math.cos(a0) * sp * (1 - (1 - q) ** 2) * 0.8), int(cy + math.sin(a0) * sp * 0.5 * (1 - (1 - q) ** 2) + 34 * q * q)
            if 0 <= x < W and 0 <= y < H: v[y, x] = max(v[y, x], 4.4 * (1 - q) + 0.2)
        f = paint(v)
        if disc > 0.9: m = r < disc - 0.4 + 0.3 * np.sin(9 * th + 9 * t); f.a[m] = (4, 3, 5, 255)
        fr.append(f)
    fk.save(out, "sun_out", fr, 42, (cx, cy))


for f in (chips, knee_dust, stab_crack, sun_out): f(Path(sys.argv[1]))
