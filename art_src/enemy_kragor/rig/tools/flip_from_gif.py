"""The owner's reference GIF of an attack -> pixel frames on Kragor's 128 grid and palette (a flipbook shown in place of the rig parts).
Each frame: keyed (white background, or the alpha of clean_gif.py's frames), put by the one transform that lays frame 0 on the approved
picture onto a native grid of 2 x 2 per art pixel, snapped there to the clean pass's palette (palette_clean.json, chroma weighted OKLab as its
k-means), shading crumbs merged, then 2:1 with clean_grid.py's rules: a dark line crossing the cell wins, a thin bright feature (claw
steel, teeth, spike tips) wins, blood keeps its pixel, else the majority; lone tones close to their surroundings melt; drawn in the given
(contrast) palette;
where the picture did not change from frame 0 the approved picture's own pixel stays (no shimmer, no pop when the rig hands over); a pixel
whose source barely moved keeps last frame's colour; 1-2 px specks melt; the new pixels get the 1 px outline.
Where the GIF's blades are lost, they are drawn again from a claws spec (json: frame -> knuckle x and blades base -> tip, GIF px): each
blade 2 px, bone above and dark red below at the base, blood toward the tip, 1 px at the point, like the approved picture's claws.
A spec entry's "side" says where the blades point from the knuckle: "left" (the default, x < knuckle cleared), "right" (x > knuckle) or
"down" (the knuckle is a y: y > knuckle cleared); a steep blade is 2 px across instead of 2 px down.
python -I flip_from_gif.py <gif frames dir (fNN.png)> <approved 128 png> <palette.json> <out dir> [first last] [--claws spec.json]
Writes kNN.png (the canvas: art x -96..147, y -40..139 of the approved 128 picture) and canvas.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

FR, APP, PAL, OUT = Path(sys.argv[1]), sys.argv[2], json.load(open(sys.argv[3])), Path(sys.argv[4])
ARGS = [a for a in sys.argv[5:] if not a.startswith("--") and not a.endswith(".json")]
FIRST, LAST = (int(ARGS[0]), int(ARGS[1])) if len(ARGS) > 1 else (0, 29)
CLAWS = json.load(open(sys.argv[sys.argv.index("--claws") + 1])) if "--claws" in sys.argv else {}
OUT.mkdir(parents=True, exist_ok=True)
X0, Y0, W, H = -96, -40, 244, 180
pal = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in PAL["palette"]], np.float32)
NP = len(pal)
DARK = list(PAL["dark"])
BRIGHT = list(PAL["bright"])
_src_pal = Path(sys.argv[3].replace("_contrast", ""))   # the colours the GIF is matched to: the clean pass's own, before its S curve
mpal = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in json.load(open(_src_pal))["palette"]], np.float32) if _src_pal.exists() else pal
RED = np.array([c[0] > 1.5 * c[1] + 12 for c in mpal.astype(int)])


def oklab(c):
    c = c / 255.0; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = np.cbrt(0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2])
    m = np.cbrt(0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2])
    s = np.cbrt(0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2])
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


PLAB = oklab(pal)
MLAB = oklab(mpal) * np.array([1.0, 2.5, 2.5], np.float32)
LM = oklab(mpal)[:, 0]


def key(a):
    mx, mn = a.max(-1), a.min(-1)
    fg = ~((mn > 196) & (mx - mn < 26))
    fg = ndi.binary_opening(fg, iterations=1)
    lab, n = ndi.label(fg)
    if n:
        size = ndi.sum(fg, lab, range(1, n + 1))
        fg = np.isin(lab, 1 + np.nonzero(size >= 12)[0])
    return ndi.binary_fill_holes(fg)


def snap(a):
    lab = oklab(a)
    return ((lab[..., None, :] - PLAB) ** 2).sum(-1).argmin(-1)


def place(planes, s, ox, oy, n=1):
    """Planes at GIF size -> the canvas at n x n per art pixel (box area). Canvas pixel i covers GIF x from (i / n + X0) / s + ox."""
    gh, gw = planes[0].shape
    s = s * n
    nw, nh = int(round(gw * s)), int(round(gh * s))
    dx, dy = int(round(-ox * s)) - X0 * n, int(round(-oy * s)) - Y0 * n
    w, h = W * n, H * n
    out = []
    for p in planes:
        im = Image.fromarray(p.astype(np.float32), "F").resize((nw, nh), Image.BOX)
        q = np.asarray(im)
        c = np.zeros((h, w), np.float32)
        ys, xs = slice(max(0, dy), min(h, dy + nh)), slice(max(0, dx), min(w, dx + nw))
        c[ys, xs] = q[ys.start - dy:ys.stop - dy, xs.start - dx:xs.stop - dx]
        out.append(c)
    return out


frames = sorted(FR.glob("f[0-9][0-9].png"))
raw = [Image.open(f) for f in frames]   # RGBA frames (clean_gif.py) carry their own mask; plain ones are keyed off white
src = [np.asarray(im.convert("RGB")).astype(np.float32) for im in raw]
masks = [np.asarray(im)[:, :, 3] > 127 if im.mode == "RGBA" else key(a) for im, a in zip(raw, src)]
app = np.asarray(Image.open(APP).convert("RGBA")).astype(np.float32)
app_m = app[:, :, 3] > 0
app_c = np.zeros((H, W), bool); app_c[-Y0:-Y0 + 128, -X0:-X0 + 128] = app_m
ys, xs = np.nonzero(masks[0]); ay, ax = np.nonzero(app_m)
s0 = (ay.max() - ay.min() + 1) / (ys.max() - ys.min() + 1)
best = None
for s in s0 * np.linspace(0.96, 1.04, 9):
    ox0 = xs.min() - (ax.min()) / s; oy0 = ys.max() - ay.max() / s
    for ddx in range(-6, 7):
        for ddy in range(-6, 7):
            cov = place([masks[0].astype(np.float32)], s, ox0 + ddx, oy0 + ddy)[0]
            m = cov >= 0.5
            iou = (m & app_c).sum() / max(1, (m | app_c).sum())
            if best is None or iou > best[0]:
                best = (iou, s, ox0 + ddx, oy0 + ddy)
iou, S, OX, OY = best
print("frame 0 on the approved picture: IoU %.3f, scale %.4f, offset %.1f %.1f" % best)

app_rgb = np.zeros((H, W, 3), np.float32); app_rgb[-Y0:-Y0 + 128, -X0:-X0 + 128] = app[:, :, :3]
app_idx = np.where(app_c, snap(app_rgb), -1)
f0_blur = ndi.gaussian_filter(src[0], (2, 2, 0))
prev_idx, prev_blur = None, None
def nb8(m):
    p = np.pad(m, 1, constant_values=-1)
    return np.stack([p[1 + dy:1 + dy + m.shape[0], 1 + dx:1 + dx + m.shape[1]] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])


def clean_down(a, m):
    """clean_grid.py's pass on a GIF frame: native 2 x 2 per art pixel, posterised, crumbs merged, 2:1 by its rules, lone tones melted."""
    fm = m.astype(np.float32)
    got = place([a[..., 0] * fm, a[..., 1] * fm, a[..., 2] * fm, fm], S, OX, OY, 2)
    cov = got[3]
    rgb = np.stack(got[:3], -1) / np.maximum(cov, 1e-4)[..., None]
    nat = np.where(cov >= 0.5, ((oklab(rgb)[..., None, :] * np.array([1.0, 2.5, 2.5], np.float32) - MLAB) ** 2).sum(-1).argmin(-1), -1)
    dk_c, br_c = np.isin(np.arange(NP), DARK), np.isin(np.arange(NP), BRIGHT)
    for _ in range(2):   # shading crumbs join the 3 x 3 majority when close in value (not dark lines, not bright features)
        n = nb8(nat)
        counts = np.stack([(n == c).sum(0) for c in range(NP)])
        maj = counts.argmax(0); own = np.take_along_axis(counts, np.clip(nat, 0, None)[None], 0)[0]
        soft = (nat >= 0) & ~dk_c[np.clip(nat, 0, None)] & ~br_c[np.clip(nat, 0, None)] & (own <= 1) & (counts.max(0) >= 4)
        nat = np.where(soft & (np.abs(LM[np.clip(nat, 0, None)] - LM[maj]) < 0.09), maj, nat)
    b = nat.reshape(H, 2, W, 2).transpose(0, 2, 1, 3).reshape(-1, 4)   # TL TR BL BR
    ok = b >= 0
    cover = ok.sum(1)
    cnt = np.stack([(b == c).sum(1) for c in range(NP)], 1)
    Lb = np.where(ok, LM[np.clip(b, 0, None)], np.nan)
    with np.errstate(all="ignore"):
        mean = np.nanmean(Lb, 1)
    out = (cnt * 10.0 - np.abs(LM[None, :] - np.nan_to_num(mean)[:, None])).argmax(1)
    dk = dk_c[np.clip(b, 0, None)] & ok
    br = br_c[np.clip(b, 0, None)] & ok
    rd = RED[np.clip(b, 0, None)] & ok
    line = (dk[:, 0] & dk[:, 3]) | (dk[:, 1] & dk[:, 2]) | (dk[:, 0] & dk[:, 1]) | (dk[:, 2] & dk[:, 3]) | (dk[:, 0] & dk[:, 2]) | (dk[:, 1] & dk[:, 3])
    out = np.where(line & (cover >= 2), np.where(dk, b, NP).min(1), out)
    lone = br.any(1) & (np.nanmax(np.where(ok, Lb, -1), 1) - np.nan_to_num(mean) > 0.12) & ~line
    out = np.where(lone, np.where(br, b, -1).max(1), out)
    out = np.where(~line & ~lone & (rd.sum(1) >= 2), np.where(rd, b, -1).max(1), out)
    small = np.where(cover >= 2, out, -1).reshape(H, W).astype(np.int32)
    for _ in range(2):
        n = nb8(small)
        counts = np.stack([(n == c).sum(0) for c in range(NP)])
        own = np.take_along_axis(counts, np.clip(small, 0, None)[None], 0)[0]
        maj = counts.argmax(0)
        melt = (small >= 0) & (own <= 1) & (counts.max(0) >= 3) & (np.abs(LM[np.clip(small, 0, None)] - LM[maj]) < 0.10) & ~dk_c[np.clip(small, 0, None)]
        small = np.where(melt, maj, small)
    return small


def claw_spec(k):
    """The blades of frame k: given, or between the two given frames round it."""
    keys = sorted(int(x) for x in CLAWS if not x.startswith("_"))
    if str(k) in CLAWS: return CLAWS[str(k)]
    lo = [x for x in keys if x < k]; hi = [x for x in keys if x > k]
    if not lo or not hi: return None
    a, b = CLAWS[str(lo[-1])], CLAWS[str(hi[0])]; t = (k - lo[-1]) / (hi[0] - lo[-1])
    return {"knuckle": a["knuckle"] + (b["knuckle"] - a["knuckle"]) * t, "side": a.get("side", "left"),
            "blades": [[u + (v - u) * t for u, v in zip(p, q)] for p, q in zip(a["blades"], b["blades"])]}


def to_canvas(gx, gy):
    return (gx - OX) * S - X0, (gy - OY) * S - Y0


BONE_I, DRED_I, BLOOD_I = 13, 8, 15


def draw_claws(idx, spec):
    side = spec.get("side", "left")
    xs = [v for bl in spec["blades"] for v in (bl[0], bl[2])]
    ys = [v for bl in spec["blades"] for v in (bl[1], bl[3])]
    jj, ii = np.mgrid[0:H, 0:W]
    if side == "down":
        _, ky = to_canvas(0, spec["knuckle"])
        x0, _ = to_canvas(min(xs) - 9, 0); x1, _ = to_canvas(max(xs) + 9, 0)
        zone = (jj > ky - 0.5) & (ii >= x0) & (ii <= x1)
    else:
        kx, _ = to_canvas(spec["knuckle"], 0)
        _, y0 = to_canvas(0, min(ys) - 9); _, y1 = to_canvas(0, max(ys) + 9)
        zone = ((ii < kx + 0.5) if side == "left" else (ii > kx - 0.5)) & (jj >= y0) & (jj <= y1)
    idx[zone] = -1   # the broken blades and what is left of the crescent between them
    for bx, by, tx, ty in spec["blades"]:
        (x0, y0b), (x1, y1b) = to_canvas(bx, by), to_canvas(tx, ty)
        n = int(np.ceil(max(abs(x1 - x0), abs(y1b - y0b)) * 2)) + 1
        steep = abs(y1b - y0b) > abs(x1 - x0)
        for t in np.linspace(0.0, 1.0, n):
            x, y = x0 + (x1 - x0) * t, y0b + (y1b - y0b) * t
            c, r = int(np.floor(x)), int(np.floor(y))
            if not (0 <= c + 1 < W and 0 <= r + 1 < H): continue
            idx[r, c] = BONE_I if t < 0.62 else BLOOD_I
            if t < 0.86: idx[(r, c + 1) if steep else (r + 1, c)] = DRED_I if t < 0.5 else BLOOD_I
    return idx, zone


for k in range(FIRST, LAST + 1):
    a, m = src[k], masks[k]
    blur = ndi.gaussian_filter(a, (2, 2, 0))
    diff = np.where(m & masks[0], np.abs(blur - f0_blur).mean(-1), 255.0)
    moved = np.where(m, np.abs(blur - prev_blur).mean(-1), 255.0) if prev_blur is not None else np.full(m.shape, 255.0)
    d0, dprev = place([diff.astype(np.float32), moved.astype(np.float32)], S, OX, OY)
    idx = clean_down(a, m)
    zone = np.zeros((H, W), bool)
    if claw_spec(k) is not None: idx, zone = draw_claws(idx, claw_spec(k))
    lab_s, ns = ndi.label(idx >= 0, np.ones((3, 3), bool))   # specks cut off from the body (blood drops, crumbs of the GIF's effects)
    if ns > 1:
        sz = ndi.sum(np.ones_like(idx), lab_s, range(1, ns + 1))
        idx[np.isin(lab_s, 1 + np.nonzero(sz < 12)[0])] = -1
    solid = idx >= 0
    same = solid & app_c & (d0 < 9) & ~zone
    same = ndi.binary_opening(same, iterations=1)
    idx = np.where(same, app_idx, idx)
    if prev_idx is not None:
        keep = solid & ~same & (prev_idx >= 0) & (dprev < 6) & ~zone
        idx = np.where(keep, prev_idx, idx)
    new = solid & ~same
    for c in np.unique(idx[new]):
        if c in DARK: continue
        lab_c, n = ndi.label((idx == c) & new)
        if not n: continue
        sizes = ndi.sum(np.ones_like(idx), lab_c, range(1, n + 1))
        for i in np.nonzero(sizes <= 2)[0]:
            r = lab_c == i + 1
            ring = ndi.binary_dilation(r) & ~r & (idx >= 0)
            if ring.any():
                v, cnt = np.unique(idx[ring], return_counts=True); idx[r] = v[cnt.argmax()]
    sol = idx >= 0
    edge = ndi.binary_dilation(sol) & ~sol
    nb = ndi.binary_dilation(sol & ~np.isin(idx, DARK) & ~same)
    out = np.where(edge & nb, 0, idx)
    img = np.zeros((H, W, 4), np.uint8); img[out >= 0, :3] = pal[out[out >= 0]].astype(np.uint8); img[out >= 0, 3] = 255
    Image.fromarray(img).save(OUT / f"k{k:02d}.png")
    prev_idx, prev_blur = idx, blur
(OUT / "canvas.json").write_text(json.dumps({"art_x0": X0, "art_y0": Y0, "w": W, "h": H, "scale": S, "offset": [OX, OY], "iou0": iou}))
print("frames", FIRST, "-", LAST)
