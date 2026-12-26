"""What was inside the armour: an old man in a burnt linen shirt, on his knees. Drawn on the king's own pixels, under the king's own head (rig/head.png). figure() gives one frame.
Canvas 150 x 150, the king's ground point at (80, 133.5): the same as rig/tools' renders of him."""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter

S = 150
LINEN = np.array([(38, 27, 32), (82, 62, 62), (128, 103, 92), (174, 148, 124), (214, 192, 158), (244, 228, 192)], np.uint8)
SKIN = np.array([(52, 28, 28), (104, 60, 48), (150, 94, 68), (190, 130, 92), (222, 168, 122), (244, 202, 156)], np.uint8)
YY, XX = np.mgrid[0:S, 0:S] + 0.5
SUN = np.array((-0.62, -0.62, 0.48))      # the light comes from the upper left


def curve(pts: list, n: int = 10, shut: bool = True) -> list:
    """Catmull-Rom through the points"""
    P = np.array(pts, float); N = len(P); out = []
    for i in range(N if shut else N - 1):
        a, b, c, d = (P[(i + k) % N] if shut else P[min(N - 1, max(0, i + k))] for k in (-1, 0, 1, 2))
        for t in np.arange(n) / n: out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(p) for p in out] + ([] if shut else [tuple(P[-1])])


def area(pts: list) -> np.ndarray:
    im = Image.new("L", (S * 4, S * 4)); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in curve(pts)], fill=255); return np.asarray(im.resize((S, S), Image.BOX)) > 118


def limb(p: list, w: list) -> np.ndarray:
    """A tapering limb along a line of points."""
    m = np.zeros((S, S), bool)
    for (x0, y0), (x1, y1), a, b in zip(p, p[1:], w, w[1:]):
        d = max(1e-6, (x1 - x0) ** 2 + (y1 - y0) ** 2); t = np.clip(((XX - x0) * (x1 - x0) + (YY - y0) * (y1 - y0)) / d, 0, 1); m |= np.hypot(XX - x0 - t * (x1 - x0), YY - y0 - t * (y1 - y0)) <= (a + (b - a) * t) / 2
    return m


def lit(a: np.ndarray, m: np.ndarray, ramp: np.ndarray, thick: float, folds: list = (), grain: np.ndarray = None, gain: float = 1.0, rim: np.ndarray = None) -> None:
    """Shade a mass by the light: round at its edges, creased along the folds ((points, depth, width)), cut into the ramp, dark where it ends."""
    d = np.minimum(distance_transform_edt(m), thick) / thick; h = np.sqrt(1 - (1 - d) ** 2) * thick * 0.8
    for pts, depth, wide in folds:
        c = np.array(curve(pts, 12, False)); q = np.min(np.hypot(XX[..., None] - c[:, 0], YY[..., None] - c[:, 1]), -1); h = h - 0.62 * depth * np.exp(-(q / wide) ** 2)
    h = gaussian_filter(h, 0.7); gy, gx = np.gradient(h); n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); v = (0.16 + 0.84 * np.clip(n @ SUN, 0, 1)) * gain
    if grain is not None: v = v + grain * 0.045
    k = np.clip(np.digitize(v, (0.10, 0.27, 0.46, 0.66, 0.86)), 0, 5); edge = m & (distance_transform_edt(m) <= 1.0) & (True if rim is None else rim); k[edge] = np.maximum(0, k[edge] - 2); a[m, :3] = ramp[k[m]]; a[m, 3] = 255


def head(src: Path, eyes: float) -> np.ndarray:
    """The king's head without the collar behind it. eyes: 0 as in the picture, 1 open to the light, 2 shut."""
    h = np.array(Image.open(src).convert("RGBA").resize((16, 19), 0)); h[9:, 13:] = 0; h[13:, 12:] = 0; h[16:, 11:] = 0; h[17:, 10:] = 0
    skin, dark = (214, 160, 116), (92, 52, 44)
    if eyes >= 1:
        for x in (2, 3, 4): h[10, x, :3] = skin
        for x in (7, 8, 9): h[10, x, :3] = skin
        h[10, 5, :3] = h[10, 6, :3] = (226, 176, 130)
        if eyes < 2: h[10, 3, :3] = h[10, 8, :3] = (250, 236, 200); h[10, 2, :3] = h[10, 7, :3] = dark
        else:
            for x in (2, 3, 7, 8): h[11, x, :3] = dark
            h[11, 4, :3] = h[11, 9, :3] = (160, 100, 74)
    return h


def turned(h: np.ndarray, at: tuple, ang: float, a: np.ndarray) -> None:
    """The head on its neck, (9.5, 17.5) of its picture at `at`, turned by ang degrees."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); u = (XX - at[0]) * c + (YY - at[1]) * s + 9.5; v = -(XX - at[0]) * s + (YY - at[1]) * c + 17.5; i, j = np.floor(v).astype(int), np.floor(u).astype(int); ok = (i >= 0) & (j >= 0) & (i < 19) & (j < 16); q = np.zeros_like(a); q[ok] = h[i[ok], j[ok]]; m = q[..., 3] > 0; a[m] = q[m]


_RAG = gaussian_filter(np.random.default_rng(8).normal(0, 1, (S, S)), 1.2); _RAG = _RAG / _RAG.std()
_GRAIN = np.random.default_rng(4).normal(0, 1, (S, S))


def figure(src: Path, sink: float = 0.0, tilt: float = 0.0, breath: float = 0.0, eyes: float = 0.0, slump: float = 0.0, neck: tuple = (0.0, 0.0)) -> np.ndarray:
    """sink 0 upright on his knees, 1 sitting on his heels; tilt: his head, degrees (- lifts his face to the light on the left); slump 0..1: asleep, the shoulders gone soft."""
    a = np.zeros((S, S, 4), np.uint8); dy = 13.0 * sink + 1.6 * slump; bx = 5.0 * sink; b = breath * 0.7; T = lambda x, y: (x + bx - 1.2 * slump, y + dy - b * max(0.0, (100 - y) / 24.0))
    hip = (79 + bx, 108 + dy); GRAIN, RAG = (np.roll(n, (int(round(dy)), int(round(bx - 1.2 * slump))), (0, 1)) for n in (_GRAIN, _RAG))      # the weave goes with him
    # the bare soles behind him
    lit(a, limb([(76, 130), (97, 131), (103, 127.5)], [7.5, 5, 4]), SKIN, 3, gain=0.8)
    # far arm, down his side to his thigh
    lit(a, limb([T(83, 83), T(88, 97), (81 + bx * 0.6, 108 + dy * 0.72)], [9, 7, 5.5]), LINEN, 4, gain=0.72, grain=GRAIN); lit(a, limb([(81 + bx * 0.6, 108 + dy * 0.72), (73 + bx * 0.3, 112 + dy * 0.62)], [4, 3.4]), SKIN, 2.4, gain=0.85)
    # the shirt over his thighs, pooled on the stone
    knee = 60 - 2 * sink; low = area([(knee - 1, 128), (knee + 2, 118 + 4 * sink), (hip[0] - 11, hip[1] - 7), (hip[0] + 6, hip[1] - 8), (hip[0] + 11 + 3 * sink, hip[1] + 6), (96 + 3 * sink, 126), (99 + 3 * sink, 133), (80, 134), (knee + 2, 133.6)]) & (YY < 133.4 + 0.7 * np.sin(XX * 1.1) + 0.6 * np.sin(XX * 2.7))
    lit(a, low, LINEN, 8, [([(hip[0] - 8, hip[1] - 4), (72, 121), (66, 133)], 2.6, 1.5), ([(hip[0], hip[1] - 2), (79, 122), (76, 134)], 3.0, 1.6), ([(hip[0] + 7, hip[1]), (90, 122), (90, 134)], 2.6, 1.5), ([(knee + 3, 124), (67, 126), (74, 130)], 1.6, 1.2)], GRAIN)
    # chest and back: thin, the shoulder blades under the cloth
    trunk = area([T(66, 80), T(70, 74.5), T(79, 74), T(87, 78), T(90, 87), (hip[0] + 10, hip[1] - 5), (hip[0] + 7, hip[1] + 2), (hip[0] - 9, hip[1] + 2), (hip[0] - 13, hip[1] - 7), T(65, 90)])
    lit(a, trunk, LINEN, 9, [([T(72, 78), T(73, 90), (hip[0] - 7, hip[1])], 2.4, 1.4), ([T(80, 78), T(80, 92), (hip[0] + 1, hip[1])], 1.8, 1.4), ([T(86, 84), T(85, 96), (hip[0] + 6, hip[1])], 2.2, 1.4)], GRAIN, rim=YY < hip[1] - 5)
    # a cord round his waist, its end hanging
    c = np.array(curve([(hip[0] - 12.5, hip[1] - 4.5), (hip[0] - 4, hip[1] - 1.6), (hip[0] + 4, hip[1] - 1.8), (hip[0] + 10, hip[1] - 4.5)], 14, False)); q = np.min(np.hypot(XX[..., None] - c[:, 0], YY[..., None] - c[:, 1]), -1); m = (q < 1.0) & (trunk | low); a[m, :3] = np.where(((XX + YY).astype(int) % 3 == 0)[m][:, None], (150, 104, 60), (92, 58, 40)); m = limb([(hip[0] - 3, hip[1] - 1), (hip[0] - 5, hip[1] + 7)], [1.6, 1.2]); a[m, :3] = (118, 78, 48)
    # the neck, the open collar, and the place where the sun was: burnt through the cloth to the skin
    lit(a, limb([T(75, 80), T(72.5, 73)], [8, 7]), SKIN, 3.4, gain=0.8); lit(a, area([T(68, 78), T(74, 76.5), T(77, 78), T(72, 86)]), SKIN, 4, gain=0.8)
    sx, sy = T(71.5, 90.5); q = np.hypot(XX - sx, (YY - sy) * 0.86) + 0.8 * RAG
    for r, col in ((6.6, LINEN[1]), (5.0, LINEN[0]), (3.7, SKIN[1]), (2.4, SKIN[2])): a[trunk & (q < r), :3] = col
    a[trunk & (q < 3.7) & (GRAIN > 1.0), :3] = (150, 52, 36)
    # near arm: a loose sleeve to the elbow, a thin forearm, the hand open on his thigh
    el, wr = T(61, 99), (63 + 2 * sink, 114 + 7 * sink); lit(a, limb([T(68, 82), T(63, 91), el], [9.5, 9, 9.5]), LINEN, 4.5, [([T(68, 84), T(64, 92), T(63, 100)], 1.4, 1.1)], GRAIN); lit(a, limb([(el[0], el[1] + 1), wr], [5, 3.6]), SKIN, 2.6); lit(a, limb([wr, (wr[0] - 2.4, wr[1] + 3.6), (wr[0] - 5.0, wr[1] + 5.0)], [4.2, 4.4, 2.0]), SKIN, 2.2)
    n = T(71.2, 75.2); turned(head(src, eyes), (n[0] + neck[0], n[1] + neck[1]), tilt, a); return a


if __name__ == "__main__":
    import sys
    o = Image.new("RGB", (1960, 620), (196, 164, 124))
    for i, kw in enumerate((dict(tilt=-15), dict(sink=0.4, tilt=6, eyes=1), dict(sink=1, tilt=16, eyes=1), dict(sink=1, tilt=2, eyes=2, slump=1))):
        im = Image.fromarray(figure(Path(sys.argv[1]), **kw)).crop((40, 48, 110, 138)).resize((490, 630), 0); o.paste(im, (490 * i, 0), im)
    o.save(sys.argv[2])
