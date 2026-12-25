"""The owner's pictures (2048 px, 16 px blocks) back to their own 128 x 128 grid: the median of the middle of each block, hard edges, no halo.
Usage: python -I pixelize.py <source dir>   (1.png standing, 2.png full draw > grid_stand / grid_draw.png)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

d = Path(sys.argv[1])
for i, n in ((1, "stand"), (2, "draw")):
    a = np.array(Image.open(d / f"{i}.png").convert("RGBA")).reshape(128, 16, 128, 16, 4).transpose(0, 2, 1, 3, 4)[:, :, 4:12, 4:12].reshape(128, 128, 64, 4)
    m = np.median(a, axis=2).round().astype(np.uint8); on = (m[..., 3] > 127) & ~((m[..., :3].min(-1) > 245) & (np.arange(128)[None, :] > 112));   # and without the image maker's star
    m[..., 3] = on * 255; m[~on] = 0
    Image.fromarray(m).save(d / f"grid_{n}.png"); ys, xs = np.nonzero(on); print(n, "cells", on.sum(), "x", xs.min(), xs.max(), "y", ys.min(), ys.max())
