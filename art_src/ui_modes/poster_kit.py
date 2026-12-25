"""What the posters of the MODES and ARCHIVE screens share: a field of light as flat tones with a 4 x 4 dither, the game's figures, rims, rays and the dark foot."""
import os
import sys
import numpy as np
from PIL import Image

PROJECT = sys.argv[1]
N = int(os.environ.get("POSTER_N", "160"))
Y, X = np.mgrid[0:N, 0:N].astype(float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47
DITHER = np.tile(BAYER, (N // 4, N // 4))


def noise(seed, cell, sy=1.0):
    r = np.random.default_rng(seed)
    g = r.random((N, N))
    gx, gy = X / cell, Y / (cell * sy)
    x0, y0 = gx.astype(int), gy.astype(int)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[y0 % N, x0 % N] * (1 - fx) + g[y0 % N, (x0 + 1) % N] * fx
    b = g[(y0 + 1) % N, x0 % N] * (1 - fx) + g[(y0 + 1) % N, (x0 + 1) % N] * fx
    return a * (1 - fy) + b * fy


def hexes(s):
    return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in s.split()], float)


def ramp(field, colours, soft=0.5):
    """A field 0..1 as flat tones."""
    c = hexes(colours)
    i = np.clip(np.round(np.clip(field, 0, 1) * (len(c) - 1) + DITHER * soft), 0, len(c) - 1).astype(int)
    out = np.zeros((N, N, 4)); out[..., :3] = c[i]; out[..., 3] = 255
    return out


def foot(field, top=74, bottom=100):
    """The lower third goes dark: the name and the button stand there."""
    return field * (1 - np.clip((Y - top) / (bottom - top), 0, 1))


def pic(path, flip=False, half=False, tall=0):
    """A picture of the project; `half` its size, or `tall` art pixels high."""
    m = Image.open(f"{PROJECT}/{path}").convert("RGBA")
    if half: m = m.resize((m.width // 2, m.height // 2), Image.BOX)
    m = m.crop(m.getbbox())
    if tall: m = m.resize((max(1, round(m.width * tall / m.height)), tall), Image.LANCZOS)
    a = np.array(m).astype(float)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    return a[:, ::-1].copy() if flip else a


def figure(name, flip=False): return pic(f"assets/sprites/ui/archive/enemy_{name}.png", flip)


def shade(a, k, tint=None, mix=0.0):
    b = a.copy(); b[..., :3] *= k
    if tint is not None: b[..., :3] = b[..., :3] * (1 - mix) + hexes(tint)[0] * mix
    return b


def rim(a, colour, dx, dy, strength=0.8):
    """The edge that faces the light (dx, dy) catches its colour."""
    al = np.pad(a[..., 3] > 0, 2)
    moved = np.roll(np.roll(al, -dy, 0), -dx, 1)
    edge = (al & ~moved)[2:-2, 2:-2]
    b = a.copy(); b[edge, :3] = b[edge, :3] * (1 - strength) + hexes(colour)[0] * strength
    return b


def put(canvas, a, x, y):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(N, x + w), min(N, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3] > 0
    canvas[y0:y1, x0:x1][m] = s[m]


def empty(): return np.zeros((N, N, 4))


def fade_figures(c, top=74, bottom=98, dark="0b0a0e"):
    k = np.clip((Y - top) / (bottom - top), 0, 1) + DITHER * 0.12
    k = np.clip(np.round(k * 5) / 5, 0, 1)[..., None]
    c[..., :3] = c[..., :3] * (1 - k) + hexes(dark)[0] * k
    return c


def light(field, colour, steps=4):
    f = np.clip(np.round(np.clip(field, 0, 1) * steps + DITHER * 0.9), 0, steps) / steps
    out = empty(); out[..., :3] = hexes(colour)[0]; out[..., 3] = f * 255
    return out


def star(c, x, y, col, big=1):
    p = hexes(col)[0]
    for d in range(-big, big + 1):
        for (a, b) in ((x + d, y), (x, y + d)):
            if 0 <= a < N and 0 <= b < N: c[b, a, :3] = p; c[b, a, 3] = 255 if abs(d) < big or big == 0 else 170


def rays(cx, cy, count, seed, length):
    a = np.arctan2(Y - cy, X - cx); r = np.hypot(X - cx, Y - cy)
    w = np.zeros((N, N)); rng = np.random.default_rng(seed)
    for i in range(count):
        t = -np.pi + 2 * np.pi * (i + rng.uniform(-.25, .25)) / count
        d = np.abs(np.angle(np.exp(1j * (a - t))))
        w = np.maximum(w, np.clip(1 - d / rng.uniform(.05, .13), 0, 1))
    return w * np.clip(1 - r / length, 0, 1)
