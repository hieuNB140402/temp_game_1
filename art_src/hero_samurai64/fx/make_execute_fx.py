"""Diêm La Trảm (EXECUTE) for the 64 x 64 samurai, in his own pixels (4.96 pt), round 8 (round 7's effects; round 4's swing in the clip):
the judgement of the king of hell, from where he stands. Deep in his stance he bows his head and the power gathers (dark fire low at his
feet, stones lifting off the floor, embers); the head comes up with 2/10 of the steel out (a small glint at the mouth; the eyes burn:
ExecutionVfx / EyeFire); then one level sweep round him, seen a little from above. Its trace hangs where the sweep ends, its belly on the
point (TRACE_AT). The trace is the round 6 crescent (two ellipse arcs that bend evenly and softly,
opening towards him, the belly towards the enemy) laid flat in the cut's plane and projected (GEOMETRY: tilt 70 deg, the depth x cos 70),
and it swells into one huge flat crescent of hellfire (white-hot on its cutting edge, red inside, a dark outline, clean pixel stair-steps)
flying at the enemy belly first, round it (its far half drawn behind the hero and the enemy, its near half in front), and off the screen.
Where it passed, the cut burns across the enemy where the sweep's plane went through it: a kill splits it into an upper and a lower half
there (the upper one thrown up off it, ExecutionAsh), and both go up as ash; when it stands, a burning scar stays on that curve. FxFlip
sheets; the crescent (the owner's half-moon) is the only round shape; binary alpha.

  python -I make_execute_fx.py <game root> [preview.png]

Prints the data/karma_fx.json layers for vfx_execute (the gather, the trace's far and near halves) and the geometry for data/skills.json
"executeFx" and for the clip;
the glint, the crescent's flight, the slash on the enemy, the shards, the ash and the scar are played by ExecutionVfx (they follow the blade
or the enemy, or depend on the outcome). The geometry must match the clip (rig/tools/wip/execute.py): see GEOMETRY below.
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, RAMP, STEEL, canvas, put, rim, sheet

GAME = sys.argv[1]
ASH = [(46, 40, 42), (84, 76, 74), (128, 118, 112), (176, 166, 156)]   # warm greys, dark -> pale
OBSID = [(16, 6, 12), (40, 10, 20), (92, 16, 28)]         # the shards: black glass with a red sheen

# GEOMETRY (art px, y down). The crescent is round 6's, in its own plane: a moon's crescent of two smooth curves, its cutting edge an
# ellipse QA x QB, its inner edge a second ellipse QI (centre offset towards the opening and a little up, axes, in the first's frame), both
# true ellipse arcs that bend evenly round to two sharp horns where they cross (TH_UP far, TH_LO near: angles on the first). Round 7 lays
# it flat: it is a blade of qi lying in the horizontal plane of the cut (turned 90 deg about the axis that points at the enemy), turned
# YAW deg in that plane (its belly a little to the far side, so the far horn starts at the scabbard's mouth and the belly leads up along
# the flight to the enemy's waist), and seen by the camera from a little above: the plane's depth is shrunk by K = cos(TILT) on the screen
# (TILT 70: the plane flat, the camera 20 deg above it), the far side up, the near side down (proj). The arms, foreshortened, are kept at
# least MINW screen px thick (tapering into the horns in the last 20 deg). The colour bands go across it (u: 0 on the cutting edge .. 1 on
# the inner edge, from the screen distances to the two edges). Each frame is drawn at the sub-pixel offset that gives the cleanest
# stair-steps (_clean), and in two halves split at the belly's row (_split: the far one is drawn behind the hero or the enemy, the near
# one in front). The blade's point runs on the cutting edge at ST round T (from the hero's feet; the far horn on MOUTH, the scabbard's
# mouth as the blade clears it): the clip (rig/tools/wip/execute.py _T _EA _EB _YAW _K) is that curve. The trace of the draw is the
# crescent at ST round T; the crescent swells out of it (QSCALE), its belly leading: at launch on the trace's belly, at the blow QTO past
# P (data "cut" dx dy, from the enemy's feet). The cut on the enemy is round 6's (TAU, BODY_W, CUT_DEPTH): near enough the circle of RC
# through P and FITX either side (the slash, the scar, ExecutionAsh).
TAU = -6.4                                                       # the cut on the enemy (round 6's line)
QA, QB = 42.0, 36.0
QI = (-9.0, -1.5, 35.5, 31.0)
TILT, YAW = 70.0, -18.0
K = math.cos(math.radians(TILT))
MOUTH = (-2.26, -17.63)                                          # the clip: the point leaves the scabbard there
ST = 0.62                                                        # the clip's _EA _EB = QA QB * ST
SQ = 1.4                                                         # the crescent in flight: about 93 x 35 art px
QSCALE = [ST, 0.95] + [SQ] * 6
QTO = 24.0                                                       # at the blow its belly is this far past P (art px): the arms either side of the body
MINW = (2.0, 2.5)                                                # the arms at least this thick (screen px): the trace, the crescent
BODY_W, FITX, CUT_DEPTH = 30.0, 24.0, 51.5 / 181.6
BODY_B = BODY_W * CUT_DEPTH
_rise = BODY_B * (1.0 - math.sqrt(1.0 - (FITX / BODY_W) ** 2))
RC = (FITX * FITX + _rise * _rise) / (2.0 * _rise)
SLIDE = (0.8, -0.6)                                              # a kill: the way the upper half is thrown (up off the curve, on the crescent's way)
_c, _s = math.cos(math.radians(TAU)), math.sin(math.radians(TAU))
_cy, _sy = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))


def rot(x, y):
    return (_c * x - _s * y, _s * x + _c * y)


def proj(u, v):
    """A point of the crescent's plane (u towards the enemy, v towards us) on the screen."""
    return (u * _cy - v * _sy, K * (u * _sy + v * _cy))


def _horns():
    th = np.radians(np.linspace(-180.0, 180.0, 36001))
    f = ((QA * np.cos(th) - QI[0]) / QI[2]) ** 2 + ((QB * np.sin(th) - QI[1]) / QI[3]) ** 2 - 1.0
    k = np.nonzero(np.diff(np.sign(f)))[0]
    return float(np.degrees(th[k[0]])), float(np.degrees(th[k[-1]]))


TH_UP, TH_LO = _horns()                                          # about -124 and 148


def edge(th, scale):
    """The cutting edge at th deg, on the screen, from the crescent's centre."""
    return proj(QA * scale * math.cos(math.radians(th)), QB * scale * math.sin(math.radians(th)))


T = (MOUTH[0] - edge(TH_UP, ST)[0], MOUTH[1] - edge(TH_UP, ST)[1])   # the trace's centre, from the hero's feet
CC = rot(0.0, -RC)                                               # the cut's circle's centre, from P
# where the trace hangs (round 8: only placed, its sheets as round 7): round 4's swing (the clip) ends in front of him at shoulder height,
# the point at TIP_END at 1.90; the trace's belly is put there (its centre TRACE_AT), and the crescent leaves from there
STEP = 14.0                                                      # he steps this far into the cut (the clip's STEP, 2026-12-22)
TIP_END = (45.79 + STEP, -34.98)
TRACE_AT = (TIP_END[0] - edge(0.0, ST)[0], TIP_END[1] - edge(0.0, ST)[1])
TBELLY = TIP_END                                                 # the trace's belly, from the hero's feet


def _shape(scale, w, h, ox, oy, belly=True, sub=(0.0, 0.0), minw=0.0):
    """The flat crescent on a w x h canvas at `scale`, its belly (belly=True) or its centre at (ox, oy) + sub: inside (bool), u across
    (0 = the cutting edge .. 1 = the inner edge), th (deg along the cutting edge: TH_UP at the far horn .. TH_LO)."""
    yy, xx = np.mgrid[0:h, 0:w]
    X, Y = xx + 0.5 - ox - sub[0], yy + 0.5 - oy - sub[1]
    if belly:
        bx, by = edge(0.0, scale)
        X, Y = X + bx, Y + by
    # the screen -> the plane (at scale 1): undo the depth's shrink, then the yaw
    m = np.array([[_cy, _sy / K], [-_sy, _cy / K]]) / scale     # (u, v) = m @ (X, Y)
    u_, v_ = m[0, 0] * X + m[0, 1] * Y, m[1, 0] * X + m[1, 1] * Y

    def dist(cx, cy, a, b):
        """rho (1 on the ellipse) and the screen distance to it (first order)."""
        du, dv = u_ - cx, v_ - cy
        r = np.hypot(du / a, dv / b)
        gu, gv = du / a ** 2 / np.maximum(r, 1e-6), dv / b ** 2 / np.maximum(r, 1e-6)
        gx, gy = m[0, 0] * gu + m[1, 0] * gv, m[0, 1] * gu + m[1, 1] * gv
        return r, np.abs(1.0 - r) / np.maximum(np.hypot(gx, gy), 1e-6)
    ro, d_out = dist(0.0, 0.0, QA, QB)
    ri, d_in = dist(*QI)
    th = np.degrees(np.arctan2(v_ / QB, u_ / QA))
    tap = np.clip((th - TH_UP) / 20.0, 0.0, 1.0) * np.clip((TH_LO - th) / 20.0, 0.0, 1.0)
    # the crescent's own thickness here (d_out to the cutting edge + the signed distance past the inner edge: they cross only at the
    # horns), and no thinner than minw on the arms: a smooth max, so the inner edge has no kink where the two meet
    loc = d_out + np.where(ri > 1.0, d_in, -d_in)
    lim = minw * tap
    wide = 0.5 * (lim + loc + np.sqrt((lim - loc) ** 2 + 1.5 ** 2))
    u = np.clip((d_out - 0.5) / np.maximum(wide - 1.0, 0.5), 0.0, 1.0)
    return _tidy((ro <= 1.0) & (d_out <= wide)), u, th


def _split(im, oy):
    """The far half (the rows above the belly's row oy: behind) and the near half (in front) of a drawn crescent."""
    a = np.array(im)
    far, near = a.copy(), a.copy()
    rows = np.arange(a.shape[0]) + 0.5 < oy
    far[~rows] = 0
    near[rows] = 0
    return far, near


def _tidy(m):
    """No single-pixel spurs or notches in the silhouette."""
    for _ in range(2):
        n = (np.roll(m, 1, 0).astype(int) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1))
        m = (m & (n >= 2)) | (~m & (n >= 3))
    return m


def _bands(ins, u, cuts):
    """The colour band of each pixel (0 = the hottest), single-pixel islands in a band given to their neighbours."""
    band = np.full(u.shape, -1)
    for k, c in enumerate(cuts):
        band[ins & (band < 0) & (u < c)] = k
    band[ins & (band < 0)] = len(cuts)
    for _ in range(2):
        for yy, xx in zip(*np.nonzero(ins)):
            nb = [band[y, x] for y, x in ((yy - 1, xx), (yy + 1, xx), (yy, xx - 1), (yy, xx + 1))
                  if 0 <= y < band.shape[0] and 0 <= x < band.shape[1] and band[y, x] >= 0]
            if nb and band[yy, xx] not in nb:
                band[yy, xx] = max(set(nb), key=nb.count)
    return band


def _nubs(m):
    """How many lumps the outline of m has: a run at an extreme of a row (or column) edge shorter than the step next to it (a smooth arc's
    run at its extreme is its longest)."""
    n = 0
    for g in (m, ~m, m.T, ~m.T):
        h, w = g.shape
        for r in range(1, h - 1):
            row = g[r]
            x = 0
            while x < w:
                if not row[x]:
                    x += 1
                    continue
                x1 = x
                while x1 + 1 < w and row[x1 + 1]:
                    x1 += 1
                ln = x1 - x + 1
                for nr, fr in ((r - 1, r + 1), (r + 1, r - 1)):
                    if g[nr, max(0, x - 1):x1 + 2].any() or not g[fr, x:x1 + 1].all():
                        continue
                    e0 = x
                    while e0 - 1 >= 0 and g[fr, e0 - 1]:
                        e0 -= 1
                    e1 = x1
                    while e1 + 1 < w and g[fr, e1 + 1]:
                        e1 += 1
                    step = [d for d, edge in ((x - e0, e0 == 0), (e1 - x1, e1 == w - 1)) if not edge]  # a side open to the border is no step
                    if step and min(x - e0, e1 - x1) > 0 and max(step) > ln:
                        n += 1
                x = x1 + 1
    return n


def _clean(scale, w, h, ox, oy, cuts, belly=True, keep=None, minw=0.0):
    """_shape and _bands at the sub-pixel offset (eighths, within half a pixel; then the scale within 2 %, if lumps are left) with the
    fewest lumps in the outline (they count double) and the bands; keep(ins, u, th) -> mask cuts it (the trace drawn so far)."""
    best = None
    for k in (1.0, 0.99, 1.01, 0.98, 1.02):
        if best is not None and best[0] == 0:
            break
        for sy in np.arange(-0.5, 0.5, 0.125):
            for sx in np.arange(-0.5, 0.5, 0.125):
                ins, u, th = _shape(scale * k, w, h, ox, oy, belly, (sx, sy), minw)
                if keep is not None:
                    ins = _tidy(ins & keep(ins, u, th))
                band = _bands(ins, u, cuts)
                score = 2 * _nubs(ins) + sum(_nubs(ins & (band <= j)) for j in range(len(cuts)))
                if best is None or score < best[0]:
                    best = (score, ins, band, th)
    return best[1], best[2], best[3], best[0]


def heat_to(img, heat, cuts=(0.72, 0.5, 0.32, 0.17), shift=0, lo=1, over=True):
    """Quantises a heat map onto the fire ramp (white-hot over 0.72 ... deep red), `shift` steps cooler; over=False keeps pixels already set."""
    for y, x in zip(*np.nonzero(heat > 0.0)):
        if not over and img[y, x, 3] > 0:
            continue
        v = heat[y, x]
        c = 6 if v > cuts[0] else 5 if v > cuts[1] else 4 if v > cuts[2] else 3 if v > cuts[3] else 2
        put(img, x, y, RAMP[max(lo, min(6, c + shift))])


def tongue(heat, base, ang, length, w0, frame, ph, bend=0.0, value=1.0, sway=2.0):
    """A tongue of fire from `base` along `ang` (deg, -90 = up) that bends towards up by `bend` along its length: wide at the root,
    narrowing to a wavering tip. Returns the tip."""
    H, W = heat.shape
    a0 = math.radians(ang)
    turn = (math.radians(-90.0) - a0 + math.pi) % (2 * math.pi) - math.pi
    n = max(2, int(length * 2))
    pos = np.array(base, float)
    tip = pos.copy()
    for i in range(n + 1):
        u = i / n
        a = a0 + turn * bend * u ** 1.2
        d = np.array([math.cos(a), math.sin(a)])
        nr = np.array([-d[1], d[0]])
        sw = sway * u ** 1.4 * math.sin(ph + frame * 1.15 + u * 3.2) * max(0.5, length / 22.0)
        hw = w0 * (1.0 - u) ** 0.75 * (1.0 + 0.18 * math.sin(frame * 2.3 + i * 0.45 + ph))
        c = pos + nr * sw
        tip = c
        if hw >= 0.35:
            for s in np.arange(-hw, hw + 0.01, 0.5):
                p = c + nr * s
                x, y = int(p[0]), int(p[1])
                if 0 <= x < W and 0 <= y < H:
                    heat[y, x] = max(heat[y, x], value * (1.0 - u) ** 0.8 * (1.0 - 0.55 * abs(s) / hw))
        pos = pos + d * (length / n)
    return tip


def blobs(heat, tip, frame, ph, n=2, value=0.3):
    """Bits of a tongue's tip that tear off and keep rising."""
    H, W = heat.shape
    for j in range(n):
        r = (frame * 2.6 + j * 4.5 + ph * 2.0) % 10.0
        bx = tip[0] + (j - 0.5) * 1.4 + 1.2 * math.sin(ph + frame)
        by = tip[1] - 1.5 - r
        if r < 8.5:
            for dx, dy in ((0, 0), (1, 0), (0, -1)) if j == 0 else ((0, 0),):
                xx, yy = int(bx + dx), int(by + dy)
                if 0 <= xx < W and 0 <= yy < H:
                    heat[yy, xx] = max(heat[yy, xx], value - 0.015 * r)


def poly_fill(img, pts, col):
    """A small filled polygon (art px), hard edged."""
    from PIL import ImageDraw
    m = Image.new("L", (img.shape[1], img.shape[0]), 0)
    ImageDraw.Draw(m).polygon([(float(x), float(y)) for x, y in pts], fill=255)
    a = np.asarray(m) > 0
    img[a] = (*col, 255)
    return a


def arc_pts(cx, cy, r, a0, a1, step=0.5):
    """Points along a circle (deg, a0 -> a1 either way), about `step` art px apart."""
    n = max(2, int(abs(math.radians(a1 - a0)) * r / step))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), k / n)
            for k in range(n + 1)]


# ---------------------------------------------------------------- the gather: he bows his head and the power comes up round his feet
GW_, GH_ = 92, 80
GX, GY = 46, 76                  # pivot: the stones under him
GT = [(-3.0, 3.0, 14.0, 0.0), (5.0, 2.6, 12.0, 1.7), (-11.0, 2.8, 20.0, 3.1), (12.0, 2.6, 17.0, 4.4), (-18.0, 2.4, 13.0, 5.6),
      (1.0, 2.0, 9.0, 2.4), (-6.5, 2.2, 16.0, 0.9), (18.5, 2.2, 11.0, 3.8), (-24.0, 1.8, 8.0, 1.2), (8.5, 2.0, 15.0, 2.9)]
NG = 21                           # gather frames (66 ms: 0.10 -> 1.49 s), then the flare when the head comes up
_GR = np.random.default_rng(5)
STONES = [(float(_GR.uniform(-30, 30)), float(_GR.uniform(7, 24)), int(_GR.integers(2, 12)), float(_GR.uniform(0, 6.3)), int(_GR.integers(0, 3)))
          for _ in range(14)]   # x, how high it floats, the frame it lifts, phase, look


def gather(frame):
    im = canvas(GW_, GH_)
    heat = np.zeros((GH_, GW_))
    flare = frame - NG                                  # >= 0: the head has come up
    g = min(1.0, 0.15 + 0.85 * (frame / (NG - 1)) ** 0.8) if flare < 0 else [1.7, 1.45, 0.9, 0.5, 0.22, 0.0][flare]
    for ox, w0, h0, ph in GT:
        h = h0 * g * (0.8 + 0.2 * math.sin(frame * 1.7 + ph * 2.0))
        if h < 1.2:
            continue
        tip = tongue(heat, (GX + ox + 0.5, GY - 1), -90.0 + 5.0 * math.sin(ph + frame * 0.3), h, w0 * min(1.0, 0.6 + 0.4 * g), frame, ph,
                     value=0.66 if flare < 0 else 0.85, sway=1.4)
        if g > 0.55:
            blobs(heat, tip, frame, ph, n=1, value=0.24)
    heat_to(im, heat, cuts=(0.66, 0.48, 0.3, 0.16), shift=-1 if flare < 0 else 0)   # dark fire while he gathers; hot at the flare
    if im[..., 3].any():
        rim(im, RAMP[0])
    if g > 0.05:
        for x in range(GX - 26, GX + 27):                  # the stones under him smoulder
            e = 1.0 - abs(x - GX) / 27.0
            if e * g > 0.12:
                put(im, x, GY, RAMP[3 if e * g > 0.55 else 2])
                put(im, x, GY + 1, RAMP[1])
    for i, (sx, hi, k0, ph, look) in enumerate(STONES):   # stones lift off the floor and hang there, trembling; the flare throws them off
        if frame < k0:
            continue
        if flare < 0:
            u = min(1.0, (frame - k0) / 9.0)
            x = GX + sx + 0.6 * math.sin(ph + frame * 2.1)
            y = GY - 1 - hi * (1.0 - (1.0 - u) ** 2) + 0.7 * math.sin(ph * 3.0 + frame * 1.3)
        else:
            t = flare + 1.0
            x = GX + sx * (1.0 + 0.25 * t)
            y = GY - 1 - hi - 3.0 * t + 1.6 * t * t
            if y > GY - 1:
                continue
        col = STEEL[2] if look == 0 else (128, 100, 92) if look == 1 else (96, 84, 86)
        put(im, x, y, col)
        if look != 2:
            put(im, x + 1, y, STEEL[1] if look == 0 else (60, 44, 44))
            if look == 0:
                put(im, x, y - 1, STEEL[3])
    r = np.random.default_rng(13)
    for i in range(10):                                   # embers rising through it
        born = float(r.uniform(0, NG + 3))
        t = frame - born
        life = float(r.uniform(6, 10))
        if t < 0 or t > life:
            continue
        x = GX + float(r.uniform(-24, 24)) + 1.5 * math.sin(i + t * 0.6)
        y = GY - 4 - float(r.uniform(1.6, 2.6)) * t
        put(im, x, y, RAMP[5] if t < life * 0.4 else RAMP[4] if t < life * 0.75 else RAMP[3])
    return im


GATHER_MS = tuple([66] * NG + [33, 33, 40, 50, 60, 60])


# ---------------------------------------------------------------- the koiguchi glint: small, on the 2/10 of steel at the mouth
LW = 21


def glint(frame):
    im = canvas(LW, LW)
    c = LW // 2
    arms = [(2, 1), (6, 3), (9, 5), (5, 3), (2, 1)][frame]
    hot = [RAMP[6], RAMP[6], RAMP[6], RAMP[5], RAMP[4]][frame]
    for d in range(-arms[0], arms[0] + 1):
        u = abs(d) / max(1, arms[0])
        put(im, c + d, c, hot if u < 0.4 else RAMP[5] if u < 0.75 else RAMP[3])
    for d in range(-arms[1], arms[1] + 1):
        u = abs(d) / max(1, arms[1])
        put(im, c, c + d, hot if u < 0.4 else RAMP[5] if u < 0.75 else RAMP[3])
    return im


GLINT_MS = (30, 35, 45, 40, 35)


# ---------------------------------------------------------------- the draw: the flat crescent traced by the point, hanging in the air
DW_, DH_ = 45, 21
DCX, DCY = 17, 11                 # pivot: T (the cutting edge's centre)
TH_AT = [-52.0, 45.0, 180.0]                                     # how far round the point has gone (the clip at 1.833 1.867 1.90)
THICK = [1.01, 1.01, 1.01]                                       # how far in from the cutting edge it is drawn
TRACE_CUTS = (0.3, 0.5, 0.72)
DSPLIT = DCY + edge(0.0, ST)[1]                                  # the belly's row: above it the far half (behind him)


def draw(frame):
    """f0: the point has come out of the mouth and gone forward along the far arm; f1: round the belly; f2: the whole flat crescent to
    the near horn (the crescent's own shape at the trace's scale: it swells out of this). Nothing is left of it after."""
    im = canvas(DW_, DH_)
    keep = lambda ins, u, th: (th <= TH_AT[frame]) & (u <= THICK[frame])
    ins, band, th, _ = _clean(ST, DW_, DH_, DCX, DCY, TRACE_CUTS, belly=False, keep=keep, minw=MINW[0])
    for yy, xx in zip(*np.nonzero(ins)):
        c = 6 - band[yy, xx]
        if frame == 1 and th[yy, xx] < TH_UP + 0.5 * (TH_AT[1] - TH_UP):
            c -= 1                                               # the older part of it already a little cooler
        put(im, xx, yy, RAMP[c])
    if frame >= 1:
        rim(im, RAMP[0])
    return im


DRAW_MS = (33, 33, 34)
# round 8 (the owner): only the whole trace shows, from 1.90 (the swing reaches the front, its belly on the point) to the launch at 1.933
# (its layers' t 1.90, 33 ms): the sheets hold just that frame
DRAW_SHOWN = ((2, 33),)


# ---------------------------------------------------------------- the crescent: huge, flat, its belly leading
QW_, QH_ = 101, 41
QCX, QCY = 97, 14                 # pivot: its belly (the far half is the rows above it)
QI_CUTS = (0.2, 0.38, 0.56, 0.78)
QI_SHIM = (0.08, 0.04, 0.0, 0.05, -0.02, 0.04, 0.0, 0.03)        # the bands breathe a little in flight (each frame's cuts moved together)


def crescent(frame):
    im = canvas(QW_, QH_)
    cuts = tuple(c + QI_SHIM[frame] * (1.0 if k < 2 else 0.5) for k, c in enumerate(QI_CUTS))
    ins, band, th, _ = _clean(QSCALE[frame], QW_, QH_, QCX, QCY, cuts, minw=MINW[1] if frame >= 2 else MINW[0])
    for yy, xx in zip(*np.nonzero(ins)):
        put(im, xx, yy, RAMP[6 - band[yy, xx]])
    rim(im, RAMP[0])                                             # a hard dark silhouette all round
    return im


QI_MS = (33, 33, 33, 33, 34, 40, 50, 60)


# ---------------------------------------------------------------- the slash on the enemy: the cut burns across it along the crescent's curve
SX0, SX1 = -34.0, 42.0           # the part of the curve that crosses the enemy (art px along it, from P)
LW_, LH_ = 92, 50
LX, LY = 40, 31                   # pivot: P


def _cut_pts(step=0.5, x0=SX0, x1=SX1):
    """Points along the cut through P: the circle of RC round P + CC (the crescent's curve there), with the normal towards its centre (up)
    and u 0 .. 1 along."""
    out = []
    n = max(2, int((x1 - x0) / step))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        h = math.sqrt(RC * RC - x * x)
        y = RC - h                                        # how far the curve has risen above the belly
        px_, py_ = rot(x, -y)
        nx, ny = rot(-x / RC, -h / RC)
        out.append((LX + px_, LY + py_, k / n, (nx, ny)))
    return out


def slash(frame):
    """f0: a white-hot line; f1-f2: fire bursts out of it both ways (up and down, bending up); f3-f6: it settles and cools."""
    im = canvas(LW_, LH_)
    heat = np.zeros((LH_, LW_))
    g = [1.0, 1.0, 0.85, 0.65, 0.45, 0.28, 0.14][frame]
    pts = _cut_pts(0.4)
    for k, (x, y, u, n) in enumerate(pts):
        end = min(u, 1.0 - u)
        w = 1 if end < 0.06 or frame >= 4 else 2
        c = [6, 6, 5, 5, 4, 3, 2][frame] if end > 0.04 else max(2, [6, 6, 5, 5, 4, 3, 2][frame] - 2)
        for s in range(w):
            put(im, x + n[0] * s, y + n[1] * s, RAMP[c])
        if frame <= 1:
            put(im, x - n[0], y - n[1], RAMP[4]); put(im, x + n[0] * w, y + n[1] * w, RAMP[4])
    if 1 <= frame <= 5:
        rr = np.random.default_rng(29)
        for k in range(0, len(pts), 8):
            x, y, u, n = pts[k]
            up = math.degrees(math.atan2(n[1], n[0]))
            for side in (1.0, -1.0):
                if rr.uniform() < 0.3:
                    continue
                ang = up if side > 0 else up + 180.0
                ln = float(rr.uniform(3.0, 9.0)) * g * (1.0 - 1.4 * abs(u - 0.5) ** 2) * (1.0 if side > 0 else 0.7)
                tip = tongue(heat, (x + 0.5, y + 0.5), ang + float(rr.uniform(-25, 25)), ln, 1.5, frame, k * 0.3, bend=0.55, value=0.85,
                             sway=1.0)
                if frame >= 2 and side > 0:
                    blobs(heat, tip, frame, k * 0.3, n=1, value=0.24)
        heat_to(im, heat, shift=0 if frame < 3 else -1, over=False)
    return im


SLASH_MS = (40, 45, 50, 55, 60, 70, 80)


# ---------------------------------------------------------------- it stands: the scar stays on the curve, burning, cooling
def scar(frame):
    im = canvas(LW_, LH_)
    heat = np.zeros((LH_, LW_))
    g = [1.0, 0.95, 0.88, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.22, 0.14, 0.07][frame]
    c = 5 if g > 0.85 else 4 if g > 0.62 else 3 if g > 0.36 else 2 if g > 0.15 else 1
    pts = _cut_pts(0.4, SX0 + 5, SX1 - 4)
    for k, (x, y, u, n) in enumerate(pts):
        end = min(u, 1.0 - u)
        put(im, x, y, RAMP[c if end > 0.08 else max(1, c - 2)])
        if end > 0.2 and g > 0.3:
            put(im, x + n[0], y + n[1], RAMP[max(1, c - 1)])
        if k % 17 == 5 and g > 0.25 and end > 0.12:
            tip = tongue(heat, (x + 0.5, y), -90.0 + 25.0 * math.sin(k), (3.0 + 4.0 * math.sin(k * 1.3) ** 2) * g, 1.2, frame, k * 0.5,
                         bend=0.5, value=0.75, sway=0.8)
            blobs(heat, tip, frame, k * 0.5, n=1, value=0.2)
    heat_to(im, heat, shift=0 if g > 0.6 else -1, over=False)
    return im


SCAR_MS = (70, 70, 70, 70, 70, 80, 80, 80, 90, 90, 100, 110)


# ---------------------------------------------------------------- shards and hot streaks thrown off the enemy, on along the flight
SW_, SH_ = 190, 80
SX, SY = 95, 46                  # pivot: P
SFLOOR = SY + 28                 # the floor is 28 art px under P


def shards(frame):
    im = canvas(SW_, SH_)
    r = np.random.default_rng(23)
    t = frame + 0.6
    for i in range(18):
        right = i % 4 != 0
        sgn = 1.0 if right else -1.0
        x0 = SX + sgn * float(r.uniform(1, 4)) + float(r.uniform(-20, 30))
        y0 = SY + float(r.uniform(-8, 6)) + (x0 - SX) * _s / _c
        vx, vy = sgn * float(r.uniform(4.0, 9.5)), float(r.uniform(-4.0, 0.5))
        x, y = x0 + vx * t, y0 + vy * t + 0.55 * t * t
        if y > SFLOOR:
            y = SFLOOR
        size = float(r.uniform(1.6, 3.4)) * (1.0 - 0.06 * frame)
        rot_ = float(r.uniform(0, 6.28)) + frame * float(r.uniform(-0.9, 0.9))
        pts = [(x + size * math.cos(rot_ + a) * f, y + size * math.sin(rot_ + a) * f) for a, f in ((0, 1.6), (2.2, 0.8), (3.6, 1.0))]
        if size < 0.9:
            continue
        poly_fill(im, pts, OBSID[1] if i % 2 else OBSID[0])
        put(im, pts[0][0], pts[0][1], RAMP[4] if frame < 4 else OBSID[2])
    for i in range(16):
        if frame > 4:
            break
        x0 = SX + float(r.uniform(-30, 40))
        y0 = SY + float(r.uniform(-12, 8)) + (x0 - SX) * _s / _c
        sp = float(r.uniform(7.0, 13.0))
        x = x0 + 2 + sp * t
        y = y0 + sp * t * _s / _c
        ln = int(3 + sp * 0.4)
        for k in range(ln):
            put(im, x - k, y - k * _s / _c, RAMP[min(6, 6 - k // 2 - frame // 2 + 1)] if k < ln - 1 else RAMP[3])
    return im


SHARD_MS = (40, 40, 45, 45, 50, 50, 55, 60, 65)


# ---------------------------------------------------------------- a kill: ash and embers lift off where the burn front is, both sides of the curve
FRONT = 3.4                      # art px a frame the burn front moves out from the cut (ExecutionAsh, about the same speed)


def ash(frame):
    im = canvas(LW_ + 40, LH_ + 40)
    ox, oy = 20, 34
    r = np.random.default_rng(41)
    pts = _cut_pts(1.0)
    for i in range(120):
        x0, y0, u, n = pts[int(r.integers(0, len(pts)))]
        side = -1.0 if i % 2 else 1.0
        born = float(r.uniform(0.0, 8.0))
        reach = born * FRONT + float(r.uniform(-1.0, 2.0))
        x0 += ox + side * n[0] * reach
        y0 += oy + side * n[1] * reach
        t = frame - born
        life = float(r.uniform(7.0, 13.0))
        if t < 0 or t > life:
            continue
        uu = t / life
        vy = -float(r.uniform(0.8, 1.9)) * (1.0 + 0.6 * uu)
        x = x0 + float(r.uniform(-0.3, 0.6)) * t + 2.2 * math.sin(i * 1.7 + t * 0.5) * uu
        y = y0 + vy * t
        ember = i % 4 == 0
        if ember:
            col = RAMP[5] if uu < 0.2 else RAMP[4] if uu < 0.45 else RAMP[3] if uu < 0.7 else RAMP[2]
        else:
            col = RAMP[3] if uu < 0.1 else ASH[3] if uu < 0.35 else ASH[2] if uu < 0.65 else ASH[1]
        put(im, x, y, col)
        if not ember and i % 3 != 2:
            dx, dy = ((1, 0), (0, 1), (1, 1))[(i + int(t)) % 3]
            put(im, x + dx, y + dy, ASH[0] if col in ASH else RAMP[2])
    return im


ASH_MS = tuple([55] * 6 + [65] * 6 + [75] * 8)


def main():
    built = {}
    built["execute64_gather"] = sheet(GAME, "execute64_gather", [(gather(f), ms) for f, ms in enumerate(GATHER_MS)], (GX, GY))
    built["execute64_glint"] = sheet(GAME, "execute64_glint", [(glint(f), ms) for f, ms in enumerate(GLINT_MS)], (LW // 2, LW // 2))
    dr = [(_split(draw(f), DSPLIT), ms) for f, ms in DRAW_SHOWN]
    built["execute64_draw_far"] = sheet(GAME, "execute64_draw_far", [(d[0], ms) for d, ms in dr], (DCX, DCY))
    built["execute64_draw"] = sheet(GAME, "execute64_draw", [(d[1], ms) for d, ms in dr], (DCX, DCY))
    qs = [_split(crescent(f), QCY) for f in range(len(QI_MS))]
    built["execute64_qi_far"] = sheet(GAME, "execute64_qi_far", [(q_[0], ms) for q_, ms in zip(qs, QI_MS)], (QCX, QCY))
    built["execute64_qi"] = sheet(GAME, "execute64_qi", [(q_[1], ms) for q_, ms in zip(qs, QI_MS)], (QCX, QCY))
    built["execute64_slash"] = sheet(GAME, "execute64_slash", [(slash(f), ms) for f, ms in enumerate(SLASH_MS)], (LX, LY))
    built["execute64_scar"] = sheet(GAME, "execute64_scar", [(scar(f), ms) for f, ms in enumerate(SCAR_MS)], (LX, LY))
    built["execute64_shards"] = sheet(GAME, "execute64_shards", [(shards(f), ms) for f, ms in enumerate(SHARD_MS)], (SX, SY))
    built["execute64_ash"] = sheet(GAME, "execute64_ash", [(ash(f), ms) for f, ms in enumerate(ASH_MS)], (LX + 20, LY + 34))
    px = round(PX, 3)
    layers = [
        {"fx": "execute64_gather", "anchor": "hero_ground", "dx": 0, "dy": 2, "t": 0.10, "px": px, "z": 0, "behind": "hero"},
        {"fx": "execute64_draw_far", "anchor": "hero_ground", "dx": round(TRACE_AT[0] * px, 1), "dy": round(TRACE_AT[1] * px, 1), "t": 1.90,
         "px": px, "z": 0, "behind": "hero"},
        {"fx": "execute64_draw", "anchor": "hero_ground", "dx": round(TRACE_AT[0] * px, 1), "dy": round(TRACE_AT[1] * px, 1), "t": 1.90,
         "px": px, "z": 36},
    ]
    print(json.dumps(layers))
    q = lambda v: [round(v[0] * px, 1), round(v[1] * px, 1)]
    print("executeFx: qi from", q(TBELLY), "qi to (from P)", q((QTO, 0.0)), "cut center", q(CC), "radius", round(RC * px, 1),
          "slide", list(SLIDE), "trace belly height", round(TBELLY[1] * px, 1), "crescent", QW_, "x", QH_, "art px canvas")
    print("trace centre", [round(TRACE_AT[0], 2), round(TRACE_AT[1], 2)], "art px from the feet, its belly on the clip's point at 1.90",
          list(TIP_END), "; flat crescent: tilt", TILT, "yaw", YAW, "K", round(K, 4), "horns", round(TH_UP, 1), round(TH_LO, 1))
    if len(sys.argv) > 2:
        rows = []
        for fid, big in built.items():
            n = len(json.loads((Path(GAME) / "assets/sprites/vfx/karma" / fid / "sheet.json").read_text())["frames"])
            w, h = big.width // n, big.height
            cols = min(n, 9)
            grid = Image.new("RGBA", (w * cols, h * ((n + cols - 1) // cols)), (120, 128, 138, 255))
            for i in range(n):
                fr = big.crop((i * w, 0, (i + 1) * w, h))
                grid.alpha_composite(fr, ((i % cols) * w, (i // cols) * h))
            rows.append(grid)
        wmax = max(r.width for r in rows)
        pv = Image.new("RGBA", (wmax, sum(r.height for r in rows) + 10 * len(rows)), (60, 60, 60, 255))
        y = 0
        for r in rows:
            pv.alpha_composite(r, (0, y)); y += r.height + 10
        pv.save(sys.argv[2])
        print("preview", pv.size)


if __name__ == "__main__":
    main()
