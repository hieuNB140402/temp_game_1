"""Find where each sheet part sits in full.png (Malvok's standing pose): for each part search scale (optional), rotation and translation that minimise
the alpha-weighted squared difference (premultiplied RGB + alpha) at 1/4 resolution. Writes work/fit.json {name: {cx, cy, angle, scale, err}} in
full.png px (cx, cy = where the centre of the sheet crop lands)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.signal import fftconvolve

W = Path(sys.argv[1])
FULL = sys.argv[2]
only = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else None
D = 4   # work at 1/D resolution

# rough centre in full px, angle range (deg, CCW positive as PIL rotates), search radius (full px)
PRIOR = {
    "head": ((800, 580), (-40, 30), 140), "jaw": ((730, 800), (-90, 90), 120), "torso": ((1130, 920), (-35, 35), 140),
    "cape": ((1440, 820), (-90, 60), 200), "pauldron_r": ((1280, 600), (-45, 45), 140), "fore_r": ((1460, 960), (-80, 80), 140),
    "claw_r": ((1310, 1260), (-80, 80), 140), "arm_l": ((840, 1000), (-90, 60), 160), "fore_l": ((740, 1120), (-100, 100), 160),
    "claw_l": ((720, 1240), (-100, 100), 140), "pelvis": ((1130, 1140), (-35, 35), 120), "loincloth": ((1120, 1380), (-30, 30), 120),
    "thigh_l": ((880, 1360), (-90, 90), 160), "shin_l": ((840, 1600), (-90, 90), 160), "foot_l": ((820, 1780), (-60, 60), 140),
    "thigh_r": ((1380, 1380), (-90, 90), 160), "shin_r": ((1480, 1640), (-90, 90), 160), "foot_r": ((1520, 1820), (-60, 60), 140),
    "tail_base": ((1580, 1440), (-90, 90), 180), "tail_mid": ((1780, 1540), (-120, 120), 160), "tail_tip": ((1860, 1680), (-120, 120), 180),
}


def load_premul(img: Image.Image) -> np.ndarray:
    a = np.asarray(img.convert("RGBA")).astype(np.float32) / 255.0
    a[:, :, :3] *= a[:, :, 3:4]
    return a


full_img = Image.open(FULL).convert("RGBA")
F = load_premul(full_img.resize((full_img.width // D, full_img.height // D), Image.BOX))


def score_part(part: Image.Image, scale: float, angle: float, prior: tuple):
    w = max(1, round(part.width * scale / D))
    h = max(1, round(part.height * scale / D))
    p = part.resize((w, h), Image.LANCZOS).rotate(angle, resample=Image.BICUBIC, expand=True)
    P = load_premul(p)
    wt = P[:, :, 3]
    if wt.sum() < 4:
        return None
    (cx, cy), _, rad = prior
    r = rad // D
    ph, pw = wt.shape
    x0 = int(cx / D - pw / 2 - r)
    y0 = int(cy / D - ph / 2 - r)
    win = np.zeros((ph + 2 * r, pw + 2 * r, 4), np.float32)
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(F.shape[1], x0 + win.shape[1]), min(F.shape[0], y0 + win.shape[0])
    win[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = F[sy0:sy1, sx0:sx1]
    k = wt[::-1, ::-1]
    e = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
    for c in range(4):
        fc = win[:, :, c]
        pc = P[:, :, c]
        e += fftconvolve(fc * fc, k, mode="valid") - 2 * fftconvolve(fc, (wt * pc)[::-1, ::-1], mode="valid") + (wt * pc * pc).sum()
    e /= wt.sum()
    iy, ix = np.unravel_index(np.argmin(e), e.shape)
    # centre of the rotated crop in full px (expand=True keeps the crop centre at the image centre)
    ccx = (x0 + ix + pw / 2) * D
    ccy = (y0 + iy + ph / 2) * D
    return float(e[iy, ix]), ccx, ccy


def fit(name: str, scales):
    part = Image.open(W / f"sheet_{name}.png")
    prior = PRIOR[name]
    best = None
    a0, a1 = prior[1]
    for s in scales:
        for ang in range(a0, a1 + 1, 4):
            r = score_part(part, s, ang, prior)
            if r and (best is None or r[0] < best[0]):
                best = (r[0], r[1], r[2], ang, s)
    # refine the angle
    e, cx, cy, ang, s = best
    for da in (-3, -2, -1, 1, 2, 3):
        r = score_part(part, s, ang + da, prior)
        if r and r[0] < e:
            e, cx, cy = r
            best = (e, cx, cy, ang + da, s)
    return best


if __name__ == "__main__":
    out_path = W / "fit.json"
    res = json.loads(out_path.read_text()) if out_path.exists() else {}
    scale = float(res.get("_scale", 0))
    if not scale:
        tot = {}
        for s in np.arange(1.25, 1.75, 0.05):
            tot[round(float(s), 2)] = sum(fit(n, [s])[0] for n in ("head", "torso", "pelvis"))
        scale = min(tot, key=tot.get)
        print("scale errors", {k: round(v, 4) for k, v in tot.items()}, "->", scale)
        res["_scale"] = scale
    for name in (only or PRIOR):
        e, cx, cy, ang, s = fit(name, [scale])
        res[name] = {"cx": round(cx, 1), "cy": round(cy, 1), "angle": ang, "scale": s, "err": round(e, 4)}
        print(name, res[name])
    out_path.write_text(json.dumps(res, indent=1))
