"""His entrance: the cairn that lies in his place until he begins (cairn, drawn from the rig's first frame of `enter`, with a headstone behind it), that headstone thrown over and broken as he rises
(cairn_stone, behind him), and the earth that runs off him (cairn_dust, in front). Usage: python -I cairn.py <rig.json> <vfx dir>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pose  # noqa: E402
import stone as st  # noqa: E402
from headstone import grave  # noqa: E402

C = (85, 137)                   # his ground point on the rig's own grid
STONE = (26, -20, 9.0)          # the headstone's middle, off the ground point, and its lean


def soil(s, k: int, cx: float, cy: float, share: float = 1.0) -> None:
    """The low bank of earth the cairn sits in."""
    N = np.abs(np.sin(np.floor((s.x - cx) / 2) * 12.9898 + np.floor((s.y - cy) / 1.5) * 78.233 + 6) * 43758.5453) % 1; X = (s.x - cx) / 44; h = 5.5 * np.maximum(0, 1 - X * X) * share + N * 1.6 - 0.8; m = (np.abs(X) < 1) & (s.y > cy - h) & (s.y < cy + 1.5 + N); s.put(k, m, st.D1); s.put(k, m & (N > 0.55), st.DARK); s.put(k, m & (s.y < cy - h + 1.2), st.D2); s.put(k, m & (N < 0.07) & (X < 0.3), st.LEAF)


def still(o) -> None:
    s = st.Sheet(170, 170, 1, 60); grave(s, 0, C[0] + STONE[0], C[1] + STONE[1], STONE[2], 0, floor=C[1]); a = pose.draw("enter", 0.0); m = a[..., 3] > 0; s.f[0][m] = a[m]; soil(s, 0, C[0] + 1, C[1] + 1); st.save(o, "cairn", s, C, True)


def thrown(o) -> None:
    n = 66; s = st.Sheet(190, 120, n, 60); cx, cy = 85, 100; T0, T1 = 0.24, 0.5; x0, y0, a0 = cx + STONE[0], cy + STONE[1], STONE[2]
    for k in range(n):
        t = k / 60
        if t < T0: grave(s, k, x0 + (k // 2 % 2 if t > 0.05 else 0), y0, a0, 0 if t < 0.07 else 1, floor=cy)
        elif t < T1: u = t - T0; grave(s, k, x0 + 95 * u, y0 - 60 * u + 330 * u * u, a0 + 300 * u, 1)
    x = x0 + 95 * (T1 - T0); q = np.random.default_rng(71)
    st.dust(s, [(T1, x + d * 4, cy + 1, d * 9 + 8, 3 + 5 * q.random(), 4.5 + 2.5 * q.random(), 0.4) for d in np.linspace(-3, 3, 7)], floor=cy + 5); st.chips(s, [(T1, x + d, cy - 8, a, v, z, 620 + i) for i, (d, a, v, z) in enumerate(((-6, -130, 90, 4.2), (4, -60, 110, 4.4), (0, -95, 130, 3.0), (7, -30, 120, 2.6), (-3, -150, 80, 1.8)))], cy + 3); st.save(o, "cairn_stone", s, (cx, cy))


def dust(o) -> None:
    n = 78; s = st.Sheet(200, 90, n, 60); cx, cy = 100, 72; q = np.random.default_rng(72)
    for k in range(20): soil(s, k, cx + 1, cy + 1, 1.0 if k < 9 else max(0.1, 1 - (k - 8) / 11))
    P = [(0.26 + abs(d) * 0.012, cx + d * 5.5, cy, d * 6.5, 3 + 7 * q.random(), 4.5 + 3.5 * q.random(), 0.42 + 0.25 * q.random()) for d in np.linspace(-6, 6, 15)] + [(0.98 + abs(d) * 0.01, cx + d * 7, cy + 1, d * 8, 2 + 3 * q.random(), 3.5 + 2 * q.random(), 0.28) for d in np.linspace(-3, 3, 7)]
    st.dust(s, P, floor=cy + 5); st.chips(s, [(b, cx + d, cy - 3, a, v, z, 640 + i) for i, (b, d, a, v, z) in enumerate(((0.26, -30, -130, 110, 1.8), (0.28, 24, -52, 120, 1.6), (0.3, -8, -98, 130, 1.2), (0.32, 12, -75, 125, 2.0), (0.4, -20, -115, 100, 1.4), (0.4, 32, -40, 105, 1.3)))], cy + 4); st.save(o, "cairn_dust", s, (cx, cy))


if __name__ == "__main__": pose.use(Path(sys.argv[1]).parent); O = Path(sys.argv[2]); still(O); thrown(O); dust(O)
