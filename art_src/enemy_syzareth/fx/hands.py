"""The Two Hands: python -I hands.py <rig dir> <out dir> [names]. Gold (his sun arm) out of the tear on the right, silver (his moon arm) out of the one on the left; his own pictures, grown.
  tear_g / tear_s     the great tears, for the whole move      cuff_g / cuff_s   the small ones on his wrists (hang on them)
  gold_1 _4 _5, silver_2 _3 _5 (until the defence), _out (drawn back), _off (gold only: a parry throws it up)      quake_1 / _4 where the palm meets the floor"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from claw import GOLD, GOLD_V, IRON, IRON_V, hand  # noqa: E402
from giant import Giant, rot  # noqa: E402
from hunt import STONE, gash, sm  # noqa: E402
from kit import Frame, save  # noqa: E402
from states import hole  # noqa: E402
from umbra import MOON, SUN, abyss, capsule, noise, smoke, thread  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
D = json.loads((RIG / "rig.json").read_text()); G = Giant(D, RIG, "twin", ["forearm_l", "forearm_r"]); SC = 2.5
W, H, HX, HY = 236, 164, 62.0, 152.0; V = {s: (np.array(next(p["pivot"] for p in D["parts"] if p["name"] == "hand_" + s)) / 2 - G.at["forearm_" + s]) for s in "lr"}; ROOT = {"g": np.array([HX + 30, HY - 98]), "s": np.array([HX - 25, HY - 98])}; TONE = {"g": SUN, "s": MOON}; SIDE = {"g": "l", "s": "r"}


def key(ks: list, t: float) -> np.ndarray:
    if t <= ks[0][0]: return np.array(ks[0][1], float)
    for (t0, a, *_), (t1, b, *e) in zip(ks, ks[1:]):
        if t <= t1: u = (t - t0) / (t1 - t0); u = {"i": u ** 2.8, "o": 1 - (1 - u) ** 2.8, "l": u}.get(e[0] if e else "s", u * u * (3 - 2 * u)); return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * u
    return np.array(ks[-1][1], float)


# [turn of the arm (0 hangs down, + to the left), how far the wrist is out of the tear (cells), turn of the hand, spread, curl]
RG, DOWN, HELD, LIFT = [8, -46, 0, 0.5, 0.5], [25, 42, -19, 1.05, 0.42], [26, 46, -21, 1.1, 0.62], [20, 26, -10, 0.6, 0.5]; RS, RIGHT = [30, -46, 0, 0.5, 0.5], [-66, 30, -14, 0.5, 0.7]
WAY = {"gold_1": [(-0.86, RG), (-0.60, [6, -20, 10, 0.5, 0.7]), (-0.24, [2, -8, 6, 1.5, 0.05]), (-0.10, [0, -14, 14, 1.75, -0.05], "s"), (0.0, DOWN, "i"), (0.08, HELD, "o"), (0.40, [26, 45, -20, 1.1, 0.66], "l")],
       "gold_1_out": [(0.0, HELD), (0.12, [24, 40, -8, 0.8, 0.8], "s"), (0.42, RG, "s"), (1.45, RG, "l")],
       "gold_1_off": [(0.0, HELD), (0.09, [-26, 6, 26, 1.7, -0.1], "o"), (0.42, RG, "s"), (1.45, RG, "l")],
       "silver_2": [(-0.42, [72, -30, 20, 0.6, 0.5]), (-0.16, [56, 2, 24, 1.3, 0.1]), (-0.09, [60, 0, 30, 1.45, 0.0], "l"), (0.0, [-12, 44, 4, 1.0, 0.34], "i"), (0.10, [-62, 33, -16, 0.6, 0.66], "o"), (0.30, RIGHT, "l")],
       "silver_3": [(-0.31, RIGHT), (-0.09, [-80, 28, -26, 1.3, 0.1]), (0.0, [-6, 44, -4, 1.0, 0.34], "i"), (0.10, [54, 34, 18, 0.6, 0.66], "o"), (0.22, [62, 28, 16, 0.6, 0.6], "l"), (0.62, RS, "s"), (1.25, RS, "l")],
       "gold_4": [(-0.53, RG), (-0.20, [-10, -14, 12, 1.7, 0.0]), (-0.09, [-14, -22, 22, 1.9, -0.1], "l"), (0.0, [26, 47, -20, 1.2, 0.42], "i"), (0.07, [27, 53, -23, 1.25, 0.66], "o"), (0.42, [27, 52, -22, 1.2, 0.72], "l")],
       "gold_4_out": [(0.0, [27, 53, -23, 1.25, 0.7]), (0.22, LIFT, "s"), (0.60, LIFT, "l")], "gold_4_off": [(0.0, [27, 53, -23, 1.25, 0.7]), (0.09, [-30, 8, 28, 1.8, -0.1], "o"), (0.32, LIFT, "s"), (0.60, LIFT, "l")],
       "gold_5": [(-0.60, LIFT), (-0.20, [-60, 16, 0, 1.5, 0.0]), (-0.09, [-66, 14, -4, 1.7, -0.1], "l"), (0.0, [-6, 44, 38, 1.0, 0.30], "i"), (0.07, [0, 46, 44, 0.9, 0.55], "o"), (0.40, [-1, 46, 43, 0.9, 0.62], "l")], "gold_5_out": [(0.0, [0, 46, 44, 0.9, 0.62]), (0.62, [-2, 42, 38, 0.9, 0.7], "l")],
       "silver_5": [(-0.60, RS), (-0.20, [54, 6, 0, 1.5, 0.0]), (-0.09, [60, 4, 4, 1.7, -0.1], "l"), (0.0, [10, 44, -38, 1.0, 0.30], "i"), (0.07, [5, 46, -44, 0.9, 0.55], "o"), (0.40, [6, 46, -43, 0.9, 0.62], "l")], "silver_5_out": [(0.0, [5, 46, -44, 0.9, 0.62]), (0.62, [8, 42, -38, 0.9, 0.7], "l")]}
AT = {1: 1.55, 2: 2.15, 3: 2.62, 4: 3.45, 5: 4.35}


def arm(f: Frame, w: str, p, t: float, trail=(), fade: float = 0.0) -> np.ndarray:
    """The arm out of its tear. Returns the middle of the hand."""
    s = SIDE[w]; R = ROOT[w]; d = rot(p[0]) @ np.array([0.0, 1.0]); wrist = R + d * p[1]; v = V[s]; lean = math.degrees(math.atan2(-v[0], v[1])); M = rot(p[0] - lean) * SC; g = Frame(f.a.shape[1], f.a.shape[0])
    out = (f.x - R[0]) * d[0] + (f.y - R[1]) * d[1] + 7 * (noise(f.x * 0.2, f.y * 0.2 + t * 3) - 0.5) > 0; on = G.lay(g, "forearm_" + s, M, wrist - M @ v, out); h = Frame(f.a.shape[1], f.a.shape[0]); hand(h, wrist, p[0] + p[2], 1.1, p[3], p[4], *((GOLD, GOLD_V, 1) if w == "g" else (IRON, IRON_V, -1)), t); hk = (h.a[..., 3] > 0) & out; g.a[hk] = h.a[hk]; on = on | hk
    from figure import field
    q = field(on) if on.any() else np.full(on.shape, -9.0); mid = wrist + rot(p[0] + p[2]) @ np.array([0.0, 34.0])
    if len(trail) > 1:
        r = np.full_like(q, -9.0)
        for i in range(len(trail) - 1): u = (i + 1) / len(trail); r = np.maximum(r, capsule(f, *trail[i], *trail[i + 1], 19 * u, 19 * (u + 1 / len(trail))))
        r = np.where(r > -6, r + 15 * (noise(f.x * 0.09, f.y * 0.09 + t * 7) - 0.62), r); abyss(f, r, TONE[w], t + 1, 0.5, 4.0, stars=0.03)
    if fade > 0: q = q - 24 * fade + 24 * (noise(f.x * 0.11 + 5, f.y * 0.11 - t * 1.4) - 0.5) * min(1, 3 * fade)
    abyss(f, np.where(f.y < HY + 5, smoke(f, q + 0.9 + 1.4 * (noise(f.x * 0.22, f.y * 0.22 + t * 5) - 0.5), t, 6, 0.4 if w == "g" else -0.4, 3.0), -9), TONE[w], t, 0.2, 6.0, stars=0.012); k = on & (q > 1.0 if fade > 0 else True) & (f.y < HY + 6); f.a[k] = g.a[k]; return mid


def sweep(name: str) -> None:
    ks = WAY[name]; w = name[0]; t0, t1 = ks[0][0], ks[-1][0]; base = AT[int(name.split("_")[1])]; fr = []; r = np.random.default_rng(len(name) + ord(w)); still = next((k[0] for k, q in zip(ks, ks[1:]) if k[1] == q[1]), 9.0)
    path = lambda z: (lambda p: ROOT[w] + rot(p[0]) @ np.array([0.0, p[1]]) + rot(p[0] + p[2]) @ np.array([0.0, 34.0]))(key(ks, z)); bits = [(r.uniform(-110, 110), r.uniform(-190, -10), r.uniform(1.5, 4), r.uniform(-10, 10)) for _ in range(20)]
    for k in range(int(round((t1 - t0) * 60))):
        t = t0 + (k + 1) / 60; f = Frame(W, H); tr = [path(z) for z in np.linspace(t - 0.075, t, 9)] if "_o" not in name and -0.075 < t < 0.13 else []; arm(f, w, key(ks, t), base + min(t, still), tr if len(tr) and np.hypot(*(tr[-1] - tr[0])) > 8 else (), min(1.0, t / 0.5) if name.endswith("5_out") else 0.0)
        if name.endswith("_off") and t < 0.42:
            for i, (vx, vy, z, sp) in enumerate(bits):
                x, y = HX + 4 + vx * t, HY - 44 + vy * t + 330 * t * t; an = sp * t + i
                if y < HY: f.poly([(x + z * 1.6 * math.cos(an), y + z * 1.6 * math.sin(an)), (x - z * math.sin(an), y + z * math.cos(an)), (x - z * math.cos(an), y - z * math.sin(an))], SUN[2 + i % 3])
        fr.append(f)
    save(OUT, name, fr, (HX, HY))


def tear(w: str) -> None:
    """30 fps. Clock 0 = 1.0 s before the first blow."""
    r = np.random.default_rng(5 if w == "g" else 6); st = [(r.uniform(0, math.tau), r.random(), r.uniform(0.3, 0.8), int(r.choice([3, 4, 5]))) for _ in range(16)]; w_, h_ = 84, 64; end = AT[5] + 0.62 - (AT[1] - 1.0); fr = []
    for k in range(int(end * 30)):
        t = (k + 0.5) / 30; f = Frame(w_, h_); o = (1 - math.exp(-t * 11) * math.cos(t * 15)) * (1 - sm((t - end + 0.22) / 0.2)); kick = sum(math.exp(-max(0, t - z) * 9) * (t > z) for z in [AT[n] - AT[1] + 0.9 for n in ((1, 4, 5) if w == "g" else (2, 3, 5))]); hole(f, t, 42, 32, 25 * o * (1 + 0.14 * kick), 14 * o * (1 + 0.2 * kick), TONE[w], None, -1.0, st, 0.5 * kick); fr.append(f)
    save(OUT, "tear_" + w, fr, (42, 32), fps=30.0)


def cuff(w: str) -> None:
    r = np.random.default_rng(8); st = [(r.uniform(0, math.tau), r.random(), r.uniform(0.3, 0.8), int(r.choice([3, 4, 5]))) for _ in range(5)]; end = AT[5] + 0.44 - (AT[1] - 1.02); fr = []
    for k in range(int(end * 30)): t = (k + 0.5) / 30; f = Frame(44, 40); o = (1 - math.exp(-t * 16) * math.cos(t * 20)) * (1 - sm((t - end + 0.14) / 0.13)); hole(f, t, 22, 20, 10.5 * o, 9.5 * o, TONE[w], None, 1.0, st, 0.2); fr.append(f)
    save(OUT, "cuff_" + w, fr, (22, 20), fps=30.0)


def quake(n: int) -> None:
    """The palm meets the floor: it sinks, light stands up round the hand, slabs go up."""
    big = 1.0 if n == 1 else (1.45 if n == 4 else 1.2); r = np.random.default_rng(n); w, h, cx, cy = 190, 120, 95.0, 104.0; fr = []; slab = [(r.uniform(-34, 34) * big, r.uniform(110, 260) * big ** 0.5, r.uniform(3, 7) * big ** 0.4, r.uniform(2, 3.6), r.uniform(-9, 9), r.uniform(0, 3)) for _ in range(int(16 * big))]
    for k in range(46):
        t = (k + 1) / 60; f = Frame(w, h); g = min(1, t / 0.06); die = sm((t - 0.40) / 0.34); a, b = (SUN, None) if n < 5 else (MOON, SUN)
        s = (1 - np.hypot((f.x - cx) / (44 * big * g + 0.1), (f.y - cy) / (6.4 * big))) * 6 * (1 - die) + 3.4 * (noise(f.x * 0.16, f.y * 0.5) - 0.5) - 1.2 * die; abyss(f, s, a, t, max(0, 1 - t / 0.15), 3.0, right=b, cx=cx, light=(0, -1), flow=(0, 12))
        for i in range(11):
            x = cx + (i - 5) * 8.6 * big + 3 * math.sin(i * 5); z = (0.35 + 0.65 * abs(math.sin(i * 7.7 + n))) * 46 * big * math.sin(math.pi * min(1, t / 0.36) ** 0.55) * (0.5 + 0.5 * abs(i - 5) / 5); tn = a if (x < cx or not b) else b
            if z > 3 and t < 0.36: thread(f, [(x, cy + 1), (x + (x - cx) * 0.16, cy - z * 0.5), (x + (x - cx) * 0.36, cy - z)], 2.2 * (1 - t / 0.5), 0.3, (tn[3], tn[4], tn[5]))
        for x0, v, z, y1, sp, q0 in slab:
            y = cy - 2 - v * t + 430 * t * t; x = cx + x0 + x0 * 2.6 * t
            if y > cy + 3 and t > 0.05: continue
            an = q0 + sp * t; co, sn = math.cos(an), math.sin(an); ax, bx = z * co, y1 * (0.45 + 0.55 * abs(math.sin(an * 1.3 + q0))); P = lambda u_, v_: (x + ax * u_ - bx * v_ * sn, y + z * sn * 0.7 * u_ + bx * v_); quad = [P(-1, -0.8), P(0.85, -1), P(1, 0.7), P(-0.75, 1)]; f.poly(quad, STONE[0]); f.poly([(x + (p[0] - x) * 0.72, y - 0.7 + (p[1] - y) * 0.72) for p in quad], STONE[1] if (an % 3) < 1.6 else STONE[2]); f.line(*quad[0], *quad[1], 1.1, 0.8, STONE[3])
        fr.append(f)
    save(OUT, "quake_%d" % n, fr, (cx, cy))


CUTS = {"gash_h1": (SUN, None, [(-17, -36, -13, 24, 4.6, -2), (-6, -42, -4, 28, 5.6, -1), (6, -42, 5, 28, 5.6, 1), (17, -36, 14, 24, 4.6, 2)], [(-150, 290, 5.0, .42), (-30, 290, 5.0, .42), (-90, 330, 6.0, .46)]),
        "gash_h2": (MOON, None, [(-36, -20, 32, -26, 4.4, 5), (-38, -8, 34, -10, 5.8, 5), (-36, 6, 32, 6, 5.2, 5)], [(8, 370, 6.4, .48), (-12, 330, 5.4, .44), (24, 300, 4.8, .4)]),
        "gash_h3": (MOON, None, [(36, -26, -32, -16, 4.4, -5), (38, -10, -34, -2, 5.8, -5), (36, 6, -32, 12, 5.2, -5)], [(172, 370, 6.4, .48), (192, 330, 5.4, .44), (156, 300, 4.8, .4)]),
        "gash_h4": (SUN, None, [(-20, -40, -16, 28, 5.6, -2), (-7, -48, -5, 32, 7.2, -1), (7, -48, 6, 32, 7.2, 1), (20, -40, 17, 28, 5.6, 2)], [(-155, 340, 6.0, .46), (-25, 340, 6.0, .46), (-90, 390, 7.4, .5), (-120, 330, 5.0, .44), (-60, 330, 5.0, .44)]),
        "gash_h5": (MOON, SUN, [(-38, -22, 30, 18, 6.4, 4), (38, -22, -30, 18, 6.4, -4), (0, -48, 0, 32, 6.6, 0)], [(-165, 340, 6.4, .46), (-15, 340, 6.4, .46), (-110, 380, 6.6, .5), (-70, 380, 6.6, .5)])}


def main() -> None:
    A = {n: (lambda n=n: sweep(n)) for n in WAY}; A.update({"tear_" + w: (lambda w=w: tear(w)) for w in "gs"}); A.update({"cuff_" + w: (lambda w=w: cuff(w)) for w in "gs"}); A.update({"quake_%d" % n: (lambda n=n: quake(n)) for n in (1, 4, 5)})
    A.update({n: (lambda n=n, c=c: gash(n, c[2], c[3], tones=(c[0], c[1]))) for n, c in CUTS.items()})
    for n in ONLY or A: A[n]()


if __name__ == "__main__": main()
