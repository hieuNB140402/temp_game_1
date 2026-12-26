"""Devour the Light, third version: python -I swallow_light.py <rig dir> <out dir> [names]. His chest is the hole everything runs into. Pivot = the hero's feet, but for the maw.
  dl_maw            his chest torn open, as in devour.py (ribs for teeth), nothing inside it        dl_pull_bend      the whole arena runs round and into his chest
  dl_tongue_n       three hooked tongues of nothing take hold of the hero, as in devour.py; _out ripped home, _off cut
  dl_theft_n_bend   over the fighters: the hero's own picture is drawn out into threads and swallowed      dl_blown_bend   the same, blown off him by the roar
  dl_roar           all of it given back: the only light there is, and the arena streams in it              dl_roar_front   stones and tatters that pass before him"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import devour as D  # noqa: E402
from bend import COAL, GOLD, Pull, SILVER, hold, night, save_pull  # noqa: E402
from hunt import STONE  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import noise, thread, west  # noqa: E402

OUT, ONLY, sm, dv, core = D.OUT, D.ONLY, D.sm, D.dv, D.core
LOOK = {"": (COAL, None), "_twin": (GOLD, SILVER)}
W, H, HX, HY = 404, 310, 128.0, 224.0; BX = HX + dv.R / 4.96
D.abyss = lambda f, s, a, t, *_, right=None, cx=0.0, **k: night(f, s, GOLD if right else COAL, heat=0.9, light=(-0.2, -1.0), wrap=-0.15, right=SILVER if right else None, cx=cx, t=t)
_rays = D.rays; D.rays = lambda f, c, n, r0, r1, seed, a, b, w=1.2: _rays(f, c, max(3, n // 2), r0, r1, seed, a, b, w)
D.save = lambda out, name, fr, piv, fps=60.0: save(out, "dl_" + name, fr, piv, fps=fps)


def pull_bend() -> None:
    T0, T1 = 0.50, 2.70; fr = []
    for k in range(int((T1 - T0) * 30)):
        T = T0 + (k + 0.5) / 30; p = Pull(W, H); c = core(T) + np.array([BX, HY]); o = min(1.2, D.open_(T)); a = max(math.exp(-max(0, T - dv.IMPACT[i]) * 5) * (T > dv.IMPACT[i] - 0.03) for i in (1, 2)); last = sm((T - 2.45) / 0.18); lead = sm((T - 0.55) / 0.6)
        if o < 0.05: fr.append(p); continue
        p.well(c[0], c[1], 6, 150 + 60 * a, (20 + 16 * lead + 34 * a) * min(1, o) * (1 - last), swirl=(0.7 + 0.5 * lead + 0.9 * a) * min(1, o) * (1 - last), t=T * 1.3, seed=2.0, thread=0.8, glow=(0.6 + 0.8 * lead + 1.0 * a) * (1 - last), sink=0.55, fine=11.0)
        fr.append(p)
    save_pull(OUT, "dl_pull_bend", hold(fr, 0, 999), (HX, HY), fps=30.0)


def smear(name: str, to: tuple, half: float, dur: float, seed: float, tail0: float = 0.12) -> None:
    """Over the fighters: threads of the hero's own picture, drawn from his body to `to` (cells from his feet); they run ahead, thin out, and are gone."""
    fr = []; w, h, cx, cy = 300, 190, 140.0, 150.0; o = np.array([cx, cy - 25.0]); e = np.array([cx + to[0], cy + to[1]]); L = np.hypot(*(e - o)); d = (e - o) / L; m = np.array([-d[1], d[0]])
    for k in range(int(dur * 60)):
        t = (k + 1) / 60; p = Pull(w, h); X, Y = p.x - o[0], p.y - o[1]; q = (X * d[0] + Y * d[1]) / L; v = X * m[0] + Y * m[1]; hh = 26.0 * (1 - np.clip(q, 0, 1)) ** 1.3 + (26.0 * (half - 1) * np.clip(q, 0, 1) if half > 1 else 0) + 2.0; z = v / hh
        a = noise(z * 4.6 + seed, np.full_like(z, seed)); late = 0.10 * noise(z * 9 + 4, np.full_like(z, seed + 3)); head = 1 - (1 - min(1, t / 0.13)) ** 2; tail = max(0, (t - tail0) / (dur - tail0)) ** 1.6; on = (np.abs(z) < 1) & (q > 0.03 + tail * 1.1 - late) & (q < head * 1.05 - late * 2) & (a > 0.26 + 0.24 * np.clip(q, 0, 1) + 0.14 * tail)
        sx, sy = o[0] + d[0] * (3 + 9 * q) - m[0] * 0, o[1] + z * 25.0 * (m[1] if abs(m[1]) > 0.2 else 1); p.dx[on] = np.clip(sx - p.x, -126, 126)[on]; p.dy[on] = (sy - p.y)[on]; p.gain[on] = (1.8 + 1.8 * np.clip((a - 0.55) * 4, 0, 1))[on]
        fr.append(p)
    save_pull(OUT, name, fr, (cx, cy))


def roar(sfx: str) -> None:
    """Clock: 0.10 s before the blow. For two pictures there is only the beam; then the place itself pours down it, blinding, and all the rest is night; it narrows to a thread and the light is back."""
    a, b = LOOK[sfx]; fr = []
    for k in range(int(1.05 * 60)):
        t = -0.10 + (k + 1) / 60; f, p = Frame(W, H), Pull(W, H); c = core(dv.IMPACT[3] + t) + np.array([BX, HY]); e = np.array([HX - 10, HY - 24.0]); d = e - c; d = d / np.hypot(*d); m = np.array([-d[1], d[0]]); m = m if m[1] > 0 else -m
        q = (f.x - c[0]) * d[0] + (f.y - c[1]) * d[1]; v = (f.x - c[0]) * m[0] + (f.y - c[1]) * m[1]; shut = sm((t - 0.44) / 0.16); go = min(1.0, (t + 0.10) / 0.10); back = sm((t - 0.60) / 0.30); wd = (2.5 + 0.36 * np.maximum(q, 0) ** 0.98) * (1 - shut) * (0.10 + 0.90 * sm((t + 0.05) / 0.06)) * (1 + 0.05 * math.sin(t * 90)); th = v / np.maximum(wd, 0.5)
        rag = noise(q * 0.045 - t * 16, np.sign(v) * 5 + 9); s = np.where(q > -3, wd * (0.86 + 0.30 * rag) - np.abs(v), -40.0)
        if t < 0: s = np.minimum(s, 300 * go ** 2 - q)
        ina = s > 0; dark = 0.05 + 0.95 * back
        if t < 0.62 or back < 1: p.gain[:] = np.where(ina, 1.0, dark)
        if ina.any() and shut < 0.98:
            st = noise(th * 5.0 + 3, np.full_like(th, 1.0)); fl = noise(q * 0.020 - t * 9, th * 6 + 20); go2 = 0.45 + 0.9 * st; p.dx[ina] = (-d[0] * 70 * go2 * np.clip(q / 90, 0.1, 1))[ina]; p.dy[ina] = (-d[1] * 70 * go2 * np.clip(q / 90, 0.1, 1) - m[1] * v * 0.35)[ina]; p.gain[ina] = (1.7 + 3.4 * np.clip((st - 0.45) * 3, 0, 1) * (0.5 + 0.9 * fl) + 2.5 * math.exp(-max(0, t) * 9))[ina]
            f.put((s <= 0) & (s > -3.2) & (q > 4), (0, 0, 0)); side = west(f, c[0] - 50, t) if b else np.ones_like(ina)
            for tn, hf in ((a, side), (b or a, ~side)): f.put(ina & (s < 1.1) & hf, tn[3] if t < 0.35 else tn[2])
            if t < 0.035: f.put(ina, a[3])
            core_ = np.abs(v) < np.maximum(0.8, 0.13 * wd * (1 - 0.55 * min(1, max(0, t) / 0.4))) * (0.8 + 0.5 * rag); f.put(ina & core_, a[3])
        if t > 0.56: u = t - 0.56; p.wave(HX, HY - 26, 10 + 560 * u, 34, 26 * max(0, 1 - u / 0.42), gain=1.1 * max(0, 1 - u / 0.40))
        fr.append((p, f))
    save_pull(OUT, "dl_roar" + sfx, fr, (HX, HY))


def roar_front(sfx: str) -> None:
    """Clock 0 = 0.10 s before the blow: what the beam tears along before the hero: slabs of the floor, blown away to the left, and a few tatters of light."""
    a, b = LOOK[sfx]; fr = []; w, h, cx, cy = 230, 170, 120.0, 146.0; r = np.random.default_rng(12); slab = [(r.uniform(-20, 44), r.uniform(0, 0.24), r.uniform(-420, -190), r.uniform(40, 170), r.uniform(3, 7.5), r.uniform(2, 4.2), r.uniform(-14, 14), r.uniform(0, 3)) for _ in range(20)]
    for k in range(50):
        t = -0.10 + (k + 1) / 60; f = Frame(w, h)
        for x0, t0, vx, vy, z, y1, sp, q0 in slab:
            e = t - t0
            if not 0 < e < 0.5: continue
            x, y = cx + x0 + vx * e, cy + 2 - vy * e + 210 * e * e; an = q0 + sp * e; co, sn = math.cos(an), math.sin(an); ax, bx = z * co, y1 * (0.45 + 0.55 * abs(math.sin(an * 1.3 + q0))); P = lambda u_, v_: (x + ax * u_ - bx * v_ * sn, y + z * sn * 0.7 * u_ + bx * v_); quad = [P(-1, -0.8), P(0.85, -1), P(1, 0.7), P(-0.75, 1)]
            if y < cy + 5: f.poly(quad, STONE[0]); f.poly([(x + (p[0] - x) * 0.72, y - 0.7 + (p[1] - y) * 0.72) for p in quad], STONE[1]); f.line(*quad[1], *quad[2], 1.2, 0.8, a[3] if t < 0.4 else a[2])
        for i in range(6):
            z = t * 4.6 - i * 0.24
            if 0 < z < 1.3: y = -44 + 8.5 * i; x = 110 - 230 * z; thread(f, [(cx + x + 34 * j / 4, cy + y * (1 + 0.12 * z) + (34 * j / 4) * -0.06) for j in range(5)], 1.4, 0.3, (a[2], a[3], a[3]) if (i % 2 or not b) else (b[2], b[3], b[3]))
        fr.append(f)
    save(OUT, "dl_roar_front" + sfx, fr, (cx, cy))


C1, C2 = core(dv.IMPACT[1] + 0.08), core(dv.IMPACT[2] + 0.08); R = dv.R / 4.96
JOBS = {"maw": D.maw, "roar": roar, "roar_front": roar_front}
for _n in (1, 2): JOBS["tongue_%d" % _n] = lambda s, n=_n: [D.tongues(n, q, s) for q in range(3)]
BENDS = {"pull_bend": pull_bend, "theft_1": lambda: smear("dl_theft_1_bend", (R + C1[0], C1[1]), 1.0, 0.44, 2.0), "theft_2": lambda: smear("dl_theft_2_bend", (R + C2[0], C2[1]), 1.0, 0.46, 6.0), "blown": lambda: smear("dl_blown_bend", (-118, -8), 1.5, 0.50, 9.0, 0.22)}
if __name__ == "__main__":
    for n in ONLY or [x + s for x in JOBS for s in LOOK] + list(BENDS):
        if n in BENDS: BENDS[n]()
        else: s = "_twin" if n.endswith("_twin") else ""; JOBS[n[: len(n) - len(s)]](s)
