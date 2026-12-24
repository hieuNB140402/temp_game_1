"""few.py <vfx dir> <names>: brings a sheet to at most 255 colours and nothing, so that art_src/enemy_veyrath/fx/pack.py can store one byte a pixel. The many colours are
steps of things fading out: the commonest 255 stay as they are, each other goes to the nearest of them (weighed by how opaque it is). Prints the worst sheets."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree


def key(c):
    a = c[:, 3:4] / 255.0
    return np.hstack([c[:, :3] * a, c[:, 3:4] * 1.0]).astype(np.float64)


def few(d):
    im = np.array(Image.open(d / "sheet.png").convert("RGBA")); im[im[..., 3] == 0] = 0
    col, num, cnt = np.unique(im.reshape(-1, 4).copy().view(np.uint32), return_inverse=True, return_counts=True)
    pal = col.view(np.uint8).reshape(-1, 4)
    if len(pal) <= 256: return None
    solid = pal[:, 3] > 0
    p, n = pal[solid], cnt[solid]
    order = np.argsort(-n)
    fixed = order[:140]                                                               # the flat tones of the drawing: untouched
    rest = order[140:]
    cen, lab = kmeans2(key(p[rest]), key(p[rest])[np.linspace(0, len(rest) - 1, min(115, len(rest))).astype(int)], iter=25, minit="matrix", seed=1)
    near = cKDTree(np.vstack([key(p[fixed]), cen]))
    reps = []
    for q in cen:
        a = max(q[3], 1.0); reps.append([*np.clip(q[:3] / (a / 255.0), 0, 255), a])
    table = np.vstack([p[fixed], np.round(np.array(reps)).astype(np.uint8)])
    dist, i = near.query(key(p)); new = pal.copy(); new[solid] = table[i]
    out = new[num.reshape(-1)].reshape(im.shape)
    Image.fromarray(out).save(d / "sheet.png")
    w = (im[..., 3] > 0)
    e = np.abs(key(im.reshape(-1, 4)) - key(out.reshape(-1, 4)))[w.reshape(-1)].max(axis=1)
    return len(pal), len(np.unique(out.reshape(-1, 4), axis=0)), e.mean(), np.percentile(e, 99.9), e.max()


if __name__ == "__main__":
    for n in sys.argv[2:]:
        r = few(Path(sys.argv[1]) / n)
        if r: print("%-14s %5d -> %3d colours, off by mean %.2f, 99.9%% %.1f, worst %.1f of 255" % ((n,) + r))
