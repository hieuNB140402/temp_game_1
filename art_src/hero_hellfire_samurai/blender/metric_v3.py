"""How close the v3 renders (v3_review.py) are to the turnaround sheet, per view and at several sizes.

    blender -b -P metric_v3.py -- <mask dir> <render dir> [out .json]

For each view: the silhouette overlap (IoU, sword excluded: the sheet's own sword is a flame painting), and inside
the pixels both cover, the colour difference (CIE76 delta E in Lab) and the structural similarity (SSIM, luminance).
Sizes: the sheet's half size (the renders' own scale), a quarter of that (~145 px tall) and the game's 85 px.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ref_lib  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
MD, RD = argv[0], argv[1]
OUTJ = argv[2] if len(argv) > 2 else None
G, TOP = 684.5, 105.0
K = (G - TOP) / 1.80
ZC = 0.95
SIZE = 640
CX = {"front": 219.5, "back": 1125.5, "side": 812.5, "q34": 549.0}   # half-size column of the model's axis
CY = G - ZC * K


def load(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1]


def lab(rgb):
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def box(a, f):
    h, w = a.shape[:2]
    h2, w2 = h // f, w // f
    return a[:h2 * f, :w2 * f].reshape(h2, f, w2, f, *a.shape[2:]).mean((1, 3))


def gauss(a, s=1.5):
    r = int(3 * s)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k /= k.sum()
    p = np.pad(a, r, mode="edge")
    p = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, p)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, p)


def ssim(x, y, m):
    c1, c2 = 0.01 ** 2, 0.03 ** 2
    mx, my = gauss(x), gauss(y)
    sxx, syy, sxy = gauss(x * x) - mx * mx, gauss(y * y) - my * my, gauss(x * y) - mx * my
    s = ((2 * mx * my + c1) * (2 * sxy + c2)) / ((mx * mx + my * my + c1) * (sxx + syy + c2))
    return float(s[m].mean())


full = ref_lib.load_rgb()
res = {}
for view, cxh in CX.items():
    r0, c0 = int(round(CY - SIZE / 2)), int(round(cxh - SIZE / 2))
    mask = np.load(os.path.join(MD, view + "_mask.npy"))
    care = np.load(os.path.join(MD, view + "_care.npy"))
    H2, W2 = mask.shape

    def crop_h(a, fill):
        out = np.full((SIZE, SIZE) + a.shape[2:], fill, a.dtype)
        rs, cs = max(0, r0), max(0, c0)
        re, ce = min(H2, r0 + SIZE), min(W2, c0 + SIZE)
        out[rs - r0:re - r0, cs - c0:ce - c0] = a[rs:re, cs:ce]
        return out

    ref_rgb = crop_h(box(full, 2), 0.0)
    lum_ = ref_rgb @ np.array([0.299, 0.587, 0.114])
    paper = (lum_ > 0.78) & (ref_rgb.max(-1) - ref_rgb.min(-1) < 0.16)   # holes in the outline (between arm and body)
    ref_m = crop_h(mask, False) & ~paper
    ref_c = crop_h(care, True)
    rnd = load(os.path.join(RD, "v_%s.png" % view))
    rnd_a = rnd[..., 3]
    rnd_rgb = rnd[..., :3] / np.maximum(rnd_a[..., None], 1e-4) if False else rnd[..., :3]
    rnd_m = rnd_a > 0.5
    out = {}
    care_m = ref_c
    inter, union = (ref_m & rnd_m & care_m).sum(), ((ref_m | rnd_m) & care_m).sum()
    out["iou"] = round(float(inter / union), 4)
    PAPER = np.array([0.953, 0.933, 0.886])
    for tag, f in (("half", 1), ("quarter", 4), ("game85", 7)):
        rm = box(ref_m.astype(np.float32), f)
        mm = box(rnd_m.astype(np.float32), f)
        cm = box(care_m.astype(np.float32), f)
        ra = box(ref_rgb * ref_m[..., None], f) / np.maximum(rm[..., None], 1e-4)
        ma = box(rnd_rgb * rnd_m[..., None], f) / np.maximum(mm[..., None], 1e-4)
        both = (rm > 0.99) & (mm > 0.99) & (cm > 0.99)
        de = np.linalg.norm(lab(ra) - lab(ma), axis=-1)[both]
        # SSIM on luminance over the whole frame, paper behind both, scored where either one has the character
        lum = lambda c: c @ np.array([0.299, 0.587, 0.114])  # noqa: E731
        rx = lum(ra * rm[..., None] + PAPER * (1 - rm[..., None]))
        my = lum(ma * mm[..., None] + PAPER * (1 - mm[..., None]))
        anyc = ((rm > 0.5) | (mm > 0.5)) & (cm > 0.99)
        if os.environ.get("V3_DEMAP") and tag == "quarter":   # where the colours differ (red = far, green = close)
            dm = np.zeros(both.shape + (3,), np.float32)
            dfull = np.linalg.norm(lab(ra) - lab(ma), axis=-1)
            dm[both] = np.stack([np.clip(dfull / 30, 0, 1), np.clip(1 - dfull / 30, 0, 1), np.zeros_like(dfull)], -1)[both]
            dm[~both & (rm > 0.5)] = (0.2, 0.2, 0.6)
            ref_lib.save_png(np.concatenate([ra * (rm[..., None] > 0.5), ma * (mm[..., None] > 0.5), dm], 1),
                             os.path.join(RD, "demap_%s.png" % view))
        out[tag] = {"px": int(both.sum()), "dE_mean": round(float(de.mean()), 2), "dE_median": round(float(np.median(de)), 2),
                    "within10": round(float((de < 10).mean()), 3), "within20": round(float((de < 20).mean()), 3),
                    "ssim": round(ssim(rx, my, anyc), 3)}
    res[view] = out
    print("METRIC", view, json.dumps(out))
if OUTJ:
    json.dump(res, open(OUTJ, "w"), indent=1)
