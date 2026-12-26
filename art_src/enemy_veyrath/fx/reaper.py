"""Twin Black Scythes, redone in black smoke and the dead (2026-12-26), 60 fps, px 4.96: python -I reaper.py <rig dir> <out dir> [names]
  sh_gust    one beat of the wings: soot pressed down and rolling away on both sides (every skill that takes off); pivot = the ground under him
  sh_knee    a small one: a knee or a foot comes down
  sh_wake    the soot he drags over the floor as he glides
  rp_fall    the scythe comes down: smoke torn off the blade along its real way, the dead dragged down in it; pivot = the rig point "base"
  rp_rip     it is torn out and up
  rp_pit_back / _front    where it goes into the floor: a black rent, soot bursting up round him, arms that reach for his legs; pivot = the hero's feet
  rp_torn_back / _front   what the second cut takes out of him: a column of soot torn upward, faces screaming in it"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402
from shroud import ASH, BONE, DUSK, EDGE, FPS, RIM, SOOT, VOID, Air, Blade, arm, face, paint  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]


def cut(name, clip, t0, t1, lead, life, seed, dead, inner=1.0, up=-20.0, size=(172, 150, 104.0, 141.0), hot=1.0):
    """The blade's way t0..t1 (s from the blow). dead: (moment 0..1 on the way, place 0 tip .. 1 root, size, kind)."""
    W, H, px, py = size; B = Blade(RIG, W, H, px, py); A = Air(W, H, seed, int(py) + 1, up=up, curl=13.0, thin=2.3, drag=3.4, stir=20.0); r = np.random.default_rng(seed); fr = []
    n = 5; E = lambda t: [np.array(p) for p in B.edge(clip, t)]; souls = [dict(q=q, s=s, z=z, kind=k, pos=None) for q, s, z, k in dead]; F = int((lead + t1 + life) * 60)
    for k in range(F):
        now = -lead + k / FPS
        for j in range(n):                                                                   # the soot pours off the whole edge, thick at the tip
            t = now + j / n / FPS
            if not t0 <= t <= t1: continue
            a, b = E(t), E(t - 0.006); fade = min(1.0, (t - t0) / 0.02 + 0.3)
            for s in np.linspace(0, inner, 9):
                p = a[0] + (a[1] - a[0]) * s * 1.6 if s < 0.62 else a[1] + (a[2] - a[1]) * (s - 0.62) * 0.9; o = b[0] + (b[1] - b[0]) * s * 1.6 if s < 0.62 else b[1] + (b[2] - b[1]) * (s - 0.62) * 0.9
                v = (p - o) / 0.006 * 0.16; A.blow(*p, 5.2 - 2.6 * s, (1.3 - 0.5 * s) * fade, v[0], v[1], 0.35)
        A.step(); f = Frame(W, H); gone = max(0.0, (now - t1) / life); on = paint(f, A, bite=max(0.0, gone * 1.25 - 0.15)); inside = nd.binary_erosion(on)
        for q in souls:
            tq = t0 + (t1 - t0) * q["q"]
            if q["pos"] is None:
                if now < tq: continue
                a, b = E(tq), E(tq - 0.01); p = a[0] + (a[1] - a[0]) * q["s"] * 1.4; v = (p - (b[0] + (b[1] - b[0]) * q["s"] * 1.4)) / 0.01; q["pos"], q["vel"], q["born"] = p, v * 0.12, now; q["ang"] = math.atan2(v[1], v[0])
            wd = np.array(A.wind(*q["pos"])); q["vel"] = q["vel"] * 0.86 + wd * 0.14; q["pos"] = q["pos"] + q["vel"] / FPS; age = (now - q["born"]) / (life + t1 - tq); dim = 0 if age < 0.42 else 1 if age < 0.66 else 2
            if age > 0.86: continue
            back = q["ang"] + math.pi                                                        # dragged by the hair: the crown leads, the mouth trails behind
            if q["kind"] == "face": face(f, *q["pos"], q["z"], q["ang"], 0.6 + 0.4 * math.sin(age * 9), dim, 1.3, nd.binary_dilation(on, iterations=2))
            else: arm(f, *q["pos"], back + 0.25, q["z"], 0.22, 2.4, 0.25 + 0.5 * age, dim, nd.binary_dilation(on, iterations=5))
        for age, col, w in ((3, EDGE[0], 2.2), (2, EDGE[1], 1.8), (1, EDGE[1], 2.0), (0, EDGE[2], 1.5)):       # the edge itself, three frames long
            for j in range(6):
                t = now - (age + j / 6) / FPS
                if not t0 + 0.02 <= t <= t1: continue
                a, c = E(t), E(t - 1 / 6 / FPS)
                if age == 3 and j % 2: continue
                f.line(*c[0], *a[0], w * hot, w * hot, col)
                if age < 2: f.line(*a[0], *(a[0] + (a[1] - a[0]) * (0.5 - 0.2 * age)), w * 0.8 * hot, 0.7, col)
        f.put(f.y > py + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, FPS, (px, py))


def gust(name="sh_gust", power=1.0, seed=11, life=0.8):
    W, H, cx, gy = 290, 62, 145, 50; A = Air(W, H, seed, gy, up=-20.0, curl=17.0, thin=1.6, drag=1.8, stir=40.0); r = np.random.default_rng(seed); fr = []; bits = [(r.choice((-1, 1)), r.uniform(60, 190), r.uniform(20, 90), r.uniform(0, 6), r.uniform(2.6, 4.4)) for _ in range(9)]
    for k in range(int(life * 60)):
        t = k / FPS
        if t < 0.26:                                                                          # thin ragged streams pressed out along the floor, each at its own pace
            for q, (g, h, w) in enumerate(((1.0, 1.5, 3.0), (0.72, 4.5, 2.6), (0.5, 8.0, 2.3), (0.85, 3.0, 2.2))):
                for s in (-1, 1):
                    if math.sin(t * 90 + q * 2.1 + s) > -0.35: A.blow(cx + s * (7 + 330 * g * t * power ** 0.5), gy - h * (0.5 + 3 * t), w, 1.2, s * 430 * g * power, -30 - 9 * h, 1.3)
        A.step(); f = Frame(W, H); paint(f, A, bite=max(0.0, t / life * 1.3 - 0.25))
        for s, vx, vy, ph, z in bits:                                                         # torn scraps of wing: a dark sliver that turns
            u = t / (life * 0.9)
            if u < 1: x, y = cx + s * (10 + vx * t * (1 - 0.45 * u)), gy - 5 - vy * t + 95 * t * t; g = ph + 9 * t; f.line(x - z * math.cos(g), y - z * 0.5 * math.sin(g), x + z * math.cos(g), y + z * 0.5 * math.sin(g), 2.6, 0.7, VOID); f.line(x, y, x + z * math.cos(g), y + z * 0.5 * math.sin(g), 0.9, 0.5, DUSK)
        f.put(f.y > gy - 0.5 + (t < 0.16), (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, FPS, (cx, gy))


def wake():
    W, H, cx, gy = 100, 44, 30, 36; A = Air(W, H, 23, gy, up=-24.0, curl=17.0, thin=2.0, drag=2.0, stir=40.0); fr = []
    for k in range(36):
        t = k / FPS
        if t < 0.24: A.blow(cx + 130 * t, gy - 3, 4.4 - 8 * t, 1.1, 250, -44, 1.0); A.blow(cx + 200 * t, gy - 1.5, 3.2, 1.1, 300, 0, 1.0)
        A.step(); f = Frame(W, H); paint(f, A, bite=max(0.0, t / 0.6 * 1.3 - 0.2)); f.put(f.y > gy + 1.5, (0, 0, 0), 0); fr.append(f)
    save(OUT, "sh_wake", fr, FPS, (cx, gy))


def rent(f, cx, gy, op, near, r0, heat):
    """The floor torn open in one long black gash: a jagged far lip and a near one, stone grey, violet only deep inside."""
    r = np.random.default_rng(r0); xs = np.linspace(-46, 46, 24); T = (1 - (xs / 47) ** 2) ** 0.7; top, bot = -4.4 * T * r.uniform(0.45, 1.25, 24) - 0.4, 4.0 * T * r.uniform(0.45, 1.25, 24) + 0.4; u, v = f.x - cx, f.y - gy; a, b = np.interp(u, xs, top) * op, np.interp(u, xs, bot) * op; on = (np.abs(u) < 46) & (u > 46 - 92 * min(1, op * 1.4))
    if near: f.put(on & (v > b - 0.6) & (v < b + 1.2), VOID); f.put(on & (v > b + 0.4) & (v < b + 1.5) & (np.sin(u * 1.1) > -0.4), (70, 68, 82)); return
    f.put(on & (v > a - 1.2) & (v < b + 0.8), VOID); f.put(on & (v > a - 1.9) & (v < a - 0.9) & (np.sin(u * 0.9 + 1) > -0.5), (92, 90, 104)); f.put(on & (v > a) & (v < a + (b - a) * 0.4) & (np.floor(u / 3) % 2 == 0), (36, 32, 44)); f.put(on & (v > a + (b - a) * 0.62) & (v < b - 0.5) & (heat > 0.3), (60, 24, 80))


def pit():
    W, H, cx, gy = 176, 132, 88, 112; L = 1.45; A, C = Air(W, H, 31, gy, up=-46.0, curl=17.0, thin=1.15, drag=1.7, stir=38.0), Air(W, H, 37, gy + 6, up=-30.0, curl=14.0, thin=2.6, drag=3.0, stir=24.0); r = np.random.default_rng(5); bk, ft = [], []
    jets = [(x, r.uniform(0, 0.06), r.uniform(0.75, 1.1)) for x in (-41, -32, -22, -12, -2, 9, 19, 30, 40)]; arms = [(-36, 0.18, 31, -1.72, 0, 1), (-22, 0.10, 42, -1.55, 0, -1), (31, 0.15, 37, -1.45, 0, -1)]; low = [(-15, 0.14, 21, -1.25, 1)]
    stones = [(r.uniform(-155, -25), r.uniform(70, 190), r.uniform(1.6, 3.6), r.uniform(0, 6), r.uniform(-9, 9)) for _ in range(15)]; heads = [(-24, 0.03, 8.5, -1.7), (13, 0.07, 10.0, -1.45), (36, 0.12, 7.0, -1.25)]; hp = [None] * 3
    for k in range(int(L * 60)):
        t = k / FPS
        for x, t0, g in jets:
            if 0 <= t - t0 < 0.16: A.blow(cx + x + (t - t0) * x * 1.5, gy - 3 - 170 * g * (t - t0), 4.6 * g * (1 - 2.5 * (t - t0)), 1.35, x * 1.8, -520 * g, 0.9)
            elif 0.13 <= t - t0 < 0.62: A.blow(cx + x + 3 * math.sin(t * 19 + x), gy - 1, 3.0 * g, 1.0, 40 * math.sin(t * 23 + x), -130 * g, 0.9)
        if t < 0.1:
            for s in (-1, 1): C.blow(cx + s * (14 + 200 * t), gy + 3, 4.2, 1.1, s * 270, -26, 0.7)
        A.step(); C.step(); b, f = Frame(W, H), Frame(W, H); op = min(1, t / 0.07) * (1 - max(0, (t - 1.1) / 0.35)); bite = max(0.0, (t - 0.32) / 0.95) * 1.25; rent(b, cx, gy, op, False, 3, 1 - t / L); on = paint(b, A, bite=bite); wide = nd.binary_dilation(on, iterations=2)
        for i, (x, t0, z, g) in enumerate(heads):
            if t < t0 or t > 0.72: continue
            if hp[i] is None: hp[i] = [np.array([cx + x, gy - 8.0]), np.array([x * 0.9, -230.0])]
            p, v = hp[i]; v *= 0.93; p += v / FPS; age = (t - t0) / 0.62; face(b, *p, z * min(1, 0.6 + 4 * age), g + 0.12 * math.sin(t * 11 + i), 0.75 + 0.25 * math.sin(t * 25 + i), 0 if age < 0.45 else 1 if age < 0.75 else 2, 1.35, wide, 1 if i % 2 else -1)
        for x, t0, z, g, d, sd in arms:                                                          # out of the rent, over the edge, and drawn back in
            q = (t - t0) / 0.13; e = min(1, max(0, q)) * (1 - max(0.0, (t - 0.86) / 0.34))
            if e > 0.3: arm(b, cx + x, gy + 2, g + 0.10 * math.sin(t * 7 + x), z * e, 0.30, 3.0, 0.15 + 0.85 * min(1.0, max(0, (t - t0 - 0.28) * 2.6)), d, None, sd, seed=int(x) + 50)
        rent(f, cx, gy, op, True, 3, 0)
        for x, t0, z, g, sd in low:
            e = min(1, max(0, (t - t0) / 0.12)) * (1 - max(0.0, (t - 0.8) / 0.3))
            if e > 0.35: arm(f, cx + x, gy + 5, g + 0.08 * math.sin(t * 8 + x), z * e, 0.28, 2.7, 0.15 + 0.85 * min(1.0, max(0, (t - t0 - 0.22) * 3)), 0, None, sd, seed=int(x) + 50)
        paint(f, C, bite=max(0.0, t / 0.7 * 1.3 - 0.2))
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a); x, y = cx + v * t * math.cos(q), gy + 2 + v * t * math.sin(q) + 330 * t * t
            if y < gy + 5:
                g = f if i % 3 == 0 else b; c, s = np.cos(a0 + w * t), np.sin(a0 + w * t); X, Y = (g.x - x) * c + (g.y - y) * s, -(g.x - x) * s + (g.y - y) * c; g.put((np.abs(X) < z + 0.9) & (np.abs(Y) < z * 0.7 + 0.9), VOID); g.put((np.abs(X) < z) & (np.abs(Y) < z * 0.7), (52, 50, 62)); g.put((np.abs(X) < z) & (np.abs(Y) < z * 0.7) & (g.y < y - 0.2 * z), (98, 96, 110))
        f.put(f.y > gy + 12, (0, 0, 0), 0); bk.append(b); ft.append(f)
    save(OUT, "rp_pit_back", bk, FPS, (cx, gy)); save(OUT, "rp_pit_front", ft, FPS, (cx, gy))


def torn():
    W, H, cx, gy = 150, 156, 75, 142; L = 0.95; A, C = (Air(W, H, s, gy, up=-60.0, curl=17.0, thin=1.25, drag=1.3, stir=36.0) for s in (43, 47)); bk, ft = [], []; heads = [(0.02, 10.0, 0.2, -5), (0.10, 12.0, 2.4, 6), (0.19, 9.0, 4.3, -7)]
    for k in range(int(L * 60)):
        t = k / FPS
        for i in range(4):                                                                    # four strands wound round him, wrung upward
            a = i * math.pi / 2 + 15 * t; R = 15 - 10 * t; x, z = cx + R * math.cos(a), math.sin(a)
            if t < 0.3: (A if z < 0 else C).blow(x, gy - 4 - 330 * t, (5.4 if z < 0 else 3.4) * (1 - 1.6 * t), 1.3, -R * 15 * math.sin(a), -460 + 600 * t, 0.8)
        if t < 0.34: A.blow(cx + 8 * math.sin(t * 40), gy - 6 - 40 * t, 5.5, 1.2, 60 * math.sin(t * 31), -330, 0.9)
        A.step(); C.step(); b, f = Frame(W, H), Frame(W, H); bite = max(0.0, (t - 0.22) / 0.73) * 1.2; on = paint(b, A, bite=bite); paint(f, C, bite=min(1.2, bite * 1.35 + max(0, t - 0.1))); wide = nd.binary_dilation(on, iterations=3)
        for t0, z, ph, off in heads:
            u = (t - t0) / 0.62
            if 0 < u < 0.8: h = 112 * (1 - (1 - u) ** 2.1); x = cx + off + 13 * math.sin(ph + 5 * u); face(b, x, gy - 26 - h, z * min(1, 0.55 + 3 * u), -math.pi / 2 + 0.35 * math.cos(ph + 5 * u), 1.0, 0 if u < 0.4 else 1 if u < 0.7 else 2, 1.35, wide, 1 if off > 0 else -1)
        for g in (b, f): g.put(g.y > gy + 8, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "rp_torn_back", bk, FPS, (cx, gy)); save(OUT, "rp_torn_front", ft, FPS, (cx, gy))


JOBS = {"sh_gust": gust, "sh_knee": lambda: gust("sh_knee", 0.5, 17, 0.6), "sh_wake": wake, "rp_pit": pit, "rp_torn": torn,
        "rp_fall": lambda: cut("rp_fall", "atk_scythe_1", -0.12, 0.045, 0.13, 0.42, 5, [(0.35, 0.25, 10.0, "face"), (0.64, 0.5, 12.0, "face"), (0.22, 0.35, 31, "arm"), (0.93, 0.25, 33, "arm")]),
        "rp_rip": lambda: cut("rp_rip", "atk_scythe_2", -0.075, 0.12, 0.085, 0.42, 7, [(0.45, 0.35, 10.5, "face"), (0.62, 0.0, 32, "arm"), (0.8, 0.5, 11.0, "face")], up=-34.0)}
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
