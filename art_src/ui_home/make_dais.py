"""The dais the hero stands on (Home, the HERO screen, the ARCHIVE): a plinth out of the ruined church behind him, the runes that smoulder in its
grooves, and the candles on it.
<venv python> -I art_src/ui_home/make_dais.py <out png> [points a pixel, at scale 1]      (numpy, Pillow)
Everything is worked out in points at scale 1 around the middle of the top, so the size of the pixel is free. HomeDais.gd has the cells."""
import sys
import numpy as np
from PIL import Image

U = float(sys.argv[2]) if len(sys.argv) > 2 else 4.3
RX, RY, WALL = 286.0, 76.0, 42.0            # the top and the arcade under it
SX, SY, STEP = 332.0, 88.0, 22.0            # the step it stands on
W, H = int(np.ceil(700 / U / 2)) * 2, int(np.ceil(252 / U))
OY = int(round(84 / U))                     # the row of the middle of the top
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
SLATE = np.array([rgb(c) for c in ["07090d", "0f141b", "19212b", "26313d", "374553", "4d5e6e", "6d8090", "9aabb6"]])
WARM = np.array([rgb(c) for c in ["0b0807", "1a110d", "2e1d14", "4a2f1e", "6e472b", "98663a", "c48b4e", "ecc07a"]])
rng = np.random.default_rng(5)
CANDLES = [(-2.70, .84, 0), (-2.16, .90, 1), (-.88, .90, 2), (.30, .84, 1), (1.04, .92, 2), (2.20, .90, 0), (2.92, .82, 2)]

X, Y = np.meshgrid((np.arange(W) - W / 2 + .5) * U, (np.arange(H) - OY) * U)


def noise(seed, cell):
    g = np.random.default_rng(seed).random((90, 90)); a, b = (X + 1500) / cell % 88, (Y + 1500) / cell % 88
    i, j = a.astype(int), b.astype(int); u, v = a - i, b - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v


hashed = lambda k, seed: np.random.default_rng(seed).random(512)[np.mod(k, 512).astype(int)]
t = np.full((H, W), -1.0)                   # the tone, 0 to 1; below 0: nothing there
warm = np.zeros((H, W))


def wall(rx, ry, top, height):
    """Where a round wall is seen, how far down it (0 to 1) and its angle (0 right, pi left)."""
    c = np.clip(X / rx, -1, 1); rim = top + ry * np.sqrt(1 - c * c)
    d = (Y - rim) / height
    return (np.abs(X) < rx) & (d >= 0) & (d < 1), d, np.arccos(c)


# the step: big worn blocks, chipped along the edge
on, d, a = wall(SX, SY, WALL, STEP)
k = np.floor(a / np.pi * 13); f = a / np.pi * 13 - k
s = .26 + .10 * (hashed(k, 1) - .5) + .05 * (noise(3, 15) - .5) - .10 * d
s = np.where(np.minimum(f, 1 - f) * SX * np.pi / 13 * np.sin(a) < U * .55, .08, s); s = np.where(d < U * 1.1 / STEP, .46, s)
t = np.where(on, s, t)
r = np.hypot(X / SX, (Y - WALL) / SY); on = r < 1
s = .30 + .10 * (noise(4, 26) - .5) + .10 * (hashed(np.floor((np.arctan2((Y - WALL) / SY, X / SX) + np.pi) * 13 / np.pi), 2) - .5)
ang = np.mod((np.arctan2((Y - WALL) / SY, X / SX) + np.pi) * 13 / np.pi, 1)
s = np.where(np.minimum(ang, 1 - ang) < .035, .10, s); s = np.where(r > 1 - U * 1.1 / SX * 1.6, .50, s)
s = np.where((Y > WALL) & (np.hypot(X / (RX + 16), (Y - WALL) / (RY + 12)) < 1), s * .55, s)       # the shade under the arcade
t = np.where(on, s, t)

# the arcade: pointed niches between slim shafts
on, d, a = wall(RX, RY, 0, WALL)
N = 19; k = np.floor(a / np.pi * N); f = np.abs(a / np.pi * N - k - .5) * 2      # 0 in the middle of a niche, 1 on the shaft
s = .34 + .07 * (hashed(k, 3) - .5) + .06 * (noise(5, 12) - .5)
arch = (f < .66) & (d > .30 + .34 * (f / .66) ** 2.2) & (d < .86)
s = np.where(arch, .03 + .12 * d, s + .05)
s = np.where((f >= .66) & (f < .80) & (d > .3) & (d < .86) & (a / np.pi * N - k > .5), .52, s)     # the lit side of a shaft
s = np.where(d < .16, .60, s); s = np.where((d >= .16) & (d < .24), .14, s); s = np.where(d >= .86, .44, s)
s = np.where((hashed(k, 7) > .86) & arch & (d > .55), .30, s)                                      # rubble in a few of them
t = np.where(on, s, t)

# the top: flagstones in rings, worn hollow, cracked
r = np.hypot(X / RX, Y / RY); th = np.arctan2(Y / RY, X / RX) + np.pi; on = r < 1
edge = np.full((H, W), 9.0); s = np.full((H, W), .40)
for lo, hi, n, off in [(.28, .50, 9, .2), (.50, .70, 14, .55), (.94, 1.0, 26, .1)]:
    q = (th / (2 * np.pi) * n + off) % n; k = np.floor(q); f = q - k; here = (r >= lo) & (r < hi)
    s = np.where(here, .40 + .16 * (hashed(k + n * 7, 11) - .5), s)
    edge = np.where(here, np.minimum(np.minimum(f, 1 - f) * 2 * np.pi / n * r * np.hypot(np.sin(th) * RX, np.cos(th) * RY), 9), edge)
line = lambda at, w: np.abs(r - at) * np.hypot(np.cos(th) * RX, np.sin(th) * RY) < w * U
s = np.where((edge < U * .5) | line(.50, .5) | line(.28, .5), .16, s)
cres = (np.hypot(X / RX, Y / RY) < .22) & (np.hypot((X - 26) / RX, (Y + 5) / RY) > .19)          # the crescent under his feet
s = np.where(r < .28, .33, s); s = np.where(cres, .50, s)
band = (r >= .72) & (r < .92); s = np.where(band, .27, s)
s += .09 * (noise(6, 30) - .5) + .05 * (noise(7, 9) - .5)
crack = np.zeros((H, W), bool)
for a0, r0, n in [(.9, 1.0, 9), (2.5, 1.0, 11), (4.1, .98, 8), (5.6, 1.0, 10)]:
    p = np.array([np.cos(a0) * r0 * RX, np.sin(a0) * r0 * RY]); go = -p / np.hypot(*p)
    for _ in range(n):
        turn = rng.uniform(-.8, .8); q = p + (go * np.cos(turn) + np.array([-go[1], go[0]]) * np.sin(turn)) * np.array([20, 8])
        e = q - p; w = np.clip(((X - p[0]) * e[0] + (Y - p[1]) * e[1]) / (e @ e), 0, 1); crack |= np.hypot(X - p[0] - e[0] * w, (Y - p[1] - e[1] * w) * 1.3) < U * .52; p = q
s = np.where(crack & (r > .25), .10, s)
s -= .16 * np.exp(-((X / 120) ** 2 + ((Y - 2) / 24) ** 2))                                        # his shadow
s = np.where((r > 1 - U * 1.7 / RX) | ((r > .965) & (Y > 0)), .66, s)                                 # the lip, worn bright
t = np.where(on, s, t)

# the light: the torches from both sides, the candles, the moon from behind
warm += .55 * np.clip(np.abs(X) / SX - .62, 0, 1) * 1.6
for a, q, _ in CANDLES:
    g = np.exp(-(((X - np.cos(a) * q * RX) / 58) ** 2 + ((Y - np.sin(a) * q * RY) / 24) ** 2)); warm += .85 * g; t = np.where(t >= 0, t + .20 * g, t)
t = np.where(t >= 0, t + .07 * np.clip(-Y / RY, 0, 1) + .05 * np.clip(np.abs(X) / SX, 0, 1), t)
q = np.clip(np.floor((t * 1.06 + .035) * 8 + .25), 0, 7).astype(int); warm = np.floor(np.clip(warm, 0, 1) * 4) / 4
art = np.zeros((H, W, 4)); art[..., :3] = SLATE[q] * (1 - warm[..., None]) + WARM[q] * warm[..., None]; art[..., 3] = 255 * (t >= 0)
shade = np.hypot(X / 392, (Y - WALL - 26) / 104); m = (t < 0) & (shade < 1)                        # its shadow on the floor, in three steps
art[m] = np.c_[np.zeros((m.sum(), 3)) + [4, 6, 9], 60 * np.ceil((1 - shade[m]) * 9).clip(1, 3)]

# the runes: one groove that smoulders here and there, and signs cut across the band where there is room to read them
hot = np.clip(1.5 * noise(8, 60) - .22 + .25 * (noise(9, 14) - .5), 0, 1); gr = line(.79, .5) & on
sign = np.zeros((H, W), bool)
for i in range(26):
    a0 = 2 * np.pi * (i + .5) / 26; long = i % 3 != 1
    for rr in np.linspace(.845, .925 if long else .885, 14):
        for aa in ([a0, a0 + .05 * (1 if i % 2 else -1) * (rr - .845) / .08] if i % 2 else [a0]):
            sign |= (np.abs(X - np.cos(aa) * rr * RX) <= U * .5) & (np.abs(Y - np.sin(aa) * rr * RY) <= U * .5)
glow = np.where((gr | sign) & on, hot, 0); glow = np.where(crack & on & (r > .70) & (hot > .5), hot * .7, glow)
art[(gr | sign) & on, :3] = SLATE[1]; glow = np.where(glow > .16, glow, 0)
em = np.array([rgb(c) for c in ["7a2412", "b8401a", "e8742a", "fbb45a"]]); gl = np.zeros((H, W, 4)); on2 = glow > 0
gl[on2] = np.c_[em[np.clip((glow[on2] * 4.2 - .5), 0, 3).astype(int)], np.full(on2.sum(), 255)]


def cluster(kind):
    """Candles that have run down over each other; 15 x 16 pixels, standing on row 15. Returns it and the wicks."""
    m = np.zeros((16, 15, 4)); wax = [rgb(c) for c in ["3b2f28", "6d5846", "a48a68", "d6bf92", "f6e6bb"]]; wicks = []
    for x, h, w in [[(3, 4, 2), (6, 7, 2), (9, 3, 2)], [(4, 6, 2), (8, 3, 2), (11, 4, 2)], [(3, 2, 2), (6, 5, 2), (9, 7, 2)]][kind]:
        for y in range(15 - h, 16):
            for i in range(w):
                c = 4 if y == 15 - h else 3 if i == 0 else 2 if i < w - 1 or w == 2 else 1
                if y > 12: c = max(1, c - 1)
                m[y, x + i] = [*wax[c], 255]
        if (x + kind) % 2 and h > 3: m[15 - h + 2, x + w] = [*wax[2], 255]; m[15 - h + 3, x + w] = [*wax[1], 255]
        m[14 - h, x + w // 2] = [*wax[0], 255]; wicks.append((x + w // 2, 14 - h))
    for x in range(3, 12): m[15, x] = [*wax[1 if x % 3 else 2], 255]
    return m, wicks


FLAMES = ["..o..|.oy..|.yw..|.yw..|.oo..", "..o..|..y..|.yw..|.ywo.|..o..", "...o.|..yo.|..wy.|.ywy.|..o..", ".....|..o..|.owy.|.yww.|..oo.", ".o...|.oy..|.yw..|.owy.|..o..", "..o..|..yo.|..wy.|..wy.|.oo.."]
if __name__ == "__main__":
    sheet = Image.new("RGBA", (W, H * 2 + 16)); f = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    sheet.paste(f(art), (0, 0)); sheet.paste(f(gl), (0, H)); wicks = []
    for i in range(3): m, w = cluster(i); sheet.paste(f(m), (i * 16, H * 2)); wicks.append(w)
    for i, rows in enumerate(FLAMES):
        for y, row in enumerate(rows.split("|")):
            for x, c in enumerate(row):
                if c != ".": sheet.putpixel((48 + i * 6 + x, H * 2 + y), tuple(int(v) for v in rgb({"o": "e8641c", "y": "fbb440", "w": "fff0b0"}[c])) + (255,))
    sheet.save(sys.argv[1], optimize=True); print("cell", W, H, "middle row", OY, "wicks", wicks)
    if len(sys.argv) > 3:
        v = Image.new("RGBA", (W, H), (12, 16, 22, 255)); v.alpha_composite(f(art)); v.alpha_composite(f(gl))
        for a, q, k in CANDLES:
            v.alpha_composite(sheet.crop((k * 16, H * 2, k * 16 + 15, H * 2 + 16)), (int(W / 2 + np.cos(a) * q * RX / U - 7), int(OY + np.sin(a) * q * RY / U - 15)))
        v.resize((int(W * U * 2), int(H * U * 2)), 0).save(sys.argv[3])
