"""The owner's picture brought back to its real pixels: 2048 px for 86.6 x 86.9 cells. Each cell takes the median of its middle; the grey ground is taken off from the border inwards.
Usage: python -I native.py <picture> <out.png>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
PX, OX, PY, OY = 23.65, 17.98, 23.56, 22.74


def main():
    a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
    nx, ny = int((2048 - OX) / PX) , int((2048 - OY) / PY); o = np.zeros((ny, nx, 4), np.uint8)
    for y in range(ny):
        for x in range(nx):
            x0, y0 = OX + x * PX, OY + y * PY; b = a[int(y0 + 6):int(y0 + PY - 5), int(x0 + 6):int(x0 + PX - 5)].reshape(-1, 3)
            o[y, x] = (*np.median(b, 0), 255)
    c = o[..., :3].astype(int); sat = c.max(2) - c.min(2); lum = c.sum(2) / 3
    bg = (sat < 20) & (lum > 92) & (lum < 165); m, _ = nd.label(bg); edge = set(np.r_[m[0], m[-1], m[:, 0], m[:, -1]]) - {0}; out = np.isin(m, list(edge))
    lab, n = nd.label(~out); size = nd.sum(~out, lab, range(1, n + 1)); keep = lab == 1 + int(np.argmax(size)); o[~keep] = 0
    ys, xs = np.nonzero(keep); print("cells", nx, ny, "body", xs.min(), xs.max(), ys.min(), ys.max(), "colours", len(np.unique(o[keep][:, :3], axis=0)))
    Image.fromarray(o).save(sys.argv[2])


main()
