"""Soul-Devouring Eye, redone in black smoke and the dead (2026-12-27), 60 fps, px 4.96: python -I souleye.py <rig dir> <out dir> [names]
  se_well              the dark runs together under the hero and an eye opens in it, looks up at him, closes (1.95 s; pivot = his feet)
  se_draw              the smoke of the dead sucked into his eye (or the gem) from all sides (0.62 s; pivot = the eye)
  se_beam              the gaze: a torrent of soot with the dead swept along in it, one hot thread as it strikes (0.62 s; pivot = the eye at its right end; it strikes LEN cells to the left)
  se_rend_back/_front  it lands: what is torn out behind him (0.85 s; pivot = the hero's feet)
  se_hold_back/_front  arms out of the dark holding the bound hero (1.12 s; same pivot)
  se_burst_back/_front the chain bursts: links, jets of soot and faces flung out (1.1 s; same pivot)
  se_soul              the stolen soul, flying right (0.6 s; pivot = its face)
The code side is VeyrathSoulEyeFx (se_beam, se_burst, se_soul); the rest are the hits' fx."""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402
from shroud import COAL, DUSK, EDGE, FPS, RIM, SOOT, VOID, Air, arm, face, paint  # noqa: E402
from talon import slab  # noqa: E402

OUT, ONLY = Path(sys.argv[2]), sys.argv[3:]
LEN = 96
IRIS = ((44, 16, 48), (104, 30, 84), (176, 58, 126), (240, 176, 212))
IRON = ((30, 26, 36), (72, 66, 82), (126, 118, 134))


def well():
    W, H, cx, gy = 150, 62, 75, 34; A = Air(W, H, 3, gy + 11, up=-22.0, curl=15.0, thin=1.5, drag=2.4, stir=30.0); r = np.random.default_rng(3); fr = []; L = 1.95; edge = r.uniform(0.86, 1.12, 48); wob = nd.gaussian_filter1d(edge, 1.2, mode="wrap")
    for k in range(int(L * 60)):
        t = k / FPS; f = Frame(W, H); op = (1 - (1 - min(1, t / 0.42)) ** 2.4) * (1 - max(0.0, (t - 1.62) / 0.33) ** 1.4); u, v = (f.x - cx) / 47, (f.y - gy - 2) / 10.5; a = np.arctan2(v, u); rad = np.hypot(u, v); lim = np.interp((a + math.pi) / (2 * math.pi) * 48 + t * 1.5, np.arange(98), np.tile(wob, 3)[:98]) * op + 0.03 * np.sin(a * 9 + t * 6)
        on = rad < lim; f.put(on, SOOT); f.put(on & (rad < lim - 0.10), VOID); ring = on & ~nd.binary_erosion(on); f.put(ring & (v < 0.2), RIM); swirl = np.sin(a * 3 + rad * 9 - t * 5) + 0.5 * np.sin(a * 5 - rad * 14 + t * 7); f.put(on & (swirl > 1.12) & (rad > 0.52) & (rad < lim - 0.12), COAL); f.put(on & (swirl > 1.36) & (rad > 0.52) & (rad < lim - 0.12), DUSK)
        lid = max(0.0, min(1.0, (t - 0.34) / 0.16)) * (1 - max(0.0, min(1.0, (t - 1.50) / 0.12)));
        if 1.12 < t < 1.22: lid *= 0.35 + 0.65 * abs(t - 1.17) / 0.05                                # it blinks once
        wide = 1.0 + 0.16 * math.exp(-((t - 0.90) / 0.10) ** 2)
        if lid > 0.03:
            X, Y = f.x - cx, f.y - gy - 3; hw = 30.0; k_ = np.clip(1 - np.abs(X / hw) ** 1.7, 0, 1); top, bot = -6.0 * k_ * lid * wide, 6.6 * k_ * lid * wide; eye = (np.abs(X) < hw) & (Y > top) & (Y < bot); lidm = (np.abs(X) < hw + 3) & (Y > top - 2.2) & (Y < bot + 2.0) & ~eye
            f.put(lidm & on, SOOT); f.put(lidm & on & (Y < top) & (Y > top - 1.2), DUSK); f.put(lidm & on & (Y > bot + 0.9), COAL)
            f.put(eye, (26, 12, 28)); f.put(eye & (np.sin(X * 1.3 + 0.8 * np.sin(Y * 1.4)) > 0.86) & (np.abs(X) > 11), IRIS[1]); q = np.hypot(X / 12.5, Y / 7.6); an = np.arctan2(Y, X)                      # veins, then the iris with its fibres
            f.put(eye & (q < 1.12), VOID); f.put(eye & (q < 1), IRIS[1]); f.put(eye & (q < 1) & (np.sin(an * 14) > 0.1), IRIS[2]); f.put(eye & (q < 0.62), IRIS[2]); f.put(eye & (q < 0.62) & (np.sin(an * 11 + 1) > 0.3), IRIS[3]); f.put(eye & (np.abs(X) < 2.9 - 0.05 * Y * Y + (1.2 if wide < 1.05 else 0)) , VOID); f.put(eye & (np.abs(X + 5) < 1.1) & (np.abs(Y + 3) < 1.0), (255, 232, 244)); f.put(eye & (Y < top + 1.6), (18, 8, 22))
        if 0.02 < t < 1.6:
            for i in range(7):
                an = i * 0.9 + 0.7 * t; A.blow(cx + 45 * op * math.cos(an), gy + 2 + 9 * op * math.sin(an), 2.0, 0.75, -20 * math.sin(an), -26, 1.2)
        A.step(); paint(f, A, bite=0.15 + max(0.0, (t - 1.5) / 0.45)); fr.append(f)
    save(OUT, "se_well", fr, FPS, (cx, gy))


def draw():
    W, H, cx, cy = 130, 120, 66, 62; r = np.random.default_rng(7); A = Air(W, H, 7, None, up=0.0, curl=10.0, thin=2.6, drag=1.0, stir=20.0); fr = []; st = [(r.uniform(0, 6.28), r.uniform(38, 56), r.uniform(0, 0.30), r.uniform(2.2, 4.0), r.uniform(0.7, 1.5)) for _ in range(22)]; souls = [(0.5, 0.02, 9.0), (2.6, 0.12, 8.0), (4.4, 0.20, 9.0)]
    for k in range(37):
        t = k / FPS; f = Frame(W, H)
        for a, d, t0, w, tw in st:
            u = (t - t0) / 0.26
            if 0 < u < 1: q = a + tw * u; R = d * (1 - u ** 1.6); A.blow(cx + R * math.cos(q), cy + 0.85 * R * math.sin(q), w * (1 - 0.55 * u), 1.1, -d * 6 * u * math.cos(q), -d * 5 * u * math.sin(q), 0.9)
        A.step(); on = paint(f, A, bite=max(0.0, (t - 0.42) / 0.2) * 1.3); wide = nd.binary_dilation(on, iterations=4)
        for a, t0, z in souls:
            u = (t - t0) / 0.32
            if 0 < u < 0.92: q = a + 1.0 * u; R = 48 * (1 - u ** 1.7); face(f, cx + R * math.cos(q), cy + 0.85 * R * math.sin(q), z * (1 - 0.6 * u), q + math.pi, 0.6, 0 if u < 0.6 else 1, 1.4, wide)
        fr.append(f)
    save(OUT, "se_draw", fr, FPS, (cx, cy))


def beam():
    W, H, px, cy = 168, 84, 150, 42; r = np.random.default_rng(11); A = Air(W, H, 11, None, up=-10.0, curl=16.0, thin=2.0, drag=2.0, stir=36.0); fr = []; souls = [(0.0, 0.80, -5, 11.0), (0.03, 0.42, 5, 12.5), (0.07, 0.14, -3, 10.0)]
    for k in range(37):
        t = k / FPS; f = Frame(W, H); reach = min(1.0, (k + 1.4) / 3); live = t < 0.22; way = LEN + 26 * min(1, max(0, t - 0.04) / 0.14)
        if live:
            for i in range(30):
                u = i / 29 * reach; x = px - way * u; w = 2.2 + 6.4 * u ** 0.7; A.blow(x, cy + (1.5 + 5 * u) * math.sin(u * 11 - t * 38 + 1.3 * math.sin(i)), w * r.uniform(0.6, 1.1), 1.25, -420, 70 * math.sin(i * 2.4 + t * 50), 0.95)
        A.step(); A.d *= np.clip((A.x - 1) / 16, 0, 1) ** 0.3; on = paint(f, A, bite=max(0.0, (t - 0.16) / 0.42) * 1.25); wide = nd.binary_dilation(on, iterations=3)
        for t0, u0, dy, z in souls:
            q = t - t0; x = px - LEN * (0.14 + u0 * 0.5) * reach - 300 * max(0, q) * (1 - 0.7 * q)
            if q >= 0 and x > 10 and q < 0.42:
                d = 0 if q < 0.2 else 1 if q < 0.32 else 2; y = cy + dy + 2.5 * math.sin(q * 24 + z)
                arm(f, x + 8, y - 4, math.pi - 0.16, z * 2.4, 0.2, 2.3, 0.2, d, wide, 1, seed=int(z)); face(f, x, y, z, math.pi, 0.6, d, 1.45, wide, -1)
        if k < 9:
            c = (EDGE[2], EDGE[2], EDGE[1], EDGE[1], EDGE[1], EDGE[0], EDGE[0], EDGE[0], RIM)[k]; w = (2.0, 2.0, 1.8, 1.5, 1.3, 1.2, 1.0, 1.0, 0.8)[k]; P = [(px - LEN * reach * i / 14, cy + (0 if i in (0, 14) else r.uniform(-1, 1) * (1 + 0.24 * i))) for i in range(15)]
            for a, b in zip(P, P[1:]): f.line(*a, *b, w, w, c)
        fr.append(f)
    save(OUT, "se_beam", fr, FPS, (px, cy))


def rend():
    W, H, cx, gy = 150, 130, 92, 114; r = np.random.default_rng(17); A, C = (Air(W, H, s, None, up=-26.0, curl=16.0, thin=1.2, drag=1.6, stir=38.0) for s in (17, 19)); bk, ft = [], []
    for k in range(51):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); e = 1 - (1 - min(1, t / 0.5)) ** 2.2; x, y = cx - 6 - 40 * e, gy - 46 - 16 * e
        if t < 0.3:
            for h, g in ((18, 0.6), (29, 0.95), (40, 1.2), (52, 1.1), (64, 0.7)): A.blow(cx - 2 - 210 * g * t, gy - h - 5 * math.sin(t * 40 + h), 6.4 - 10 * t, 1.4, -430 * g, (40 - h) * 3.0 + 60 * math.sin(t * 55 + h), 1.0)
            C.blow(cx - 2, gy - 40 + 14 * math.sin(t * 60), 3.2, 1.2, -300, 60 * math.sin(t * 40), 1.0)
        A.step(); C.step()
        for q in (A, C): q.d *= np.clip((q.x - 1) / 18, 0, 1) ** 0.35
        on = paint(b, A, bite=max(0.0, (t - 0.26) / 0.55) * 1.2); wide = nd.binary_dilation(on, iterations=5); d = 0 if t < 0.32 else 1 if t < 0.5 else 2
        if 0.02 < t < 0.68:
            z = min(1.0, 0.6 + 3.5 * t)
            for s in (-1, 1): arm(b, x + 12, y + 6 * s, 0.10 * s + 0.12, 30 * z, 0.28, 2.4, 0.25 + 0.3 * e, d, wide, s, seed=5 + s)                                # it clings to him
            face(b, x, y, 13.0 * z, math.pi + 0.35, 0.6, d, 1.4, None if t < 0.4 else wide, -1)
        paint(f, C, bite=max(0.0, (t - 0.1) / 0.45) * 1.3)
        for g in (b, f): g.put(g.y > gy + 4, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "se_rend_back", bk, FPS, (cx, gy)); save(OUT, "se_rend_front", ft, FPS, (cx, gy))


def hold():
    W, H, cx, gy = 130, 96, 65, 82; A = Air(W, H, 23, gy + 6, up=-34.0, curl=16.0, thin=1.8, drag=2.2, stir=34.0); bk, ft = [], []; back = [(-29, 0.02, 42, -1.22, 1), (-14, 0.09, 47, -1.38, -1), (25, 0.05, 43, -1.95, -1)]; front = [(-20, 0.07, 25, -1.05, 1), (19, 0.12, 24, -2.12, -1)]
    for k in range(67):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); sink = max(0.0, (t - 0.86) / 0.26)
        if t < 0.8:
            for i, x in enumerate((-30, -15, 0, 16, 27)): A.blow(cx + x + 3 * math.sin(t * 17 + i), gy, 3.2 if t < 0.12 else 2.2, 1.0, 0, -210 if t < 0.12 else -90, 1.1)
        A.step(); paint(b, A, bite=0.1 + max(0.0, (t - 0.5) / 0.6) * 1.2)
        for (g, L, gg) in ((b, back, 0), (f, front, 5)):
            for x, t0, z, a, s in L:
                e = min(1.0, max(0.0, t - t0) / 0.11) * (1 - sink)
                if e > 0.33: arm(g, cx + x, gy + gg + 1, a + 0.07 * math.sin(t * 13 + x), z * e, 0.34, 2.9, 0.15 + 0.75 * min(1.0, max(0.0, t - t0 - 0.10) / 0.10), 0, None, s, seed=int(x) + 60)
        for g in (b, f): g.put(g.y > gy + 9, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "se_hold_back", bk, FPS, (cx, gy)); save(OUT, "se_hold_front", ft, FPS, (cx, gy))


def link(f, x, y, a, z, open_):
    c, s = math.cos(a), math.sin(a); u, v = (f.x - x) * c + (f.y - y) * s, -(f.x - x) * s + (f.y - y) * c; q = np.hypot(u / z, v / (z * (0.62 if open_ else 0.25))); m = (q < 1) & ((q > 0.45) | (not open_)); f.put(nd.binary_dilation(m), VOID); f.put(m, IRON[0]); f.put(m & (v < 0), IRON[1]); f.put(m & (v < 0) & (u < 0), IRON[2])


def burst():
    W, H, cx, gy = 214, 156, 107, 136; r = np.random.default_rng(29); A, C = Air(W, H, 29, gy + 1, up=-40.0, curl=17.0, thin=1.05, drag=1.4, stir=38.0), Air(W, H, 31, gy + 8, up=-20.0, curl=16.0, thin=2.0, drag=1.8, stir=36.0); bk, ft = [], []; L = 1.1
    jets = [(a, r.uniform(0.75, 1.15), r.uniform(0, 0.03)) for a in (-2.95, -2.55, -2.15, -1.8, -1.45, -1.1, -0.75, -0.35, -0.1)]; links = [(r.uniform(-3.1, 0.0), r.uniform(120, 330), r.uniform(3.4, 5.4), r.uniform(0, 6), r.uniform(-15, 15)) for _ in range(22)]; heads = [(-2.5, 0.0, 12.5), (-1.62, 0.03, 13.5), (-0.62, 0.015, 12.0)]
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H)
        if t < 0.17:
            for a, g, t0 in jets:
                q = t - t0
                if q >= 0: R = 12 + 420 * g * q * (1 - 1.6 * q); A.blow(cx + R * math.cos(a), gy - 40 + R * math.sin(a) * 0.9, 8.2 - 24 * q, 1.45, 560 * g * math.cos(a), 520 * g * math.sin(a), 1.0)
            for s in (-1, 1): C.blow(cx + s * (10 + 330 * t), gy + 4, 4.2, 1.2, s * 430, -30, 1.1)
        A.step(); C.step(); bite = max(0.0, (t - 0.3) / 0.75) * 1.2; on = paint(b, A, bite=bite); wide = nd.binary_dilation(on, iterations=4)
        for a, t0, z in heads:
            u = (t - t0) / 0.62
            if 0 < u < 0.88:
                R = 10 + 62 * (1 - (1 - u) ** 2.4); x, y = cx + R * math.cos(a), gy - 42 + R * math.sin(a) * 0.9; d = 0 if u < 0.45 else 1 if u < 0.7 else 2
                for s in (-1, 1): arm(b, x - 6 * math.cos(a), y - 6 * math.sin(a) + 3 * s, a + 0.75 * s, z * 2.2, 0.3, 2.4, 0.15, d, wide, s, seed=int(z) + s)
                face(b, x, y, z * min(1, 0.6 + 3 * u), a, 0.6, d, 1.4, None if u < 0.5 else wide, 1 if a > -1.6 else -1)
        paint(f, C, bite=max(0.0, (t - 0.08) / 0.6) * 1.25)
        for i, (a, v, z, a0, w) in enumerate(links):
            x, y = cx + v * t * math.cos(a), gy - 40 + v * t * math.sin(a) + 330 * t * t
            if y < gy + 6 + i % 4: link(f if i % 3 == 0 else b, x, y, a0 + w * t, z, math.sin(a0 + w * t * 0.7) > 0)
        for g in (b, f): g.put(g.y > gy + 14, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "se_burst_back", bk, FPS, (cx, gy)); save(OUT, "se_burst_front", ft, FPS, (cx, gy))


def soul():
    W, H, cx, cy = 104, 60, 74, 30; A = Air(W, H, 37, None, up=-6.0, curl=15.0, thin=3.0, drag=1.5, stir=34.0); fr = []
    for k in range(10 + 36):
        t = k / FPS
        for j in range(3): A.blow(cx - 4 - 5 * j, cy + 3.5 * math.sin(t * 26 + j), 5.2 - 1.2 * j, 1.15, -300, 60 * math.cos(t * 26 + j), 0.9)
        A.step(); A.d *= np.clip((A.x - 1) / 30, 0, 1) ** 0.5
        if k < 10: continue
        f = Frame(W, H); on = paint(f, A, bite=0.12)
        for s in (-1, 1): arm(f, cx - 6, cy + 4 * s, math.pi - 0.30 * s + 0.12 * math.sin(t * 20), 27, 0.25, 2.3, 0.2, 0, None, -s, seed=3 + s)
        face(f, cx, cy, 11.5, 0.05, 0.55 + 0.2 * math.sin(t * 30), 0, 1.4, None, 1); fr.append(f)
    save(OUT, "se_soul", fr, FPS, (cx, cy), True)


JOBS = {"se_well": well, "se_draw": draw, "se_beam": beam, "se_rend": rend, "se_hold": hold, "se_burst": burst, "se_soul": soul}
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
