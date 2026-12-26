"""Tamp the Earth: the air behind each fist (tamp_fall_1, tamp_fall_2, on the enemy's ground point) and the grave beaten flat under the hero: the first blow presses its near half into the paving, the second
the whole of it (tamp_1_back / _front, tamp_2_back / _front, at the hero's place); tamp_hit on him. Usage: python -I tamp.py <rig.json> <vfx dir>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import gl_attacks as ga  # noqa: E402
import stone as st  # noqa: E402
from rigpath import RigPath  # noqa: E402

HIT_1, HIT_2, FALL = 1.42, ga.LEAD_2, 0.14


def fall(o, r) -> None:
    for i, (clip, name, hit, w) in enumerate((("atk_tamp_1", "fist_near", HIT_1, 7.5), ("atk_tamp_2", "fist_far", HIT_2, 8.5)), 1):
        s = st.Sheet(150, 150, 22, 60); st.sweep(s, lambda t, c=clip, n=name: tuple(a + b for a, b in zip(r.point(c, n, t), (105, 138))), hit - FALL, hit + 0.06, w); st.save(o, f"tamp_fall_{i}", s, (105, 138))


def pit(s, k: int, cx: int, cy: int, x0: float, x1: float, deep: float, light: float) -> None:
    """A slab of floor between x0 and x1 pressed `deep` px into the ground: its far wall in shadow, its near lip lit, the edge broken."""
    N = st.noise(s, 0, 7.0); v = s.y - cy; lean = v * 0.55; u = s.x - cx + lean; rag = np.floor(st.noise(s, 0, 2.0) * 2); chip = np.floor(np.abs(np.sin(np.floor((s.x + 3 * np.sin(s.x)) / 6) * 91.7)) * 2.6)      # the lip is broken in bites of a few px
    inside = (u > x0 + rag) & (u < x1 - rag) & (v > -6 - chip * 0.7) & (v < 8 - chip * 0.6); s.put(k, inside, st.DARK); s.put(k, inside & (N > 0.72), st.MID)
    s.put(k, inside & (v < -6 + deep), st.LINE); s.put(k, inside & (u < x0 + deep * 0.8 + rag), st.LINE); s.put(k, (np.abs(v - 8.5 + np.round(chip * 0.6)) < 0.6) & (u > x0) & (u < x1) & (N > 0.15), st.LIGHT)
    if light > 0: s.put(k, inside & (v >= -6 + deep) & (v < -5 + deep) & (N < 0.4 + light), st.NAME if light < 0.7 else st.GLOW)


def ground(o) -> None:
    for b in (1, 2):
        n = 48 if b == 1 else 66; q = np.random.default_rng(40 + b); cx, cy = 115, 74; big = 1.0 if b == 1 else 1.5; span = (-4, 32) if b == 1 else (-28, 32)
        s = st.Sheet(230, 100, n, 60)
        for k in range(n):
            t = k / 60; left = (n / 60 - t) / 0.24
            if left < 1 and int(left * 4) % 2 == 0: continue                      # it closes in two blinks of dust, not by fading
            pit(s, k, cx, cy, *span, 3.4 * big * min(1.0, (k + 1) / 3), max(0.0, 1.1 - t / 0.5))
            for i, c in enumerate([[(span[0] - 2, 0), (span[0] - 11, 2), (span[0] - 19, 0)], [(span[0] + 4, 9), (span[0] - 3, 13), (span[0] - 13, 14)], [(span[1] + 2, -4), (span[1] + 11, -6), (span[1] + 20, -5)], [(span[1] + 1, 6), (span[1] + 9, 10), (span[1] + 21, 10)]]): st.crack(s, k, [(cx + x, cy + y) for x, y in c], min(1.0, t / 0.08), max(0.0, 1.0 - t / 0.4))
        if b == 2: st.chips(s, [(0.0, cx + d, cy - 4, -90 + d * 0.5, v, r, 300 + i) for i, (d, v, r) in enumerate(((-44, 120, 1.5), (-28, 165, 2.0), (-10, 140, 1.3), (12, 175, 1.8), (30, 130, 2.2), (46, 150, 1.4)))], cy)      # the whole floor jumps: the loose stones hop straight up
        st.save(o, f"tamp_{b}_back", s, (cx, cy))
        s = st.Sheet(230, 100, n, 60); C = (span[0] + span[1]) // 2; R = np.linspace(-1, 1, 11 if b == 1 else 17)
        st.dust(s, [(0.0, cx + C + d * 18 * big, cy + 7, np.sign(d) * (30 + 40 * abs(d)) * big, 1 + 2.5 * q.random(), (3.6 + 3 * q.random()) * big ** 0.5, 0.3 + 0.25 * q.random()) for d in R], floor=cy + 13)      # pressed out flat along the floor
        st.chips(s, [(0.0, cx + C + d, cy + 6, a, v * big ** 0.5, r, 330 + i + 20 * b) for i, (d, a, v, r) in enumerate(((-14, -152, 150, 1.9), (-8, -128, 130, 1.4), (10, -48, 140, 1.7), (16, -26, 150, 1.3)))], cy + 11); st.save(o, f"tamp_{b}_front", s, (cx, cy))


def struck(o) -> None:
    """Driven into him: a flat fan of broken stone to the left, away from the fist."""
    n = 24; s = st.Sheet(130, 90, n, 60); cx, cy = 78, 40; q = np.random.default_rng(5); A = np.arctan2(s.y - cy, cx - s.x); R = np.hypot(s.x - cx, s.y - cy); an = np.array([-0.85, -0.42, -0.1, 0.24, 0.62, 1.05]); L = np.array([24, 40, 27, 44, 31, 25])
    for k in range(9):
        u = 1 - (1 - min(1, (k + 1) / 4)) ** 2; near = max(0.0, (k - 2) / 7)
        for a, l in zip(an, L):
            d = np.abs(A - a); w = 0.24 * (1 - np.clip(R / (l * u + 1e-3), 0, 1)); b = (d < w + 0.02) & (R < l * u) & (R > l * near)
            s.put(k, b, st.LINE); s.put(k, b & (d < w * 0.8), st.D2); s.put(k, b & (d < w * 0.55), st.PALE); s.put(k, b & (R < l * u * 0.5), st.WHITE if k < 4 else st.GLOW)
        if k < 4: s.put(k, R < 5.5 - k * 0.8, st.WHITE)
    st.chips(s, [(0.0, cx - 4, cy, a, v, r, 380 + i) for i, (a, v, r) in enumerate(((-165, 170, 2.1), (-140, 150, 1.6), (172, 150, 1.4), (-115, 120, 1.3), (155, 130, 1.8)))], 84, fade=0.15); st.save(o, "tamp_hit", s, (cx, cy))


if __name__ == "__main__": P = RigPath(sys.argv[1]); fall(sys.argv[2], P); ground(sys.argv[2]); struck(sys.argv[2])
