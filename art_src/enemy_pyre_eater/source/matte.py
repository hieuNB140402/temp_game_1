"""The hide made matte (the owner: "it looks shiny"): python -I matte.py <pyre_raw.png> <pyre.png> [cap] [grain]
The picture's soft gradients and round bright spots read as wet plastic. The lights of the hide are pressed down, all of it falls into seven flat tones of burnt stone, and a grain
breaks the edges of the tones. The fire, the eyes and the teeth stay as they were."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

a = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).copy(); cap = float(sys.argv[3]) if len(sys.argv) > 3 else 0.66; grain = float(sys.argv[4]) if len(sys.argv) > 4 else 0.07
c = a[..., :3].astype(float); on = a[..., 3] > 0; r, g, b = c[..., 0], c[..., 1], c[..., 2]
hot = on & (r - b > 58) & (r > 92) & (r > g * 1.35); pale = on & (r > 150) & (g > 110); keep = hot | pale
lum = c @ (0.35, 0.45, 0.2); hide = on & ~keep
lo, hi = 22.0, np.percentile(lum[hide], 99.5); u = np.clip((lum - lo) / (hi - lo), 0, 1)
w = hide.astype(float); f = lambda s: nd.gaussian_filter(np.where(hide, u, 0), s) / np.maximum(nd.gaussian_filter(w, s), 1e-3)
wide = f(3.2); near = u - f(1.1)                              # wide: the round light that makes it gloss; near: scales, folds, edges
v = wide * cap + near * 1.25 + (u - wide) * 0.35 * cap
rng = np.random.default_rng(11); n = rng.random((128, 128)); n = 0.6 * n + 0.4 * nd.uniform_filter(n, 2); v = v + (n - n.mean()) * grain * 2
ramp = np.array([(25, 16, 20), (36, 23, 26), (49, 31, 32), (63, 40, 38), (77, 50, 45), (91, 61, 53), (107, 75, 64)], float); edges = np.array([0.075, 0.17, 0.27, 0.38, 0.50, 0.66])
rim = on & ~nd.binary_erosion(on, np.ones((3, 3)))
k = np.digitize(v, edges); k[rim & hide] = np.minimum(k[rim & hide], 1)
o = a.copy(); o[hide, :3] = ramp[k[hide]]; Image.fromarray(o).save(sys.argv[2]); print("tones", np.bincount(k[hide], minlength=7), "kept", int(keep.sum()))
