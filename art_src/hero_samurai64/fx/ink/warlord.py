"""The Asura as a war god in the samurai's own armour: a horned kabuto with a demon's mask burning under it, laced plates on chest and shoulders, six armoured arms with katanas,
smoke and fire below the waist. god(im, t, base, arms, ...) paints one picture; base = the brim of the helmet."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sumi import *
from pyre import DARK, flame, ct
from PIL import ImageDraw
rad = math.radians
STEEL = [(16, 13, 20), (34, 28, 38), (60, 48, 58), (98, 76, 82)]
GOLD = [(74, 30, 14), (150, 66, 20), (226, 124, 38), (255, 196, 92), (255, 244, 208)]

def poly(im, base, pts, sg=1, ss=3):
    h, w = im.shape[:2]; m = Image.new("L", (w * ss, h * ss), 0); ImageDraw.Draw(m).polygon([((base[0] + sg * x) * ss, (base[1] + y) * ss) for x, y in pts], fill=255); return np.array(m.resize((w, h), Image.BOX)) > 127

def lames(im, m, base, sg, rows=5.0, y0=0.0, slope=0.0, lit=1.0, off=0):
    """Laced plates over a mask: rows with a bright lip, a dark gap under it and cords across."""
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]] + 0.5; X, Y = (xx - base[0]) * sg, yy - base[1]; v = (Y - y0 - slope * X) % rows; u = (X + off) % 3.0; L = lit + (0.5 if sg > 0 else -0.25)
    fill(im, m, INK); fill(im, m & (v > 0.9), DARK[1]); fill(im, m & (v > 0.9) & (v < 2.1), DARK[2 if L > 0.5 else 1]); fill(im, m & (v > 0.9) & (v < 1.9) & (u < 1.2), DARK[3 if L > 0.5 else 2]); fill(im, m & (v > 2.2) & (u > 1.9), INK); fill(im, m & (v > rows - 1.4) & (v < rows - 0.4), DARK[0])

def bone(im, a, b, ra, rb, bulge, kind):
    """A limb with flesh on it. kind: 0 bare muscle, 1 the plated forearm."""
    h, w = im.shape[:2]; x0, x1 = int(max(0, min(a[0], b[0]) - 10)), int(min(w, max(a[0], b[0]) + 11)); y0, y1 = int(max(0, min(a[1], b[1]) - 10)), int(min(h, max(a[1], b[1]) + 11))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) + 1e-6; u = ((xx - a[0]) * dx + (yy - a[1]) * dy) / L / L; nx, ny = -dy / L, dx / L; flip = -1 if ny * 1.0 - nx * 0.45 > 0 else 1; sd = ((xx - a[0]) * nx + (yy - a[1]) * ny) * flip
    U = np.clip(u, 0, 1); r = (ra + (rb - ra) * U) * (1 + bulge * np.sin(np.pi * np.clip(U * 1.15, 0, 1))); m = (u > -1.5 / L) & (u < 1 + 1.2 / L) & (np.abs(sd) < r); q = sd / np.maximum(r, 0.1); v = im[y0:y1, x0:x1]; fill(v, m, INK); inn = m & (r - np.abs(sd) > 0.9)
    if kind == 0:
        fill(v, inn, DARK[1]); fill(v, inn & (q < -0.35), DARK[0]); fill(v, inn & (q > 0.15), DARK[2]); fill(v, inn & (q > 0.52) & (U > 0.12) & (U < 0.86), DARK[3]); fill(v, inn & (np.abs(q + 0.12 + 0.3 * (U - 0.5)) < 0.13) & (U > 0.25) & (U < 0.8), DARK[0])
    else:
        band = (u * L) % 4.2; fill(v, inn, STEEL[1]); fill(v, inn & (q > 0.1), STEEL[2]); fill(v, inn & (q > 0.55), STEEL[3]); fill(v, inn & (band < 1.1), INK); fill(v, inn & (band > 1.1) & (band < 2.2) & (q > -0.2), DARK[2]); fill(v, inn & (band > 1.1) & (band < 2.2) & (q > 0.45), DARK[3])

def katana(im, p, a, L, heat):
    """Out of the fist: a wrapped hilt with its pommel, a guard, a long narrow blade with one burning edge."""
    h, w = im.shape[:2]; c, s = math.cos(rad(a)), -math.sin(rad(a)); nx, ny = (s, -c) if c >= 0 else (-s, c)
    def dot(x, y, col):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < w and 0 <= y < h: im[y, x] = (*col, 255)
    for i in range(-14, 1):
        q = i * 0.6
        for o in (-1, 0, 1): dot(p[0] + c * q + nx * o, p[1] + s * q + ny * o, INK if o or i % 4 == 0 else GOLD[1])
    for o in np.arange(-3, 3.2, 0.6):
        for g in (3.2, 4.0): dot(p[0] + c * g + nx * o, p[1] + s * g + ny * o, GOLD[2] if abs(o) < 2 else GOLD[1])
    for i in range(int(L * 2)):
        q = 4.8 + i * 0.5; k = i / (L * 2); bow = -4.5 * k * k; th = 1.7 * (1 - max(0, (k - 0.86) / 0.14)); x, y = p[0] + c * q - nx * bow, p[1] + s * q - ny * bow
        for o in np.arange(-1.8, 1.9, 0.6):
            if abs(o) <= th + 0.35: dot(x + nx * o, y + ny * o, INK)
        for o in np.arange(-0.6, 1.3, 0.6):
            if o <= th * 0.8: dot(x + nx * o, y + ny * o, (STEEL[2], DARK[3], DARK[4])[max(0, heat - 3)] if o < 0.2 else DARK[max(2, heat)])

DOME = [(0, -12), (6, -11), (10, -7), (11.5, -1), (11.5, 2), (0, 3)]
BRIM = [(0, 0), (8, 0), (13, 2.4), (12, 4.6), (6, 3.6), (0, 4.4)]
GUARD = [(9, -1), (14, 1), (20, 9), (22, 13), (15, 15), (10, 10)]
TURN = [(12, 0), (17, -3), (19, 0), (16, 4)]
HORN = [(2, -2), (6, -6), (10, -13), (11, -20), (10, -26), (15, -20), (16.5, -13), (13, -5), (6, 1)]
CREST = [(0, -9), (2.6, -5), (2.2, 0), (0, 1.5)]
MASK = [(0, 3), (9, 3.4), (10, 8), (8.5, 14), (5, 18), (0, 20)]
EYE = [(2.2, 8), (4.5, 6.2), (8.4, 4.6), (7.6, 7.4), (4, 8.8)]
MOUTH = [(0, 12.2), (4, 11.6), (7.4, 10), (6.6, 14), (3, 16.6), (0, 17)]
CHEST = [(0, 15), (12, 14), (20, 17), (22, 26), (18, 36), (15.5, 45), (0, 47)]
SODE = [(14, 14), (24, 11), (35, 16), (40, 40), (36, 44), (22, 42), (17, 26)]
CAP = [(12, 15), (18, 10.5), (28, 10), (36, 15.5), (30, 18.5), (17, 18.5)]
BELT = [(0, 43), (16, 42), (17, 48), (0, 50)]
SKIRT = [[(0, 48), (7, 48), (8, 70), (0, 72)], [(8, 47.5), (17, 47), (23, 66), (10, 70)]]

def god(im, t, base, arms, heat=5, eyes=1.0, front=(0, 2, 4), melt=None):
    """arms: [(shoulder, elbow, wrist, sword angle)] in canvas pixels, the odd ones drawn behind the trunk."""
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]] + 0.5; X, Y = xx - base[0], yy - base[1]; P = lambda pts, sg=1: poly(im, base, pts, sg); both = lambda pts: P(pts, 1) | P(pts, -1)
    def arm(i):
        s, e, w, a = arms[i]; katana(im, w, a, 44, heat); bone(im, s, e, 6.4, 5.0, 0.16, 0); bone(im, e, w, 5.0, 3.4, 0.22, 1); bone(im, (w[0] - 1.4, w[1]), (w[0] + 1.4, w[1]), 3.5, 3.5, 0.0, 0)
    for i in (5, 4, 3, 2): arm(i)
    for sg in (-1, 1):
        for j, q in enumerate(SKIRT): lames(im, P(q, sg), base, sg, rows=5, y0=48, slope=0.10, lit=0.6)
    if melt is not None: im[(melt > np.clip(1.25 - (Y - 48) / 24, 0, 2)) & (Y > 48)] = 0
    chest = both(CHEST); lames(im, chest, base, 1, rows=5.4, y0=27, slope=0.0, lit=0.2); up = chest & (Y < 27.5); fill(im, up, STEEL[1]); fill(im, up & (X > 2), STEEL[2]); fill(im, up & (np.abs(X) < 0.8), INK); fill(im, up & (np.abs(np.abs(X) - 10) < 0.6 + 0.0 * Y) & (Y > 18), INK); fill(im, up & (Y > 25.6), GOLD[1]); fill(im, up & (Y > 25.6) & (X > 0), GOLD[2]); fill(im, chest & (X < -10) & (Y > 27.5), DARK[0])
    b = both(BELT); fill(im, b, INK); fill(im, b & (np.abs(Y - 46 + X * 0.05) < 1.6), DARK[3]); fill(im, b & (np.abs(Y - 46 + X * 0.05) < 1.6) & (np.sin(X * 1.3 + Y * 1.3) > 0.4), GOLD[2])
    for i in (1, 0): arm(i)
    for sg in (-1, 1):
        lames(im, P(SODE, sg), base, sg, rows=5.2, y0=18.5, slope=0.16, lit=0.5); c = P(CAP, sg); fill(im, c, INK); fill(im, c & (Y > 12), STEEL[2 if sg > 0 else 1]); fill(im, c & (np.abs(Y - 17.2) < 0.9), GOLD[2 if sg > 0 else 1]); fill(im, c & (Y < 13.2) & (Y > 11.4), STEEL[3 if sg > 0 else 2])
    for sg in (-1, 1): lames(im, P(GUARD, sg), base, sg, rows=4.0, y0=1, slope=0.45, lit=0.4)
    # the mask under the brim
    m = both(MASK); fill(im, m, INK); fill(im, m & (np.abs(X) < 9), DARK[1]); fill(im, m & (X > 1) & (np.abs(X) < 9), DARK[2]); ck = both([(5, 10), (9.4, 7), (9, 12), (7, 13)]); fill(im, ck, DARK[2]); fill(im, ck & (X > 0), DARK[3]); n = both([(0, 6), (1.2, 7), (2.4, 11), (0, 12)]); fill(im, n, DARK[3]); fill(im, n & (X < 0), DARK[2]); mo = both(MOUTH); fill(im, mo, (6, 4, 8)); fill(im, mo & (np.abs(Y - 14.8) < 1.3), DARK[3])
    for x, y, l in ((1.2, 12, 1.8), (3.4, 11.7, 2.6), (6.0, 11, 3.6)): tp = both([(x - 0.9, y), (x + 0.9, y - 0.2), (x, y + l)]); fill(im, tp, GOLD[4])
    tu = both([(3.6, 16.2), (5.6, 14.8), (6.2, 11.6)]); fill(im, tu, GOLD[4])
    ey = both(EYE); fill(im, ey, INK if eyes < 0.4 else DARK[4] if eyes < 0.8 else DARK[5])
    # the helmet
    d = both(DOME); fill(im, d, INK); fill(im, d & (Y > -11) & (np.abs(X) < 10.6), STEEL[1]); fill(im, d & (X > 0) & (X < 9.6) & (Y > -10), STEEL[2]); fill(im, d & (X > 3) & (X < 6.5) & (Y > -9) & (Y < -2), STEEL[3]); rib = (np.abs(np.abs(X) * (1 + (Y + 12) * -0.02) - 4.6) < 0.5); fill(im, d & rib, INK)
    br = both(BRIM); fill(im, br, INK); fill(im, br & (Y < 3.4 - 0.02 * np.abs(X)), GOLD[1]); fill(im, br & (Y < 2.6) & (X > -2), GOLD[2])
    for sg in (-1, 1):
        tn = P(TURN, sg); fill(im, tn, DARK[2]); fill(im, tn & (X > 0), DARK[3]); h = P(HORN, sg); fill(im, h, GOLD[1]); e = h & ~np.roll(h, 1, 1); f = h & ~np.roll(h, -1, 1); fill(im, h & (X * sg > 0) & np.roll(h, 1, 1) & np.roll(h, 2, 1), GOLD[2]); fill(im, e, GOLD[3] if sg > 0 else GOLD[2]); fill(im, f, GOLD[0]); fill(im, h & (Y < -20), GOLD[3])
    cr = both(CREST); fill(im, cr, GOLD[2]); fill(im, cr & (X > 0), GOLD[3]); fill(im, cr & (np.abs(X) < 0.6) & (Y > -6), DARK[3])
    if eyes > 1:
        for sg in (-1, 1):
            q = (X * sg - 8); y = Y - 5 + q * 0.5; L = (eyes - 1) * 16; fill(im, (q > 0) & (q < L) & (np.abs(y) < 1.5 * (1 - q / max(L, 1))), DARK[4]); fill(im, (q > 0) & (q < L * 0.6) & (np.abs(y) < 0.6), DARK[5])

def glow(im, t, N1, N2, high):
    """Fire that stands up off every upper edge of the figure, and a burning rim on it."""
    a = im[..., 3] > 0; h, w = a.shape; run = np.full(w, 999.0); up = np.zeros((h, w))
    for y in range(h - 1, -1, -1): run = np.where(a[y], 0, run + 1); up[y] = run
    yy, xx = np.mgrid[0:h, 0:w]; n = ct(0.55 * N1[(yy + int(t * 90)) % 600, xx] + 0.45 * N2[(yy + int(t * 140)) % 600, xx]); H = high * np.clip(N1[300, :w] * 1.7 - 0.2, 0.25, 1.3)[None, :]; q = up / H; under = canvas((h, w)); v = np.where((up > 0) & (up < 60), 1.05 - q - (1 - n) * (0.6 + 1.2 * q), -1)
    for lo, i in ((0, 1), (0.16, 2), (0.42, 3)): fill(under, v > lo, DARK[i])
    edge = a & ~np.roll(a, 1, 0); fill(im, edge, DARK[3]); fill(im, a & ~np.roll(a, -1, 1) & ~edge, DARK[2]); k = a; under[k] = im[k]; return under
if __name__ == "__main__":
    S = (150, 200); im = canvas(S); B = (100, 34); A = [((21, 22), 46, 80, 58), ((-21, 22), 134, 100, 122), ((24, 28), 6, 40, 18), ((-24, 28), 174, 140, 162), ((19, 38), -30, 4, -14), ((-19, 38), 210, 176, 194)]; L = []
    for (sx, sy), u, f, s in A: s0 = (B[0] + sx, B[1] + sy); e = (s0[0] + 20 * math.cos(rad(u)), s0[1] - 20 * math.sin(rad(u))); L.append((s0, e, (e[0] + 18 * math.cos(rad(f)), e[1] - 18 * math.sin(rad(f))), s))
    god(im, 0, B, L, 5, 1.3, melt=noise(S, 5, 3)); g = glow(im, 0.3, noise((600, 200), 8, 5), noise((600, 200), 4, 6), 14); bg = Image.new("RGBA", (200, 150), (112, 126, 132, 255)); bg.alpha_composite(Image.fromarray(g)); bg.resize((1600, 1200), 0).convert("RGB").save(sys.argv[1])
