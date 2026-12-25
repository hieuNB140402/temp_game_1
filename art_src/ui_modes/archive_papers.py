"""The papers of the ARCHIVE's inner pages (ArchivePaper in the game): one large sheet for a page, three small ones with a dark window for the lists,
and the wax seals that count the parts of a story.
POSTER_N=540 <venv python> -I art_src/ui_modes/archive_papers.py <project> <out dir>
Writes archive_papers.png (340 x 520; CELLS below, ArchivePaper.CELLS holds the same numbers). One art pixel is 4 px on a 1080 screen, as in scenes.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from poster_kit import *

OUT = sys.argv[2]
CELLS = {"PAGE": (0, 0, 256, 520), "SMALL_1": (256, 0, 84, 97), "SMALL_2": (256, 97, 84, 97), "SMALL_3": (256, 194, 84, 97), "SEAL": (256, 291, 26, 26), "SEAL_OFF": (282, 291, 26, 26)}
sheet = np.zeros((520, 340, 4))
TONES = "241610 3e281a 5c3f28 7b5a3a 9c7850 bb9768 d4b483 e6cb9c"


def cell(name, c):
    x, y, w, h = CELLS[name]; sheet[y:y + h, x:x + w] = c[:h, :w]


def nail(c, nx, ny):
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 9: c[ny + dy, nx + dx] = np.append(hexes("8d8996" if dx + dy < -1 else "5a5763" if dx + dy < 2 else "2b2932")[0], 255)
    c[ny - 2, nx - 1] = np.append(hexes("d8d4de")[0], 255)


def paper(w, h, seed, calm=1.0):
    """`calm` under 1 flattens the stains: a page is written on."""
    e = noise(seed, 3) * 3.2 + noise(seed + 4, 11) * 1.6
    m = (X > e) & (X < w - 1 - e * .9) & (Y > e * .7) & (Y < h - 2 - e)
    inner = (X > e + 3) & (X < w - 4 - e) & (Y > e * .7 + 3) & (Y < h - 5 - e)
    edge = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y))
    t = .74 + calm * (.30 * (noise(seed + 1, 15) - .5) + .14 * (noise(seed + 2, 3) - .5)) - .16 * np.clip(1 - edge / 14, 0, 1)
    t = np.where(inner, t, t * .62)
    c = ramp(t, TONES)
    sh = np.roll(np.roll(m, 2, 0), 1, 1) & ~m
    c[~(m | sh)] = 0; c[sh] = [8, 5, 6, 150]
    return c


c = paper(254, 518, 311, .55)
nail(c, 14, 8); nail(c, 240, 8)
cell("PAGE", c)
ink = hexes("3a1f16")[0]
for i in range(3):
    c = paper(82, 95, 331 + 17 * i, .8)
    fr = np.maximum(np.abs(X - 40.5) - 32, np.abs(Y - 39) - 30)   # the window: a line, dark inside
    c[np.abs(fr) < 1] = np.append(ink, 255)
    d = ramp(np.clip(.66 - np.hypot(X - 40, Y - 36) / 62, .05, 1) + .1 * (noise(63 + i, 4) - .5), "120b0b 1d1211 2b1c18 3c2820 4e362a"); q = fr < -1; c[q] = d[q]
    nail(c, 41, 5)
    cell("SMALL_%d" % (i + 1), c)
r = np.hypot(X - 12.5, Y - 12.5); a = np.arctan2(Y - 12.5, X - 12.5)
rim = 10.6 + 1.1 * np.sin(a * 5 + .6) + .6 * np.sin(a * 9)
for name, tones in (("SEAL", "2a0807 571110 86201a b23a2a d8644a"), ("SEAL_OFF", "2a1a12 4a3222 6b4c34 86664a a08060")):
    t = .5 - .035 * (X - 12.5) - .035 * (Y - 12.5) + np.where(np.abs(r - 7.6) < .8, -.28, 0)
    c = ramp(t, tones); m = r < rim; sh = np.roll(np.roll(m, 1, 0), 1, 1) & ~m
    c[~(m | sh)] = 0; c[sh] = [30, 14, 8, 130]
    cell(name, c)
from PIL import Image
Image.fromarray(np.clip(sheet, 0, 255).astype("uint8"), "RGBA").quantize(200, method=Image.Quantize.FASTOCTREE).convert("RGBA").save(os.path.join(OUT, "archive_papers.png"), optimize=True)
