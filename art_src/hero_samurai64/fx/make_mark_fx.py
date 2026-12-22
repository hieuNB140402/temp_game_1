"""Hỏa Ngục Dấu Ấn for the 64 x 64 samurai, in his own pixels (4.963 pt): the hell brand (a diamond with a cross, its upright arm run out
into a blade point below and a flame above) flicked off the katana's point, flying at the enemy, seared into his chest, its fire climbing
over his head where the mark ignites as the tsuba clicks home; the lasting mark (a small looping sprite, KarmaAura); and, when the target was
clean (extra action), the brand's fire leaping back to the samurai. No rings, halos or soft glow: strokes, streaks, tongues, sparks.
FxFlip sheets mark64_*; prints the data/karma_fx.json layers for vfx_karma_mark.

  python -I make_mark_fx.py <game root> [preview.png]
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, RAMP, canvas, put, rim, sheet

GAME = sys.argv[1]
FR = 1.0 / 30.0                       # one sheet frame per game frame (33 ms)
GOLDR = [(26, 4, 10), (72, 30, 10), (140, 72, 18), (204, 124, 32), (240, 176, 64), (255, 220, 120), (255, 248, 214)]   # the stolen turn: gold

# timing, seconds from the start of the action (the clip skill_mark in rig/tools/wip/mark.py is built on the same numbers)
T_THROW = 0.30                        # the flick throws the brand off the point
T_HIT = 0.40                          # it sears into the enemy's chest
T_CLIMB0, T_CLIMB1 = 0.44, 0.66       # its fire climbs over his head
T_IGNITE = 0.72                       # the tsuba clicks home: the mark ignites over him (the impact, impactMs 800; the hit-stop at T_HIT holds this sheet back by about 0.08 s: KarmaAura shows the lasting mark)
T_END = 1.20
# geometry, art px from the feet (y up is negative): the hero's at (0, 0), the enemy's 561.6 pt (113.2 px) in front of him
TIP = (50.5, -39.6)                   # the katana's point at the throw (the clip at 0.30 s)
ENEMY_DX = 561.6 / PX
CHEST = (-4.4, -38.0)                 # where the brand sears in, from the enemy's feet
MARK = (-4.4, -80.0)                  # the lasting mark's centre, from the enemy's feet (KarmaAura MARK_AT: -22, -397 pt)
HILT = (9.0, -29.0)                   # the samurai's hilt at rest (the stolen fire lands there)


# ---------------------------------------------------------------- drawing helpers
def heat_to_img(heat, im, cool=0, pal=RAMP):
    """Hard bands of a ramp from a heat field (no gradients) for the pixels that are still empty."""
    c = np.where(heat > 0.8, 6, np.where(heat > 0.56, 5, np.where(heat > 0.36, 4, np.where(heat > 0.19, 3, 2))))
    c = np.clip(c - cool, 1, 6)
    on = (heat > 0.0) & (im[..., 3] == 0)
    for i in range(1, 7):
        im[on & (c == i)] = (*pal[i], 255)


def inside(cx, cy, a, shape):
    """Pixels inside the diamond of half size a round (cx, cy) (a mask of `shape`)."""
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]] + 0.5
    return np.abs(xs - cx) + np.abs(ys - cy) < a - 0.2


def ltongue(heat, x0, y0, d, w0, ln, ph, t, level=0.9, amp=1.2):
    """A tongue of fire lying along direction d from (x0, y0): wide and hot at the root, a wavering thin tip (a comet's tail)."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    prev, steps = None, max(2, int(ln))
    for k in range(steps + 1):
        u = k / steps
        c = np.array([x0, y0]) + d * ln * u + n * amp * u ** 1.3 * math.sin(ph + t * 40.0 + u * 5.0)
        if prev is not None:
            hw = max(0.3, w0 * (1.0 - u) ** 0.8)
            stroke(heat, prev, c, hw, hw, level * (1.0 - 0.55 * u))
        prev = c


def stroke(heat, a, b, r0, r1, level):
    """A straight stroke from a to b, r0 -> r1 px thick on each side (tapered), its core at `level`."""
    H, W = heat.shape
    a, b = np.asarray(a, float), np.asarray(b, float)
    x0, x1 = int(max(0, min(a[0], b[0]) - max(r0, r1) - 2)), int(min(W, max(a[0], b[0]) + max(r0, r1) + 3))
    y0, y1 = int(max(0, min(a[1], b[1]) - max(r0, r1) - 2)), int(min(H, max(a[1], b[1]) + max(r0, r1) + 3))
    if x1 <= x0 or y1 <= y0:
        return
    ys, xs = np.mgrid[y0:y1, x0:x1] + 0.5
    ab = b - a
    u = np.clip(((xs - a[0]) * ab[0] + (ys - a[1]) * ab[1]) / max(1e-6, float(ab @ ab)), 0.0, 1.0)
    d = np.hypot(xs - (a[0] + ab[0] * u), ys - (a[1] + ab[1] * u))
    r = r0 + (r1 - r0) * u
    v = np.where(d <= r, level * (1.0 - 0.45 * d / np.maximum(r, 1e-3)), 0.0)
    heat[y0:y1, x0:x1] = np.maximum(heat[y0:y1, x0:x1], v)


def tongue(heat, cx, base, w0, h, ph, t, level=1.0, amp=None, lean=0.0):
    """One tongue of fire: wide at the root, narrowing to a wavering tip (from make_pyre_fx.py)."""
    H, W = heat.shape
    if h < 1.0 or w0 < 0.4:
        return
    amp = 0.085 * h if amp is None else amp
    for k in range(int(h) + 1):
        u = k / max(1.0, h)
        sway = amp * u ** 1.4 * math.sin(ph + t * 9.0 + u * 3.4) + 0.4 * amp * u ** 2 * math.sin(ph * 1.7 - t * 13.0 + u * 7.0) + lean * u ** 1.3
        hw = w0 * (1.0 - u) ** 0.7 * (1.0 + 0.14 * math.sin(t * 17.0 + k * 0.42 + ph))
        if hw < 0.35:
            continue
        y = int(base - k)
        if not 0 <= y < H:
            continue
        x0, x1 = max(0, int(cx + sway - hw - 1)), min(W, int(cx + sway + hw + 2))
        xs = np.arange(x0, x1) + 0.5
        d = np.abs(xs - (cx + sway)) / hw
        v = np.where(d <= 1.0, (1.0 - u) ** 1.05 * (1.0 - 0.6 * d) * level, 0.0)
        h0 = heat[y, x0:x1]
        heat[y, x0:x1] = h0 + v - h0 * v


def sparks(im, x0, y0, t, n, seed, ang=-90.0, spread=70.0, speed=(60.0, 160.0), life=0.3, grav=120.0, pal=RAMP):
    """Short white-hot streaks along their flight, cooling as they slow (from make_pyre_fx.py, with a direction)."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = math.radians(ang + float(r.uniform(-spread, spread)))
        v = float(r.uniform(*speed))
        lt = life * float(r.uniform(0.6, 1.0))
        if t > lt or t < 0:
            continue
        x, y = x0 + math.cos(a) * v * t, y0 + math.sin(a) * v * t + grav * t * t
        dx, dy = math.cos(a), math.sin(a) + 2.0 * grav * t / v
        nrm = math.hypot(dx, dy)
        c = 6 if t < 0.4 * lt else 5 if t < 0.7 * lt else 4
        for k in range(3 if t < 0.5 * lt else 2):
            xx, yy = int(round(x - dx / nrm * k)), int(round(y - dy / nrm * k))
            if 0 <= xx < im.shape[1] and 0 <= yy < im.shape[0] and im[yy, xx, 3] == 0:
                im[yy, xx] = (*pal[max(3, c - k)], 255)


def streak(im, x, y, dx, dy, n, cols):
    """A straight pixel streak of n px from (x, y) along (dx, dy), coloured from cols[0] (head) to cols[-1] (tail)."""
    nrm = math.hypot(dx, dy)
    for k in range(int(n)):
        c = cols[min(len(cols) - 1, int(k * len(cols) / max(1, n)))]
        put(im, x + dx / nrm * k, y + dy / nrm * k, c)


# ---------------------------------------------------------------- the brand
def brand(heat, cx, cy, k, lv_d=0.72, lv_c=1.0, lv_s=1.0, top=2.5, bottom=2.5):
    """The hell brand at size k (k 1 = the lasting mark, 9 x 9 px diamond): a diamond with a cross in it, the upright arm run out above
    the diamond into a flame and below it into a blade point. Diamond edges at lv_d, the cross at lv_c, the spikes at lv_s."""
    a = 4.0 * k
    rd = 0.45 + 0.25 * k     # the diamond's half thickness
    rc = 0.45 + 0.33 * k     # the cross's
    v = [(cx, cy - a), (cx + a, cy), (cx, cy + a), (cx - a, cy)]
    for i in range(4):
        stroke(heat, v[i], v[(i + 1) % 4], rd, rd, lv_d)
    arm = 1.7 * k
    stroke(heat, (cx - arm, cy), (cx + arm, cy), rc, rc, lv_c)
    stroke(heat, (cx, cy - arm), (cx, cy + arm), rc, rc, lv_c)
    stroke(heat, (cx, cy - a - 0.6 * k), (cx, cy - a - top * k), rc, 0.3, lv_s)        # above: the flame
    stroke(heat, (cx, cy + a + 0.6 * k), (cx, cy + a + bottom * k), rc, 0.25, lv_s)    # below: the blade point


# the lasting mark, drawn by hand on the samurai's grid (9 x 13 px, the centre at (4, 6)): w white-hot, y gold, o orange, d red
GLYPH = ["....w....",
         "....w....",
         "....y....",
         "...o.o...",
         "..o.w.o..",
         ".o..w..o.",
         "y.wwwww.y",
         ".o..w..o.",
         "..o.w.o..",
         "...o.o...",
         "....y....",
         "....w....",
         "....o...."]
GC = {"w": RAMP[6], "y": RAMP[5], "o": RAMP[4], "d": RAMP[3]}
GW, GH, GX0, GY0 = 15, 25, 3, 10      # the loop's frame: the glyph's top-left at (GX0, GY0), its centre at (GX0 + 4, GY0 + 6)


def glyph_frame(i, n):
    """Frame i of n of the lasting mark: the cross breathes (white / gold), one hot pixel runs round the diamond, the top spike licks up
    as a small flame that tears off; the dark rim keeps it readable on any background."""
    im = canvas(GW, GH)
    hot = i % n < n // 2
    ring = [(4, 2), (5, 3), (6, 4), (7, 5), (8, 6), (7, 7), (6, 8), (5, 9), (4, 10), (3, 9), (2, 8), (1, 7), (0, 6), (1, 5), (2, 4), (3, 3)]
    run = ring[(i * len(ring)) // n]
    for y, row in enumerate(GLYPH):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            col = GC[ch]
            if ch == "w" and not hot and 3 <= y <= 9:
                col = RAMP[5] if (x, y) != (4, 6) else RAMP[6]
            if (x, y) == run:
                col = RAMP[6]
            put(im, GX0 + x, GY0 + y, col)
    # the flame off the top spike: 1-3 px that sway, a piece tearing off and rising
    ph = 2.0 * math.pi * i / n
    hgt = 2 + int(round(1.0 + math.sin(ph * 2.0)))
    sway = int(round(0.8 * math.sin(ph)))
    for k in range(hgt):
        put(im, GX0 + 4 + (sway if k >= 1 else 0), GY0 - 1 - k, RAMP[5] if k == 0 else RAMP[4] if k < hgt - 1 else RAMP[3])
    rise = (i * 5) % 7
    if rise < 5:
        put(im, GX0 + 4 + (1 if i % 2 else -1), GY0 - 3 - hgt - rise // 2, RAMP[5 if rise < 2 else 4])
    rim(im, RAMP[0])
    return im


# ---------------------------------------------------------------- the throw: a flash off the point as the brand leaves it (pivot = the point)
TW, TH, TX0, TY0 = 40, 30, 12, 15


def throw(t):
    im = canvas(TW, TH)
    tb = t - T_THROW
    if tb < FR * 0.5:   # the flick's flash: a flat streak forward along the throw, a short one across (a flare, not a ring)
        for k in range(-5, 19):
            put(im, TX0 + k, TY0, RAMP[6] if -2 < k < 12 else RAMP[5])
        for k in range(-3, 14):
            put(im, TX0 + k, TY0 - 1, RAMP[5]); put(im, TX0 + k, TY0 + 1, RAMP[5])
        for k in range(-7, 8):
            put(im, TX0 + 1, TY0 + k, RAMP[6] if abs(k) < 3 else RAMP[5])
    elif tb < 1.5 * FR:
        for k in range(2, 14):
            put(im, TX0 + k, TY0, RAMP[5] if k < 9 else RAMP[4])
        for k in range(-3, 4):
            put(im, TX0 + 1, TY0 + k, RAMP[5] if abs(k) < 2 else RAMP[4])
    rim(im, RAMP[1])
    sparks(im, TX0, TY0, tb, 10, 3, -10.0, 35.0, (40.0, 230.0), 0.17, 160.0)
    return im


# ---------------------------------------------------------------- the brand in flight (pivot = its centre), carried from the point to the chest
FW, FH, FX0, FY0 = 84, 52, 62, 26
FLY_FROM = np.array(TIP)
FLY_TO = np.array([ENEMY_DX + CHEST[0], CHEST[1]])
FLY_DIR = (FLY_TO - FLY_FROM) / np.linalg.norm(FLY_TO - FLY_FROM)


def fly(t):
    """The brand flies out of the flick growing as it comes at him (k 1.5 -> 2.2): a dark seal edged in fire with a white-hot cross,
    a comet of tongues streaming back off it and embers shed along the way."""
    im = canvas(FW, FH)
    u = min(1.0, max(0.0, (t - T_THROW) / (T_HIT - T_THROW)))
    k = 1.5 + 0.7 * u
    a = 4.0 * k
    trail = 10.0 + 44.0 * u
    heat = np.zeros((FH, FW))
    back = -FLY_DIR
    nrm = np.array([-back[1], back[0]])
    for j, (off, ln, w, lv) in enumerate(((0.0, 1.0, 0.62 * a, 0.95), (-0.55, 0.72, 0.36 * a, 0.8), (0.55, 0.72, 0.36 * a, 0.8),
                                          (-0.95, 0.42, 0.22 * a, 0.62), (0.95, 0.42, 0.22 * a, 0.62))):
        root = np.array([FX0, FY0]) + nrm * off * a + back * (0.25 * a + abs(off) * 0.55 * a)
        ltongue(heat, root[0], root[1], back, w, trail * ln, j * 1.9, t, lv, amp=1.0 + 1.2 * abs(off))
    if u > 0.3:   # embers shed behind it
        r = np.random.default_rng(int(t * 1000))
        for e in range(6):
            q = np.array([FX0, FY0]) + back * float(r.uniform(trail * 0.6, trail * 1.1)) + nrm * float(r.uniform(-a, a))
            stroke(heat, q, q, 0.6, 0.6, 0.5)
    heat_to_img(heat, im)
    rim(im, RAMP[1])
    hb = np.zeros((FH, FW))
    brand(hb, FX0, FY0, k, 0.8, 1.0, 1.0)
    seal = canvas(FW, FH)
    heat_to_img(hb, seal)
    seal[inside(FX0, FY0, 4.0 * k, (FH, FW)) & (seal[..., 3] == 0)] = (*RAMP[1], 255)
    rim(seal, RAMP[0])
    on = seal[..., 3] > 0
    im[on] = seal[on]
    return im


# ---------------------------------------------------------------- the brand seared into the chest, its fire climbing over his head, the mark igniting
SW, SH = 96, 132
SX0, SY0 = 48, 122                    # the enemy's feet in the frame (art px), x on the mark's column
SC = (SX0, SY0 + CHEST[1])            # the seared brand's centre
SM = (SX0, SY0 + MARK[1])             # the lasting mark's centre
K_SEAR = 2.6


T_FUSE0, T_FUSE1 = 0.88, 1.16          # the seared brand burns out like a fuse, from its top round both sides to its point
_SA = np.mgrid[0:SH, 0:SW] + 0.5
FUSE = np.abs(np.arctan2(_SA[1] - SC[0], -(_SA[0] - SC[1]))) / math.pi   # 0 straight above the brand's centre .. 1 straight below


def sear(t):
    im = canvas(SW, SH)
    heat = np.zeros((SH, SW))       # the brand on his chest (cools)
    fx = np.zeros((SH, SW))         # the climb and the ignition (stay hot)
    tb = t - T_HIT
    cx, cy = SC
    # 1. the stamp: the brand slams in big and white, snaps down to its size and is burnt in, cools a band or two, then burns out
    cool = 0
    if tb < FR * 0.5:
        k, lv = K_SEAR * 1.4, 1.0
    elif tb < 1.5 * FR:
        k, lv = K_SEAR * 1.16, 1.0
    else:
        k = K_SEAR
        u = min(1.0, max(0.0, (t - T_HIT - 2 * FR) / (T_FUSE0 - T_HIT - 2 * FR)))
        lv, cool = 0.98 - 0.22 * u, (0 if u < 0.5 else 1)
    brand(heat, cx, cy, k, lv * (1.0 if tb < 1.5 * FR else 0.74), lv, lv)
    if tb > 1.5 * FR:   # it smoulders: tongues licking up off the two upper edges and the flame on top
        for j in range(-3, 4):
            x = cx + j * 3.2
            base = cy - (4 * k - abs(j) * 3.2) - 1
            tongue(heat, x, base, 1.5, (4.0 + 4.0 * (1 - abs(j) / 3)) * (1.0 - 0.3 * cool) * (1.0 + 0.3 * math.sin(t * 23 + j)), j * 1.3, t, 0.8)
    if tb < FR * 0.5:   # the slam: a flat white flash streak across his chest and a short one upright
        for kx in range(-34, 35):
            put(im, cx + kx, cy, RAMP[6] if abs(kx) < 22 else RAMP[5])
            if abs(kx) < 16:
                put(im, cx + kx, cy - 1, RAMP[5]); put(im, cx + kx, cy + 1, RAMP[5])
        for ky in range(-26, 27):
            put(im, cx, cy + ky, RAMP[6] if abs(ky) < 14 else RAMP[5])
            if abs(ky) < 9:
                put(im, cx - 1, cy + ky, RAMP[5]); put(im, cx + 1, cy + ky, RAMP[5])
    # 2. the climb: a tongue of fire shoots up off the brand's flame to over his head and waits there for the click
    if T_CLIMB0 <= t < T_IGNITE + 0.01:
        u = min(1.0, (t - T_CLIMB0) / (T_CLIMB1 - T_CLIMB0))
        u = 1.0 - (1.0 - u) ** 2
        y0 = cy - 4 * K_SEAR - 5 * K_SEAR * 0.5
        hy = y0 + (SM[1] + 8 - y0) * u          # the head: it stops just under the mark's place and burns there
        if u < 1.0:
            stroke(fx, (cx, hy + 3), (cx, min(y0, hy + 3 + 26.0 * (1.0 - 0.6 * u))), 1.3, 0.4, 0.8)    # the column under the head
            for j in range(3):   # pieces of it torn off on the way up
                yy = hy + 8 + j * 7 + 5 * u
                if yy < y0:
                    tongue(fx, cx + (j % 2 - 0.5) * 3.0, yy, 0.9, 3.5, j * 2.0, t, 0.6, amp=0.6)
        tongue(fx, cx, hy + 5, 3.0, 16.0 if u < 1.0 else 10.0 + 2.0 * math.sin(t * 40.0), 0.7, t, 1.0, amp=1.0)
    # 3. the ignition (the click): a tall flare through the mark, fire bursting up off it and sparks; the lasting mark shows under it
    ti = t - T_IGNITE
    mx, my = SM
    if 0 <= ti < 0.16:
        g = 1.0 - ti / 0.16
        for j, (dx, hh, w) in enumerate(((0.0, 17.0, 2.6), (-6.0, 11.0, 1.8), (6.0, 11.0, 1.8))):
            tongue(fx, mx + dx, my - 8 + abs(dx) * 0.7, w * (0.5 + 0.5 * g), hh * (0.3 + 0.7 * g), 1.1 + j, t, 1.0, amp=1.0, lean=dx * 0.25)
    heat_to_img(fx, im)
    if 0 <= ti < 4 * FR:
        f = min(3, int(ti / FR + 0.5))
        up, dn, side = [(26, 18, 7), (20, 13, 5), (12, 7, 3), (6, 3, 2)][f]
        for ky in range(-up, dn + 1):
            put(im, mx, my + ky, RAMP[6] if -up * 0.6 < ky < dn * 0.6 else RAMP[5])
            if f < 2 and -up * 0.5 < ky < dn * 0.5:
                put(im, mx - 1, my + ky, RAMP[5]); put(im, mx + 1, my + ky, RAMP[5])
        for kx in range(-side, side + 1):
            put(im, mx + kx, my, RAMP[6] if abs(kx) < side * 0.6 else RAMP[5])
    # the brand: cooled bands, and the fuse: what it has passed is gone, its front burns gold
    b = canvas(SW, SH)
    heat_to_img(heat, b, cool)
    if tb >= 1.5 * FR:   # burnt in: a dark seal edged in fire, like the brand that flew and the mark over his head
        b[inside(cx, cy, 4.0 * k, (SH, SW)) & (b[..., 3] == 0)] = (*RAMP[1], 255)
    d = (t - T_FUSE0) / (T_FUSE1 - T_FUSE0) * 1.08
    if d > 0:
        on = b[..., 3] > 0
        b[on & (FUSE < d)] = 0
        front = on & (FUSE >= d) & (FUSE < d + 0.07) & (b[..., 0] > 60)
        b[front] = (*RAMP[5], 255)
    on = (b[..., 3] > 0) & (im[..., 3] == 0)
    im[on] = b[on]
    rim(im, RAMP[1])
    if 0 <= tb < 0.35:   # sparks off the stamp, thrown out and falling
        sparks(im, cx, cy, tb, 22, 5, -90.0, 180.0, (60.0, 260.0), 0.3, 260.0)
    if 0 <= ti < 0.3:
        sparks(im, mx, my - 6, ti, 14, 6, -90.0, 75.0, (40.0, 170.0), 0.26, 160.0)
    if 0 < d < 1.0:   # sparks off the two fuse fronts
        for sgn in (-1, 1):
            a = d * math.pi
            r = 4.0 * K_SEAR / (abs(math.sin(a)) + abs(math.cos(a)))
            sparks(im, cx + sgn * r * math.sin(a), cy - r * math.cos(a), (t * 7.0) % 0.1, 3, int(t * 90) + sgn, -90.0, 60.0, (30.0, 70.0), 0.1, 80.0)
    return im


# ---------------------------------------------------------------- the extra action: the brand's fire leaps back to the samurai (KarmaAura plays these)
STEAL_FROM = np.array([ENEMY_DX + MARK[0], MARK[1]])
STEAL_TO = np.array(HILT)
STEAL_DIR = (STEAL_TO - STEAL_FROM) / np.linalg.norm(STEAL_TO - STEAL_FROM)
CW, CH = 54, 32
CX0, CY0 = 8, 26                     # the comet's head (pivot); the tail runs back up towards the enemy


def steal(i):
    """A gold comet: a white-hot head and a wavering tail of fire back along its path."""
    im = canvas(CW, CH)
    heat = np.zeros((CH, CW))
    back = -STEAL_DIR
    n = 34.0 + 8.0 * min(i, 2) / 2.0
    ltongue(heat, CX0, CY0, back, 2.4, n, i * 1.7, i * FR, 1.0, amp=1.4)
    nrm = np.array([-back[1], back[0]])
    for sgn in (-1, 1):
        ltongue(heat, CX0 + nrm[0] * sgn * 1.5, CY0 + nrm[1] * sgn * 1.5, back, 1.0, n * 0.55, i * 2.3 + sgn, i * FR, 0.7, amp=1.0)
    stroke(heat, (CX0, CY0), (CX0, CY0), 1.6, 1.6, 1.0)
    heat_to_img(heat, im, 0, GOLDR)
    rim(im, GOLDR[1])
    return im


KW, KH, KX0, KY0 = 34, 30, 17, 15     # the catch at his hilt (pivot = the hilt)


def catch(i):
    im = canvas(KW, KH)
    up, side = [(11, 9), (7, 6), (4, 3), (0, 0)][min(i, 3)]
    for k in range(-up, up // 2 + 1):
        put(im, KX0, KY0 + k, GOLDR[6] if abs(k) < up * 0.6 else GOLDR[5])
    for k in range(-side, side + 1):
        put(im, KX0 + k, KY0, GOLDR[6] if abs(k) < side * 0.6 else GOLDR[5])
    rim(im, GOLDR[1])
    sparks(im, KX0, KY0, i * FR, 10, 9, -90.0, 80.0, (50.0, 130.0), 0.2, 140.0, GOLDR)
    return im


UW, UH, UX0, UY0 = 46, 96, 23, 90     # the surge behind him (pivot = his feet)


def surge(i):
    """Behind him, tongues of gold fire run up his back and off his shoulders and helmet, then tear off and rise: the turn is his again."""
    im = canvas(UW, UH)
    heat = np.zeros((UH, UW))
    t = i * FR
    g = min(1.0, t / 0.07) * max(0.0, 1.0 - max(0.0, t - 0.16) / 0.22)
    for j, (dx, base, hh, w) in enumerate(((-6.0, -30.0, 34.0, 3.0), (5.0, -34.0, 40.0, 3.2), (-1.0, -44.0, 30.0, 2.6), (-11.0, -22.0, 20.0, 2.0), (10.0, -24.0, 22.0, 2.0))):
        tongue(heat, UX0 + dx, UY0 + base, w * (0.6 + 0.4 * g), hh * g * (1.0 + 0.5 * t), j * 1.4, t, 0.95, amp=1.4, lean=dx * 0.2)
        if t > 0.08:
            if j < 3:   # the tip torn off, rising
                rise = (t - 0.08) * 110.0
                tongue(heat, UX0 + dx, UY0 + base - hh * g - 2 - rise, 1.0, 4.0 * max(0.2, g), j, t, 0.7, amp=0.6)
    heat_to_img(heat, im, 0 if g > 0.5 else 1, GOLDR)
    rim(im, GOLDR[1])
    return im


def frames_over(fn, t0, t1):
    out, t = [], t0
    while t < t1 - 1e-6:
        out.append((fn(t), int(round(FR * 1000))))
        t += FR
    return out


def main():
    built = {}
    n = 16
    built["mark64_glyph"] = sheet(GAME, "mark64_glyph", [(glyph_frame(i, n), 70) for i in range(n)], (GX0 + 4, GY0 + 6), loop=True)
    built["mark64_throw"] = sheet(GAME, "mark64_throw", frames_over(throw, T_THROW, T_THROW + 0.2), (TX0, TY0))
    built["mark64_fly"] = sheet(GAME, "mark64_fly", frames_over(fly, T_THROW, T_HIT - 1e-3), (FX0, FY0))
    built["mark64_sear"] = sheet(GAME, "mark64_sear", frames_over(sear, T_HIT, T_END), (SX0, SY0))
    built["mark64_steal"] = sheet(GAME, "mark64_steal", [(steal(i), 33) for i in range(5)], (CX0, CY0))
    built["mark64_catch"] = sheet(GAME, "mark64_catch", [(catch(i), 33) for i in range(7)], (KX0, KY0))
    built["mark64_surge"] = sheet(GAME, "mark64_surge", [(surge(i), 33) for i in range(13)], (UX0, UY0))
    p = round(PX, 3)
    layers = [
        {"fx": "mark64_throw", "anchor": "hero_ground", "dx": round(TIP[0] * PX, 1), "dy": round(TIP[1] * PX, 1), "t": T_THROW, "px": p, "z": 35},
        {"fx": "mark64_fly", "anchor": "hero_ground", "dx": round(TIP[0] * PX, 1), "dy": round(TIP[1] * PX, 1), "t": T_THROW, "px": p, "z": 35,
         "to": "enemy_ground", "to_dx": round(CHEST[0] * PX, 1), "to_dy": round(CHEST[1] * PX, 1), "travel": round(T_HIT - T_THROW, 3)},
        {"fx": "mark64_sear", "anchor": "enemy_ground", "dx": round(CHEST[0] * PX, 1), "dy": 0, "t": T_HIT, "px": p, "z": 35,
         "shakes": [[T_HIT, 6.0], [T_IGNITE, 4.0]], "stop": [T_HIT, 0.04]},
    ]
    print(json.dumps(layers))
    if len(sys.argv) > 2:
        rows = list(built.values())
        wmax = min(4000, max(r.width for r in rows))
        pv = Image.new("RGBA", (wmax, sum(r.height for r in rows) + 10 * len(rows)), (88, 94, 106, 255))
        y = 0
        for r in rows:
            pv.alpha_composite(r.crop((0, 0, min(r.width, wmax), r.height)), (0, y)); y += r.height + 10
        pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).save(sys.argv[2])


if __name__ == "__main__":
    main()
