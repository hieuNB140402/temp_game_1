"""Cut Malvok's parts from full.png itself, so the rig at rest IS the reference picture.
For each pixel of full.png's silhouette the owner is the top-most skeleton part (fitted sheet part, posed at rest) covering it; pixels no part covers
go to the nearest owned pixel's part (the bigger horns, the scarf). A part's texture = the full.png pixels it owns + the sheet pixels it has under a
higher part (hidden at rest, they fill the gaps when a joint turns), recoloured to the reference's tones.
Writes <work>/faithful/<part>.png (full-space crops, no rotation), faithful.json {part: {"pivot": local px, "bbox": [x0, y0]}} and owners.png.
Usage: faithful_parts.py <work> <full.png>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk  # noqa: E402
import render_pose as rp  # noqa: E402

W = Path(sys.argv[1])
FULL = Image.open(sys.argv[2]).convert("RGBA")
OUT = W / "faithful"
OUT.mkdir(exist_ok=True)
rp.W = W


def layer(tr: dict, name: str) -> np.ndarray:
    """The part posed at rest on a full-size canvas (float RGBA)."""
    return np.asarray(rp.compose({name: tr[name]}, FULL.size)).astype(np.float32)


ART = 16   # full.png is a 16x blow-up of a 128 px pixel art (cells start at 0 mod 16)
# limb segments (part -> the child whose joint ends it): under whatever covers them they are filled as a solid capsule from joint to joint,
# as thick as their visible piece, so a limb never shows a hole when the arm or the leg in front of it moves away
# The tail is not backed: it swings free of the cape, so whatever it would get behind it floats off as a dark wedge.
GROUPS = [("arm_l", "fore_l", "claw_l", "cleaver"), ("pauldron_r", "fore_r", "claw_r"), ("thigh_l", "shin_l", "foot_l"), ("head", "jaw"),
          ("loincloth",), ("spine_0", "spine_1", "spine_2"), ("thigh_r",), ("shin_r",), ("shin_l",)]
BACK_REACH = 3   # a backing pixel goes only to a part whose own pixels are this close: a far part moves on its own and would leave it floating
GROUP_REACH = {"spine_0": 8}   # the spines and the cape both ride the torso, so the cape may reach further behind them
# the tail chain is tail_base -> tail_tip (the length that leaves the leg) -> tail_mid (the curl)
LIMBS = {"thigh_l": "shin_l", "thigh_r": "shin_r", "shin_l": "foot_l", "shin_r": "foot_r", "arm_l": "fore_l", "fore_l": "claw_l",
         "fore_r": "claw_r", "tail_base": "tail_tip", "tail_tip": "tail_mid"}
# The sheet fit gives the back knee pad and the lower back thigh (under the back claw, left of where the tail leaves the leg) to the tail
# root, so the tail carried that piece of leg away when it swung. They are the thigh's; the tail root itself is hidden behind the leg.
OWNER_FIX = [("tail_base", "thigh_r", lambda y, x: x <= 94), ("tail_base", "tail_tip", lambda y, x: x > 94)]
COLOUR_DONOR = {"tail_base": "tail_tip"}
# the back thigh really runs from the hip down to its knee pad (the skeleton's knee sits higher, where the thigh meets the tail): a second
# capsule (art px: from, to, radius) fills it behind the loincloth, so the loincloth swinging never opens a slit beside the knee
EXTRA_CAPSULES = {"thigh_r": [((77.6, 70.6), (86.0, 94.0), 6.0)]}   # a part left with no pixels of its own takes its neighbour's colours


def capsule(shape: tuple, a: np.ndarray, b: np.ndarray, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    p = np.stack([xx + 0.5, yy + 0.5], -1).astype(np.float32)
    ab = b - a
    t = np.clip(((p - a) @ ab) / max(1e-6, float(ab @ ab)), 0.0, 1.0)
    d = np.linalg.norm(p - (a + t[..., None] * ab), axis=-1)
    return d <= r


def seg_dist(m: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ys, xs = np.where(m)
    p = np.stack([xs + 0.5, ys + 0.5], -1).astype(np.float32)
    ab = b - a
    t = np.clip(((p - a) @ ab) / max(1e-6, float(ab @ ab)), 0.0, 1.0)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=-1)


def main() -> None:
    """Works on the art's own pixel grid: every art pixel has one owner; what a part has under the parts above it (shown when a joint turns)
    is filled solid: the fitted sheet part's shape, closed and hole-filled so an arm lifted off a thigh leaves no gaps, coloured from the sheet
    snapped to the part's own colours (or its nearest own pixel), with the art's outline colour on its new edge."""
    tr = sk.solve(W)
    names = sorted(tr, key=lambda n: -tr[n]["z"])       # top first
    F = np.asarray(FULL).astype(np.float32)
    S = F[:, :, 3] > 128
    lab, n = ndimage.label(S)                            # stray specks of the picture (a sparkle under the tail) are not part of him
    sizes = ndimage.sum(np.ones(S.shape), lab, range(1, n + 1))
    S = np.isin(lab, [i + 1 for i in range(n) if sizes[i] >= 0.005 * sizes.max()])
    ys = np.where(S.any(1))[0]
    print("figure rows", ys.min(), ys.max() + 1)
    c = ART // 2
    Fn = F[c::ART, c::ART]                               # the art itself, one value per art pixel
    Sn = S[c::ART, c::ART]
    L = {n: layer(tr, n) for n in names}
    Ln = {n: L[n][c::ART, c::ART] for n in names}
    Mn = {n: Ln[n][:, :, 3] > 128 for n in names}
    owner = np.zeros(Sn.shape, np.int32)                 # 0 = nobody, i + 1 = names[i]
    for i, n in enumerate(names):
        owner[(owner == 0) & Mn[n] & Sn] = i + 1
    free = Sn & (owner == 0)
    if free.any():
        _, (iy, ix) = ndimage.distance_transform_edt(owner == 0, return_indices=True)
        owner[free] = owner[iy[free], ix[free]]
    Y, X = np.mgrid[0:Sn.shape[0], 0:Sn.shape[1]]
    for src, dst, cond in OWNER_FIX:
        m = (owner == names.index(src) + 1) & cond(Y, X)
        owner[m] = names.index(dst) + 1
        print(f"owner {src} -> {dst} {int(m.sum())}")
    edge = Sn & ~ndimage.binary_erosion(Sn)              # the art's outline colour: the darkest common colour on its silhouette edge
    ec = Fn[edge][:, :3]
    lum = ec @ np.array([0.3, 0.59, 0.11], np.float32)
    outline = np.median(ec[lum <= np.percentile(lum, 30)], axis=0)
    print("outline", outline.round())
    disk = ndimage.generate_binary_structure(2, 1)
    disk = ndimage.iterate_structure(disk, 2)
    nb8 = np.ones((3, 3), bool)
    covered = np.zeros(Sn.shape, bool)                   # union of the final masks of the parts above
    VIS, HID, RGBA = {}, {}, {}
    for i, n in enumerate(names):
        vis = owner == i + 1
        under = covered & ~vis
        shape = vis.copy() if n.startswith("tail") else vis | (Mn[n] & under)   # the sheet's tail pieces are fitted fat: the tail keeps its own line
        if n in LIMBS and n in tr and LIMBS[n] in tr:
            a = np.array(tr[n]["pos"], np.float32) / ART
            b = np.array(tr[LIMBS[n]]["pos"], np.float32) / ART
            dv = seg_dist(vis, a, b)
            if n.startswith("tail"):   # the tail's spikes would make it fat: its core is thinner than its silhouette
                r = float(np.clip(np.percentile(dv, 45) if len(dv) else 3.0, 2.0, 4.5))
            else:
                r = float(np.clip(np.percentile(dv, 80) if len(dv) else 4.0, 3.0, 9.0))
            shape |= capsule(Sn.shape, a, b, r) & under & ndimage.binary_dilation(Sn, nb8, iterations=2)
            print(f"limb {n:10s} joint {a.round(1)} -> {b.round(1)} r {r:.1f}")
        for a, b, r in EXTRA_CAPSULES.get(n, []):
            shape |= capsule(Sn.shape, np.array(a, np.float32), np.array(b, np.float32), r) & under & ndimage.binary_dilation(Sn, nb8, iterations=2)
        if vis.sum() >= 6:
            closed = ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(shape, 4), disk, iterations=2))[4:-4, 4:-4]
            shape |= closed & under
        hid = shape & under & ~vis
        for _ in range(2):                               # no lone specks: a hidden pixel needs 3 of its 8 neighbours
            cnt = ndimage.convolve((vis | hid).astype(np.int32), nb8.astype(np.int32), mode="constant") - 1
            hid &= cnt >= 3
        rgba = np.zeros(Sn.shape + (4,), np.float32)
        rgba[vis] = Fn[vis]
        if hid.any():
            own = Fn[vis][:, :3] if vis.sum() >= 6 else Fn[owner == names.index(COLOUR_DONOR[n]) + 1][:, :3]
            both = vis & Mn[n]
            ratio = np.ones(3, np.float32)
            if both.sum() > 10:
                ratio = np.clip(own[both[vis]].mean(0) / np.maximum(1.0, Ln[n][both][:, :3].mean(0)), 0.35, 1.6)
            col = np.zeros((hid.sum(), 3), np.float32)
            from_sheet = Mn[n][hid]
            col[from_sheet] = Ln[n][hid][from_sheet][:, :3] * ratio
            if (~from_sheet).any():
                src = vis if vis.sum() >= 6 else owner == names.index(COLOUR_DONOR[n]) + 1
                _, (iy, ix) = ndimage.distance_transform_edt(~src, return_indices=True)
                hy, hx = np.where(hid)
                col[~from_sheet] = Fn[iy[hy, hx], ix[hy, hx]][~from_sheet][:, :3]
            pal = np.unique(own.round().astype(np.int32), axis=0).astype(np.float32)   # snap to the part's own colours
            d = ((col[:, None, :] - pal[None, :, :]) ** 2).sum(-1)
            col = pal[d.argmin(1)]
            rgba[hid, :3] = col
            rgba[hid, 3] = 255
        fin = vis | hid
        covered |= fin
        VIS[n], HID[n], RGBA[n] = vis, hid, rgba
    # Backing: where a movable piece (an arm, the front leg, the head, the loincloth, a spine) lies over the body in the picture, the body must go
    # on behind it, or that spot shows through when the piece moves away. The body without the piece, closed, says where the body is; any of its
    # pixels the piece owns and nothing below it covers goes to the nearest part below the piece, in that part's own nearest colour.
    zof = {n: tr[n]["z"] for n in names}
    for g in GROUPS:
        g = [n for n in g if n in VIS]
        occ = np.zeros(Sn.shape, bool)
        for n in g:
            occ |= VIS[n]
        core = ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(Sn & ~occ, 6), disk, iterations=2))[6:-6, 6:-6]
        zmin = min(zof[n] for n in g)
        allowed = [n for n in names if n not in g and zof[n] < zmin and VIS[n].sum() > 0]
        backed = np.zeros(Sn.shape, bool)
        for n in allowed:
            backed |= VIS[n] | HID[n]
        need = core & occ & ~backed
        if not need.any() or not allowed:
            continue
        lab = np.zeros(Sn.shape, np.int32)
        for i, n in enumerate(allowed):
            lab[VIS[n] & (lab == 0)] = i + 1
        dist, (iy, ix) = ndimage.distance_transform_edt(lab == 0, return_indices=True)
        who = np.where(dist <= GROUP_REACH.get(g[0], BACK_REACH), lab[iy, ix], 0)
        for i, n in enumerate(allowed):
            m = need & (who == i + 1)
            if not m.any():
                continue
            _, (jy, jx) = ndimage.distance_transform_edt(~VIS[n], return_indices=True)
            RGBA[n][m] = Fn[jy[m], jx[m]]
            RGBA[n][m, 3] = 255
            HID[n] = HID[n] | m
            print(f"backing {'+'.join(g):24s} -> {n:10s} {int(m.sum()):4d}")
    meta = {}
    for n in names:
        vis, hid, rgba = VIS[n], HID[n], RGBA[n].copy()
        fin = vis | hid
        rim = hid & ~ndimage.binary_erosion(fin, nb8)   # the new edge of what was hidden gets the art's outline
        rgba[rim, :3] = outline
        ys, xs = np.where(fin)
        if len(ys) == 0:
            print("empty", n)
            continue
        big = np.kron(rgba, np.ones((ART, ART, 1), np.float32))
        y0, y1, x0, x1 = ys.min() * ART, (ys.max() + 1) * ART, xs.min() * ART, (xs.max() + 1) * ART
        Image.fromarray(big[y0:y1, x0:x1].astype(np.uint8), "RGBA").save(OUT / f"{n}.png")
        px, py = tr[n]["pos"]
        meta[n] = {"pivot": [round(px - x0, 2), round(py - y0, 2)], "bbox": [int(x0), int(y0)], "visible": int(vis.sum()), "hidden": int(hid.sum())}
        print(f"{n:11s} visible {vis.sum():5d}  hidden {hid.sum():5d}")
    (W / "faithful.json").write_text(json.dumps(meta, indent=1))
    rng = np.random.default_rng(3)
    cols = (rng.random((len(names) + 1, 3)) * 200 + 40).astype(np.uint8); cols[0] = (30, 30, 36)
    Image.fromarray(cols[owner]).resize((512, 512), Image.NEAREST).save(W / "owners.png")


main()
