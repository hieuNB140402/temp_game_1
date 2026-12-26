"""The effects of A Sip on the hero's pixel (4.96 pt). They follow the rig's own hand. Usage: python -I sip.py <rig.json> <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1] / "rig/tools")]
import fel  # noqa: E402
import wt_attacks as wa  # noqa: E402
from rigpath import RigPath  # noqa: E402
from states_fx import drops  # noqa: E402

K = 3.31 / 4.96
FPS = 30
HEAT = (0.12, 0.26, 0.44, 0.66, 0.88)


def hand(rp, clip: str, t: float, reach: float) -> tuple:
    """his palm from the hero's ground point, in cells"""
    x, y = rp.point(clip, "palm", t); return x * K + reach / 4.96, y * K


# the heart of the fire is veined, not a white blot
def vein(s, H, k: int): return H * (0.45 + 1.1 * fel.noise(s.x * 0.21 + 0.5 * k, s.y * 0.3 + 11))


def skim(rp, o) -> None:
    """Coming in, the burning hand trails over the stones: a low line of fire is drawn after it and dies from its far end (from -0.42 s; the hero's ground point)."""
    n = 22; w, h = 96, 34; s = fel.Sheet(w, h, n, FPS); cx, cy = 8, 28; way = wa.WAY_1; gap = 561.6
    def base(t):
        a = way[0]
        for b in way[1:]:
            if t <= b[0]: u = max(0, (t - a[0]) / (b[0] - a[0])); return gap + (wa.REACH_1 - gap) * (a[1] + (b[1] - a[1]) * u)
            a = b
        return wa.REACH_1
    pos = [base(-0.42 + k / FPS) / 4.96 + rp.point("atk_sip_1", "palm", wa.START_1 - 0.42 + k / FPS)[0] * K + cx for k in range(n)]
    f = fel.Spray(w, h, n, 17); q = f.q
    for k in range(6, 13):                                              # the hand is on the stones only in the last sinking
        a, b = pos[k - 1], pos[k]
        for _ in range(int(3 + abs(a - b) * 2.0)): u = q.random(); f.add(k - 1 + u, a + (b - a) * u + q.normal() * 0.8, cy - q.exponential(0.9), (b - a) * q.uniform(0.0, 0.35), -q.uniform(0.0, 1.5) ** 2 * 0.7, q.uniform(0.7, 1.8), q.uniform(4, 13))
    F = f.film(0.02, 0.86, 0.9, 2.2, lift=0.10, floor=cy)
    for k in range(n): s.heat(k, vein(s, F[k], k), (0.18, 0.5, 1.0, 1.9, 3.4))
    fel.save(o, "sip_skim", s, (cx, cy))


def ribbon(rp, o) -> None:
    """The scoop: the water is torn up off the floor after the hand, streams off its fingers, breaks into tongues and falls back (from -0.1 s; the hero's ground point)."""
    n = 22; w, h = 104, 124; s = fel.Sheet(w, h, n, FPS); cx, cy = 40, 112; f = fel.Spray(w, h, n, 7); q = f.q; T0 = -0.1; P = lambda t: hand(rp, "atk_sip_1", wa.START_1 + t, wa.REACH_1)
    for i in range(110):
        g = i / 110; t = T0 + g * 0.19; (x0, y0), (x1, y1) = P(t - 0.012), P(t + 0.012); vx, vy = (x1 - x0) / 0.024 / FPS, (y1 - y0) / 0.024 / FPS; sp = max(1e-6, math.hypot(vx, vy)); v = min(1.0, 6.0 / sp); x, y = P(t); tx, ty = vx / sp, vy / sp
        for _ in range(4):
            off = q.exponential(3.4); lane = float(fel.noise(np.array(off * 0.9 + 5), np.array(g * 3.0 + 9)))                       # lanes: the sheet is torn lengthwise, thick at its outer edge
            if lane < 0.40 and off > 1.2: continue
            off -= 2.5; f.add((t - T0) * FPS + 0.10 * max(0, off), x + cx - ty * off + q.normal() * 0.5, y + cy + tx * off + q.normal() * 0.5, vx * v * q.uniform(0.25, 0.9), vy * v * q.uniform(0.25, 0.9), q.uniform(0.7, 1.9) * (0.75 + 0.5 * math.sin(math.pi * g)), q.uniform(6, 16) * (0.6 + 0.5 * lane))
    F = f.film(0.22, 0.90, 1.5, 3.2, floor=cy + 1)
    for k in range(n): s.heat(k, vein(s, F[k], k), (0.16, 0.5, 1.2, 2.5, 4.4))
    fel.save(o, "sip_rise", s, (cx, cy))


def splash(o) -> None:
    """It strikes him under the chin: the water leaps up his front, over his shoulder and away behind him (the hero's chest)."""
    n = 18; w, h = 112, 112; s = fel.Sheet(w, h, n, FPS); cx, cy = 62, 72; f = fel.Spray(w, h, n, 13); q = f.q
    for jet, (a0, v0, m) in enumerate(((-98, 7.6, 34), (-124, 6.4, 26), (-150, 5.0, 18), (-66, 4.6, 16), (-172, 3.4, 10))):
        for i in range(m): a = math.radians(a0 + q.normal() * 7); v = v0 * q.uniform(0.25, 1.0); f.add(q.uniform(0, 1.6), cx + q.normal() * 2, cy + q.normal() * 3, v * math.cos(a), v * math.sin(a), q.uniform(1.2, 3.4), q.uniform(8, 17))
    F = f.film(0.36, 0.93, 0.8, 1.7)
    for k in range(n): s.heat(k, vein(s, F[k], k), (0.14, 0.4, 0.95, 2.1, 4.6))
    fel.save(o, "sip_hit", s, (cx, cy))


def draw_in(rp, o) -> None:
    """Before the palm is driven out the light runs together in it (from -0.36 s; his palm as it is held then)."""
    n = 11; s = fel.Sheet(64, 64, n, FPS); c = (32, 32); q = np.random.default_rng(2)
    for _ in range(30):
        a, r, b, w = q.uniform(0, math.tau), q.uniform(14, 30), q.uniform(0, 4), q.uniform(0.5, 1.4)
        for k in range(n):
            for j in range(7):
                v = (k - b - j * 0.28) / 5.5
                if 0 <= v <= 1: e = v ** 2.2; g = a + w * e; s.dot(k, c[0] + r * (1 - e) * math.cos(g), c[1] + r * (1 - e) * math.sin(g) * 0.85, fel.HOT if j < 1 else fel.LIGHT if j < 3 else fel.MID if j < 5 else fel.DARK)
    fel.save(o, "sip_draw", s, c)


def burst(rp, o) -> None:
    """The open palm is driven at his breast and the fire goes through him: it is squeezed flat in the hand, bursts between the fingers, and rolls out behind the hero in torn tongues that curl up
    and go dark (the hero's ground point). `back` lies behind him, `front` is the little that passes before him."""
    n = 28; w, h = 156, 124; x, y = hand(rp, "atk_sip_2", wa.LEAD_1 + 0.02, wa.REACH_1); cx, cy = 116, 106; px, py = cx + x, cy + y; q = None
    for name, seed, share in (("sip_back", 23, 1.0), ("sip_front", 24, 0.26)):
        s = fel.Sheet(w, h, n, FPS); f = fel.Spray(w, h, n, seed); q = f.q
        for a0, v0, m in ((180, 11.5, 90), (194, 10.0, 60), (167, 9.0, 55), (212, 7.5, 34), (150, 5.5, 26), (238, 4.6, 16), (120, 3.4, 12)):
            for i in range(int(m * share)): a = math.radians(a0 + q.normal() * 6); v = v0 * q.uniform(0.2, 1.0); f.add(q.uniform(0, 4.5), px + q.normal() * 1.5, py + q.normal() * 2.5, v * math.cos(a), v * math.sin(a), q.uniform(1.4, 4.4) * (1 if share == 1 else 0.7), q.uniform(9, 24))
        for i in range(18): a = q.uniform(0, math.tau); f.add(0, px + q.normal(), py + q.normal() * 2, 1.7 * math.cos(a), 2.6 * math.sin(a), q.uniform(2.0, 4.2), q.uniform(3, 6), 1.5)
        F = f.film(-0.03, 0.865, 1.7, 1.7, lift=0.36)
        for k in range(n): s.heat(k, vein(s, F[k], k), (0.16, 0.6, 1.7, 4.2, 8.5))
        fel.save(o, name, s, (cx, cy))


if __name__ == "__main__":
    R, O = RigPath(sys.argv[1]), sys.argv[2]; skim(R, O); ribbon(R, O); splash(O); draw_in(R, O); burst(R, O)
