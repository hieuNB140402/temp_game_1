"""The well he climbs out of. Usage: python -I enter.py <rig.json> <vfx dir>.  home_well: standing there before he begins (a loop); home_back / home_front: behind and before him while he comes."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1] / "rig/tools")]
import fel  # noqa: E402
import wt_enter as we  # noqa: E402
from well import ROCK, stone, vein  # noqa: E402

FPS = 30
RX, RY = 30.0, 8.6
q = np.random.default_rng(21); A = [(math.tau * (i + 0.5) / 15 + q.normal() * 0.04, q.uniform(12, 15.5), q.uniform(13.0, 17.5), 300 + i) for i in range(15)]


def curb(back, front, k: int, cx, cy, up: float, light: float, clock: float) -> None:
    X, Y = back.x - cx, back.y - cy; e = np.hypot(X / RX, Y / RY); N = fel.noise(back.x * 0.2 + 5, back.y * 0.5 + 5); r = min(1.0, up * 1.3) * (1 + 0.1 * (N - 0.5)); on = e < r; back.put(k, on, (8, 12, 10)); wall = on & (e > r * 0.6) & (Y < 0); back.put(k, wall, ROCK[0]); back.put(k, wall & (N > 0.5), ROCK[1])
    if light > 0:
        lv = r * (0.35 + 0.55 * light); sw = np.sin(e * 9 - clock * math.tau + 4 * N); m = e < lv; back.put(k, m, fel.DEEP); back.put(k, m & (e < lv * 0.86), fel.DARK); back.put(k, m & (e < lv * 0.8) & (sw > 0.5 - 0.6 * light), fel.MID); back.put(k, m & (e < lv * 0.7) & (sw > 1.05 - 0.7 * light), fel.LIGHT)
    for a, w, h, sd in sorted(A, key=lambda a: math.sin(a[0])): far = math.sin(a) < 0; stone(back if far else front, k, cx + RX * 1.05 * math.cos(a), cy + RY * 1.05 * math.sin(a) + 2, w * (0.62 + 0.38 * abs(math.sin(a))), h * (0.9 if far else 0.72), sd, up, 1 if far else 0, light * (1.0 if far else 0.55))


def standing(o) -> None:
    n = 16; s = fel.Sheet(86, 44, n, 12)
    for k in range(n): curb(s, s, k, 43, 28, 1.0, 0.22 + 0.12 * math.sin(math.tau * k / n), k / n)
    fel.save(o, "home_well", s, (43, 28), True)


def coming(o) -> None:
    n = int(we.SECS * FPS); w, h = 150, 150; cx, cy = 75, 132; B, F = fel.Sheet(w, h, n, FPS), fel.Sheet(w, h, n, FPS); fb, ff = fel.Spray(w, h, n, 91), fel.Spray(w, h, n, 92); K = we.OUT * FPS
    for f, m in ((fb, 1.0), (ff, 0.35)):
        g = f.q
        for at, x0, c in ((we.CLAP_L, -24, 16), (we.CLAP_R, 24, 14), (we.AGAIN, 24, 22)):
            for _ in range(int(c * m) + 3): f.add(at * FPS + g.uniform(0, 1), cx + x0 + g.normal() * 3, cy - 6, g.normal() * 1.4, -g.uniform(1.0, 5.0), g.uniform(0.7, 1.9), g.uniform(6, 11))
        for _ in range(int(260 * m)): t = g.uniform(-1.5, 5); x = g.normal() * 11; f.add(K + t, cx + x, cy - 3 + g.normal() * 2, x * 0.10 + g.normal() * 0.7, -g.uniform(3.0, 13.5) * (1 - 0.02 * abs(x)) * (1 - 0.08 * max(0, t)), g.uniform(0.7, 2.3), g.uniform(7, 15))
        for _ in range(int(40 * m)): x = g.uniform(-26, 26); f.add(g.uniform(0, K), cx + x, cy + g.normal() * 3, 0, -g.uniform(0.3, 1.6), g.uniform(0.6, 1.5), g.uniform(4, 8))
    Fb, Ff = (f.film(0.55, 0.96, 1.1, 1.35, floor=cy + 6) for f in (fb, ff))
    for k in range(n):
        t = k / FPS; sink = max(0.0, min(1.0, (t - we.OUT - 0.18) / 0.33)) ** 1.7; light = 0.25 + 0.75 * min(1, t / 0.9); light *= 1 - max(0.0, min(1.0, (t - we.OUT - 0.12) / 0.25)); curb(B, F, k, cx, cy, 1 - sink, light, t * 2.2) if sink < 0.97 else None
        B.heat(k, vein(B, Fb[k], k), (0.18, 0.55, 1.4, 2.8, 4.8)); F.heat(k, vein(F, Ff[k], k), (0.2, 0.55, 1.3, 2.6, 4.6))
        if 0.44 < t < 0.8:                                                     # crumbs of the curb break off under his hands
            for x0 in (-27, 27):
                if q.random() < 0.8: u = q.uniform(0, 1); F.dot(k, cx + x0 + q.normal() * 3, cy - 6 + 10 * u, ROCK[int(q.integers(2, 5))])
        if we.OUT + 0.2 < t < we.OUT + 0.5:
            for _ in range(9): a = q.uniform(0, math.tau); (F if math.sin(a) > 0 else B).dot(k, cx + (RX + q.uniform(0, 8)) * math.cos(a), cy + RY * 1.1 * math.sin(a) - q.uniform(0, 5), ROCK[int(q.integers(2, 5))])
    fel.save(o, "home_back", B, (cx, cy)); fel.save(o, "home_front", F, (cx, cy))


if __name__ == "__main__": standing(sys.argv[2]); coming(sys.argv[2])
