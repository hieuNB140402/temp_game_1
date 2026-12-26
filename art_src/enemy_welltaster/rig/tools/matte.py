"""Takes the shine off the owner's picture (he asked for a duller hide): on the hide the light is capped and pressed together, neighbours that glisten are brought to their surroundings, and what is left
falls into a few flat tones with a dry grain. The green, the horns, claws, teeth and eyes keep their colours. Usage: python -I matte.py <native.png> <out.png>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def main():
    A = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).copy(); c = A[..., :3].astype(float); on = A[..., 3] > 0; r, g, b = c[..., 0], c[..., 1], c[..., 2]; L = c @ (.3, .55, .15)
    fel = (g - np.maximum(r, b) > 26); horn = (r - b > 14) & (g - b > 3) & (L > 34); horn |= (r - b > 26) & (g > b); hide = on & ~fel & ~horn
    w = np.where(hide, 1.0, 0.0); f = lambda s: nd.gaussian_filter(L * w, s) / np.maximum(nd.gaussian_filter(w, s), 1e-3)
    wide, near = f(3.0), L - f(1.1); T = 10.5 + wide * 0.86 + near * 0.9 + (f(1.1) - wide) * 0.24; T = np.where(T > 58, 58 + 26 * (1 - np.exp(-(T - 58) / 26)), T)      # wide: the round light that glistens; near: folds, scales, edges
    T += np.where((np.indices((128, 128))[1] < 58) & (np.indices((128, 128))[0] < 60) & (np.indices((128, 128))[1] > 42), 5, 0) * (L > 40)          # the face stays the clearest place
    yy, xx = np.mgrid[0:128, 0:128]; grain = ((np.sin(xx * 12.9898 + yy * 78.233) * 43758.5453) % 1 - 0.5); T = T + grain * np.where(T > 26, 6.0, 2.0)
    lv = np.array([17, 23, 30, 38, 47, 57, 68, 80]); T = np.where(L < 13, L, lv[np.abs(T[..., None] - lv).argmin(-1)]); k = T / np.maximum(L, 1); m = c * k[..., None]; mean = m.mean(-1, keepdims=True); m = mean + (m - mean) * 1.12
    A[hide, :3] = np.clip(m, 0, 255)[hide]; Image.fromarray(A).save(sys.argv[2]); print("hide", int(hide.sum()), "brightest", round(float(L[hide].max())), "->", round(float((A[..., :3] @ (.3, .55, .15))[hide].max())))


main()
