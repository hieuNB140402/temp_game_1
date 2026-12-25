"""Her sword, dead straight on one 45 degree line, in the owner's own colours: every row of the blade is s = x + y (67 and 72 the outlines), t = x - y runs along it
(12 the gem, 70 the point). The blade is 10 cells longer than the picture's: the owner wants its point higher than her head.
TIP is the point in units; TURN is how much flatter the picture holds it than the line the clips count from (valeria_pose.py)."""
import numpy as np

from cells64 import OX, OY, U

TIP, TURN = U(70.5, 0.5), -4.9
END = {67: 65, 68: 64, 69: 69, 70: 70, 71: 69, 72: 66}   # where each row stops: a short, sharp point
LOOK = {False: {67: "655c66", 68: "e8e4dd", 69: "dedbd2", 70: "f8cfaf", 71: "d2bfaf", 72: "5e525b", "core": "c6905c", "core2": "b78652", "edge": "fffaf0", "gold": "f2c27a", "gold2": "c6905c", "gold3": "8f6038", "rim": "5a3c2a",
                "gem": "8c0a22", "grip": "4e3735", "grip2": "271b1f", "pommel": "b78652", "out": "1a121b"},
        True: {67: "240a11", 68: "7b1220", 69: "a21a25", 70: "841221", 71: "4b1620", 72: "1a0e13", "core": "3e0c18", "core2": "2c101a", "edge": "e0303a", "gold": "4b1620", "gold2": "33131c", "gold3": "240f16", "rim": "150b11",
               "gem": "ff1b34", "grip": "38171f", "grip2": "1a0e13", "pommel": "4b1620", "out": "150b11"}}


LONG = ((70.5 - 38.3) ** 2 + (32.6 - 0.5) ** 2) ** 0.5 * 7 / 6   # grip to point, in units


def draw(dark, source=None, size=80):
    k = LOOK[dark]; g = np.zeros((size, size, 4), np.uint8)
    def put(x, y, c): h = k.get(c, c); g[y + OY, x + OX] = (*[int(h[i:i + 2], 16) for i in (0, 2, 4)], 255)
    for y in range(-2, 40):
        for x in range(28, 72):
            s, t = x + y, x - y
            if 17 <= t <= END.get(s, 0):   # the blade: white edge, the gold line down its middle, the shaded edge
                c = s
                if s == 70: c = "core" if t < 62 else 68
                if s == 69 and t % 10 == 1: c = 70
                if s == 71 and t < 22: c = "core2"
                if s in (68, 69, 70, 71) and t >= 64: c = (67 if s == 69 else 72) if t == 69 else "edge" if s < 71 else 71
                if s == 68 and t == 64: c = 68
                if s in (69, 70) and t < 20: c = "gold"
                put(x, y, c)
            elif t in (1, 2, 3) and 69 <= s <= 71: put(x, y, "pommel" if t != 1 else "rim")
            elif 4 <= t <= 10 and 69 <= s <= 71: put(x, y, "grip2" if s != 70 else "grip")
    for r in ("25 37 rrr", "26 37 rgr", "27 38 rgr", "28 39 oGG33o", "29 39 o2X2o", "30 39 r2223", "31 42 r233", "32 43 rGr", "33 44 rr", "27 41 oo2", "28 44 o", "27 44 3o", "26 43 G"):   # guard and gem, the picture's own
        y, x, q = r.split(" ")
        for i, c in enumerate(q): put(int(x) + i, int(y), {"r": "rim", "g": "gold", "G": "gold", "2": "gold2", "3": "gold3", "X": "gem", "o": "out"}[c])
    return g
