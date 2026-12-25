"""The Frozen Hour: python -I frost.py <rig dir> <out dir> [names]. lay_k: cut k is made in the air and goes cold; hang_k: it hangs there (a loop, nothing on it moves but a glint); fly_k: time goes
on, it catches fire where it hangs and goes through him; gash_1..4 on the hero. Pivots: the hero's feet, or his chest. Clock: 0 = the blow. Cold: grey violet, no fire at all."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from char import CRACK, FINE, SOFT, TONE, FACET, HAZE, PITCH, PLATE, SMOKE, at, char, chip, surf  # noqa: E402
from cuts import clamp, out3, wound  # noqa: E402
from kit import ASH, FIRE, GOLD, INK, LIGHT, RED, Frame, save  # noqa: E402

OUT = Path(sys.argv[2]); PALE, COLD, DIM = (206, 200, 222), (138, 130, 162), (74, 66, 94); CH = np.array([0.0, -35.0])
CUT = {1: ((47, -33), (-1, .02), 28, 8, 10), 2: ((-37, -38), (1, .06), 25, 7, 9), 3: ((37, -79), (-.60, .80), 25, 8, 10), 4: ((-3, -88), (.03, 1), 47, 15, 15)}      # where it hangs, the way it will go, half its length, its bow, its width
W, H, O = 176, 136, (76.0, 126.0)


def blade_of(k: int, t: float, go: float = 0.0, grow: float = 1.0, wide: float = 1.0):
    c, n, L, bow, w = CUT[k]; n = np.array(n) / np.hypot(*n); q = np.array([-n[1], n[0]]); c = np.array(c, float) + n * go
    def P(u, v): s = -1 + 2 * u * grow; b = np.clip(1 - s * s, 0, 1); f = bow * b - w * wide * v * b ** .75; return c[0] + q[0] * s * L + n[0] * f + O[0], c[1] + q[1] * s * L + n[1] * f + O[1]
    return P, c, n, q


def bits(k: int) -> list:
    """The coal it threw off when it was made: it hangs too."""
    _, _, L, bow, w = CUT[k]; r = np.random.default_rng(40 + k); return [(r.uniform(-1.1, 1.1) * L, r.uniform(-w * 2.2, bow + 7), r.uniform(1.0, 3.0), r.uniform(0, 6)) for _ in range(16 if k < 4 else 30)]


def cold(f: Frame, U, V, glint: float) -> None:
    m = ~np.isnan(V); v = np.where(m, V, 0); n, s, tone, crack = at(FINE, f), at(SOFT, f), at(TONE, f), at(CRACK, f); m &= v * .62 + (s - .5) * .5 + (n - .5) * .2 < .60
    f.put(m, PITCH); f.put(m & (tone > .4), INK); f.put(m & (tone > .66), PLATE); f.put(m & (tone > .86), FACET); f.put(m & (crack < .6), DIM); f.put(m & (crack < .6) & (v > .5), SMOKE)
    f.put(m & (v < .15), DIM); f.put(m & (v < .095), COLD); f.put(m & (v < .045), PALE); f.put(m & (v < .20) & (np.abs(np.nan_to_num(U) - glint) < .035), PALE)


def still_bits(f: Frame, k: int, c, n, q, spread: float = 1.0, hot: float = 0.0) -> None:
    for a, b, z, an in bits(k):
        p = c + q * a * (.75 + .25 * spread) + n * b * spread + np.array(O)
        if z < 1.4: f.disc(*p, .75, COLD if hot <= 0 else GOLD)
        else: f.shard(*p, an, z, INK, FACET, COLD if hot <= 0 else FIRE)


def lay(k: int) -> None:
    fr = []
    for i in range(27):
        t = i / 60; f = Frame(W, H); P, c, n, q = blade_of(k, t, grow=out3((t + .012) / .07)); U, V = surf(f, P, 420, 60); s = out3(t / .16); still_bits(f, k, c, n, q, s, 1 - t / .14)
        if t < .17: char(f, V * .62, .02, heat=1.5 - 6 * t, rim=1.5 - 4 * t)
        else: cold(f, U, V, 1.2 - (t - .17) * 5)
        fr.append(f)
    save(OUT, "frost_lay_%d" % k, fr, O)


def hang(k: int) -> None:
    fr = []
    for i in range(24): f = Frame(W, H); P, c, n, q = blade_of(k, 0); U, V = surf(f, P, 420, 60); still_bits(f, k, c, n, q); cold(f, U, V, -.4 + i / 24 * 2.4); fr.append(f)
    save(OUT, "frost_hang_%d" % k, fr, O, loop=True, fps=20)


def fly(k: int) -> None:
    """-.24: it shivers and catches; -.09: gone; 0: through his chest; then it breaks on the stones (4) or on nothing."""
    r = np.random.default_rng(60 + k); fr = []; _, n, _, bow, _ = CUT[k]; n = np.array(n) / np.hypot(*n); D = float(np.dot(CH - np.array(CUT[k][0]), n)) - bow; q = np.array([-n[1], n[0]]); end = D + (30 if k < 4 else 27)
    ch = [(r.uniform(-1, 1) * CUT[k][2] * .8, r.uniform(-30, 150), r.uniform(-70, 70), r.uniform(1.0, 3.8), r.uniform(0, 6), r.uniform(.25, .6)) for _ in range(26 if k < 4 else 48)]
    for i in range(44 if k < 4 else 56):
        t = -.24 + i / 60; f = Frame(W, H); u = clamp((t + .10) / .10); go = -5 * out3((t + .24) / .12) * (1 - u) + D * u ** 2.0 if t < 0 else D + (end - D) * out3(t / .07); shiver = (r.uniform(-.9, .9), r.uniform(-.9, .9)) if t < -.10 else (0, 0)
        for j, (back, thin) in enumerate(((.034, .5), (.017, .75))):      # it is so fast that it is seen three times
            tt = t - back; uu = clamp((tt + .10) / .10); g = D * uu ** 2.0 if tt < 0 else D + (end - D) * out3(tt / .07)
            if t > -.08 and t < .09: P, *_ = blade_of(k, t, g, wide=thin); U, V = surf(f, P, 420, 50); char(f, V * .8, .42 - .16 * j, heat=.8, rim=.5)
        P, c, m, _ = blade_of(k, t, go, wide=1 + .5 * u * (t < .06)); U, V = surf(f, lambda a, b: tuple(z + s for z, s in zip(P(a, b), shiver)), 420, 70)
        char(f, V * .62, .02 if t < .05 else .02 + 1.1 * (t - .05) / .32, heat=.4 + 1.2 * clamp((t + .24) / .12), rim=.4 + 1.1 * clamp((t + .24) / .12), wear=None if t < .05 else np.nan_to_num(.35 * np.abs(U - .5) * 2 * clamp((t - .05) / .2)))
        base = np.array(CUT[k][0], float) + n * end
        for a, va, vq, z, an, life in ch:
            e = (t - .015) / life
            if 0 < e < 1: s = e * life; p = base + q * (a + vq * s) + n * (bow + va * s * .55) + (0, 150 * s * s); chip(f, p[0] + O[0], min(p[1], 1) + O[1], an + 9 * s, z * (1 - .5 * e), 1.15 - 1.5 * e)
        if k == 4 and t > .03:      # it stands in the floor: the stones run open to both sides
            s = t - .03
            for x, l, dy in ((-52, 1, 3), (-30, .8, 6), (30, .8, 6), (54, 1, 3), (8, .5, 8)):
                g = out3(s / .07); z = 1 - clamp((s - .28) / .3); f.line(O[0], O[1] - 1, O[0] + x * l * g, O[1] + dy * g, 5.0 * z, .8, INK); f.line(O[0], O[1] - 2, O[0] + x * l * g, O[1] + dy * g - 1, 2.0 * z, .4, FIRE if s < .15 else RED)
        fr.append(f)
    save(OUT, "frost_fly_%d" % k, fr, O)


def gash(k: int) -> None:
    a, c, w, pull = {1: ((4, -26), (-4, 24), 6.5, (-150, -10)), 2: ((-6, -24), (5, 25), 6.5, (150, -10)), 3: ((-22, -18), (20, 17), 7.0, (-90, 120)), 4: ((-32, 3), (32, -3), 12.0, (10, 190))}[k]; wound(OUT, "frost_gash_%d" % k, a, c, w, 30 + k, pull, (120, 104) if k < 4 else (140, 130), .14 if k < 4 else .2)


if __name__ == "__main__":
    for n in sys.argv[3:]: globals()[n[:-1]](int(n[-1]))
