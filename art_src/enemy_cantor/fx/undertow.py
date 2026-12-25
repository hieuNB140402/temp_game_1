"""Undertow, 60 fps, one cell = one art px, pivot = hero_home: python -I undertow.py <source dir> <out dir> [names]
  under_ebb    a sheet of water runs from his pool to the hero's feet, stands a moment, and is drawn back over the stones and up into the dead moon (1.25 s before the blow)
  under_wave   the sea comes in behind the hero, taller than he is, hangs over him and breaks (its first picture is 0.6 s before the blow; it breaks 0.16 s after, as the blow settles)"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools"))
import build_cantor as bc  # noqa: E402
import cantor_attacks as ca  # noqa: E402
import cantor_pose as cp  # noqa: E402
import cut_parts  # noqa: E402
import fxkit as fk  # noqa: E402
import tide_wave as tw  # noqa: E402
from tide_states import ABYSS, FOAM, FPS, INK, MOON, SURGE, TIDE, grain, ribbon  # noqa: E402

OUT = Path(sys.argv[2]); HOLD, PX_PT = 1.5, 4.96
PATH = [(-1.35, 562), (-1.12, 530), (-0.6, 585), (-0.48, 585), (-0.28, 535), (-0.06, 600)]    # wire.py UPATH


def rig():
    parts = {}
    for n in ["ground", "hip"] + [z for z in cut_parts.Z if z != "orb"]: par, j = bc.JOINTS[n]; parts[n] = {"pivot": bc.to_rig(*j), "parent": par}
    return cp.Rig(parts)


def base_x(t: float) -> float: return float(np.interp(t, [p[0] for p in PATH], [p[1] for p in PATH])) / PX_PT


def moon_at(r, t: float) -> tuple:
    """The staff's moon at t (s from the blow), in cells from hero_home."""
    x, y, a = r.world(cp.solve(r, cp.sample(ca.UNDER, t + HOLD), {}), "staff"); g = bc.JOINTS["staff"][1]; vx, vy = cp.rot((10.0 - g[0]) * 6, (14.5 - g[1]) * 6, a); return base_x(t) + (x + vx - bc.ANCHOR[0]) / 6, (y + vy - bc.ANCHOR[1]) / 6


def ebb() -> None:
    r = rig(); W, H, PX, PY = 176, 92, 52.0, 84.0; fr = []; rng = np.random.default_rng(3); ease = lambda u: u * u * (3 - 2 * u)
    FEED = [(rng.uniform(58, 90), 0.40 + 0.022 * i, rng.uniform(0.28, 0.34), rng.uniform(1.8, 3.0), rng.uniform(-12, 10)) for i in range(10)]
    for k in range(78):
        f, t = fk.Frame(W, H), k / FPS; x, y = f.x - PX, f.y - PY; out = min(1.0, t / 0.30); back = min(1.0, max(0.0, t - 0.40) / 0.62)
        left = 100 - 134 * (1 - (1 - out) ** 2.2) + 118 * back ** 1.9; right = base_x(t - 1.25) + 6 - 0.0 * back; run = -t * 95 if t < 0.32 else 150 * max(0.0, t - 0.40) ** 1.4          # which way its light runs
        if right - left > 4:
            e = np.clip((x - left) / 9, 0, 1) ** 0.5 * np.clip((right - x) / 5, 0, 1) ** 0.5; lip = 3.4 * np.exp(-((x - left - 4) / 5.0) ** 2) * (1 - out * 0.5) + 6.0 * back ** 1.5 * np.exp(-((x - right + 14) / 13.0) ** 2); top = -(1.6 + 1.1 * np.sin(x * 0.16 - run * 0.1) * (0.5 + back) + lip) * e; low = 5.4 * e
            m = (y >= top) & (y <= low) & (x > left) & (x < right) & (grain((x - run) / 5, y / 1.6) > max(0.0, back - 0.45) * 0.9); f.put(m, INK); f.put(m & (y > top + 1.0) & (y < low - 0.9), ABYSS)
            s = grain((x - run) / 11.0, y / 1.1 + 5); f.put(m & (y > top + 0.8) & (s > 0.70 - 0.16 * back), TIDE); f.put(m & (y > top + 0.8) & (s > 0.90 - 0.10 * back), SURGE); f.put(m & (s > 0.972 - 0.03 * back), MOON)
            f.put(m & (y < top + 1.0) & (grain((x - run) / 4, 3) > 0.45), SURGE); rim = m & (x < left + 5 + 2 * np.sin(y * 1.4)); f.put(rim, MOON); f.put(rim & (grain(x / 1.3, y + int(t * 20)) > 0.5), FOAM)
            if back > 0.02 and left < 6:                                      # it parts round the hero's feet and drags behind them
                for a, b in ((-6, -0.6), (6, 2.6)): d = x - a; w = (d > 0) & (d < 7 + 14 * back) & (np.abs(y - b - 0.09 * d * (1 if b > 0 else -0.6)) < 0.6); f.put(w & m, FOAM if back < 0.35 else MOON)
        mx, my = moon_at(r, t - 1.25)
        for i, (x0, t0, life, w, bend) in enumerate(FEED):                    # up into the moon
            u = (t - t0) / life
            if not 0 < u < 1.7: continue
            hd, tl = min(1.0, u) ** 1.6, min(1.0, max(0.0, u - 0.62)) ** 1.5
            if hd - tl < 0.04: continue
            pts = []
            for j in range(13): s = tl + (hd - tl) * j / 12; sx = bend * math.sin(math.pi * s); pts.append((PX + x0 + (mx - x0) * s ** 0.75 - sx * 0.3, PY + 1 + (my - 1) * s ** 1.5 + sx * 0.5))
            ribbon(f, pts, [w * min(1.0, (j / 12) * 2.0 + 0.1) ** 0.8 * min(1.0, (1 - j / 12) * 4 + (0.5 if hd >= 1 else 0.05)) for j in range(13)], 1.0, i * 5)
        fr.append(f)
    fk.save(OUT, "under_ebb", fr, FPS, (PX, PY))


def wave() -> None:
    W, H, PX, PY = 150, 88, 90.0, 80.0; fr = []; N = int(0.76 * FPS); SIZE = 62.0                 # drawn running to the left and turned over: PX is counted from the right edge
    for k in range(N + 46):
        f, t = fk.Frame(W, H), k / FPS; u = min(1.0, t / 0.6); q = W - PX; late = t - 0.6
        if t < 0.76: x = q + 66 * (1 - u ** 1.35) + 7 - max(0.0, late) * 30; tw.wave(f, x, PY, SIZE * (0.5 + 0.5 * min(1.0, u * 1.5) ** 0.8), min(1.0, max(0.0, u - 0.3) / 0.65) ** 1.3 + min(0.24, max(0.0, late) * 1.5), t, 41)
        else:
            a = t - 0.76; v = a / 0.24
            tw.PX, tw.PY, keep = q, PY, (tw.PX, tw.PY); tw.fallen(f, 2, a, 46, 74); tw.PX, tw.PY = keep
            if v < 1: tw.wave(f, q + 2 - 35 * a, PY, SIZE, 1.24, t, 41, 0.95 * v, 1 - 0.6 * v)
            tw.plume(f, q - 1, PY, a - 0.01, 66.0, 9)
        f.a = f.a[:, ::-1].copy(); fr.append(f)
    fk.save(OUT, "under_wave", fr, FPS, (PX, PY))


for n in sys.argv[3:] or ["ebb", "wave"]: globals()[n]()
