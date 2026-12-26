"""The Gravelayer's effects in his states (played on the rig by its loops). Usage: python -I states_fx.py <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import stone as st  # noqa: E402


def struck(o) -> None:
    s = st.Sheet(140, 92, 45, 60); q = np.random.default_rng(3); st.dust(s, [(0.0, 44, 36, -4, 3, 7, 0.26), (0.02, 48, 32, 10, 5, 6, 0.3)])
    st.chips(s, [(0.0, 46 + q.uniform(-4, 4), 34 + q.uniform(-5, 5), an, v, r, i) for i, (an, v, r) in enumerate(((-28, 120, 2.6), (-52, 135, 2.0), (-8, 105, 1.6), (-74, 120, 1.3), (-120, 80, 1.5), (-40, 90, 1.1), (-15, 150, 1.0), (-95, 110, 0.9)))], 83); st.save(o, "stone_chips", s, (44, 36))


def fist(o) -> None:
    s = st.Sheet(110, 44, 42, 60); q = np.random.default_rng(4); st.dust(s, [(abs(d) * 0.012, 55 + d * 3.2, 35, d * 7.5, 2 + 6 * q.random(), 5 + 4 * q.random(), 0.42 + 0.26 * q.random()) for d in np.linspace(-3.4, 3.4, 11)], floor=38)
    st.chips(s, [(0.0, 55 + d, 34, a, v, r, 40 + i) for i, (d, a, v, r) in enumerate(((-6, -140, 95, 2.0), (-2, -112, 110, 1.4), (4, -62, 105, 1.7), (7, -38, 90, 1.2), (0, -88, 90, 1.0)))], 38); st.save(o, "fist_dust", s, (55, 33))


def grit(o) -> None:
    """What runs out of his joints while the names are dark: thin threads of sand from the neck, the shoulder and the waist (2.4 s loop)."""
    n = 72; s = st.Sheet(70, 56, n, 30); T = n / 30
    for x, y, f, c in ((18, 8, 34, 0.1), (29, 16, 32, 0.9), (52, 10, 38, 1.6), (40, 24, 26, 0.5)):
        for i in range(9):
            b = c + i * 0.055 + 0.02 * ((i * 7) % 5)
            for k in range(n):
                a = (k / 30 - b) % T; yy = y + 14 * a + 150 * a * a
                if yy < y + f and a < 0.8: s.dot(k, x + (i * 5 % 3) - 1, yy, (st.LIGHT, st.D2, st.D3)[i % 3], 1, 2 if a > 0.18 else 1)
                elif a < 0.75: s.dot(k, x + ((i * 5) % 7) - 3, y + f + 1, st.D2)
    st.save(o, "grit", s, (34, 18), True)


def names(o) -> None:
    """Every name leaves the stone it was cut in, turns over once in the air as a scrap of light, and goes up into the dark (1.4 s)."""
    n = 82; s = st.Sheet(130, 150, n, 60); start = [(27, 62, 0.0), (47, 66, 0.12), (61, 65, 0.2), (78, 54, 0.3), (87, 72, 0.4), (54, 46, 0.52), (30, 74, 0.6), (66, 70, 0.7), (82, 60, 0.78), (44, 58, 0.86)]
    for i, (x, y, b) in enumerate(start):
        y += 20; b *= 0.42
        g = st.RUNES[i % 6]; ph = i * 1.7
        for k in range(n):
            a = k / 60 - b
            if not 0 <= a < 1.0: continue
            e = a * a * 0.55 + a * 0.45; X = x + 5 * math.sin(a * 3.4 + ph) * a; Y = y - 50 * e; show = 1.0 if a < 0.55 else 1 - (a - 0.55) / 0.45
            for j, (dl, c) in enumerate(((0.16, st.DEEP), (0.08, st.NAME))):
                if a > dl: aa = a - dl; ee = aa * aa * 0.55 + aa * 0.45; st.glyph(s, k, g, x + 5 * math.sin(aa * 3.4 + ph) * aa, y - 50 * ee, c, show * 0.45)
            st.glyph(s, k, g, X, Y, st.WHITE if a < 0.1 else st.GLOW if a < 0.6 else st.NAME, show)
    st.save(o, "names_leave", s, (55, 138))


def heap(o) -> None:
    s = st.Sheet(200, 52, 57, 60); q = np.random.default_rng(9); st.dust(s, [(abs(d) * 0.018, 100 + d * 5.5, 44, d * 6.0, 1 + 5 * q.random(), 5 + 3.5 * q.random(), 0.55 + 0.35 * q.random()) for d in np.linspace(-6, 6, 19)], floor=48)
    st.chips(s, [(0.02 * (i % 3), 100 + d, 40, a, v, r, 70 + i) for i, (d, a, v, r) in enumerate(((-22, -150, 90, 2.2), (-14, -120, 105, 1.5), (18, -52, 100, 2.0), (26, -28, 95, 1.6), (4, -80, 95, 1.2), (-30, -160, 80, 1.1)))], 48); st.save(o, "heap_dust", s, (100, 45))


if __name__ == "__main__":
    for f in (struck, fist, grit, names, heap): f(sys.argv[1])
