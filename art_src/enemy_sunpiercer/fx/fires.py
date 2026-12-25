"""His own fires, on his own grid (one cell is one art px): ring_fire (the eclipse in the chest), bow_fire_s / bow_fire_d (the bow's burning spots, for either picture).
Flames are small tongues that rise and tear off, four flat tones. Usage: python -I fires.py <vfx dir> <source dir>"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "rig" / "tools"))
import cut_parts as cp  # noqa: E402
import fxkit  # noqa: E402

DEEP, RED, FIRE, GOLD, WHITE = (92, 20, 14), (168, 42, 20), (232, 92, 28), (255, 164, 52), (255, 226, 132)
N, FPS = 36, 20


class F:
    def __init__(self, w: int, h: int): self.a = np.zeros((h, w, 4), np.uint8); yy, xx = np.mgrid[0:h, 0:w]; self.x, self.y = xx + 0.5, yy + 0.5

    def put(self, m, c) -> None: self.a[m] = (*c, 255)


def noise(seed: int, w: int, h: int) -> np.ndarray:
    """A field that loops in N frames as it climbs: h rows of period, smooth in x."""
    r = np.random.default_rng(seed).random((h, w)); return (r + np.roll(r, 1, 1) + np.roll(r, 1, 0) + np.roll(np.roll(r, 1, 0), 1, 1)) / 4


def heat(src: np.ndarray, i: int, seed: int, rise: int, lean: float) -> np.ndarray:
    """How hot a cell is: the sources smeared upwards, eaten by climbing noise."""
    h, w = src.shape; n = noise(seed, w, 18); n2 = noise(seed + 1, w, 12); out = np.zeros((h, w)); yy, xx = np.mgrid[0:h, 0:w]
    for k in range(rise + 1):
        s = np.zeros_like(src); dx = int(round(lean * k + 0.9 * math.sin(2 * math.pi * (i / N) * 2 + k * 0.8))) if k else 0; q = src[k:, :] if k else src; t = np.zeros_like(src); t[:h - k, :] = q; s = np.roll(t, dx, 1); out = np.maximum(out, s * (1.0 - k / (rise + 1.0)))
    f = n[(yy + i * 18 // N) % 18, xx]; g = n2[(yy + i * 2 * 12 // N) % 12, xx]; return out * (0.35 + 1.0 * f + 0.45 * g)


def ring(out: Path) -> None:
    fr = []
    for i in range(N):
        f = F(34, 40); cx, cy = 17.0, 26.0; dx, dy = f.x - cx, f.y - cy; r = np.hypot(dx, dy); beat = 0.5 + 0.5 * math.sin(2 * math.pi * i / N); src = np.where(np.abs(r - 3.9) < 0.95, 1.0, 0.0) * (0.8 + 0.2 * beat) * (dy < 1.5); q = heat(src, i, 3, 7, 0.12)
        out_ = (r > 4.9) & (dy < 1.5)
        f.put(out_ & (q > 0.6), DEEP); f.put(out_ & (q > 0.7), RED); f.put(out_ & (q > 0.86), FIRE); f.put(out_ & (q > 1.02), GOLD)
        a = np.arctan2(dy, dx); band = (r > 3.2) & (r < 4.2); hot = 0.5 + 0.5 * np.sin(a * 2 - 2 * math.pi * i / N * 2); f.put(band & (hot > 0.86), WHITE); f.put(r < 2.2, (34, 12, 14))
        for j in range(3):   # sparks that leave the ring
            u = ((i / N) + j / 3.0) % 1.0; x = cx + (-3 + 3 * j) + 2.2 * math.sin(u * 7 + j * 2); y = cy - 4 - 19 * u
            if 0.12 < u < 0.86: f.put((np.floor(f.x) == math.floor(x)) & (np.floor(f.y) == math.floor(y)), GOLD if u < 0.45 else RED)
        fr.append(f)
    fxkit.save(out, "ring_fire", fr, FPS, (17.0, 26.0), True)


def bow(out: Path, name: str, art: np.ndarray, grip: tuple, box: tuple) -> None:
    x0, y0, x1, y1 = box; a = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); xa, ya = max(0, x0), max(0, y0); c = art[ya:y1, xa:x1]; a[ya - y0:ya - y0 + c.shape[0], xa - x0:xa - x0 + c.shape[1]] = c; src = cp.hot(a) & (a[..., 0] > 190); body = a[..., 3] > 0; fr = []
    for i in range(N):
        f = F(a.shape[1], a.shape[0]); q = heat(src * 1.0, i, 11, 7, 0.16); air = ~body; f.put(air & (q > 0.42), DEEP); f.put(air & (q > 0.5), RED); f.put(air & (q > 0.64), FIRE); f.put(air & (q > 0.86), GOLD); f.put(src & (q > 0.98), WHITE); fr.append(f)
    fxkit.save(out, name, fr, FPS, (grip[0] - x0, grip[1] - y0), True)


def main() -> None:
    out, src = Path(sys.argv[1]), Path(sys.argv[2]); _, p = cp.cut(src); ring(out); bow(out, "bow_fire_s", p["s_bow"], (40, 67), (14, 8, 76, 98)); bow(out, "bow_fire_d", p["d_bow"], (30, 41), (16, -10, 52, 88))


if __name__ == "__main__": main()
