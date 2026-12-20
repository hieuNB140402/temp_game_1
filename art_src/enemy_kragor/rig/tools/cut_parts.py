"""Cut Kragor's rig parts from the approved 128 image, so the rig at rest IS that image (the Malvok-faithful way, on the 128 grid itself).
Every solid pixel has one owner (owners.npy, see owner_map.py). What a part has under the parts in front of it is filled in, so no hole opens
when a joint turns: the fitted sheet piece's shape, a solid capsule from joint to joint for limbs, closed and hole-filled; coloured from the sheet
(its dark socket ovals replaced by the part's nearest own colour) and snapped to the part's own palette colours, with a dark rim.
Backing (GROUPS): where a piece that moves on its own (an arm, a leg, the head, the loincloth) lies over the body, the body behind it is filled.
Extra parts drawn by hand (EXTRA): the maw, the dark mouth behind the jaw, shown when it opens.
Writes <out>/<part>.png (128 crops, 1 px per art px), <out>/parts.json {part: {"bbox": [x0, y0, x1, y1], "visible", "hidden"}}, <out>/rest.png.
python -I cut_parts.py <clean.png> <palette.json> <owners.npy> <parts dir (sheet128.npz)> <out>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk

clean = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.int32)
pal = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in json.load(open(sys.argv[2]))["palette"]], np.int32)
own = np.load(sys.argv[3]); z = np.load(Path(sys.argv[4]) / "sheet128.npz"); OUT = Path(sys.argv[5]); OUT.mkdir(parents=True, exist_ok=True)
names = list(sk.PARTS)
solid = clean[:, :, 3] > 128
idx = np.full((128, 128), -1, np.int32)
d = ((clean[:, :, None, :3] - pal[None, None]) ** 2).sum(-1)
idx[solid] = d.argmin(-1)[solid]
print("palette match: max error", int(np.sqrt(d.min(-1)[solid].max())))
LUM = pal @ np.array([0.3, 0.59, 0.11])
OUTLINE = 0
LIMBS = {"thigh_front": "shin_front", "shin_front": "foot_front", "thigh_back": "shin_back", "shin_back": "foot_back",
         "arm_front": "fore_front", "fore_front": "fist_front", "arm_back": "fore_back", "fore_back": "fist_back"}
GROUPS = [("arm_front", "fore_front", "fist_front", "claws_front"), ("arm_back", "fore_back", "strap_back", "fist_back", "mount_back", "claws_back"),
          ("thigh_front", "shin_front", "foot_front"), ("head", "jaw"), ("loincloth",), ("thigh_back",), ("shin_back",)]
BACK_REACH = 3
NB8 = np.ones((3, 3), bool)
DISK = ndi.iterate_structure(ndi.generate_binary_structure(2, 1), 2)


def poly(pts):
    im = Image.new("L", (128, 128), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=1)
    return np.asarray(im) > 0


def capsule(a, b, r):
    yy, xx = np.mgrid[0:128, 0:128]
    p = np.stack([xx + 0.5, yy + 0.5], -1).astype(np.float32)
    ab = b - a
    t = np.clip(((p - a) @ ab) / max(1e-6, float(ab @ ab)), 0.0, 1.0)
    return np.linalg.norm(p - (a + t[..., None] * ab), axis=-1) <= r


def seg_dist(m, a, b):
    ys, xs = np.nonzero(m)
    p = np.stack([xs + 0.5, ys + 0.5], -1).astype(np.float32)
    ab = b - a
    t = np.clip(((p - a) @ ab) / max(1e-6, float(ab @ ab)), 0.0, 1.0)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=-1)


def sheet(n):
    m = np.zeros((128, 128), bool); c = np.zeros((128, 128, 3), np.float32)
    for s in sk.SHEET.get(n, []):
        ms = z[f"m_{s}"]; c[ms] = z[f"c_{s}"][ms][:, :3]; m |= ms
    return m, c


def snap(cols, allowed):
    allowed = np.array(sorted(set(allowed)), np.int32)
    dd = ((cols[:, None, :] - pal[allowed][None].astype(np.float32)) ** 2).sum(-1)
    return allowed[dd.argmin(1)]


order = sorted(names, key=lambda n: -sk.PARTS[n][2])          # top first
covered = np.zeros((128, 128), bool)
VIS, HID, IDX = {}, {}, {}
for n in order:
    vis = own == names.index(n)
    under = covered & ~vis
    sm, sc = sheet(n)
    shape = vis | (sm & under)
    if n in sk.EXTRA:
        shape |= poly(sk.EXTRA[n]["poly"]) & under
    if n in LIMBS:
        a = np.array(sk.PARTS[n][1], np.float32); b = np.array(sk.PARTS[LIMBS[n]][1], np.float32)
        dv = seg_dist(vis, a, b)
        r = float(np.clip(np.percentile(dv, 80) if len(dv) else 3.0, 2.0, 8.0))
        shape |= capsule(a, b, r) & under & ndi.binary_dilation(solid, NB8, iterations=2)
    if vis.sum() >= 6:
        closed = ndi.binary_fill_holes(ndi.binary_closing(np.pad(shape, 4), DISK, iterations=2))[4:-4, 4:-4]
        shape |= closed & under
    hid = shape & under & ~vis
    if n not in sk.EXTRA:
        for _ in range(2):
            cnt = ndi.convolve((vis | hid).astype(np.int32), NB8.astype(np.int32), mode="constant") - 1
            hid &= cnt >= 3
    pidx = np.full((128, 128), -1, np.int32)
    pidx[vis] = idx[vis]
    if hid.any():
        if n in sk.EXTRA:
            ex = sk.EXTRA[n]
            hy, hx = np.nonzero(hid)
            cy = (hy - hy.min()) / max(1, hy.max() - hy.min())
            pidx[hid] = np.where(cy < 0.35, ex["top"], np.where(cy < 0.75, ex["mid"], ex["low"]))
        else:
            own_cols = idx[vis] if vis.any() else np.array([5], np.int32)
            src = vis if vis.any() else solid
            _, (iy, ix) = ndi.distance_transform_edt(~src, return_indices=True)
            hy, hx = np.nonzero(hid)
            near = pal[idx[iy[hy, hx], ix[hy, hx]]].astype(np.float32)
            col = near.copy()
            fs = sm[hy, hx]
            sheet_col = sc[hy, hx]
            sl = sheet_col @ np.array([0.3, 0.59, 0.11], np.float32)
            use = fs & (sl > 28)                                  # the sheet's black socket ovals are not skin
            col[use] = sheet_col[use] * 0.85 + near[use] * 0.15
            pidx[hy, hx] = snap(col, own_cols)
        rim = hid & ~ndi.binary_erosion(vis | hid, NB8)
        if n not in sk.EXTRA:
            pidx[rim] = OUTLINE
    covered |= vis | hid
    VIS[n], HID[n], IDX[n] = vis, hid, pidx
# backing behind the parts that move on their own
zof = {n: sk.PARTS[n][2] for n in names}
for g in GROUPS:
    occ = np.zeros((128, 128), bool)
    for n in g: occ |= VIS[n]
    core = ndi.binary_fill_holes(ndi.binary_closing(np.pad(solid & ~occ, 6), DISK, iterations=2))[6:-6, 6:-6]
    zmin = min(zof[n] for n in g)
    allowed = [n for n in names if n not in g and zof[n] < zmin and VIS[n].any() and n not in sk.EXTRA]
    backed = np.zeros((128, 128), bool)
    for n in allowed: backed |= VIS[n] | HID[n]
    need = core & occ & ~backed
    if not need.any() or not allowed: continue
    lab = np.zeros((128, 128), np.int32)
    for i, n in enumerate(allowed): lab[VIS[n] & (lab == 0)] = i + 1
    dist, (iy, ix) = ndi.distance_transform_edt(lab == 0, return_indices=True)
    who = np.where(dist <= BACK_REACH, lab[iy, ix], 0)
    for i, n in enumerate(allowed):
        m = need & (who == i + 1)
        if not m.any(): continue
        _, (jy, jx) = ndi.distance_transform_edt(~VIS[n], return_indices=True)
        IDX[n][m] = idx[jy[m], jx[m]]
        HID[n] = HID[n] | m
        print(f"backing {'+'.join(g):40s} -> {n:12s} {int(m.sum()):4d}")
meta = {}
rest = np.zeros((128, 128, 4), np.uint8)
for n in sorted(names, key=lambda n: sk.PARTS[n][2]):
    m = IDX[n] >= 0
    ys, xs = np.nonzero(m)
    if not len(ys):
        print("empty", n); continue
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    img = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    sub = IDX[n][y0:y1, x0:x1]
    img[sub >= 0, :3] = pal[sub[sub >= 0]]; img[sub >= 0, 3] = 255
    Image.fromarray(img).save(OUT / f"{n}.png")
    meta[n] = {"bbox": [int(x0), int(y0), int(x1), int(y1)], "visible": int(VIS[n].sum()), "hidden": int(HID[n].sum())}
    v = VIS[n]
    rest[v, :3] = pal[idx[v]]; rest[v, 3] = 255
    print(f"{n:12s} visible {VIS[n].sum():4d} hidden {HID[n].sum():4d}")
json.dump(meta, open(OUT / "parts.json", "w"), indent=1)
Image.fromarray(rest).save(OUT / "rest.png")
print("rest == clean:", bool((rest[:, :, 3] > 0).sum() == solid.sum() and (rest[solid, :3] == clean[solid, :3]).all()))
