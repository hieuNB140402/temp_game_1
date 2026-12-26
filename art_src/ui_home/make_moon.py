"""The eclipse over Home, behind the broken vault and the clouds of bg_home.png, and its light on them: a patch of that background painted again.
<venv python> -I art_src/ui_home/make_moon.py <bg_home.png> <out png> [black|blood]      (numpy, scipy, Pillow)
HomeScenery lays it over the background at AT, at the background's own scale; its alpha is how much of it the drifting mist may cover."""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label

PX = 4
AT, SIZE = (440, 280), (420, 520)           # the patch, in the background's points
MX, MY, R = 654.0, 556.0, 78.0              # the moon
bg = np.array(Image.open(sys.argv[1]).convert("RGB").resize((270, 480), 0)).astype(float)   # stored at its own pixels since Task 20.154
lum = bg @ [.3, .59, .11]
h, w = lum.shape
X, Y = np.meshgrid(np.arange(w) * PX + 2, np.arange(h) * PX + 2)


def noise(seed, cell):
    g = np.random.default_rng(seed).random((300, 300)); a, b = X / cell, Y / cell
    i, j = a.astype(int), b.astype(int); u, v = a - i, b - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v


# the sky: the bright field around the moon that is not cut by a dark edge of the ruin
marks, _ = label(gaussian_filter(lum, .6) > 47); sky = marks == marks[int(MY) // PX, int(MX) // PX]
sky = gaussian_filter(sky.astype(float), 1.0) > .5
cloud = np.clip((gaussian_filter(lum, .8) - 72) / 45, 0, 1)
dx, dy = (X - MX) / R, (Y - MY) / R; d = np.hypot(dx, dy)

KIND = sys.argv[3] if len(sys.argv) > 3 else "black"
hexes = lambda t: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in t.split()], float)
ang = np.arctan2(dy, dx); ray = np.random.default_rng(31).random(64)
def around(n, at):      # smooth noise around the disc
    q = (ang / (2 * np.pi) + .5) * n + at; i = np.floor(q).astype(int); u = q - i; u = u * u * (3 - 2 * u)
    return ray[i % n] * (1 - u) + ray[(i + 1) % n] * u


side = .5 + .5 * np.cos(ang - .75)                                # the light breaks out at the lower right, and is a thread at the upper left
reach = .10 + (.10 + .24 * side) * (.35 * around(24, 0) + .65 * around(10, 0)) + .10 * side
if KIND == "black":     # the Black Eclipse: a dead disc, a thin ring of light and what flares behind it
    face = hexes("07090d 0b0e13")[(noise(22, 26) > .6).astype(int)]
    RING, TINT, FAR = hexes("8fa0a8 c4c6b8 eae4c8 fffbe6"), np.array([1.02, 1.0, .92]), .75
else:                   # the blood moon: in the shadow, a rim of light at its lower right
    lit = dx * .62 + dy * .78; f = .30 + .16 * (noise(22, 20) - .5) + .22 * np.clip(lit + .3, 0, 1) + .9 * np.clip((lit + .55 * (d - 1) - .42) * 2.2, 0, 1) * (d > .55)
    f -= .10 * (np.hypot(dx + .2, dy + .25) < .35)
    face = hexes("1c0c0e 34120f 541c15 78291b a0432a cc7a4c f0c896")[np.clip(np.floor(f * 6.4), 0, 6).astype(int)]
    RING, TINT, FAR = hexes("6a3a30 96503a c47c56 eec092"), np.array([1.22, .92, .80]), .55
out = bg.copy()
lit = np.clip(1 - (d - 1) / 2.4, 0, 1) ** 2.4; glow = np.round(lit * 9) / 9
out = out * (1 + glow[..., None] * np.where(sky, FAR, .85)[..., None] * TINT)
if KIND != "black": out = np.where((sky & (glow > 0))[..., None], out * (1 - glow[..., None] * .3) + out.mean(axis=-1, keepdims=True) * np.array([1.12, .82, .74]) * glow[..., None] * .3, out)
level = np.clip(1 - (d - 1) / reach, 0, 1) ** 1.3 * (1 - .35 * cloud); level *= .42 + .58 * side ** .8; level = np.where(d < 1 + 1.3 * PX / R, np.maximum(level, .30 + .70 * side ** 1.5 * (.7 + .3 * around(16, 0))), level)
k = np.ceil(level * 4).astype(int); on = (d >= 1) & sky & (k > 0)
mix = np.array([0, .34, .58, .80, 1.0])[k][..., None]; col = RING[np.clip(k - 1, 0, 3)]
out = np.where(on[..., None], out * (1 - mix) + col * mix, out)
disc = (d < 1) & sky
bank = np.exp(-((dy - .50 - .10 * np.sin(dx * 2.6 + .8)) / (.10 + .10 * noise(23, 34))) ** 2) * np.clip(1.15 - np.abs(dx + .25) * .8, 0, 1)
veil = np.round(.62 * bank * 5) / 5     # a bank of cloud across it
out[disc] = (face * (1 - veil[..., None]) + out * veil[..., None])[disc]
rim = ~sky & (gaussian_filter(sky.astype(float), 1.0) > .16) & (d < 1.9)      # the edge of the ruin that looks at it
out[rim] = out[rim] * 1.2 + np.array([26, 30, 32]) * TINT * np.clip(1.9 - d, 0, 1)[rim][:, None]
a = np.where(glow > 0, 255, 0); a[disc] = 254
im = Image.fromarray(np.dstack([np.clip(out, 0, 255), a]).astype(np.uint8), "RGBA")
x0, y0 = AT[0] // PX, AT[1] // PX; im = im.crop((x0, y0, x0 + SIZE[0] // PX, y0 + SIZE[1] // PX)); im.save(sys.argv[2], optimize=True)
print("sky", int(sky.sum()), "disc seen", round(disc.sum() / (d < 1).sum(), 2), im.size)
