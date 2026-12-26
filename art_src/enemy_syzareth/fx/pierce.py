"""Tail Through the Dark, third version: python -I pierce.py <rig dir> <out dir> [names]. The tail itself is through.py's (his own, as in the picture); what is round it is bend.py's: the
place is only a skin, and he threads his tail through it. Painted sheets twice (coal, and *_twin gold and silver); the *_bend ones carry no paint and serve both forms.
  tt_home, tt_under, tt_lash_n(_out/_off), tt_spear_*   as in through.py, their holes flat black      tt_home_bend / tt_under_bend / tt_spear_bend   the light that runs into those holes
  tt_world   the third blow: no light at all but the way of the spear, then the sky stands in two halves, slipped along it      tt_hit_n (+_bend)   the wound: one round hole, clean through"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import through as T  # noqa: E402
from bend import COAL, GOLD, SILVER, Pull, night, save_pull, world_cut  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import noise  # noqa: E402

OUT, ONLY, sm, th = T.OUT, T.ONLY, T.sm, T.th
LOOK = {"": (COAL, None), "_twin": (GOLD, SILVER)}
ell = lambda f, cx, cy, rx, ry: (1 - np.hypot((f.x - cx) / max(.1, rx), (f.y - cy) / max(.1, ry))) * max(.1, ry)


def dark(f, s, a, t, heat=0.5, seed=0.0, right=None, cx=0.0, light=(-0.5, -0.8), **_):
    night(f, s, GOLD if right else COAL, heat=0.75 + 0.25 * min(1, heat), light=light, wrap=-0.1, right=SILVER if right else None, cx=cx, t=t)


def hole(f, t, cx, cy, rx, ry, a, b, heat=0.0, seed=5.0):
    if rx < 1.5: return
    night(f, ell(f, cx, cy, rx, ry), GOLD if b else COAL, heat=min(1.0, 0.65 + 0.5 * heat), light=(0.0, 1.0), wrap=0.0, right=SILVER if b else None, cx=cx, t=t)


T.abyss, T.well, T.lights = dark, hole, lambda *a, **k: None      # its tail stays; the smoke, the stars and the standing lights go
T.save = lambda out, name, frames, piv, fps=60.0: save(out, "tt_" + name, frames, piv, fps=fps)


def floor_pull(p, cx, cy, rx, reach, amt, t, swirl, seed, glow, sink=0.5):
    """The light of the floor runs round and down into a flat hole."""
    q = Pull(p.x.shape[1], p.x.shape[0]); q.x, q.y = p.x, (p.y - cy) * 4.0 + cy; q.well(cx, cy, max(1, rx), reach, amt, swirl=swirl, t=t, seed=seed, thread=0.8, glow=glow, sink=sink, fine=7.0)
    fl = np.clip((p.y - cy + 24) / 14, 0, 1); p.dx += q.dx * fl; p.dy += q.dy / 4.0 * fl; p.gain *= 1 + (q.gain - 1) * fl


def funnel(p, cx, cy, tall, amt):
    """What stands over the hole is dragged down into it."""
    p.drag(np.clip(1 - np.abs(p.x - cx) / 46, 0, 1) ** 1.3 * np.clip((cy + 2 - p.y) / 10, 0, 1) * np.clip(1 - (cy - p.y) / tall, 0, 1), 0, np.minimum(-amt, 0.7 * np.maximum(cy - p.y, 0)))


def home_bend() -> None:
    w, h, cx, cy = 220, 150, 110.0, 128.0; T0, T1 = th.IMPACT[1] + th.OUT, th.IMPACT[3] + th.BACK; fr = []
    for k in range(int((T1 - T0) * 30)):
        t = T0 + (k + 0.5) / 30 - th.IMPACT[1]; p = Pull(w, h); z = sm((t + 1.0) / 0.12) * (1 - sm((t - 2.0) / 0.28)); g = math.exp(-max(0, t + 0.9) * 5) * (t > -0.92); o = math.exp(-max(0, t - 1.95) * 6) * (t > 1.95)
        if z > 0.05:
            floor_pull(p, cx, cy, 17 * z * (1 + 0.4 * g), 46, 22 * z * (0.45 + g), t + 3, 0.6 + 0.8 * g, 2.0, 0.6 + 2.0 * g)
            if g > 0.05: funnel(p, cx, cy, 110, 34 * g)
            if o > 0.05: funnel(p, cx, cy, 100, -30 * o)
        if -0.86 < t < -0.5: v = t + 0.86; p.wave(cx, cy - 10, 10 + 330 * v, 20, 16 * (1 - v / 0.36), sy=0.6, gain=0.7 * (1 - v / 0.36))
        fr.append(p)
    save_pull(OUT, "tt_home_bend", fr, (cx, cy), fps=30.0)


def under_bend() -> None:
    w, h, cx, cy = 230, 150, 110.0, 128.0; B = [0.62, 1.24, 2.32]; fr = []
    for k in range(int((B[2] + 0.75) * 30)):
        t = (k + 0.5) / 30; p = Pull(w, h); z = sm(t / 0.4) * (1 - sm((t - B[2] - 0.38) / 0.34)); kick = sum(math.exp(-max(0, t - q + 0.33) * 7) * (t > q - 0.33) for q in B[:2])
        if z > 0.05: floor_pull(p, cx, cy, 44 * z, 44, 16 * z * (0.5 + kick), t, 0.5, 4.0, 0.7 + 1.6 * kick)
        for q, x in ((B[0], 34), (B[1], -36)):      # it comes out: the picture is punched up after it
            v = t - q + 0.34
            if 0 <= v < 0.3: funnel(p, cx + x, cy, 100, -34 * math.sin(math.pi * (v / 0.3) ** 0.6))
        fr.append(p)
    save_pull(OUT, "tt_under_bend", fr, (cx, cy), fps=30.0)


def spear_bend() -> None:
    """The coil draws tight and the whole place is wrung with it; then everything is dragged upwards after the point."""
    w, h, cx, cy = 300, 220, 128.0, 176.0; B = 0.86; fr = []
    for k in range(int((B + 0.72) * 60)):
        t = (k + 1) / 60; e = t - B; p = Pull(w, h)
        if e < -0.02: u = sm(t / B) ** 1.5; p.well(cx, cy - 22, 15, 60 + 50 * u, 6 + 30 * u, swirl=2.3 * u, t=t, seed=6.0, thread=0.8, glow=0.4 + 2.0 * u, sink=0.35 + 0.5 * u, fine=9.0)
        elif 0.05 < e:
            u = math.exp(-(e - 0.05) * 6)
            if u > 0.05: a = noise(p.x * 0.16, np.full_like(p.x, 2.0)); p.drag(np.clip(1 - np.abs(p.x - cx) / 100, 0, 1) * (0.35 + 1.1 * a), 0, np.minimum(52 * u, 0.6 * np.maximum(cy - p.y, 0))); p.gain *= 1 + 1.6 * u * np.clip((a - 0.62) * 6, 0, 1) * np.clip(1 - np.abs(p.x - cx) / 80, 0, 1)
        fr.append(p)
    save_pull(OUT, "tt_spear_bend", fr, (cx, cy))


def hit(n: int, way: tuple, r: float, sfx: str) -> None:
    """One round hole clean through him, and the way of the point beyond it. White, then nothing, then it draws together to a spark. way: where the point went (unit), in cells."""
    w, h, cx, cy = 220, 190, 110.0, 104.0; a, b = LOOK[sfx]; fr, pl = [], []; ux, uy = way
    for k in range(36):
        t = (k + 1) / 60; f, p = Frame(w, h), Pull(w, h); o = min(1, t / 0.03) * (1 - sm((t - 0.15) / 0.13)); X, Y = f.x - cx, f.y - cy; q, m = X * ux + Y * uy, -X * uy + Y * ux; L = 62 * r / 12
        jag = 1.6 * (noise(f.x * 0.3 + n, f.y * 0.3) - 0.5); s = r * o - np.hypot(X, Y) + jag; prof = np.where((q > -L * 0.45) & (q < L), np.clip((q + L * 0.45) / (L * 0.45), 0, 1) * np.clip((L - q) / L, 0, 1) ** 0.8, 0) * r * 0.62 * o; s = np.maximum(s, np.where(prof > 0.3, prof - np.abs(m) + jag * 0.5, -9))
        if o > 0.05:
            night(f, s, a, heat=1.0, light=(-0.4, -0.8), wrap=-0.9, right=b, cx=cx, t=t)
            if t < 0.035: f.a[s > -0.8] = (*COAL[3], 255)
            p.into(s, 58 * r / 12, 30 * o * r / 12, t, 5.0 + n, thread=0.85, glow=2.0, sink=0.7, fine=9.0)
        for i in range(9):      # what was there: splinters of light pulled back into the hole
            an = i * 2.399 + n; u = min(1, t / 0.10); back = sm((t - 0.12) / 0.17); d = (r + 34 * r / 12 * (0.5 + 0.5 * abs(math.sin(i * 7.7))) * (1 - (1 - u) ** 2)) * (1 - back)
            if 0.02 < t < 0.30 and d > 2: c, z = math.cos(an), math.sin(an); f.line(cx + c * d, cy + z * d, cx + c * (d + 7 * (1 - back)), cy + z * (d + 7 * (1 - back)), 1.3, 0.5, (a if c < 0 or not b else b)[3 if t < 0.12 else 2])
        if 0.27 < t < 0.33: l = 9 * (1 - (t - 0.27) / 0.06); f.line(cx - l, cy, cx + l, cy, 0.7, 0.7, a[3]); f.line(cx, cy - l, cx, cy + l, 0.7, 0.7, a[3])
        if t > 0.18: v = t - 0.18; p.wave(cx, cy, 8 + v * 330, 22, 20 * r / 12 * max(0, 1 - v / 0.34), gain=0.8 * max(0, 1 - v / 0.3))
        fr.append(f); pl.append(p)
    save(OUT, "tt_hit_%d%s" % (n, sfx), fr, (cx, cy))
    if not sfx: save_pull(OUT, "tt_hit_%d_bend" % n, pl, (cx, cy), ground=55.0)


JOBS = {"home": T.home, "under": T.under, "spear": lambda s: (T.spear(True, s), T.spear(False, s)), "world": lambda s: world_cut(OUT, "tt_world" + s, [(6, 40, -8, -178, 1.0)], 19.0, 16.0, 0.13, tones=LOOK[s][0], right=LOOK[s][1], wave=30.0)}
for _n in (1, 2): JOBS["lash_%d" % _n] = lambda s, n=_n: [T.lash(n, q, s) for q in range(3)]
for _n, _w, _r in ((1, (-0.80, 0.60), 11.0), (2, (0.80, 0.60), 11.0), (3, (0.06, -1.0), 16.0)): JOBS["hit_%d" % _n] = lambda s, n=_n, w=_w, r=_r: hit(n, w, r, s)
BENDS = {"home_bend": home_bend, "under_bend": under_bend, "spear_bend": spear_bend}
if __name__ == "__main__":
    for n in ONLY or [x + s for x in JOBS for s in LOOK] + list(BENDS):
        if n in BENDS: BENDS[n]()
        else: s = "_twin" if n.endswith("_twin") else ""; JOBS[n[: len(n) - len(s)]](s)
