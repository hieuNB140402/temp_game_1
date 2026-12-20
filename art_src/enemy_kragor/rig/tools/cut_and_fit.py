"""Cut the named Kragor parts from the parts sheet (by connected component) and fit each onto full.png: scale (one for the sheet), rotation and
translation that minimise the alpha-weighted squared difference of premultiplied RGBA at 1/D resolution (as Malvok's fit_parts.py).
python -I cut_and_fit.py <full.png> <parts.png> <work dir> [only,names]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve

FULL, PARTS, W = sys.argv[1], sys.argv[2], Path(sys.argv[3])
only = sys.argv[4].split(",") if len(sys.argv) > 4 and sys.argv[4] else None
D = 4
# part -> sheet component ids; prior: rough centre in full px, angle range, search radius
PARTS_MAP = {
    "head": ([1], (780, 540), (-40, 40), 200), "jaw": ([12], (740, 690), (-70, 70), 180),
    "torso": ([15], (1020, 780), (-30, 30), 200), "belly": ([19], (1020, 1000), (-30, 30), 180), "pelvis": ([22], (1020, 1140), (-30, 30), 180),
    "loincloth": ([31], (1020, 1340), (-30, 30), 200),
    "arm_l": ([16], (660, 860), (-100, 100), 220), "fore_l": ([18], (440, 1000), (-100, 100), 220), "fist_l": ([21], (380, 1080), (-100, 100), 200),
    "claws_l": ([27, 28, 29], (260, 1280), (-100, 100), 220),
    "arm_r": ([14], (1340, 660), (-70, 70), 220), "fore_r": ([17], (1660, 980), (-70, 70), 220), "strap_r": ([20], (1700, 1050), (-70, 70), 200),
    "fist_r": ([25], (1700, 1180), (-70, 70), 200), "mount_r": ([30], (1730, 1260), (-80, 80), 200), "claws_r": ([35, 36, 37], (1790, 1480), (-70, 70), 220),
    "thigh_l": ([23], (820, 1200), (-100, 100), 220), "thigh_r": ([24], (1260, 1220), (-100, 100), 220),
    "shin_l": ([34], (720, 1480), (-70, 70), 200), "shin_r": ([33], (1380, 1500), (-70, 70), 200),
    "foot_l": ([38], (640, 1760), (-50, 50), 200), "foot_r": ([39], (1540, 1820), (-50, 50), 200),
}
PARTS_MAP["shin_r"] = ([33], (1390, 1530), (-45, 45), 150)
for cid in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11):
    PARTS_MAP[f"spine_{cid}"] = ([cid], (1120, 340), (-120, 120), 340)
for cid in (40, 41, 43):
    PARTS_MAP[f"toe_{cid}"] = ([cid], (660, 1830), (-120, 120), 200)
for cid in (44, 45, 46, 47):
    PARTS_MAP[f"toe_{cid}"] = ([cid], (1560, 1880), (-120, 120), 200)
lab = np.load(W / "labels.npy")
sheet = np.asarray(Image.open(PARTS).convert("RGBA"))


def cut(name, ids):
    m = np.isin(lab, ids)
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = sheet[y0:y1, x0:x1].copy()
    crop[~m[y0:y1, x0:x1]] = 0
    Image.fromarray(crop).save(W / f"sheet_{name}.png")
    return [int(x0), int(y0)]


def premul(img):
    a = np.asarray(img.convert("RGBA")).astype(np.float32) / 255.0
    a[:, :, :3] *= a[:, :, 3:4]
    return a


full_img = Image.open(FULL).convert("RGBA")
F = premul(full_img.resize((full_img.width // D, full_img.height // D), Image.BOX))


def score(part, s, ang, prior):
    w, h = max(1, round(part.width * s / D)), max(1, round(part.height * s / D))
    P = premul(part.resize((w, h), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True))
    wt = P[:, :, 3]
    (cx, cy), r = prior[0], prior[2] // D
    ph, pw = wt.shape
    x0, y0 = int(cx / D - pw / 2 - r), int(cy / D - ph / 2 - r)
    win = np.zeros((ph + 2 * r, pw + 2 * r, 4), np.float32)
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(F.shape[1], x0 + win.shape[1]), min(F.shape[0], y0 + win.shape[0])
    win[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = F[sy0:sy1, sx0:sx1]
    k = wt[::-1, ::-1]
    e = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
    for c in range(4):
        fc, pc = win[:, :, c], P[:, :, c]
        e += fftconvolve(fc * fc, k, mode="valid") - 2 * fftconvolve(fc, (wt * pc)[::-1, ::-1], mode="valid") + (wt * pc * pc).sum()
    e /= wt.sum()
    iy, ix = np.unravel_index(np.argmin(e), e.shape)
    return float(e[iy, ix]), (x0 + ix + pw / 2) * D, (y0 + iy + ph / 2) * D


def fit(name, scales, step=4):
    part = Image.open(W / f"sheet_{name}.png")
    _, c, (a0, a1), rad = PARTS_MAP[name]
    prior = (c, None, rad)
    best = None
    for s in scales:
        for ang in range(a0, a1 + 1, step):
            r = score(part, s, ang, prior)
            if best is None or r[0] < best[0]:
                best = (r[0], r[1], r[2], ang, s)
    e, cx, cy, ang, s = best
    for da in (-3, -2, -1, 1, 2, 3):
        r = score(part, s, ang + da, prior)
        if r[0] < e:
            e, cx, cy = r; best = (e, cx, cy, ang + da, s)
    return best


if __name__ == "__main__":
    origins = {n: cut(n, v[0]) for n, v in PARTS_MAP.items()}
    (W / "sheet_parts.json").write_text(json.dumps(origins))
    out = W / "fit.json"
    res = json.loads(out.read_text()) if out.exists() else {}
    scale = float(res.get("_scale", 0))
    if not scale:
        tot = {}
        for s in np.arange(1.20, 1.91, 0.05):
            tot[round(float(s), 2)] = sum(fit(n, [s], 6)[0] for n in ("head", "torso", "pelvis", "loincloth"))
        scale = min(tot, key=tot.get)
        fine = {}
        for s in np.arange(scale - 0.04, scale + 0.041, 0.01):
            fine[round(float(s), 3)] = sum(fit(n, [s], 6)[0] for n in ("head", "torso", "pelvis", "loincloth"))
        scale = min(fine, key=fine.get)
        print("scale", {k: round(v, 4) for k, v in tot.items()}, "->", scale)
        res["_scale"] = scale
    for name in (only or PARTS_MAP):
        e, cx, cy, ang, s = fit(name, [scale])
        res[name] = {"cx": round(cx, 1), "cy": round(cy, 1), "angle": ang, "scale": s, "err": round(e, 4)}
        print(name, res[name])
    out.write_text(json.dumps(res, indent=1))
