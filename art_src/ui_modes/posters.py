"""The six posters behind the tiles of the MODES screen, painted from the game's own pictures (whole figures of ui/archive, Aldric's 64 x 64, the chest).
<venv python> -I art_src/ui_modes/posters.py <project> <out png>
One sheet of 160 x 160 cells, three in a row (treasure, abyss, trial; bounty, rush, survival). A scene is three layers laid on one another: the scenery, the
figures' light and the figures; they stand still in the game (the owner asked for still pictures). One art pixel is 3 px on screen. Each scene is a field of light turned into a short ramp of flat tones with a 4 x 4 dither."""
import sys
import numpy as np
from PIL import Image

PROJECT, OUT = sys.argv[1], sys.argv[2]
N = 160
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


def pic(path, flip=False, half=False):
    m = Image.open(f"{PROJECT}/{path}").convert("RGBA")
    if half: m = m.resize((m.width // 2, m.height // 2), Image.BOX)
    m = m.crop(m.getbbox())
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


def treasure():
    cx, cy = 80, 42
    r = np.hypot(X - cx, (Y - cy) * 1.05)
    f = 0.85 * np.exp(-r / 30) + 0.10
    bricks = (((Y % 10) < 1) | (((X + (Y // 10 % 2) * 9) % 18) < 1)) & (Y < 80)
    f = np.where(bricks, f * 0.62, f) * (0.86 + 0.28 * noise(3, 7))
    arch = (np.abs(X - cx) > 62) | (np.hypot((X - cx) / 62, (Y - 52) / 50) > 1) & (Y < 52)
    f = np.where(arch, f * 0.45, f)
    rim_a = np.abs(np.where(Y < 52, np.hypot((X - cx) / 62, (Y - 52) / 50), np.abs(X - cx) / 62) - 1) < 0.03
    f = np.where(rim_a, f + 0.22, f)
    s = ramp(foot(f + 0.35 * rays(cx, cy, 14, 5, 90), 72, 102), "0d0a0c 1b1210 2c1c12 452b14 684015 94601a c48a24 ecbd45 ffe58a")
    figs = empty()
    rng = np.random.default_rng(8)   # the hoard: coins laid from the back to the front
    coins = []
    for _ in range(900):
        x = rng.normal(80, 36); top = 63 + 16 * (abs(x - 80) / 62) ** 1.6
        y = top + rng.exponential(9)
        if y < 128 and 2 < x < 157: coins.append((y, x))
    chest = shade(pic("assets/sprites/ui/big/chest.png", half=True), 1.22)
    def coin(y, x):
        t = rng.random(); k = np.clip(1.15 - (y - 64) / 40, 0.12, 1)
        for (dx, dy, c) in [(-2, 0, "a86a18"), (-1, 0, "f0b93a"), (0, 0, "ffdc72"), (1, 0, "d99a2b"), (2, 0, "7c4a12"), (-1, -1, "ffe58a"), (0, -1, "ffe58a"), (1, -1, "e5ab35"), (-1, 1, "7c4a12"), (0, 1, "8a5414"), (1, 1, "5a330e")]:
            px, py = int(x) + dx, int(y) + dy
            if 0 <= px < N and 0 <= py < N: figs[py, px, :3] = hexes(c)[0] * k * (0.8 + 0.3 * t); figs[py, px, 3] = 255
    coins.sort()
    for y, x in coins:
        if y < 72: coin(y, x)
    put(figs, rim(chest, "ffe58a", 0, -1, 0.5), 80 - chest.shape[1] // 2, -2)
    for y, x in coins:
        if y >= 70: coin(y, x)
    l = light(np.clip(1.1 * np.exp(-r / 26) + 0.8 * rays(cx, cy, 14, 5, 92), 0, 1) * 0.55 * (Y < 96), "ffce5a")
    for x, y in [(28, 73), (50, 69), (112, 70), (130, 74), (90, 71), (118, 34), (44, 30)]: star(l, x, y, "fff6cf", 2)
    return s, l, fade_figures(figs, 72, 90, "0d0a0c")


def abyss():
    cx, cy = 80, 46
    n = noise(11, 9) * 0.6 + noise(12, 4) * 0.4
    r = np.hypot(X - cx, (Y - cy) * 1.25) * (0.86 + 0.34 * n)
    f = 0.95 * np.exp(-(r / 24) ** 1.3)
    for i, q in enumerate([27, 40, 56, 76, 100]):   # the ledges of the shaft, lit from below
        band = np.clip((r - q) / (q * 0.33), 0, 1)
        f = np.where(r > q, 0.62 * (1 - band) ** 1.5 * (0.92 ** (i * 3)) + 0.06, f)
    s = ramp(foot(f * (0.8 + 0.4 * noise(13, 3)), 74, 100), "08060d 120b1d 1f1033 33174f 522276 7c36a8 ad5bdc dc9cff f6dcff")
    v = figure("veyrath")
    figs = empty()
    put(figs, rim(rim(shade(v, 1.25), "c06cff", 1, -1, 0.75), "8a3fd0", -1, 0, 0.5), 18, 0)
    l = light(0.75 * np.exp(-np.hypot(X - cx, (Y - cy) * 1.1) / 24) * (Y < 100), "b15cff")
    for x, y in [(20, 70), (136, 28), (142, 82), (30, 26)]: star(l, x, y, "e9c2ff", 1)
    return s, l, fade_figures(figs, 72, 96, "0a0712")


def trial():
    mx, my, mr = 62, 40, 33
    r = np.hypot(X - mx, Y - my)
    f = 0.30 * np.exp(-r / 60) + 0.10 + 0.16 * noise(21, 14, 0.45)
    f = np.where(r < mr, 0.88 - 0.16 * noise(22, 8), f)
    f = np.where((r >= mr) & (r < mr + 9), f + 0.10, f)
    cloud = noise(23, 22, 0.28) * 0.7 + noise(24, 9, 0.4) * 0.3
    f = np.where((cloud > 0.56) & (Y > 26), f * 0.55 + 0.07, f)
    tower = np.zeros((N, N), bool)   # tiers, each wider than the one on it, with battlements
    for top, half in [(8, 9), (30, 13), (56, 18), (86, 24)]:
        tower |= (Y >= top) & (np.abs(X - 68) <= half)
        tower |= (Y >= top - 3) & (Y < top + 3) & (np.abs(X - 68) <= half + 3) & (((X - 68 + 60) % 6 < 4) | (Y >= top))
    tower |= (Y < 8) & (np.abs(X - 68) <= (Y + 4) * 0.62)
    face = 0.17 + 0.10 * np.clip((X - 60) / 26, 0, 1) - 0.07 * (((Y % 6) < 1) | (((X + (Y // 6 % 2) * 4) % 9) < 1))
    f = np.where(tower, face, f)
    s = ramp(foot(f, 78, 102), "070a10 0e1520 172334 22364e 33506f 4d7596 78a5c0 b0d3de e8f6f4")
    glow = np.zeros((N, N))
    for wx, wy in [(68, 18), (62, 41), (74, 41), (68, 50), (58, 68), (68, 68), (78, 68), (63, 80), (73, 80), (52, 98), (68, 98), (84, 98)]:
        if wy > 74: continue
        s[wy - 3:wy + 2, wx - 1:wx + 1, :3] = hexes("ffc45a")[0]; s[wy - 4, wx - 1:wx + 1, :3] = hexes("c9742a")[0]
        glow = np.maximum(glow, np.exp(-np.hypot(X - wx, Y - wy + 1) / 3.2))
    g = figure("gargoyle")
    figs = empty()
    put(figs, rim(shade(g, 1.35, "33506f", 0.18), "b0d3de", -1, -1, 0.8), 97, 18)
    for bx, by in [(24, 22), (34, 15), (18, 34), (112, 14)]:   # bats against the sky
        for dx, dy in [(-3, -1), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, -1)]: figs[by + dy, bx + dx] = [9, 12, 18, 255]
    l = light(0.8 * glow * (Y < 74), "ff9d3a")
    return s, l, fade_figures(figs, 76, 100, "070a10")


def bounty():
    f = 0.22 + 0.16 * noise(31, 30, 0.1) + 0.12 * noise(32, 3, 6)
    f = np.where((X % 27) < 1, 0.05, f) * (1.1 - np.hypot(X - 80, Y - 48) / 150)
    s = ramp(foot(f, 100, 126), "0c0709 190c0e 2a1214 401a1a 5c2622 7a352b 94483a")
    def paper(x0, y0, w, h, k, seed, lean):
        e = noise(seed, 3) * 3.4
        u, v = X - x0 - (Y - y0) * lean, Y - y0 + (X - x0) * lean
        m = (u > e) & (u < w - e) & (v > e * .8) & (v < h - e)
        edge = m & ~((u > e + 2.5) & (u < w - e - 2.5) & (v > e * .8 + 2.5) & (v < h - e - 2.5))
        t = (0.72 + 0.34 * (noise(seed + 1, 12) - .5) + 0.2 * (noise(seed + 2, 3) - .5)) * k
        p = ramp(np.where(edge, t * 0.66, t), "2a1a12 4a3020 6d4b30 936b44 b88f5e d6b27e ead2a2")
        sh = np.roll(np.roll(m, 3, 0), 2, 1) & ~m
        s[sh, :3] *= 0.4; s[m] = p[m]
        return m, u, v
    paper(-24, 16, 54, 74, 0.42, 41, 0.05); paper(128, 8, 54, 70, 0.38, 45, -0.06)
    m, u, v = paper(38, 1, 84, 94, 1.0, 51, -0.02)
    ink = hexes("3a1f16")[0]
    head = m & (v > 8) & (v < 15) & (u > 13) & (u < 71) & ((u.astype(int) % 8) < 6) & ~((v > 10) & (v < 13) & ((u.astype(int) % 8) > 1) & ((u.astype(int) % 8) < 4))
    s[head, :3] = ink
    for line, w in ((82, 46), (87, 34)): s[m & (np.abs(v - line) < 1) & (np.abs(u - 42) < w / 2) & (noise(61, 3) > .28), :3] = ink * 1.5
    frame = m & (((np.abs(v - 19) < 1) | (np.abs(v - 78) < 1)) & (u > 9) & (u < 75) | ((np.abs(u - 9) < 1) | (np.abs(u - 75) < 1)) & (v > 19) & (v < 78))
    s[frame, :3] = ink * 1.3
    a = figure("malvok")[0:58, 18:88]
    figs = empty(); put(figs, shade(a, 1.2), 44, 20)
    inside = (u > 10) & (u < 74) & (v > 20) & (v < 77); figs[~inside] = 0
    s[m & inside, :3] = s[m & inside, :3] * 0.72
    for k in (-13, 0, 13):   # three claw marks in blood across the face
        t = (X - 80 - k) + (Y - 50) * 0.55; w = 2.3 * np.clip(1 - np.abs(Y - 50) / 36, 0, 1) + .3
        c = (np.abs(t) < w) & (np.abs(Y - 50) < 36) & m
        figs[c] = np.append(hexes("8e1118")[0], 255); figs[c & (t < -w * .25)] = np.append(hexes("d3202a")[0], 255)
        for d in range(int(6 + 5 * (k == 0))):
            yy = 84 + d; xx = int(80 + k - 36 * .55 + 1)
            if d < 9: figs[yy, xx] = np.append(hexes("8e1118")[0], 255)
    for nx, ny in ((45, 9), (117, 7)):
        s[ny - 2:ny + 2, nx - 2:nx + 2, :3] = hexes("2b2730")[0]; s[ny - 2, nx - 2:nx + 1, :3] = hexes("9b97a6")[0]
    k = np.clip(np.round((np.clip((Y - 70) / 16, 0, 1) + DITHER * .15) * 5) / 5, 0, 1)[..., None]   # the paper too goes dark under the name
    s[..., :3] = s[..., :3] * (1 - k) + hexes("0c0709")[0] * k
    l = light(0.55 * np.exp(-np.hypot(X - 80, Y - 46) / 34) * (Y < 100), "ff5a3c", 3)
    return s, l, fade_figures(figs, 70, 86, "0c0709")


def rush():
    h = 34 + 26 * np.abs(X - 80) / 80 - 26 * noise(71, 11)[0][None, :] - 12 * noise(72, 4)[3][None, :]
    f = np.clip((Y - h) / 62, 0, 1) ** 0.8 * (0.75 + 0.5 * noise(73, 8, 2.2)) + 0.05
    f = np.maximum(f, 0.55 * np.exp(-np.hypot(X - 80, Y - 40) / 34))
    s = ramp(foot(f, 74, 100), "0d0606 220a08 43110b 721c0e a8320f dc5a16 f9922c ffd067")
    figs = empty()
    put(figs, rim(shade(figure("vaelor", True), 0.72), "ff8a2c", 1, -1, 0.7), -36, -8)
    put(figs, rim(shade(figure("veyrath"), 0.72), "ff8a2c", -1, -1, 0.7), 74, -12)
    m = figure("malvok")
    put(figs, rim(rim(shade(m, 1.2), "ffb04a", 1, -1, 0.85), "ff8a2c", -1, -1, 0.6), 22, 1)
    l = light(0.6 * np.exp(-np.hypot(X - 80, Y - 52) / 40) * (Y < 100), "ff6a1c", 4)
    return s, l, fade_figures(figs, 74, 100, "0d0606")


def survival():
    f = 0.16 + 0.55 * np.exp(-np.hypot((X - 80) * .8, (Y - 34) * 1.2) / 34) + .06 * noise(81, 10)
    for top, bottom, w in ((4, 22, 16), (27, 50, 22)):   # the arena's arcades
        band = (Y >= top - 3) & (Y < bottom + 2)
        cx = ((X - 80 + w / 2) % w) - w / 2
        hole = (np.abs(cx) < w * .3) & (Y >= top + w * .3) & (Y < bottom) | (np.hypot(cx, Y - top - w * .3) < w * .3) & (Y >= top)
        f = np.where(band & ~hole, 0.30 + 0.16 * np.exp(-np.abs(X - 80) / 40) - .08 * (((Y % 6) < 1)), np.where(band, f * 1.2, f))
    f = np.where(Y > 52, 0.34 + 0.30 * np.exp(-np.hypot((X - 80) * .7, (Y - 78) * 1.6) / 30) + 0.14 * (noise(82, 5, .3) - .5), f)
    f = np.where((Y > 51) & (Y < 54), 0.08, f)
    s = ramp(foot(f, 76, 100), "0e0a08 1d140d 332212 503518 765022 a27431 cc9c4a edc878")
    figs = empty()
    hero = pic("art_src/hero_aldric/source/original_64x64.png")
    crowd = [("spearman", True, -12, 20), ("skullbeak", True, -52, -4), ("skullbeak", False, 106, -8), ("gargoyle", False, 110, 20)]
    for name, flip, x, y in sorted(crowd, key=lambda c: c[3]):
        a = figure(name, flip); eyes = (a[..., 0] > 150) & (a[..., 1] < 90) & (a[..., 3] > 0)
        a = rim(shade(a, 0.34), "cc7a34", 1 if x < 60 else -1, 0, 0.6); a[eyes, :3] = hexes("ff3a22")[0]
        put(figs, a, x, y)
    put(figs, rim(rim(shade(hero, 1.3), "ffd98a", 1, -1, 0.6), "ffd98a", -1, -1, 0.6), 80 - hero.shape[1] // 2, 25)
    l = light(0.6 * np.exp(-np.hypot((X - 80) * .9, Y - 52) / 30) * (Y < 98), "ffb04a", 4)
    return s, l, fade_figures(figs, 76, 100, "0e0a08")


sheet = Image.new("RGBA", (N * 3, N * 2))
for i, scene in enumerate((treasure, abyss, trial, bounty, rush, survival)):
    cell = Image.new("RGBA", (N, N))
    for layer in scene(): cell.alpha_composite(Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA"))
    sheet.paste(cell, (i % 3 * N, i // 3 * N))
sheet.convert("RGB").quantize(256, dither=Image.Dither.NONE).convert("RGB").save(OUT, optimize=True)
