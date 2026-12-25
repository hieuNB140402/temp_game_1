"""The scenery of the pages before a mode starts (ScenePage in the game): the wall and the wanted paper of the Bounty Hunt, the tiers of the Trial Tower, the
war banners of the Boss Rush, the three vault gates of the Treasure Hunt, the curse tablets, and two tall backdrops.
POSTER_N=600 <venv python> -I art_src/ui_modes/scenes.py <project> <out dir>
Writes mode_scenes.png (cells: CELLS below, SceneArt.CELLS in the game holds the same numbers), scene_wall.png, scene_crypt.png (270 x 600) and scene_floor.png (270 x 240). One art pixel is
4 px on a 1080 screen, the pixel of the backgrounds; flat tones with a 4 x 4 dither. Paper, tier and banner are lit from the upper left."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from poster_kit import *

OUT = sys.argv[2]
CELLS = {"PAPER": (0, 0, 124, 196), "BANNER": (124, 0, 60, 150), "TIER": (184, 0, 48, 40), "ROOF": (184, 40, 120, 50), "SCRAP": (184, 90, 66, 60),
         "GATE_1": (0, 196, 82, 190), "GATE_2": (82, 196, 82, 190), "GATE_3": (164, 196, 82, 190), "SLAB": (246, 196, 78, 66), "SLAB_ON": (246, 262, 78, 66)}
sheet = np.zeros((386, 324, 4))


def cell(name, c):
    x, y, w, h = CELLS[name]; sheet[y:y + h, x:x + w] = c[:h, :w]


def cut(c, m): c[~m] = 0; return c


def paper(w, h, seed, k=1.0):
    e = noise(seed, 3) * 3.2 + noise(seed + 4, 11) * 1.6
    m = (X > e) & (X < w - 1 - e * .9) & (Y > e * .7) & (Y < h - 2 - e)
    inner = (X > e + 3) & (X < w - 4 - e) & (Y > e * .7 + 3) & (Y < h - 5 - e)
    t = (0.76 + 0.30 * (noise(seed + 1, 15) - .5) + 0.16 * (noise(seed + 2, 3) - .5) - 0.16 * np.hypot((X - w * .45) / w, (Y - h * .4) / h)) * k
    for fold in (h * .34, h * .68): t = np.where(np.abs(Y - fold - (X - w / 2) * .02) < .8, t * .82, np.where(np.abs(Y - fold - 1.2 - (X - w / 2) * .02) < .8, t * 1.07, t))
    t = np.where(inner, t, t * .62)
    stain = np.exp(-((np.hypot(X - w * .82, Y - h * .86) - 15) / 1.6) ** 2) * (noise(seed + 7, 4) > .35)
    c = ramp(t - .14 * stain, "241610 3e281a 5c3f28 7b5a3a 9c7850 bb9768 d4b483 e6cb9c")
    sh = np.roll(np.roll(m, 2, 0), 1, 1) & ~m
    c = cut(c, m | sh); c[sh] = [8, 5, 6, 150]
    return c, m


c, m = paper(122, 194, 51)
ink = hexes("3a1f16")[0]
fr = (np.maximum(np.abs(X - 61) - 46, np.abs(Y - 68) - 38))   # the frame of the likeness: a double line, dark inside
c[(np.abs(fr) < 1) | (np.abs(fr - 3) < .6) & (noise(61, 3) > .3)] = np.append(ink, 255)
d = ramp(np.clip(.62 - np.hypot(X - 61, Y - 62) / 74, .05, 1) + .1 * (noise(63, 4) - .5), "120b0b 1d1211 2b1c18 3c2820 4e362a"); q = fr < -1; c[q] = d[q]
for nx, ny in ((61, 5),):   # the nail that holds it
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 9: c[ny + dy, nx + dx] = np.append(hexes("8d8996" if dx + dy < -1 else "5a5763" if dx + dy < 2 else "2b2932")[0], 255)
    c[ny - 2, nx - 1] = np.append(hexes("d8d4de")[0], 255)
cell("PAPER", c)
c, m = paper(64, 58, 151, .92)
for dy in range(-2, 3):
    for dx in range(-2, 3):
        if dx * dx + dy * dy <= 4: c[5 + dy, 32 + dx] = np.append(hexes("8d8996" if dx + dy < 0 else "4a4752")[0], 255)
cell("SCRAP", c)

# the banner: grey cloth that the game dyes, a pole over it, a torn foot
w, h = 60, 150
fold = .5 + .28 * np.sin((X + 2 * np.sin(Y / 17)) / 4.6) + .1 * np.sin(X / 2.1 + Y / 30)
tip = 118 + 24 * (1 - np.abs(X - 29.5) / 25) - 7 * noise(81, 3)[0][None, :]
m = (np.abs(X - 29.5) < 25.5 - 1.4 * noise(82, 5)[:, :1]) & (Y > 9) & (Y < tip)
t = fold * (1 - .35 * np.clip((Y - 60) / 90, 0, 1)) * (.9 + .2 * noise(83, 3))
t = np.where((np.abs(X - 29.5) > 21) & (np.abs(X - 29.5) < 23.2) | (tip - Y > 4) & (tip - Y < 6.5), t + .3, t)
c = cut(ramp(t, "1c1c20 303036 484850 62626c 80808c a2a2ae c8c8d2"), m)
pole = (Y > 4) & (Y < 9); p = ramp(np.where(Y < 6, .8, np.where(Y < 8, .5, .2)), "18120e 33241a 5a3f28 86613a b88a52")
c[pole & (X < w)] = p[pole & (X < w)]
for x0 in (0, 54):
    k = (np.hypot(X - x0 - 2.5, Y - 6.5) < 4.2); p2 = ramp(np.clip(1 - np.hypot(X - x0 - 1, Y - 5) / 6, 0, 1), "2a1a10 6d4a22 b88a42 f0cd84"); c[k] = p2[k]
cell("BANNER", c)


def blocks(bw, bh, seed, base=.5, rough=.3):
    row = (Y // bh).astype(int); off = (row % 2) * bw // 2
    gx, gy = (X + off) % bw, Y % bh
    r = np.random.default_rng(seed).random((N, N)); tone = r[row, ((X + off) // bw).astype(int)]
    f = base + rough * (tone - .5) + .22 * (noise(seed, 3) - .5) + .14 * (noise(seed + 1, 13) - .5)
    f = np.where((gx < 1) | (gy < 1), .08, f); f = np.where((gy >= 1) & (gy < 2) | (gx >= 1) & (gx < 2), f + .13, f); f = np.where((gy > bh - 2) | (gx > bw - 2), f - .1, f)
    return f


STONE = "0b0d12 141821 1f2530 2d3542 3e4858 535f70 6d7a8a 8c98a4"
# a tier of the tower (a nine-patch: 14 columns either side stay) and its roof
f = blocks(12, 8, 91, .46) * (1 - .3 * (Y / 40))
f = np.where(X < 1.5, .72, np.where(X > 45.5, .1, f)); f = np.where((Y > 5) & (Y < 7), .1, f); f = np.where((Y >= 3) & (Y <= 5), .7, f)
c = ramp(f, STONE); gap = (Y < 3) & ((X % 12) > 7); c[gap] = 0; low = Y > 38.5; c[low & (X < 48)] = [11, 13, 18, 255]; cell("TIER", c)
half = 8 + (Y - 6) * 1.22
m = (np.abs(X - 60) < half) & (Y > 6) & (Y < 50)
f = np.where((Y % 6 < 1), .1, .42 + .2 * noise(95, 4) - .24 * (X - 60) / 60) * np.where(((X + (Y // 6 % 2) * 4) % 8) < 1, .5, 1)
c = cut(ramp(f, "0a0b11 151826 222841 32395a 474f74 646d92"), m)
sp = (np.abs(X - 60) < 1.2) & (Y < 10); c[sp] = np.append(hexes("8c98a4")[0], 255)
g = (np.hypot(X - 60, (Y - 34) * .8) < 6); gl = ramp(1 - np.hypot(X - 60, (Y - 35) * .8) / 7, "3a1c10 a14b18 f09a34 ffe08a"); c[g] = gl[g]; c[g & ((np.abs(X - 60) < .6) | (np.abs(Y - 34) < .6))] = [20, 14, 14, 255]
cell("ROOF", c)


# three gates, a pointed arch each: the grey crypts, the drowned cathedral, the vaults of fire
def gate(name, tones, seed, glow):
    w, h = 82, 190
    cx = 40.5; spring = 74
    def arch(r): return (np.abs(X - cx) < r) & (Y >= spring) | (Y < spring) & (np.hypot(X - cx - r * .55, Y - spring) < r * 1.55) & (np.hypot(X - cx + r * .55, Y - spring) < r * 1.55)
    wall = blocks(16, 11, seed, .44)
    f = wall * (.75 + .25 * noise(seed + 3, 20))
    c = ramp(f, STONE)
    o1, o2, o3 = arch(37), arch(32.5), arch(27)
    ring = ramp(.62 - .3 * (X - cx) / 40 + .18 * (noise(seed + 5, 3) - .5) - .25 * (((np.arctan2(Y - spring, X - cx) * 9).astype(int) % 2) == 0) * (Y < spring) * .4, STONE)
    c[o1] = ring[o1]; ring2 = ramp(.32 + .2 * (X - cx) / 40 + .1 * noise(seed + 6, 3), STONE); c[o2] = ring2[o2]
    depth = np.hypot((X - cx) / 1.0, (Y - 112) / 1.7)
    q = np.clip(1.05 - depth / 36, 0, 1) * (.72 + .5 * noise(seed + 7, 7, 1.6))
    steps = (Y > 128); q = np.where(steps, np.clip(.75 - (Y - 128) / 74, .08, 1) * np.where(((Y - 128) % 9) < 2, 1.25, .62) * (1 - .5 * np.abs(X - cx) / 40), q)
    if name == "GATE_2": q = np.where(steps, .3 + .34 * np.sin(X / 3.3 + 3 * noise(seed + 9, 9) + Y * .8) ** 4 * (1 - np.abs(X - cx) / 44) + .2 * np.exp(-np.abs(X - cx) / 9), q)
    if name == "GATE_3": q = np.where(~steps, np.maximum(q, .95 * np.clip((Y - 58 - 40 * noise(seed + 8, 7, 3)) / 66, 0, 1)), q)
    inside = ramp(q, tones); c[o3] = inside[o3]
    for px in (cx - 34.5, cx + 34.5):   # shafts and capitals
        k = (np.abs(X - px) < 3.6) & (Y > spring) & (Y < 184); s = ramp(.66 - (X - px) * .1, STONE); c[k] = s[k]
        for top in (spring - 1, 178): k = (np.abs(X - px) < 5.6) & (np.abs(Y - top) < 3.2); s = ramp(.72 - (Y - top) * .1, STONE); c[k] = s[k]
    edge = arch(28) & ~o3; c[edge] = np.append(hexes(glow)[0], 255)
    key = (np.abs(X - cx) < 5.5 - (Y - 34) * .12) & (Y > 26) & (Y < 41); s = ramp(.78 - (Y - 26) * .03, STONE); c[key] = s[key]
    for ex in (-2, 2): c[33:35, int(cx + ex)] = np.append(hexes(glow)[0], 255)
    ped = (Y > 183) & (X < w); s = ramp(np.where(Y < 185, .8, .4), STONE); c[ped] = s[ped]
    solid = o1 | key | ped
    for px in (cx - 34.5, cx + 34.5): solid |= (np.abs(X - px) < 3.6) & (Y > spring) & (Y < 184) | (np.abs(X - px) < 5.6) & ((np.abs(Y - spring + 1) < 3.2) | (np.abs(Y - 178) < 3.2))
    cell(name, cut(c, solid & (X < w) & (Y < h)))


gate("GATE_1", "0a0a0d 15161a 23262a 363b3d 4f5652 707a6c 98a084 c6c9a4", 101, "7e8a72")
gate("GATE_2", "060a10 0a141d 0f2430 163a48 1f5663 2f7a84 56a6a8 a4dcd2", 111, "3f8f96")
gate("GATE_3", "0d0506 220807 45100a 781f0c b23c10 e2701c f9ab3a ffe28a", 121, "d8601c")


def slab(name, lit):
    w, h = 78, 66
    e = 2.2 * noise(131, 4) + (np.minimum(X, w - 1 - X) + np.minimum(Y, h - 1 - Y) < 7) * 9
    d = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)) - e
    f = .44 + .22 * (noise(132, 3) - .5) + .24 * (noise(133, 14) - .5)
    f = np.where(d < 2, .74 - .5 * ((X + Y) > (w + h) / 2), f); f = np.where((d > 5) & (d < 6.2), .12, f); f = np.where((d >= 6.2) & (d < 7.2), f + .12, f)
    crack = np.abs(X - 60 - 6 * np.sin(Y / 6) - 5 * (noise(135, 5) - .5)) < .7; f = np.where(crack & (Y > 34), .08, f)
    c = ramp(f, "0a090d 14121a 211d29 302a3b 423a50 584e68 736883")
    if lit:
        rim_ = (d > 4.8) & (d < 6.4) | crack & (Y > 34); g = np.exp(-np.abs(d - 5.6) / 3.0)
        v = ramp(np.clip(f * .62 + g * .34 + .10 * np.exp(-np.hypot(X - 39, Y - 26) / 16), 0, 1), "0a090d 15101c 221730 322146 47305f 5f4279 7a5a94"); c = v
        hot = ramp(.55 + .6 * (noise(137, 3) - .4), "6a3f8c 8f5fb0 b98ad2 e4c6f0"); c[rim_] = hot[rim_]
    cell(name, cut(c, (d > 0) & (X < w) & (Y < h)))


slab("SLAB", False); slab("SLAB_ON", True)
Image.fromarray(np.clip(sheet, 0, 255).astype(np.uint8)).save(OUT + "/mode_scenes.png", optimize=True)

# the tall backdrops
pw = 27; plank = (X // pw).astype(int); r = np.random.default_rng(7).random(40)
grain = noise(141, 3, 9) * .5 + noise(142, 2, 22) * .5
f = .40 + .22 * (r[plank] - .5) + .30 * (grain - .5) - .1 * (noise(143, 40) - .5)
kn = np.zeros((N, N))
for kx, ky in ((14, 90), (70, 300), (122, 52), (178, 410), (230, 150), (40, 500), (205, 560)):
    q = np.hypot(X - kx, (Y - ky) * .6); kn = np.maximum(kn, np.where(q < 6, .5 + .5 * np.cos(q * 1.9), 0) * np.clip(1 - q / 7, 0, 1))
f = f - .28 * kn; f = np.where(X % pw < 1, .04, np.where(X % pw < 2, f + .1, f))
for by in (128, 372, 588):   # iron bands
    b = (np.abs(Y - by) < 6); f = np.where(b, .30 + .1 * (noise(145, 4) - .5) + .16 * (np.abs(Y - by + 5) < 1) - .2 * (np.abs(Y - by - 5) < 1), f)
lamp = np.exp(-np.hypot((X - 135) / 1.1, (Y - 210) / 1.8) / 150)
f = f * (.42 + .72 * lamp)
c = ramp(f, "0a0607 140c0b 211411 311e17 442a1e 5a3926 714a30")
for by in (128, 372, 588):
    b = np.abs(Y - by) < 6; i = ramp(f * 1.5, "08090c 10131a 1b2029 29303c 3a4350 505a68"); c[b] = i[b]
    for nx in range(13, 270, pw):
        q = np.hypot(X - nx, Y - by) < 2.6; s = ramp(np.clip(.9 - (X - nx + Y - by + 3) / 7, 0, 1), "14171d 343b46 666f7c a0a8b2"); c[q] = s[q]
Image.fromarray(c[:600, :270, :3].astype(np.uint8)).quantize(32).save(OUT + "/scene_wall.png", optimize=True)
# the floor before the gates: flagstones that grow towards the eye
d = 26.0 / (Y + 9); row = np.floor(np.log(1 / d + .4) * 5.2); u = (X - 135) * d * 1.35 + (row % 2) * 6
f = .52 + .22 * (np.random.default_rng(17).random((400, 400))[(row.astype(int) + 20) % 400, (np.floor(u / 12).astype(int) + 200) % 400] - .5) + .2 * (noise(221, 4, .5) - .5)
f = np.where((np.abs(np.diff(row, axis=0, prepend=row[:1])) > 0) | (np.abs(np.diff(np.floor(u / 12), axis=1, prepend=0)) > 0), .1, f)
f = f * np.clip(1.05 - Y / 190, .12, 1) * (.55 + .6 * np.exp(-((X - 135) / 110) ** 2)); f = np.where(Y < 2, .75, f)
c = ramp(f, "07080b 0d0f14 151820 20242e 2d333f 3d4552 525c69")
Image.fromarray(c[:240, :270, :3].astype(np.uint8)).quantize(32).save(OUT + "/scene_floor.png", optimize=True)
f = blocks(30, 17, 201, .46, .26) * (.48 + .8 * np.exp(-np.hypot((X - 135) / 1.0, (Y - 215) / 1.7) / 120))
f = np.where((np.abs(((X - 45) % 180) - 90) > 82), f * .55 + .05, f)
c = ramp(f, "07080b 0d0f14 151820 20242e 2d333f 3d4552 525c69")
Image.fromarray(c[:600, :270, :3].astype(np.uint8)).quantize(32).save(OUT + "/scene_crypt.png", optimize=True)
