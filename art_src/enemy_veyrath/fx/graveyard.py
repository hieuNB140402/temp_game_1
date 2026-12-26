"""Graveyard Miasma Rain, redone in black smoke and the dead (2026-12-27), 60 fps, px 4.96: python -I graveyard.py <rig dir> <out dir> [names]
  gy_1 3 4             the scythe's cuts (reaper.cut); pivot = the rig point "base"
  gy_field_back/_front the floor gives up its headstones (tomb.py): they push up through broken earth, stand (one picture, named many times), sink again (3.9 s; pivot = the hero's feet)
  gy_rain              black rain and its splashes across the arena (0.8 s loop; same pivot)
  gy_tide_back/_front  the tide of miasma, the dead swept along in it; it breaks after 0.4 s (pivot = the foot of its front)
  gy_choke_back/_front it lands: smoke and the dead winding up round him (0.9 s; the hero's feet)
  gy_spears_back/_front the floor cracks for TELL s, then splintered bones burst up round him and crumble (1.3 s; same pivot); gy_run: a small one, the line that runs to him
  gy_risen_back/_front it lands: two of the buried climb out beside him and tear at him (1.15 s; same pivot)
  gy_reaper            death.py's reaper flying left, his hem going to smoke (0.6 s loop; pivot = the point of his scythe)
  gy_reap_back/_front  it lands: cut through (0.8 s; the hero's feet)     gy_burst  parried: he bursts into rags (0.7 s; pivot = the blade)
  gy_mark              one mark of miasma: a little dead face in a wreath of soot (0.5 s loop; pivot = its middle)"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import death  # noqa: E402
import tomb  # noqa: E402
import wronged  # noqa: E402
from fxkit import Frame, save  # noqa: E402
from reaper import ONLY, OUT, cut  # noqa: E402
from shroud import BONE, COAL, DUSK, EDGE, FPS, RIM, SOOT, VOID, Air, arm, face, paint  # noqa: E402
from solid import lay  # noqa: E402

TELL = 0.54
EARTH = ((14, 11, 16), (30, 25, 30), (48, 41, 45), (70, 62, 63))


def mound(f, x, y, w, h, seed, only=None):
    """Broken earth heaped at the foot of a stone."""
    r = np.random.default_rng(seed); xs = np.linspace(-w, w, 15); top = h * np.sqrt(np.clip(1 - (xs / w) ** 2, 0, 1)) * r.uniform(0.6, 1.25, 15); u = f.x - x; a = np.interp(u, xs, top, 0, 0); on = (np.abs(u) < w) & (f.y > y - a) & (f.y < y + 1.5 + 0.3 * a)
    if only is not None: on &= only
    g = nd.gaussian_filter(r.standard_normal(u.shape), 0.9); g /= g.std(); f.put(nd.binary_dilation(on) & ~on & (f.y < y + 1), VOID); f.put(on, EARTH[1]); f.put(on & (g > 0.5) & (f.y < y - 0.2 * a), EARTH[2]); f.put(on & (g > 1.35), EARTH[3]); f.put(on & ((g < -0.7) | (f.y > y)), EARTH[0])


def field():
    W, H, cx, gy = 246, 82, 62, 62; L = 3.9; r = np.random.default_rng(21); bk, ft = [], []
    back = [(-42, -11, 1, 26, 0.02), (-19, -14, 0, 24, 0.10), (6, -13, 3, 22, 0.05), (31, -12, 2, 24, 0.14), (52, -14, 1, 23, 0.03), (74, -11, 0, 27, 0.11), (97, -14, 4, 25, 0.07), (117, -12, 3, 26, 0.0), (141, -13, 2, 25, 0.12), (158, -11, 1, 28, 0.06), (174, -14, 0, 24, 0.04)]
    front = [(-38, 11, 2, 24, 0.12), (48, 13, 4, 21, 0.09), (86, 12, 2, 23, 0.16), (152, 12, 0, 22, 0.10)]; back.insert(0, (-55, -13, 3, 23, 0.08))
    items = [(x, y, *tomb.stone(k, 30 + i, u, r.uniform(-0.13, 0.13)), t0, i, u) for i, (x, y, k, u, t0) in enumerate(back + front)]; A, C = (Air(W, H, q, gy + 12, up=-14.0, curl=13.0, thin=2.6, drag=2.6, stir=26.0) for q in (91, 93)); still = None
    for k in range(int(L * 60)):
        t = k / FPS
        if still is not None and 1.0 <= t < 3.45: bk.append(still[0]); ft.append(still[1]); continue
        b, f = Frame(W, H), Frame(W, H); quiet = 0.62 < t < 3.45
        for n, (x, y, T, moss, (px, py), t0, i, u) in enumerate(items):
            g, air = (b, A) if n < len(back) else (f, C); q = min(1.0, max(0.0, t - t0) / 0.20); up = 1 - (1 - q) ** 2.2; up -= 0.10 * math.sin(min(1, max(0, t - t0 - 0.2) / 0.12) * math.pi) * (q >= 1) * 0.5; up *= 1 - min(1, max(0.0, t - 3.45 - 0.4 * t0) / 0.30) ** 1.6
            if up <= 0.02: continue
            X, Y = cx + x, gy + y; wob = (0.8 if k % 4 < 2 else -0.8) if 0 < q < 1 or t > 3.45 else 0; lay(g, T, X + wob, Y + (1 - up) * u * 1.6, px, py, tomb.GREY if n >= len(back) else tomb.GREY[:4] + (tomb.GREY[3],), g.y < Y + 1, moss, tomb.MOSS); mound(g, X, Y, u * 0.62 * min(1, 0.5 + up), 3.6 * up, 60 + i)
            if 0 < t - t0 < 0.16 and not quiet: air.blow(X + (6 if k % 2 else -6), Y - 1, 3.0, 1.1, 90 * (1 if k % 2 else -1), -90, 1.1)
            if t - t0 < 0.42 and t < 1:                                                       # clods thrown aside as it comes
                for j in range(3): v = (j - 1) * 46 + 9 * (i % 3); s = t - t0; hx, hy = X + (j - 1) * u * 0.4 + v * s, Y - 1 - (62 + 14 * j) * s + 300 * s * s; (g.disc(hx, hy, 1.7, VOID), g.disc(hx, hy, 1.0, EARTH[2])) if hy < Y + 2 and s > 0 else None
        for air, g in ((A, b), (C, f)):
            if t < 1.0: air.step(); paint(g, air, bite=max(0.0, (t - 0.3) / 0.5) * 1.3)
        if t >= 1.0 and still is None: still = (b, f)
        bk.append(b); ft.append(f)
    save(OUT, "gy_field_back", bk, FPS, (cx, gy)); save(OUT, "gy_field_front", ft, FPS, (cx, gy))


def rain():
    W, H, cx, gy = 246, 176, 62, 160; T = 0.8; r = np.random.default_rng(33); fr = []; D = [(r.uniform(-10, W + 20), r.uniform(0, 1), r.integers(2, 4), r.uniform(5, 10), r.uniform(-15, 13), r.uniform(0, 1)) for _ in range(84)]
    for k in range(48):
        t = k / 48; f = Frame(W, H)
        for x0, p0, n, L, gd, tone in D:
            u = (t * n + p0) % 1.0; end = gy + gd; y = -12 + (end + 12) * u * 1.12; x = x0 - 0.16 * y
            if y < end: f.line(x + 0.16 * L, y - L, x, y, 0.9, 1.1, COAL if tone < 0.45 else DUSK if tone < 0.8 else RIM); f.put((np.floor(f.x) == math.floor(x)) & (np.floor(f.y) == math.floor(y)), SOOT)
            else:                                                                             # a splash: two specks thrown up
                s = (y - end) / (0.12 * (end + 12)); X = x0 - 0.16 * end
                if s < 1: [f.put((np.abs(f.x - X - q * 3.2 * s) < 0.8) & (np.abs(f.y - end + 4.5 * s * (1 - s) * 2) < 0.8), DUSK) for q in (-1, 1)]
        fr.append(f)
    save(OUT, "gy_rain", fr, FPS, (cx, gy), True)


def tide():
    W, H, px, gy = 190, 112, 58, 94; A, C = Air(W, H, 41, gy + 2, up=-26.0, curl=18.0, thin=1.05, drag=1.3, stir=42.0), Air(W, H, 43, gy + 9, up=-18.0, curl=16.0, thin=1.5, drag=1.7, stir=36.0); bk, ft = [], []; dead = [(15, 34, 13.0, 0.0), (38, 22, 12.0, 1.7), (30, 47, 11.0, 3.1), (64, 14, 11.0, 4.4), (88, 10, 9.5, 5.6)]
    for k in range(52):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); go = min(1.0, t / 0.1); live = t < 0.42
        if live:                                                                              # in the frame that rides with it, the smoke streams back from a front that curls over
            for i in range(13): h = i / 12; A.blow(px + 3 + 26 * h * h - 10 * math.sin(h * math.pi) + 2 * math.sin(t * 40 + i), gy - 2 - 52 * h * go, 6.0 - 1.6 * h, 1.15, 230 - 330 * h, -70 + 60 * h + 50 * math.sin(t * 34 + i), 0.9)
            for i in range(5): A.blow(px + 34 + 22 * i, gy - 3 - (14 - 2 * i) * go * (0.7 + 0.3 * math.sin(t * 25 + i * 2)), 5.0, 0.8, 200, -40, 1.0); C.blow(px + 6 + 24 * i, gy + 6, 3.6, 0.9, 190, -30, 1.0)
        elif t < 0.5:
            for i in range(8): A.blow(px - 6 + 6 * i, gy - 6 - 6 * i, 5.0, 0.9, -330 + 24 * i, -120, 0.9)
        A.step(); C.step()
        for q in (A, C): q.d *= np.clip((W - 2 - q.x) / 26, 0, 1) ** 0.4
        on = paint(b, A, bite=max(0.0, (t - 0.44) / 0.40) * 1.25); wide = nd.binary_dilation(on, iterations=3)
        for i, (x, h, z, ph) in enumerate(dead):
            if t < 0.05 + 0.02 * i or t > 0.74: continue
            late = max(0.0, t - 0.42); X = px + x - 2 + 3 * math.sin(t * 9 + ph) - 120 * late, ; X = X[0]; Y = gy - h * go + 3 * math.sin(t * 11 + ph) - 40 * late; g = math.pi + 0.35 + 0.25 * math.sin(t * 8 + ph); dim = (0 if i < 3 else 1) + (late > 0.12) + (late > 0.22)
            arm(b, X + 3, Y + 6, math.pi - 0.15 + 0.3 * math.sin(t * 10 + ph), z * 2.7, 0.3, 2.5, 0.2, min(2, dim), None if late < 0.1 else wide, 1 if i % 2 else -1, seed=30 + i); face(b, X, Y, z, g - 0.9, 0.6 + 0.2 * math.sin(t * 22 + ph), min(2, dim), 1.35, None if late < 0.1 else wide, -1)
        paint(f, C, bite=max(0.0, (t - 0.42) / 0.38) * 1.3)
        b.put(b.y > gy + 3, (0, 0, 0), 0); f.put(f.y > gy + 13, (0, 0, 0), 0); bk.append(b); ft.append(f)
    save(OUT, "gy_tide_back", bk, FPS, (px, gy)); save(OUT, "gy_tide_front", ft, FPS, (px, gy))


def choke():
    W, H, cx, gy = 120, 116, 60, 100; A, C = (Air(W, H, q, gy + 3, up=-40.0, curl=15.0, thin=1.5, drag=1.7, stir=32.0) for q in (51, 53)); bk, ft = [], []
    for k in range(54):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); near_, far_ = [], []
        for i in range(3):                                                                    # three of them wind up round him and close at his throat
            a = i * 2.094 + 0.6 + 11.5 * t; h = 6 + 66 * min(1, t / 0.5) - 5 * i; R = 27 - 11 * min(1, t / 0.55); x, z = cx + R * math.cos(a), math.sin(a); (near_ if z > 0.15 else far_).append((x, gy - h, a, i))
            if t < 0.46: [(C if math.sin(a - q * 0.5) > 0 else A).blow(cx + (R + 1) * math.cos(a - q * 0.5), gy - h + 7 * q, 4.6 - 0.8 * q, 1.05, -R * 11 * math.sin(a), -120, 0.8) for q in (0, 1, 2)]
        A.step(); C.step(); bite = max(0.0, (t - 0.36) / 0.52) * 1.25; on = paint(b, A, bite=bite); onf = paint(f, C, bite=min(1.3, bite * 1.2 + 0.1)); dim = 0 if t < 0.46 else 1 if t < 0.62 else 2
        if 0.03 < t < 0.76:
            for g, L, m in ((b, far_, on), (f, near_, onf)):
                only = None if t < 0.5 else nd.binary_dilation(m, iterations=3)
                for x, y, a, i in L: s = -1 if math.sin(a) > 0 else 1; arm(g, x, y + 4, (math.pi if s < 0 else 0.0) - 0.35 * s, 24, 0.3, 2.3, 0.4, dim, only, s, seed=41 + i); face(g, x, y, 10.5, -math.pi / 2 + 0.4 * s, 0.6, dim, 1.35, only, s)
        bk.append(b); ft.append(f)
    save(OUT, "gy_choke_back", bk, FPS, (cx, gy)); save(OUT, "gy_choke_front", ft, FPS, (cx, gy))


def splinter(f, x, gy, h, a, w, seed, only):
    """A long bone broken to a point, driven up out of the floor: the shaft with its knob or its marrow, a ragged point."""
    r = np.random.default_rng(seed); n = 7; bend = r.uniform(-0.18, 0.18); P = [(x, gy)]
    for i in range(n): g = a + bend * i / n; P.append((P[-1][0] + h / n * math.cos(g), P[-1][1] + h / n * math.sin(g)))
    wd = lambda i: max(0.5, w * (1 - (i / n) ** 1.7) + 0.35 * math.sin(i * 2 + seed)); T = Frame(f.a.shape[1], f.a.shape[0]); lit = -1 if a < -math.pi / 2 else 1; nx, ny = -math.sin(a), math.cos(a)
    for i in range(n): T.line(*P[i], *P[i + 1], wd(i) + 2.0, wd(i + 1) + 1.8, VOID)
    for i in range(n): T.line(*P[i], *P[i + 1], wd(i), wd(i + 1), BONE[1])
    for s, q, c in ((-0.22, 0.45, BONE[2]), (0.36, 0.22, BONE[0]), (-0.34, 0.16, BONE[3])):
        for i in range(n - (c == BONE[3]) * 2): v, z = wd(i), wd(i + 1); T.line(P[i][0] - nx * v * s * -1, P[i][1] - ny * v * s * -1, P[i + 1][0] + nx * z * s, P[i + 1][1] + ny * z * s, max(0.6, v * q), max(0.5, z * q), c)
    i = 3; T.line(P[i][0], P[i][1], P[i][0] + 0.7 * w * nx, P[i][1] + 0.7 * w * ny + 1, 0.8, 0.5, VOID); m = (T.a[..., 3] > 0) & only; f.a[m] = T.a[m]


def spears(name, bones, L, tell, wide, size, power=1.0, seed=61):
    W, H, cx, gy = size; A, C = Air(W, H, seed, gy + 2, up=-40.0, curl=17.0, thin=1.5, drag=2.0, stir=36.0), Air(W, H, seed + 2, gy + 8, up=-24.0, curl=15.0, thin=2.2, drag=2.4, stir=28.0); r = np.random.default_rng(seed); bk, ft = [], []
    seams = [(-1, r.uniform(0.7, 1.0)), (1, r.uniform(0.7, 1.0)), (-1, 0.55), (1, 0.5)]; zig = r.uniform(-1, 1, (4, 9)); clods = [(r.uniform(-1, 1), r.uniform(60, 190), r.uniform(1.0, 2.3), r.uniform(-60, 60)) for _ in range(int(16 * power))]
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); s = t - tell; crack = min(1.0, t / max(0.1, tell * 0.8)); fade = 1 - max(0.0, (t - L + 0.28) / 0.28)
        for i, (sd, ln) in enumerate(seams):                                                  # the floor cracks; dark breath comes out
            for j in range(8):
                if (j + 1) / 8 > crack * fade: break
                p = lambda q: (cx + sd * (2 + wide * ln * q / 8), gy + (4.6 if i > 1 else -1.0) + 1.9 * zig[i][q] * (q > 0)); g = f if i > 1 else b; g.line(*p(j), *p(j + 1), 2.8 - 0.25 * j, 2.6 - 0.25 * j, VOID); g.line(p(j)[0], p(j)[1] + 1.3, p(j + 1)[0], p(j + 1)[1] + 1.3, 0.8, 0.6, (92, 90, 104))
        if s < 0 and k % 5 < 2: A.blow(cx + r.uniform(-wide, wide) * crack * 0.8, gy - 1, 2.2, 0.8, 0, -90, 1.1)
        if 0 <= s < 0.09:
            for x in np.linspace(-wide, wide, int(7 * power) + 2): A.blow(cx + x, gy - 3 - 300 * s, 4.4, 1.25, x * 3.4, -330, 0.9)
            for q in (-1, 1): C.blow(cx + q * (wide * 0.5 + 260 * s), gy + 4, 3.8, 1.15, q * 330, -24, 0.9)
        A.step(); C.step(); paint(b, A, bite=max(0.0, (s - 0.18) / 0.5) * 1.25)
        for i, (x, h, a, w, near) in enumerate(bones):
            q = s - 0.012 * (i % 4)
            if q < 0: continue
            up = min(1.0, q / 0.045) * (1 + 0.10 * math.exp(-q * 26) * math.sin(q * 70)); down = max(0.0, (s - 0.40 - 0.02 * (i % 5)) / 0.26); g = f if near else b; y = gy + (6 if near else 0); H_ = h * up * (1 - down ** 1.5)
            if H_ > 4: splinter(g, cx + x, y + 2, H_, a, w, 70 + i, g.y < y + 1.5)
        if s > 0:
            for i, (u, v, z, vx) in enumerate(clods):
                X, Y = cx + u * wide + vx * s, gy - v * s + 340 * s * s
                if Y < gy + 3: g = f if i % 3 == 0 else b; q = i * 1.3 + 9 * s; ux, uy = z * 0.8 * math.cos(q), z * 0.8 * math.sin(q); g.line(X - ux, Y - uy, X + ux, Y + uy, 2 * z + 1.4, z + 1.6, VOID); g.line(X - ux, Y - uy, X + ux, Y + uy, 1.7 * z, 0.9 * z, EARTH[2] if i % 2 else (70, 68, 82))
        paint(f, C, bite=max(0.0, (s - 0.04) / 0.4) * 1.3); f.put(f.y > gy + 13, (0, 0, 0), 0); b.put(b.y > gy + 6, (0, 0, 0), 0); bk.append(b); ft.append(f)
    if name == "gy_run":
        for b, f in zip(bk, ft): m = f.a[..., 3] > 0; b.a[m] = f.a[m]
        save(OUT, name, bk, FPS, (cx, gy)); return
    save(OUT, name + "_back", bk, FPS, (cx, gy)); save(OUT, name + "_front", ft, FPS, (cx, gy))


SPEARS = [(-33, 40, -1.95, 5.2, 0), (-24, 57, -1.72, 6.0, 0), (-13, 48, -1.62, 5.0, 0), (-3, 66, -1.52, 6.4, 0), (9, 50, -1.44, 5.2, 0), (20, 60, -1.36, 6.0, 0), (31, 42, -1.16, 5.2, 0), (-41, 25, -2.2, 4.2, 0), (40, 27, -0.95, 4.2, 0), (-26, 25, -1.8, 4.8, 1), (-9, 17, -1.7, 4.0, 1), (14, 19, -1.4, 4.0, 1), (29, 27, -1.25, 4.8, 1)]
RUN = [(-13, 24, -1.85, 4.2, 0), (-3, 36, -1.62, 5.0, 0), (9, 28, -1.35, 4.4, 0), (-8, 15, -1.75, 3.6, 1), (15, 17, -1.2, 3.6, 1)]


def corpse(f, x, y, lean, z, reach, dim, seed, side, only=None):
    """Half of a skeleton up out of the ground, leaning in on him: spine, ribs, collar bones, one arm hauling on the floor and one that tears."""
    c, s = math.cos(lean), math.sin(lean); P = lambda u, v: (x + (u * c - v * s) * z, y + (u * s + v * c) * z); tone = lambda i: BONE[max(0, i - dim)]
    f.line(*P(0, 0), *P(27, 0), 4.0, 3.0, VOID); f.line(*P(0, 0), *P(27, 0), 2.0, 1.4, tone(1)); [f.line(*P(2 + 3 * i, -1.2), *P(2 + 3 * i, 1.2), 0.9, 0.9, tone(3)) for i in range(8)]
    for i in range(6):
        u = 22 - 3.3 * i; wd = (7.4, 9.0, 9.6, 9.2, 8.0, 6.0)[i]
        for sd in (-1, 1): pts = [P(u, 0), P(u + 0.4, sd * wd * 0.62), P(u - 1.6, sd * wd), P(u - 3.8, sd * wd * 0.70)]; [f.line(*a, *b, 3.0, 2.8, VOID) for a, b in zip(pts, pts[1:])]; [f.line(*a, *b, 1.4, 1.1, tone(2 if sd * side > 0 else 1)) for a, b in zip(pts, pts[1:])]
    f.line(*P(24, -9.5), *P(24.5, 9.5), 3.2, 3.2, VOID); f.line(*P(24, -9.5), *P(24.5, 9.5), 1.5, 1.5, tone(2)); fx, fy = P(23, -9.0 * side); arm(f, fx, fy, math.pi / 2 + 0.25 * side, 27 * z, 0.35, 2.6, 0.7, min(2, dim + 1), only, -side, seed=seed)
    gx, gy_ = P(24, 8.0 * side); arm(f, gx, gy_, (0.0 if side > 0 else math.pi) + reach * side, 31 * z, 0.45, 2.7, 0.55, dim, only, side, seed=seed + 1); face(f, *P(34.5, 1.5 * side), 10.0 * z, lean + 0.25 * side, 0.6, dim, 1.35, only, side)


def risen():
    W, H, cx, gy = 176, 126, 88, 108; A, C = Air(W, H, 81, gy + 3, up=-38.0, curl=17.0, thin=1.4, drag=1.9, stir=36.0), Air(W, H, 83, gy + 9, up=-26.0, curl=15.0, thin=2.0, drag=2.2, stir=28.0); bk, ft = [], []
    for k in range(69):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); sink = max(0.0, (t - 0.80) / 0.32)
        if t < 0.7:
            for x in (-46, -33, 33, 46): A.blow(cx + x + 4 * math.sin(t * 21 + x), gy - 2, 4.2 if t < 0.12 else 2.6, 1.1, -x, -300 if t < 0.12 else -110, 1.0)
        if t < 0.1: [C.blow(cx + q * (36 + 200 * t), gy + 4, 3.8, 1.1, q * 280, -24, 0.9) for q in (-1, 1)]
        A.step(); C.step(); paint(b, A, bite=max(0.0, (t - 0.55) / 0.5) * 1.25)
        for side, x0, t0, g in ((1, -41, 0.0, b), (-1, 42, 0.05, f)):                          # one behind him on the left, one before him on the right
            u = max(0.0, t - t0); up = 1 - (1 - min(1, u / 0.13)) ** 2.3; pull = math.sin(min(1.0, max(0.0, u - 0.14) / 0.16) * math.pi / 2); y = gy + (7 if side < 0 else 0); X = cx + x0 + side * 7 * pull; Y = y + 4 + 50 * (1 - up) + 56 * sink ** 1.5; only = g.y < y + 1
            if up > 0.05 and sink < 0.95: T = Frame(W, H); corpse(T, X, Y, -math.pi / 2 + side * (0.12 + 0.30 * pull), 1.0, -0.55 + 1.0 * pull + 0.08 * math.sin(t * 26), 0 if t < 0.85 else 1, 90 + 3 * side, side); m = (T.a[..., 3] > 0) & only; g.a[m] = T.a[m]
            if up > 0.05: mound(g, cx + x0, y, 17 * min(1, up) * (1 - 0.4 * sink), 5.0 * up * (1 - 0.5 * sink), 95 + side)
        paint(f, C, bite=max(0.0, (t - 0.10) / 0.4) * 1.3); b.put(b.y > gy + 6, (0, 0, 0), 0); f.put(f.y > gy + 14, (0, 0, 0), 0); bk.append(b); ft.append(f)
    save(OUT, "gy_risen_back", bk, FPS, (cx, gy)); save(OUT, "gy_risen_front", ft, FPS, (cx, gy))


HOOD = (94, 40)                                                                               # his hood in the reaper's sheet; the scythe's point is 88.7 left and 29.6 below


def phantom():
    W, H = 236, 118; A = Air(W, H, 97, None, up=-3.0, curl=19.0, thin=3.4, drag=0.5, stir=52.0); fr = []; r = np.random.default_rng(4)
    for k in range(22 + 36):
        t = k / FPS; ph = (k - 22) / 36 * 2 % 1.0
        for i in range(6): A.blow(HOOD[0] + 58 + r.uniform(-8, 12), HOOD[1] + 14 + 6.0 * i + 2.5 * math.sin(t * 26 + i * 2), 3.0, 1.15, 520, 40 * math.sin(i * 1.7 + t * 21), 1.1)
        A.blow(HOOD[0] + 6, HOOD[1] + 43, 2.2, 0.8, 380, 12, 1.0); A.step(); A.d *= 1 - 0.10 * np.clip((A.x - HOOD[0] - 70) / 60, 0, 1); A.d *= np.clip((W - 2 - A.x) / 30, 0, 1) ** 0.3
        if k < 22: continue
        f = Frame(W, H); paint(f, A, bite=0.10); death.reaper(f, HOOD[0], HOOD[1] + round(1.4 * math.sin(2 * math.pi * (k - 22) / 36)), ph); fr.append(f)
    save(OUT, "gy_reaper", fr, FPS, (HOOD[0] - 88.7, HOOD[1] + 29.6), True)


def burst():
    W, H = 270, 150; px, py = 40, 84; ox, oy = px + 88.7, py - 29.6; A = Air(W, H, 99, None, up=-26.0, curl=17.0, thin=1.2, drag=1.6, stir=40.0); fr = []; r = np.random.default_rng(12); whole = Frame(W, H); death.reaper(whole, ox, oy, 0.0); solid = whole.a[..., 3] > 0; pts = [(r.uniform(px + 40, px + 150), r.uniform(18, 122)) for _ in range(34)]; near = np.argmin([(whole.x - a) ** 2 + (whole.y - b) ** 2 for a, b in pts], 0); iy, ix = np.mgrid[0:H, 0:W]
    mv = [((a - px) * 0.42 + 14, (b - py) * 0.75, r.uniform(-6, 6)) for a, b in pts]
    for k in range(44):
        t = k / FPS; f = Frame(W, H); e = 1 - math.exp(-6 * t)
        if t < 0.14: [A.blow(px + 40 + 13 * i + 200 * t, py - 12 + 16 * math.sin(i * 2.1), 7.0, 1.3, 240 + 20 * i, 190 * math.sin(i * 1.9), 1.0) for i in range(8)]
        A.step(); paint(f, A, bite=max(0.0, (t - 0.26) / 0.46) * 1.25)
        for i, (dx, dy, w) in enumerate(mv):                                                   # rags of the cloak, turning
            if t > 0.5: break
            a = round(w * t / 0.35) * 0.35; c, s = math.cos(a), math.sin(a); X, Y = ix - pts[i][0] - dx * e, iy - pts[i][1] - dy * e - 60 * t * t; jx, jy = np.round(X * c + Y * s + pts[i][0]).astype(int), np.round(-X * s + Y * c + pts[i][1]).astype(int); ok = (jx >= 0) & (jy >= 0) & (jx < W) & (jy < H); m = np.zeros((H, W), bool); m[ok] = (near[jy[ok], jx[ok]] == i) & solid[jy[ok], jx[ok]]; m = nd.binary_erosion(m, iterations=int(t / 0.11)) if t > 0.1 else m; f.a[m] = whole.a[np.clip(jy, 0, H - 1), np.clip(jx, 0, W - 1)][m]
        if t < 0.05: f.line(px - 5, py - 9, px + 9, py + 7, 1.6, 0.8, EDGE[2]); f.line(px - 7, py + 5, px + 8, py - 6, 1.2, 0.7, EDGE[1])
        fr.append(f)
    save(OUT, "gy_burst", fr, FPS, (px, py))


def mark():
    W = 26; A = Air(W, W, 5, None, up=0.0, curl=6.0, thin=2.4, drag=3.0, stir=9.0); fr = []
    for k in range(30 + 30):
        for i in range(3): a = i * 2.094 + k / 30 * 2.094; A.blow(13 + 8.0 * math.cos(a), 13 + 8.0 * math.sin(a), 2.0, 1.0, -70 * math.sin(a), 70 * math.cos(a), 0.6)
        A.step()
        if k >= 30: f = Frame(W, W); paint(f, A, bite=0.1); f.put(np.hypot(f.x - 13, f.y - 13) < 6.6, VOID); face(f, 13, 12.2, 6.0, -math.pi / 2, 0.45 + 0.15 * math.sin((k - 30) / 30 * 2 * math.pi), 0, 1.25, None, 1); fr.append(f)
    save(OUT, "gy_mark", fr, FPS, (13, 13), True)


def reap():
    keep = wronged.save; wronged.save = lambda out, n, *a, **q: keep(out, n.replace("vf_hit3", "gy_reap"), *a, **q); wronged.hit(3, 180, 401); wronged.save = keep


JOBS = {"gy_1": lambda: cut("gy_1", "atk_grave_1", -0.5, -0.35, 0.5, 0.42, 43, [(0.4, 0.3, 11.0, "face"), (0.75, 0.1, 31, "arm")]), "gy_3": lambda: cut("gy_3", "atk_grave_3", -0.2, -0.08, 0.21, 0.40, 47, [(0.35, 0.3, 10.5, "face"), (0.7, 0.2, 31, "arm")]),
        "gy_4": lambda: cut("gy_4", "atk_grave_4", -0.27, -0.10, 0.28, 0.26, 53, []), "gy_field": field, "gy_rain": rain, "gy_tide": tide, "gy_choke": choke,
        "gy_spears": lambda: spears("gy_spears", SPEARS, 1.32, TELL, 44, (150, 118, 75, 98)), "gy_run": lambda: spears("gy_run", RUN, 0.95, 0.20, 22, (96, 84, 48, 66), 0.6, 65), "gy_risen": risen, "gy_reaper": phantom, "gy_burst": burst, "gy_reap": reap, "gy_mark": mark}
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
