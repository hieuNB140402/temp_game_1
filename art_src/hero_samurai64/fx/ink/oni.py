"""The Oni of ink and fire: a horned mask painted in black ink whose planes, eyes and mane burn. mask(...) paints one picture."""
import sys
from pathlib import Path
from PIL import ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sumi import *

HORN = [(7, -21), (13, -27), (21, -33), (25, -42), (22, -54), (32, -45), (35, -33), (30, -23), (21, -15)]
FACE = [(0, -25), (9, -24), (20, -17), (27, -9), (27, 2), (24, 9), (25, 15), (19, 23), (12, 31), (5, 35), (0, 36)]
FOREHEAD = [(0, -22), (4, -21), (3, -13), (0, -10)]
BROW = [(2, -5), (6, -9), (14, -13), (25, -18), (28, -14), (24, -9), (13, -6), (6, 0)]
EYE = [(6, 1), (12, -4), (21, -8), (20, -3), (14, 2), (8, 4)]
NOSE = [(0, -4), (3, 0), (4, 6), (8, 9), (7, 12), (3, 12), (0, 11)]
CHEEK = [(12, 6), (20, 2), (25, -2), (24, 6), (17, 10)]
MOUTH = [(0, 16), (8, 15), (16, 12), (22, 8), (21, 17), (15, 25), (7, 29), (0, 30)]
TEETH = [[(1, 16), (5, 16), (3, 20)], [(14, 13), (18, 11), (17, 17)]]
FANG, TUSK = [(7, 15), (13, 13), (11, 25)], [(14, 26), (19, 21), (18, 13)]
LOW = [[(2, 30), (6, 29), (4, 25)], [(8, 29), (12, 27), (10, 23)]]


def _poly(shape, c, k, pts):
    im = Image.new("L", (shape[1], shape[0]), 0); d = ImageDraw.Draw(im)
    for sg in (1, -1): d.polygon([(c[0] + sg * x * k, c[1] + y * k) for x, y in pts], fill=1)
    return np.array(im) > 0


class Oni:
    def __init__(self, shape, c, k=1.0, seed=2):
        self.shape = shape
        P = lambda pts: _poly(shape, c, k, pts)
        self.horn, self.face, self.brow, self.eye, self.nose, self.cheek, self.mouth = (P(p) for p in (HORN, FACE, BROW, EYE, NOSE, CHEEK, MOUTH))
        self.fore = P(FOREHEAD)
        self.teeth = np.any([P(p) for p in TEETH + LOW + [FANG, TUSK]], axis=0)
        self.all = self.horn | self.face | self.brow
        self.c, self.k = c, k
        self.yy, self.xx = np.mgrid[0:shape[0], 0:shape[1]]
        self.n1, self.n2 = noise((shape[0] * 3, shape[1]), 6, seed), noise((shape[0] * 3, shape[1]), 3, seed + 1)
        self.hatch = noise(shape, 3, seed + 2)
        up = np.full(shape, 999.0)                       # how far below this pixel the mask begins
        run = np.full(shape[1], 999.0)
        top = self.all.copy()
        for y in range(shape[0] - 1, -1, -1):
            run = np.where(top[y], 0, run + 1); up[y] = run
        self.up = up
        self.mane = P([(0, -14), (28, -18), (36, -6), (35, 10), (30, 24), (18, 40), (6, 46), (0, 42)])
        gy, gx = (self.yy - c[1]) / k, np.abs(self.xx - c[0]) / k
        self.rim = np.clip(np.hypot(gx / 38, (gy - 10) / 40), 0, 1.4)

    def flames(self, img, t, high, ramp, cool=0):
        h, w = self.shape
        sway = np.round(2.2 * np.sin(t * 9 + self.yy / 7.0) * np.clip(self.up / 18, 0, 1)).astype(int)
        up = self.up[self.yy, np.clip(self.xx + sway, 0, w - 1)]
        off = int(t * 70)
        n = 0.62 * self.n1[(self.yy + off) % (3 * h), self.xx] + 0.38 * self.n2[(self.yy + int(t * 100)) % (3 * h), self.xx]
        top = high * np.clip((n - 0.22) * 1.9, 0, 1.5)
        m = (up > 0) & (up < top)
        u = up / np.maximum(top, 1e-3)
        for lo, tone in ((0, 4), (0.2, 3), (0.45, 2), (0.72, 1)): fill(img, m & (u >= lo), ramp[max(0, tone - cool)])

    def paint(self, img, t, high=22, ramp=SOUL, eyes=1.0, cool=0):
        """eyes 0 shut (dark) .. 1 lit .. 2 flaring; cool darkens it."""
        R = lambda i: ramp[max(0, min(5, i - cool))]
        # the mane: fire that streams up and out from behind the mask
        h, w = self.shape
        yq = (self.yy * 0.5).astype(int)
        n = 0.65 * self.n1[(yq + int(t * 34)) % (3 * h), self.xx] + 0.35 * self.n2[(yq + int(t * 52)) % (3 * h), self.xx]
        v = n * 0.75 - self.rim * 1.5 + 0.98 + (high - 16) * 0.01
        for lo, tone in ((0.0, 1), (0.13, 2), (0.30, 3)): fill(img, (v > lo) & (self.yy - self.c[1] > -30 * self.k), R(tone))
        self.flames(img, t, high, ramp, cool)
        a = self.all
        edge = a & ~(np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1))
        fill(img, a, INK)
        fill(img, self.face & (self.hatch > 0.62), R(0))
        lit = self.xx - self.c[0] > 0
        fill(img, self.horn & (self.hatch > 0.5), R(1)); fill(img, self.horn & (self.hatch > 0.7) & lit, R(2))
        fill(img, self.cheek, R(1)); fill(img, self.cheek & np.roll(~self.cheek, 1, 0), R(3))
        fill(img, self.fore, R(1))
        fill(img, self.nose, R(1)); fill(img, self.nose & np.roll(~self.nose, 1, 0), R(3))
        fill(img, self.mouth, (6, 4, 8))
        glow = self.mouth & (self.yy - self.c[1] > (21 + 2 * math.sin(t * 22)) * self.k)
        if eyes > 0.5: fill(img, glow, R(2))
        fill(img, self.teeth, R(4)); fill(img, self.teeth & np.roll(self.teeth, 1, 1) & np.roll(self.teeth, -1, 1), R(5))
        b = self.brow
        fill(img, b, R(2)); fill(img, b & np.roll(~b, 1, 0), R(4)); fill(img, b & np.roll(~b, -1, 0), INK)
        fill(img, edge, R(3)); fill(img, edge & lit, R(4))
        if eyes > 0:
            fill(img, self.eye, R(5) if eyes > 0.6 else R(3))
        else: fill(img, self.eye, INK)
        if eyes > 1:                                     # the fire of the eyes streams out and up
            for sg in (1, -1):
                L = (eyes - 1) * 20 * self.k
                ex, ey = self.c[0] + sg * 19 * self.k, self.c[1] - 6 * self.k
                x = (self.xx - ex) * sg; y = self.yy - (ey - x * 0.55)
                fill(img, (x > 0) & (x < L) & (np.abs(y) < 2.2 * (1 - x / max(L, 1))), R(4))
                fill(img, (x > 0) & (x < L * 0.6) & (np.abs(y) < 1.0), R(5))
