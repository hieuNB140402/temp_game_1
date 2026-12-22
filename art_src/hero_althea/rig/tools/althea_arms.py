"""Althea's flame arm drawn pose by pose (sleeve and hand in one picture, native pixels, never turned): an 11 x 7 px hand loses or doubles pixels as soon
as it is rotated, so a move swaps these pictures and shifts them by whole pixels. Letters = the kit's own colours.
POSES: name -> (rows, the picture's corner from the shoulder joint, the wrist from the shoulder joint; the Cinderfire stands at the wrist + (4, -9))."""
from PIL import Image

INK = {"#": "e8b457", "a": "ad7040", "b": "1a1127", "c": "2f1f42", "d": "44274c", "e": "241634", "f": "51356f", "g": "fbdd90", "h": "c98946", "i": "fcd4b2", "j": "eb9581", "k": "e18475"}

IN = """
......bb...bb
.....biib.bib
.....bjiibiib
......bjiiib.
.......bjikb.
.......bkib..
.#aabcbbkib..
.bbbdbbaebb..
.fffbbf#e#bb.
cffcfffgbbcb.
.cfcfff#bccfb
.ccffffabccfb
..ccffcabccfb
..bcccca#bcfb
..cbcccchbcfb
...cbbccaabfb
......bbbaab.
........bbb..
"""
SLEEVE = """
.bbbbb.............
b#aaabbbbb.........
.bffffffffbbbb.....
.bfffcffffffa#b....
.bcffffcfffff#gb...
..bcfffffcfffa#bb..
..bccffffffccafcb..
...bbcccfffccafcb..
.....bbcccccc#cfcb.
.......bbcccbafccb.
.........bbcbafccb.
...........bbbaccb.
.............bbaab.
...............bb..
"""
PALM_UP = """
........b..
....bibbiib
...bijbikb.
..biiiiib..
bbiikbbb...
.bikb......
.bk........
"""
POINT = """
.....bb......
bbbbbiib.bb..
biiiiiibbiib.
bjiiiiiiiiibb
bkjiiiijiiiib
.bkjiiibbbbb.
..bbkjiib....
....bbbb.....
"""


def rows(s):
    return s.strip("\n").split("\n")


def _join(parts):
    """[(picture, x, y), ...] painted in order on one canvas; returns rows."""
    w, h = max(x + max(map(len, rows(p))) for p, x, y in parts), max(y + len(rows(p)) for p, x, y in parts)
    g = [["."] * w for _ in range(h)]
    for p, x, y in parts:
        for j, r in enumerate(rows(p)):
            for i, c in enumerate(r):
                if c != ".":
                    g[y + j][x + i] = c
    return ["".join(r) for r in g]


POSES = {"in": (_join([(IN, 0, 0)]), (-1, -6), (5, 0)),
         "mid": (_join([(PALM_UP, 14, 0), (SLEEVE, 0, 3)]), (-2, -4), (14, 1)),
         "out": (_join([(POINT, 15, 0), (SLEEVE, 0, 0)]), (-2, -1), (15, 3))}


def picture(name, g):
    r = POSES[name][0]
    im = Image.new("RGBA", (max(map(len, r)), len(r)))
    for y, line in enumerate(r):
        for x, c in enumerate(line):
            if c != ".":
                im.putpixel((x, y), tuple(int(INK[c][i:i + 2], 16) for i in (0, 2, 4)) + (255,))
    return im.resize((im.width * g, im.height * g), Image.NEAREST)
