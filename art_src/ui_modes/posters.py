"""The six posters behind the tiles of the MODES screen, painted from the game's own pictures (whole figures of ui/archive, Aldric's 64 x 64, the chest).
POSTER_N=352 <venv python> -I art_src/ui_modes/posters.py <project> <out png>
The sheet's cells are CELLS below (ModePoster.CELLS in the game holds the same numbers): half a row wide, or a whole row. A scene is three layers laid on one another: the
scenery, the figures' light and the figures; they stand still in the game (the owner asked for still pictures). One art pixel is 4 px on a 1080 screen, the pixel of the background.
Each scene is a field of light turned into a short ramp of flat tones with a 4 x 4 dither. The name stands on the dark foot, the last 24 rows.
A scene counts from its own origin (OX, OY): 80 is its middle, 0 to 100 the figures."""
import os
import sys
os.environ["POSTER_N"] = "352"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import poster_kit as kit
from poster_kit import *

OUT = sys.argv[2]
OX, OY = 96, 20
_put, _star, _noise = kit.put, kit.star, kit.noise
AX, AY = kit.X, kit.Y


def put(canvas, a, x, y): _put(canvas, a, x + OX, y + OY)


def star(c, x, y, col, big=1): _star(c, x + OX, y + OY, col, big)


def noise(seed, cell, sy=1.0):   # counted from the canvas: it has no negative side
    kit.X, kit.Y = AX, AY
    out = _noise(seed, cell, sy)
    kit.X, kit.Y = X, Y
    return out


X, Y = AX - OX, AY - OY
kit.X, kit.Y = X, Y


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
        if y < 138 and -90 < x < 250: coins.append((y, x))
    chest = shade(pic("assets/sprites/ui/big/chest.png", half=True), 1.22)
    def coin(y, x):
        t = rng.random(); k = np.clip(1.15 - (y - 64) / 40, 0.12, 1)
        for (dx, dy, c) in [(-2, 0, "a86a18"), (-1, 0, "f0b93a"), (0, 0, "ffdc72"), (1, 0, "d99a2b"), (2, 0, "7c4a12"), (-1, -1, "ffe58a"), (0, -1, "ffe58a"), (1, -1, "e5ab35"), (-1, 1, "7c4a12"), (0, 1, "8a5414"), (1, 1, "5a330e")]:
            px, py = int(x) + dx, int(y) + dy
            if 0 <= px + OX < N and 0 <= py + OY < N: figs[py + OY, px + OX, :3] = hexes(c)[0] * k * (0.8 + 0.3 * t); figs[py + OY, px + OX, 3] = 255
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
    for name, flip, x, y in [("gargoyle", True, -46, 10), ("skullbeak", False, 128, -2)]:   # what waits on the ledges
        w = figure(name, flip); eyes = (w[..., 0] > 150) & (w[..., 1] < 90) & (w[..., 3] > 0)
        w = rim(shade(w, 0.30, "33174f", 0.35), "8a3fd0", 1 if x < 60 else -1, 0, 0.65); w[eyes, :3] = hexes("e9a2ff")[0]
        put(figs, w, x, y)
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
        s[OY + wy - 3:OY + wy + 2, OX + wx - 1:OX + wx + 1, :3] = hexes("ffc45a")[0]; s[OY + wy - 4, OX + wx - 1:OX + wx + 1, :3] = hexes("c9742a")[0]
        glow = np.maximum(glow, np.exp(-np.hypot(X - wx, Y - wy + 1) / 3.2))
    g = figure("gargoyle")
    figs = empty()
    put(figs, rim(shade(g, 1.35, "33506f", 0.18), "b0d3de", -1, -1, 0.8), 112, 14)
    put(figs, rim(shade(figure("spearman", True), 1.1, "33506f", 0.3), "b0d3de", 1, -1, 0.8), -34, 20)
    for bx, by in [(24, 22), (34, 15), (18, 34), (112, 14), (-20, 12), (186, 18), (174, 10)]:   # bats against the sky
        for dx, dy in [(-3, -1), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, -1)]: figs[OY + by + dy, OX + bx + dx] = [9, 12, 18, 255]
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
            if d < 9: figs[OY + yy, OX + xx] = np.append(hexes("8e1118")[0], 255)
    for nx, ny in ((45, 9), (117, 7)):
        s[OY + ny - 2:OY + ny + 2, OX + nx - 2:OX + nx + 2, :3] = hexes("2b2730")[0]; s[OY + ny - 2, OX + nx - 2:OX + nx + 1, :3] = hexes("9b97a6")[0]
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
    for top, bottom, w in ((-70, -56, 16), (-46, -30, 16), (-21, -3, 16), (4, 22, 16), (27, 50, 22)):   # the arena's arcades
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


CELLS = [(treasure, 124, 141, 0, 0), (bounty, 124, 141, 124, 0), (rush, 124, 141, 0, 141), (survival, 124, 141, 124, 141), (trial, 254, 121, 0, 282), (abyss, 254, 121, 0, 403)]   # scene, size, place
sheet = Image.new("RGBA", (254, 524))
for scene, wide, tall, x, y in CELLS:
    cell = Image.new("RGBA", (N, N))
    for layer in scene(): cell.alpha_composite(Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA"))
    left, top = OX + 80 - wide // 2, 12 if tall < 141 else 0   # a low cell loses sky
    sheet.paste(cell.crop((left, top, left + wide, top + tall)), (x, y))
sheet.convert("RGB").quantize(256, dither=Image.Dither.NONE).convert("RGB").save(OUT, optimize=True)
