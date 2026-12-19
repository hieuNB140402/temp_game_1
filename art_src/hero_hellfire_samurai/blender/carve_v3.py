"""Hellfire Samurai v3: the body carved from the turnaround sheet (ref/turnaround_v3.png).

    blender -b -P carve_v3.py -- <mask dir from ref_masks.py> <out .npz>

Each half-size sheet row is one 3.1 mm slice of the model. In a slice the front and the mirrored back view give the
x runs, the side view the y runs, and every (x run, y run) cell is filled with a rounded box (a superellipse), so
the carved shape keeps the three silhouettes exactly but has round corners. Parts carved apart so they can move:
the body (torso, helmet, skirt, legs), the two arms with their pauldrons. Horns and the sword are built in
build_v3.py from their measured centre lines.

Frame: metres, Z up, the character faces -Y, its left at +X (as rig.py).
Sheet (half-size px): front col = CXF + x*K, back col = CXB - x*K (mirror), side col = CYS - y*K (facing right),
row = G - z*K.
"""
import os
import sys

import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
MD, OUT = argv[0], argv[1]
NB = float(argv[2]) if len(argv) > 2 else 2.6   # the body's superellipse exponent
Q34 = len(argv) > 3 and argv[3] == "q34"           # also carve with the 3/4 view (turn and column from fit_check)
Q34_YAW, Q34_CX = 32.0, 549.0
Q34_TOL = int(os.environ.get("V3_Q34_TOL", "1"))
F = np.load(os.path.join(MD, "front_carve.npy"))
B = np.load(os.path.join(MD, "back_carve.npy"))
S = np.load(os.path.join(MD, "side_carve.npy")).copy()
SC = np.load(os.path.join(MD, "side_care.npy"))

G, TOP = 684.5, 105.0           # ground row, helmet-top row
K = (G - TOP) / 1.80            # px per metre: feet to helmet top = 1.80 m
CXF, CXB, CYS = 219.5, 1125.5, 812.5
KF = K * 2                      # full-size sheet px per metre (the tables below are full-size)

# the side view's sword hides the front of the thighs (rows 860-1040): the front edge runs straight there
for r in range(430, 521):
    c = np.nonzero(S[r, 700:945])[0]
    if len(c):
        S[r, 700 + c.min():873] = True


def lerp_table(tab, y):
    ys = [a[0] for a in tab]
    return [float(np.interp(y, ys, [a[i] for a in tab])) for i in range(1, len(tab[0]))]


# torso half-width limit T (full px from the centre) and arm inner limit A, per side (+ = his left), by sheet row
TORSO = [(330, 60, 60), (360, 64, 64), (400, 105, 105), (440, 140, 140), (480, 140, 140), (520, 130, 130),
         (560, 115, 115), (580, 112, 112), (600, 112, 112), (620, 104, 108), (640, 104, 108), (660, 114, 112),
         (680, 120, 116), (700, 126, 119), (720, 130, 118), (740, 146, 126), (760, 146, 134), (780, 162, 146),
         (800, 172, 154), (820, 170, 166), (840, 175, 160), (860, 185, 175), (890, 400, 400)]
ARM = [(330, 75, 75), (380, 80, 80), (420, 90, 90), (460, 105, 105), (500, 112, 112), (540, 118, 116),
       (560, 122, 116), (580, 128, 116), (600, 134, 116), (620, 140, 118), (640, 148, 118), (660, 156, 118),
       (680, 166, 119), (700, 178, 121), (720, 186, 131), (740, 196, 143), (760, 202, 157), (780, 208, 171),
       (800, 206, 180), (820, 198, 180), (840, 190, 180), (860, 210, 185), (890, 215, 190)]
# the arm's depth in the side view (full px: back edge, front edge), by sheet row
ARM_SIDE = [(330, 1525, 1675), (360, 1510, 1690), (400, 1490, 1705), (460, 1485, 1705), (520, 1495, 1695),
            (560, 1530, 1675), (600, 1540, 1665), (650, 1530, 1660), (700, 1505, 1655), (760, 1510, 1655),
            (800, 1545, 1650), (840, 1565, 1648), (890, 1580, 1640)]
ARM_ROWS = (330, 890)

VOX = 1.0 / K
XS = np.arange(-0.52, 0.52 + 1e-9, VOX)
YS = np.arange(-0.42, 0.42 + 1e-9, VOX)
R0, R1 = 70, 686
fcol = np.clip(np.round(CXF + XS * K).astype(int), 0, F.shape[1] - 1)
bcol = np.clip(np.round(CXB - XS * K).astype(int), 0, B.shape[1] - 1)
scol = np.clip(np.round(CYS - YS * K).astype(int), 0, S.shape[1] - 1)


def runs(b):
    i = np.nonzero(b)[0]
    if len(i) == 0:
        return []
    br = np.nonzero(np.diff(i) > 1)[0]
    return list(zip(np.r_[i[0], i[br + 1]].tolist(), np.r_[i[br], i[-1]].tolist()))


SPIKE = int(0.035 / VOX)   # a run this narrow, beside a wider one, is a spike or a fin


def fill(sl, xr, yr, n, xs_runs=None, ys_runs=None):
    """A rounded box in the cell xr x yr (voxel index runs, inclusive) of the slice sl[x, y]."""
    x0, x1 = xr
    y0, y1 = yr
    cx, ax = (x0 + x1) / 2, (x1 - x0) / 2 + 0.5
    cy, ay = (y0 + y1) / 2, (y1 - y0) / 2 + 0.5
    if xs_runs and len(xs_runs) > 1 and x1 - x0 < SPIKE and x1 - x0 < max(b - a for a, b in xs_runs):
        ay = min(ay, 1.5 * ax)
    if ys_runs and len(ys_runs) > 1 and y1 - y0 < SPIKE and y1 - y0 < max(b - a for a, b in ys_runs):
        ax = min(ax, 1.5 * ay)
    x0, x1 = int(max(x0, np.floor(cx - ax))), int(min(x1, np.ceil(cx + ax)))
    y0, y1 = int(max(y0, np.floor(cy - ay))), int(min(y1, np.ceil(cy + ay)))
    xx = (np.arange(x0, x1 + 1) - cx) / ax
    yy = (np.arange(y0, y1 + 1) - cy) / ay
    sl[x0:x1 + 1, y0:y1 + 1] |= (np.abs(xx)[:, None] ** n + np.abs(yy)[None, :] ** n) <= 1.0


def yi(full_px):
    """side-view full-size px -> y voxel index"""
    y = -(full_px / 2 - CYS) / K
    return int(np.clip(round((y - YS[0]) / VOX), 0, len(YS) - 1))


body = np.zeros((R1 - R0, len(XS), len(YS)), bool)
arm_l = np.zeros_like(body)
arm_r = np.zeros_like(body)
ix0 = int(round(-XS[0] / VOX))   # the x = 0 index
for r in range(R0, R1):
    yf = 2 * r
    fx = F[r, fcol] & B[r, bcol]
    sy = S[r, scol]
    if not fx.any() or not sy.any():
        continue
    xm = XS * KF   # full px from the centre, per x index
    tl, tr = lerp_table(TORSO, yf) if yf >= TORSO[0][0] else (60, 60)
    body_x = fx & (xm <= tl) & (xm >= -tr)
    if yf < 280:   # the helmet only: the horns are built apart
        rr = [a for a in runs(body_x) if a[0] <= ix0 + 3 and a[1] >= ix0 - 3]
        body_x = np.zeros_like(body_x)
        for a, b in rr:
            body_x[a:b + 1] = True
    xr, yr = runs(body_x), runs(sy)
    sl = body[r - R0]
    if yf >= 1090:
        # below the skirt's side hems: legs, the front tabard, the back tail, the side flap points
        back_runs = [a for a in yr if YS[a[0]] >= 0.14]   # wholly behind the legs
        main = [a for a in yr if YS[a[0]] < 0.14]
        if main:   # a thin run apart from the body down here is the sword's flames in the side drawing, not armour
            widest = max(main, key=lambda a: a[1] - a[0])
            main = [a for a in main if a is widest or (a[1] - a[0]) * VOX >= 0.05]
        lo, hi = yi(1705), yi(1550)
        for a in xr:
            c = (XS[a[0]] + XS[a[1]]) / 2
            if abs(c) < 0.06:   # centre: a thin front tabard and the back tail
                for m in main:
                    fe = m[0]
                    if SC[r, scol[fe]]:   # a drawn front edge: the coat is solid from there back to the shins
                        fill(sl, a, (fe, max(fe + int(0.03 / VOX), min(m[1], lo + 2))), 2.0)
                    else:   # the sheet's sword hides the edge: the tabard lies close over the shins
                        fe = max(fe, lo - int(0.015 / VOX))
                        fill(sl, a, (fe, fe + int(0.04 / VOX)), 2.0)
                for bk in back_runs:
                    fill(sl, a, bk, 2.0)
            else:
                for m in main:
                    m2 = (max(m[0], lo), min(m[1], hi))
                    if m2[1] > m2[0]:
                        fill(sl, a, m2, NB)
    else:
        if len(xr) > 1 and len(yr) > 1:
            yr = [(yr[0][0], yr[-1][1])]
        for a in xr:
            for b in yr:
                fill(sl, a, b, NB, xr, yr)
    # arms
    if ARM_ROWS[0] <= yf <= ARM_ROWS[1]:
        al, ar = lerp_table(ARM, yf)
        sb, sf = lerp_table(ARM_SIDE, yf)
        ay = (yi(sf), yi(sb))
        for side, sel, dst in (("L", fx & (xm >= al), arm_l), ("R", fx & (xm <= -ar), arm_r)):
            rs = runs(sel)
            for a in rs:
                fill(dst[r - R0], a, ay, 2.3, rs, None)

if Q34:
    Qm = np.load(os.path.join(MD, "q34_carve.npy"))
    Qc = np.load(os.path.join(MD, "q34_care.npy"))
    for _ in range(Q34_TOL):   # tolerance: the sheet's views do not agree to the pixel
        q = Qm.copy(); q[1:] |= Qm[:-1]; q[:-1] |= Qm[1:]; q[:, 1:] |= Qm[:, :-1]; q[:, :-1] |= Qm[:, 1:]; Qm = q
    keep2d = Qm | ~Qc
    ang = np.radians(Q34_YAW)
    sx = XS[:, None] * np.cos(ang) - YS[None, :] * np.sin(ang)
    qcol = np.clip(np.round(Q34_CX + sx * K).astype(int), 0, Qm.shape[1] - 1)
    for o in (body, arm_l, arm_r):
        for zi in range(o.shape[0]):
            if o[zi].any():
                o[zi] &= keep2d[R0 + zi][qcol]
np.savez_compressed(OUT, body=body, arm_l=arm_l, arm_r=arm_r, xs=XS, ys=YS, r0=R0, g=G, k=K)
for n, o in (("body", body), ("arm_l", arm_l), ("arm_r", arm_r)):
    print("PART", n, int(o.sum()), "voxels", round(o.sum() * VOX ** 3 * 1000, 1), "litres")
