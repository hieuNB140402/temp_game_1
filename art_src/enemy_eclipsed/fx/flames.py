"""The two fires that never go out, one cell = one art px (rig loops): python -I flames.py <out dir>   (out: assets/sprites/vfx/enemy_eclipsed_knight)
  corona      the fire around the eclipse: a low restless edge and a dozen long tongues that grow, curl and tear off (pivot = the centre of the sun; drawn behind him)
  blade_fire  the fire on the greatsword as drawn, point down-left: it licks up off the upper edge, tallest a third from the point (pivot = the fist)
Drawn at 15 pictures a second as pixel fire is, in the owner's own reds."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402

RAMP = np.array([(96, 10, 22), (150, 14, 26), (196, 26, 26), (230, 60, 28), (255, 118, 48), (255, 186, 104)], float)


class F:
    def __init__(self, a): self.a = a


def paint(v: np.ndarray) -> F:
    k = np.clip(np.floor(v), 0, 5).astype(int); a = np.zeros((*v.shape, 4), np.uint8); a[..., :3] = RAMP[k]; a[..., 3] = (v > 0) * 255; a[v <= 0] = 0; return F(a)


def tongue(v: np.ndarray, x: float, y: float, ang: float, length: float, wide: float, t: float, ph: float, hot: float, lift: float = 0.0, start: float = 0.0, curl: float = 1.0) -> None:
    """One lick of fire: rooted at (x, y), leaving along ang (rad), it thins to a single cell, sways as a wave runs up it and hooks at the end. start 0..1: burnt away from the root."""
    H, W = v.shape; px, py, a = x, y, ang; n = int(length * 4)
    for k in range(n):
        f = k / max(1, n); a = ang + curl * (0.55 * math.sin(f * 4.2 - t + ph) * (0.25 + f) + 0.9 * f * f * math.sin(ph * 5.1)); px += 0.25 * math.cos(a); py += 0.25 * math.sin(a) - 0.25 * lift * f
        if f < start: continue
        w = max(0.36, wide * (1 - f) ** 1.25); val = hot * (1 - f) ** 1.1 + 0.55 - 1.2 * start
        for yy in range(int(py - w - 0.5), int(py + w + 0.5) + 1):
            for xx in range(int(px - w - 0.5), int(px + w + 0.5) + 1):
                if 0 <= xx < W and 0 <= yy < H and (xx == int(px) and yy == int(py) or math.hypot(xx + 0.5 - px, yy + 0.5 - py) <= w): v[yy, xx] = max(v[yy, xx], max(0.3, val - math.hypot(xx + 0.5 - px, yy + 0.5 - py) * 0.7))


def corona(out: Path, n: int = 48, low: bool = False) -> None:
    S = 84; c = S / 2; yy, xx = np.mgrid[0:S, 0:S]; dx, dy = xx + 0.5 - c, yy + 0.5 - c; r, th = np.hypot(dx, dy), np.arctan2(dy, dx); rng = np.random.default_rng(4); fr = []
    licks = [(-math.pi + (i + rng.uniform(-.3, .3)) * 2 * math.pi / 19, rng.uniform(7, 17) if i % 2 else rng.uniform(4, 8), rng.uniform(0, 1), rng.uniform(0, 6)) for i in range(19)]
    if low: licks = [(q, L * 0.42, ph, seed) for q, L, ph, seed in licks[::2]]   # the stunned sun: the ring barely burns
    for i in range(n):
        T = 2 * math.pi * i / n; v = np.zeros((S, S)); edge = (16.6 if low else 17.3) + 0.7 * np.sin(5 * th + T) + 0.55 * np.sin(8 * th - 2 * T + 1) + 0.5 * np.sin(13 * th + 3 * T + 2); m = r < edge; v[m] = np.where(r[m] < 17.0, 2.6, 1.6)
        for a0, L, ph, seed in licks:
            u = (i / n + ph) % 1.0   # grows, holds, lets go at the root, is gone
            if u > 0.88: continue
            g = min(1.0, u / 0.34); g = g * (2 - g); off = max(0.0, (u - 0.52) / 0.36); rr = 16.4 + 2.5 * off
            tongue(v, c + rr * math.cos(a0), c + rr * math.sin(a0), a0, L * g, 1.35, 2 * T, seed, 2.7, 0.35, off * 0.95)
        fr.append(paint(v))
    fk.save(out, "corona_low" if low else "corona", fr, 15, (c, c), True)


def blade_fire(out: Path, n: int = 32, name: str = "blade_fire", turn: float = 0.0) -> None:   # turn: the blade's turn in the world the sheet is for (fire goes up whatever way the sword points)
    W, H, ox, oy = 72, 72, -14, 56; fr = []; a, b = np.array([34.5, 86.5]), np.array([-5.2, 121.2]); L = np.linalg.norm(b - a); u = (b - a) / L; side = np.array([u[1], -u[0]]); side = -side if side[1] > 0 else side   # square to the blade, up
    half = lambda s: 4.3 - 0.9 * s / (L - 19) if s < L - 19 else 3.4 * max(0.0, (L - s) / 19) ** 0.92
    licks = [(0.34, 4, .1, 1), (0.46, 6, .55, 2.2), (0.56, 9, .3, .4), (0.64, 12, .8, 3.1), (0.71, 8, .05, 5), (0.78, 13, .5, 1.6), (0.85, 7, .25, 4), (0.91, 5, .7, 2.6)]   # few and thin: the steel stays in view
    for i in range(n):
        T = 2 * math.pi * i / n; v = np.zeros((H, W))
        for f, h, ph, seed in licks:
            z = (i / n + ph) % 1.0
            if z > 0.92: continue
            g = min(1.0, z / 0.3); g = g * (2 - g); off = max(0.0, (z - 0.5) / 0.42); p = a + u * (f * L) + side * (half(f * L) + 0.3)
            tongue(v, p[0] - ox, p[1] - oy, math.radians(-98 - turn), h * g, 1.3 if h > 8 else 0.95, 2 * T, seed, 3.9 if h > 8 else 2.8, 0.2, off * 0.95, 0.8)
        for k in range(3):   # a bead of fire that runs up the edge to the point and leaves it
            z = (i / n + k / 3.0) % 1.0; s = (0.2 + 0.86 * z) * L; p = a + u * s + side * (half(s) + 0.2)
            for q, hot in ((0, 5.2), (1, 3.6), (2, 2.2), (3, 1.2)):
                e = p - u * q * 1.1; x, y = int(e[0] - ox), int(e[1] - oy)
                if 0 <= x < W and 0 <= y < H: v[y, x] = max(v[y, x], hot)
        fr.append(paint(v))
    fk.save(out, name, fr, 15, (38.0 - ox, 84.0 - oy), True)


if __name__ == "__main__": corona(Path(sys.argv[1])); corona(Path(sys.argv[1]), low=True); blade_fire(Path(sys.argv[1])); blade_fire(Path(sys.argv[1]), name="blade_fire_down", turn=-52)
