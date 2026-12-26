"""The owner's picture on its own 128 grid: the median of each 16 px block's middle, the ground (transparent, or a pale rim) and the star mark dropped. Usage: python -I native.py <owner.png> <out smith.png>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

a = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(float); b = a.reshape(128, 16, 128, 16, 4).transpose(0, 2, 1, 3, 4)[:, :, 5:11, 5:11].reshape(128, 128, 36, 4); n = np.median(b, axis=2)
fig = n[..., 3] > 128; l, k = nd.label(fig, np.ones((3, 3))); s = nd.sum(fig, l, range(1, k + 1)); al = l == 1 + int(np.argmax(s)); print("pieces", sorted(map(int, s))[::-1][:6], "half clear", int(((n[..., 3] > 12) & (n[..., 3] < 243)).sum()))
d = n[..., :3]; was = al.sum()
for _ in range(2):                                                                         # the grey rim: outline pixels neither dark nor coloured, but the blade's own steel stays
    rim = al & ~nd.binary_erosion(al, np.ones((3, 3))); al &= ~(rim & (d.mean(2) > 70) & (d.max(2) - d.min(2) < 22) & (np.mgrid[0:128, 0:128][1] > 34))
o = np.zeros((128, 128, 4), np.uint8); o[..., :3] = d; o[..., 3] = al * 255; o[~al] = 0; ys, xs = np.where(al); print("box", xs.min(), ys.min(), xs.max(), ys.max(), "px", int(al.sum()), "rim off", int(was - al.sum())); Image.fromarray(o).save(sys.argv[2])
