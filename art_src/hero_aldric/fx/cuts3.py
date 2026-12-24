"""Aldric's cuts of review round 3, on his own pixel (4.963 pt), 60 pictures a second: python -I cuts3.py <out dir> [names]
A streak is drawn from the blade's own way (tip(t) of the move's rig module), so it starts when the cut starts and lies where the point went."""
import math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "rig" / "tools")]
from fxkit import Frame, save  # noqa: E402
from states3 import WHITE, STEEL, GREY, DARK, GOLD, ORANGE, RUST, D1, D2, dust  # noqa: E402


def streak(f, pts, k0, k1, fat, cols):
    """A slim sickle along pts (k 0..1 of their length), thin at the tail k0, fullest near the head k1. cols: (colour, share of the width)."""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]); d /= d[-1]
    ks = np.linspace(k0, k1, 90); xs, ys = np.interp(ks, d, pts[:, 0]), np.interp(ks, d, pts[:, 1]); s = (ks - k0) / max(1e-6, k1 - k0)
    w = fat * np.sin(np.pi * s ** 1.7) ** 0.8
    for col, share in cols:
        for i in range(89):
            if w[i] * share > 0.45: f.line(xs[i], ys[i], xs[i + 1], ys[i + 1], w[i] * share, w[i + 1] * share, col); f.disc(xs[i], ys[i], w[i] * share / 2, col)


def iron_cut():
    """Iron Cut: one level sickle of cold steel with a thin burning rim, from behind him round to past the enemy. Origin: the enemy's feet."""
    import aldric_iron as I
    W, H, ox, gy = 180, 60, 128.0, 52.0; ex = 35.0 + B_WAY + STOP; out = []
    T = np.linspace(I.CUT, I.IMPACT + 0.02, 160); P = np.array([I.tip(t) for t in T]); P = P + [ox - ex, gy - 60.0]
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); d /= d[-1]
    for i in range(20):
        t = I.CUT + i / 60; f = Frame(W, H); head = float(np.interp(t + 0.024, T, d)); u = min(1.0, max(0.0, (t - I.IMPACT - 0.03) / 0.17)); tail = 0.94 * u ** 0.8
        if head - tail > 0.12: streak(f, P, tail, head, 4.3 * (1 - u) ** 0.7 + 0.3, ((RUST if u > 0.5 else ORANGE, 1.0), (GOLD if u < 0.6 else ORANGE, 0.74), (WHITE if u < 0.55 else STEEL, 0.5)))
        out.append(f)
    return out, (ox, gy)


def path(name, ox, gy, x0):
    """The traced way of the point (rig/tools/aldric_v3.trace) on the picture; x0 = the world place (art px) that stands at ox."""
    import json
    a = np.array(json.loads((HERE / "tips.json").read_text())[name]); P = a[:, 1:] + [ox - x0, gy - 60.0]; d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    return a[:, 0], P, d / d[-1]


def riposte():
    """The counter: one slim slanting sickle down the way of the point, its rim gold (the parry's light still on the steel). Origin: the enemy's feet."""
    W, H, ox, gy = 120, 112, 74.0, 98.0; T, P, d = path("counter", ox, gy, 35.0 + 33.2 + 205 / 4.963); out = []
    for i in range(22):
        t = 0.2 + i / 60; f = Frame(W, H); head = float(np.interp(t + 0.024, T, d)); u = min(1.0, max(0.0, (t - 0.29) / 0.18)); tail = 0.94 * u ** 0.8
        if head - tail > 0.12: streak(f, P, tail, head, 3.7 * (1 - u) ** 0.7 + 0.3, ((ORANGE, 1.0), (GOLD, 0.78), (WHITE if u < 0.55 else GOLD, 0.46)))
        out.append(f)
    return out, (ox, gy)


def iron_bite():
    """Where the edge goes through: sparks ground off along the cut, away from him, a few chips of what he hit. Origin: the point of contact."""
    rng = np.random.default_rng(41); W, H, cx, cy = 120, 84, 34.0, 34.0; out = []
    sp = [(rng.uniform(-34, 26), rng.uniform(120, 420), rng.uniform(0.14, 0.36)) for _ in range(34)]; ch = [(rng.uniform(-60, 10), rng.uniform(70, 170), rng.uniform(0.3, 0.46), rng.uniform(1.0, 1.9)) for _ in range(8)]
    for i in range(28):
        t = i / 60; f = Frame(W, H)
        if t < 0.06: f.cross(cx, cy, 11 * (1 - t / 0.075), WHITE)
        for a, v, life in sp:
            if t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * (s - s * s), cy + math.sin(q) * v * s + 260 * s * s); u = t / life
                f.line(*at(t), *at(max(0, t - 0.034)), 1.6 * (1 - 0.4 * u), 0.3, WHITE if u < 0.22 else GOLD if u < 0.55 else ORANGE if u < 0.8 else RUST)
        for a, v, life, r in ch:
            if t < life: q = math.radians(a); f.disc(cx + math.cos(q) * v * t, cy + math.sin(q) * v * t + 280 * t * t, r * (1 - 0.4 * t / life), GREY if r < 1.4 else DARK)
        out.append(f)
    return out, (cx, cy)


def bite(seed, cone, n, W, H, cx, cy, chips=8, fast=420, frames=30, fall=260):
    """Sparks ground off the way the edge goes (cone, degrees), and chips."""
    rng = np.random.default_rng(seed); out = []; mid = (cone[0] + cone[1]) / 2
    sp = [(rng.uniform(*cone), rng.uniform(fast * 0.28, fast), rng.uniform(0.14, 0.38)) for _ in range(n)]; ch = [(mid + rng.uniform(-38, 38), rng.uniform(70, 190), rng.uniform(0.3, 0.48), rng.uniform(1.0, 2.0)) for _ in range(chips)]
    for i in range(frames):
        t = i / 60; f = Frame(W, H)
        if t < 0.06: f.cross(cx, cy, 11 * (1 - t / 0.075), WHITE)
        for a, v, life in sp:
            if t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * (s - s * s), cy + math.sin(q) * v * (s - s * s) + fall * s * s); u = t / life
                f.line(*at(t), *at(max(0, t - 0.034)), 1.6 * (1 - 0.4 * u), 0.3, WHITE if u < 0.22 else GOLD if u < 0.55 else ORANGE if u < 0.8 else RUST)
        for a, v, life, r in ch:
            if t < life: q = math.radians(a); f.disc(cx + math.cos(q) * v * t, cy + math.sin(q) * v * t + 300 * t * t, r * (1 - 0.4 * t / life), GREY if r < 1.4 else DARK)
        out.append(f)
    return out, (cx, cy)


def furrow():
    """The sword's point ploughs the flags behind him: a cracked furrow, white hot at the point and cooling from its far end, sparks thrown back off it."""
    rng = np.random.default_rng(3); W, H, ox, gy = 104, 44, 40.0, 36.0; T, P, d = path("drag", ox, gy, 0.0); T = T - T[0]; end = T[-1]; out = []
    at = lambda t: float(np.interp(t, T, P[:, 0])); xs = np.arange(at(0), at(end), 1.5); jag = rng.uniform(-0.9, 0.9, len(xs)); side = [(k, rng.choice((-1, 1)) * rng.uniform(2, 6), rng.uniform(1.0, 2.6)) for k in range(3, len(xs), 4)]
    sp = [(b, rng.uniform(-165, -92), rng.uniform(60, 240), rng.uniform(0.14, 0.34)) for b in np.linspace(0, end, 64)]
    born = np.interp(xs, P[:, 0], T); col = lambda a: WHITE if a < 0.04 else GOLD if a < 0.10 else ORANGE if a < 0.24 else RUST if a < 0.46 else DARK
    for i in range(int((end + 0.6) * 60)):
        t = i / 60; f = Frame(W, H); fade = max(0.0, (t - end - 0.3) / 0.3)
        for k in range(len(xs) - 1):
            a = t - born[k]
            if a >= 0 and k / len(xs) >= fade: f.line(xs[k], gy + jag[k], xs[k + 1], gy + jag[k + 1], 1.7, 1.7, col(a))
        for k, dy, dx in side:
            a = t - born[k]
            if a >= 0.02 and k / len(xs) >= fade: f.line(xs[k], gy + jag[k], xs[k] - dx * 2, gy + jag[k] + dy * 0.6, 1.2, 0.8, col(a + 0.05))
        for b, a, v, life in sp:
            s = t - b
            if 0 <= s < life:
                q = math.radians(a); g = lambda s: (at(b) + math.cos(q) * v * (s - 0.9 * s * s), min(gy, gy + math.sin(q) * v * s + 300 * s * s)); u = s / life
                f.line(*g(s), *g(max(0, s - 0.03)), 1.4, 0.3, WHITE if u < 0.2 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        if t < end: f.disc(at(t), gy - 0.4, 2.0, WHITE)
        out.append(f)
    return out, (ox, gy)


def rip():
    """The edge goes up through him: a slim sickle on the way of the point, from the floor to over the knight's head."""
    W, H, ox, gy = 128, 126, 92.0, 108.0; T, P, d = path("rip", ox, gy, 35.0 + B_WAY + STOP); P = P.copy(); P[:, 1] = np.minimum(P[:, 1], gy + 1); out = []
    for i in range(24):
        t = 0.52 + i / 60; f = Frame(W, H); head = float(np.interp(t + 0.024, T, d)); u = min(1.0, max(0.0, (t - 0.62) / 0.19)); tail = 0.94 * u ** 0.8
        if head - tail > 0.08: streak(f, P, tail, head, 4.0 * (1 - u) ** 0.7 + 0.3, ((ORANGE, 1.0), (GOLD, 0.76), (WHITE if u < 0.55 else GOLD, 0.48)))
        out.append(f)
    return out, (ox, gy)


def upheaval(seed=29, slabs=17, sparks=46, lean=-90, dx0=-14.0):
    """The edge comes up out of the floor under him: the flags burst, slabs and grit are thrown up in a fan with a tongue of sparks, hot cracks run out
    from the hole and cool. Origin: the enemy's feet."""
    rng = np.random.default_rng(seed); W, H, ox, gy = 170, 118, 80.0, 104.0; out = []; hx = ox + dx0; wide = 1.0 if dx0 else 1.75
    sl = [(lean + rng.uniform(-38, 38) * wide, rng.uniform(120, 300), rng.uniform(1.6, 4.4), rng.uniform(1.4, 3.0), rng.uniform(5, 16), rng.uniform(0, 3), rng.uniform(-16, 16)) for _ in range(slabs)]
    sp = [(lean + rng.uniform(-32, 32) * wide, rng.uniform(170, 520), rng.uniform(0.16, 0.42), rng.uniform(-10, 14)) for _ in range(sparks)]
    P = [(hx + rng.uniform(-14, 14), 0.01, s * rng.uniform(16, 96), rng.uniform(2, 15), rng.uniform(1.2, 3.2)) for s in (-1, 1) for _ in range(16)]; cr = []
    for a, l in ((-176, 34), (-5, 42), (160, 22), (22, 26), (100, 8), (-150, 12)):
        x, y, q = hx, gy, math.radians(a); pts = [(x, y)]
        for k in range(8): q2 = q + rng.uniform(-0.55, 0.55); x += math.cos(q2) * l / 8; y += math.sin(q2) * l / 8 * 0.5; pts.append((x, min(y, H - 2.0)))
        cr.append(pts)
    for i in range(58):
        t = i / 60; f = Frame(W, H); n = 8 * (1 - (1 - min(1.0, t / 0.08)) ** 2); col = WHITE if t < 0.05 else GOLD if t < 0.13 else ORANGE if t < 0.28 else RUST if t < 0.5 else DARK; gone = max(0.0, (t - 0.68) / 0.28) * 8
        for pts in cr:
            for k in range(8):
                if gone <= k < n: f.line(*pts[k], *pts[k + 1], 2.0 - 0.16 * k, 1.8 - 0.16 * k, col)
        dust(f, t, P, gy, 0.62)
        for a, v, w, h, spin, p, dx in sl:
            q = math.radians(a); x, y = hx + dx + math.cos(q) * v * 0.75 * t, gy + math.sin(q) * v * t + 420 * t * t
            if y > gy: continue
            r = spin * t + p; ux, uy = math.cos(r) * w, math.sin(r) * w; f.line(x - ux, y - uy, x + ux, y + uy, h + 1.6, h + 1.6, (38, 36, 46)); f.line(x - ux * 0.8, y - uy * 0.8 - 0.4, x + ux * 0.8, y + uy * 0.8 - 0.4, h, h, D2 if h > 2 else D1)
        for a, v, life, dx in sp:
            if t < life:
                q = math.radians(a); g = lambda s: (hx + dx + math.cos(q) * v * (s - 0.9 * s * s), min(gy, gy + math.sin(q) * v * (s - 0.8 * s * s) + 200 * s * s)); u = t / life
                f.line(*g(t), *g(max(0, t - 0.034)), 1.7 * (1 - 0.4 * u), 0.3, WHITE if u < 0.25 else GOLD if u < 0.55 else ORANGE if u < 0.8 else RUST)
        out.append(f)
    return out, (ox, gy)


def torn_plates():
    """Plates of his armour torn off and flung up: they turn over, flash, and ring down on the stones. Origin: the chest it was torn from."""
    rng = np.random.default_rng(12); W, H, cx, cy, gy = 160, 128, 62.0, 90.0, 117.0; out = []
    pl = [(rng.uniform(-112, -28), rng.uniform(130, 285), rng.uniform(9, 24), rng.uniform(2.6, 6.6), rng.uniform(1.8, 4.4), rng.uniform(0, 3)) for _ in range(16)]
    for i in range(48):
        t = i / 60; f = Frame(W, H)
        for a, v, spin, w, h, p in pl:
            q = math.radians(a); x, y = cx + math.cos(q) * v * 0.7 * t, cy + math.sin(q) * v * t + 330 * t * t
            if y > gy: y = gy - max(0.0, 2.2 * math.sin(min(math.pi, (y - gy) / 6)))
            k = math.cos(spin * t + p); r = spin * t * 0.5 + p; dx, dy = math.cos(r) * w, math.sin(r) * w; hh = max(0.9, h * abs(k))
            if t > 0.62 and (i + int(p * 9)) % 2: continue                          # flickers out
            f.line(x - dx, y - dy, x + dx, y + dy, hh + 1.8, hh + 1.8, DARK); f.line(x - dx * 0.8, y - dy * 0.8, x + dx * 0.8, y + dy * 0.8, hh, hh, STEEL if k > 0.3 else GREY)
            if t < 0.2: f.line(x - dx * 0.8, y - dy * 0.8 + hh / 2, x + dx * 0.8, y + dy * 0.8 + hh / 2, 0.9, 0.9, ORANGE)
        out.append(f)
    return out, (cx, cy)


def shove():
    """The shield's face driven into him: two slim bows of pressure thrown on ahead of the iron, the second ragged, and sparks ground flat out of it. Origin:
    the shield's face."""
    rng = np.random.default_rng(61); W, H, cx, cy = 124, 96, 26.0, 48.0; out = []; grain = rng.random((H, W))
    sp = [(rng.choice((-1, 1)) * rng.uniform(4, 58), rng.uniform(150, 460), rng.uniform(0.13, 0.32), rng.uniform(-14, 14)) for _ in range(34)]
    for i in range(24):
        t = i / 60; f = Frame(W, H)
        for born, r0, r1, fat in ((0.0, 14, 40, 3.6), (0.045, 12, 58, 2.6)):
            u = (t - born) / 0.24
            if 0 <= u < 1:
                r = r0 + (r1 - r0) * (1 - (1 - u) ** 2.6); x = cx - 12 + (r - r0) * 1.05; dx, dy = f.x - x, f.y - cy; q = np.hypot(dx / 0.42, dy); a = np.abs(np.degrees(np.arctan2(dy, dx / 0.42))); w = fat * (1 - u) ** 0.8 * np.clip(1 - (a / 78) ** 2, 0, 1)
                on = (dx > 0) & (np.abs(q - r) <= w) & (grain > (u - 0.45) * 1.3); f.put(on, ORANGE if u > 0.45 else GOLD); f.put(on & (np.abs(q - r) <= w * 0.5), WHITE if u < 0.4 else GOLD)
        for a, v, life, dy in sp:
            if t < life:
                q = math.radians(a); g = lambda s: (cx + math.cos(q) * v * (s - s * s), cy + dy + math.sin(q) * v * (s - s * s) + 220 * s * s); u = t / life
                f.line(*g(t), *g(max(0, t - 0.034)), 1.6 * (1 - 0.4 * u), 0.3, WHITE if u < 0.22 else GOLD if u < 0.55 else ORANGE if u < 0.8 else RUST)
        out.append(f)
    return out, (cx, cy)


def _charge():
    import os, sys
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../rig/tools"); sys.path.insert(0, p)
    import aldric_basic, aldric_charge
    return aldric_basic, aldric_charge


def rush():
    """The run: the air torn along both sides of the shield, long flat lines left hanging where he passed, more and whiter as he gains speed. Origin: his
    place at home, on the floor."""
    B, C = _charge(); rng = np.random.default_rng(19); W, H, ox, gy = 150, 66, 40.0, 60.0; out = []; T0 = 0.14; L = []
    for _ in range(30):
        b = rng.uniform(0.14, 0.45) ** 0.8 * 0.45 ** 0.2; y = gy - rng.choice((rng.uniform(46, 56), rng.uniform(4, 16), rng.uniform(18, 44)), p=(0.42, 0.33, 0.25)); L.append((b, y, rng.uniform(12, 30) * (0.5 + 1.6 * (b - 0.14)), rng.uniform(0.09, 0.17)))
    for i in range(32):
        t = T0 + i / 60; f = Frame(W, H)
        for b, y, l, life in L:
            u = (t - b) / life
            if 0 <= u < 1: x = ox + C.body(b) + 8; f.line(x - l * (1 - u * 0.2), y, x - l * u, y, 0.3, 1.5 * (1 - u) + 0.3, WHITE if u < 0.3 else STEEL if u < 0.65 else GREY)
        out.append(f)
    return out, (ox, gy)


def grind():
    """The slide: his two boots and the enemy's heels plough the flags, white hot under the soles, cooling from the far end, sparks thrown back off them, dust
    rolling ahead of the heels. Origin: the enemy's feet."""
    B, C = _charge(); rng = np.random.default_rng(47); W, H, ox, gy = 170, 56, 92.0, 44.0; out = []; t0, t1 = C.IMPACT, C.HEAVE; col = lambda a: WHITE if a < 0.035 else GOLD if a < 0.10 else ORANGE if a < 0.24 else RUST if a < 0.46 else DARK
    ps = np.array(C.PUSH); him = lambda t: B._ease(C.PRESS, t); foe = lambda t: float(np.interp(t, ps[:, 0], ps[:, 1])) / 4.963
    rows = [(-STOP + 11, 1.0, him), (-STOP - 17, -1.0, him), (3, 0.5, foe), (-9, 2.5, foe)]; ts = np.linspace(t0, t1, 24); jag = rng.uniform(-0.8, 0.8, (4, 24))
    sl = [(rng.integers(0, 4), b, rng.uniform(-150, -62), rng.uniform(70, 150), rng.uniform(1.6, 3.6), rng.uniform(1.4, 2.4), rng.uniform(-10, 10)) for b in np.linspace(t0, t1, 22)]
    sp = [(rng.integers(0, 4), b, rng.uniform(-168, -100), rng.uniform(70, 270), rng.uniform(0.14, 0.36)) for b in np.linspace(t0, t1, 96)]
    P = [(ox + 12 + rng.uniform(-6, 16), rng.uniform(0, 0.16), rng.uniform(30, 150), rng.uniform(1, 11), rng.uniform(1.2, 3.2)) for _ in range(30)]
    for i in range(int((t1 - t0 + 0.62) * 60)):
        t = t0 + i / 60; f = Frame(W, H); fade = max(0.0, (t - t1 - 0.28) / 0.32)
        for r, (x, dy, way) in enumerate(rows):
            for k in range(23):
                a = t - ts[k]
                if a >= 0 and k / 23 >= fade: f.line(ox + x + way(ts[k]), gy + dy + jag[r, k], ox + x + way(ts[k + 1]), gy + dy + jag[r, k + 1], 2.4, 2.4, col(a))
        for r, b, a, v, life in sp:
            s = t - b
            if 0 <= s < life:
                x, dy, way = rows[r]; q = math.radians(a); x0 = ox + x + way(b); g = lambda s: (x0 + math.cos(q) * v * (s - 0.9 * s * s), min(gy + dy, gy + dy + math.sin(q) * v * s + 330 * s * s)); u = s / life
                f.line(*g(s), *g(max(0, s - 0.03)), 1.5, 0.3, WHITE if u < 0.2 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        dust(f, t - t0, P, gy, 0.5)
        for r, b, a, v, w, h, spin in sl:
            s = t - b
            if s > 0:
                x, dy, way = rows[r]; q = math.radians(a); y = gy + dy + math.sin(q) * v * s + 400 * s * s
                if y < gy + dy: x = ox + x + way(b) + math.cos(q) * v * s; k = spin * s; ux, uy = math.cos(k) * w, math.sin(k) * w; f.line(x - ux, y - uy, x + ux, y + uy, h + 1.5, h + 1.5, (38, 36, 46)); f.line(x - ux * 0.8, y - uy * 0.8 - 0.3, x + ux * 0.8, y + uy * 0.8 - 0.3, h, h, D2)
        out.append(f)
    return out, (ox, gy)


def knock():
    """The iron pommel in his face: one hard slim ring, short thick rays leaning on past him, teeth and chips. Origin: where it lands."""
    rng = np.random.default_rng(23); W, H, cx, cy = 96, 84, 38.0, 42.0; out = []
    ray = [(a + rng.uniform(-7, 7), rng.uniform(0.7, 1.25) * (1.35 if -60 < a < 40 else 0.75)) for a in range(-180, 180, 33)]; ch = [(rng.uniform(-80, 5), rng.uniform(80, 230), rng.uniform(0.3, 0.5), rng.uniform(0.9, 1.9)) for _ in range(13)]
    for i in range(30):
        t = i / 60; f = Frame(W, H); u = t / 0.17
        if u < 1:
            r = 5 + 16 * (1 - (1 - u) ** 2.4); m = np.abs(np.hypot((f.x - cx) / 0.7, f.y - cy) - r) <= 1.9 * (1 - u) + 0.35; f.put(m, WHITE if u < 0.35 else GOLD if u < 0.7 else ORANGE)
        v = t / 0.12
        if v < 1:
            for a, l in ray: q = math.radians(a); r0, r1 = 4 + 17 * l * v, 7 + 24 * l * v ** 0.6; f.line(cx + math.cos(q) * r0, cy + math.sin(q) * r0, cx + math.cos(q) * r1, cy + math.sin(q) * r1, 2.6 * (1 - v) + 0.4, 0.4, WHITE if v < 0.5 else GOLD)
        for a, sp, life, r in ch:
            if t < life: q = math.radians(a); f.disc(cx + math.cos(q) * sp * t, cy + math.sin(q) * sp * t + 330 * t * t, r * (1 - 0.4 * t / life), GREY if r < 1.4 else DARK)
        out.append(f)
    return out, (cx, cy)


def round_cut():
    """The second blow: the level sickle of Iron Cut on this clip's way. Origin: the enemy's feet."""
    W, H, ox, gy = 186, 60, 128.0, 52.0; T, P, d = path("round", ox, gy, 35.0 + B_WAY + STOP); out = []
    k = d[:, None]; A0, A2 = P[0], P[-1]; M = np.array([A0[0] * 0.42 + A2[0] * 0.58, max(A0[1], A2[1]) + 22.0]); P = (1 - k) ** 2 * A0 + 2 * k * (1 - k) * M + k ** 2 * A2       # one clean bow, as wide as his blade goes
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); d /= d[-1]
    for i in range(20):
        t = 0.72 + i / 60; f = Frame(W, H); head = float(np.interp(t + 0.024, T, d)); u = min(1.0, max(0.0, (t - 0.80) / 0.17)); tail = 0.94 * u ** 0.8
        if head - tail > 0.12: streak(f, P, tail, head, 4.2 * (1 - u) ** 0.7 + 0.3, ((RUST if u > 0.5 else ORANGE, 1.0), (GOLD if u < 0.6 else ORANGE, 0.74), (WHITE if u < 0.55 else STEEL, 0.5)))
        out.append(f)
    return out, (ox, gy)


def drive():
    """The third: the thrust does not stop with the blade. A slim spear of light runs on off the point, throwing rings of pressure behind it, and burns out
    from its tail. Origin: where the point stands when the arm is out."""
    W, H, cx, cy = 150, 72, 48.0, 36.0; out = []; rng = np.random.default_rng(57); wind = [(rng.uniform(-44, 6), rng.choice((-1, 1)) * rng.uniform(4, 15), rng.uniform(14, 34), rng.uniform(0, 0.05)) for _ in range(12)]
    for i in range(24):
        t = i / 60; f = Frame(W, H); go = 1 - (1 - min(1.0, (t + 0.012) / 0.10)) ** 2.2; b = cx + 82 * go; a = cx - 40 + (82 + 38) * min(1.0, max(0.0, (t - 0.05) / 0.2)) ** 0.9; u = min(1.0, t / 0.3)
        for x, y, l, born in wind:
            s = (t - born) / 0.15
            if 0 <= s < 1: f.line(cx + x + 48 * s, cy + y, cx + x + 48 * s + l * (1 - s), cy + y * 0.75, 0.9, 0.9, STEEL if s < 0.5 else GREY)
        if a < b - 4:
            for w, col in ((5.6, ORANGE), (4.2, GOLD), (2.5, WHITE)): f.line(a, cy, b - 12, cy, 0.3, w * (1 - 0.6 * u), col); f.line(b - 12, cy, b, cy, w * (1 - 0.6 * u), 0.3, col)
        for x, born, r0 in ((4, 0.005, 25), (26, 0.03, 19), (46, 0.055, 13)):
            s = (t - born) / 0.18
            if 0 <= s < 1:
                r = r0 * (0.3 + 0.7 * (1 - (1 - s) ** 2.6)); m = np.abs(np.hypot((f.x - cx - x - 6 * s) / 0.32, f.y - cy) - r) <= 1.8 * (1 - s) + 0.35; f.put(m, WHITE if s < 0.3 else GOLD if s < 0.65 else ORANGE)
        out.append(f)
    return out, (cx, cy)


def split():
    """The thrust splits the floor under it: a crack races from his boot below the enemy and on, white hot at its head, slabs prised up both sides in turn,
    dust off its edges. Origin: the enemy's feet."""
    rng = np.random.default_rng(171); W, H, ox, gy = 196, 72, 78.0, 58.0; out = []; n = 34; xs = np.linspace(ox - 34, ox + 104, n); jag = rng.uniform(-1.6, 1.6, n); RUN = 0.13; born = np.linspace(0, RUN, n)
    col = lambda a: WHITE if a < 0.05 else GOLD if a < 0.13 else ORANGE if a < 0.30 else RUST if a < 0.55 else DARK; arm = [(k, rng.choice((-1, 1)) * rng.uniform(3, 9), rng.uniform(4, 13)) for k in range(2, n - 1, 2)]
    sl = [(rng.uniform(0, 1), rng.uniform(-128, -48), rng.uniform(70, 215), rng.uniform(1.7, 4.2), rng.uniform(1.5, 2.6), rng.uniform(-9, 9)) for _ in range(26)]
    sp = [(rng.uniform(0, 1), rng.uniform(-125, -45), rng.uniform(120, 380), rng.uniform(0.16, 0.42)) for _ in range(40)]; P = [(xs[0] + 138 * k, k * RUN, rng.uniform(-40, 70), rng.uniform(1, 12), rng.uniform(1.3, 3.4)) for k in rng.uniform(0, 1, 34)]
    for i in range(60):
        t = i / 60; f = Frame(W, H); fade = max(0.0, (t - 0.62) / 0.36)
        for k in range(n - 1):
            a = t - born[k]
            if a >= 0 and k / n >= fade: f.line(xs[k], gy + jag[k], xs[k + 1], gy + jag[k + 1], 2.8, 2.8, col(a))
        for k, dy, dx in arm:
            a = t - born[k] - 0.02
            if a >= 0 and k / n >= fade: f.line(xs[k], gy + jag[k], xs[k] + dx, min(H - 2, gy + jag[k] + dy * 0.7), 1.8, 0.8, col(a + 0.04))
        dust(f, t, P, gy, 0.6)
        for k, a, v, life in sp:
            s = t - k * RUN
            if 0 <= s < life:
                q = math.radians(a); x0 = xs[0] + 138 * k; g = lambda s: (x0 + math.cos(q) * v * s, min(gy, gy + math.sin(q) * v * s + 420 * s * s)); u = s / life; f.line(*g(s), *g(max(0, s - 0.032)), 1.6, 0.3, WHITE if u < 0.2 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        for k, a, v, w, h, spin in sl:
            s = t - k * RUN
            if s > 0:
                q = math.radians(a); y = gy + math.sin(q) * v * s + 430 * s * s
                if y < gy: x = xs[0] + 138 * k + math.cos(q) * v * s; m = spin * s; ux, uy = math.cos(m) * w, math.sin(m) * w; f.line(x - ux, y - uy, x + ux, y + uy, h + 1.5, h + 1.5, (38, 36, 46)); f.line(x - ux * 0.8, y - uy * 0.8 - 0.3, x + ux * 0.8, y + uy * 0.8 - 0.3, h, h, D2)
        out.append(f)
    return out, (ox, gy)


def _poly(f, pts, col):
    m = np.ones(f.x.shape, bool); n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); sg = 1 if area > 0 else -1
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]; m &= sg * ((x1 - x0) * (f.y - y0) - (y1 - y0) * (f.x - x0)) >= -0.2
    f.put(m, col)


ROCK = ((30, 29, 38), (62, 64, 76), (96, 99, 112), (142, 145, 156))


def _fang(f, x, gy, h, w, lean):
    """One flag of the floor stood on end: dark rim, a lit edge towards him, a broken tip."""
    tx = x + lean * h; full = [(x - w, gy), (x + w, gy), (tx + w * 0.42, gy - h * 0.93), (tx - w * 0.2, gy - h), (tx - w * 0.62, gy - h * 0.86)]
    _poly(f, [(a + (1.2 if a > x + lean * (gy - b) else -1.2), b - (1.1 if b < gy else 0)) for a, b in full], ROCK[0]); _poly(f, full, ROCK[1])
    _poly(f, [(x - w * 0.15, gy), (x + w * 0.45, gy), (tx + w * 0.1, gy - h * 0.92), (tx - w * 0.2, gy - h * 0.97)], ROCK[2])
    f.line(x - w + 0.6, gy - 1, tx - w * 0.5, gy - h * 0.86, 1.1, 1.1, ROCK[3])


FAR = ((44, 50, 62), (62, 70, 83), (80, 89, 102), (100, 110, 122), (124, 134, 145))          # rim, deep, shade, face, lit: the range behind, in the haze
MID = ((26, 26, 35), (45, 46, 58), (66, 68, 81), (94, 97, 110), (136, 139, 150))
NEAR = ((22, 21, 29), (52, 51, 61), (80, 80, 92), (112, 113, 124), (160, 162, 170))


class Peak:
    """One mountain: a broken outline, spurs that fan down from the top, each lit on its left face and dark on its right, seams across them. It comes up out
    of the floor whole. x: where it stands, h: how high, w: half its foot, tip: how far the top leans, b: when it starts."""

    def __init__(self, seed, x, h, w, tip, b, tones):
        r = np.random.default_rng(seed); self.x, self.h, self.w, self.tip, self.b, self.c = x, h, w, tip, b, tones; n = max(5, int(h / 5))
        ks = np.linspace(0, 1, n + 1); jag = lambda a: np.concatenate([[0], r.uniform(-a, a, n - 1), [0]]); prof = lambda p: (1 - ks) ** p
        self.k, self.l, self.r = ks, prof(r.uniform(0.95, 1.35)) * w + jag(w * 0.10), prof(r.uniform(0.95, 1.35)) * w + jag(w * 0.10)
        m = max(3, int(w / 3.6)); e = np.sort(r.uniform(-0.92, 0.92, m)); self.spur = np.concatenate([[-1.0], e, [1.02]]); self.zig = [jag(0.17) for _ in self.spur]; self.seam = [(r.uniform(0.1, 0.8), r.uniform(-0.9, 0.3), r.uniform(0.25, 0.6), r.uniform(-0.12, 0.12)) for _ in range(int(h / 7))]
        self.ridge = r.uniform(-0.2, 0.25)

    def draw(self, f, gy, up):
        X, Y = f.x, f.y; k = (gy - Y) / self.h + (1 - up); on = (Y <= gy) & (k >= 0) & (k <= 1); cx = self.x + self.tip * k; L, R = np.interp(k, self.k, self.l), np.interp(k, self.k, self.r); dx = X - cx
        rim = on & (dx >= -L - 1.3) & (dx <= R + 1.3) | (Y <= gy) & (k > 1) & (k <= 1 + 1.2 / self.h) & (np.abs(dx) < 1.6); f.put(rim, self.c[0]); on &= (dx >= -L) & (dx <= R); q = np.where(dx < 0, dx / np.maximum(L, 0.7), dx / np.maximum(R, 0.7))
        best = np.full(X.shape, -9.0); right = np.full(X.shape, 9.0)
        for e, z in zip(self.spur, self.zig):
            p = e + np.interp(k, self.k, z); best = np.where(p <= q, np.maximum(best, p), best); right = np.where(p > q, np.minimum(right, p), right)
        s = (q - best) / np.maximum(right - best, 1e-3); west = q < self.ridge + 0.12 * np.sin(k * 17 + self.x)
        t = np.where(west, np.where(s < 0.2, 2, np.where(s < 0.62, 3, 4)), np.where(s < 0.34, 1, np.where(s < 0.78, 2, 3)))         # every spur: dark behind it, lit up to its own edge
        for n in range(1, 5): f.put(on & (t == n), self.c[n])
        for a, b, l, sl in self.seam: f.put(on & (q > b) & (q < b + l) & (np.abs(k - a - sl * (q - b)) < 0.55 / self.h), self.c[1])
        f.put(on & (dx < -L + 1.1) & (k > 0.3), self.c[4])


def _range(peaks, HIT, seed, chunks, scree, W=190, H=120, ox=80.0, gy=106.0, hot=True, frames=66):
    rng = np.random.default_rng(seed); out = []; ch = []; fall = []
    for p in peaks:
        for _ in range(int(chunks * p.h / 30)):
            k = rng.uniform(0.03, 0.95); r = (1 - k) * p.w; ch.append((p.x + p.tip * k + rng.uniform(-r, r), gy - p.h * k, rng.uniform(-172, -8), rng.uniform(50, 270), rng.uniform(1.4, 4.4), rng.uniform(-10, 10), p.c, rng.integers(1, 5)))
        for _ in range(int(scree * p.h / 20)): sd = rng.choice((-1, 1)); fall.append((p, p.b + rng.uniform(0.03, 0.30), sd, rng.uniform(0.35, 0.95), rng.uniform(0.8, 1.9), rng.uniform(60, 130), rng.integers(1, 5)))
    P = [(p.x + rng.uniform(-p.w, p.w), p.b + rng.uniform(0, 0.05), rng.uniform(-60, 60), rng.uniform(0, 12), rng.uniform(1.3, 3.4)) for p in peaks for _ in range(5)] if hot else []
    sp = [(p.x + rng.uniform(-p.w, p.w), p.b + rng.uniform(0, 0.04), rng.uniform(-125, -55), rng.uniform(110, 330), rng.uniform(0.16, 0.4)) for p in peaks for _ in range(5)] if hot else []
    for i in range(frames):
        t = i / 60; f = Frame(W, H); s = t - HIT
        if s < 0:
            for p in peaks:
                u = (t - p.b) / 0.085
                if u > 0: p.draw(f, gy, min(1.0, u) ** 0.55 * (1 - 0.06 * math.sin(min(1.0, max(0.0, (u - 1) / 1.4)) * math.pi)))
                a = t - p.b
                if hot and 0 < a < 0.36: f.line(p.x - p.w, gy + 0.6, p.x + p.w, gy + 0.6, 1.8, 1.4, WHITE if a < 0.05 else GOLD if a < 0.12 else ORANGE if a < 0.24 else RUST)
            for p, b, sd, k, r, v, c in fall:                                                  # stones run down its sides
                a = t - b
                if a > 0:
                    k1 = k - (v * a + 190 * a * a) / p.h
                    if k1 > 0: f.disc(p.x + p.tip * k1 + sd * (1 - k1) * p.w * 0.96, gy - p.h * k1 - 1.0 - 2.4 * abs(math.sin(a * 24)), r, p.c[c])
        for x, b, a, v, life in sp:
            z = t - b
            if 0 <= z < life: q = math.radians(a); g = lambda z: (x + math.cos(q) * v * z, min(gy, gy + math.sin(q) * v * z + 400 * z * z)); u = z / life; f.line(*g(z), *g(max(0, z - 0.032)), 1.5, 0.3, WHITE if u < 0.2 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        dust(f, t, P, gy, 0.6)
        if s >= 0:
            for x, y, a, v, r, spin, c, n in ch:
                q = math.radians(a); y1 = y + math.sin(q) * v * s * 0.8 + 430 * s * s
                if y1 < gy: x1 = x + math.cos(q) * v * s; m = spin * s; pt = [(x1 + math.cos(m + d) * r * e, y1 + math.sin(m + d) * r * e) for d, e in ((0, 1.2), (1.7, 0.8), (3.2, 1.1), (4.6, 0.75))]; _poly(f, [(a + (a - x1) * 0.4, b + (b - y1) * 0.4) for a, b in pt], c[0]); _poly(f, pt, c[n])
        out.append(f)
    return out, (ox, gy)


def range_far():
    """The mountains behind him, tall and pale in the haze: they stand up a moment after the near ones and go down a moment after them."""
    o = 80.0; return _range([Peak(301, o + 58, 58, 27, -3, 0.10, FAR), Peak(302, o - 14, 50, 23, 2, 0.05, FAR), Peak(303, o + 24, 78, 33, 4, 0.075, FAR), Peak(304, o + 84, 34, 18, 2, 0.12, FAR), Peak(305, o - 40, 27, 15, 1, 0.03, FAR)], 0.50, 91, 15, 2, hot=False)


def rear():
    """The shield's point goes into the floor and a mountain answers: foothills run out from it, the peak under the enemy stands up and throws it into the air,
    stones pouring down its sides; the chop (0.48 s later) breaks it to pieces. Origin: the enemy's feet."""
    o = 80.0; mid = [Peak(311, o + 46, 26, 17, 3, 0.085, MID), Peak(312, o - 16, 27, 15, 2, 0.045, MID), Peak(313, o + 13, 45, 24, 5, 0.055, MID), Peak(314, o + 31, 34, 17, 5, 0.075, MID)]
    near = [Peak(320 + n, o - 33 + 14 * n + (n % 2) * 3, (7, 11, 15, 12, 17, 13, 9)[n], (6, 9, 11, 9, 12, 10, 8)[n], 1.5, 0.012 * n, NEAR) for n in range(7)]
    return _range(mid + near, 0.482, 92, 17, 7)


def sunder():
    """The falling cut: one slim sickle from behind his helm over and down into the floor. Origin: the enemy's feet."""
    W, H, ox, gy = 150, 128, 108.0, 116.0; T, P, d = path("sunder", ox, gy, 35.0 + B_WAY + STOP); out = []
    for i in range(24):
        t = 0.985 + i / 60; f = Frame(W, H); head = float(np.interp(t + 0.02, T, d)); u = min(1.0, max(0.0, (t - 1.09) / 0.2)); tail = 0.95 * u ** 0.8
        if head - tail > 0.08: streak(f, P, tail, head, 4.6 * (1 - u) ** 0.7 + 0.3, ((RUST if u > 0.5 else ORANGE, 1.0), (GOLD, 0.76), (WHITE if u < 0.55 else GOLD, 0.48)))
        out.append(f)
    return out, (ox, gy)


def edge_fall():
    """The shield's iron point comes down: a slim sickle on its way, from over his helm into the shoulder. Origin: the enemy's feet."""
    W, H, ox, gy = 96, 100, 62.0, 84.0; T, P, d = path("edge", ox, gy, 35.0 + B_WAY + STOP); out = []
    for i in range(20):
        t = 0.855 + i / 60; f = Frame(W, H); head = float(np.interp(t + 0.022, T, d)); u = min(1.0, max(0.0, (t - 0.925) / 0.17)); tail = 0.94 * u ** 0.8
        if head - tail > 0.1: streak(f, P, tail, head, 4.0 * (1 - u) ** 0.7 + 0.3, ((RUST if u > 0.5 else ORANGE, 1.0), (GOLD, 0.76), (WHITE if u < 0.55 else GOLD, 0.48)))
        out.append(f)
    return out, (ox, gy)


def crush():
    """He is beaten into the floor: the flags dish under him, cracks run out flat and hot, a roll of dust goes out both ways along the ground, slabs hop.
    Origin: the enemy's feet."""
    rng = np.random.default_rng(83); W, H, ox, gy = 184, 64, 92.0, 48.0; out = []; cr = []
    for a, l in ((-178, 62), (-3, 66), (168, 40), (12, 44), (150, 22), (34, 24), (92, 11), (-160, 20), (-22, 20)):
        x, y, q = ox, gy, math.radians(a); pts = [(x, y)]
        for k in range(9): q2 = q + rng.uniform(-0.5, 0.5); x += math.cos(q2) * l / 9; y += math.sin(q2) * l / 9 * 0.45; pts.append((x, min(y, H - 2.0)))
        cr.append(pts)
    P = [(ox + s * rng.uniform(2, 20), 0.0, s * rng.uniform(30, 190), rng.uniform(1, 13), rng.uniform(1.2, 3.4)) for s in (-1, 1) for _ in range(26)]
    sl = [(ox + rng.uniform(-44, 44), rng.uniform(50, 125), rng.uniform(1.6, 3.8), rng.uniform(1.4, 2.4), rng.uniform(-9, 9)) for _ in range(12)]
    for i in range(56):
        t = i / 60; f = Frame(W, H); n = 9 * (1 - (1 - min(1.0, t / 0.09)) ** 2); col = WHITE if t < 0.05 else GOLD if t < 0.12 else ORANGE if t < 0.26 else RUST if t < 0.48 else DARK; gone = max(0.0, (t - 0.66) / 0.26) * 9
        for pts in cr:
            for k in range(9):
                if gone <= k < n: f.line(*pts[k], *pts[k + 1], 2.1 - 0.16 * k, 1.9 - 0.16 * k, col)
        dust(f, t, P, gy, 0.58)
        for x, v, w, h, spin in sl:
            y = gy - v * t + 420 * t * t
            if t > 0.01 and y < gy: r = spin * t; ux, uy = math.cos(r) * w, math.sin(r) * w; f.line(x - ux, y - uy, x + ux, y + uy, h + 1.5, h + 1.5, (38, 36, 46)); f.line(x - ux * 0.8, y - uy * 0.8 - 0.3, x + ux * 0.8, y + uy * 0.8 - 0.3, h, h, D2)
        out.append(f)
    return out, (ox, gy)


BLOOD, GORE, FRESH = (176, 20, 34), (104, 12, 26), (236, 70, 64)


def run_through():
    """The thrust: a slim lance of cold light down the blade and out of his back, a ring of pressure at each side, gone tail first. Origin: the wound."""
    W, H, cx, cy = 150, 60, 70.0, 30.0; out = []; rng = np.random.default_rng(8); wind = [(rng.uniform(-52, 0), rng.choice((-1, 1)) * rng.uniform(5, 13), rng.uniform(12, 30), rng.uniform(0, 0.04)) for _ in range(9)]
    for i in range(20):
        t = i / 60; f = Frame(W, H); a = cx - 56 + 96 * min(1.0, max(0.0, (t - 0.06) / 0.16)) ** 0.8; b = cx - 22 + 74 * min(1.0, (t + 0.012) / 0.03); u = min(1.0, t / 0.24)
        for x, y, l, born in wind:
            s = (t - born) / 0.14
            if 0 <= s < 1: f.line(cx + x + 34 * s, cy + y, cx + x + 34 * s + l * (1 - s), cy + y * 0.8, 0.9, 0.9, STEEL if s < 0.5 else GREY)
        if a < b - 3:
            for w, col in ((5.2, ORANGE), (3.9, GOLD), (2.4, WHITE)): f.line(a, cy, b - 9, cy, 0.4, w * (1 - 0.6 * u), col); f.line(b - 9, cy, b, cy, w * (1 - 0.6 * u), 0.3, col)
        for x, born, r0 in ((cx - 3, 0.02, 15), (cx + 26, 0.035, 21)):
            s = (t - born) / 0.15
            if 0 <= s < 1:
                r = r0 * (0.35 + 0.65 * (1 - (1 - s) ** 2.5)); m = np.abs(np.hypot((f.x - x) / 0.3, f.y - cy) - r) <= 1.7 * (1 - s) + 0.35
                f.put(m, WHITE if s < 0.3 else GOLD if s < 0.65 else ORANGE)
        out.append(f)
    return out, (cx, cy)


def out_of_back():
    """What comes out behind him: the sword's own point, red, for as long as he is on it, blood driven off it in a jet that breaks into drops, and drips
    after. Origin: the wound in front; the back is 20 px behind it."""
    rng = np.random.default_rng(15); W, H, ox, cy, gy = 128, 74, 20.0, 34.0, 66.0; bx = ox + 19.0; out = []; STAY = 0.2
    sp = [(rng.uniform(0, 0.05), rng.uniform(-34, 24), rng.uniform(90, 400), rng.uniform(0.22, 0.46), rng.uniform(0.7, 1.8)) for _ in range(20)]
    dr = [(rng.uniform(0.06, STAY + 0.12), rng.uniform(-3, 9), rng.uniform(0.7, 1.3)) for _ in range(6)]
    for i in range(48):
        t = i / 60; f = Frame(W, H)
        for born, a, v, life, r in sp:
            s = t - born
            if 0 <= s < life:
                q = math.radians(a); g = lambda s: (bx + math.cos(q) * v * (s - 0.8 * s * s), min(gy, cy + math.sin(q) * v * s + 330 * s * s)); x, y = g(s); u = s / life; x1, y1 = g(max(0, s - 0.035))
                if y >= gy: f.line(x - r * 1.6, gy, x + r * 1.6, gy, 1.0, 1.0, GORE)
                else: f.line(x, y, x1, y1, r * 1.5 * (1 - 0.4 * u), 0.4, FRESH if u < 0.25 else BLOOD if u < 0.75 else GORE)
        if t < STAY + 0.03:
            back = max(0.0, (t - STAY + 0.02) / 0.05) * 12; k = min(1.0, (t + 0.017) / 0.025); tip = bx + 13 * k - back
            if tip > bx: f.line(bx - 1, cy, tip - 3, cy, 6.6, 5.8, (27, 21, 34)); f.line(tip - 3, cy, tip + 1.6, cy, 5.8, 0.6, (27, 21, 34)); f.line(bx - 1, cy, tip - 3, cy, 4.2, 3.4, STEEL); f.line(tip - 3, cy, tip, cy, 3.4, 0.5, WHITE); f.line(bx - 1, cy + 1, tip - 4, cy + 1, 2.0, 1.4, BLOOD)
        for born, x, r in dr:
            s = t - born
            if s >= 0:
                y = cy + 2 + 300 * s * s
                if y < gy: f.line(bx + x, y - 2.4 * r, bx + x, y, 0.4, r * 1.3, BLOOD)
                elif t < 0.72: f.line(bx + x - r * 1.5, gy, bx + x + r * 1.5, gy, 1.0, 1.0, GORE)
        out.append(f)
    return out, (ox, cy)


def tear_out():
    """The blade is torn out, up and over his shoulder: a slim red sickle on the way of the point, white where the steel still shines, breaking into drops
    that fly on along it, and a spurt from the wound after it. Origin: the enemy's feet."""
    W, H, ox, gy = 150, 118, 118.0, 104.0; T, P, d = path("tear", ox, gy, 35.0 + B_WAY + STOP); rng = np.random.default_rng(33); out = []; wx, wy = ox - 11.0, gy - 28.0
    dr = []
    for _ in range(16):
        k = rng.uniform(0.05, 0.95); x, y = np.interp(k, d, P[:, 0]), np.interp(k, d, P[:, 1]); x1, y1 = np.interp(k + 0.04, d, P[:, 0]), np.interp(k + 0.04, d, P[:, 1]); q = math.atan2(y1 - y, x1 - x) + rng.uniform(-0.5, 0.5)
        dr.append((float(np.interp(k, d, T)) - T[0] + 0.02, x, y, q, rng.uniform(40, 210), rng.uniform(0.7, 2.0), rng.uniform(0.28, 0.5)))
    for _ in range(11): dr.append((rng.uniform(0, 0.07), wx + rng.uniform(-3, 3), wy, math.radians(rng.uniform(-165, -96)), rng.uniform(60, 260), rng.uniform(0.8, 2.3), rng.uniform(0.3, 0.55)))
    for i in range(44):
        t = i / 60; f = Frame(W, H); head = float(np.interp(T[0] + t + 0.02, T, d)); u = min(1.0, max(0.0, (t - 0.09) / 0.17)); tail = 0.94 * u ** 0.85
        for born, x, y, q, v, r, life in dr:
            s = t - born
            if 0 <= s < life:
                g = lambda s: (x + math.cos(q) * v * s, min(gy, y + math.sin(q) * v * s + 380 * s * s)); a, b = g(s), g(max(0, s - 0.03)); w = s / life
                if a[1] >= gy: f.line(a[0] - r * 1.4, gy, a[0] + r * 1.4, gy, 1.0, 1.0, GORE)
                else: f.line(*a, *b, r * 1.4 * (1 - 0.4 * w), 0.4, FRESH if w < 0.25 else BLOOD if w < 0.75 else GORE)
        if head - tail > 0.08 and u < 1: streak(f, P, tail, head, 4.0 * (1 - u) ** 0.7 + 0.3, ((GORE, 1.0), (BLOOD, 0.8), (FRESH if u > 0.3 else WHITE, 0.42)))
        out.append(f)
    return out, (ox, gy)


B_WAY, STOP = 70.4, 212 / 4.963                          # how far he walks, and where the enemy stands from him then (art px)
ALL = {"iron_cut3": iron_cut, "iron_bite": iron_bite, "riposte": riposte, "furrow": furrow, "shove": shove, "rear": rear, "range_far": range_far, "sunder": sunder, "quake_up": lambda: upheaval(223, 30, 60, -90, 0.0), "sunder_bite": lambda: bite(229, (-168, -12), 60, 150, 110, 70.0, 74.0, 14, 520), "split": split, "knock": knock, "round_cut": round_cut, "drive": drive, "drive_bite": lambda: bite(151, (-38, 30), 54, 140, 100, 36.0, 48.0, 14, 520), "rush": rush, "ram_up": lambda: upheaval(131, 16, 34, -62, 0.0), "grind": grind, "ram_bite": lambda: bite(113, (-70, 40), 40, 130, 100, 44.0, 52.0, 9, 420), "edge_fall": edge_fall, "crush": crush, "slam_up": lambda: upheaval(97, 24, 26, -90, 0.0), "edge_bite": lambda: bite(71, (-172, -8), 46, 130, 92, 60.0, 56.0, 10, 380), "run_through": run_through, "out_of_back": out_of_back, "tear_out": tear_out, "rip": rip, "torn_plates": torn_plates, "upheaval": upheaval, "rip_bite": lambda: bite(52, (-128, -58), 56, 120, 130, 46.0, 96.0)}
if __name__ == "__main__":
    for name in sys.argv[2:] or ALL:
        f, p = ALL[name](); save(Path(sys.argv[1]), name, f, 60, p)
