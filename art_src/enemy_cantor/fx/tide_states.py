"""The black tide in his states, 60 fps, one cell = one art px: python -I tide_states.py <source dir> <out dir>
A tongue of water is drawn as the place of the drops that left one after another along the same throw, so it bends, thins and breaks the way thrown water does."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "rig" / "tools"))
import cut_parts  # noqa: E402
import fxkit as fk  # noqa: E402

INK, ABYSS, TIDE, SURGE, MOON, FOAM = (9, 10, 20), (21, 23, 50), (41, 43, 90), (82, 78, 148), (154, 160, 214), (230, 236, 252)
TAU, FPS, OUT = 2 * math.pi, 60, None


def grain(a, b):
    """0..1, the same for the same whole numbers"""
    v = np.sin(np.floor(a) * 12.9898 + np.floor(b) * 78.233) * 43758.5453; return v - np.floor(v)


def ribbon(f, pts: list, wid: list, light: float = 1.0, seed: int = 0, torn: float = 0.0) -> None:
    """A torn sheet of water along pts (wid = its half width there): flat and dark, its edge uneven, moonlight only in broken glints on the side that looks up. torn 0..1: it opens in holes."""
    P, w = np.array(pts, float), np.array(wid, float); w = np.minimum(w, 0.16 * np.hypot(*np.diff(P, axis=0).T).sum() + 0.2); near = np.full(f.x.shape, 1e9); wa = np.zeros(f.x.shape); up = np.zeros(f.x.shape); run = np.zeros(f.x.shape); s0 = 0.0
    for (x0, y0), (x1, y1), a, b in zip(P, P[1:], w, w[1:]):
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        if L < 1e-3: continue
        u = np.clip(((f.x - x0) * dx + (f.y - y0) * dy) / (L * L), 0, 1); ex, ey = f.x - x0 - u * dx, f.y - y0 - u * dy; d = np.hypot(ex, ey); ww = a + (b - a) * u; q = d - ww; m = q < near
        near[m] = q[m]; wa[m] = ww[m]; up[m] = ey[m] + 0.35 * ex[m]; run[m] = (s0 + u * L)[m]; s0 += L
    near = near + (grain(run / 2.0 + seed, np.sign(up) + 3) - 0.45) * np.clip(wa * 0.7, 0, 1.5); hole = grain(run / 2.6 + seed, near / 1.3 + 9) < torn * 1.1
    f.put((near <= 0.8) & (wa > 0.12) & ~hole, INK); f.put((near <= -0.1) & (wa > 0.35) & ~hole, ABYSS); f.put((near <= -1.0) & (grain(run / 5.0 + seed, up / 1.2 + 40) > 0.62) & ~hole, TIDE)
    e = (near <= 0.1) & (near > -1.0) & (up < 0) & (wa > 0.4) & ~hole; g = grain(run / 3.0 + seed * 3, 7.0); f.put(e & (g > 0.25), SURGE); f.put(e & (g > 1.0 - 0.45 * light), MOON)


def drop(f, x: float, y: float, vx: float, vy: float, r: float) -> None:
    v = max(1.0, math.hypot(vx, vy)); n = min(4.0, v * 0.03) + 0.4; f.line(x - vx / v * n, y - vy / v * n, x + 0.01, y, 0.6, r * 2 + 0.6, INK); f.line(x - vx / v * n * 0.6, y - vy / v * n * 0.6, x + 0.01, y, 0.5, r * 2 - 0.2, TIDE)
    f.put((np.abs(f.x - x) < 0.6) & (np.abs(f.y - y) < 0.6), MOON)


def throw(f, t: float, o: tuple, ang: float, v: float, width: float, tail: float = 0.13, g: float = 260.0, t0: float = 0.0, drag: float = 1.4) -> None:
    """One tongue thrown at t0 from o; it breaks into drops as it gets thin."""
    t -= t0
    if t <= 0.0: return
    a = math.radians(ang); at = lambda q: (o[0] + v * math.cos(a) * (1 - math.exp(-drag * q)) / drag, o[1] + v * math.sin(a) * (1 - math.exp(-drag * q)) / drag + 0.5 * g * q * q)
    old = min(1.0, t / 0.34); b = t * (0.10 + 0.50 * old ** 2); n = 10; qs = [b + (t - b) * i / n for i in range(n + 1)]   # its root lets go late; wide there, a point at the tip
    if old < 1.0: ribbon(f, [at(q) for q in qs], [width * (1 - old ** 1.6) * (1 - i / n) ** 0.75 * min(1.0, 0.35 + i / 3 + (1 - old)) for i in range(n + 1)], 1.0, int(ang * 7 + v) % 97)
    for k in range(3):                                                    # the drops it sheds, a little faster and slower than its head
        q = t * (1.10 - 0.16 * k); life = 0.5 - 0.06 * k
        if 0.1 + 0.04 * k < t < life: x, y = at(q); x2, y2 = at(q - 0.01); drop(f, x + (k - 1) * 1.6, y - k, (x - x2) * 100, (y - y2) * 100, 0.75 * (1 - t / life) + 0.35)


def hit() -> None:
    fr = []; cx, cy = 34.0, 42.0; T = [(-84, 150, 4.0), (-52, 225, 5.0), (-26, 180, 4.6), (-2, 235, 5.0), (26, 165, 4.0), (-128, 105, 3.2)]
    for k in range(33):
        f, t = fk.Frame(104, 86), k / FPS
        for i, (a, v, w) in enumerate(T): throw(f, t, (cx, cy), a, v, w, t0=0.004 * i)
        if k < 7:                                                         # the cut itself: one slim flash across him, then the water
            z = (0.7, 1.0, 1.0, 0.8, 0.55, 0.32, 0.15)[k]; c, s = math.cos(math.radians(-52)), math.sin(math.radians(-52)); L = 21 * z
            for w, col, m in ((4.4, SURGE, 1.0), (2.6, MOON, 0.9), (1.3, FOAM, 0.8)):
                for sg in (-1, 1): f.line(cx, cy, cx + sg * L * m * c, cy + sg * L * m * s, w * z, 0.3, col)
        fr.append(f)
    fk.save(OUT, "tide_hit", fr, FPS, (cx, cy))


def splash() -> None:
    """He drops onto the stones: the pool stands up round his feet in a crown, higher behind the fall, and runs down again."""
    fr = []; cx, cy = 60.0, 44.0; T = [(-106, 215, 4.4), (-122, 175, 4.0), (-136, 215, 4.6), (-154, 175, 3.8), (-74, 205, 4.4), (-58, 170, 4.0), (-44, 225, 4.6), (-25, 175, 3.8)]
    for k in range(34):
        f, t = fk.Frame(120, 54), k / FPS
        for i, (a, v, w) in enumerate(T): s = 1 if a > -90 else -1; throw(f, t, (cx + s * (4 + 5 * (i % 4)), cy), a, v * 0.8, w, g=430.0, t0=0.006 * (i % 3), drag=1.0)
        u = t / 0.42
        if u < 1: R = 8 + 40 * (1 - (1 - u) ** 2); rr = np.hypot(f.x - cx, (f.y - cy) * 4.4); br = np.sin(np.arctan2((f.y - cy) * 4.4, f.x - cx) * 7) > -1.05 + 1.5 * u * u; br &= (f.y > cy) | (np.abs(f.x - cx) > R * 0.55); f.put((np.abs(rr - R) < 2.6 * (1 - u) + 0.8) & br, TIDE if u > 0.5 else SURGE); f.put((np.abs(rr - R) < 1.0 * (1 - u) + 0.3) & br & (u < 0.55), FOAM if u < 0.25 else MOON)
        f.put(f.y > cy + 7, (0, 0, 0), 0); fr.append(f)
    fk.save(OUT, "tide_splash", fr, FPS, (cx, cy))


def water(f, cx, cy, R, T, shine=1.0) -> None:
    """The pool of tide.py at radius R (29.5 = its full size)."""
    if R < 1.5: return
    k = R / 29.5; dx, dy = f.x - cx, (f.y - cy) * 5.2; ang = np.arctan2(dy, dx); rad = np.hypot(dx, dy); edge = R + k * (1.5 * np.sin(ang * 2 + T) + 1.3 * np.sin(ang * 5 - 2 * T) + 1.4 * np.sin(ang * 9 + T)) + 1.0 * min(1, k * 1.5) * np.sin(f.x * 0.9 + 2 * T)
    f.put(rad <= edge, INK); f.put(rad <= edge - 3.4, ABYSS); f.put(rad <= edge * 0.62 + 2 * np.sin(ang * 4 - T), INK); flow = np.sin(f.x * 0.21 + np.floor(f.y) * 2.3 - T) + np.sin(f.x * 0.11 - np.floor(f.y) * 1.1 + T)
    f.put((rad <= edge - 3) & (flow > 1.25), TIDE); f.put((rad <= edge - 4) & (flow > 1.72 + (1 - shine)), SURGE); front = (rad <= edge) & (rad > edge - 5.0) & (dy > 7 * k); f.put(front, TIDE); q = np.sin(f.x * 0.33 - T); f.put(front & (q > 0.35), SURGE); f.put(front & (q > 0.93), MOON)


SMALL = 13.0


def pools() -> None:
    W, H, cx, cy = 104, 18, 52.0, 8.0; fr = []
    for k in range(36):                                                   # it runs away over the stones: a torn sheet goes out and thins, the middle shrinks
        f, u = fk.Frame(W, H), k / 36; T = 4.0 * u; R = 29.5 + 18 * (1 - (1 - u) ** 2.2); dx, dy = f.x - cx, (f.y - cy) * 5.2; ang = np.arctan2(dy, dx); rad = np.hypot(dx, dy); hole = np.sin(ang * 6 + 1) * 0.5 + np.sin(ang * 13) * 0.3 + np.sin(f.x * 0.7 + np.floor(f.y) * 2.1) * 0.45
        ring = (rad <= R) & (rad > R * (0.25 + 0.75 * u) - 2) & (hole > -1.3 + 2.4 * u); f.put(ring, INK if u > 0.6 else ABYSS); f.put(ring & (rad > R - 3.2), TIDE); f.put(ring & (rad > R - 1.7) & (hole > 0.0) & (u < 0.75), SURGE); water(f, cx, cy, 29.5 + (SMALL - 29.5) * min(1.0, u * 1.15) ** 0.7, T); fr.append(f)
    fk.save(OUT, "tide_drain", fr, FPS, (cx, cy)); fr = []
    for k in range(96):                                                   # what is left: nearly still, one ring where the moon drips
        f, u = fk.Frame(W, H), (k // 6) * 6 / 96; water(f, cx, cy, SMALL, u * TAU, 0.6); fr.append(f)
    fk.save(OUT, "tide_still", fr, FPS, (cx, cy), True); fr = []
    for k in range(27):                                                   # it comes back in from all sides
        f, u = fk.Frame(W, H), k / 27; water(f, cx, cy, SMALL + (29.5 - SMALL) * u ** 1.4, 3.0 * u); dx, dy = f.x - cx, (f.y - cy) * 5.2; rad = np.hypot(dx, dy); ang = np.arctan2(dy, dx)
        for q0 in (0.0, 0.28):
            q = (u - q0) / 0.62
            if 0 < q < 1: R = 48 - 24 * q; m = (np.abs(rad - R - 2 * np.sin(ang * 3 + q0 * 9)) < 1.6 + q) & (np.sin(ang * 4 + q0 * 20) > 0.2 - 0.9 * q); f.put(m, TIDE); f.put(m & (np.abs(rad - R) < 0.8), SURGE)
        fr.append(f)
    fk.save(OUT, "tide_rise", fr, FPS, (cx, cy))


def lift() -> None:
    """Two ribbons of water climb round him, wide at the pool and close at the helm; one sheet runs behind him, one before."""
    W, H, cx, cy = 84, 82, 42.0, 74.0; sheets = {-1: [], 1: []}; N = 42
    for k in range(N):
        u = k / N; F = {-1: fk.Frame(W, H), 1: fk.Frame(W, H)}
        for arm in (0, 1):
            head = min(1.0, u * 1.7) ; tail = max(0.0, u * 1.7 - 0.62); n = 40; run = []
            for i in range(n + 1):
                s = tail + (head - tail) * i / n; a = arm * math.pi + s * 2.4 * math.pi + u * 1.5; R = 27 * (1 - 0.52 * s); run.append((cx + R * math.cos(a), cy - 64 * s ** 1.05 + 4.0 * math.sin(a), math.sin(a), 3.6 * (i / n) ** 0.6 * min(1.0, (1 - i / n) * 5 + 0.05) * (1 - 0.45 * s) * min(1, (1 - u) * 3.5)))
            for sg in (-1, 1):
                seg = []
                for p in run + [None]:
                    if p is not None and p[2] * sg >= -0.02: seg.append(p); continue
                    if len(seg) > 1: ribbon(F[sg], [q[:2] for q in seg], [q[3] for q in seg], 1.0 if sg > 0 else 0.4, arm * 31, max(0.0, u - 0.6))
                    seg = []
        for sg in (-1, 1): sheets[sg].append(F[sg])
    fk.save(OUT, "tide_lift_b", sheets[-1], FPS, (cx, cy)); fk.save(OUT, "tide_lift_f", sheets[1], FPS, (cx, cy))


def daze() -> None:
    fr, N = [], 96
    for k in range(N):                                                    # three drops with their wakes, running round the helm
        f = fk.Frame(56, 26); cx, cy = 28.0, 14.0; arcs = []
        for i in range(3):
            pts = [(q := TAU * (k / N + i / 3 - 0.17 * (1 - j / 10)), 1.7 * (j / 10) ** 0.9) for j in range(11)]; arcs.append((math.sin(pts[-1][0]), [(cx + 13.5 * math.cos(q), cy + 4.0 * math.sin(q)) for q, _ in pts], [w for _, w in pts]))
        for dep, p, w in sorted(arcs, key=lambda a: a[0]): ribbon(f, p, w, 1.0 if dep > -0.4 else 0.5); f.put(np.hypot(f.x - p[-1][0], f.y - p[-1][1]) < 1.1, FOAM if dep > -0.4 else SURGE)
        fr.append(f)
    fk.save(OUT, "tide_daze", fr, FPS, (28.0, 14.0), True)


def orb_cells() -> tuple:
    _, _, parts, _ = cut_parts.cut(Path(sys.argv[1])); orb = parts["orb"]; lum = orb[..., :3].astype(int).sum(2); on = orb[..., 3] > 0; yy, xx = np.mgrid[0:64, 0:64]; r = np.hypot(xx + 0.5 - 10.0, yy + 0.5 - 14.5); return orb, (on & (r <= 4.6)) | (on & (lum > 560))


def dry() -> None:
    """The dead moon with the tide gone: what is left of the water hangs off it and runs down in slow strings."""
    orb, keep = orb_cells(); W, H, cx, cy = 20, 34, 10.0, 9.5; fr = []; N = 96; ys, xs = np.nonzero(keep)
    for k in range(N):
        f = fk.Frame(W, H); rad = np.hypot(f.x - cx, f.y - cy); f.put(rad <= 5.9, INK)
        for i, (x, L, ph) in enumerate(((6.5, 8, 0.0), (9.5, 13, 0.4), (12.5, 9, 0.7))):
            u = (k / N + ph) % 1.0; n = L * min(1.0, u * 1.6); y0 = cy + 4.0
            if u < 0.03: continue
            if u < 0.62: f.line(x, y0, x, y0 + n, 2.6, 0.9, INK); f.line(x, y0, x, y0 + n * 0.8, 1.2, 0.6, TIDE); f.put(np.hypot(f.x - x, f.y - y0 - n) < 0.9, SURGE)
            else: q = (u - 0.62) / 0.38; m = L * (1 - q); f.line(x, y0, x, y0 + m * 0.5 + 0.5, 2.2, 0.8, INK); y = y0 + L + 26 * q * q; f.put((np.abs(f.x - x) < 0.9) & (f.y > y - 2 - 2 * q) & (f.y <= y), TIDE); f.put((np.abs(f.x - x) < 0.6) & (np.abs(f.y - y) < 0.6), MOON)
        for y, x in zip(ys, xs): f.a[int(y - 14.5 + cy + 0.01), int(x - 10.0 + cx + 0.01)] = orb[y, x]
        fr.append(f)
    fk.save(OUT, "moon_dry", fr, FPS, (cx, cy), True)


def take() -> None:
    """The tide comes for him (2.2 s; pivot = his feet): the puddle spreads, water runs up from it and off his body into the moon, the moon swells, closes to a drop, and it falls."""
    orb, keep = orb_cells(); ys, xs = np.nonzero(keep); r = np.random.default_rng(21); W, H, cx, cy = 104, 92, 48.0, 78.0; mx, my = cx - 26.6, cy - 46.5; fr = []; D = 2.2; N = int(D * FPS); FEED = []
    for i in range(20): body = i % 3 != 0; FEED.append((cx + (r.uniform(-11, 12) if body else r.uniform(-22, 26)), cy - (r.uniform(8, 48) if body else 0), 0.12 + 0.66 * i / 20, r.uniform(0.40, 0.52), r.uniform(1.6, 3.0), r.uniform(-30, 14)))
    for k in range(N):
        f, t = fk.Frame(W, H), k / FPS; grow = np.clip((t - 0.25) / 0.9, 0, 1); shut = np.clip((t - 1.36) / 0.22, 0, 1); fall = (t - 1.60) / 0.24; end = (t - 1.84) / 0.36
        R = SMALL + 13 * min(1, t / 0.4) * (1 if t < 0.4 else max(0.0, 1 - (t - 0.4) / 1.6) ** 0.6 if t < 2.0 else 0.0) - (SMALL * max(0.0, (t - 1.7) / 0.5)); water(f, cx, cy, max(0.0, R), t * 3)
        for n, (x0, y0, t0, life, w, bend) in enumerate(FEED):                            # each stream leaves slowly, then the moon has it: a long S that ends in the disc
            u = (t - t0) / life
            if not 0 < u < 1.8: continue
            hd, tl = min(1.0, u) ** 1.7, min(1.0, max(0.0, u - 0.68)) ** 1.5
            if hd - tl < 0.03: continue
            pts = [];
            for j in range(13): s = tl + (hd - tl) * j / 12; sx = bend * math.sin(math.pi * s ** 0.8) * (1 + 0.25 * math.sin(s * 7 - t * 9 + n)); pts.append((x0 + (mx - x0) * s ** 1.25 + sx * 0.35, y0 + (my - y0) * s + sx * (1 - s)))
            ribbon(f, pts, [w * min(1.0, (j / 12) * 2.2) ** 0.8 * min(1.0, (1 - j / 12) * 4 + (0.6 if hd >= 1 else 0.05)) for j in range(13)], 1.0, n * 5)
        Q = 4.7 * (1 + 1.05 * grow ** 0.7) * (1 - shut ** 1.6)
        if Q > 0.9:
            dx, dy = f.x - mx, f.y - my; rad, ang = np.hypot(dx, dy), np.arctan2(dy, dx); L = (2.0 + 9.0 * grow) * (1 - shut)
            for g, col in ((0.75, INK), (0.0, ABYSS), (-0.75, TIDE)):
                for i in range(5): s = np.clip((rad - Q + 0.6) / max(L, 0.1), 0, 1.3); c = -t * 5.0 + i * TAU / 5 - 1.5 * s; off = (ang - c + math.pi) % TAU - math.pi; wd = (2.4 + 1.4 * grow) * np.clip(1 - s, 0, None) ** 0.75 + g; f.put((rad > Q - 1) & (s < 1) & (np.abs(off) * rad <= wd), col); f.put((g < 0) & (rad > Q) & (s < 0.7) & (off * rad < wd + 0.9) & (off * rad >= wd - 0.35), SURGE)
            f.put(rad <= Q + 1.0, INK); f.put(rad <= Q, FOAM); f.put(rad <= Q - 1.15 - 0.4 * grow, (5, 5, 11)); f.put((np.abs((ang + t * 4 + math.pi) % TAU - math.pi) < 0.35) & (rad <= Q) & (rad > Q - 1.6), MOON)
        if 0 <= shut < 1 and shut > 0.75 or 0 <= fall < 0.12: drop(f, mx, my, 0, 30, 1.6)
        elif 0.12 <= fall < 1: y = my + (cy - my) * fall ** 2; drop(f, mx, y, 0, 60 + 140 * fall, 1.5)
        if 0 <= end < 1:
            for d0 in (0.0, 0.3):
                q = (end - d0) / 0.7
                if 0 < q < 1: rr = np.hypot(f.x - mx, (f.y - cy) * 4.4); f.put((np.abs(rr - 2 - 17 * q ** 0.7) < 1.5 * (1 - q) + 0.4) & (np.sin(np.arctan2((f.y - cy), f.x - mx) * 5) > -1.05 + 1.9 * q), FOAM if q < 0.25 else MOON if q < 0.5 else SURGE)
            for sg in (-1, 1): e = end * 0.36; drop(f, mx + sg * 34 * e, cy - 60 * e + 330 * e * e, 0, 40, 0.7 * (1 - end)) if end < 0.5 else None
        fr.append(f)
    fk.save(OUT, "tide_take", fr, FPS, (cx, cy))


if __name__ == "__main__":
    OUT = Path(sys.argv[2]); todo = sys.argv[3:] or ["hit", "splash", "pools", "lift", "daze", "dry", "take"]
    for n in todo: globals()[n]()
