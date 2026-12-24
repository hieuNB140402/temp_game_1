"""Hunting Shadow: python -I hunt.py <rig dir> <out dir> [names]. Pivot of the shadow's sheets = the hero's feet ("hero_home").
  hunt        his shadow leaves him, crawls over the stones on its hands, stands up before the hero and strikes (1.55 s; the blow at STRIKE)
  hunt_fall   it has struck: it goes through and comes apart into a puddle       hunt_cut   it was parried: cut in two, the halves slide apart"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure import DOWN, SHOW, UP, Figure, field, peel  # noqa: E402
from kit import Frame, save  # noqa: E402
import syzareth_pose as vp  # noqa: E402
from umbra import TOTAL, abyss, capsule, noise, smoke, thread, torn  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
STRIKE = 1.45                 # s into "hunt"
W, H, HX, HY = 256, 164, 92.0, 140.0
FAR, NEAR = 113.0, 50.0       # cells from the hero: where it starts (under its master), where it stands up
fig = Figure(RIG)
sm = lambda u: u * u * (3 - 2 * u) if 0 < u < 1 else float(u >= 1)
mix = lambda a, b, u: {k: (tuple(x + (y - x) * u for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u) for k in a}
from syzareth_solve import norm  # noqa: E402
REACH = norm({"pel": (0, 0, 0), "tor": 8, "head": 6, "jaw": -14, "al": (138, 34, 10), "ar": (62, -70, -10), "wing": -120, "wm": -40, "wt": -60, "tail": (10, 10, 10, 0)})
PULL = norm({"pel": (0, 0, 0), "tor": -8, "head": 14, "jaw": -14, "al": (62, -70, -10), "ar": (138, 34, 10), "wing": -116, "wm": -40, "wt": -60, "tail": (-10, -14, -14, 0)})
LOOM = norm({"pel": (4, 20, 0), "bel": -4, "tor": -6, "head": -10, "jaw": -30, "al": (150, 30, 28), "ar": (138, 34, 28), "wing": 34, "wm": 10, "wt": 18, "tail": (0, -6, -12, 8), "lf": (-20, 0, 0), "rf": (30, 0, 0)})
HANG = norm(dict(LOOM, pel=(14, 12, 3), tor=9, head=-16, al=(164, 34, 34), ar=(156, 36, 32), wing=46, wt=26))
FALL = norm({"pel": (-50, 62, -8), "bel": -14, "tor": -30, "head": -4, "jaw": -34, "al": (60, 2, -10), "ar": (64, 6, 0), "shr": -40, "wing": 24, "wm": 4, "wt": 8, "tail": (12, 18, 22, -16), "lf": (-60, 0, 0), "rf": (60, 6, 24)})


def eyes(f, pose, m, ox, oy, lit: float) -> None:
    if lit <= 0: return
    for x, y in fig.d["eyes"]:
        a, b = fig.at(pose, "head", (x, y), m, ox, oy); r = 0.6 + 1.1 * lit
        f.put(capsule(f, a - r, b - 0.3 * r, a + r, b + 0.25 * r, r * 0.95, r * 0.7) > 0, TOTAL[4]); f.put(capsule(f, a - r * 0.4, b, a + r * 0.4, b, r * 0.5, r * 0.4) > 0, TOTAL[5])


def ring(f, pose, m, ox, oy, s) -> None:
    a, b = fig.at(pose, "core", (0, 0), m, ox, oy); d = np.hypot(f.x - a, (f.y - b) / max(0.25, m[1, 1] / SHOW)); f.put((d > 2.6) & (d < 4.0) & (s > 0) & (noise(f.x * 0.6, f.y * 0.6) > 0.3), TOTAL[4])


CR = np.random.default_rng(3); CRACKS = [(q + CR.uniform(-0.2, 0.2), CR.uniform(9, 24), [CR.uniform(-0.55, 0.55) for _ in range(9)]) for q in np.linspace(0, 2 * math.pi, 9, endpoint=False)]


def cracks(f, pose, m, ox, oy, s, t, u) -> None:
    """Its body does not hold the light it ate: burning cracks run out from the ring as it draws itself up."""
    a, b = fig.at(pose, "core", (0, 0), m, ox, oy); g = Frame(W, H)
    for q, L, bends in CRACKS:
        L = L * u; x, y = a + 3 * math.cos(q), b + 3 * math.sin(q); pts = [(x, y)]
        for z in bends:
            if len(pts) * 3 > L: break
            q += z; x += 3 * math.cos(q); y += 3 * math.sin(q); pts.append((x, y))
        if len(pts) > 1: thread(g, pts, 0.95, 0.35, (TOTAL[3], TOTAL[4], TOTAL[5]))
    k = (g.a[..., 3] > 0) & (s > 0.6) & (noise(f.x * 0.3 + t * 6, f.y * 0.3) > 0.32); f.a[k] = g.a[k]


def drain() -> None:
    """While it stands over him the light of the place runs into its chest: long threads from the hero, the air, the floor, faster and faster, then nothing. Pivot = the hero's feet; 0.36 s."""
    fr = []; r = np.random.default_rng(14); cx, cy = HX + NEAR - 2, HY - 63; src = [(r.uniform(-86, 96), r.uniform(-70, 4), r.uniform(0, 0.5), r.uniform(-0.6, 0.6)) for _ in range(34)] + [(-NEAR + r.uniform(-7, 7), r.uniform(4, 60), r.uniform(0, 0.45), r.uniform(-0.4, 0.4)) for _ in range(12)]
    for k in range(27):
        t = (k + 1) / 60; f = Frame(W, H)
        for dx, dy, t0, bow in src:
            u = (t / 0.45 - t0) / 0.42
            if not 0 < u < 1.1: continue
            at = lambda v: (cx + dx * (1 - v ** 2.2) - dy * bow * 4 * v * (1 - v) * 0.4, cy + dy * (1 - v ** 2.2) + dx * bow * 4 * v * (1 - v) * 0.4); a = min(1, u); b = max(0, u - 0.24)
            thread(f, [at(b + (a - b) * i / 5) for i in range(6)], 0.3, 0.95 * (1 - 0.3 * a), (TOTAL[3], TOTAL[4], TOTAL[5]))
        fr.append(f)
    save(OUT, "drain", fr, (HX, HY))


def hunt() -> None:
    fr = []
    for k in range(int((STRIKE + 0.34) * 60)):
        t = (k + 1) / 60; f = Frame(W, H)
        # three lurches over the stones: it reaches, hooks its claws in, drags itself on
        beats = [(0.04, 0.26), (0.32, 0.54), (0.60, 0.80)]; go = sum(sm((t - a) / (b - a)) for a, b in beats) / 3; x = HX + FAR + (NEAR - FAR) * go
        phase = sum(sm((t - a + 0.10) / 0.16) for a, _ in beats); w = phase % 2; w = w if w <= 1 else 2 - w
        up = sm((t - 0.80) / 0.34); up = up + 0.10 * math.sin(math.pi * min(1, max(0, (t - 0.98) / 0.3)))
        spec = mix(PULL, REACH, w); spec = mix(spec, LOOM, sm((t - 0.78) / 0.32)); spec = mix(spec, HANG, sm((t - 1.14) / 0.2)); hit = min(1, max(0, (t - (STRIKE - 0.085)) / 0.085)); spec = mix(spec, FALL, hit ** 1.7)
        x -= 13 * hit ** 1.5 + 7 * (1 - math.exp(-max(0, t - STRIKE) * 9)); pose = fig.pose(spec); born = min(1, t / 0.14); m = peel(min(up, 1.1), 0.97); s = field(fig.mask(pose, W, H, m, x, HY - 2 * (1 - min(1, up))))
        fray = 1.0 + 0.1 * (1 - up) + (0.9 if hit <= 0 else 1.6); n = noise(f.x * 0.30 + t * 1.5, f.y * 0.22 + t * 5) * 0.6 + noise(f.x * 0.8, f.y * 0.5 + t * 8) * 0.4
        s = s + fray * (n - 0.45) * 1.6 - 5 * (1 - born)
        # what holds it to the floor: a puddle, and threads that run up into it as it stands
        pud = (1 - np.hypot((f.x - x - (0 if up > 0.05 else 14)) / (20 + 12 * up), (f.y - HY - 1) / (3.2 + 1.8 * up))) * 5 + 2.4 * (noise(f.x * 0.25 + t, f.y * 0.5) - 0.5); s = np.maximum(s, np.where(up > 0.02, pud, -9))
        if 0.05 < up < 1.05 and hit <= 0:
            thr = noise(f.x * 0.55, np.full_like(f.x, 3.0 + t * 2)); hgt = (thr - 0.55) * 90 * up * (1.25 - up); s = np.maximum(s, np.where((np.abs(f.x - x) < 20) & (f.y < HY), np.minimum(hgt - (HY - f.y), 1.5), -9))
        s = smoke(f, s, t, 4 + 5 * min(1, max(0, up)), 0.3 + 1.0 * hit, 2.0); abyss(f, s, TOTAL, t, 0.25 * hit, 2.0, stars=0.012 * min(1, up + 0.3), flow=(0, -9 - 20 * hit))
        if up > 0.5: cracks(f, pose, m, x, HY, s, t, sm((t - 1.0) / 0.38))
        if up > 0.4: ring(f, pose, m, x, HY, s)
        eyes(f, pose, m, x, HY, sm((t - 1.0) / 0.1) * (1 + 0.3 * math.sin(t * 40) * (t > 1.2))); fr.append(f)
    save(OUT, "hunt", fr, (HX, HY))


def after(name: str, cut: bool) -> None:
    """From the pose of the blow: struck, it runs on through the hero and falls to the floor as rags; parried, it opens along a slanting cut and each half slides away."""
    fr = []; r = np.random.default_rng(4); pose = fig.pose(FALL); x0 = HX + NEAR - 20; m = peel(1.0, 0.97); W2, H2, ax, ay = 200, 150, 0.0, 0.0
    base = fig.mask(pose, W, H, m, x0, HY); s0 = field(base); yy, xx = np.nonzero(base); bits = [(int(i), r.uniform(0, 1)) for i in r.integers(0, len(xx), 46)]
    for k in range(44):
        t = (k + 1) / 60; u = t / 0.55; f = Frame(W, H); s = np.full_like(f.x, -9.0)
        parts = ((1, 1), (-1, 0)) if cut else ((0, 0),)
        for sg, keep in parts:
            dx, dy = ((sg * 30 * (1 - (1 - min(1, u)) ** 2) + (6 if sg > 0 else -2) * u, (sg * -10 * u + 34 * u * u)) if cut else (-46 * (1 - (1 - min(1, u)) ** 2.4), 26 * u * u))
            sx, sy = f.x - dx, f.y - dy; ix, iy = np.clip(sx.astype(int), 0, W - 1), np.clip(sy.astype(int), 0, H - 1); z = np.where((sx >= 0) & (sx < W) & (sy >= 0) & (sy < H), s0[iy, ix], -9)
            if cut: line = ((sx - x0 + 4) * 0.55 + (sy - (HY - 62)) * 0.84) * (1 if keep else -1) * -1; z = np.minimum(z, line - 0.6)
            z = z + 2.2 * (noise(sx * 0.3, sy * 0.3 + t * 3) - 0.5) - (13 if not cut else 9) * u ** 1.5 * (0.35 + 1.4 * noise(sx * 0.16 + 9, sy * 0.10 + t * 1.5)); s = np.maximum(s, np.where(f.y < HY + 4, z, -9))
        for i, q in bits:      # rags of it fall
            v = min(1, max(0, (t - 0.1 * q) / (0.28 + 0.2 * q)))
            if not 0 < v < 1: continue
            bx, by = xx[i] + (-40 if not cut else (26 if yy[i] < HY - 62 else -26)) * v * (0.5 + q), yy[i] + (HY - yy[i]) * v * v; s = np.maximum(s, capsule(f, bx, by, bx + 2, by - 5 * v - 2, 1.5 * (1 - 0.5 * v), 0.3))
        pud = (1 - np.hypot((f.x - HX - 42) / (24 + 10 * sm(u)), (f.y - HY - 1) / 5.2)) * 6 + 2.6 * (noise(f.x * 0.25 + t, f.y * 0.5) - 0.5) - 5 * (1 - sm(t / 0.2)); s = smoke(f, np.maximum(s, pud), t + 1.5, 9 * max(0, 1 - u * 0.8), 1.2, 2.0); abyss(f, s, TOTAL, t + STRIKE, max(0, 1 - t / 0.14), 2.0, flow=(0, -20)); fr.append(f)
    save(OUT, name, fr, (HX, HY))


def mire(front: bool) -> None:
    """The puddle it left is a way through: it widens, and he comes up out of it with the night still on him. Pivot = the stones under him. RISE s in, he bursts out."""
    RISE = 0.36; w, h, cx, cy = 150, 120, 75.0, 104.0; fr = []; r = np.random.default_rng(17); drops = [(r.uniform(-24, 24), r.uniform(150, 290), r.uniform(-55, 55), r.uniform(1.0, 2.6), r.uniform(0, 0.06)) for _ in range(26)]
    for k in range(78):
        t = (k + 1) / 60; f = Frame(w, h); g = 0.55 + 0.45 * sm(t / RISE) + 0.22 * math.exp(-max(0, t - RISE) * 6) * (t > RISE); shut = sm((t - 0.92) / 0.36); rx, ry = 38 * g * (1 - shut), 8.4 * g * (1 - shut)
        d = np.hypot((f.x - cx) / max(0.1, rx), (f.y - cy) / max(0.1, ry)); s = (1 - d) * max(ry, 0.1) + 2.0 * (noise(f.x * 0.22 + t * 1.5, f.y * 0.5) - 0.5); s = np.where(rx > 1, s, -9)
        b = t - RISE      # the wall of it that stands up as he comes, thrown outward and falling back in points
        if b > -0.05:
            A = 60 * max(0, math.sin(math.pi * min(1, (b + 0.05) / 0.5) ** 0.55)); R = 15 + 17 * min(1, (b + 0.05) / 0.3); lean = (f.x - cx) * 0.0022 * np.clip(cy - f.y, 0, 60); q = np.abs(f.x - cx - lean)
            n = noise((f.x - lean) * 0.30 + (0 if front else 60), np.full_like(f.x, 4.0 + t * 1.6)); hh = A * np.exp(-((q - R) / 13) ** 2) * (0.08 + 2.2 * np.clip(n - 0.28, 0, 1) ** 1.3) * (0.62 if front else 1.0) - 9 * noise(f.x * 0.5, f.y * 0.12 + t * 6) * min(1, b * 2 + 0.1)
            s = np.maximum(s, np.where(q < R + 20, np.minimum(hh - (cy + (4 if front else -3) - f.y), (cy + (4 if front else -3)) - f.y + 1), -9))
            for x0, v, vx, z, t0 in drops:
                if (vx * 7 + x0) % 2 < 1 == front: continue
                e = b - t0
                if e <= 0: continue
                y = cy - v * e + 330 * e * e
                if y < cy: s = np.maximum(s, capsule(f, cx + x0 + vx * e, y, cx + x0 + vx * (e - 0.035), cy - v * (e - 0.035) + 330 * (e - 0.035) ** 2, z * (1 - 0.7 * e), 0.3))
        if front: s = np.where(f.y > cy + 0.6 + 1.6 * (noise(f.x * 0.4, np.full_like(f.x, t * 3)) - 0.5) - (np.clip((np.abs(f.x - cx) - 9) * 3.0, 0, 90) * (b > -0.05)), s, -9)
        abyss(f, s, TOTAL, t, max(0, 1 - abs(b) / 0.16) if b > -0.1 else 0, 5.0, light=(0.0, -1.0), flow=(0, 16 - 60 * (b > 0) * math.exp(-max(0, b) * 5)))
        if not front and -0.02 < b < 0.34:      # the light under it goes up with him
            for i in range(9):
                x = cx + (i - 4) * 7.2 + 2 * math.sin(i * 5); z = (0.55 + 0.45 * math.sin(i * 7.7)) * 96 * math.sin(math.pi * min(1, (b + 0.02) / 0.36)) ** 0.7
                if z > 4: thread(f, [(x, cy + 1), (x + (x - cx) * 0.10, cy - z * 0.5), (x + (x - cx) * 0.22, cy - z)], 1.7 * (1 - b / 0.4), 0.3, (TOTAL[3], TOTAL[4], TOTAL[5]))
        fr.append(f)
    save(OUT, "mire_front" if front else "mire_back", fr, (cx, cy))


def slam() -> None:
    """Both claws come down: the air behind each is a torn black blade, painted along the real way of the fingers. Pivot = the stones under him, 0.10 s before the blow."""
    c = fig.d["anims"]["atk_hunt_2"]; h = c["hit"]; w, hh, px, py = 190, 160, 118.0, 142.0; ways = []
    for j in ("hand_l", "hand_r"):
        ways.append([(fig.at(vp.sample(c, h + a), j, (-4 if j[-1] == "l" else -2, 46), UP, px, py), fig.at(vp.sample(c, h + a), j, (0, -6), UP, px, py)) for a in np.linspace(-0.13, 0.011, 34)])
    fr = []
    for k in range(36):
        t = -0.10 + (k + 1) / 60; f = Frame(w, hh); s = np.full_like(f.x, -9.0)
        for wy in ways:
            for i in range(33):
                ti = -0.13 + 0.141 * (i + 1) / 33; age = t - ti
                if age < 0 or age > 0.40: continue
                l = min(1, 1.25 * (1 - (age / 0.40) ** 1.7)); a, m0 = wy[i]; b, m1 = wy[i + 1]
                for q, wd in ((0.0, 2.4), (0.45, 3.2), (0.9, 1.9)):
                    if q > 0.2 + l * 0.9: continue
                    z = lambda p, m: (p[0] + (m[0] - p[0]) * q, p[1] + (m[1] - p[1]) * q)
                    s = np.maximum(s, capsule(f, *z(a, m0), *z(b, m1), wd * l, wd * l))
        s = np.where(s > -5, s + 1.8 * (noise(f.x * 0.34, f.y * 0.2 - t * 2) - 0.5), s); abyss(f, s, TOTAL, t, max(0, 1 - max(0, t) / 0.14), 1.0, stars=0.02, flow=(26, -10)); fr.append(f)
    save(OUT, "slam", fr, (px, py))


STONE = ((22, 27, 31), (44, 54, 58), (72, 86, 90), (118, 134, 136))


def gouge() -> None:
    """Where they strike the floor gives way: a crack runs on under the hero, its slabs are thrown up and turn over, light stands up out of the gaps, and what is under the stones is
    seen for a moment: nothing. Then it falls shut. Pivot = the hero's feet."""
    w, h, cx, cy = 250, 130, 140.0, 108.0; r = np.random.default_rng(9)
    slab = [(cx + 40 - 8.6 * i + r.uniform(-3, 3), 0.014 * i, r.uniform(120, 235), r.uniform(-70, 10), r.uniform(4.5, 9.0), r.uniform(2.6, 4.4), r.uniform(-7, 7), r.uniform(0, 3), i % 2) for i in range(17)] + [(cx + 34 - 9 * i, 0.016 * i + 0.01, r.uniform(200, 330), r.uniform(-130, 40), r.uniform(1.4, 3), r.uniform(1.1, 2), r.uniform(-14, 14), 0, i % 2) for i in range(16)]
    shaft = [(cx + 36 - 11.5 * i + r.uniform(-3, 3), 0.018 * i + 0.015, r.uniform(0.45, 1.0), r.uniform(-0.28, 0.02)) for i in range(12)]
    for front in (0, 1):
        fr = []
        for k in range(57):
            t = (k + 1) / 60; f = Frame(w, h); L = 122 * (1 - math.exp(-t * 15)); q = (cx + 44 - f.x) / max(1, L); shut = sm((t - 0.42) / 0.46)
            if not front:
                wid = np.where((q > 0) & (q < 1), np.clip(q * 9, 0, 1) * np.clip(1 - q, 0, 1) ** 0.6, 0) * 7.2 * (1 - shut); mid = cy - 1 + 5.0 * (noise(f.x * 0.10, np.full_like(f.x, 3.0)) - 0.5) + 2.4 * (noise(np.floor(f.x / 5) * 1.7, np.full_like(f.x, 8.0)) - 0.5)
                s = np.where(wid > 0.3, wid * (0.6 + 0.8 * noise(np.floor(f.x / 4) * 0.9, np.full_like(f.x, 1.0))) - np.abs(f.y - mid) * 1.5, -9); abyss(f, s, TOTAL, t, max(0, 1 - t / 0.2), 8.0, light=(0.0, 1.0), stars=0.02)
                for x, t0, z, lean in shaft:
                    e = t - t0
                    if not 0 < e < 0.34: continue
                    A = 92 * z * math.sin(math.pi * (e / 0.34) ** 0.55); thread(f, [(x, cy), (x + lean * A * 0.5, cy - A * 0.5), (x + lean * A, cy - A)], 2.6 * z * (1 - e / 0.36), 0.35, (TOTAL[3], TOTAL[4], TOTAL[5]))
            for x, t0, v, vx, a, b, spin, q0, side in slab:
                e = t - t0
                if side != front or e <= 0: continue
                y = cy + (3 if front else -3) - v * e + 430 * e * e; e2 = v / 430
                if y > cy + (4 if front else -2) and e > 0.05: continue
                an = q0 + spin * e; c, sn = math.cos(an), math.sin(an); ax, bx = a * c, b * (0.45 + 0.55 * abs(math.sin(an * 1.3 + q0)))      # a slab that turns in the air
                P = lambda u_, v_: (x + vx * e + ax * u_ - bx * v_ * sn, y + a * sn * 0.7 * u_ + bx * v_)
                quad = [P(-1, -0.8), P(0.85, -1), P(1, 0.7), P(-0.75, 1)]; f.poly(quad, STONE[0]); g = 0.72; f.poly([(x + vx * e + (p[0] - x - vx * e) * g, y - 0.7 + (p[1] - y) * g) for p in quad], STONE[1] if (an % 3) < 1.6 else STONE[2])
                if a > 4: f.line(*quad[0], *quad[1], 1.1, 0.8, STONE[3]); f.line(*quad[3], *quad[2], 1.3, 0.9, TOTAL[4] if e < 0.3 else TOTAL[3])
            fr.append(f)
        save(OUT, "gouge_" + ("front" if front else "back"), fr, (cx, cy))


def gash(name: str, cuts: list, rags: list, tones: tuple = (TOTAL, None), sfx: str = "") -> None:
    """The wound: the claws leave places where there is no light at all; they gape, shrink to a burning thread and are gone. Behind him his back is blown out in rags of night. Pivot = his chest."""
    w, h, cx, cy = 210, 160, 118.0, 92.0
    fr = []
    for k in range(33):
        t = (k + 1) / 60; f = Frame(w, h); s = np.full_like(f.x, -9.0); g = 1 - math.exp(-t * 40); sh = sm((t - 0.10) / 0.34)
        for x0, y0, x1, y1, wd, bow in cuts:
            L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; a = ((f.x - cx - x0) * ux + (f.y - cy - y0) * uy) / L; b = -(f.x - cx - x0) * uy + (f.y - cy - y0) * ux - bow * 4 * a * (1 - a)
            prof = np.where((a > 0) & (a < g), np.clip(a * 7, 0, 1) ** 0.7 * np.clip(1 - a, 0, 1) ** 0.55, 0) * wd * (1.15 - 1.05 * sh); teeth = np.clip(noise(a * L * 0.20 + 30 * (b > 0) + x0, np.full_like(a, 4.0)) - 0.35, 0, 1) * wd * 2.4 * (1 - sh); s = np.maximum(s, np.where(prof > 0, prof + teeth * np.clip(prof, 0, 1) - np.abs(b), -9))
        abyss(f, s, tones[0], t, max(0, 1 - t / 0.2, sh - 0.3) * (t < 0.44), 4.0, right=tones[1], cx=cx, stars=0.03, flow=(18, -8), glow=1.4)
        if t < 0.10:
            a0 = (f.x - cx) * 0.8 + (f.y - cy) * 0.6; b0 = -(f.x - cx) * 0.6 + (f.y - cy) * 0.8; f.put((np.abs(b0) * 5 + np.abs(a0) * 0.42 < 22 * (1 - t / 0.12)) | (np.abs(a0) * 5 + np.abs(b0) * 0.5 < 13 * (1 - t / 0.12)), tones[0][5])      # the blink of the blow
        fr.append(f)
    save(OUT, name + "_front" + sfx, fr, (cx, cy)); fr = []
    for k in range(33):
        t = (k + 1) / 60; f = Frame(w, h); s = np.full_like(f.x, -9.0)
        for q, v, wd, life in rags:
            u = t / life
            if u >= 1: continue
            q = math.radians(q); pos = lambda e: (cx - 4 + v * (e - 0.8 * e * e) * math.cos(q), cy + v * (e - 0.8 * e * e) * math.sin(q) + 120 * e * e); x, y = pos(t); xb, yb = pos(max(0, t - 0.10)); z = wd * min(1, 0.4 + 3 * u) * (1 - u) ** 0.6
            s = np.maximum(s, capsule(f, x, y, xb, yb, z * 0.55, z) + (noise(f.x * 0.35 + wd * 9, f.y * 0.35 + t * 6) - 0.6) * z * 1.2)
        s = smoke(f, s, t, 9 * max(0, 1 - t * 2), -0.6, 6.0); abyss(f, s, tones[0], t, max(0, 1 - t / 0.12), 6.0, right=tones[1], cx=cx, light=(0.9, -0.4)); fr.append(f)
    save(OUT, name + "_back" + sfx, fr, (cx, cy))


if __name__ == "__main__":
    for n, fn in {"hunt": hunt, "hunt_fall": lambda: after("hunt_fall", False), "hunt_cut": lambda: after("hunt_cut", True), "mire": lambda: (mire(True), mire(False)), "slam": slam, "drain": drain, "gouge": gouge,
                  "gash_1": lambda: gash("gash_1", [(28, -30, -26, 30, 5.8, -6), (34, -2, 2, 34, 2.4, -3)], [(200, 260, 4.6, .4), (184, 310, 6.0, .44), (168, 250, 4.0, .38), (216, 190, 3.2, .34)]),
                  "gash_2": lambda: gash("gash_2", [(34, -42, -30, 42, 7.6, -8), (-26, -30, 26, 30, 4.4, 6)], [(204, 330, 5.4, .46), (188, 390, 7.4, .5), (172, 340, 5.6, .46), (222, 240, 4.0, .4), (156, 250, 4.0, .4)])}.items():
        if not ONLY or n in ONLY: fn()
