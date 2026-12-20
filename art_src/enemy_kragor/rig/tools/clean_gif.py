"""The owner's reference GIF frames -> the character alone (RGBA at GIF size), before flip_from_gif.py puts them on the grid.
The GIF has its own effects drawn in (sand dust squares, the roar's puff, the crescent of the swipe, blood streaks) and motion blur (a ghost of
the arm swung up, a smeared claw); the game draws its own effects, so they go:
  - the white background keyed out; a ghost (grey, low saturation, light, smooth or on the edge) over the background is background, one
    inside the body is filled from the body round it; the claws' steel highlights stay;
  - dust squares on the body (sand coloured, compact) filled from the body round them;
  - the swipe's crescent (frames 13-19, joined to the claws) erased by hand regions: left of the head above the arm, below the arm left of the
    front leg, left of the claw tips; sand pixels between the blades go too;
  - anything not joined to the body (dust, the puff, blood specks, the crescent's thin tail) goes;
  - in "fill" boxes, the GIF's hit effects on the body (blood spatter, the flash's cream flecks) are filled from the body round them; blood
    on the silhouette's edge goes.
What is erased where is a spec per GIF (json, GIF px, frame -> list): "boxes" (erased), "paint" (sand filled), "fill" ([x0, y0, x1, y1,
"blood" | "cream" | "both"]), "crescent" ({"tips": {frame: x}, "head_x", "leg_x", "arm_top", "arm_low"}), "dust" ({"frames": [a, b],
"color"}), "red_mark" ({"frames": [a, b], "y_max", "x_min"}). work/flip/ham_clean.json is Hàm Xé's, work/flip/hurt_clean.json the hurt's.
python -I clean_gif.py <gif frames dir (fNN.png)> <out dir> [spec.json]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import json
FR, OUT = Path(sys.argv[1]), Path(sys.argv[2])
SPEC = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else {}
OUT.mkdir(parents=True, exist_ok=True)


def per_frame(d):
    return {int(k): v for k, v in d.items() if not str(k).startswith("_")}


_dust = SPEC.get("dust", {})
DUST = np.array(_dust.get("color", [165.0, 143.0, 115.0]), np.float64)
DUST_FRAMES = _dust.get("frames", [-1, -2])
RED_MARK = SPEC.get("red_mark", {})
CRES = SPEC.get("crescent", {})
# the arm and claws kept while the crescent round them is erased (GIF px): frame -> polygon; the claw tips' x for the blade zone
TIPS = per_frame(CRES.get("tips", {}))   # the claw tips' x while the crescent is joined to them


def keep_poly(t):
    return [(t, 186), (165, 181), (180, 172), (250, 172), (258, 240), (165, 242), (t, 243)]


KEEP = {k: keep_poly(t) for k, t in TIPS.items()}
BOXES = per_frame(SPEC.get("boxes", {}))
PAINT = per_frame(SPEC.get("paint", {}))   # Hàm Xé: the crescent's tail across the front shin, filled
FILL = per_frame(SPEC.get("fill", {}))
HEAD_X, LEG_X, ARM_TOP, ARM_LOW = (int(CRES.get(k, 0)) for k in ("head_x", "leg_x", "arm_top", "arm_low"))


def poly_mask(shape, pts):
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def fill_from_around(a, hole, body):
    """Each hole pixel: the Gaussian-weighted mean of the body pixels round it that are not holes (normalised convolution)."""
    w = (body & ~hole).astype(np.float32)
    num = np.stack([ndi.gaussian_filter(a[..., c] * w, 3.0) for c in range(3)], -1)
    den = ndi.gaussian_filter(w, 3.0)[..., None]
    out = a.copy()
    out[hole] = (num / np.maximum(den, 1e-4))[hole]
    return out


for f in sorted(FR.glob("f[0-9][0-9].png")):
    k = int(f.stem[1:])
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
    mx, mn = a.max(-1), a.min(-1)
    white = (mn > 196) & (mx - mn < 26)
    lum = a.mean(-1)
    sd = np.sqrt(np.maximum(ndi.uniform_filter(lum ** 2, 5) - ndi.uniform_filter(lum, 5) ** 2, 0))
    # a ghost is smooth (a blur) or the pale fringe against the background; a claw's steel highlight is neither (dark edges round it)
    ghost = (mx - mn < 28) & (mn >= 120) & ~white & ((sd < 16) | ndi.binary_dilation(white, iterations=1))
    fg = ~white & ~ghost
    fg = ndi.binary_opening(fg, iterations=1)
    erased = np.zeros_like(fg)
    for x0, y0, x1, y1 in BOXES.get(k, []):   # stray dust by hand
        fg[y0:y1, x0:x1] = False
        erased[y0:y1, x0:x1] = True
    if k in KEEP:
        h, w = fg.shape
        yy, xx = np.mgrid[0:h, 0:w]
        keep = poly_mask(fg.shape, KEEP[k])
        tip = min(p[0] for p in KEEP[k])
        erase = ((xx < HEAD_X) & (yy < ARM_TOP)) | ((xx < LEG_X) & (yy > ARM_LOW)) | ((xx < LEG_X + 10) & (yy > 280)) | (xx < tip) \
            | ((yy >= ARM_TOP) & (yy <= ARM_LOW) & (xx < 165))
        erase &= ~keep
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        brown = (r - b > 25) & (r - g < 45) & (a.mean(-1) > 50)   # the crescent's sand and brown; the blades are grey, white, red, the outline black
        erase |= keep & (xx < tip + 62) & brown
        fg &= ~erase
        erased |= erase
    lab, n = ndi.label(fg)
    if n:
        sizes = ndi.sum(fg, lab, range(1, n + 1))
        big = ndi.binary_dilation(lab == 1 + int(sizes.argmax()), iterations=6)   # the body, and pieces of it the blur split off
        fg = np.isin(lab, [i + 1 for i in range(n) if sizes[i] >= 0.25 * sizes.max() or (sizes[i] >= 0.06 * sizes.max() and (big & (lab == i + 1)).any())])
    solid = ndi.binary_fill_holes(fg) & ~erased   # what was erased stays clear even where the claws enclose it
    holes = solid & ~fg   # ghosts and gaps inside the body: filled from the body round them
    # dust squares on the body: sand coloured, compact blobs
    rr, gg, bb = a[..., 0], a[..., 1], a[..., 2]
    near = (np.abs(a - DUST).mean(-1) < 26) & fg & (DUST_FRAMES[0] <= k <= DUST_FRAMES[1])   # Hàm Xé: the GIF's dust only flies in frames 6-15
    lab_d, nd = ndi.label(near)
    dust = np.zeros_like(fg)
    for i, sl in enumerate(ndi.find_objects(lab_d)):
        r = lab_d[sl] == i + 1
        hh, ww = r.shape
        if 40 <= r.sum() <= 700 and 6 <= hh <= 34 and 6 <= ww <= 34 and r.sum() / (hh * ww) > 0.6:
            dust[sl] |= r
    dust = ndi.binary_dilation(dust, iterations=1) & solid
    # a dust square on the silhouette's edge (stuck to a spine) goes; one inside the body is filled
    lab_e, ne = ndi.label(dust)
    for i in range(1, ne + 1):
        r = lab_e == i
        if (ndi.binary_dilation(r, iterations=2) & ~solid).any():
            solid &= ~r; dust &= ~r
    for x0, y0, x1, y1 in PAINT.get(k, []):
        box = np.zeros_like(solid); box[y0:y1, x0:x1] = True
        dust |= box & solid & (a.mean(-1) > 115) & (a[..., 0] - a[..., 2] > 28)
    if RED_MARK and RED_MARK["frames"][0] <= k <= RED_MARK["frames"][1]:   # Hàm Xé: the red mark the GIF paints on his back as he lunges
        h, w = solid.shape
        yy, xx = np.mgrid[0:h, 0:w]
        red = (a[..., 0] > 100) & (a[..., 0] - a[..., 1] > 55) & (a[..., 0] - a[..., 2] > 50) & (yy < RED_MARK["y_max"]) & (xx > RED_MARK["x_min"]) & solid
        dust |= ndi.binary_dilation(red, iterations=1) & solid
    for x0, y0, x1, y1, what in FILL.get(k, []):   # the hit's blood and flash on the body: filled; blood on the edge goes
        box = np.zeros_like(solid); box[y0:y1, x0:x1] = True
        r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
        blood = (r_ > 55) & (r_ - g_ > 38) & (r_ - b_ > 38) & (r_ > 2.0 * g_)   # bright and dark blood; the hide is brown (r close to g)
        cream = (a.mean(-1) > 150) & (r_ - b_ > 15)
        eff = (blood if what == "blood" else cream if what == "cream" else blood | cream) & box & solid
        eff = ndi.binary_dilation(eff, iterations=1) & box & solid
        lab_f, nf = ndi.label(eff)
        for i in range(1, nf + 1):
            r = lab_f == i
            if not (ndi.binary_dilation(r, iterations=2) & ~solid).any():
                dust |= r
            elif (blood & r).any():   # blood sticking out of the silhouette goes; cream on the edge is a spine or a tooth and stays
                solid &= ~r
    solid = ndi.binary_opening(solid, iterations=1)
    a = fill_from_around(a, holes | dust, solid)
    img = np.dstack([a.clip(0, 255), solid * 255.0]).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(OUT / f"f{k:02d}.png")
    print(k, "holes", int(holes.sum()), "dust", int(dust.sum()), end=" | ")
print()
