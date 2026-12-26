"""The owner's picture on its real pixels: 128 x 128 cells of 16 px. Each cell takes the median of its middle; the grey ground and the soft grey ring round the figure are taken off, the two white
sparkles in the corner are not his. Usage: python -I native.py <picture> <out.png>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def main():
    a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int); c = np.median(a.reshape(128, 16, 128, 16, 3)[:, 4:12, :, 4:12].transpose(0, 2, 1, 3, 4).reshape(128, 128, 64, 3), axis=2)
    lum = c.mean(2); sat = c.max(2) - c.min(2); green = c[..., 1] - np.maximum(c[..., 0], c[..., 2])
    bg = (lum > 92) & (sat < 26) & (green < 12); bg[100:, 100:] |= lum[100:, 100:] > 60
    lab, n = nd.label(bg); size = nd.sum(bg, lab, range(1, n + 1)); big = np.isin(lab, [i + 1 for i, s in enumerate(size) if s > 9]); m = ~big
    for _ in range(2):                                                            # the ring: grey cells that touch the ground, between its tone and his outline
        out = nd.binary_dilation(~m, nd.generate_binary_structure(2, 1)); m &= ~(out & (lum > 46) & (sat < 26) & (green < 14))
    lab, n = nd.label(m, np.ones((3, 3))); size = nd.sum(m, lab, range(1, n + 1)); k = 1 + int(np.argmax(size)); keep = lab == k
    for i in range(1, n + 1):                                                     # sparks of the fire in his hand stay
        if i != k and np.median(green[lab == i]) > 20: keep |= lab == i
    o = np.zeros((128, 128, 4), np.uint8); o[keep, :3] = c[keep]; o[keep, 3] = 255; ys, xs = np.nonzero(keep); print("body", xs.min(), xs.max(), ys.min(), ys.max(), "cells", keep.sum())
    Image.fromarray(o).save(sys.argv[2])


main()
