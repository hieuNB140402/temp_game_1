"""The Two Hands, third version: python -I grasp.py <rig dir> <out dir> [names]. The great hands are hands.py's; what they take hold of is the place itself, as if it were cloth.
  th_gold_n, th_silver_n (_out, _off)   the hands, clean      th_tear_g / _s, th_cuff_g / _s   the holes they come through, flat black      th_tears_bend   the light round the two great ones
  th_sink_1 / _4 (+_bend)   the palm presses the picture in: a dent, the floor broken under it      th_rake_2 / _3   four nails go through it from edge to edge and drag it with them
  th_crush   the whole arena crumpled between the palms to one ball, and let go      th_press_n_bend   over the fighters: the hero with it"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hands as A  # noqa: E402
from bend import BLACK, GOLD, Pull, SILVER, hold, night, press, save_pull  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import noise  # noqa: E402

OUT, ONLY, sm = A.OUT, A.ONLY, A.sm
W, H, HX, HY = 404, 310, 128.0, 224.0; TN = {"g": GOLD, "s": SILVER}
A.TONE = TN
_pick = lambda a: a if len(a) == 4 else (GOLD if a is A.SUN else SILVER)
A.abyss = lambda f, s, a, t, heat=0, seed=0, *_, right=None, cx=0.0, light=(-0.5, -0.8), **k: night(f, s, _pick(a), heat=0.9, light=light, wrap=-0.3, right=_pick(right) if right else None, cx=cx, t=t)
A.smoke = lambda f, s, *a, **k: s
A.thread = lambda *a, **k: None
A.save = lambda out, name, fr, piv, fps=60.0: save(out, "th_" + name, fr, piv, fps=fps)


def hole(f, t, cx, cy, rx, ry, tone, *_):
    if rx < 1.5: return
    X, Y = (f.x - cx) / rx, (f.y - cy) / ry
    if ry > rx * 0.8: X, Y = Y / 1.25, X / 0.62      # the small ones on his wrists stand upright
    j = 0.30 * (noise(np.floor(X * 6) * 1.7 + cx, np.sign(Y) * 4 + 9) - 0.5) + 0.22 * (noise(X * 3 + 3, np.sign(Y) * 6 + 20 + t * 0.6) - 0.5)      # a rent: pointed at its ends, its lips torn
    night(f, (np.clip(1 - np.abs(X) ** 1.7, -1, 1) * (1 + j) - np.abs(Y)) * min(rx, ry), tone, heat=1.0, light=(0, 1.0), wrap=-1.0, t=t)


_arm = A.arm; A.arm = lambda f, w, p, t, trail=(), fade=0.0: _arm(f, w, p, t, (), fade)      # no smear behind the hand: the place shows its way
A.hole = hole


def tears_bend() -> None:
    end = A.AT[5] + 0.62 - 0.55; fr = []; w, h, cx, cy = 250, 150, 120.0, 128.0
    for k in range(int(end * 30)):
        t = (k + 0.5) / 30; p = Pull(w, h); o = sm(t / 0.16) * (1 - sm((t - end + 0.22) / 0.2)); kick = lambda ns: sum(math.exp(-max(0, t - z) * 7) * (t > z) for z in [A.AT[n] - A.AT[1] + 0.72 for n in ns])
        for w_, dx, ns in (("g", 30, (1, 4, 5)), ("s", -25, (2, 3, 5))): q = Pull(w, h); q.x, q.y = p.x, (p.y - cy + 98) * 1.7; q.well(cx + dx, 0, 22 * o, 52, 15 * o * (1 + 0.8 * kick(ns)), swirl=0.4 * (1 if w_ == "g" else -1), t=t, seed=3.0 + dx, thread=0.75, glow=0.9, sink=0.4, fine=9.0) if o > 0.1 else None; p.dx += q.dx; p.dy += q.dy / 1.7; p.gain *= q.gain
        fr.append(p)
    save_pull(OUT, "th_tears_bend", hold(fr, 0, 999), (cx, cy), fps=30.0)


def sink(n: int) -> None:
    """Clock: 0.10 s before the blow. The palm goes into the picture as into a bed: everything round it is drawn down into the dent and folds towards it; let go, it swings out."""
    big = 1.0 if n == 1 else 1.55; fr = []; cx, cy = HX + 4, HY - 6
    for k in range(int(0.80 * 60)):
        t = -0.10 + (k + 1) / 60; f, p = Frame(W, H), Pull(W, H); q = sm((t + 0.10) / 0.10) ** 2 * (1 - sm((t - 0.16) / 0.20)); X, Y = p.x - cx, p.y - cy; r = np.hypot(X, Y * 1.15) + 1e-6; an = np.arctan2(Y, X); a = noise(np.cos(an) * 5 + 9, np.sin(an) * 5 + n); R = 150 * big; u = np.clip(1 - r / R, 0, 1)
        if q > 0.02:
            amt = 62 * big ** 0.7 * q * u ** 1.4 * (0.55 + 0.9 * a); p.dx += X / r * amt; p.dy += Y / r * amt; crease = np.clip((np.abs(a - 0.5) - 0.02) * 9, 0, 1); p.gain *= 1 - 0.55 * q * u * (1 - crease) - 0.45 * q * np.clip(u * 1.4, 0, 1); p.gain += 2.0 * q * np.clip((a - 0.66) * 7, 0, 1) * np.clip(u * 2, 0, 1)
        if n == 4 and 0 <= t < 0.034: f.a[:] = (*BLACK, 255); m = (np.abs(f.y - HY - 1) < 1.8 + 6 * np.exp(-((f.x - HX) / 40) ** 2)); f.a[m] = (*GOLD[3], 255)      # two pictures without light but the floor it strikes
        if t > 0.16: v = t - 0.16; p.wave(cx, cy, 14 + 430 * v, 28, 26 * big * max(0, 1 - v / 0.42), gain=0.9 * max(0, 1 - v / 0.36))
        fr.append((p, f))
    save_pull(OUT, "th_sink_%d" % n, fr, (HX, HY))


def rake(n: int) -> None:
    """Clock: 0.09 s before the blow. Four nails through the picture from side to side: each lane is dragged along, and behind the nail there is a slit with nothing in it, which shuts from its beginning."""
    d = 1 if n == 2 else -1; fr = []; lanes = [(-64, 2.6, 0.012), (-47, 4.0, 0.0), (-30, 4.6, 0.004), (-14, 3.2, 0.016)]
    for k in range(int(0.72 * 60)):
        t = -0.09 + (k + 1) / 60; f, p = Frame(W, H), Pull(W, H); s = np.full_like(f.x, -9.0)
        for i, (y, wd, lag) in enumerate(lanes):
            head = HX - d * 170 + d * 2100 * max(0, t + 0.09 - lag) ** 1.0; tail = HX - d * 170 + d * 900 * max(0, t - 0.10 - lag * 3) ** 1.25 * 1.2; X = (f.x - HX) * d; c = HY + y - 0.10 * X * (1 if n == 2 else -1) * 0.6 + 0.0011 * X * X * (1 if i < 2 else 0.6) + 2.4 * (noise(f.x * 0.10, np.full_like(f.x, i * 7.0)) - 0.5); Y = f.y - c; hx, tx = (head - HX) * d, (tail - HX) * d
            L = max(1.0, hx - tx); a = (X - tx) / L; prof = np.where((a > 0) & (a < 1), np.clip(a / 0.30, 0, 1) ** 0.7 * np.clip((1 - a) * L / 26, 0, 1), 0) * wd * (1 - sm((t - 0.30) / 0.24)); s = np.maximum(s, np.where(prof > 0.4, prof - np.abs(Y), -9))
            on = np.clip(1 - np.abs(Y) / 11, 0, 1) ** 0.8 * np.where(X < hx, np.clip((X - tx + 40) / 60, 0, 1), np.clip(1 - (X - hx) / 24, 0, 1)); back = 1 - sm((t - 0.12) / 0.26); p.dx -= d * 74 * on * back; p.dy += np.sign(Y) * -prof * 0.9 * (np.abs(Y) < 14)
            p.gain += 1.1 * on * back * np.clip((noise(f.x * 0.03 - d * t * 6, f.y * 0.55 + i) - 0.60) * 6, 0, 1)
        night(f, s, SILVER, heat=1.0, light=(0, 1.0), wrap=0.0, t=t)
        if t > 0.14: v = t - 0.14; p.wave(HX, HY - 34, 12 + 420 * v, 24, 16 * max(0, 1 - v / 0.4), gain=0.6 * max(0, 1 - v / 0.34))
        fr.append((p, f))
    save_pull(OUT, "th_rake_%d" % n, fr, (HX, HY))


def crush() -> None:
    """Clock: 0.16 s before the blow. Both palms close on the whole place: it crumples like paper, in hard facets, to one ball round the hero; outside it there is nothing; it is held; it bursts open."""
    fr = []; cx, cy = HX, HY - 30; r_ = np.random.default_rng(4); seeds = np.stack([r_.uniform(-210, 280, 90), r_.uniform(-150, 90, 90)], 1); tilt = r_.uniform(-1, 1, (90, 2)); shade = r_.uniform(0.45, 1.9, 90)
    for k in range(int(0.86 * 60)):
        t = -0.16 + (k + 1) / 60; f, p = Frame(W, H), Pull(W, H); X, Y = f.x - cx, f.y - cy; r = np.hypot(X, Y) + 1e-6; q = sm((t + 0.16) / 0.17) ** 1.6 * (1 - sm((t - 0.17) / 0.13)); R = 300 * (1 - q) ** 1.25 + 66 * q; z = 1 + (3.3 - 1) * q ** 1.4      # how much smaller the picture has become
        sx, sy = X * z, Y * z; dist = np.full(X.shape, 1e9); best = np.zeros(X.shape, int); sec = np.full(X.shape, 1e9)
        for i, (a, b) in enumerate(seeds): dd = (sx * 0.8 - a) ** 2 + (sy * 0.8 - b) ** 2; new = dd < dist; sec = np.where(new, dist, np.minimum(sec, dd)); best = np.where(new, i, best); dist = np.where(new, dd, dist)
        edge = np.sqrt(sec) - np.sqrt(dist); tx, ty = tilt[best, 0], tilt[best, 1]; lim = 126
        if q > 0.02:
            gx, gy = np.clip(sx, -50 - 0, 165) , np.clip(sy, -110, 36); p.dx = np.clip(gx - X + 26 * q * tx, -lim, lim); p.dy = np.clip(gy - Y + 18 * q * ty, -lim, lim); p.gain = 1 + (shade[best] - 1 + 0.55) * min(1, q * 1.5); p.gain = np.where(edge < 5 * z ** 0.5, p.gain * (1 - 0.6 * q), p.gain)
        jag = 7 * q * (noise(np.floor(np.arctan2(Y, X) * 3.2) * 1.7, np.full_like(X, 2.0)) - 0.5); s = r - R - jag; night(f, s, GOLD if False else SILVER, heat=0.5 + 0.5 * q, light=(0, 0), wrap=-1.0, right=GOLD, cx=cx, t=t) if (s > 0).any() else None
        if 0 <= t < 0.034: m = s <= 0; f.a[m] = (*SILVER[3], 255)
        if t > 0.24: v = t - 0.24; p.wave(cx, cy, 20 + 620 * v, 40, 40 * max(0, 1 - v / 0.42), gain=1.3 * max(0, 1 - v / 0.34))
        fr.append((p, f))
    save_pull(OUT, "th_crush", fr, (HX, HY))


JOBS = {n: (lambda n=n: A.sweep(n)) for n in A.WAY}; JOBS.update({"tear": lambda: (A.tear("g"), A.tear("s")), "cuff": lambda: (A.cuff("g"), A.cuff("s")), "quake": lambda: [A.quake(n) for n in (1, 4, 5)], "tears_bend": tears_bend, "sink_1": lambda: sink(1), "sink_4": lambda: sink(4), "rake_2": lambda: rake(2), "rake_3": lambda: rake(3), "crush": crush,
    "press": lambda: [press(OUT, "th_press_1_bend", 1.28, 0.62), press(OUT, "th_press_2_bend", 1.0, 1.0, shear=17.0), press(OUT, "th_press_3_bend", 1.0, 1.0, shear=-17.0), press(OUT, "th_press_4_bend", 1.45, 0.42), press(OUT, "th_press_5_bend", 0.45, 0.80, 26.0)]})
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
