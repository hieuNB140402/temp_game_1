"""Syzareth's state effects, second version (umbra.py): python -I states.py <out dir> [names]   Drawn on cells of two of his own pixels, played on the rig by "loops".
Each comes twice: <name>_total (red coals) and <name>_twin (amber | indigo). Pivots: his chest ring (splash, seam, burst, eye, leak) or the floor under him (crown)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from kit import Frame, save  # noqa: E402
from umbra import MOON, SUN, TOTAL, capsule, coarse, noise, torn, west  # noqa: E402

OUT = Path(sys.argv[1]); TAU = math.tau
out3 = lambda u: 1 - (1 - u) ** 3
FORMS = {"total": (TOTAL, None), "twin": (SUN, MOON)}


def put(name: str, frames: list, pivot: tuple, loop: bool = False) -> None:
    save(OUT, name, coarse(frames), (pivot[0] * 2, pivot[1] * 2), loop=loop)


def line(f, x0, y0, x1, y1, w0, w1, a, b, cx, i) -> None:
    """A stroke in tone i of the side it is on."""
    m = capsule(f, x0, y0, x1, y1, w0, w1) > 0
    f.put(m & west(f, cx) if b else m, a[i])
    if b: f.put(m & ~west(f, cx), b[i])


def splash(form: str) -> None:
    """A blow lands: the night in him is knocked out of his back in rags, few and heavy, that stretch, tear and fall."""
    a, b = FORMS[form]; r = np.random.default_rng(31); W, H = 120, 110; cx, cy = 34.0, 50.0
    rags = [(math.radians(q), v * 1.25, w * 1.5, life * 1.05) for q, v, w, life in ((-62, 120, 3.6, .46), (-38, 190, 5.2, .5), (-20, 230, 4.0, .44), (-6, 170, 5.8, .5), (12, 205, 3.4, .42), (30, 120, 4.4, .48), (-84, 90, 2.8, .4))]
    fr = []
    for k in range(33):
        f, t = Frame(W, H), (k + 1) / 60; s = np.full_like(f.x, -9.0)
        for q, v, w, life in rags:
            if t >= life: continue
            pos = lambda tt: (cx + 4 * math.cos(q) + v * (tt - 0.85 * tt * tt) * math.cos(q), cy + 4 * math.sin(q) + v * (tt - 0.85 * tt * tt) * math.sin(q) + 150 * tt * tt)
            u = t / life; x, y = pos(t); x0, y0 = pos(max(0, t - 0.075 - 0.05 * u))
            s = np.maximum(s, capsule(f, x, y, x0, y0, w * (1 - u) ** 0.6, 0.6) + (noise(f.x * 0.35 + w * 9, f.y * 0.35 + t * 6) - 0.62) * w * (0.5 + 1.1 * u))
        torn(f, s, a, t, 0.62, max(0, 1 - t / 0.12), right=b, cx=cx + 18); fr.append(f)
    put("splash_" + form, fr, (cx, cy))


def crown(form: str) -> None:
    """The floor under him is a dark water: a weight falls on it and it stands up in a torn crown that runs outwards."""
    a, b = FORMS[form]; W, H = 214, 72; cx, cy = 107.0, 58.0; fr = []
    for k in range(39):
        f, t = Frame(W, H), (k + 1) / 60; u = t / 0.65; R = 16 + 62 * out3(u); A = 30 * math.sin(math.pi * min(1, u * 1.02) ** 0.62) * (1 - 0.35 * u)
        s = np.full_like(f.x, -9.0)
        for back in (1, 0):
            d = np.abs(f.x - cx); lean = (f.x - cx) * 0.004 * (cy - f.y)      # the points fall outwards
            front = np.exp(-((d - R) / (13 + 10 * u)) ** 2) + 0.42 * (d < R) * (1 - u) ** 0.7
            n = noise((f.x - lean * 3) * 0.33 + back * 50, np.full_like(f.x, 3.0 + back * 9 + t * 2.0)); m = noise(f.x * 0.55 + back * 20, f.y * 0.12 + t * 5)
            hgt = A * front * (0.10 + 2.3 * np.clip(n - 0.25, 0, 1) ** 1.4) * (0.7 if back else 1.0) - 7 * m * u + 1.5 * (1 - u)
            wide = np.clip(1 - (d / (R + 15)) ** 2, 0, 1) ** 0.5; low = cy + (-5.5 if back else 5.0) * wide + 2.0 * (noise(f.x * 0.3 + 9, np.full_like(f.x, t * 4)) - 0.5); hgt = hgt * np.clip((R + 15 - d) / 7, 0, 1)
            s = np.maximum(s, np.where(d < R + 15, np.minimum(np.minimum(hgt - (cy - f.y) + (0 if back else 1), 8), low - f.y), -9))
        torn(f, s, a, t, 0.55, max(0, 1 - t / 0.1), right=b, cx=cx); fr.append(f)
    put("crown_" + form, fr, (cx, cy))


def leak(form: str) -> None:
    """The ring does not hold: the light it has eaten runs out of him in thin crooked threads and goes up."""
    a, b = FORMS[form]; W, H = 90, 120; cx, cy = 45.0, 104.0; fr = []; N = 120
    th = [(-1.0, 0.0, 92, 17), (-0.55, 0.37, 70, 9), (-0.15, 0.71, 98, 4), (0.3, 0.18, 78, 6), (0.7, 0.55, 90, 12), (1.05, 0.86, 64, 18)]
    for k in range(N):
        f = Frame(W, H); q = k / N
        for sx, ph, L, sp in th:
            for e in range(2):      # two bodies of light a thread, one after the other
                u0 = (q + ph + 0.5 * e) % 1.0; pts = []
                for j in range(9):
                    y = u0 * 1.25 - j * 0.035
                    if 0 <= y <= 1: pts.append((cx + sx * (3 + sp * y ** 0.8) + 2.6 * math.sin(TAU * (1.4 * y + ph - q)) * y, cy - L * y, y, j))
                for (x0, y0, v, j), (x1, y1, _, _) in zip(pts, pts[1:]):
                    w = 1.25 * (1 - v) ** 0.5 * (1 - j / 10) + 0.25; i = 5 if v < 0.12 and j < 3 else 4 if v < 0.55 else 3 if v < 0.85 else 2
                    line(f, x0, y0, x1, y1, w, w * 0.8, a, b, cx, i)
        fr.append(f)
    put("leak_" + form, fr, (cx, cy), loop=True)


def hole(f, t: float, cx, cy, w: float, h: float, a, b, way: float, stars, heat: float = 0.0) -> None:
    """A hole torn in the air: ragged lips that burn, a second torn skin inside them, then black with slow arms of dust and stars that run in (way 1) or out (-1)."""
    if w < 0.6 or h < 0.6: return
    dy = (f.y - cy) / h; dx = (f.x - cx) / w + 0.22 * dy + 0.16 * np.sin(dy * 3.1 + 0.6); rr = (np.abs(dx) ** 1.25 + np.abs(dy) ** 1.25) ** 0.8; q = np.arctan2(dy, dx); c, sn = np.cos(q), np.sin(q); z = min(w, h)
    per = lambda k1, o: noise(c * k1 + 20 + o, sn * k1 + 20 + o); wob = 0.62 * (per(1.9, t * 0.5) - 0.5) + 1.15 * np.clip(per(4.6, 50 + t * 0.8) - 0.56, 0, 1) - 0.8 * np.clip(per(5.5, 90 - t * 0.6) - 0.6, 0, 1)
    torn(f, (1.0 + wob - rr) * z, a, t, 0.74, heat, right=b, cx=cx)
    in2 = (0.93 + 0.82 * wob - 0.20 * per(5, 130 + t * 1.2) - rr) * z; m = in2 > 0; side = west(f, cx, t) if b else np.ones_like(m)
    f.put(m, (5, 3, 9)); lip = m & (in2 < 1.2) & (per(6, 170 - t * 2) > 0.55); f.put(lip & side, a[2]); f.put(lip & ~side, (b or a)[2])
    arm = noise(c * (1.4 + 2.0 * rr) + 9 + np.cos(3.2 * rr + way * t * 1.5) * 1.6, sn * (1.4 + 2.0 * rr) + 9 + np.sin(3.2 * rr + way * t * 1.5) * 1.6)
    for lo, i in ((0.62, 0), (0.74, 1), (0.86, 2)):
        d = m & (in2 > 2) & (arm + 0.10 * (noise(f.x * 0.6, f.y * 0.6) - 0.5) > lo); f.put(d & side, a[i]); f.put(d & ~side, (b or a)[i])
    for q0, r0, v, k in stars:
        r = (r0 - way * v * t) % 1.0; x, y = cx + math.cos(q0 + way * 0.5 * t) * r * w * 0.9, cy + math.sin(q0 + way * 0.5 * t) * r * h * 0.9
        l = 0.5 + 9 * v * r * r; qq = math.atan2(y - cy, x - cx); s0 = m & (capsule(f, x, y, x + l * math.cos(qq), y + l * math.sin(qq), 0.62, 0.45) > 0); f.put(s0 & side, a[k]); f.put(s0 & ~side, (b or a)[k])


def void_in() -> None:
    """The air behind him tears and he is drawn in; when he is gone it shuts to a slit and blinks out. Rags of the room run into it."""
    r = np.random.default_rng(12); W, H = 176, 170; cx, cy = 88.0, 85.0; fr = []; stars = [(r.uniform(0, TAU), r.random(), r.uniform(0.3, 0.8), int(r.choice([3, 4, 5]))) for _ in range(46)]
    rags = [(r.uniform(0, TAU), r.uniform(0.1, 1.05), r.uniform(66, 80), r.uniform(0.7, 1.4)) for _ in range(20)]
    for k in range(92):
        f, t = Frame(W, H), (k + 1) / 60; o = 1 - math.exp(-t * 9) * math.cos(t * 13); shut = min(1, max(0, (t - 1.2) / 0.24)); g = o * (1 - shut ** 2)
        hole(f, t, cx, cy, 50 * g * (1 + 0.25 * shut), 62 * o * (1 - 0.97 * shut ** 0.6), TOTAL, None, 1.0, stars, max(0, 1 - t / 0.2, shut * 1.2 - 0.3) if shut < 1 else 0)
        s = np.full_like(f.x, -9.0)
        for q0, t0, D, w in rags:
            u = (t - t0) / 0.36
            if not 0 < u < 1.15: continue
            pos = lambda uu: (cx + D * (1 - 0.72 * uu ** 2) * math.cos(q0 + 1.0 * uu ** 1.6), cy + D * (1 - 0.72 * uu ** 2) * math.sin(q0 + 1.0 * uu ** 1.6) * 0.95)
            x, y = pos(min(1, u)); x0, y0 = pos(max(0, u - 0.34)); s = np.maximum(s, capsule(f, x, y, x0, y0, w * math.sin(math.pi * min(1, u / 1.15)) ** 0.6, 0.3))
        torn(f, s, TOTAL, t, 0.8); fr.append(f)
    save_arena("void_in", fr, (cx, cy))


def void_out() -> None:
    """The same hole from the other side: thrown open too wide, it hangs while he climbs out of it, and heals behind him."""
    r = np.random.default_rng(21); W, H = 230, 196; cx, cy = 115.0, 98.0; fr = []; stars = [(r.uniform(0, TAU), r.random(), r.uniform(0.3, 0.9), int(r.choice([3, 4, 5]))) for _ in range(60)]
    for k in range(108):
        f, t = Frame(W, H), (k + 1) / 60; o = 1 - math.exp(-t * 11) * math.cos(t * 15); shut = min(1, max(0, (t - 1.12) / 0.6)); g = o * (1 - shut ** 1.6)
        hole(f, t, cx, cy, 64 * g, 66 * o * (1 - shut ** 3), SUN, MOON, -1.0, stars, max(0, 1 - t / 0.25)); fr.append(f)
    save_arena("void_out", fr, (cx, cy))


def shell() -> None:
    """The night he drags with him fills the gaps of the curled body from behind until it is one round black thing with a burning edge (shell_back); in front a few dim bands bind it (shell_front)."""
    W = H = 84; cx = cy = 42.0; back, front = [], []; N = 54; R = 27.0
    for k in range(N):
        f, g0, t = Frame(W, H), Frame(W, H), (k + 1) / 60; u = min(1, t / 0.42); dx, dy = f.x - cx, f.y - cy; rr = np.hypot(dx, dy); q = np.arctan2(dy, dx)
        s = np.full_like(f.x, -9.0)
        for i in range(4):      # rags that sweep in and are wound on
            g = min(1, max(0, (u - 0.12 * i) / 0.64))
            if g <= 0: continue
            b = np.mod(i * 2.4 + 7.5 * g + 4 * t - q, TAU); L = 0.8 + 3.4 * g; al = np.clip(1 - b / L, 0, 1); mid = R - 3 + 13 * (1 - g) * al
            s = np.maximum(s, np.where(b < L, (1.0 + 3.6 * g) * al ** 0.45 * (1 - 0.35 * (b < 0.25)) - np.abs(rr - mid) + 1.3 * (noise(q * 3 + i * 9 + 40, rr * 0.3 - t * 3) - 0.5), -9))
        n = noise(np.cos(q) * 3 + 20 + t * 2.4, np.sin(q) * 3 + 20); fill = min(1, u * 1.25)
        s = np.maximum(s, (R + 2.4 * (n - 0.5)) * fill ** 0.5 - rr); torn(f, s, TOTAL, t * 1.6, 0.52); back.append(f)
        s = np.full_like(f.x, -9.0)
        for i, (tilt, lean, w0) in enumerate(((0.55, 0.62, 2.3), (0.35, -0.45, 1.8), (2.35, 0.2, 1.5))):
            g = min(1, max(0, (u - 0.3 - 0.2 * i) / 0.5))
            if g <= 0: continue
            c, sn = math.cos(tilt), math.sin(tilt); x, y = dx * c + dy * sn, -dx * sn + dy * c; arc = y - lean * np.sqrt(np.clip(R * R - x * x, 0, None))
            w = w0 * np.clip(1 - (x / R) ** 2, 0, 1) ** 0.4 * (0.35 + 1.1 * noise(x * 0.14 + i * 7 - t * 4, np.full_like(x, i * 5.0)))
            s = np.maximum(s, np.where((x < -R + 2 * R * g) & (rr < R - 1), w - np.abs(arc), -9))
        m = s > 0; g0.put(m, TOTAL[0]); g0.put(m & (s > 1.1), TOTAL[1]); g0.put(m & (s < 0.7) & (dy > 0) & (noise(f.x * 0.2 - t * 5, f.y * 0.2) > 0.55), TOTAL[3]); front.append(g0)
    put("shell_back", back, (cx, cy)); put("shell_front", front, (cx, cy))


def crack() -> None:
    """Nothing is there, and the nothing cracks: gold to the hero's side, silver to the other."""
    r = np.random.default_rng(8); W, H = 150, 150; cx, cy = 75.0, 75.0; runs = []
    def go(x, y, q0, L, start, w, deep, side):
        d, pts = 0.0, [(x, y)]
        while d < L:
            z = r.uniform(3, 7); q = q0 + r.choice([-1, 1]) * r.uniform(0.2, 0.7); d += z; pts.append((pts[-1][0] + z * math.cos(q), pts[-1][1] + z * math.sin(q)))
            if deep and r.random() < 0.45: go(*pts[-1], q + r.choice([-1, 1]) * r.uniform(0.6, 1.1), L * r.uniform(0.25, 0.5), start + 0.5 * d / L, w * 0.6, False, side)
        runs.append((pts, start, w, side))
    for q0, L, side in ((-98, 52, SUN), (-150, 40, SUN), (172, 50, SUN), (128, 34, SUN), (84, 46, MOON), (35, 38, MOON), (-8, 52, MOON), (-48, 36, MOON)): go(cx, cy, math.radians(q0), L, r.uniform(0, 0.35), 1.0, True, side)
    fr = []
    for k in range(36):
        f, t = Frame(W, H), (k + 1) / 60; u = t / 0.6; beat = 1 + 0.4 * math.sin(t * 42) * u
        for w, i in ((1.7, 0), (1.15, 3), (0.8, 4), (0.4, 5)):
            for pts, d, z0, side in runs:
                g = max(0.0, min(1.0, (u ** 1.5 - d) / 0.5)) * (len(pts) - 1)
                for j in range(len(pts) - 1):
                    if j >= g: break
                    v = min(1, g - j); (x0, y0), (x1, y1) = pts[j], pts[j + 1]; z = w * z0 * beat * (1.15 - 0.65 * j / len(pts)) * (0.6 + 0.9 * u)
                    line(f, x0, y0, x0 + (x1 - x0) * v, y0 + (y1 - y0) * v, z, z * 0.8, side, None, cx, i)
        fr.append(f)
    save_arena("crack", fr, (cx, cy))


def save_arena(name: str, frames: list, pivot: tuple) -> None: save(OUT, name, frames, pivot)      # one cell = the hero's pixel, drawn in the arena


def blast() -> None:
    """He opens. Behind him: two torn fronts of night, one after the other, blades swept back, gone before they reach the edge of the sheet. Before him: the white heart of it for a few
    frames, then rags and splinters hurled out of the ring. On the floor: the dark water thrown up and running both ways."""
    a, b = FORMS["twin"]; W = H = 290; cx = cy = 145.0; fr = []
    for k in range(57):
        f, t = Frame(W, H), (k + 1) / 60; dx, dy = f.x - cx, (f.y - cy) * 1.06; rr = np.hypot(dx, dy); q0 = np.arctan2(dy, dx); s = np.full_like(f.x, -9.0)
        for d0, T, R1, off, body in ((0.0, 0.62, 112, 0, 1.0), (0.13, 0.80, 92, 33, 0.75)):
            u = (t - d0) / T
            if not 0 < u < 1: continue
            R = 10 + R1 * (1 - (1 - u) ** 3.4); q = q0 + (R - rr) * (0.010 + 0.010 * u) * (1 if off == 0 else -1); c, sn = np.cos(q), np.sin(q); per = lambda k1, z: noise(c * k1 + 20 + z + off, sn * k1 + 20 + z + off)
            swirl = 0.55 * per(6.5, 0) + 0.45 * per(2.6, 7); fine = per(17, 40)
            spike = 44 * np.clip(fine - 0.45, 0, 1) * (1 - 0.35 * u); tail = (8 + 150 * np.clip(swirl - 0.32, 0, 1) * (0.3 + 1.1 * fine)) * (1 - u) ** 0.8 * body
            z = np.minimum(R + spike - rr, rr - (R - tail)) - 10 * np.clip(0.46 - swirl, 0, 1) * (1 + 5 * u) - 14 * max(0, u - 0.72) * (0.5 + fine)
            s = np.maximum(s, z)
        torn(f, np.minimum(s, 9), a, t, 0.72 - 0.25 * t, max(0, 1 - t / 0.2), right=b, cx=cx); fr.append(f)
    save_arena("blast_back", fr, (cx, cy))
    r = np.random.default_rng(5); W, H = 290, 250; cx, cy = 145.0, 125.0; fr = []
    rags = [(math.radians(g), r.uniform(200, 330), r.uniform(2.2, 5.0), r.uniform(0.42, 0.7), r.uniform(-0.5, 0.5)) for g in np.linspace(0, 360, 17, endpoint=False) + r.uniform(-9, 9, 17)]
    glint = [(r.uniform(0, TAU), r.uniform(240, 420), r.uniform(0.2, 0.42)) for _ in range(34)]
    for k in range(45):
        f, t = Frame(W, H), (k + 1) / 60
        for q, v, life in glint:
            u = t / life
            if u >= 1: continue
            d1, d0 = v * (t - t * t * 0.9), v * max(0, t - 0.035); line(f, cx + d1 * math.cos(q), cy + d1 * math.sin(q), cx + d0 * 0.98 * math.cos(q), cy + d0 * 0.98 * math.sin(q), 0.9 * (1 - u) + 0.35, 0.3, a, b, cx, 5 if u < 0.35 else 4 if u < 0.7 else 3)
        s = np.full_like(f.x, -9.0)
        for q, v, w, life, bend in rags:
            u = t / life
            if u >= 1: continue
            pos = lambda tt: (cx + v * (tt - 0.62 * tt * tt) * math.cos(q + bend * tt), cy + v * (tt - 0.62 * tt * tt) * math.sin(q + bend * tt) + 60 * tt * tt)
            x, y = pos(t); x0, y0 = pos(max(0, t - 0.09)); w1 = w * min(1, 0.4 + 2.4 * u) * (1 - u) ** 0.5
            s = np.maximum(s, capsule(f, x, y, x0, y0, w1, 0.4) + (noise(f.x * 0.35 + w * 9, f.y * 0.35 + t * 6) - 0.6) * w1 * 1.3)
        torn(f, s, a, t, 0.7, max(0, 1 - t / 0.2), right=b, cx=cx)
        if t < 0.13:      # the heart: white, torn, only for a blink
            u = t / 0.13; q = np.arctan2(f.y - cy, f.x - cx); rr = np.hypot(f.x - cx, f.y - cy); n = noise(np.cos(q) * 9 + 30, np.sin(q) * 9 + 30)
            for g, i in ((1.0, 4), (0.78, 5)):
                m = rr < (14 + 62 * u) * (0.25 + 1.5 * n * n) * g * (1.15 - 0.55 * u); hole = rr < (52 * u * u) * (0.5 + n)
                f.put(m & ~hole & west(f, cx, t), a[i]); f.put(m & ~hole & ~west(f, cx, t), b[i])
        fr.append(f)
    save_arena("blast_front", fr, (cx, cy))
    W, H = 280, 82; cx, cy = 140.0, 68.0; fr = []
    for k in range(48):
        f, t = Frame(W, H), (k + 1) / 60; u = t / 0.8; R = 10 + 112 * out3(u); A = 40 * math.sin(math.pi * min(1, u) ** 0.5) * (1 - 0.45 * u); s = np.full_like(f.x, -9.0); d = np.abs(f.x - cx)
        for back in (1, 0):
            lean = (f.x - cx) * 0.005 * (cy - f.y); front = np.exp(-((d - R) / (11 + 9 * u)) ** 2) + 0.30 * (d < R) * (1 - u) ** 1.4
            n = noise((f.x - lean * 3) * 0.3 + back * 50, np.full_like(f.x, 3.0 + back * 9 + t * 2.0)); m = noise(f.x * 0.5 + back * 20, f.y * 0.12 + t * 5)
            hgt = A * front * (0.10 + 2.4 * np.clip(n - 0.25, 0, 1) ** 1.4) * (0.7 if back else 1.0) - 9 * m * u; wide = np.clip(1 - (d / (R + 14)) ** 2, 0, 1) ** 0.5
            low = cy + (-5.5 if back else 7.0) * wide * (1 - 0.5 * u) + 2.0 * (noise(f.x * 0.3 + 9, np.full_like(f.x, t * 4)) - 0.5); hgt = hgt * np.clip((R + 14 - d) / 7, 0, 1)
            s = np.maximum(s, np.where(d < R + 14, np.minimum(np.minimum(hgt - (cy - f.y) + (0 if back else 1), 8), low - f.y), -9))
        torn(f, s - 5 * max(0, u - 0.8), a, t, 0.62, max(0, 1 - t / 0.12), right=b, cx=cx); fr.append(f)
    save_arena("blast_floor", fr, (cx, cy))


ALL = {"splash": splash, "crown": crown, "leak": leak}
if __name__ == "__main__":
    for n, fn in ALL.items():
        for form in FORMS:
            if len(sys.argv) < 3 or n in sys.argv[2:]: fn(form)
    for fn in (shell, void_in, void_out, crack, blast):
        if len(sys.argv) < 3 or fn.__name__ in sys.argv[2:]: fn()
