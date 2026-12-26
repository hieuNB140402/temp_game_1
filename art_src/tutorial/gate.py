"""The gate of the sanctuary (1-1) in the third cutscene of the tutorial (CutsceneGate): the Order of the Black Holy Sword built it, those who fled barred it from outside.
<venv python> -I art_src/tutorial/gate.py assets/sprites/tutorial/gate.png
Painted with the kit of the events (../ui_modes/event_props.py): an art pixel is 4 px. One column of cells: the front (300 x 200, a hole where the leaves are; the ground is
row 190), the hall behind it, the leaves from outside, the leaves from inside, the wall around them as it is seen from inside, the bar (120 x 20)."""
import sys, pathlib
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "ui_modes"))
import event_props as K
from event_props import STONE, OAK, IRON, GOLD, BLOOD, CLOTH, BONE, MOSS

W, H, G = 300, 200, 190
HALF, HIGH, SPRING = 42, 124, 64            # the opening


def canvas(w, h, g):
    K.W, K.H, K.G = w, h, g; K.Y, K.X = np.mgrid[0:h, 0:w].astype(float); K.X -= w / 2
    return K.X + .5, K.Y


X, Y = canvas(W, H, G); UP = G - Y          # UP: how high above the ground
n = K.noise; box = lambda x0, y0, x1, y1: (np.abs(X) >= x0) & (np.abs(X) <= x1) & (UP >= y0) & (UP <= y1)


def arch(half, high, spring=SPRING):
    """A pointed arch, two sides of a circle."""
    d = high - spring; r = (half * half + d * d) / (2 * half); dy = np.clip(UP - spring, 0, d)
    return (UP >= 0) & (UP <= high) & (np.abs(X) <= np.where(UP <= spring, half, half - r + np.sqrt(np.maximum(0, r * r - dy * dy))))


def saint(o, cx, foot):
    """A hooded brother of the Order, hands on a sword, the face worn off."""
    x, u = X - cx, UP - foot; lit = .50 - .035 * x
    robe = (np.abs(x) < 6.4 - .055 * u) & (u >= 0) & (u < 27); o.lay(robe, lit - .10 + .15 * (np.sin(x * 1.9 + .12 * u) > .2) * (u < 17) + .1 * (n(61, 3) - .5), STONE)
    o.lay((np.hypot(x / 6.6, (u - 25) / 4.6) < 1), lit + .05, STONE)
    hood = np.hypot(x / 4.6, (u - 32) / 6.2) < 1; o.lay(hood, lit + .10 - .02 * np.abs(x), STONE); o.lay(np.hypot(x / 2.7, (u - 31) / 3.8) < 1, .07, STONE)
    o.lay((np.abs(x) < .9) & (u >= 1) & (u < 21), .72, STONE); o.lay((np.abs(x) < 3.8) & (np.abs(u - 19) < 1), .66, STONE); o.lay((np.abs(x) < 2.4) & (np.abs(u - 22) < 1.6), .60, STONE)


def spire(o, cx, foot, wide, tall, seed):
    x, u = X - cx, UP - foot
    m = (np.abs(x) < wide * (1 - u / tall)) & (u >= 0) & (u < tall); o.lay(m, .47 - .045 * x + .13 * (n(seed, 3) - .5) - .10 * (np.mod(u, 7) < 1), STONE)
    for k in range(1, 5):
        h = tall * k / 5.2; e = wide * (1 - h / tall) + .8                                             # the crockets
        for s in (-1, 1): o.lay(np.hypot(x - s * e, u - h) < 1.5, .60 - .08 * s, STONE)
    o.lay(np.hypot(x, u - tall) < 1.9, .62, STONE); o.lay((np.abs(x) < 2.8) & (np.abs(u - tall - 1) < .8), .66, STONE)


def front():
    o = K.Thing(); jag = n(40, 7)
    # the wall, fallen in steps towards the one who comes
    top = np.where(X < -70, 78 - 1.05 * (-70 - X) + 13 * (np.mod(np.floor(X / 9), 2) - .5), 112 + 7 * (np.floor(X / 11) % 3 == 0)) + 5 * (jag - .5)
    wall = (UP >= 0) & (UP < top); o.lay(wall, K.masonry(13, 8, 41, 2, G + 1, .31) - .0006 * UP, STONE)
    o.lay(wall & (UP > top - 2.2), .52 + .1 * (jag - .5), STONE); o.lay(wall & (n(42, 9) > .63) & (UP < 60), .30 + .4 * (n(43, 2) - .5), MOSS)
    for y in (62, 63, 64): o.lay(wall & (np.abs(X) > 60) & (UP == y), (.30, .56, .62)[y - 62], STONE)     # a string course
    # the gable over the arch, with the dead sun and the sword of the Order
    g = np.abs(X) < (184 - UP) * .92; gable = g & (UP > 78) & (UP < 184) & (np.abs(X) < 62); o.lay(gable, K.masonry(11, 7, 45, 5, G + 1, .37), STONE)
    rim = gable & (np.abs(X) > (184 - UP) * .92 - 5.2); o.lay(rim, .54 - .0045 * X + .1 * (n(46, 3) - .5), STONE); o.lay(gable & (np.abs(np.abs(X) - (184 - UP) * .92 + 6.2) < .8), .08, STONE)
    for k in range(9):
        u = 96 + k * 10; e = (184 - u) * .92 + 1.4
        for s in (-1, 1): o.lay(np.hypot(X - s * e, (UP - u) * 1.1) < 2.6, .56 - .07 * s, STONE); o.lay(np.hypot(X - s * (e + 1), UP - u - 1.4) < 1.2, .70 - .07 * s, STONE)
    r = np.hypot(X, UP - 151); o.lay(r < 14, .10, STONE); o.lay((r < 14) & (r > 11), .58 - .012 * X + .012 * (UP - 151), STONE)
    a = np.arctan2(UP - 151, X); o.lay((r <= 11) & (r > 6.6) & (np.cos(a * 12) > .15), .46, STONE); o.lay(r < 6.8, .03, STONE)
    o.lay((np.abs(X) < 1.6) & (UP > 135) & (UP < 163), .50 + .2 * (X < 0), IRON); o.lay((np.abs(X) < 6) & (np.abs(UP - 158) < 1.2), .60, IRON); o.lay((np.abs(X) < 1.6) & (UP > 163) & (UP < 168), .40, IRON)
    # buttresses with a saint each and a spire on top
    for s in (-1, 1):
        c = 72.5 * s; m = (np.abs(X - c) < 13) & (UP >= 0) & (UP < 124); o.lay(m, K.masonry(9, 8, 48, 1, G + 1, .42) - .010 * (X - c), STONE); o.lay(m & (np.abs(X - c) > 11.6), .20 + .32 * (X < c), STONE)
        for u0, u1, w, t in [(0, 9, 16, .46), (9, 11, 14.6, .62), (54, 57, 15, .58), (52, 54, 14, .30), (120, 125, 15.5, .56), (118, 120, 14, .28)]: o.lay((np.abs(X - c) < w) & (UP >= u0) & (UP < u1), t - .008 * (X - c) + .08 * (jag - .5), STONE)
        hole = (np.abs(X - c) < 9) & (UP >= 57) & (UP < 106 - .055 * (X - c) ** 2 * 1.9); o.lay(hole, .07 + .03 * n(49, 6), STONE); o.lay(((np.abs(X - c) < 10.6) & (UP >= 57) & (UP < 109 - .055 * (X - c) ** 2 * 1.6)) & ~hole, .60 - .012 * (X - c), STONE)
        saint(o, c, 58); spire(o, c, 125, 9.5, 48, 50 + s)
        for e in (-12, 12): spire(o, c + e, 125, 3.2, 17, 52)
    # the arch in four orders, light and dark
    big = arch(HALF + 16, HIGH + 19); ang = np.arctan2(UP - SPRING, X); v = np.where(UP > SPRING, ang / np.pi * 19, UP / 9.); f = np.mod(v, 1); k = np.floor(v) + 60 + 40 * (X > 0)
    o.lay(big, np.where(f > .87, .10, .47 + .18 * (K.rnd(k, 54) - .5) + .18 * (n(55, 4) - .5) - .003 * X), STONE); o.lay(big & ~arch(HALF + 14.4, HIGH + 17), .66 - .003 * X, STONE)
    for d, t in [(10, .06), (8.8, .58), (6.6, .40), (5.6, .07), (4.4, .52), (2.4, .33), (1.2, .12)]: o.lay(arch(HALF + d, HIGH + d * 1.18), t - .002 * X + .07 * (n(56, 3) - .5) * (t > .1), STONE)
    beads = arch(HALF + 8.8, HIGH + 10.4) & ~arch(HALF + 6.6, HIGH + 7.8) & (UP > SPRING); o.lay(beads & (np.mod(ang * 26, 2) < .8), .14, STONE)      # a row of thorns cut in it
    for u0, u1, w, t in [(SPRING - 6, SPRING, 17, .60), (SPRING - 8, SPRING - 6, 15, .24), (0, 6, 17.5, .48), (6, 8, 15.5, .62)]: o.lay(box(HALF - .5, u0, HALF + w, u1), t - .003 * X + .1 * (n(57, 3) - .5), STONE)
    # rust, water and ash: what the days since have left
    o.shade((n(58, 4, 26) > .60) & (UP > 8), .80); led = np.zeros_like(X, bool)
    for y0, x0, x1 in [(125, 59, 87), (57, 58, 87), (12, 58, 88)]: led |= (np.abs(X) > x0) & (np.abs(X) < x1) & (UP >= y0) & (UP < y0 + 3.2 * n(59, 4))
    o.lay(led, .60 + .3 * (n(60, 2) - .5), ASH); drift = (UP >= 0) & (UP < 15 * n(62, 13) - 3 + 4 * np.exp(-((np.abs(X) - 60) / 12) ** 2)) & (np.abs(X) > HALF - 1); o.lay(drift, .48 + .02 * UP + .22 * (n(63, 2) - .5), ASH)
    K.G = G; K.rubble(o, [(-118, 9, 9), (-104, 5, 5), (-134, 6, 5), (104, 7, 7)], 64)
    im = o.picture(1); im[arch(HALF, HIGH) & (UP > 0)] = 0; im[UP <= 0] = 0; im[:, 0] = 0; return im


def hall():
    """What the dark behind it keeps: a nave that goes away, a floor grey with ash."""
    o = K.Thing(); o.lay(arch(HALF + 1, HIGH + 1), .02, STONE)
    for i, (h, hi) in enumerate([(33, 104), (25, 86), (18, 70), (12, 56)]):
        ring = arch(h, hi, hi * .6) & ~arch(h - 3.4 + i * .5, hi - 4.5 + i * .6, hi * .58); o.lay(ring, .27 - .045 * i + .06 * (n(70 + i, 4) - .5), STONE)
    fl = arch(HALF, HIGH) & (UP < 13 - .20 * np.abs(X)); o.lay(fl, .10 + .022 * (13 - UP) + .10 * (n(75, 5, 2) - .5), ASH)
    im = o.picture(1); im[~arch(HALF, HIGH)] = 0; return im


def leaves(inside):
    o = K.Thing(); m = arch(HALF, HIGH); ax = np.abs(X)
    o.lay(m, K.planks(80 + inside, 7, True, .40 if not inside else .37) - .09 * (UP > 88) - .10 * (UP < 9), OAK); o.shade(m & (n(81, 3, 17) > .64), .74); o.lay(m & ~arch(HALF - 2.2, HIGH - 2.6), .27, OAK)
    if not inside:
        for u in (14, 47, 88):                                                                          # hinge straps that end in thorns
            e = 33 if u < 88 else 22; band = m & (np.abs(UP - u) < 2.6 - .035 * (HALF - ax)) & (ax > HALF - e); o.lay(m & (np.abs(UP - u) < 3.6 - .035 * (HALF - ax)) & (ax > HALF - e - 1), .06, IRON); o.lay(band, .47 + .16 * (UP - u > .8) + .15 * (n(82, 3) - .5), IRON)
            for s in (-1, 1):
                q = np.hypot(ax - (HALF - e + 5), UP - u - s * 5); o.lay(m & (np.abs(q - 4) < 1.0) & (ax < HALF - e + 7), .45, IRON)
            o.lay(band & (np.mod(ax, 7) < 1.6) & (np.abs(UP - u) < 1), .82, IRON)
        for u in (30, 66, 78, 100):
            st = m & (np.hypot(np.mod(ax, 7) - 3.5, UP - u) < 1.35) & (ax > 9); o.lay(m & (np.hypot(np.mod(ax, 7) - 3.5, UP - u + .8) < 1.7) & (ax > 9), .08, OAK); o.lay(st, .66, IRON)
        # the black sword of the Order, half on either leaf
        for g, t in [(1.2, .04), (0, .36)]:
            o.lay((ax < 3.6 + g) & (UP > 22 + ax * 1.6 - g) & (UP < 82), t + (.22 * (X < 0) if not g else 0), IRON); o.lay((ax < 13.5 + g) & (np.abs(UP - 83 + .10 * ax) < 2 + g), t + (.18 if not g else 0), IRON)
            o.lay((ax < 1.9 + g) & (UP > 84) & (UP < 97), t + (.05 if not g else 0), IRON); o.lay(np.hypot(X, UP - 99) < 3.6 + g, t + (.18 if not g else 0), IRON)
        o.lay(np.hypot(X, UP - 99) < 1.6, .03, IRON); o.lay(box(1.5, 26, 2.2, 78), .62, IRON)
        for s in (-1, 1):                                                                              # rings to pull it shut
            q = np.hypot(X - s * 14, UP - 54); o.lay(np.abs(q - 4.4) < 1.9, .05, IRON); o.lay(np.abs(q - 4.4) < 1.0, .62, IRON); o.lay(np.hypot(X - s * 14, UP - 59) < 2.2, .56, IRON)
        for x, u, h in [(-29, 72, 13), (24, 73, 11), (30, 38, 9), (-22, 37, 10)]:                         # leaves of parchment, sealed: who shut it, and why
            p = (np.abs(X - x) < 4.4) & (np.abs(UP - u) < h / 2) & ~((UP - u < -h / 2 + 2) & (n(83, 2) > .5)); o.lay(p, .60 + .12 * (n(84, 3) - .5) - .04 * (X - x), BONE)
            o.lay(p & (np.mod(UP, 2) < 1) & (np.abs(X - x) < 3) & (UP > u - h / 2 + 4) & (n(85, 1.4) > .3), .33, BONE); o.lay(np.hypot(X - x, UP - u + h / 2 - 1.5) < 1.8, .60, BLOOD)
    else:
        for u in (18, 58, 94): b = m & (np.abs(UP - u) < 3.6); o.lay(b, .47 - .12 * (UP < u - 1.8) + .22 * (n(86, 9, 1.2) - .5), OAK); o.lay(m & (np.abs(UP - u + 4.2) < .8), .07, OAK); o.lay(b & (np.hypot(np.mod(ax, 14) - 7, UP - u) < 1.2), .60, IRON)
        for s in (-1, 1): z = (UP - 22) - (HALF - 4 - ax) * 1.02; b = m & (np.abs(z) < 4.4) & (UP > 22) & (UP < 54) & (X * s > 0); o.lay(b, .43 + .2 * (n(87, 3) - .5), OAK); o.lay(m & (np.abs(z + 5) < .9) & (UP > 22) & (UP < 54) & (X * s > 0), .07, OAK)
        o.shade(m & (UP < 62) & (n(88, 9) > .4), .82); rg = np.random.default_rng(7)
        for i in range(28):                                                                            # the hands: at the shoulder at first, at the ground in the end
            t = i / 27; u0 = 60 - 50 * t + rg.uniform(-4, 4); s = 1 if i % 2 else -1; x0 = s * rg.uniform(5, 33); lean = rg.uniform(-.16, .16); l = rg.uniform(9, 17) * (1 - .35 * t)
            for f in range(4):
                a = l * (.72, 1, .94, .66)[f]; xx = X - x0 - (f - 1.5) * 2.1 - lean * (u0 - UP); g = m & (np.abs(xx) < .55) & (UP < u0 + (0, 1.6, 1.2, -.6)[f]) & (UP > max(1, u0 - a)) & (X * s > 1)
                o.lay(g, (.74 if t < .7 or (i + f) % 3 else .42) - .30 * (u0 - UP) / l, BLOOD if t > .7 and (i + f) % 3 == 0 else OAK); 
        for x, u in [(-19, 30), (23, 14)]:                                          # palms
            p = np.hypot((X - x) / 3.1, (UP - u) / 3.4) < 1
            for f, (dx, l) in enumerate([(-2.6, 5), (-.9, 7), (.9, 7), (2.6, 5.5)]): p |= (np.abs(X - x - dx) < .75) & (UP > u) & (UP < u + l)
            o.lay(m & p & (n(89, 2) > .24), .22, BLOOD)
    o.lay(m & (ax < 1.0), .04, OAK); im = o.picture(1); im[~m] = 0; im[UP <= 0] = 0; return im


def within():
    """The same wall from inside, in the dark: a bare arch, two pillars, what is left of the candles."""
    o = K.Thing(); far = np.clip(1.12 - np.hypot(X / 150, (UP - 60) / 165) ** 2, .12, 1); o.lay(UP >= 0, K.masonry(15, 9, 101, 4, G + 1, .40), STONE)
    big = arch(HALF + 11, HIGH + 13); ang = np.arctan2(UP - SPRING, X); v = np.where(UP > SPRING, ang / np.pi * 17, UP / 10.); f = np.mod(v, 1); k = np.floor(v) + 60 + 40 * (X > 0)
    o.lay(big, np.where(f > .87, .08, .44 + .18 * (K.rnd(k, 104) - .5) + .18 * (n(105, 4) - .5)), STONE); o.lay(big & ~arch(HALF + 9.6, HIGH + 11.3), .62, STONE); o.lay(arch(HALF + 2.4, HIGH + 2.8), .14, STONE)
    for s in (-1, 1):
        for c, w in [(84, 10), (118, 10)]:
            x = X - c * s; m = (np.abs(x) < w) & (UP >= 0); o.lay(m, .50 - .20 * np.abs(x) / w + .16 * (np.mod(np.abs(x), 6) < 1.4) + .1 * (n(106, 3) - .5), STONE); o.lay(m & (np.abs(x) > w - 1.2), .10, STONE)
            for u0, u1, e in [(0, 7, 4), (7, 10, 2), (118, 124, 4)]: o.lay((np.abs(x) < w + e) & (UP >= u0) & (UP < u1), .56 + .1 * (n(107, 3) - .5), STONE)
    o.shade(UP >= 0, far); o.lay((UP >= 0) & (UP < 10 * n(108, 12) - 2) & (np.abs(X) > HALF), .26 + .2 * (n(109, 2) - .5), ASH)
    im = o.picture(1); im[arch(HALF, HIGH) & (UP > 0)] = 0; im[UP <= 0] = 0; im[:, 0] = im[:, 1]; im[:, -1] = im[:, -2]; return im


def bar():
    global X, Y, UP
    X, Y = canvas(120, 20, 19); o = K.Thing(); m = (np.abs(X) < 55) & (np.abs(Y - 9.5) < 4.6)
    o.lay(m, K.planks(90, 9, False, .50) + .16 * (Y < 6.2) - .20 * (Y > 12.6), OAK); o.lay(m & (np.hypot(X + 21, (Y - 9) * 1.4) < 3), .24, OAK)
    for x in (-52, 52): o.lay((np.abs(X - x) < 3.4) & (np.abs(Y - 9.5) < 5.2), .46 + .2 * (Y < 6.2), IRON)
    for x in (-34, -29, 29, 34):
        for y in np.arange(5, 15, 3): o.lay(np.hypot(X - x, (Y - y) * .9) < 2.0, .05, IRON); o.lay(np.abs(np.hypot((X - x) / 1.2, Y - y) - 1.2) < .6, .60 - .02 * (y - 5), IRON)
    return o.picture(1)


ASH = len(K.MAT); K.MAT.append(K.ramp("0c0b10 1c1a22 312e39 4a4652 69646f 8a848d aea8ae d2cdd0"))
if __name__ == "__main__":
    cells = [front(), hall(), leaves(0), leaves(1), within()]; b = bar(); sheet = np.zeros((H * 5 + 20, W, 4))
    for i, c in enumerate(cells): sheet[i * H:i * H + H] = c
    sheet[H * 5:, :120] = b; Image.fromarray(np.clip(sheet, 0, 255).astype(np.uint8), "RGBA").save(sys.argv[1], optimize=True)
