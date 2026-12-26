"""Two Halves, third version: python -I split_world.py <rig dir> <out dir> [names]. He tears himself in two, and the place with him: a gap of nothing from sky to floor, the sun's side of the
world blazing, the moon's side dark, and at every blow they slip further past each other; then all of it slams shut on the hero. Pivot: the hero's feet.
  uv_world_0       the tear opens where he stands and runs to the hero      uv_world_1 .. _4   from one blow to the next (each holds until the next takes its slot)      uv_world_5   it strains, and shuts
  uv_line          the seam as it bursts and as it shuts, before everything      uv_streak, uv_slash_un, uv_strain   halves.py's, flat black, slimmer; bleed_g / _s: the open sides of the halves (RigHalves)
  uv_press_n_bend, uv_split   over the fighters: the hero is dragged with the half that strikes, and at the last cut in two himself"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import halves as V  # noqa: E402
from bend import BLACK, GOLD, SILVER, Pull, hold, night, press, save_pull  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import noise  # noqa: E402

OUT, ONLY, sm = V.OUT, V.ONLY, V.sm; W, H, HX, HY = 404, 310, 128.0, 224.0
_g, _s = [(BLACK, BLACK, *t) for t in (GOLD, SILVER)]; V.SUN, V.MOON = _g, _s; _tn = lambda t: SILVER if t is _s else GOLD
V.abyss = lambda f, s, a, t, heat=0, seed=0, *_, right=None, cx=0.0, light=(-0.4, -0.8), **k: night(f, s, _tn(a), heat=0.9, light=light, wrap=-0.4, right=_tn(right) if right else None, cx=cx, t=t)
V.smoke = lambda f, s, *a, **k: s
V.save = lambda out, name, fr, piv, fps=60.0, **k: save(out, name if name.startswith("bleed") else "uv_" + name, fr, piv, fps=fps, **k)
for _n, (_t, _w, _c) in list(V.SLASH.items()): V.SLASH[_n] = (_g if _n[-1] in "24" else _s, _w, [(_c[1][0], _c[1][1] * 0.72), (_c[2][0], _c[2][1] * 0.42)])

#      the left side slips, the right side, the gap (half), the light of the left, of the right, where the seam stands (cells from the hero)
ST = {0: (-7, 7, 4.5, 0.42, 1.45, 0.0), 1: (-24, 7, 5.5, 0.38, 1.45, 0.0), 2: (-24, 26, 6.5, 0.38, 1.7, 0.0), 3: (-6, 26, 8.0, 0.75, 0.75, 0.0), 4: (22, -18, 10.0, 1.8, 0.36, 0.0)}
_Y, _X = np.mgrid[0:H, 0:W]; J = 5.0 * (noise(_Y * 0.055, np.full((H, W), 3.0)) - 0.5) + 3.0 * (noise(np.floor(_Y / 6) * 1.7, np.full((H, W), 8.0)) - 0.5)


def world(st, left, right, flash: float = 0.0):
    """One picture of the torn place."""
    a, b, g, la, lb, sx = st; f, p = Frame(W, H), Pull(W, H); X = p.x - HX - sx - J * min(1.0, g / 4); l = X < 0; far = np.clip(1.15 - np.abs(X) / 260, 0, 1)
    p.dy = np.where(l, -a, -b) * far; p.dx = np.where(l, g, -g) * far; p.gain = np.where(l, 1 + (la - 1) * np.clip(1.2 - np.abs(X) / 330, 0, 1), 1 + (lb - 1) * np.clip(1.2 - np.abs(X) / 330, 0, 1)) * (1 + flash)
    if g > 0.8: night(f, g - np.abs(X), left, heat=1.0, light=(0, 0), wrap=-1.0, right=right, cx=HX + sx + 0.0)
    return p, f


def beam(x, w=2.4):
    f = Frame(W, H); f.a[:] = (*BLACK, 255); X = np.abs(_X + 0.5 - HX - x - J * 0.7); f.a[X < w + 1.2] = (*GOLD[2], 255); f.a[X < w] = (*GOLD[3], 255); return Pull(W, H), f


mixst = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
SHUT_ = (0, 0, 0, 1, 1, 0)


def step(n: int) -> None:
    """n 0: clock from the tear (0.93 s before the first blow). n 1..4: from 0.05 s before the blow."""
    fr = []; hold = (1.55, 1.25, 1.2, 1.25, 1.05)[n]
    for k in range(int(hold * 60)):
        t = (k + 1) / 60
        if n == 0:
            if t < 0.035: fr.append(beam(113, 3.0)); continue
            open_ = (-12, 12, 8.0 * (1 + 0.5 * math.exp(-t * 9) * math.cos(t * 34)), 1.5, 0.42, 113.0); u = sm((t - 0.20) / 0.30); st = mixst(open_, ST[0], u); st = (*st[:3], 1.5 + (ST[0][3] - 1.5) * u, 0.42 + (ST[0][4] - 0.42) * u, 113 * (1 - u))
            if t > 0.60: st = ST[0]
            fr.append(world(st, GOLD if u < 0.5 else SILVER, SILVER if u < 0.5 else GOLD, 0.6 * max(0, 1 - t / 0.2)))
        else:
            e = t - 0.05; A, B = ST[n - 1], ST[n]; u = 1 if e > 0.42 else (0.5 * sm(t / 0.05) ** 3 if e < 0 else 1 - 0.5 * math.exp(-e * 13) * math.cos(e * 40)); w = 0 if e > 0.42 else 1.6 * math.exp(-max(0, e) * 16) * (e >= 0)
            st = mixst(A, B, u); st = (*st[:2], st[2] + 5 * w, *st[3:]); lo = n < 3; p, f = world(st, SILVER if lo else GOLD, GOLD if lo else SILVER, 0.7 * w if n in (2, 4) else -0.25 * w)
            if 0 < e < 0.40: p.wave(HX, HY - 34, 10 + 420 * e, 26, 16 * max(0, 1 - e / 0.4), gain=0.5 * max(0, 1 - e / 0.34))
            fr.append((p, f))
    save_pull(OUT, "uv_world_%d" % n, fr, (HX, HY))


def slam() -> None:
    """Clock: 0.86 s before the last blow. The two worlds are pulled apart, shaking, and the light is drawn out between them; they slam shut; the picture jumps back into place."""
    fr = []
    for k in range(int(1.50 * 60)):
        t = (k + 1) / 60; e = t - 0.86
        if e < 0:
            pull_ = sm(t / 0.72); go = max(0, (e + 0.10) / 0.10) ** 2.2; q = 1.6 * pull_ * math.sin(t * 74); a, b, g, la, lb, _ = ST[4]; st = (a + q + 6 * pull_, b - q - 6 * pull_, (g + 15 * pull_) * (1 - go) + 0.0, la + 0.5 * pull_, lb, 0.0); p, f = world(st, GOLD, SILVER)
            fr.append((p, f)); continue
        if e < 0.035: fr.append(beam(0, 4.0)); continue
        v = math.exp(-(e - 0.03) * 12) * math.cos((e - 0.03) * 46); x = sm((e - 0.10) / 0.32); st = (ST[4][0] * v * 0.9, ST[4][1] * v * 0.9, 0.0, 1 + 1.6 * (1 - x) * math.exp(-e * 4), 1 + 1.6 * (1 - x) * math.exp(-e * 4), 0.0); p, f = world(st if e < 0.45 else SHUT_, GOLD, SILVER); u = max(0, 1 - e / 0.46); p.wave(HX, HY - 40, 8 + 640 * e, 40, 44 * u, gain=1.2 * u)
        if e < 0.16: w = 3.2 * (1 - e / 0.16); X = np.abs(p.x - HX - J * 0.7); f.a[X < w] = (*GOLD[3], 255)
        fr.append((p, f))
    save_pull(OUT, "uv_world_5", hold(hold(fr, 0, 44, 4), 66, 99, 4), (HX, HY))


def split(name: str, slip: float, gap: float, hold: float) -> None:
    """Over the fighters: the hero himself, cut from helm to heel, his two sides past each other; they jump together again."""
    w, h, cx, cy = 150, 150, 75.0, 128.0; fr = []
    for k in range(int((hold + 0.22) * 60)):
        t = (k + 1) / 60; f, p = Frame(w, h), Pull(w, h); q = min(1, t / 0.02) * (1 - sm((t - hold) / 0.05)) - 0.25 * math.exp(-max(0, t - hold - 0.05) * 14) * math.sin(max(0, t - hold - 0.05) * 50); j = 2.4 * (noise(np.floor(p.y / 4) * 1.9, np.full_like(p.y, 2.0)) - 0.5); X = p.x - cx - j - 0.10 * (p.y - cy + 40); up = cy + 2 - p.y; near = np.clip((34 - np.abs(X)) / 8, 0, 1) * np.clip((up + 2) / 5, 0, 1) * np.clip((92 - up) / 12, 0, 1)
        p.dy = np.where(X < 0, slip, -slip) * q * near; p.dx = np.where(X < 0, gap, -gap) * max(0, q) * near; p.dy = np.where(p.y + p.dy > cy + 6, cy + 6 - p.y, p.dy); g = gap * max(0, q)
        if g > 0.7: s = np.where(near > 0.3, g * np.clip(near * 1.4, 0, 1) - np.abs(X), -9); night(f, s, GOLD, heat=1.0, light=(0, 0), wrap=-1.0, right=SILVER, cx=cx)
        fr.append((p, f))
    save_pull(OUT, name, fr, (cx, cy))


def line() -> None:
    """Before everything: the seam bursts, or shuts, in one line of light from sky to floor, and is gone."""
    fr = []
    for k in range(11):
        t = (k + 1) / 60; f = Frame(60, H); X = np.abs(f.x - 30 - J[:, :60] * 0.8 * 0 - J[:, 128:129] * 0.7); w = 4.6 * max(0, 1 - t / 0.18) ** 1.3 * (0.7 + 0.6 * noise(f.y * 0.12 - t * 20, np.full_like(f.y, 4.0))); f.a[X < w + 1.4] = (*GOLD[2], 255); f.a[(X < w + 1.4) & (f.x > 30)] = (*SILVER[2], 255); f.a[X < w] = (*GOLD[3], 255); fr.append(f)
    save(OUT, "uv_line", fr, (30, HY))


JOBS = {"bleed_g": lambda: V.bleed("g"), "bleed_s": lambda: V.bleed("s"), "line": line, "streak": V.streak, "strain": V.strain, "slash": lambda: [V.slash(n) for n in V.SLASH], "slam": slam,
        "press": lambda: [press(OUT, "uv_press_%d_bend" % n, *a) for n, a in ((1, (0.82, 1.36)), (2, (1.26, 0.64)), (3, (1.0, 1.0, 0.0, 19.0)), (4, (1.0, 1.0, 0.0, -21.0)))], "split": lambda: split("uv_split", 11.0, 4.0, 0.20)}
for _n in range(5): JOBS["world_%d" % _n] = lambda n=_n: step(n)
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
