"""Vengeful Frenzy, redone in black smoke and the dead (2026-12-27), 60 fps, px 4.96: python -I wronged.py <rig dir> <out dir> [names]
  vf_1 2 4 5          the scythe's four cuts (reaper.cut); vf_3 the thrust with the top spike; pivot = the rig point "base"
  vf_hit1..4_back/_front  a cut that lands: smoke torn out of him the way the blade went, and the wronged it frees: one more with every cut (0.8 s; pivot = the hero's feet)
  vf_floor_back/_front    the leaping blow splits the floor (1.3 s; same pivot)
  vf_coffin_back/_front   it lands: an iron coffin (coffin.py) rises behind him, the freed dead drag its doors shut on him at 0.18 s, and at 0.52 s it bursts (1.45 s; same pivot)
  vf_ward_back/_front     the shield of soul bone: the freed dead circle him, bone arms linked (1.6 s loop; pivot = its middle)"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import coffin  # noqa: E402
from fxkit import Frame, save  # noqa: E402
from reaper import ONLY, OUT, cut, rent  # noqa: E402
from shroud import BONE, FPS, VOID, Air, Blade, arm, face, paint  # noqa: E402

def thrust():
    def edge(self, clip, t):                                                                  # the spike and the shaft behind it, in place of the blade
        q = self.pose(clip, t); s = self.rig["fx_points"]["scythe_top_spike"][1]; a = np.array(self.at(q, "scythe", s)); b = np.array(self.at(q, "scythe", self.rig["fx_points"]["scythe_gem"][1])); d = a - b; return tuple(a + d * 0.04), tuple(a - d * 0.45), tuple(b)
    keep = Blade.edge; Blade.edge = edge
    cut("vf_3", "atk_frenzy_3", -0.07, 0.03, 0.08, 0.34, 31, [(0.5, 0.1, 30, "arm"), (0.8, 0.4, 10.0, "face")], inner=0.7, up=-14.0); Blade.edge = keep


def hit(n, a, seed):
    """a: the way the blade went (degrees, 0 = right, 90 = down). n of the dead come out."""
    W, H, cx, gy = 170, 150, 92, 130; r = np.random.default_rng(seed); q = math.radians(a); ux, uy = math.cos(q), math.sin(q); y0 = gy - 44; A, C = (Air(W, H, seed + s, gy + 2, up=-34.0, curl=17.0, thin=1.0, drag=1.5, stir=40.0) for s in (0, 9)); bk, ft = [], []
    fan = ((0.0,), (-0.42, 0.42), (-0.62, 0.0, 0.62), (-0.95, -0.32, 0.32, 0.95))[n - 1]; dead = [(q + v, 0.012 * i, (12.5, 11.0, 12.0, 10.5)[i], r.uniform(38, 50)) for i, v in enumerate(fan)]
    for k in range(48):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H)
        if t < 0.2:
            for s in np.linspace(-1, 1, 7):                                                    # the rent: a line of soot along the blade's way, driven on by it
                p = s * 26 * min(1, 0.4 + t / 0.04); g = 1 - 0.5 * abs(s); w = 7.5 * math.sin(s * 5 + t * 34); A.blow(cx + ux * (p + 170 * t) - uy * w, y0 + uy * (p + 170 * t) + ux * w, 5.4 * g + 1.4, 1.3, ux * 340 * g - uy * (90 * s + 12 * w), uy * 340 * g + ux * (90 * s + 12 * w), 0.9)
            if t < 0.07: C.blow(cx + ux * (260 * t - 6), y0 + uy * (260 * t - 6), 3.2, 1.2, ux * 300, uy * 300, 1.0)
        A.step(); C.step(); on = paint(b, A, bite=max(0.0, (t - 0.28) / 0.5) * 1.2); wide = nd.binary_dilation(on, iterations=5)
        for i, (d, t0, z, far) in enumerate(dead):
            u = (t - t0) / 0.66
            if not 0.02 < u < 0.92: continue
            e = 1 - (1 - u) ** 2.3; x, y = cx + far * 1.1 * e * math.cos(d), y0 + far * e * math.sin(d) - 9 * u; dim = 0 if u < 0.5 else 1 if u < 0.72 else 2; only = None if u < 0.55 else wide; g = min(1.0, 0.62 + 4 * u); s = 1 if i % 2 else -1
            arm(b, x - 5 * math.cos(d), y - 5 * math.sin(d) + 3, d + 0.7 * s, z * 2.3 * g, 0.3, 2.4, 0.15 + 0.4 * u, dim, only, s, seed=seed + i); face(b, x, y, z * g, d + 0.12 * math.sin(t * 13 + i), 0.55 + 0.15 * math.sin(t * 25 + i), dim, 1.4, only, s)
        paint(f, C, bite=max(0.0, (t - 0.08) / 0.4) * 1.3)
        for g in (b, f): g.put(g.y > gy + 6, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "vf_hit%d_back" % n, bk, FPS, (cx, gy)); save(OUT, "vf_hit%d_front" % n, ft, FPS, (cx, gy))


def floor():
    W, H, cx, gy = 176, 84, 88, 62; L = 1.3; A, C = Air(W, H, 61, gy, up=-40.0, curl=17.0, thin=1.4, drag=2.0, stir=38.0), Air(W, H, 67, gy + 6, up=-24.0, curl=15.0, thin=2.4, drag=2.6, stir=28.0); r = np.random.default_rng(8); bk, ft = [], []
    stones = [(r.uniform(-160, -20), r.uniform(80, 170), r.uniform(1.7, 3.8), r.uniform(0, 6), r.uniform(-9, 9)) for _ in range(17)]
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); op = min(1, t / 0.06) * (1 - max(0, (t - 0.98) / 0.32))
        if t < 0.16:
            for x in (-42, -30, -17, -5, 8, 21, 34, 43): A.blow(cx + x * (1 + t), gy - 2 - 90 * t, 4.0 - 10 * t, 1.25, x * 3.4, -230 - 50 * math.cos(x), 0.9)
            for s in (-1, 1): C.blow(cx + s * (16 + 260 * t), gy + 3, 4.2, 1.2, s * 380, -24, 0.9)
        A.step(); C.step(); rent(b, cx, gy, op, False, 5, 1 - t / L); paint(b, A, bite=max(0.0, (t - 0.12) / 0.7) * 1.25); rent(f, cx, gy, op, True, 5, 0); paint(f, C, bite=max(0.0, t / 0.6 * 1.3 - 0.15))
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a); x, y = cx + v * t * math.cos(q), gy + 2 + v * t * math.sin(q) + 330 * t * t
            if y < gy + 5:
                g = f if i % 3 == 0 else b; c, s = math.cos(a0 + w * t), math.sin(a0 + w * t); X, Y = (g.x - x) * c + (g.y - y) * s, -(g.x - x) * s + (g.y - y) * c; m = (np.abs(X) < z) & (np.abs(Y) < z * 0.7); g.put((np.abs(X) < z + 0.9) & (np.abs(Y) < z * 0.7 + 0.9), VOID); g.put(m, (52, 50, 62)); g.put(m & (Y < -0.1 * z), (92, 90, 104))
        f.put(f.y > gy + 14, (0, 0, 0), 0); bk.append(b); ft.append(f)
    save(OUT, "vf_floor_back", bk, FPS, (cx, gy)); save(OUT, "vf_floor_front", ft, FPS, (cx, gy))


def iron_coffin():
    W, H, cx, gy = 230, 176, 115, 146; A, C = (Air(W, H, q, gy + 5, up=-36.0, curl=17.0, thin=1.2, drag=1.6, stir=38.0) for q in (71, 79)); r = np.random.default_rng(9); bk, ft = [], []; SHUT, OPEN = 0.18, 0.52
    whole = Frame(W, H); coffin.stamp(whole, "shell", cx, gy + 5); [coffin.stamp(whole, w, cx, gy + 5) for w in ("left", "right")]; seeds = [(cx + r.uniform(-32, 32), gy - r.uniform(-2, 86)) for _ in range(26)]; near = np.argmin([(whole.x - a) ** 2 + (whole.y - b) ** 2 for a, b in seeds], 0); solid = whole.a[..., 3] > 0
    crack = ((near != np.roll(near, 1, 0)) | (near != np.roll(near, 1, 1))) & solid; rot = nd.gaussian_filter(r.standard_normal((H, W)), 1.6); rot = (rot - rot.min()) / np.ptp(rot); plates = [(a - cx, b - gy + 44, r.uniform(0.75, 1.3), r.uniform(-7, 7)) for a, b in seeds]
    for k in range(87):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); up = 1 - (1 - min(1, t / 0.10)) ** 2.4; q = min(1.0, max(0.0, t - 0.075) / 0.105); ang = round(2.1 * (1 - q ** 1.8), 1); jolt = 2.2 * math.sin((t - SHUT) * 95) * math.exp(-(t - SHUT) * 17) if t > SHUT else 0.0; shiver = (1.0 if k % 4 < 2 else -1.0) * (t > 0.40); x, y = cx + shiver, gy + 5 + 92 * (1 - up) + abs(jolt); above = f.y < gy + 9
        if t < 0.12:
            for u in (-46, -30, 30, 46): A.blow(cx + u, gy - 2 - 330 * t, 6.0, 1.2, u * 3, -300, 0.9)
        if SHUT <= t < SHUT + 0.07:                                                           # the air is driven out between the doors and under them
            for v in (12, 34, 58, 80): C.blow(cx + 3, gy + 4 - v, 2.6, 1.1, 260 * math.sin(v), -40, 1.0)
            for s in (-1, 1): C.blow(cx + s * (26 + 300 * (t - SHUT)), gy + 4, 4.0, 1.2, s * 330, -20, 0.9)
        if OPEN <= t < OPEN + 0.12:
            for i in range(9): g = i * 0.7 + 0.3; A.blow(cx + 16 * math.cos(g), gy - 42 + 24 * math.sin(g), 8.0, 1.4, 420 * math.cos(g), 380 * math.sin(g) - 60, 1.0)
        A.step(); C.step(); on = paint(b, A, bite=max(0.0, (t - 0.72) / 0.7) * 1.25); wide = nd.binary_dilation(on, iterations=4)
        if t < OPEN:
            coffin.stamp(b, "shell", x, y, only=above)
            for w, s in (("left", -1), ("right", 1)):
                coffin.stamp(f, w, x, y, ang, only=above)
                if 0.03 < t < SHUT + 0.12:                                                    # two of the dead on each door, dragging it
                    late = max(0.0, (t - SHUT) / 0.12)
                    for h, z, i in ((1.72, 12.0, 0), (0.92, 11.0, 1)):
                        u, v = coffin.edge(w, ang, h); hx, hy = x + u, y + v; sx, sy_ = hx + s * (21 - 5 * q) , hy - 6 + 4 * i; g = math.atan2(hy - sy_, hx - sx); dim = 0 if late < 0.3 else 1 if late < 0.7 else 2
                        arm(f, sx, sy_ + 4, g, math.hypot(hx - sx, hy - sy_) + 6, 0.2 * s, 2.5, 0.75, dim, above, s, seed=11 + i); face(f, sx + s * 3, sy_ - 3, z, -math.pi / 2 - s * 0.45, 0.6, dim, 1.35, above, -s)
            if t > 0.34:                                                                      # it strains: seams run through the iron from the middle out, something dim behind them
                run = crack & (np.hypot((f.x - cx) * 1.3, f.y - gy + 44) < 74 * (t - 0.34) / 0.12); f.put(nd.binary_dilation(run) & solid, VOID); f.put(run & (r.uniform(0, 1, run.shape) < 0.35 + 3 * (t - 0.40)), (76, 44, 96) if t < 0.47 else (120, 34, 104))
        else:                                                                                 # it bursts into its plates
            u = t - OPEN; e = 1 - math.exp(-5.5 * u); iy, ix = np.mgrid[0:H, 0:W]
            for i, (dx, dy, g, w) in enumerate(plates):
                if u > 0.60: break
                px, py = seeds[i]; ox, oy = dx * 1.9 * g * e, dy * 1.0 * g * e - 16 * e + 300 * u * u; a = round(w * u / 0.35) * 0.35; c, s = math.cos(a), math.sin(a); X, Y = ix - px - ox, iy - py - oy; jx, jy = np.round(X * c + Y * s + px).astype(int), np.round(-X * s + Y * c + py).astype(int); ok = (jx >= 0) & (jy >= 0) & (jx < W) & (jy < H); m = np.zeros((H, W), bool); m[ok] = (near[jy[ok], jx[ok]] == i) & solid[jy[ok], jx[ok]]; m &= (iy < gy + 8)
                if u > 0.40: m &= rot > (u - 0.40) * 5.0
                gg = f if i % 5 == 0 else b; rim = nd.binary_dilation(m) & ~m & (iy < gy + 9); col = whole.a[np.clip(jy, 0, H - 1), np.clip(jx, 0, W - 1), :3].astype(float) * (1.0 if u < 0.2 else 0.72); gg.put(rim, VOID); gg.a[m, :3] = col[m].astype(np.uint8); gg.a[m, 3] = 255
            for i, (g, far) in enumerate(((-2.7, 66), (-2.05, 60), (-1.1, 60), (-0.45, 66))):       # and lets all four go
                v = u / 0.62
                if 0 < v < 0.9: e2 = 1 - (1 - v) ** 2.2; X, Y = cx + far * e2 * math.cos(g), gy - 46 + far * 0.95 * e2 * math.sin(g) - 8 * v; dim = 0 if v < 0.45 else 1 if v < 0.7 else 2; o_ = None if v < 0.5 else wide; s = 1 if i % 2 else -1; arm(b, X - 5 * math.cos(g), Y + 3, g + 0.75 * s, 27, 0.3, 2.4, 0.15, dim, o_, s, seed=20 + i); face(b, X, Y, 12.0, g, 0.65, dim, 1.4, o_, s)
        paint(f, C, bite=max(0.0, (t - 0.30) / 0.4) * 1.3)
        for g in (b, f): g.put(g.y > gy + 11, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "vf_coffin_back", bk, FPS, (cx, gy)); save(OUT, "vf_coffin_front", ft, FPS, (cx, gy))


def ward():
    W, H, cx, cy = 176, 108, 88, 58; T = 96; A, C = (Air(W, H, s, None, up=-20.0, curl=13.0, thin=2.0, drag=2.2, stir=26.0) for s in (83, 89)); bk, ft = [], []; N = 5
    for k in range(3 * T):
        t = k / FPS; w = 2 * math.pi / 1.6 / N * 1; b, f = Frame(W, H), Frame(W, H); L = []
        for i in range(N):
            a = 2 * math.pi * i / N - w * t; z = math.sin(a); x, y = cx + 47 * math.cos(a), cy + 15 * z + 3.5 * math.sin(2 * a); L.append((z, x, y, a)); near = z > 0; [(C if near else A).blow(x - q * math.sin(a), y + 2 + 0.2 * q * math.cos(a), 5.6, 0.95, 80 * math.sin(a), -26 * math.cos(a), 0.9) for q in (2, 11, 20)]
        A.step(); C.step()
        if k < 2 * T: continue
        paint(b, A, bite=0.12); paint(f, C, bite=0.12)
        for z, x, y, a in sorted(L):
            g = f if z > 0 else b; dim = 0 if z > 0.1 else 1; s = 10.0 + 2.2 * z; d = 1 if math.sin(a) > 0 else -1; go = math.atan2(-15 * math.cos(a), 47 * math.sin(a))
            arm(g, x - 4 * math.cos(go), y + 4, go + math.pi, s * 2.7, 0.2 * d, 2.4, 0.35, dim, None, d, seed=int(round(a * 3)) % 1 + 5); face(g, x, y, s, -math.pi / 2 + 0.55 * math.cos(go), 0.35 + 0.2 * math.sin(2 * a), dim, 1.3, None, d)
        bk.append(b); ft.append(f)
    save(OUT, "vf_ward_back", bk, FPS, (cx, cy), True); save(OUT, "vf_ward_front", ft, FPS, (cx, cy), True)


JOBS = {"vf_1": lambda: cut("vf_1", "atk_frenzy_1", -0.085, 0.10, 0.09, 0.36, 23, [(0.35, 0.3, 10.5, "face"), (0.7, 0.1, 31, "arm")]),
        "vf_2": lambda: cut("vf_2", "atk_frenzy_2", -0.07, 0.05, 0.08, 0.36, 29, [(0.3, 0.4, 10.0, "face"), (0.6, 0.2, 11.5, "face"), (0.8, 0.1, 30, "arm")]),
        "vf_3": thrust,
        "vf_4": lambda: cut("vf_4", "atk_frenzy_4", -0.05, 0.11, 0.06, 0.38, 37, [(0.25, 0.3, 11.0, "face"), (0.5, 0.1, 31, "arm"), (0.72, 0.4, 11.0, "face"), (0.9, 0.2, 9.5, "face")], up=-30.0),
        "vf_5": lambda: cut("vf_5", "atk_frenzy_5", -0.10, 0.045, 0.11, 0.42, 41, [(0.3, 0.2, 11.5, "face"), (0.5, 0.5, 33, "arm"), (0.66, 0.3, 12.5, "face"), (0.85, 0.1, 34, "arm")], hot=1.25),
        "vf_hit1": lambda: hit(1, -62, 301), "vf_hit2": lambda: hit(2, 128, 303), "vf_hit3": lambda: hit(3, 182, 305), "vf_hit4": lambda: hit(4, -112, 307), "vf_floor": floor, "vf_coffin": iron_coffin, "vf_ward": ward}
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
