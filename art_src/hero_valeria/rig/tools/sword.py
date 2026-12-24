"""Her sword, drawn dead straight: pommel, grip, gem and point on one 45 degree line, so that both edges are even one cell steps (the owner's pictures bent it).
s = x + y runs across the sword (83 and 88 its outlines), t = x - y along it (22 the guard, 71 the point). The colours are the owner's own.
TIP is the point in cells; TURN is how much flatter than the old drawing it lies: valeria_pose.py turns it back in every pose but the guard."""
import numpy as np

TIP, TURN = (78.6, 7.4), -4.9
END = {87: 65, 84: 68, 86: 69, 85: 71}   # where each row of the blade stops: a short, sharp point
LOOK = {False: {"out": "1b1324", "rim": "433749", "hi": "f9f7f5", "lit": "dad4d4", "mid": "695c6f", "low": "b1a6ad", "low2": "9f959e", "gold": "f2d079", "gold2": "d4a556", "gold3": "a46f40", "gem": "e63b3e", "gem2": "882431",
                "grip": "6b4526", "grip2": "3c2620", "pommel": "c79a48"},
        True: {"out": "110d18", "rim": "201224", "hi": "b4a7ba", "lit": "887289", "mid": "241926", "low": "4b3951", "low2": "3f2f43", "gold": "7d2334", "gold2": "711828", "gold3": "4e1a2b", "gem": "b24047", "gem2": "a71b31",
               "grip": "4a2030", "grip2": "24141f", "pommel": "8a2a34"}}
SHARDS = {  # the corrupted blade sheds dark fire: (x, y) of the owner's loose cells, moved with the blade
    "4d1d3f": [(66, 14), (64, 15), (65, 15)], "2e112d": [(64, 16), (63, 17), (63, 18), (74, 18), (70, 23), (68, 26)], "471122": [(63, 19), (62, 26)], "711828": [(63, 20), (57, 25)], "91323d": [(63, 21)],
    "371539": [(59, 20), (69, 25), (64, 31), (62, 32)], "3d1628": [(71, 20), (67, 27), (66, 27)], "5e1527": [(57, 24)], "201224": [(57, 23), (58, 22)], "7d2334": [(57, 27)]}


def _hex(c): return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def draw(dark, size=80):
    k = LOOK[dark]; g = np.zeros((size, size, 4), np.uint8)
    def put(x, y, c): g[y, x] = (*_hex(k.get(c, c)), 255)
    for y in range(size):
        for x in range(size):
            s, t = x + y, x - y
            if 23 <= t <= END.get(s, 0):   # the blade
                c = {84: "hi", 85: "lit", 86: "mid", 87: "low" if t % 4 == 1 else "low2"}[s]
                if t > END[87]: c = {84: "hi", 85: "lit" if t <= END[84] else "hi", 86: "low"}[s]
                if dark:
                    c = {84: "hi" if t % 14 < 7 else "lit", 85: "mid", 86: "gem2", 87: "low" if t % 6 < 3 else "low2"}[s]
                    if s == 84 and t < 40: c = "644e66" if t % 12 < 8 else "low2"
                    if s == 86 and t % 16 == 12: c = "gold"
                    if s == 86 and t > 62: c = "low"
                    if s == 85 and t > END[84]: c = "hi"
                elif s in (85, 86) and t <= (31 if s == 85 else 28): c = {85: "gold" if t < 29 else "gold2", 86: "gold3"}[s]   # the gold tongue over the gem
                put(x, y, c)
            elif t == 22 and 78 <= s <= 92: put(x, y, "gold" if s <= 84 else "gold2")   # the guard
            elif 10 <= t <= 19 and 84 <= s <= 86: put(x, y, "grip2" if s == 85 else "grip")
            elif t in (8, 9) and 84 <= s <= 86: put(x, y, "pommel")
    for x, y, c in ((53, 31, "gem"), (54, 31, "gem2"), (53, 32, "gem2"), (54, 32, "gem2"), (52, 32, "gold3"), (53, 33, "gold3")): put(x, y, c)
    on = g[..., 3] > 0; p = np.pad(on, 1); near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    for y, x in np.argwhere(near & ~on): put(x, y, "rim" if x - y > 24 and x + y < 86 else "out")
    if dark:
        for c, at in SHARDS.items():
            for x, y in at:
                if not g[y, x, 3]: put(x, y, c)
    return g
