"""Silhouette match of a model against the turnaround sheet: IoU per view on the cared-for pixels (the sword and
the ruler are ignored). Input: an .npz of points (N x 3, metres, the model frame) or the carve .npz.

    blender -b -P fit_check.py -- <mask dir> <model .npz> <out png prefix> [yaw search]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index("--") + 1:]
MD, MODEL, OUTP = argv[0], argv[1], argv[2]
G, TOP = 684.5, 105.0
K = (G - TOP) / 1.80
CXF, CXB, CYS = 219.5, 1125.5, 812.5


def load(n):
    return np.load(os.path.join(MD, n))


def project_points(P, u, v, shape):
    img = np.zeros(shape, bool)
    ui = np.round(u).astype(int)
    vi = np.round(v).astype(int)
    ok = (ui >= 0) & (ui < shape[1]) & (vi >= 0) & (vi < shape[0])
    img[vi[ok], ui[ok]] = True
    return img


def close1(m):
    o = m.copy()
    o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    e = o.copy()
    e[1:] &= o[:-1]; e[:-1] &= o[1:]; e[:, 1:] &= o[:, :-1]; e[:, :-1] &= o[:, 1:]
    return e | m


d = np.load(MODEL)
if "points" in d:
    P = d["points"]
else:
    pts = []
    for part in ("body", "arm_l", "arm_r", "extra"):
        if part not in d:
            continue
        o = d[part]
        zi, xi, yi = np.nonzero(o)
        z = (d["g"] - (zi + d["r0"])) / d["k"]
        pts.append(np.stack([d["xs"][xi], d["ys"][yi], z], 1))
    P = np.concatenate(pts)
x, y, z = P[:, 0], P[:, 1], P[:, 2]
row = G - z * K
res = {}
views = {"front": CXF + x * K, "back": CXB - x * K, "side": CYS - y * K}
for name, col in views.items():
    ref = load(name + "_mask.npy") & load(name + "_care.npy")
    care = load(name + "_care.npy")
    mod = close1(project_points(P, col, row, ref.shape)) & care
    inter = (ref & mod).sum()
    uni = (ref | mod).sum()
    res[name] = inter / uni
    vis = np.zeros(ref.shape + (3,), np.float32)
    vis[..., 0] = ref & ~mod      # red: in the drawing only
    vis[..., 1] = ref & mod       # green: both
    vis[..., 2] = mod & ~ref      # blue: the model only
    ys_, xs_ = np.nonzero(care)
    np.save(OUTP + "_%s.npy" % name, vis[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1])
print("IOU", {k: round(float(v), 4) for k, v in res.items()})
# the 3/4 view: not used to build the model; search the turn and the centre column
ref = load("q34_mask.npy") & load("q34_care.npy")
care = load("q34_care.npy")
best = None
for yaw in range(-50, 51, 2):
    a = np.radians(yaw)
    sx = x * np.cos(a) - y * np.sin(a)
    for cx in np.arange(520, 560, 1.0):
        mod = project_points(P, cx + sx * K, row, ref.shape) & care
        iou = (ref & mod).sum() / (ref | mod).sum()
        if best is None or iou > best[0]:
            best = (iou, yaw, cx)
iou, yaw, cx = best
a = np.radians(yaw)
mod = close1(project_points(P, cx + (x * np.cos(a) - y * np.sin(a)) * K, row, ref.shape)) & care
iou = (ref & mod).sum() / (ref | mod).sum()
print("Q34", round(float(iou), 4), "yaw", yaw, "cx", cx)
if len(argv) > 3:   # how much narrower is the sheet's own 3/4 view? (a horizontal scale, for the report only)
    bs = None
    for sc in np.arange(0.80, 1.01, 0.02):
        for yw in range(yaw - 12, yaw + 13, 2):
            aa = np.radians(yw)
            sx = (x * np.cos(aa) - y * np.sin(aa)) * sc
            for c in np.arange(cx - 12, cx + 13, 1.0):
                mm = project_points(P, c + sx * K, row, ref.shape) & care
                v = (ref & mm).sum() / (ref | mm).sum()
                if bs is None or v > bs[0]:
                    bs = (v, sc, yw, c)
    print("Q34_SCALED", round(float(bs[0]), 4), "scale", round(float(bs[1]), 2), "yaw", bs[2])
vis = np.zeros(ref.shape + (3,), np.float32)
vis[..., 0] = ref & ~mod
vis[..., 1] = ref & mod
vis[..., 2] = mod & ~ref
ys_, xs_ = np.nonzero(care)
np.save(OUTP + "_q34.npy", vis[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1])
