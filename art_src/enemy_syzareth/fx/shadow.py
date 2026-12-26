"""Hunting Shadow, third version: python -I shadow.py <rig dir> <out dir> [names]. Pivot = the hero's feet (hero_home) unless said otherwise. *_bend sheets pull the arena (bend.py).
  hs_walk / hs_walk_bend      his shadow leaves him, crawls over the stones on its hands, stands up before the hero, flat black, and strikes (1.45 s to the blow)
  hs_fold / hs_fold_bend      struck: it goes through him and falls in on itself, to a thread, to nothing        hs_cut / hs_cut_bend   parried: cut in two, each half falls in
  hs_well / hs_well_bend      the way through the floor he comes out of (pivot: the stones under him)
  hs_rip / hs_rip_bend        both claws tear the picture open and it falls shut (pivot: the stones under him, 0.10 s before the blow)
  hs_floor_back / _front      the crack under the hero: the stones jump and are drawn into it
  hs_hit1 / hs_hit2 (+_bend)  the wound (pivot: his chest): the claws leave slits with nothing behind them"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bend import COAL, Pull, blind, night, save_pull, world_cut  # noqa: E402
from figure import UP, Figure, field, peel  # noqa: E402
from kit import Frame, save  # noqa: E402
import syzareth_pose as vp  # noqa: E402
from umbra import capsule, noise  # noqa: E402
from syzareth_solve import norm  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
STRIKE = 1.45
W, H, HX, HY = 256, 164, 92.0, 140.0
FAR, NEAR = 113.0, 50.0       # cells from the hero: where it starts (under its master), where it stands up
fig = Figure(RIG)
sm = lambda u: u * u * (3 - 2 * u) if 0 < u < 1 else float(u >= 1)
mix = lambda a, b, u: {k: (tuple(x + (y - x) * u for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u) for k in a}
REACH = norm({"pel": (0, 0, 0), "tor": 8, "head": 6, "jaw": -14, "al": (138, 34, 10), "ar": (62, -70, -10), "wing": -120, "wm": -40, "wt": -60, "tail": (10, 10, 10, 0)})
PULL_ = norm({"pel": (0, 0, 0), "tor": -8, "head": 14, "jaw": -14, "al": (62, -70, -10), "ar": (138, 34, 10), "wing": -116, "wm": -40, "wt": -60, "tail": (-10, -14, -14, 0)})
LOOM = norm({"pel": (4, 20, 0), "bel": -4, "tor": -4, "head": -10, "jaw": -30, "al": (44, 34, 28), "ar": (40, 34, 28), "wing": -20, "wm": -6, "wt": -10, "tail": (0, -6, -12, 8), "lf": (-20, 0, 0), "rf": (30, 0, 0)})
HANG = norm(dict(LOOM, pel=(14, 12, 3), tor=9, head=-16, al=(158, 34, 34), ar=(66, 40, 32), wing=-6, wt=0))
FALL = norm({"pel": (-50, 62, -8), "bel": -14, "tor": -30, "head": -4, "jaw": -34, "al": (60, 2, -10), "ar": (64, 6, 0), "shr": -40, "wing": -10, "wm": 4, "wt": -10, "tail": (12, 18, 22, -16), "lf": (-60, 0, 0), "rf": (60, 6, 24)})


def ellipse(f, cx, cy, rx, ry): return (1 - np.hypot((f.x - cx) / max(.1, rx), (f.y - cy) / max(.1, ry))) * max(.1, ry)


NOT = {"flame_arm_l", "flame_arm_r", "core", "ground", "corona", "flame_tail"}


def body(pose, m, ox, oy, w=W, h=H):
    """His shape, the head the disc of an eclipse (its middle comes back too)."""
    x, y = fig.at(pose, "head", (0, -24), m, ox, oy); f = Frame(w, h); k = np.array([[f.x - x, f.y - y]]); inv = np.linalg.pinv(m / 0.1934); X, Y = inv[0, 0] * (f.x - x) + inv[0, 1] * (f.y - y), inv[1, 0] * (f.x - x) + inv[1, 1] * (f.y - y)
    return field(fig.mask(pose, w, h, m, ox, oy, NOT) | (np.hypot(X, Y) < HEAD + 0.8)), (x, y), np.hypot(X, Y)


HEAD = 10.0


def halo(f, cx, cy, r, w, hot, sy=1.0):
    """The one light it has: the ring of the eclipse in its chest."""
    d = np.hypot(f.x - cx, (f.y - cy) / sy); f.put(np.abs(d - r) < w, COAL[2] if hot < 0.75 else COAL[3])


def walk() -> None:
    fr, pl = [], []
    for k in range(int((STRIKE + 0.10) * 60)):
        t = (k + 1) / 60; f = Frame(W, H)
        beats = [(0.04, 0.26), (0.32, 0.54), (0.60, 0.80)]; go = sum(sm((t - a) / (b - a)) for a, b in beats) / 3; x = HX + FAR + (NEAR - FAR) * go
        phase = sum(sm((t - a + 0.10) / 0.16) for a, _ in beats); w = phase % 2; w = w if w <= 1 else 2 - w
        up = sm((t - 0.80) / 0.34); up = up + 0.10 * math.sin(math.pi * min(1, max(0, (t - 0.98) / 0.3)))
        spec = mix(PULL_, REACH, w); spec = mix(spec, LOOM, sm((t - 0.78) / 0.32)); spec = mix(spec, HANG, sm((t - 1.14) / 0.2)); hit = min(1, max(0, (t - (STRIKE - 0.085)) / 0.085)); spec = mix(spec, FALL, hit ** 1.7)
        x -= 13 * hit ** 1.5 + 7 * (1 - math.exp(-max(0, t - STRIKE) * 9)); pose = fig.pose(spec); born = min(1, t / 0.14); m = peel(min(up, 1.1), 0.97); s, eye, ring = body(pose, m, x, HY - 2 * (1 - min(1, up))); s = s - 5 * (1 - born)
        pud = ellipse(f, x - (0 if up > 0.05 else -14), HY + 1, 22 + 12 * up, 3.4 + 1.6 * up); s = np.maximum(s, np.where(up > 0.02, pud, -9))
        st = min(1, max(0, up)); breath = sm((t - 1.0) / 0.35) * (1 - hit); night(f, s, heat=0.35 + 0.5 * st, wrap=0.25 - 0.15 * st, t=t)
        if up > 0.5:
            q = sm((up - 0.5) * 2.4); f.put((np.abs(ring - HEAD) < 0.75 + 0.55 * breath) & (np.arctan2(f.y - eye[1], f.x - eye[0]) < -math.pi + 2 * math.pi * q), COAL[2] if breath < 0.4 else COAL[3])      # the ring closes round its head
        # lying, it only creases the floor; standing, the whole place leans into it; the breath before the blow draws it tight
        p = Pull(W, H); p.into(s, 15 + 40 * st + 34 * breath, (4 + 17 * st + 26 * breath) * born, t, 1.0, thread=0.35 + 0.45 * st, glow=0.5 + 2.2 * breath, sink=0.30 + 0.55 * st)
        if hit > 0: p.drag(np.clip(1 - np.hypot(f.x - x - 26, (f.y - HY + 62) / 1.3) / 60, 0, 1) * hit, -38, -6)      # it rushes: the place is torn along behind it
        fr.append(f); pl.append(p)
    save(OUT, "hs_walk", fr, (HX, HY)); save_pull(OUT, "hs_walk_bend", pl, (HX, HY))


def after(name: str, cut: bool) -> None:
    """It has struck: it runs on through him, is drawn in from both sides to a thread of light and is gone; the place springs back. Parried: a white cut opens it, each half falls in where it is."""
    fr, pl = [], []; pose = fig.pose(FALL); x0 = HX + NEAR - 20; m = peel(1.0, 0.97); s0, eye, ring0 = body(pose, m, x0, HY); N = 34
    for k in range(N):
        t = (k + 1) / 60; f = Frame(W, H); p = Pull(W, H); shut = sm((t - 0.05) / 0.17); parts = ((1, 34, -8), (-1, -10, -14)) if cut else ((0, -46, 4),); total = np.full_like(f.x, -40.0)
        for sg, ex, ey in parts:
            e = 1 - (1 - min(1, t / 0.24)) ** 2.4; dx, dy = ex * e, ey * e; cx, cy = x0 + dx + 8 * sg, HY - 60 + dy; sq = max(0.03, 1 - shut) ; tall = 1 - 0.55 * shut
            sx = (f.x - cx) / sq + cx - dx; sy = (f.y - cy) / tall + cy - dy; ix, iy = np.floor(sx).astype(int), np.floor(sy).astype(int); ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H); z = np.where(ok, s0[np.clip(iy, 0, H - 1), np.clip(ix, 0, W - 1)] * max(sq, 0.3), -40)
            if cut: z = np.minimum(z, (((sx - x0 + 4) * 0.55 + (sy - (HY - 62)) * 0.84) * sg - 0.6) * max(sq, 0.3))
            total = np.maximum(total, z)
            if 0.18 < t < 0.27:      # the last of it: one thread
                L = 34 * (1 - (t - 0.18) / 0.10); f.put(capsule(f, cx, cy - L, cx, cy + L, 0.8, 0.8) > 0, COAL[3]); f.put(capsule(f, cx, cy - L * 1.4, cx, cy + L * 1.4, 0.4, 0.4) > 0, COAL[2])
            if t > 0.22: p.wave(cx, cy, 6 + (t - 0.22) * 300, 22, 20 * (1 - (t - 0.22) / 0.35), gain=0.8 * (1 - (t - 0.22) / 0.35))
        if t < 0.22: night(f, total, heat=0.8 + 0.2 * (t < 0.05), wrap=0.0, t=t); p.into(total, 64, 40 * (1 - 0.3 * shut), t + STRIKE, 1.0, thread=0.8, glow=1.8, sink=0.6)
        if cut and t < 0.085:      # the cut itself
            a = ((-0.84, 0.55), (x0 - 4, HY - 62)); g = 60; f.put(capsule(f, a[1][0] - a[0][0] * g, a[1][1] - a[0][1] * g, a[1][0] + a[0][0] * g, a[1][1] + a[0][1] * g, 0.3, 1.7 - 16 * t) > 0, COAL[3])
        fr.append(f); pl.append(p)
    save(OUT, name, fr, (HX, HY)); save_pull(OUT, name + "_bend", pl, (HX, HY))


def well() -> None:
    """The puddle it left is a hole. The light of the floor runs round and down into it, faster and faster; he bursts out of it and the floor is thrown up in one wave. RISE s in, he comes."""
    RISE = 0.36; w, h, cx, cy = 210, 130, 105.0, 104.0; fr, lip, pl = [], [], []
    for k in range(78):
        t = (k + 1) / 60; f, g, p = Frame(w, h), Frame(w, h), Pull(w, h); grow = 0.5 + 0.5 * sm(t / RISE) + 0.25 * math.exp(-max(0, t - RISE) * 6) * (t > RISE); shut = sm((t - 0.86) / 0.30); rx, ry = 40 * grow * (1 - shut), 9.0 * grow * (1 - shut); b = t - RISE
        s = ellipse(f, cx, cy, rx, ry) if rx > 1.5 else np.full_like(f.x, -9.0); pre = sm(t / RISE) * (b < 0); night(f, s, heat=0.55 + 0.45 * pre, light=(0.0, 1.0), wrap=0.35, t=t); night(g, s, heat=0.9, light=(0.0, -1.0), wrap=0.45, t=t); g.a[(f.y < cy) | (np.abs(s) > 1.1) & (s > 0)] = 0
        q = Pull(w, h); q.x, q.y = p.x, (p.y - cy) * 4.2 + cy; q.well(cx, cy, max(1, rx), 46 + 20 * pre, 14 * (0.4 + 0.9 * pre) * (1 - shut), swirl=0.9 * (0.3 + pre), t=t, seed=3.0, thread=0.8, glow=1.8 * pre + 0.3, sink=0.5, fine=7.0)
        fl = np.clip((p.y - cy + 24) / 14, 0, 1); p.dx, p.dy, p.gain = q.dx * fl, q.dy / 4.2 * fl, 1 + (q.gain - 1) * fl
        if -0.02 < b < 0.4:      # he is out: the place is thrown up after him, then a ring runs out over it
            p.drag(np.clip(1 - np.abs(f.x - cx) / 44, 0, 1) ** 1.2 * np.clip((cy - f.y) / 20, 0, 1) * math.sin(math.pi * min(1, (b + 0.02) / 0.34)), 0, 30); p.wave(cx, cy - 44, 14 + b * 330, 18, 12 * (1 - b / 0.4), gain=0.5 * (1 - b / 0.4))
        fr.append(f); lip.append(g); pl.append(p)
    save(OUT, "hs_well", fr, (cx, cy)); save(OUT, "hs_well_lip", lip, (cx, cy)); save_pull(OUT, "hs_well_bend", pl, (cx, cy))


def rip() -> None:
    """The way of the claws, off the rig: three slits cut out of the picture side by side. They stand open for a beat, the picture hanging apart, then fall shut from their ends."""
    from scipy.ndimage import gaussian_filter1d as g1
    from scipy.spatial import cKDTree
    c = fig.d["anims"]["atk_hunt_2"]; h = c["hit"]; w, hh, px, py = 230, 180, 138.0, 154.0; A = np.linspace(-0.13, 0.011, 90); ways = []
    M = np.array([fig.at(vp.sample(c, h + a), "hand_l", (-3, 30), UP, px, py) for a in A]); M = np.stack([g1(M[:, i], 5, mode="nearest") for i in (0, 1)], 1); T = np.gradient(M, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-6; N = np.stack([-T[:, 1], T[:, 0]], 1)
    for off, wd, a0, a1 in ((-10.0, 2.0, 0.24, 0.93), (0.0, 3.6, 0.0, 1.0), (12.0, 2.5, 0.12, 0.97)): ways.append((M + N * off * np.linspace(0.65, 1.0, 90)[:, None], wd, a0, a1))
    fr, pl = [], []; yy, xx = np.mgrid[0:hh, 0:w] + 0.5; C = np.stack([xx, yy], -1)
    for k in range(38):
        t = -0.10 + (k + 1) / 60; f, p = Frame(w, hh), Pull(w, hh); s = np.full_like(f.x, -40.0); shut = sm((t - 0.05) / 0.15); n = np.interp(t, A, np.arange(90.0))
        for P, wd, a0, a1 in ways:
            L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); u = L / L[-1]; prof = np.clip(np.minimum((u - a0) / 0.5, (a1 - u) / 0.10), 0, 1) ** 0.75 * wd; prof = prof - (wd + 0.5) * shut * np.clip(0.5 + 1.4 * np.abs(u - 0.6), 0, 1.3) if shut > 0 else prof
            D = np.linspace(0, max(1, n), 500); X = np.stack([np.interp(D, np.arange(90), P[:, i]) for i in (0, 1)], 1); R = np.interp(D, np.arange(90), prof); d, i = cKDTree(X).query(C); s = np.maximum(s, np.where(R[i] > 0.2, R[i] - d, -40))
        night(f, s, heat=1.0 - 0.4 * min(1, max(0, t) / 0.3), light=(-0.8, -0.5), wrap=-0.1, t=t); go = 1 if t < 0.09 else max(0, 1 - (t - 0.09) / 0.20)
        if go > 0 and (s > 0).any(): p.into(s, 46, 24 * go, t, 2.0, thread=0.6, glow=1.4, sink=0.5, fine=9)
        if t > 0.0: p.wave(px - 42, py - 30, 10 + t * 420, 20, 15 * max(0, 1 - t / 0.30), gain=0.6 * max(0, 1 - t / 0.25))
        fr.append(f); pl.append(p)
    save(OUT, "hs_rip", fr, (px, py)); save_pull(OUT, "hs_rip_bend", pl, (px, py))


STONE = ((22, 27, 31), (44, 54, 58), (72, 86, 90), (118, 134, 136))


def floor() -> None:
    """The floor breaks under the blow: the slabs jump, hang for a moment, and are drawn down into the crack, which shuts over them."""
    w, h, cx, cy = 250, 130, 140.0, 108.0; r = np.random.default_rng(9); fr = {0: [], 1: []}
    slab = [(cx + 42 - 9.6 * i + r.uniform(-3, 3), 0.013 * i, r.uniform(20, 46), r.uniform(-9, 9), r.uniform(5, 9.5), r.uniform(3.0, 5.0), r.uniform(-4, 4), r.uniform(0, 3), i % 2) for i in range(15)]
    for front in (0, 1):
        for k in range(54):
            t = (k + 1) / 60; f = Frame(w, h); L = 130 * (1 - math.exp(-t * 16)); q = (cx + 48 - f.x) / max(1, L); shut = sm((t - 0.50) / 0.26); jag = 5.0 * (noise(f.x * 0.10, np.full_like(f.x, 3.0)) - 0.5) + 3.0 * (noise(np.floor(f.x / 6) * 1.7, np.full_like(f.x, 8.0)) - 0.5)
            wid = np.where((q > 0) & (q < 1), np.clip(q * 8, 0, 1) * np.clip(1 - q, 0, 1) ** 0.6, 0) * 7.0 * (1 - shut); s = np.where(wid > 0.4, wid * (0.7 + 0.6 * noise(np.floor(f.x / 5) * 0.9, np.full_like(f.x, 1.0))) - np.abs(f.y - cy + 1 - jag) * 1.4, -9)
            if not front: night(f, s, heat=1.0 - 0.6 * min(1, t / 0.4), light=(0, 1.0), wrap=0.2, t=t)
            for x, t0, top, vx, a, b, spin, q0, side in slab:
                e = t - t0
                if side != front or not 0 < e < 0.62: continue
                up = min(1, e / 0.15); fallu = max(0, (e - 0.26) / 0.30); y = cy + (3 if front else -3) - top * (1 - (1 - up) ** 2.4) * (1 - fallu ** 2.2) + 3 * fallu; z = 1 - 0.75 * min(1, fallu) ** 1.6; X = x + vx * (1 - (1 - up) ** 2) * (1 - fallu ** 2)
                if z < 0.3: continue
                an = q0 + spin * e; sn = math.sin(an); ax, bx = a * z * math.cos(an * 0.5), b * z * (0.55 + 0.45 * abs(sn)); P = lambda u_, v_: (X + ax * u_ - bx * v_ * sn * 0.6, y + a * z * sn * 0.4 * u_ + bx * v_)
                quad = [P(-1, -0.8), P(0.85, -1), P(1, 0.7), P(-0.75, 1)]; f.poly(quad, STONE[0]); f.poly([(X + (c[0] - X) * .74, y - 0.8 + (c[1] - y) * .74) for c in quad], STONE[1] if (an % 3) < 1.6 else STONE[2])
                if z > 0.6: f.line(*quad[0], *quad[1], 1.1, 0.9, STONE[3])
            fr[front].append(f)
    save(OUT, "hs_floor_back", fr[0], (cx, cy)); save(OUT, "hs_floor_front", fr[1], (cx, cy))


def wound(name: str, cuts: list, big: float) -> None:
    """The claws pass through him: slits with nothing in them, open at once to their full width, held for two beats, then shut with a white thread. Behind him the place caves in and springs out."""
    w, h, cx, cy = 220, 180, 118.0, 98.0; fr, pl = [], []
    for k in range(34):
        t = (k + 1) / 60; f, p = Frame(w, h), Pull(w, h); g = min(1, t / 0.034); sh = sm((t - 0.13) / 0.13); s = np.full_like(f.x, -9.0)
        for x0, y0, x1, y1, wd, bow in cuts:
            L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; a = ((f.x - cx - x0) * ux + (f.y - cy - y0) * uy) / L; b = -(f.x - cx - x0) * uy + (f.y - cy - y0) * ux - bow * 4 * a * (1 - a)
            prof = np.where((a > 0) & (a < g), np.clip(a / 0.3, 0, 1) ** 0.8 * np.clip((1 - a) / 0.7, 0, 1) ** 0.6, 0) * wd; s = np.maximum(s, np.where(prof > 0, prof * (1 - sh) - np.abs(b), -9))
            if 0.20 < t < 0.31: f.put((a > (t - 0.20) * 5) & (a < 1 - (t - 0.20) * 2) & (np.abs(b) < 0.75), COAL[3] if t < 0.26 else COAL[2])
        night(f, s, heat=1.0, light=(0.8, -0.4), wrap=-0.2, t=t)
        if t < 0.035:      # the touch: one white frame of the cuts
            f.a[(s > -0.8)] = (*COAL[3], 255)
        r = 24 * big * (math.sin(math.pi * min(1, t / 0.20)) ** 0.6 if t < 0.20 else 0)
        if r > 1: p.well(cx - 6, cy, r * 0.35, 62 * big, 30 * big * min(1, r / 12), swirl=0.5, t=t, seed=5.0, thread=0.85, glow=1.8, sink=0.7, fine=8.0)
        if t > 0.17: v = t - 0.17; p.wave(cx - 6, cy, 8 + v * 330, 22, 17 * big * max(0, 1 - v / 0.32), gain=0.7 * max(0, 1 - v / 0.28))
        fr.append(f); pl.append(p)
    save(OUT, name, fr, (cx, cy)); save_pull(OUT, name + "_bend", pl, (cx, cy))


if __name__ == "__main__":
    for n, fn in {"hs_blind1": lambda: blind(OUT, "hs_blind1", [(76, -120, -60, 10, 1.0), (52, -128, -84, -14, 0.6), (92, -100, -40, 26, 0.6)]), "hs_world2": lambda: world_cut(OUT, "hs_world2", [(150, -150, -104, 26, 1.0), (96, -150, -128, -28, 0.45)], 17.0, 12.0, 0.11, wave=30.0), "hs_walk": walk, "hs_fold": lambda: after("hs_fold", False), "hs_cut": lambda: after("hs_cut", True), "hs_well": well, "hs_rip": rip, "hs_floor": floor,
                  "hs_hit1": lambda: wound("hs_hit1", [(38, -36, -40, 32, 6.0, -7), (26, -48, -44, 8, 3.6, -6), (44, -14, -18, 44, 3.6, -6)], 1.0),
                  "hs_hit2": lambda: wound("hs_hit2", [(46, -54, -48, 42, 8.0, -10), (30, -64, -56, 16, 4.8, -8), (54, -28, -26, 54, 4.8, -8)], 1.3)}.items():
        if not ONLY or n in ONLY: fn()
