"""What stands in the fight at an event between two nodes (EventBoard): the bound chest, the opened chests, the merchant's stall, the blood altar and the
stairs to the Abyss's next floors.
<venv python> -I art_src/ui_modes/event_props.py <out png>
Painted here, in the ruins' own stone, timber and iron; an art pixel is 4 px in the game, the backgrounds' own. One sheet of 136 x 100 cells, three in a row,
in the order of EventBoard.PROPS; a thing stands on row 92 in the middle of its cell. The light falls from the upper left; flames warm what is near them."""
import sys
import numpy as np
from PIL import Image

W, H, G = 136, 100, 92
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
ramp = lambda s: np.array([rgb(c) for c in s.split()])
MAT = [ramp(s) for s in (
    "08090c 11151b 1b222a 28313a 38434d 4c5963 66757e 8b9a9f",      # 0 stone
    "0b0706 170f0b 26190f 382616 4d3520 66482c 83603d a68255",      # 1 oak
    "07080a 101216 1b1e24 292d35 3c414b 555b66 7a818b a9afb4",      # 2 iron
    "1a0d05 361d09 5c3510 8a551a b57b28 d8a43c f0cb66 fff0b4",      # 3 gold
    "140304 2a0608 440a0d 610f13 82161a a52224 c63a36 e0685c",      # 4 blood
    "0d0709 1d0e12 30161b 451f24 5c2b2d 753b38 8f5147 a96f5e",      # 5 old wine cloth
    "14100c 2a221a 473b2d 6a5a44 8d7a5d ae9a78 cfbd98 ebdfbe",      # 6 bone and wax
    "050508 0a0a0f 111118 191a23 242630 32353f 454954 5f646e",      # 7 the merchant's robe
    "0a0a07 15170d 232713 343a1b 485026 5f6833 7a8345 9aa060",      # 8 moss
    "07040d 120a20 221238 3a1f5c 563089 7a4bb4 a47bd6 d6bdf2",      # 9 violet
    "0a0d10 13211f 1e3a35 2c5a4f 417d6b 63a38c 95c7ae d0ecd8")]     # 10 old glass
HOT = ramp("2a1008 4a1d0c 743012 a24c1b cc7328 e99b41 f7c56c ffecb0")
STONE, OAK, IRON, GOLD, BLOOD, CLOTH, BONE, ROBE, MOSS, VIOLET, GLASS = range(11)
Y, X = np.mgrid[0:H, 0:W].astype(float); X -= W / 2
rnd = lambda k, seed: np.random.default_rng(seed).random(997)[np.mod(np.asarray(k).astype(int), 997)]


def noise(seed, cx, cy=None):
    cy = cy or cx; g = np.random.default_rng(seed).random((130, 130)); a, b = (X + 200) / cx % 128, (Y + 200) / cy % 128
    i, j = a.astype(int), b.astype(int); u, v = a - i, b - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v


class Thing:
    def __init__(s): s.t = np.full((H, W), -1.); s.m = np.zeros((H, W), int); s.w = np.zeros((H, W)); s.keep = np.zeros((H, W), bool)

    def lay(s, on, tone, mat, keep=False):
        s.t = np.where(on, tone, s.t); s.m = np.where(on, mat, s.m); s.keep = np.where(on, keep, s.keep)

    def shade(s, on, k): s.t = np.where(on & (s.t >= 0) & ~s.keep, s.t * k, s.t)

    def light(s, x, y, rx, ry=None, k=.9, up=.16):
        g = np.exp(-(((X - x) / rx) ** 2 + ((Y - y) / (ry or rx)) ** 2)); s.w += k * g; s.t = np.where((s.t >= 0) & ~s.keep, s.t + up * g, s.t)

    def picture(s, shadow=60):
        on = s.t >= 0; q = np.clip(np.floor(np.clip(s.t, 0, 1.2) * 8), 0, 7).astype(int); a = np.zeros((H, W, 4)); w = np.floor(np.clip(s.w, 0, .75) * 6) / 6
        base = np.stack(MAT)[s.m, q]; a[..., :3] = np.where(s.keep[..., None], base, base * (1 - w[..., None]) + HOT[q] * w[..., None]); a[..., 3] = 255 * on
        rim = ~on & (np.roll(on, 1, 0) | np.roll(on, -1, 0) | np.roll(on, 1, 1) | np.roll(on, -1, 1)); a[rim] = [7, 8, 11, 255]
        r = np.hypot(X / shadow, (Y - G + 1) / (shadow * .13)); m = (r < 1) & (a[..., 3] == 0); a[m] = np.c_[np.zeros((m.sum(), 3)) + [5, 6, 9], 70 * np.ceil((1 - r[m]) * 3)]
        return a


box = lambda x0, y0, x1, y1: (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)


def masonry(bw, bh, seed, x0=0., y0=0., base=.40):
    """Courses of cut stone, each block its own tone, lit along the top and left, worn at the corners."""
    r = np.floor((Y - y0) / bh); fy = (Y - y0) / bh - r; o = np.where(r % 2, .5, 0.) + (rnd(r + 40, seed) - .5) * .3
    c = np.floor((X - x0) / bw + o); fx = (X - x0) / bw + o - c; k = c * 31 + r * 57 + 300
    t = base + .20 * (rnd(k, seed + 1) - .5) + .22 * (noise(seed + 2, 5) - .5) + .10 * (noise(seed + 3, 2) - .5)
    t += .13 * ((fy * bh < 1) | (fx * bw < 1)) - .08 * (fy * bh > bh - 2.01)
    j = (fy * bh >= bh - 1) | (fx * bw >= bw - 1); return np.where(j, .07 + .06 * noise(seed + 4, 7), t)


def planks(seed, step, vertical=False, base=.42):
    a, b = (X, Y) if vertical else (Y, X); k = np.floor((a + 200) / step); f = (a + 200) / step - k
    g = noise(seed, 1.2, 9) if vertical else noise(seed, 9, 1.2)
    t = base + .16 * (rnd(k, seed) - .5) + .34 * (g - .5) + .10 * (f * step < 1); return np.where(f * step >= step - 1, .08, t)


def chain(o, pts, sag=0, tone=0.):
    """Forged links: one seen flat with its hole, the next on edge."""
    p = np.array(pts, float); d = np.hypot(*(p[1] - p[0])); n = max(2, int(round(d / 3.6)))
    for i in range(n + 1):
        u = i / n; x, y = p[0] + (p[1] - p[0]) * u; y += sag * 4 * u * (1 - u); dx, dy = p[1] - p[0]; dy += sag * 4 * (1 - 2 * u); l = np.hypot(dx, dy); dx, dy = dx / l, dy / l
        a, b = (X - x) * dx + (Y - y) * dy, -(X - x) * dy + (Y - y) * dx
        if i % 2 == 0:
            r = np.hypot(a / 3.4, b / 2.5); o.lay(r < 1.28, .02, IRON); o.lay(r < 1, .50 + tone - .16 * np.sign(b * abs(dx) + a * dy) + .1 * (noise(9, 3) - .5), IRON); o.lay((np.abs(a) < 1.6) & (np.abs(b) < .75), .03, IRON)
        else: o.lay((np.abs(a) < 3.1) & (np.abs(b) < 1.6), .02, IRON); o.lay((np.abs(a) < 2.6) & (np.abs(b) < .8), .62 + tone, IRON)


def candles(o, x, y, sizes):
    for dx, h, w in sizes:
        x0 = x + dx; m = box(x0, y - h, x0 + w - 1, y); o.lay(m, .72 - .20 * (X - x0) / w - .16 * (Y > y - 2) + .1 * (Y <= y - h), BONE)
        o.lay(box(x0 + w - 1, y - h + 1, x0 + w - 1, y - h + 1 + h // 3), .9, BONE)      # wax that ran down
        fx = x0 + (w - 1) / 2; o.lay(box(np.floor(fx), y - h - 1, np.floor(fx), y - h - 1), .1, BONE)
        for r, (hw, c) in enumerate([(0, .62), (.6, .8), (.6, .97), (0, .8)]): o.lay((np.abs(X - np.floor(fx) - .5 * (hw > 0)) <= hw) & (Y == y - h - 5 + r), c, GOLD, True)
        o.light(fx, y - h - 3, 11, 10, .30, .09)


def skull(o, x, y, s=1.):
    r = np.hypot((X - x) / (4.6 * s), (Y - y + 4.5 * s) / (4.2 * s)); v = .66 - .10 * (X - x) / (4 * s) - .13 * (Y - y + 5 * s) / (4 * s)
    o.lay(r < 1, v, BONE); o.lay(box(x - 2.6 * s, y - 2.6 * s, x + 2.6 * s, y), v - .06, BONE)
    for e in (-1.9, 1.9): o.lay(np.hypot((X - x - e * s) / (1.35 * s), (Y - y + 3.6 * s) / (1.3 * s)) < 1, .06, BONE)
    o.lay((np.abs(X - x) < .6) & (np.abs(Y - y + 2 * s) < .7 * s), .1, BONE)
    for e in (-1.5, 0, 1.5): o.lay((np.abs(X - x - e * s) < .5) & (Y > y - 1.4 * s) & (Y <= y), .22, BONE)


def rubble(o, spots, seed, moss=True):
    for i, (x, w, h) in enumerate(spots):
        n = noise(seed + i, 3); m = (np.abs(X - x) / w) ** 2.6 + (np.abs(Y - G + h * .5) / (h * .62)) ** 2.6 < 1 + .5 * (n - .5); m &= Y <= G
        o.lay(m, .42 + .28 * (n - .5) - .20 * (X - x) / w * .7 - .30 * (Y - G + h * .5) / h, STONE)
        if moss: o.lay(m & (Y < G - h * .62) & (noise(seed + 20, 3) > .45), .46 + .3 * (n - .5), MOSS)


# --- the chests -----------------------------------------------------------------
def chest(state):
    """state: bound | cursed | plain (the last two opened, the hoard in them)."""
    o = Thing(); hw, top, seam = 34, G - 25, G - 25; cursed = state != "plain"; lid = 17
    side = np.where(X > 21, .72, 1.)      # the right end turns away from the light
    if state == "bound":
        c = np.clip(1 - np.abs(X / (hw + 1)) ** 7, 0, 1); d = (seam - Y) / lid                       # a barrel lid
        m = (np.abs(X) <= hw + 1) & (d >= 0) & (d <= .97 * c ** .3)
        o.lay(m, planks(21, 4.2, base=.40) * (.55 + .75 * d) , OAK)
    else:
        m = (np.abs(X) <= hw - 1 - .10 * (seam - Y)) & (Y >= seam - 25) & (Y < seam - 3); d = (seam - 3 - Y) / 22          # thrown back: its hollow inside
        o.lay(m, np.where((np.abs(X) > hw - 6) | (d > .84), .42, .10 + .10 * noise(22, 6, 2) + .10 * d), OAK); o.lay(m & (np.abs(np.abs(X) - 17) < 2.1), .30 + .1 * d, IRON); o.lay(m & (d > .88), .52, IRON)
        o.lay(box(-hw + 1, seam - 3, hw - 1, seam), .05, OAK)
        hill = seam + 1 - 9.5 * np.clip(1 - (X / 31) ** 2, 0, 1) ** .6 - 2.2 * (noise(31, 5) - .5); m = (Y >= hill) & (Y <= seam + 1) & (np.abs(X) < hw - 3)
        coin = (np.floor(X / 3 + np.floor(Y / 2) * .5) * 17 + np.floor(Y / 2) * 29 + 400); f = np.mod(X / 3 + np.floor(Y / 2) * .5, 1)
        o.lay(m, .40 + .46 * rnd(coin, 32) - .18 * (f > .66) + .16 * (Y < hill + 1.5), GOLD, True)
        for x, y, c in [(-13, 6, GLASS), (6, 9, BLOOD), (18, 4, VIOLET)]: o.lay(np.abs(X - x) + np.abs(Y - seam + y) < 2.6, .62 + .2 * (X < x) - .2 * (Y > seam - y), c, True)
    m = box(-hw, top, hw, G - 1); o.lay(m, planks(23, 6, base=.36) * side - .10 * (Y - top) / 25, OAK)
    for x in (-hw + 2, -17, 17, hw - 2):                                                               # iron straps, riveted
        up = box(x - 2, top, x + 2, G - 1); o.lay(up, .40 - .10 * np.sign(X - x) + .2 * (noise(24, 3) - .5), IRON)
        if state == "bound": o.lay(np.where(True, (np.abs(X - x) <= 2) & (Y < seam) & (o.t >= 0), False), .42 - .10 * np.sign(X - x) + .012 * (seam - Y) + .2 * (noise(24, 3) - .5), IRON)
        for y in ([seam - 12, seam - 5] if state == "bound" else []) + [seam + 6, seam + 13, seam + 20]: o.lay((np.abs(X - x) < .8) & (np.abs(Y - y) < .8) & (o.t >= 0), .86, IRON)
    o.lay(box(-hw - 1, seam, hw + 1, seam + 2), .55 - .22 * (Y - seam) / 2 + .2 * (noise(25, 3) - .5), IRON); o.lay(box(-hw - 1, seam + 3, hw + 1, seam + 3), .06, IRON)
    o.lay(box(-hw - 1, G - 3, hw + 1, G - 1), .34 - .1 * (Y - G + 3) + .2 * (noise(26, 3) - .5), IRON)
    for x in (-hw - 1, hw - 4): o.lay(box(x, G - 8, x + 5, G - 1), .44 - .06 * (X - x) + .2 * (noise(27, 3) - .5), IRON)
    if cursed:                                                                                         # what is shut in there seeps out
        o.lay((Y == seam - (0 if state == "bound" else -3)) & (np.abs(X) < hw - 1) & (noise(28, 5) > .42), .62 + .3 * (noise(28, 5) - .5), VIOLET, True)
        for x, l in [(-27, 9), (-9, 13), (8, 7), (25, 11)]: o.lay((np.abs(X - x - 1.2 * np.sin(Y / 2.2)) < .6) & (Y > seam + 2) & (Y < seam + 2 + l) & (noise(29, 3) > .30), .56 - .02 * (Y - seam), VIOLET, True)
    else: o.light(0, seam - 6, 30, 12, .5, .16)
    skull(o, -.5, seam + 9 if state != "bound" else seam + 8, 1.0) if cursed else (o.lay(box(-4, seam - 1, 4, seam + 8), .46 - .03 * X, IRON), o.lay((np.hypot(X, Y - seam - 3) < 1.3) | (box(-.6, seam + 3, .6, seam + 6)), .02, IRON))
    if state == "bound":
        chain(o, [(-hw - 3, seam - 9), (hw + 3, seam + 14)], 2); chain(o, [(-hw - 3, seam + 14), (hw + 3, seam - 9)], 2)
        for s in (-1, 1):
            chain(o, [(s * (hw + 3), seam + 14), (s * (hw + 19), G - 3)], 1.5, -.08)
            o.lay(box(s * (hw + 20) - 2, G - 9, s * (hw + 20) + 2, G), .42 - .1 * (X - s * (hw + 20)), IRON); o.lay(box(s * (hw + 20) - 3, G - 10, s * (hw + 20) + 3, G - 8), .66, IRON)
        o.lay(box(-5, seam - 1, 5, seam + 10), .02, IRON); o.lay(box(-4, seam, 4, seam + 9), .40 - .035 * X + .2 * (noise(30, 2) - .5), IRON)
        o.lay(np.abs(np.hypot(X / 3.4, (Y - seam + 1) / 4.6) - 1) < .26, np.where(Y < seam, .62, o.t), IRON); skull(o, 0, seam + 8.4, .9)
    elif cursed:
        chain(o, [(-hw - 22, G - 2), (-hw - 2, G - 1)], 0, -.05); chain(o, [(hw + 3, G - 1), (hw + 24, G - 2)], 0, -.05); chain(o, [(-14, G + 2), (12, G + 3)], 0)
    rubble(o, [(-hw - 9, 5, 5), (hw + 9, 4, 4)] if state != "bound" else [(-hw - 7, 4, 4)], 40)
    return o.picture(52)


# --- the merchant ---------------------------------------------------------------
def stall():
    o = Thing(); ty = G - 67
    o.lay(box(-39, ty + 14, 37, G - 22), .035 + .05 * noise(50, 9) , OAK)                                # the dark at the back
    for x, y, w in [(-34, G - 45, 24), (10, G - 45, 24)]:                                              # shelves with jars, books and a skull
        o.lay(box(x, y, x + w, y + 1), .34, OAK)
        for i, (dx, h, bw, c) in enumerate([(1, 6, 3, GLASS), (6, 8, 2, CLOTH), (9, 7, 2, MOSS), (12, 8, 2, BONE), (17, 5, 4, BLOOD)]):
            o.lay(box(x + dx, y - h, x + dx + bw, y - 1), .34 - .06 * (X - x - dx) + .12 * (Y == y - h), c)
    # the merchant: a hood with nothing to be seen in it but the lamp's light on a jaw of bone
    hy = G - 38; body = (np.abs(X) < 9 + (Y - hy - 7) * .55) & (np.abs(X) < 15) & (Y > hy + 4) & (Y < G - 20)
    fold = .42 + .10 * np.sin(X * 1.25 + Y * .10) + .14 * (noise(51, 2, 8) - .5) + .012 * X
    o.lay(body, fold, ROBE); hood = (np.hypot(X / 8.6, (Y - hy) / 9.5) < 1) | ((np.abs(X + 1.5 + (Y - hy + 9) * .15) < (Y - hy + 15) * .75) & (Y > hy - 14) & (Y < hy - 4))
    o.lay(hood, .54 + .022 * X - .012 * (Y - hy) + .10 * (noise(52, 2, 5) - .5), ROBE); face = np.hypot((X - .5) / 5.2, (Y - hy - 1.5) / 6.6); o.lay((face < 1.22) & hood, .66 + .02 * X, ROBE); o.lay(face < 1, .03, ROBE)
    for e in (-1, 2): o.lay((np.abs(X - e - .5) < .8) & (Y == hy), .74, GOLD, True)                       # two embers in the dark of it
    for s_ in (-1, 1): o.lay(np.hypot((X - s_ * 10) / 3.2, (Y - G + 26) / 2.2) < 1, .62 + .02 * X, BONE)    # his hands on the counter
    # posts, counter
    for x in (-42, 39): o.lay(box(x, ty + 10, x + 3, G), .44 - .07 * (X - x) + .3 * (noise(53, 1.2, 9) - .5), OAK); o.lay(box(x - 1, G - 4, x + 4, G), .34, IRON)
    o.lay(box(-46, G - 24, 44, G - 21), .62 - .09 * (Y - G + 24) + .3 * (noise(54, 11, 1) - .5), OAK); o.lay(box(-46, G - 20, 44, G - 20), .05, OAK)
    o.lay(box(-43, G - 19, 41, G - 1), planks(55, 7, True, .33) - .007 * (Y - G + 19), OAK)
    for y in (G - 16, G - 5): o.lay(box(-43, y, 41, y + 1), .40 + .2 * (noise(56, 3) - .5) - .1 * (Y - y), IRON)
    for x in range(-40, 42, 10): 
        for y in (G - 16, G - 5): o.lay((np.abs(X - x) < .6) & (np.abs(Y - y) < .6), .85, IRON)
    cl = (np.abs(X + 4) < 17 - .5 * np.sin(Y)) & (Y > G - 21) & (Y < G - 9 + 2.5 * np.sin(X * .9) + 2 * (noise(57, 3) - .5)); o.lay(cl, .42 + .16 * np.sin(X * .75) + .10 * (noise(58, 2, 6) - .5) - .012 * (Y - G + 21), CLOTH)   # a cloth over it
    o.lay(cl & (np.abs(np.hypot((X + 4) / 5, (Y - G + 15) / 4.4) - 1) < .2), .56, GOLD)                 # the ring of the dead sun on it
    # wares
    for x, h, c in [(-36, 8, GLASS), (-30, 6, BLOOD), (-25, 9, VIOLET)]:
        y = G - 25; o.lay(np.hypot((X - x) / 2.7, (Y - y + 2.4) / 2.7) < 1, .46 - .10 * (X - x) / 2 + .1 * (Y < y - 3), c); o.lay(box(x - .6, y - h, x + .6, y - 4), .5, c); o.lay(box(x - .6, y - h - 1, x + .6, y - h), .5, OAK); o.lay((X == x - 1.5) & (Y == y - 3), .95, c)
    skull(o, 17, G - 25, .95); candles(o, 24, G - 25, [(0, 5, 2), (3, 8, 2), (6, 3, 2)])
    for x, y in [(33, G - 25), (36, G - 26), (35, G - 28)]: o.lay(np.abs(X - x) + 1.6 * np.abs(Y - y) < 3, .55 - .1 * (X - x), GOLD)
    # the awning: old cloth, torn, hung in folds between the ribs
    yy = ty + 1.8 * np.cos(X / 7.5) + .006 * X * X * .4; low = ty + 19 + 3.2 * np.abs(np.sin(X / 7.6)) + 2.6 * (noise(59, 2.4) - .5) * 2
    aw = (np.abs(X + 1) < 40 + (Y - ty) * .52) & (Y > yy) & (Y < low); s = np.floor((X + 1) / (1 + (Y - ty) * .010) / 9.5) % 2
    o.lay(aw, .40 + .10 * np.sin((X + 1) / 9.5 * 2 * np.pi) + .20 * (noise(60, 3, 9) - .5) + .010 * (ty + 9 - Y) - .10 * (Y > low - 2), np.where(s > 0, CLOTH, BONE)); o.shade(aw & (s < 1), .66); o.shade(aw & (noise(61, 6, 8) > .70), .72)
    o.lay(aw & (noise(62, 4) > .86) & (Y > ty + 8), .03, OAK)                                          # holes
    o.lay((np.abs(X + 1) < 42) & (np.abs(Y - yy) < 1.2), .50 + .2 * (noise(63, 9, 1) - .5), OAK); under = (np.abs(X) < 38) & (Y >= low) & (Y < low + 4); o.shade(under, .55)
    for x, y, c in [(-33, 7, IRON), (-20, 5, BONE), (14, 6, IRON)]:                                     # things hung up: a key, bones, a hook
        o.lay((np.abs(X - x) < .5) & (Y > ty + 20) & (Y < ty + 23 + y), .55, c)
        o.lay(np.abs(np.hypot(X - x, Y - ty - 24 - y) - 1.6) < .8, .66, c)
    # the lantern on its hook, over the counter's end
    o.lay(box(43, ty + 14, 52, ty + 15), .45, IRON); o.lay(box(51, ty + 15, 51, ty + 19), .5, IRON)
    o.lay((np.abs(X - 51) <= 3) & (Y >= ty + 20) & (Y <= ty + 29), .34, IRON); o.lay((np.abs(X - 51) <= 2) & (Y >= ty + 22) & (Y <= ty + 27), .78 + .06 * (ty + 25 - np.abs(Y - ty - 25) - ty - 22), GOLD, True); o.lay((np.abs(X - 51) < 4 - np.abs(Y - ty - 19)) & (Y <= ty + 20) & (Y > ty + 16), .44, IRON); o.lay((X == 51.5) & (Y > ty + 21) & (Y < ty + 28), .2, IRON, True)
    o.light(51, ty + 25, 24, 24, .50, .14); o.light(8, G - 32, 24, 16, .12, .06)
    # sacks and a chest of tins beside it
    for x, w, h in [(-54, 8, 15), (-47, 6, 10)]:
        m = (np.abs(X - x) / w) ** 2.4 + (np.abs(Y - G + h * .45) / (h * .5)) ** 2.4 < 1; o.lay(m & (Y <= G), .40 - .020 * (X - x) * 1.4 - .014 * (Y - G + h) + .2 * (noise(64, 2, 5) - .5), BONE); o.shade(m, .72)
        o.lay((np.abs(X - x) < 3 + 1.2 * np.abs(Y - G + h - 1)) & (np.abs(Y - G + h) < 2.2), .36 + .1 * np.sin(X * 2), BONE); o.lay((np.abs(X - x) < 3) & (Y == G - h + 1), .5, OAK)
    return o.picture(62)


# --- the altar ------------------------------------------------------------------
def altar():
    o = Thing(); T = G - 30
    back = (np.maximum(np.hypot(X - 11, (Y - T + 20) * .95), np.hypot(X + 11, (Y - T + 20) * .95)) < 33) & (np.abs(X) < 22) & (Y < T) | ((np.abs(X) < 22) & (Y > T - 20) & (Y < T)); n = noise(70, 6)        # a pointed slab with the dead sun cut in it
    o.lay(back, masonry(13, 9, 71, 6, T) * .84 + .05, STONE); e = back & ~(np.roll(back, 3, 0) & np.roll(back, 2, 1) & np.roll(back, -2, 1)); o.lay(e, .56 - .010 * X + .2 * (n - .5), STONE)
    r = np.hypot(X, Y - T + 28); a = np.arctan2(Y - T + 28, X); rays = (np.abs(np.mod(a / np.pi * 8, 1) - .5) < .22) & (r > 11) & (r < 13.4 + 2 * (np.floor(a / np.pi * 8) % 2)); o.lay(back & rays, .62, STONE)
    o.lay(back & (np.abs(r - 8.2) < 1.3), .70 - .014 * X + .15 * (n - .5), STONE); o.lay(back & (r < 7), .05 + .05 * n, STONE)
    o.lay(back & (n > .60) & (Y > T - 13) & (np.abs(X) > 13), .40 + .4 * (n - .6), MOSS)
    o.lay(box(-48, G - 5, 48, G), masonry(15, 5, 72, 0, G - 5, .44), STONE); o.lay(box(-43, G - 10, 43, G - 6), masonry(12, 5, 73, 4, G - 10, .46), STONE)
    o.lay(box(-37, T + 5, 37, G - 11), masonry(10, 5, 74, 2, T + 5, .34), STONE)
    for x in (-25, -8.5, 8.5, 25):                                                                   # blind arches along the front
        f = np.abs(X - x); m = (f < 6) & (Y > T + 6 + 5.5 * (f / 6) ** 2.1) & (Y < G - 11); o.lay(m, .04 + .008 * (Y - T), STONE); rim = (f < 7.2) & (Y > T + 5 + 5 * (f / 7.2) ** 2.1) & (Y < G - 11) & ~m; o.lay(rim, .54 - .03 * (X - x) / 2, STONE)
    for x in (-25, 25): skull(o, x, G - 11, .9)
    o.lay(box(-42, T, 42, T + 4), .60 - .09 * (Y - T) + .22 * (noise(75, 5) - .5) - .0018 * X, STONE); o.lay(box(-42, T + 5, 42, T + 5), .05, STONE); o.lay((Y == T + 4) & (np.abs(X) < 42) & (noise(76, 3) > .72), .05, STONE)
    # blood: dried long ago, some of it fresh
    o.lay(box(-22, T - 1, 24, T) & (noise(77, 4) > .22), .52, BLOOD); 
    for x, l, w in [(-19, 14, 1), (-13, 7, .5), (-9, 21, 1), (0, 11, 1), (3, 26, 1), (11, 9, .5), (15, 18, 1), (21, 6, .5)]:
        m = (np.abs(X - x - .7 * np.sin(Y / 4 + x)) <= w) & (Y >= T) & (Y < T + l); o.lay(m, .44 - .009 * (Y - T) + .22 * (X < x) , BLOOD); o.lay((np.hypot(X - x - .7 * np.sin(Y / 4 + x), (Y - T - l) / 1.4) < w + .5), .56, BLOOD)
    o.lay((np.hypot((X - 2) / 17, (Y - G + 1.5) / 2.2) < 1) & (Y <= G) & (noise(78, 4) > .3), .34, BLOOD)
    # the bowl it is asked for
    cy = T - 9; bowl = (np.hypot(X / 9, (Y - cy) / 6) < 1) & (Y >= cy); o.lay(bowl, .66 - .024 * X + .16 * (noise(79, 2) - .5) - .02 * (Y - cy), IRON); o.lay(box(-2, cy + 5, 2, T - 2), .56 - .05 * X, IRON); o.lay(box(-6, T - 2, 6, T - 1), .66 - .02 * X, IRON)
    o.lay(np.hypot(X / 10, (Y - cy) / 2.6) < 1, .84 - .012 * X, IRON); o.lay(np.hypot(X / 8, (Y - cy) / 1.6) < 1, .50 + .16 * (np.abs(X + 3) < 3), BLOOD)
    for x, l in [(-7, 6), (5, 9)]: o.lay((np.abs(X - x) < .8) & (Y > cy) & (Y < cy + l), .60, BLOOD)
    candles(o, -38, T - 1, [(0, 9, 3), (4, 5, 2), (7, 12, 2), (11, 4, 2)]); candles(o, 27, T - 1, [(0, 5, 2), (3, 11, 3), (8, 7, 2)]); candles(o, -47, G - 6, [(0, 6, 2), (-3, 3, 2)]); candles(o, 44, G - 6, [(0, 4, 2), (3, 7, 2)])
    rubble(o, [(-55, 5, 5), (54, 4, 4)], 80); return o.picture(62)


# --- the way down ---------------------------------------------------------------
def shaft():
    o = Thing(); cy = G - 36; R, T = 24, 11                                                          # a pointed arch over the stairs
    arch = lambda k: np.where(Y < cy, np.maximum(np.hypot(X - k * .28, (Y - cy) * .92), np.hypot(X + k * .28, (Y - cy) * .92)) < k * 1.28, np.abs(X) < k) & (Y <= G)
    jag = noise(90, 6); wall = (np.abs(X) < 49 + 6 * (jag - .5)) & (Y > cy - 20 + np.abs(X) * .55 + 9 * (jag - .5) + 9 * (X > 26)) & (Y <= G); o.lay(wall, masonry(11, 6, 91, 3, G + 1, .33), STONE)
    o.lay(wall & (noise(92, 7) > .66) & (Y < cy + 12), .36 + .5 * (noise(93, 2) - .5), MOSS)
    big = arch(R + T); a = np.arctan2(Y - cy, X); v = np.where(Y < cy, a / np.pi * 15, Y / 7.0); f = np.mod(v, 1); k = np.floor(v) + 50 + 40 * (X > 0)
    s = .46 + .16 * (rnd(k, 94) - .5) + .2 * (noise(95, 4) - .5) - .0035 * X + .10 * (f < .16); s = np.where(f > .86, .07, s); o.lay(big, s, STONE); o.lay(big & ~arch(R + T - 1.6), .62 - .006 * X, STONE)
    o.lay(arch(R + 5) & ~arch(R + 3.4), .06, STONE); o.lay(arch(R + 3.4), .52 - .008 * X + .12 * (jag - .5), STONE); o.lay(arch(R + 1), .22, STONE)
    # inside: walls that go down into the dark, a cold light far below
    hole = arch(R); o.lay(hole, .02, STONE); deep = np.hypot(X / 13, (Y - G + 34) / 12)
    o.lay(hole & (np.abs(X) > 9 + (G - Y) * .10), masonry(8, 5, 96, 1, G + 1, .26) * np.clip((np.abs(X) - 6) / 20, .1, 1), STONE)
    for i in range(9):                                                                               # the stairs, nearest at the foot, smaller and darker down there
        z = i / 8; y0 = G - 34 * z ** .80; h = 5 - 2.8 * z; half = 24 - 13 * z; m = hole & (np.abs(X) < half) & (Y > y0 - h) & (Y <= y0); lit = 1 - .62 * z
        o.lay(m, (.24 + .16 * (noise(97 + i, 4) - .5)) * lit, STONE); worn = np.exp(-(X / 7) ** 2); o.lay(m & (Y <= y0 - h + 1 + (z < .45)), (.62 + .22 * (noise(98, 3) - .5) + .10 * worn) * lit, STONE)
    o.lay(hole & (np.abs(X) < 11) & (Y < G - 36) & (Y > cy - 13 + .10 * X * X), .10 + .007 * (Y - cy + 13) + .10 * (noise(99, 5) - .5), VIOLET)
    for y, w in [(G - 37, 9), (G - 34, 10), (G - 31, 7)]: o.lay(hole & (Y == y) & (np.abs(X) < w) & (noise(98, 3) > .35), .56, VIOLET, True)
    key = (np.abs(X) < 6 - .16 * (Y - cy + 42)) & (Y > cy - 43) & (Y < cy - 25); o.lay(key, .50 - .02 * X, STONE); o.lay(key & (np.abs(np.hypot(X, Y - cy + 35) - 3) < .8), .74, STONE); o.lay(key & (np.hypot(X, Y - cy + 35) < 2.2), .04, STONE)
    for x in (-32, 32):                                                                              # iron cressets, burning low
        o.lay(box(x - 1, cy + 6, x + 1, cy + 16), .40, IRON); m = (np.abs(X - x) < 5 - .5 * (Y - cy)) & (Y >= cy) & (Y < cy + 7); o.lay(m, .36 - .04 * (X - x) + .3 * ((X.astype(int) % 2) == 0), IRON); o.lay((np.abs(X - x) < 4.4) & (Y == cy + 1), .70, GOLD, True)
        for dx, h in [(-2.5, 5), (0, 10), (2.5, 6)]: o.lay((np.abs(X - x - dx - .8 * np.sin(Y / 2 + x)) < 1.9 * (Y - cy + h) / h) & (Y > cy - h) & (Y <= cy), np.clip(.50 + .045 * (Y - cy + h) - .10 * np.abs(X - x - dx), 0, .98), GOLD, True)
        o.light(x, cy - 2, 14, 15, .42, .12)
    chain(o, [(-23, cy - 2), (23, cy + 3)], 5, -.06)
    rubble(o, [(-53, 7, 7), (-44, 4, 4), (47, 6, 6), (56, 4, 4)], 100); skull(o, -36, G, .85); return o.picture(64)


if __name__ == "__main__":
    cells = [chest("bound"), chest("cursed"), chest("plain"), stall(), altar(), shaft()]; sheet = np.zeros((H * 2, W * 3, 4))
    for i, c in enumerate(cells): sheet[i // 3 * H:i // 3 * H + H, i % 3 * W:i % 3 * W + W] = c
    Image.fromarray(np.clip(sheet, 0, 255).astype(np.uint8), "RGBA").save(sys.argv[1], optimize=True)
