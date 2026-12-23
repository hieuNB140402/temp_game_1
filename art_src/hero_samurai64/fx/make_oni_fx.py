"""The fire on the oni head of Undying Flame Body (rig/tools/oni_head.py), 60 pictures a second, native pixels, hard bands as in the owner's picture.
  oni_mane    the owner's own flames (oni_head.split) set burning in a wind from the front, a seamless loop of 0.8 s
  oni_ignite  the change: fire closes over the whole head, white in the middle, and opens upwards on the new one
  oni_quench  the end: the flames shrink, go dark and leave as smoke and sparks
Every pivot is the middle of the skull. Usage: python -I make_oni_fx.py <out dir> [names]"""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).absolute().parents[2] / "hero_aldric" / "fx"))
import smooth as base  # noqa: E402  (the sheet writer)

sys.path.insert(0, str(Path(__file__).absolute().parents[1] / "rig" / "tools"))
import oni_head  # noqa: E402

OWN = [(132, 22, 20), (196, 40, 32), (232, 84, 30), (249, 138, 32), (252, 178, 48), (251, 214, 84), (255, 246, 200)]       # the bands of the owner's picture
BAND = [(108, 22, 25), (167, 37, 35), (204, 69, 36), (227, 114, 40), (237, 155, 57), (243, 194, 91), (251, 233, 184)]      # the same fire in the tones of his armour
W, H, CX, CY = 84, 70, 54, 48
YY, XX = np.mgrid[0:H, 0:W].astype(float)
LOOP = 48


def lattice(seed, nx, ny):
    return np.random.default_rng(seed).random((ny, nx))


def noise(g, x, y):
    """Smooth value noise that repeats every g.shape cells."""
    ny, nx = g.shape
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - x0, y - y0
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b = g[y0 % ny, x0 % nx], g[y0 % ny, (x0 + 1) % nx]
    c, d = g[(y0 + 1) % ny, x0 % nx], g[(y0 + 1) % ny, (x0 + 1) % nx]
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


G1, G2, G3 = lattice(3, 16, 8), lattice(5, 24, 12), lattice(9, 16, 6)


def heat(p, up=0.8, wide=0.85):
    """The fire's heat at loop phase p (0..1): a mane round the skull, taller above it, eaten by noise that climbs a whole number of cells a loop."""
    x, y = XX - CX, YY - CY
    sway = 2.4 * np.sin(math.tau * (p + y / 46)) * np.clip(-y / 30, 0, 1)
    x = x + sway
    r = np.hypot(x / (15.5 * wide), np.where(y < 0, y / (28 * up), y / 9.5))
    n = 0.6 * noise(G1, x / 5.0 + 40, y / 8.0 + 40 + 8 * p) + 0.4 * noise(G2, x / 2.6 + 40, y / 4.6 + 48 + 12 * p)
    rag = noise(G3, x / 3.4 + 40, y / 15 + 42 + 6 * p)
    return 1.12 - r - 0.85 * (n - 0.38) * np.clip(0.35 + r, 0, 1.2) - 0.5 * (rag - 0.45) * np.clip(r, 0, 1)


def paint(h, lv=(0.0, 0.10, 0.22, 0.36, 0.50, 0.66)):
    a = np.zeros((H, W, 4), np.uint8)
    for k, v in enumerate(lv):
        a[h > v] = BAND[k] + (255,)
    a[[0, -1]] = 0
    a[:, [0, -1]] = 0
    return a


def clean(a):
    """No lone pixels inside the body of the fire (the embers are added after)."""
    on = a[..., 3] > 0
    nb = sum(np.roll(on, s, x).astype(int) for s in (1, -1) for x in (0, 1))
    a[on & (nb == 0)] = 0
    return a


def scraps(a, i, n, seed, loop=True, back=0):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y0, life, b = rnd.uniform(-14, 14), rnd.uniform(-16, -3), rnd.randint(18, 34), rnd.randrange(LOOP)
        s = (i - b) % LOOP if loop else i - b // 3
        if 0 <= s < life:
            q = s / life
            xi, yi = int(CX + x - 4 - back * (6 - 0.7 * y0 + 30 * q) + 1.6 * math.sin(s / 5 + x)), int(CY + y0 - (26 - 9 * back) * q)
            if 1 < xi < W - 2 and 1 < yi < H - 2:
                c = BAND[4 if q < 0.3 else 3 if q < 0.5 else 2 if q < 0.75 else 1] + (255,)
                a[yi, xi] = c
                if q < 0.4:
                    a[yi + 1, xi] = c


def mould():
    """The heat of the owner's own flames (0 none .. 6 white) on this canvas, carried in under the head so the fire has a root."""
    head, fire = oni_head.split()
    on, skin = fire[..., 3] > 0, head[..., 3] > 0
    lv = np.argmin(((fire[..., None, :3].astype(int) - np.array(OWN)) ** 2).sum(-1), -1) + 1.0
    t = np.where(on, lv, 0.0)
    known = on | ~skin
    while not known.all():                             # from the rim of the skin inwards
        s = sum(np.roll(np.where(known, t, 0), d, a) for d in (1, -1) for a in (0, 1))
        n = sum(np.roll(known, d, a).astype(int) for d in (1, -1) for a in (0, 1))
        new = ~known & (n > 0)
        t[new] = np.maximum(s[new] / n[new], 3.0)
        known |= new
    out = np.zeros((H, W))
    out[CY - 11:CY + 9, CX - 14:CX + 9] = t
    k = np.array([1, 2, 1]) / 4.0                      # a little softer, so it can bend
    soft = sum(k[a + 1] * k[b + 1] * np.roll(np.roll(out, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1))
    return 0.45 * out + 0.55 * soft


MOULD = mould()
WIND = (-0.80, -0.60)      # from the front: the fire streams back over his shoulder, and a little up


def sample(x, y):
    x, y = np.clip(x, 0, W - 1.001), np.clip(y, 0, H - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    u, v = x - x0, y - y0
    m = MOULD
    return (m[y0, x0] * (1 - u) + m[y0, x0 + 1] * u) * (1 - v) + (m[y0 + 1, x0] * (1 - u) + m[y0 + 1, x0 + 1] * u) * v


def flame(p):
    """The owner's flames, alive in a wind from the front: the mould as it is by the head, and every part of it trailing down the
    wind in streaks that cool as they go."""
    x, y = XX - CX, YY - CY
    along, across = x * WIND[0] + y * WIND[1], x * WIND[1] - y * WIND[0]
    n1 = noise(G1, across / 4.0 + 40, -along / 7.0 + 40 + 8 * p)
    n2 = noise(G2, across / 2.3 + 40, -along / 3.8 + 40 + 12 * p)
    n3 = noise(G3, across / 2.6 + 40, -along / 16 + 40 + 6 * p)
    free = np.clip((along + 6) / 12, 0, 1)
    sway = free * (1.5 * np.sin(math.tau * (p - along / 22)) + 1.6 * (n1 - 0.5))
    x1, y1 = XX - WIND[1] * sway, YY + WIND[0] * sway
    lane = 0.5 + 0.5 * np.sin(math.tau * (across / 6.4 + 0.12 * np.sin(math.tau * (p - along / 26)) + 0.10))     # four or five tongues side by side ...
    beat = 0.5 + 0.5 * np.sin(math.tau * (p + across / 15.0 - along / 40))                                              # ... each long in its turn
    cool = 0.09 + 0.33 * (1 - lane) + 0.10 * (1 - beat) + 0.10 * n3            # a streak that cools slowly is a long tongue
    h = sample(x1, y1)
    for d in range(1, 30):
        h = np.maximum(h, sample(x1 - WIND[0] * d, y1 - WIND[1] * d) - cool * d * (0.6 + 0.4 * d / 16))
    low = np.clip(YY - CY - 5, 0, 9) * (0.5 + 1.6 * n2)          # its lower rim is ragged, not cut straight
    return h + 2.2 * (0.55 * n1 + 0.45 * n2 - 0.50) * np.clip(h, 0, 1) - low


def bands(h):
    a = np.zeros((H, W, 4), np.uint8)
    for k in range(6):
        a[h > 0.62 + k] = BAND[max(k, 1)] + (255,)
    a[[0, -1]] = 0
    a[:, [0, -1]] = 0
    return clean(a)


def mane():
    out = []
    for i in range(LOOP):
        a = bands(flame(i / LOOP))
        for _ in range(4):                             # pinholes close by the head, where the arena would show through
            on = a[..., 3] > 0
            n = np.roll(on, 1, 0).astype(int) + np.roll(on, -1, 0) + np.roll(on, 1, 1) + np.roll(on, -1, 1)
            a[~on & (n >= 3) & (YY > CY - 18) & (YY < CY + 7)] = BAND[2] + (255,)
        scraps(a, i, 16, 4, True, 1)
        out.append(a)
    return out


def ignite():
    out = []
    for i in range(30):
        u = i / 30
        if i < 9:                                      # it closes over the head
            k = (i + 1) / 9
            h = heat(u, 0.7 + 0.5 * k, 0.6 + 0.55 * k) + 0.5 * k - 0.25
            h -= np.clip(YY - CY - 6, 0, 99) * 0.13
        else:                                          # it opens from the chin up and leaves over the crown
            k = (i - 9) / 21
            h = heat(u, 1.2 + 0.35 * k, 1.15 - 0.1 * k) + 0.25 - 0.55 * k
            edge = CY + 12 - 64 * k + 4 * (noise(G2, XX / 3 + 40, YY * 0 + 40 + 9 * k) - 0.5) * 2
            h[YY > edge] = -1
        a = clean(paint(h, (0.0, 0.08, 0.18, 0.3, 0.42, 0.56, 0.74)))
        scraps(a, i, 26, 8, False)
        out.append(a)
    return out


def quench():
    out = []
    smoke = [(66, 40, 44), (92, 62, 62), (120, 88, 84)]
    rnd = random.Random(12)
    puffs = [(rnd.uniform(-9, 9), rnd.uniform(-16, 2), rnd.uniform(1.6, 3.4), rnd.randint(4, 16), rnd.randint(16, 26)) for _ in range(15)]
    for i in range(44):
        a = np.zeros((H, W, 4), np.uint8)
        for x, y, r, b, life in puffs:                 # smoke, holed as it thins
            q = (i - b) / life
            if 0 <= q < 1:
                rr = r * (0.7 + 0.9 * q)
                d = np.hypot(XX - CX - x - 3 * q * math.sin(x + 3 * q), YY - CY - y + 24 * q)
                on = (d < rr) & (noise(G2, XX / 1.7 + 40, YY / 1.7 + 40 + b) > q * 0.95 - 0.1)
                a[on] = smoke[0 if q < 0.35 else 1 if q < 0.7 else 2] + (255,)
        if i < 18:                                     # the flames go down, darker
            k = i / 18
            f = bands(flame(i / LOOP) - 5.4 * k)
            a[f[..., 3] > 0] = f[f[..., 3] > 0]
        scraps(a, i, 18, 15, False)
        a[[0, -1]] = 0
        a[:, [0, -1]] = 0
        out.append(a)
    return out


HOW = {"oni_mane": mane, "oni_ignite": ignite, "oni_quench": quench}

if __name__ == "__main__":
    for n in sys.argv[2:] or HOW:
        base.write(Path(sys.argv[1]), n, HOW[n](), [CX, CY])
