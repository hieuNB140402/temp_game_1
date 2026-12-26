"""Lay to Rest: the air the fists tear (rest_fall, on the enemy's ground point), the floor that breaks under the hero like the edge of an open grave (rest_back, rest_front, at the hero's place), the blow on
him (rest_hit). Usage: python -I rest.py <rig.json> <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import stone as st  # noqa: E402
from rigpath import RigPath  # noqa: E402

HIT = 1.6                       # the blow in the clip
FALL = 0.16                     # the sheet begins so long before it


def fall(o, r) -> None:
    s = st.Sheet(140, 150, 24, 60)
    for name, w in (("fist_near", 7.5), ("fist_far", 7.0)): st.sweep(s, lambda t, n=name: tuple(a + b for a, b in zip(r.point("atk_rest_1", n, t), (95, 138))), HIT - FALL, HIT + 0.07, w)
    st.save(o, "rest_fall", s, (95, 138))


CRACKS = [[(0, 0), (-9, 2), (-17, 0), (-27, 4), (-38, 3)], [(0, 0), (8, 3), (18, 2), (27, 6), (40, 5)], [(-6, 1), (-12, 6), (-22, 9), (-26, 12)], [(6, 2), (11, 7), (22, 11)], [(-4, -1), (-14, -4), (-25, -4), (-33, -7)], [(5, -1), (15, -5), (27, -5), (36, -8)]]
SLABS = {"back": [(-24, -4, 9, 13, -20, 0.0), (-9, -6, 11, 18, -7, 0.015), (8, -6, 10, 16, 8, 0.02), (23, -4, 9, 12, 21, 0.03)], "front": [(-30, 7, 8, 7, -30, 0.02), (31, 8, 8, 8, 28, 0.035), (-12, 11, 7, 5, -14, 0.04)]}


def ground(o) -> None:
    n = 66; q = np.random.default_rng(21); cx, cy = 115, 74
    for side in ("back", "front"):
        s = st.Sheet(230, 100, n, 60)
        if side == "back":
            for k in range(n):
                t = k / 60; gone = max(0.0, (t - 0.72) / 0.34)
                for i, c in enumerate(CRACKS):
                    if gone < 1 - i * 0.07: st.crack(s, k, [(cx + x, cy + y) for x, y in c], min(1.0, t / 0.09), max(0.0, 1.15 - t / 0.62))
        for k in range(n):
            t = k / 60
            for i, (x, y, w, h, lean, b) in enumerate(SLABS[side]):
                a = t - b
                if a < 0: continue
                rise = 1 - math.exp(-a * 34) if a < 0.34 else max(0.0, 1 - ((a - 0.34) / 0.3) ** 2)      # up at one stroke, and it sinks back
                if rise > 0.08: st.slab(s, k, cx + x, cy + y, w, h * rise, lean * (0.6 + 0.4 * rise), i == 1)
        P = [(abs(d) * 0.014, cx + d * 5, cy + (7 if side == "front" else -2), d * 6.5, 2 + 6 * q.random(), 5 + 4 * q.random(), 0.45 + 0.3 * q.random()) for d in np.linspace(-6, 6, 15 if side == "front" else 11)]
        st.dust(s, P, floor=cy + (14 if side == "front" else 6))
        B = [(0.0, cx + d, cy + 4, a, v, r_, 90 + i + (50 if side == "back" else 0)) for i, (d, a, v, r_) in enumerate(((-14, -128, 175, 2.4), (-5, -104, 200, 1.7), (7, -76, 190, 2.1), (16, -50, 170, 1.8), (-20, -150, 130, 1.3), (22, -34, 130, 1.4), (1, -92, 150, 1.0)))]
        st.chips(s, B[:4] if side == "back" else B[2:], cy + 10); st.save(o, "rest_" + side, s, (cx, cy))


def landing(o) -> None:
    """Where he comes down: the paving gives under both feet and the dust is pressed out to the sides."""
    n = 54; s = st.Sheet(210, 62, n, 60); q = np.random.default_rng(33); cx, cy = 105, 50
    for k in range(n):
        t = k / 60
        for i, c in enumerate([[(-12, 0), (-20, 2), (-29, 1), (-36, 3)], [(-10, 1), (-8, 5), (-14, 8)], [(12, 1), (21, 3), (31, 2)], [(13, 1), (17, 6), (26, 8)], [(-8, 0), (0, 2), (9, 0)]]):
            if t < 0.62 + i * 0.04: st.crack(s, k, [(cx + x, cy + y) for x, y in c], min(1.0, t / 0.07), 0.0)
    st.dust(s, [(abs(d) * 0.01, cx + d * 5.5, cy - 1, d * 9.5, 1 + 4 * q.random(), 4.5 + 3.5 * q.random(), 0.4 + 0.3 * q.random()) for d in np.linspace(-5, 5, 17)], floor=cy + 5)
    st.chips(s, [(0.0, cx + d, cy, a, v, r, 200 + i) for i, (d, a, v, r) in enumerate(((-20, -140, 140, 2.0), (-14, -112, 150, 1.4), (18, -48, 145, 1.9), (24, -30, 120, 1.3), (12, -70, 160, 1.1), (-26, -155, 110, 1.2)))], cy + 5); st.save(o, "land", s, (cx, cy))


def struck(o) -> None:
    """Pressed down: broken stone bursts off him to both sides and a name burns on him for a moment."""
    n = 30; s = st.Sheet(150, 100, n, 60); cx, cy = 75, 36
    q = np.random.default_rng(12); an = np.sort(np.linspace(0, 6.283, 17, endpoint=False) + q.uniform(-0.12, 0.12, 17)); lo = q.uniform(6, 9, 17); hi = q.uniform(13, 21, 17) * (1.15 + 0.55 * np.abs(np.cos(an))) * np.where(np.sin(an) < -0.3, 0.55, 1.0); A = np.arctan2(s.y - cy, s.x - cx) % 6.283; R = np.hypot(s.x - cx, s.y - cy); N = st.noise(s, 0, 5.0)
    j = np.searchsorted(an, A) % 17; prev = (j - 1) % 17; gap = (an[j] - an[prev]) % 6.283; f = ((A - an[prev]) % 6.283) / np.maximum(gap, 1e-3); edge = np.where(f < 0.5, hi[prev] + (lo[prev] - hi[prev]) * f * 2, lo[prev] + (hi[j] - lo[prev]) * (f * 2 - 1))      # a torn star, wide and pressed flat from above
    for k in range(11):
        t = k / 60; u = 1 - (1 - min(1, (k + 1) / 4)) ** 2; hole = max(0.0, (t - 0.05) / 0.12); body = (R < edge * u) & (R > edge * u * hole * (0.75 + N * 0.5))
        for m, col in ((1.0, st.LINE), (0.9, st.D2), (0.72, st.LIGHT), (0.5, st.WHITE if k < 4 else st.PALE)): s.put(k, body & (R < edge * u * m), col)
    st.chips(s, [(0.0, cx + d, cy, a, v, r, 120 + i) for i, (d, a, v, r) in enumerate(((-6, -160, 150, 2.2), (6, -20, 150, 2.2), (-3, -120, 130, 1.5), (4, -60, 135, 1.6), (-8, 170, 120, 1.3), (8, 8, 125, 1.2)))], 86, fade=0.2)
    big = [[int(b) for b in row for _ in (0, 1)] for row in st.RUNES[1] for _ in (0, 1)]
    for k in range(3, 26):
        c = st.WHITE if k < 7 else st.GLOW if k < 14 else st.NAME if k < 20 else st.DEEP
        for j, row in enumerate(big):
            for i, b in enumerate(row):
                if b and ((i * 7 + j * 11) % 13) / 13 < 1.2 - max(0, k - 14) / 11: s.dot(k, cx - 4 + i, cy - 5 + j, c)
    st.save(o, "rest_hit", s, (cx, cy))


if __name__ == "__main__": R = RigPath(sys.argv[1]); fall(sys.argv[2], R); ground(sys.argv[2]); struck(sys.argv[2]); landing(sys.argv[2])
