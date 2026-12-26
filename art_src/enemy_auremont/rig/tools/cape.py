"""The king's cape (the owner's choice, 2026-12-26; it is not in his picture): dark red cloth from both shoulders to the heels, an old gold line above a hem that is still burning.
Three widths, three lengths of cloth each, every length hanging from the one above: a left and a right half that king_solve.sway() lets trail, and the back of the cape between and behind them ("m"), which
king_solve.span() draws out as far as the halves have parted: one sheet, however hard it is thrown (the owner, 2026-12-26: it must not come apart in two)."""
import math

import numpy as np

P = [(8, 7, 11), (22, 10, 15), (39, 14, 20), (60, 20, 25), (82, 29, 30)]
GOLD, EMBER, CHAR = (112, 76, 42), (208, 80, 26), (118, 30, 20)
CUTS = [(29, 62), (56, 92), (86, 128)]      # the lengths; each reaches under the one before
JOINT = {"l": [(56.0, 32.0), (51.5, 60.0), (48.5, 90.0)], "r": [(72.0, 32.0), (78.0, 60.0), (81.5, 90.0)]}
JOINT["m"] = [(64.0, 32.0), (64.5, 60.0), (65.0, 90.0)]; BACK = 17      # half the width of the back, at every length
HALF = {"l": (0, 71), "r": (59, 128)}
HEM = 121.0


def cloth() -> np.ndarray:
    n = 128; a = np.zeros((n, n, 4), np.uint8); r = np.random.default_rng(5); hem = np.convolve(r.uniform(-7, 5, n + 8), np.ones(3) / 3, "same")
    for y in range(29, 124):
        u = (y - 29) / 90; l, q = 47 - 9.5 * u ** 0.8, 80 + 13 * u ** 0.75
        for x in range(int(l) - 1, int(q) + 2):
            v = (x + 0.5 - l) / (q - l); end = 117 + hem[x] * (0.6 + 0.8 * abs(v - 0.5))
            if not 0 <= v <= 1 or y > end: continue
            f = math.sin(v * 21 + 1.2 * u + 0.8 * math.sin(u * 4 + v * 5)) + 0.45 * math.sin(v * 43 - 2 * u); t = 2 + (f > 0.55) + (f > 1.15) - (f < -0.35) - (f < -0.95)
            if min(v, 1 - v) * (q - l) < 1: t = 0
            c = P[int(np.clip(t - (u < 0.12), 0, 4))]
            if int(107 + 1.5 * math.sin(v * 21)) == y and f > -0.6 and t: c = GOLD
            a[y, x] = (*c, 255)
    on = a[..., 3] > 0; low = on & ~np.roll(on, -1, 0); a[low] = (*EMBER, 255); up = np.roll(low, -1, 0) & on; a[up & (r.random((n, n)) < 0.6)] = (*CHAR, 255); return a


def parts() -> list:
    """[(name, parent, joint, picture)], the lowest length first in nothing: parents come first"""
    a = cloth(); out = []
    for i, (y0, y1) in enumerate(CUTS): t = np.zeros_like(a); x = int(JOINT["m"][i][0]); t[y0:y1, x - BACK:x + BACK] = a[y0:y1, x - BACK:x + BACK]; out.append(("cape_m%d" % (i + 1), "cape_m%d" % i if i else "torso", JOINT["m"][i], t))
    for s in "lr":
        for i, (y0, y1) in enumerate(CUTS):
            t = np.zeros_like(a); x0, x1 = HALF[s]; t[y0:y1, x0:x1] = a[y0:y1, x0:x1]; out.append(("cape_%s%d" % (s, i + 1), "cape_%s%d" % (s, i) if i else "torso", JOINT[s][i], t))
    return out
