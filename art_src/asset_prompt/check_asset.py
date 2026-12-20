"""Check an AI-made asset against the Malvok spec before it goes into a rig or a flipbook.

python -I check_asset.py <image.png> [palette.json] [more images ...]

Spec (measured from Malvok's full.png and Kragor's approved idle):
  - true pixel art: one art pixel = a 16x16 block (8x8 if the image is 1024 wide), on a grid from the top-left corner
  - transparent background
  - Kragor: the 16 colours of palette_clean_contrast.json; standing height about 113 blocks, soles on block row 119
Pass marks: at least 85% of opaque pixels equal their block (Malvok's full.png scores 86%), at least 90% of the blocks
within a small distance of the palette. Anything lower still works, but it needs more clean-up (more rounds).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def grid_fit(a, m, n):
    best = (0.0, 0, 0)
    h, w = m.shape
    for oy in range(n):
        for ox in range(n):
            hh, ww = (h - oy) // n * n, (w - ox) // n * n
            b = a[oy:oy + hh, ox:ox + ww].astype(np.int16).reshape(hh // n, n, ww // n, n, 3)
            c = b[:, n // 2, :, n // 2][:, None, :, None]
            same = np.abs(b - c).max(-1) <= 3
            mm = m[oy:oy + hh, ox:ox + ww].reshape(hh // n, n, ww // n, n)
            if mm.any():
                s = float(same[mm].mean())
                if s > best[0]:
                    best = (s, ox, oy)
    return best


def check(path, pal):
    im = Image.open(path).convert("RGBA")
    a4 = np.asarray(im)
    a, m = a4[..., :3], a4[..., 3] > 128
    n = 16 if im.width >= 1536 else 8
    print("==", Path(path).name, im.size, "block", n)
    tr = float((a4[..., 3] < 10).mean())
    print("   transparent background: %s (%.0f%% of the canvas)" % ("yes" if tr > 0.3 else "NO", 100 * tr))
    fit, ox, oy = grid_fit(a, m, n)
    print("   pixels equal to their block: %.0f%% (offset %d,%d) %s" % (100 * fit, ox, oy, "OK" if fit >= 0.85 and ox == 0 and oy == 0 else "NEEDS CLEAN-UP"))
    s = a4[oy + n // 2::n, ox + n // 2::n]
    sm = s[..., 3] > 128
    ys, xs = np.nonzero(sm)
    print("   body in blocks: x %d..%d, y %d..%d (height %d, width %d)" % (xs.min(), xs.max(), ys.min(), ys.max(), ys.max() - ys.min() + 1, xs.max() - xs.min() + 1))
    q = s[sm][:, :3].astype(np.int32)
    print("   colours on the blocks: %d" % len({tuple(c) for c in q}))
    if pal:
        p = np.array([[int(h[k:k + 2], 16) for k in (1, 3, 5)] for h in pal])
        d = np.sqrt(((q[:, None, :] - p[None]) ** 2).sum(-1)).min(1)
        print("   blocks close to the palette (distance <= 24): %.0f%%" % (100 * float((d <= 24).mean())))
    top = ys < ys.min() + 0.2 * (ys.max() - ys.min())
    print("   faces: %s" % ("left" if xs[top].mean() < xs.mean() else "RIGHT (should face left)"))


if __name__ == "__main__":
    args = sys.argv[1:]
    pal = None
    if len(args) > 1 and args[1].endswith(".json"):
        pal = json.loads(Path(args[1]).read_text())["palette"]
        args = [args[0]] + args[2:]
    for p in args:
        check(p, pal)
