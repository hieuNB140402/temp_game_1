"""Clean silhouettes of the turnaround sheet's four views (Blender: blender -b -P ref_masks.py -- <out dir>).

Half-resolution masks (1344 x 756 sheet pixels). For each view: the character's connected body with holes filled
(bright armour highlights read as paper otherwise), and a don't-care mask over the sword (hilt and flaming blade),
the left ruler and the neighbouring view's sword. Coordinates below are full-size sheet pixels.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_lib as R  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
S = 2   # half resolution
# x bands of the views, the row band holding the figures, a seed inside each body, sword capsules (a, b, radius)
VIEWS = {
    "front": dict(x=(160, 765), seed=(440, 600), caps=[((355, 596), (215, 852), 24), ((215, 852), (-80, 1360), 62)]),
    "q34":   dict(x=(765, 1405), seed=(1085, 600), caps=[((768, 675), (933, 842), 24), ((933, 842), (1345, 1232), 58)]),
    "side":  dict(x=(1405, 1880), seed=(1625, 600), caps=[((1458, 666), (1625, 862), 24), ((1625, 862), (2060, 1234), 64)]),
    "back":  dict(x=(1880, 2688), seed=(2245, 600), caps=[((2348, 610), (2513, 853), 24), ((2513, 853), (2760, 1360), 62),
                                                        ((1625, 862), (2060, 1234), 64)]),
    "back":  dict(x=(1880, 2688), seed=(2245, 600), caps=[((2373, 647), (2513, 853), 20), ((2513, 853), (2760, 1360), 52),
                                                        ((1625, 862), (2060, 1234), 50)]),
}
Y0, Y1 = 130, 1395


def dilate(m):
    o = m.copy()
    o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    return o


def reconstruct(seed, allowed):
    cur = seed & allowed
    while True:
        nxt = dilate(cur) & allowed
        if (nxt == cur).all():
            return cur
        # many steps at a time between checks
        for _ in range(30):
            nxt = dilate(nxt) & allowed
        cur = nxt


def capsule(shape, a, b, r):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ax, ay, bx, by, r = a[0] / S, a[1] / S, b[0] / S, b[1] / S, r / S
    dx, dy = bx - ax, by - ay
    t = np.clip(((xx - ax) * dx + (yy - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return (xx - ax - t * dx) ** 2 + (yy - ay - t * dy) ** 2 <= r * r


rgb = R.load_rgb()
full, glow = R.char_mask(rgb)
m = full[::S, ::S] | full[1::S, ::S] | full[::S, 1::S] | full[1::S, 1::S]   # any ink in the 2x2 cell
h, w = m.shape
info = {}
_rh = rgb.reshape(h, S, w, S, 3).mean((1, 3))
paper_h = (_rh @ np.array([0.299, 0.587, 0.114], np.float32) > 0.78) & (_rh.max(-1) - _rh.min(-1) < 0.16)
for name, v in VIEWS.items():
    band = np.zeros_like(m)
    band[Y0 // S:Y1 // S, v["x"][0] // S:v["x"][1] // S] = True
    care = np.ones_like(m)
    for a, b, r in v["caps"]:
        care &= ~capsule(m.shape, a, b, r)
    mm = m & band
    seed = np.zeros_like(m)
    seed[v["seed"][1] // S, v["seed"][0] // S] = True
    body = reconstruct(seed, dilate(mm) & band)   # the sword is part of it here; dilate bridges hairline gaps
    outside = reconstruct(~band, ~body)
    filled = band & ~outside
    er = filled.copy()
    er[1:] &= filled[:-1]; er[:-1] &= filled[1:]; er[:, 1:] &= filled[:, :-1]; er[:, :-1] &= filled[:, 1:]
    filled = er | (filled & mm)
    # real gaps the hole fill closed (between an arm and the body, a leg and the coat): paper seen through them
    gap = filled & paper_h
    for _ in range(2):   # an opening: specks and anti-aliased edges are not gaps
        e = gap.copy()
        e[1:] &= gap[:-1]; e[:-1] &= gap[1:]; e[:, 1:] &= gap[:, :-1]; e[:, :-1] &= gap[:, 1:]
        gap = e
    for _ in range(2):
        gap = dilate(gap) & filled & paper_h
    filled &= ~gap
    # for carving: drop the sword, but keep the body the sword passes in front of (a closing bridges the cut)
    kept = filled & care
    cl = kept.copy()
    for _ in range(34):
        cl = dilate(cl)
    for _ in range(34):
        e = cl.copy()
        e[1:] &= cl[:-1]; e[:-1] &= cl[1:]; e[:, 1:] &= cl[:, :-1]; e[:, :-1] &= cl[:, 1:]
        cl = e
    carve = kept | (~care & cl & filled)
    np.save(os.path.join(OUT, name + "_carve.npy"), carve)
    np.save(os.path.join(OUT, name + "_mask.npy"), filled)
    np.save(os.path.join(OUT, name + "_care.npy"), care & band)
    ys, xs = np.nonzero(filled)
    info[name] = dict(y=(int(ys.min()) * S, int(ys.max()) * S), x=(int(xs.min()) * S, int(xs.max()) * S), area=int(filled.sum()))
    vis = np.zeros((h, w, 3), np.float32)
    vis[..., 0] = carve
    vis[..., 1] = carve * 0.8 + (filled & ~carve) * 0.5
    vis[..., 2] = (~care & band) * 0.6 + carve * 0.4
    R.save_png(vis[Y0 // S:Y1 // S, v["x"][0] // S:v["x"][1] // S], os.path.join(OUT, name + "_mask.png"))
np.save(os.path.join(OUT, "glow.npy"), glow[::S, ::S])
np.save(os.path.join(OUT, "rgb_half.npy"), rgb.reshape(h, S, w, S, 3).mean((1, 3)))
for k, i in info.items():
    print("VIEW", k, i)
