"""The wave that brings the Black Tide Caller in, 60 fps, one cell = one art px: python -I flood.py <source dir> <out dir>   (then pack.py; numbers: rig/tools/cantor_enter.py)
  enter_wave  the wave he stands on, its lip under the foot of his staff; it stops, the lip falls and the water runs out over the stones and back to him (1.2 s; pivot = his place)
  enter_wall  the water that stands up behind him, higher than the first, and sinks after it (0.95 s)"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools"))
import cantor_enter as ce  # noqa: E402
import fxkit as fk  # noqa: E402
from tide_wave import ABYSS, FOAM, FPS, INK, MOON, SURGE, TIDE, drop, grain, wave  # noqa: E402

OUT = Path(sys.argv[2])
W, H, PX, PY = 210, 92, 66.0, 80.0


def sheet(f, t: float) -> None:
    """The lip has fallen: a torn sheet runs out in front of him, thins and is drawn back to the pool."""
    u = (t - ce.STOP - 0.04) / 0.52
    if not 0 < u < 1: return
    out = 1 - (1 - min(1.0, u / 0.42)) ** 2; back = max(0.0, (u - 0.42) / 0.58) ** 1.6
    a = PX - 24 - 26 * out * (1 - back) - 5 * back; b = PX + 30 + 34 * (1 - u) ** 1.5; h = 6.5 * (1 - u) ** 0.7
    e = np.clip(np.minimum(f.x - a, b - f.x) / 12, 0, 1) ** 0.6; run = t * 46 * (1 if u < 0.42 else -0.8)
    top = PY - h * e * (0.55 + 0.7 * grain(f.x / 4.5 + run / 5, 3)); foot = PY + (3.2 * e) * (0.4 + 0.8 * grain(f.x / 3 + 7, 8))
    m = (f.y >= top) & (f.y <= foot) & (f.x > a) & (f.x < b) & (grain(f.x / 5 + run / 6, np.floor(f.y) / 1.4) > 0.75 * max(0.0, u - 0.35))
    f.put(m, INK); f.put(m & (f.y > top + 1) & (f.y < foot - 0.8), ABYSS)
    s = grain(f.x / 6 + run / 5, np.floor(f.y) * 1.7); f.put(m & (f.y > top + 1.4) & (s > 0.66), TIDE); f.put(m & (f.y > top + 1.4) & (s > 0.84), SURGE)
    f.put(m & (f.y < top + 1.1) & (grain(f.x / 3 + run / 4, 4) > 0.42 + 0.4 * u), MOON); f.put(m & (f.x < a + 5) & (u < 0.5), MOON); f.put(m & (f.x < a + 2.2) & (u < 0.5), FOAM)


def foot(f, x0: float, t: float, k: float = 1.0) -> None:
    """The torn hem of a running wave on the stones, in place of a straight line."""
    f.a[(f.y > PY - 1.2) & (f.y < PY + 1.6)] = 0; e = np.clip((f.x - x0) / 9, 0, 1) ** 0.5; run = t * 40
    top = PY - 3.2 * e * (0.4 + 0.9 * grain(f.x / 4 + run / 4, 12)); low = PY + (0.4 + 3.4 * grain(f.x / 6 + run / 9, 15) * grain(f.x / 2.3 + run / 4, 16)) * e * k
    m = (f.y >= top) & (f.y <= low) & (f.x > x0); s = grain(f.x / 5 + run / 4, np.floor(f.y) * 1.9); f.put(m, INK); f.put(m & (f.y < low - 0.9), ABYSS); f.put(m & (s > 0.62) & (f.y < low - 0.6), TIDE); f.put(m & (s > 0.80), SURGE)
    f.put(m & (f.x < x0 + 16) & (grain(f.x / 2 + run / 2, np.floor(f.y) + 5) > 0.55), MOON); f.put(m & (f.x < x0 + 7) & (grain(f.x / 2 + run / 2, np.floor(f.y) + 9) > 0.6), FOAM)


def spray(f, t: float) -> None:
    """Thrown up where the lip strikes the stones."""
    r = np.random.default_rng(9)
    for i in range(26):
        t0, x0, vx, vy, z = 0.70 + r.uniform(0, 0.03), PX - 25 + r.uniform(-5, 9), r.uniform(-70, 26), r.uniform(-150, -50), r.uniform(0.7, 1.7); a = t - t0
        if a <= 0: continue
        x, y = x0 + vx * a, PY - 2 + vy * a + 330 * a * a
        if y < PY + 1: drop(f, x, y, vx, vy + 660 * a, z * max(0.3, 1 - a / 0.6))


def front() -> None:
    fr = []
    for k in range(int(1.2 * FPS)):
        f, t = fk.Frame(W, H), k / FPS; tall = ce.tall(t); u = max(0.0, (t - ce.STOP) / (ce.DOWN - ce.STOP)); sheet(f, t)
        if u < 1 and tall > 2:
            curl = min(1.0, 0.45 + 0.3 * t / ce.STOP) + 0.45 * min(1.0, u * 1.6)
            wave(f, (x0 := PX + ce.far(t) - 11.0 - 7 * u), PY, ce.HIGH * (0.80 + 0.20 * min(1.0, t / 0.35)), curl, t, 21, max(0.0, 1.15 * (u - 0.45)), max(0.12, tall / ce.HIGH) if u else 1.0); foot(f, x0 - 0.35 * ce.HIGH - 4, t)
        spray(f, t); fr.append(f)
    fk.save(OUT, "enter_wave", fr, FPS, (PX, PY))


def wall() -> None:
    fr = []; dark = {SURGE: TIDE, FOAM: MOON, MOON: SURGE, TIDE: (30, 32, 68)}
    for k in range(int(0.95 * FPS)):
        f, t = fk.Frame(W, H), k / FPS; q = min(1.0, t / ce.STOP); u = max(0.0, min(1.0, (t - ce.STOP + 0.04) / 0.34))
        h = 70 * (0.70 + 0.30 * q ** 1.4); wave(f, PX + ce.far(t) + 9 - 6 * q, PY, h, 0.15 + 0.35 * q + 0.3 * u, t * 0.8 + 3, 47, max(0.0, 1.2 * (u - 0.25)), 1 - 0.85 * u * u); foot(f, PX + ce.far(t) - 4, t, 0.5)
        a = f.a.copy()                                                       # it stands further back: a tone darker, only its crest catches the light
        for c, d in dark.items(): g = (a[..., :3] == c).all(2) & (a[..., 3] > 0); f.a[g, :3] = d
        fr.append(f)
    fk.save(OUT, "enter_wall", fr, FPS, (PX, PY))


front(); wall()
