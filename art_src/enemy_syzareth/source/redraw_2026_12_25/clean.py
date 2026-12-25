"""clean.py <owner_128.png> <out.png> [colours]: the owner's native 128 picture cut to a 124 x 124 canvas, one pixel for one pixel (never resampled).
The white of the old paper goes out, what it had bled into gets its own colour back, and the colours are gathered into a small palette."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.cluster.vq import kmeans2

SRC, OUT = sys.argv[1:3]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 28
CROP = (2, 3)                                   # left, top: 124 x 124 round the figure (108 x 121)
SKULL = (slice(20, 44), slice(48, 63))          # bone is pale by right
WISPS = [(slice(62, 73), slice(32, 38)), (slice(56, 71), slice(82, 90))]     # the fire at the wrists, bleached to grey

a = np.array(Image.open(SRC).convert('RGBA')).astype(float)
rgb, on = a[..., :3], a[..., 3] > 127
lo, hi = rgb.min(-1), rgb.max(-1)
eight = np.ones((3, 3), bool)
paper = on & (lo > 225)
on &= ~paper
edge = nd.binary_dilation(~on, eight)
bone = np.zeros_like(on)
bone[SKULL] = True
bone[28:44, 48:50] = False                       # left of the jaw is paper, not bone
# grey crumbs of paper: nearly white, no hue
crumb = on & edge & ~bone & ((lo > 180) & (hi - lo < 30) | (lo > 200))
wisp = np.zeros_like(on)
for w in WISPS:
    wisp[w] = (on & (lo > 150))[w]
halo = np.zeros_like(on)
halo[28:44, 46:50] = True
halo[28:36, 70:77] = True                       # paper glow under the corona
crumb |= halo & on & (lo > 115)
crumb[34:43, 46:54] |= (on & (lo > 90) & (hi - lo > 40) & (rgb[..., 0] - rgb[..., 1] > 40))[34:43, 46:54]
on &= ~(crumb & ~wisp)
# fire seen through white: take the white out again
bleached = on & edge & ~bone & ~wisp & (lo > 90) & (hi - lo > 40)
k = ((255 - lo) / 232)[..., None]
own = np.clip((rgb - 255 * (1 - k)) / np.maximum(k, .05), 0, 255)
rgb[bleached] = own[bleached]
# pale tips of horns and thorns: down to the picture's bone grey
tip = on & edge & ~bone & ~wisp & ~bleached & (lo > 120)
rgb[tip] *= (112 / rgb[tip].mean(-1))[:, None]
# the wrists' fire: the ramp of the flame on the tail, hot below and dark red above
for w in WISPS:
    ys, xs = np.where(wisp[w])
    if len(ys):
        t = (ys - ys.min()) / max(1, np.ptp(ys))
        ramp = np.array([[84, 22, 28], [140, 34, 26], [204, 62, 24]], float)
        rgb[w][ys, xs] = ramp[np.minimum((t * 3).astype(int), 2)]
for x, y in [(49, 38), (50, 38), (51, 38), (52, 39), (52, 42), (72, 32)]:      # last crumbs beside the jaw and under the corona
    on[y, x] = False
lab, n = nd.label(on, eight)
size = np.bincount(lab.ravel())
for i in range(1, n + 1):
    if size[i] < 3:
        on[lab == i] = False
# palette: k-means where dark tones count as the eye sees them
px = rgb[on]
sp = lambda c: np.stack([(c / 255) ** .6 @ [.3, .59, .11] * 1.4, ((c / 255) ** .6)[..., 0] - ((c / 255) ** .6)[..., 1], ((c / 255) ** .6)[..., 1] - ((c / 255) ** .6)[..., 2]], -1)
rng = np.random.default_rng(3)
uniq = np.unique(px, axis=0)
seeds = [sp(uniq)[0]]
for _ in range(N - 1):                          # farthest point: rare bright tones keep a place
    d = np.min([((sp(uniq) - s) ** 2).sum(-1) for s in seeds], 0)
    seeds.append(sp(uniq)[d.argmax()])
_, tag = kmeans2(sp(px), np.array(seeds), iter=30, minit='matrix', missing='warn')
pal = np.array([np.median(px[tag == i], 0) if (tag == i).any() else (0, 0, 0) for i in range(N)]).round()
out = np.zeros((128, 128, 4), np.uint8)
out[on, :3] = pal[tag]
out[on, 3] = 255
x, y = CROP
out = out[y:y + 124, x:x + 124]
assert out[..., 3].astype(bool).sum() == on.sum()
Image.fromarray(out).save(OUT)
ys, xs = np.where(out[..., 3])
print('124 x 124, figure', np.ptp(xs) + 1, 'x', np.ptp(ys) + 1, 'colours', len(np.unique(out[out[..., 3] > 0][:, :3], axis=0)), 'pieces', n)
