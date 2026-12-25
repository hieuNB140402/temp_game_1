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
    """The blow opens the plate: a black gash with a thin rim of fire tears across the chest, drinks the light round it (streaks run INTO it), closes; splinters of plate and embers fly on behind him."""
    W, H, px, py, n = 84, 66, 28, 32, 27; rng = np.random.default_rng(3); fr = []; yy, xx = np.mgrid[0:H, 0:W]
    an0 = math.radians(28); u, w = (xx + .5 - px) * math.cos(an0) + (yy + .5 - py) * math.sin(an0), -(xx + .5 - px) * math.sin(an0) + (yy + .5 - py) * math.cos(an0)
    jag = 0.9 * np.sin(u * 1.1) + 0.7 * np.sin(u * 0.47 + 2)
    bits = [(math.radians(rng.uniform(-62, 24)), rng.uniform(90, 210), int(rng.integers(1, 5)), rng.uniform(.35, .85)) for _ in range(12)]; em = [(math.radians(rng.uniform(-80, 40)), rng.uniform(60, 230), rng.uniform(.2, .7)) for _ in range(16)]
    suck = [(rng.uniform(0, 6.28), rng.uniform(17, 27), rng.uniform(5, 10)) for _ in range(9)]
    for i in range(n):
        t = i / 30; v = np.zeros((H, W)); g = min(1.0, (i + 1.4) / 2.6); shut = max(0.0, (t - 0.1) / 0.13)
        if shut < 1:
            half = 27 * g * (1 - 0.3 * shut); prof = np.clip(1 - np.abs(u / half), 0, 1) ** 1.25; wid = 4.4 * g * (1 - shut) * prof; d = np.abs(w - jag * prof); rim = (d < wid + 0.35 + 1.1 * prof) & (np.abs(u) < half); v[rim] = np.clip(1.6 + 4.2 * prof[rim] ** .6 - 1.5 * np.maximum(0, d[rim] - wid[rim]) - 2.2 * shut, 0.6, 5.5)
            for a0, r0, L in suck:
                q = min(1.0, t / 0.17); r1 = r0 * (1 - q ** 1.5) + 4
                for k in np.arange(0, L * (1 - q * .4), 0.6):
                    x, y = int(px + math.cos(a0) * (r1 + k)), int(py + math.sin(a0) * (r1 + k) * .8)
                    if 0 <= x < W and 0 <= y < H and i > 0 and q < 1: v[y, x] = max(v[y, x], 3.6 - 2.4 * k / L)
        a = np.array(paint(v).a)
        if shut < 1: a[(np.abs(w - jag * prof) < wid - 0.3) & (np.abs(u) < half)] = (6, 4, 8, 255)
        for an, sp, size, life in bits:
            if t > life or i < 1: continue
            x, y = px + 5 + math.cos(an) * sp * t * (1 - 0.4 * t), py + math.sin(an) * sp * t + 190 * t * t; r = (i + size) % 4
            for k in range(size): dx, dy = ((k, 0), (k, -k // 2), (k // 2, k), (k, k // 2))[r]; cell(a, x + dx, y + dy, IRON[2 if k == 0 else 1]); cell(a, x + dx, y + dy + 1, IRON[0])
            if t < life * .35: cell(a, x - math.cos(an) * 2, y - math.sin(an) * 2, RAMP[3]); cell(a, x - math.cos(an) * 3, y - math.sin(an) * 3, RAMP[1])
        for an, sp, life in em:
            if t > life: continue
            x, y = px + 4 + math.cos(an) * sp * t * (1 - 0.6 * t), py + math.sin(an) * sp * t * (1 - 0.6 * t) + 50 * t * t; c = RAMP[max(0, int(4.9 - 5 * t / life))]; cell(a, x, y, c)
            if t < life * 0.5: cell(a, x - math.cos(an), y - math.sin(an), c)
        fr.append(F(a))
    fk.save(out, "chips", fr, 30, (px, py))


def heel_skid(out: Path) -> None:
    """Both heels plough the stones to the right: low grit thrown ahead of them, sparks along two furrows."""
    W, H, px, py, n = 96, 26, 34, 21, 20; rng = np.random.default_rng(12); fr = []; yy, xx = np.mgrid[0:H, 0:W]; noise = rng.random((H, W)) * .6 + .4 * rng.random((H // 2 + 1, W // 2 + 1)).repeat(2, 0).repeat(2, 1)[:H, :W]
    puffs = [(b + rng.uniform(-5, 5), rng.uniform(4, 34), rng.uniform(1, 13), rng.uniform(1.2, 3.2), rng.uniform(.3, .62)) for b in (-14, 28) for _ in range(11)]; sp = [(b, rng.uniform(40, 130), rng.uniform(20, 90), rng.uniform(.15, .4)) for b in (-14, 28) for _ in range(8)]
    for i in range(n):
        t = i / 30; a = np.zeros((H, W, 4), np.uint8)
        for x0, dx, dy, r, life in puffs:
            q = t / life
            if q >= 1: continue
            e = 1 - (1 - q) ** 2; x, y = px + x0 + dx * e, py - dy * e; m = ((xx + .5 - x) / 1.6) ** 2 + (yy + .5 - y) ** 2 < (r * (0.45 + 0.65 * e)) ** 2; m &= (noise >= 0.15 + q * 0.9) & (yy < py + 2)
            a[m] = (*DUST[1 if q < .6 else 0], 255); m &= (yy + .5 < y - r * 0.2); a[m] = (*DUST[2 if q < .5 else 1], 255)
        for b in (-14, 28):   # the furrow
            for k in range(int(15 * min(1, t / 0.1))):
                if k / 15 > max(0, (t - .3) / .3): cell(a, px + b + k, py + 1, (16, 12, 16)); h = 4.6 - 9 * t - k * .06; (h > 0 and k % 5) and cell(a, px + b + k, py, RAMP[int(min(5, h))])
        for b, vx, vy, life in sp:
            if t < life: q = t / life; x, y = px + b + 8 + vx * t, py - vy * t + 230 * t * t; cell(a, x, y, RAMP[max(0, int(5 - 4.5 * q))]); cell(a, x - 1, y, RAMP[max(0, int(3.5 - 4 * q))])
        fr.append(F(a))
    fk.save(out, "heel_skid", fr, 30, (px, py))


def _arms(rng, spec) -> list:
    """Cracks seen flat on the floor: jagged, forking."""
    out = []
    for an, L in spec:
        x, y, pts = 0.0, 0.0, []
        for k in range(L):
            h = an + rng.choice((-.9, -.3, .3, .9)); x += math.cos(h); y += 0.36 * math.sin(h); pts.append((x, y))
            if k > 5 and rng.random() < .13: out.append([(x + q * math.copysign(.8, math.cos(an)), y + q * rng.choice((-.4, .4))) for q in range(1, int(rng.integers(3, 7)))])
        out.append(pts)
    return out


def _stone(a, x, y, size, turn) -> None:
    """A faceted splinter: light top, dark foot."""
    for k in range(size):
        for h in range(max(1, size - k - (turn % 2))): dx, dy = ((k, -h), (-k, -h), (h, -k), (-h, k))[turn % 4]; cell(a, x + dx, y + dy, DUST[2] if h == max(0, size - k - 1 - (turn % 2)) else DUST[0] if k else DUST[1])


def knee_dust(out: Path) -> None:
    """Something heavy comes down on the stones: a low, torn skirt of dust runs out on both sides, grit jumps."""
    W, H, px, py, n = 92, 28, 46, 23, 24; rng = np.random.default_rng(8); fr = []; yy, xx = np.mgrid[0:H, 0:W]; noise = rng.random((H, W)) * .6 + .4 * rng.random((H // 2 + 1, W // 2 + 1)).repeat(2, 0).repeat(2, 1)[:H, :W]
    puffs = [(s * rng.uniform(4, 40), rng.uniform(0, 1) ** 2 * 13, rng.uniform(1.4, 3.8), rng.uniform(.35, .8)) for s in (-1, 1) for _ in range(17)]; grit = [(rng.uniform(-95, 95), rng.uniform(40, 120), rng.uniform(.25, .6)) for _ in range(14)]
    for i in range(n):
        t = i / 30; a = np.zeros((H, W, 4), np.uint8)
        for dx, dy, r, life in puffs:
            u = t / life
            if u >= 1: continue
            e = 1 - (1 - u) ** 3; x, y = px + dx * e, py - dy * e; m = ((xx + .5 - x) / 1.6) ** 2 + (yy + .5 - y) ** 2 < (r * (0.5 + 0.7 * e)) ** 2; m &= (noise >= .1 + u * .9) & (yy < py + 2)
            a[m] = (*DUST[1 if u < .55 else 0], 255); m &= (yy + .5 < y - r * 0.2); a[m] = (*DUST[2 if u < .45 else 1], 255)
        for vx, vy, life in grit:
            if t < life: cell(a, px + vx * t, py - vy * t + 260 * t * t, DUST[2] if t < life * .5 else DUST[1])
        fr.append(F(a))
    fk.save(out, "knee_dust", fr, 30, (px, py))


def _embers(rng, k, up) -> list: return [(rng.uniform(-60, 60), rng.uniform(.5, 1) * up, rng.uniform(.3, .85)) for _ in range(k)]


def stab_crack(out: Path) -> None:
    """The greatsword goes into the stones: the floor bursts up round it in splinters, black cracks run out with fire deep in them, the fire dies along them from the ends."""
    W, H, px, py, n = 104, 52, 52, 43, 36; rng = np.random.default_rng(5); fr = []; arms = _arms(rng, ((-3.0, 38), (-0.15, 40), (2.7, 24), (0.45, 28), (-2.3, 15), (1.7, 9), (-.8, 14)))
    teeth = [(-17, 7, -.7), (-9, 12, -.4), (-4, 7, -.2), (5, 9, .25), (11, 13, .5), (19, 6, .8)]; st = [(rng.uniform(-110, 110), rng.uniform(70, 185), int(rng.integers(2, 5)), rng.uniform(.4, .8), int(rng.integers(0, 4))) for _ in range(13)]; em = _embers(rng, 16, 190)
    for i in range(n):
        t = i / 30; a = np.zeros((H, W, 4), np.uint8); g = min(1.0, (t + .02) / 0.1); die = max(0.0, (t - 0.55) / 0.6)
        for pts in arms:
            L = len(pts)
            for k, (x, y) in enumerate(pts[:max(1, int(L * g))]):
                if k / L > 1.25 - die * 1.3: continue
                h = 5.6 - 4.2 * t - 3.0 * k / L; cell(a, px + x, py + y, (10, 7, 11)); cell(a, px + x, py + y + 1, (10, 7, 11))
                if h > 0.4: cell(a, px + x, py + y - 1, RAMP[min(5, int(h))])
        if t < .5:   # slabs prised up round the point, sinking back
            for x0, h0, lean in teeth:
                h = h0 * min(1, (t + .03) / .06) * (1 if t < .2 else max(0, 1 - (t - .2) / .3))
                for q in range(int(h)):
                    wd = 2.6 * (1 - q / h0); 
                    for k in np.arange(-wd, wd + .1): cell(a, px + x0 + lean * q + k, py - q, DUST[2] if k < -wd + 1 else DUST[1] if k < wd * .3 else DUST[0])
        for vx, vy, size, life, tr in st:
            if t < life: _stone(a, px + vx * t, py - 4 - vy * t + 260 * t * t, size if t < life * .7 else 1, tr + i // 3)
        for vx, vy, life in em:
            if t < life: x, y = px + vx * t * (1 - .5 * t), py - 3 - vy * t + 170 * t * t; c = RAMP[max(0, int(5 - 5 * t / life))]; cell(a, x, y, c); t < life * .4 and cell(a, x, y + 1, c)
        fr.append(F(a))
    fk.save(out, "stab_crack", fr, 30, (px, py))


def rip_stones(out: Path) -> None:
    """The blade is torn out again: splinters and a rag of fire follow it up and to the right, the wound in the floor glows and closes."""
    W, H, px, py, n = 104, 92, 44, 84, 30; rng = np.random.default_rng(15); fr = []; arms = _arms(rng, ((-3.0, 18), (-0.1, 20), (2.6, 9), (.6, 11)))
    st = [(rng.uniform(-50, 120), rng.uniform(90, 290), int(rng.integers(2, 5)), rng.uniform(.4, .9), int(rng.integers(0, 4))) for _ in range(16)]; em = [(vx * .8 + 30, vy, l) for vx, vy, l in _embers(rng, 22, 330)]; tg = [(rng.uniform(-8, 8), rng.uniform(16, 44), rng.uniform(0, 6), rng.uniform(-.05, .4)) for _ in range(6)]
    for i in range(n):
        t = i / 30; v = np.zeros((H, W))
        if t < .34:
            q = t / .34
            for x0, L, seed, lean in tg: tongue(v, px + x0 + 10 * q, py - 26 * q ** 1.4, -math.pi / 2 + lean, L * min(1, q * 4) * (1 - q * .5), 2.5 * (1 - q * .5), 16 * t, seed, 5.2 - 3.6 * q, .2, q ** 2, 1.6)
        a = np.array(paint(v).a)
        for pts in arms:
            for k, (x, y) in enumerate(pts):
                if k / len(pts) > 1.1 - t * 1.3: continue
                h = 5.4 - 6 * t - 3 * k / len(pts); cell(a, px + x, py + y, (10, 7, 11)); h > .4 and cell(a, px + x, py + y - 1, RAMP[min(5, int(h))])
        for vx, vy, size, life, tr in st:
            if t < life: _stone(a, px + vx * t, py - 4 - vy * t + 330 * t * t, size if t < life * .7 else 1, tr + i // 3)
        for vx, vy, life in em:
            if t < life: x, y = px + vx * t, py - 3 - vy * t * (1 - .5 * t) + 90 * t * t; c = RAMP[max(0, int(5 - 5 * t / life))]; cell(a, x, y, c); t < life * .5 and cell(a, x, y + 1, c)
        fr.append(F(a))
    fk.save(out, "rip_stones", fr, 30, (px, py))


def sun_relit(out: Path) -> None:
    """The dead sun feeds: threads of light curl out of the air into the ring; when it has drunk enough the corona leaps out in long tongues and settles. Lies behind the disc; pivot = the sun's centre."""
    W, H, n = 132, 132, 30; cx = cy = 66.0; rng = np.random.default_rng(21); fr = []
    th = [(rng.uniform(0, 6.28), rng.uniform(40, 62), rng.uniform(10, 20), rng.uniform(0, .06)) for _ in range(15)]; lk = [(k * 2 * math.pi / 15 + rng.uniform(-.2, .2), rng.uniform(14, 38), rng.uniform(0, 6)) for k in range(15)]
    for i in range(n):
        t = i / 30; v = np.zeros((H, W))
        for a0, r0, L, dl in th:
            q = (t - dl) / .2
            if not 0 < q < 1.35: continue
            for k in np.arange(0, L, .5):
                r = r0 * (1 - q ** 1.6) + 18 + k * 1.2
                if r < 18: continue
                an = a0 + .022 * (r - 18) + .9 * q; x, y = int(cx + math.cos(an) * r), int(cy + math.sin(an) * r)
                if 0 <= x < W and 0 <= y < H: v[y, x] = max(v[y, x], (3.8 - 3.2 * k / L) * min(1, q * 3))
        if t > .18:
            q = min(1, (t - .18) / .5); g = math.sin(min(1, q * 3.2) * math.pi / 2) * (1 - q) ** .8
            for a0, L, seed in lk: g > .04 and tongue(v, cx + 18.5 * math.cos(a0), cy + 18.5 * math.sin(a0), a0 + .25, L * g, 2.7, 15 * t, seed, 5.0 - 2.5 * q, .22, max(0, q - .5), 1.3)
        fr.append(paint(v))
    fk.save(out, "sun_relit", fr, 30, (cx, cy))


def sun_out(out: Path) -> None:
    """The eclipse passes. It swells (0 to .18 s) and hangs there while it eats him (swallow.py, .41 to 1.08), bulging; then the disc closes on itself (1.0 to 1.2), its corona wrung round and dragged in, threads of light torn out of the air after it; a last bead flashes along a
    thin line and goes out, embers rain."""
    W, H, n = 176, 160, 60; cx, cy = 88.0, 74.0; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx + .5 - cx, yy + .5 - cy); th = np.arctan2(yy + .5 - cy, xx + .5 - cx); rng = np.random.default_rng(9); fr = []
    lk = [(k * 2 * math.pi / 19 + rng.uniform(-.15, .15), rng.uniform(12, 34), rng.uniform(0, 6)) for k in range(19)]; em = [(rng.uniform(0, 6.28), rng.uniform(20, 70), rng.uniform(.14, .27)) for _ in range(40)]
    thr = [(rng.uniform(0, 6.28), rng.uniform(56, 84), rng.uniform(12, 26), rng.uniform(.10, .92)) for _ in range(46)]
    for i in range(n):
        t = i / 42; v = np.zeros((H, W)); disc = 0.0; pull = 0.0
        if t < .18: q = t / .18; disc = 16.4 + 6.6 * math.sin(q * math.pi / 2); L = .35 + .8 * q
        elif t < 1.0: disc = 23 + 1.3 * math.sin((t - .18) * 21); L = 1.15 + .2 * math.sin((t - .18) * 21); pull = .35 * min(1, (t - .3) / .4) if t > .3 else 0
        elif t < 1.2: q = (t - 1.0) / .2; disc = 23.5 * (1 - q ** 2.2) + .3; L = 1.2; pull = .35 + .65 * q
        if t < 1.2:
            for a0, r0, LL, dl in thr:
                q = (t - dl) / .16
                if not 0 < q < 1.4: continue
                for k in np.arange(0, LL, .5):
                    rr = r0 * (1 - q ** 1.7) + 3 + k * 1.15
                    if rr < disc + 1: continue
                    an = a0 + .016 * rr + 1.1 * q; x, y = int(cx + math.cos(an) * rr), int(cy + math.sin(an) * rr)
                    if 0 <= x < W and 0 <= y < H: v[y, x] = max(v[y, x], (4.4 - 3.8 * k / LL) * min(1, q * 3))
        if disc > .9:
            wob = disc + .4 * np.sin(9 * th + 9 * t) + .3 * np.sin(4 * th - 12 * t); ring = 2.0 + 1.6 * pull; m = (r < wob + ring) & (r >= wob - .6); v[m] = np.maximum(v[m], np.clip(5.5 - (r[m] - wob[m]) * 1.4, .6, 5.5))
            for a0, LL, seed in lk:
                an = a0 + 2.2 * pull ** 1.6; tongue(v, cx + (disc + 1) * math.cos(an), cy + (disc + 1) * math.sin(an), an + 1.25 * pull, LL * L * (1 - .5 * pull), 2.2 - .6 * pull, 16 * t, seed, 4.6, .2 * (1 - pull), 0., 1.2)
        if 1.16 < t < 1.43:
            q = (t - 1.16) / .27; rad = 4.2 * (1 - q); v[r <= rad] = 5.5; Lh = int(40 * (1 - q) ** 1.6 * min(1, (t - 1.16) / .05 + .3))
            for k in range(-Lh, Lh + 1):
                h = 5.5 - 4.6 * abs(k) / (Lh + 1); x = int(cx) + k
                if 0 <= x < W: v[int(cy), x] = max(v[int(cy), x], h); abs(k) < Lh * .3 and v.__setitem__((int(cy) - 1, x), max(v[int(cy) - 1, x], h - 1))
        for a0, sp, life in em:
            q = (t - 1.19) / life
            if not 0 < q < 1: continue
            e = 1 - (1 - q) ** 2; x, y = int(cx + math.cos(a0) * sp * e), int(cy + math.sin(a0) * sp * .75 * e + 46 * q * q)
            if 0 <= x < W and 1 <= y < H: v[y, x] = max(v[y, x], 5 * (1 - q) + .2); q < .4 and v.__setitem__((y - 1, x), max(v[y - 1, x], 3.4 * (1 - q)))
        f = paint(v)
        if disc > .9: f.a[r < disc - .4 + .4 * np.sin(9 * th + 9 * t) + .3 * np.sin(4 * th - 12 * t)] = (4, 3, 5, 255)
        fr.append(f)
    fk.save(out, "sun_out", fr, 42, (cx, cy))


for f in (chips, heel_skid, knee_dust, stab_crack, rip_stones, sun_relit, sun_out): f(Path(sys.argv[1]))
