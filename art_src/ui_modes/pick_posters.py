"""The pictures of the choices between two fights (RewardSheet, PickCard): the Crossroads, the pre-boss sanctuary and the Blood Contract, painted from the
game's own pictures like the posters of MODES and the ARCHIVE (poster_kit.py).
POSTER_N=168 <venv python> -I art_src/ui_modes/pick_posters.py <project> <out png>
One sheet of 168 x 120 cells, four in a row, in the order of PickCard.SCENES: campfire, bonfire, altar, merchant; whetstone, greed, razor, decline.
The figure stands in the middle 100 columns and the upper 72 rows (a tall card shows only those); under it the picture runs out into INK."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from poster_kit import *

OUT = sys.argv[2]
H = 120
INK = "121017"
ICONS = "art_src/ui_icons/source64/"
M = N // 2
NOISE = noise(311, 5)


def scene(field, colours): return ramp(foot(field, 66, 90), INK + " " + colours)
def dark(figs): return fade_figures(figs, 66, 86, INK)
def glow(x, y, r, colour, k=0.6): return light(k * np.exp(-np.hypot(X - x, Y - y) / r) * (Y < 82), colour)
def middle(a, x=M): return x - a.shape[1] // 2


def dot(c, x, y, col, w=1, h=1):
    c[y:y + h, x:x + w] = np.append(hexes(col)[0], 255)


def flame(i, k, recolour=None):
    """Frame i of the torch of Home, k times its size; `recolour` maps its warm tones by brightness."""
    s = np.array(Image.open(f"{PROJECT}/assets/sprites/ui/home_torch.png").convert("RGBA")).astype(float)
    a = s[i // 10 * 28:i // 10 * 28 + 28, i % 10 * 16:i % 10 * 16 + 16]
    a[..., 3] = np.where(a[..., 3] > 90, 255, 0)
    ys, xs = np.nonzero(a[..., 3]); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if recolour:
        t = hexes(recolour); v = a[..., :3] @ np.array([.5, .4, .1]); q = np.clip(v / 215 * len(t), 0, len(t) - 1).astype(int); a[..., :3] = t[q]
    return np.repeat(np.repeat(a, k, 0), k, 1)


def ground(f, y0, k=0.26, seed=5):
    return np.where(Y > y0, k + 0.30 * np.exp(-np.hypot((X - M) * .55, (Y - y0 - 6) * 1.5) / 26) + .16 * (noise(seed, 5, .3) - .5), f)


def logs(c, y, lit):
    for x0, x1, dy, tone in [(-22, 18, 4, "4a2c1a"), (-16, 22, 0, "5c3820"), (-12, 12, 6, "3a2114")]:
        n = x1 - x0
        for i in range(n):
            yy = y + dy + round((i - n / 2) * (.16 if dy != 4 else -.16))
            dot(c, M + x0 + i, yy, tone, 1, 5); dot(c, M + x0 + i, yy, lit if (i // 3) % 4 == 0 else "7a4c2a")
        for e in (x0, x1 - 1): dot(c, M + e, y + dy + round((e - x0 - n / 2) * (.16 if dy != 4 else -.16)), "a8713e", 2, 5)


def stones(c, y, tones):
    for i, x in enumerate((-34, -27, -19, 18, 26, 33)):
        w = 7 + i % 3
        for r in range(5):
            half = w // 2 - (r == 0)
            for q in range(-half, half + 1): dot(c, M + x + q, y + r + (i % 2) * 2, tones[0] if r == 0 else tones[1] if r < 3 else tones[2])


def campfire():
    f = 0.08 + 0.80 * np.exp(-np.hypot((X - M) * .8, Y - 42) / 30) + 0.14 * (noise(301, 18, .5) - .5)
    for x, w, seed in [(14, 5, 1), (36, 3, 2), (134, 4, 3), (156, 6, 4)]: f = np.where((np.abs(X - x - 5 * (noise(310 + seed, 14) - .5) * 2) < w * (.5 + Y / 90)) & (Y < 62), .06, f)
    s = scene(ground(f, 60), "1c120c 341d10 552d14 7e4218 ad611d d98a2e f7c463")
    c = empty(); logs(c, 57, "ffb04a"); 
    for i, k, x in [(12, 1, -13), (27, 1, 13), (22, 2, -7), (16, 2, 7), (6, 2, 0)]:
        a = flame(i, k); put(c, a, M + x - a.shape[1] // 2, 62 - a.shape[0])
    stones(c, 63, ("8a7462", "54443a", "2c2320"))
    return s, glow(M, 38, 26, "ff9a3a", .45), dark(c)


def bonfire():
    f = 0.10 + 0.80 * np.exp(-np.hypot((X - M) * .8, Y - 36) / 34) + 0.30 * rays(M, 40, 14, 3, 96) + 0.10 * (noise(302, 16, .5) - .5)
    s = scene(ground(f, 60), "0c1420 122540 1b3e66 2a6191 4a8fbd 86c4e0 d8f3fb")
    c = empty()
    for i, k, x in [(12, 2, -15), (27, 2, 15), (6, 3, 0)]:
        a = flame(i, k, "123a78 1f62b4 3b95e0 7fcbf5 d6f4ff ffffff"); put(c, a, M + x - a.shape[1] // 2, 66 - a.shape[0])
    for y in range(8, 60):   # the sword that stands in the holy fire
        dot(c, M - 2, y, "eef6fb"); dot(c, M - 1, y, "b9ccd8", 2); dot(c, M + 1, y, "7d92a4")
    dot(c, M - 9, 18, "d9a13a", 19, 3); dot(c, M - 9, 20, "8a5a1c", 19); dot(c, M - 2, 6, "5a3a22", 4, 12); dot(c, M - 3, 3, "f0c25a", 6, 4)
    stones(c, 63, ("93a6b4", "4d5c6a", "27303a"))
    return s, glow(M, 38, 28, "7fd0ff", .45), dark(c)


def altar():
    f = 0.08 + 0.55 * np.exp(-np.hypot(X - M, Y - 28) / 30) + 0.34 * rays(M, 28, 16, 8, 90) + 0.08 * (noise(303, 10) - .5)
    s = scene(f, "1a0a10 340d18 5c1420 8c1c26 bd3230 e4684a ffb98a")
    c = empty()
    for y in range(52, 92):
        half = 40 if y < 57 else 34
        for x in range(-half, half + 1): dot(c, M + x, y, "8d8290" if y == 52 else "5d5462" if y < 57 else "3c3542"); c[y, M + x, :3] *= (1.12 - .45 * abs(x + 6) / half) * (.88 + .24 * NOISE[y, M + x])
    for x, l in [(-27, 13), (-19, 8), (-6, 17), (3, 10), (14, 15), (25, 9)]: dot(c, M + x, 53, "c41c26", 3, l); dot(c, M + x, 53, "ff5a4a", 1, l - 3)
    dot(c, M - 28, 52, "e0303a", 57)
    a = pic(ICONS + "11_skull.png", tall=44); put(c, rim(rim(shade(a, 1.0), "ff8a6a", 1, -1, .7), "ff8a6a", -1, -1, .5), middle(a), 9)
    for x, h in [(-36, 11), (-30, 6), (30, 7), (36, 12)]:
        for y in range(52 - h, 52): dot(c, M + x - 1, y, "e9d9b4" if y > 53 - h else "fff3cf", 3)
        dot(c, M + x, 48 - h, "ffd067", 1, 4); dot(c, M + x, 47 - h, "f9922c")
    return s, np.maximum(glow(M, 28, 24, "ff4a3a", .4), 0), dark(c)


def merchant():
    f = 0.09 + 0.60 * np.exp(-np.hypot((X - M - 14) * .8, Y - 34) / 32) + 0.16 * (noise(304, 20, .4) - .5)
    s = scene(ground(f, 62, .22), "10130f 1e2418 353c22 57572a 86783a b99a4c ecc877")
    c = empty(); a = pic(ICONS + "06_shop.png", tall=66); put(c, rim(shade(a, 1.12), "ffdf9a", 0, -1, .4), middle(a), 4)
    for x, y in [(-42, 62), (40, 63)]:
        b = pic(ICONS + "05_bag.png", tall=20); put(c, shade(b, 1.0), M + x - 10, y - 12)
    return s, glow(M + 28, 34, 20, "ffc45a", .6), dark(c)


def whetstone():
    f = 0.09 + 0.60 * np.exp(-np.hypot((X - M) * .9, Y - 40) / 30) + 0.08 * (noise(305, 9) - .5)
    s = scene(ground(f, 62, .24), "11151a 1d2630 30404e 4b6170 748f9c a9c2c8 e8f4f2")
    c = empty()
    for y in range(50, 74):
        half = 34 - (y < 53) * 3
        for x in range(-half, half + 1): dot(c, M + x, y, "9aa2a8" if y == 50 else "6d757c" if y < 56 else "454b52"); c[y, M + x, :3] *= (1.1 - .4 * abs(x + 6) / half) * (.86 + .28 * NOISE[y, M + x])
    a = pic(ICONS + "12_sword.png", tall=58); put(c, rim(shade(a, 1.2), "ffffff", -1, -1, .5), middle(a, M + 2), 3)
    for x, y, b in [(-12, 44, 3), (-20, 38, 1), (-6, 36, 1), (-26, 46, 1), (-16, 30, 0), (-2, 46, 1), (8, 41, 0)]: star(c, M + x, y, "ffe08a", b)
    return s, glow(M - 12, 44, 14, "ffc45a", .7), dark(c)


def greed():
    f = 0.10 + 0.66 * np.exp(-np.hypot((X - M) * .9, Y - 34) / 30) + 0.30 * rays(M, 36, 18, 4, 90)
    s = scene(ground(f, 62, .3), "1c0e08 38170c 62260f 933c14 c4661f eb9d3a ffd97e")
    c = empty(); a = pic("assets/sprites/ui/big/coin.png", tall=22)
    for x, y in [(-38, 50), (-22, 56), (24, 55), (40, 50), (0, 60)]: put(c, shade(a, .95), M + x - a.shape[1] // 2, y)
    b = pic("assets/sprites/ui/big/chest_gold.png", tall=56); put(c, rim(b, "ffe9a8", 0, -1, .5), middle(b), 4)
    return s, glow(M, 34, 26, "ffb03a", .4), dark(c)


def razor():
    f = 0.08 + 0.55 * np.exp(-np.hypot(X - M, Y - 34) / 28) + 0.10 * (noise(307, 12) - .5)
    d = np.abs((X - M) * .8 + (Y - 34) * .6); f += 0.45 * np.clip(1 - d / 4, 0, 1) * np.exp(-np.hypot(X - M, Y - 34) / 60)
    s = scene(f, "180a12 300e1e 54122c 84183a b82a48 e65c64 ffb0a4")
    c = empty(); a = pic(ICONS + "09_swords.png", tall=62); put(c, rim(shade(a, 1.1), "ffd0c8", 0, -1, .5), middle(a), 5)
    b = pic(ICONS + "13_drop.png", tall=24); put(c, b, middle(b), 52)
    return s, glow(M, 34, 24, "ff4a5a", .4), dark(c)


def decline():
    f = 0.10 + 0.62 * np.exp(-np.hypot((X - M) * .8, (Y - 30)) / 34) + 0.14 * (noise(308, 22, .35) - .5)
    f = np.where((Y > 56) & (np.abs(X - M) < 8 + (Y - 56) * .8), .58 - (Y - 56) * .008, f)
    s = scene(f, "0e1216 1a2129 2c3641 465361 6b7b88 9caab2 d6dedf")
    c = empty(); a = pic(ICONS + "08_torii.png", tall=62); put(c, rim(shade(a, .95), "d6dedf", 0, -1, .5), middle(a), 5)
    return s, glow(M, 34, 26, "cfe0ea", .35), dark(c)


sheet = Image.new("RGBA", (N * 4, H * 2))
for i, paint in enumerate((campfire, bonfire, altar, merchant, whetstone, greed, razor, decline)):
    cell = Image.new("RGBA", (N, N))
    for layer in paint(): cell.alpha_composite(Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA"))
    sheet.paste(cell.crop((0, 0, N, H)), (i % 4 * N, i // 4 * H))
rgb = sheet.convert("RGB").quantize(256, dither=Image.Dither.NONE).convert("RGB")
px = np.array(rgb); flat = np.array(sheet.convert("RGB"))
for r in range(2): px[r * H + 92:r * H + H] = hexes(INK)[0]
Image.fromarray(px).save(OUT, optimize=True)
