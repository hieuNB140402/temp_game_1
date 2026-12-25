"""The picture behind the splash screen: the ruins of chapter 5 as black shapes under a night sky, lit from behind by the Black Eclipse (EclipseRing draws the disc and its fire).
<venv python> -I art_src/ui_splash/make_splash.py assets/sprites/backgrounds/bg_ch5_sky.png assets/sprites/ui/splash.png      (numpy, scipy, Pillow)
270 x 600 art pixels at 4 pt: a 9:16 screen shows the middle 480 rows, 9:20 all of them. SUN is where the eclipse stands (Splash.SUN)."""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_erosion, binary_fill_holes, binary_opening, gaussian_filter, label

W, H = 270, 600
SUN, R = (135, 212), 58
src = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(float)
lum = src @ [.3, .59, .11]
Y, X = np.mgrid[0:H, 0:W].astype(float)
rng = np.random.default_rng(5)


def noise(cx, cy, x=X, y=Y):
    g = rng.random((160, 160)); a, b = np.abs(x / cx) % 158, np.abs(y / cy) % 158
    i, j = a.astype(int), b.astype(int); u, v = a - i, b - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v


def fbm(cx, cy, x=X, y=Y): return sum(noise(cx / 2 ** o, cy / 2 ** o, x, y) * .5 ** (o + 1) for o in range(5)) / .97


d = np.hypot(X - SUN[0], Y - SUN[1])
# clouds: long banks, torn by a warp, bent a little around the eclipse
wx, wy = fbm(90, 60) * 70, fbm(80, 50) * 46
cl = fbm(84, 30, X + wx + 300, Y + wy + 200)
cl = np.clip((cl - .34) / .36, 0, 1)
near = np.exp(-(np.maximum(d - R, 0) / 74) ** 1.25)              # light behind them
dusk = np.exp(-((Y - 486) / 74) ** 2)                            # a dull glow on the horizon, for the ruins to stand against
lev = .07 + .16 * cl + near * (.16 + .62 * cl ** 1.5) + dusk * (.26 + .26 * cl)
lev *= np.clip(1.15 - np.abs(X - W / 2) / W * .55, 0, 1)
lev *= np.where(Y < 90, .55 + .45 * Y / 90, 1)
hexes = lambda t: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in t.split()], float)
SKY = hexes("0a090d 0f0c11 151015 1d131a 29171b 3a1c1b 52241b 70301b 93421f b85c29 d98440")


def tone(v, ramp, soft=.35):    # flat tones, their borders broken by a coarse dither
    v = np.clip(v, 0, .999) * (len(ramp) - 1)
    b = np.array([[0, 2], [3, 1]])[Y.astype(int)[:v.shape[0]] % 2, X.astype(int)[:v.shape[0]] % 2] / 4 - .375
    return ramp[np.clip(np.round(v + b * soft), 0, len(ramp) - 1).astype(int)]


out = tone(gaussian_filter(lev, .5) * .92, SKY)

# the ruins: everything dark that stands on the ground of the picture
TOP, BOT, AT = 60, 236, 338                                    # its rows, and where row TOP goes
crop, cl2 = lum[TOP:BOT], gaussian_filter(lum, .6)
rows = np.arange(TOP, BOT)[:, None]
busy = gaussian_filter(np.abs(lum - gaussian_filter(lum, 1.6)), 1.7)      # masonry is full of fine lines, clouds are not
solid = (busy > 6.2) | (cl2 < 50)
solid[:TOP + 6] = False
solid = binary_fill_holes(binary_closing(solid, iterations=2)) & ((lum < 150) | (busy > 9))
solid = binary_opening(solid, iterations=1) | (solid & (cl2 < 44))
solid[232:] = True
marks, n = label(solid)
ruin = marks == marks[BOT - 1, 135]
band = ruin & ~binary_erosion(ruin, iterations=9, border_value=1)          # its edge is too fat: what is as bright as the sky there goes
band[172:] = False
ruin &= ~(band & (lum > np.interp(np.arange(480), [60, 120, 170, 225], [46, 60, 84, 100])[:, None]))
marks, n = label(ruin)
ruin = (marks == marks[BOT - 1, 135])[TOP:BOT]
print("ruin %.2f" % ruin.mean())
Image.fromarray((ruin * 255).astype(np.uint8)).save(sys.argv[2].replace(".png", "_mask.png")) if len(sys.argv) > 3 else None
STONE = hexes("050508 09080c 0d0b10 131016 1b151b 271b1f 3a2521 553224")
y0 = AT
sub = out[y0:y0 + BOT - TOP]
lit = np.clip((crop - 14) / 74, 0, 1) ** .9
up = np.clip(1 - (rows - TOP) / 150, .25, 1)                   # the tops catch more of the light
face = tone(lit * (.45 + .5 * up), STONE)
edge = ruin & ~np.roll(ruin, 1, 0)                             # a thin burning edge towards the eclipse
glow = np.exp(-np.abs(X[y0:y0 + BOT - TOP] - W / 2) / 95) * (.35 + .65 * up)
sub[ruin] = face[ruin]
rim = edge & (glow > .22)
sub[rim] = tone(np.clip(.35 + glow * .62, 0, 1), SKY)[rim]
# mist at their feet, then the dark the bar lies on
foot = y0 + BOT - TOP
m = fbm(70, 18, X + wx, Y) * np.exp(-((Y - (foot - 34)) / 30) ** 2)
mist = np.clip((m - .30) / .3, 0, 1)
q = np.round(mist * 5) / 5 * .55
out = out * (1 - q[..., None]) + np.array([46, 27, 26.]) * q[..., None]
dark = np.clip((Y - (foot - 46)) / 60, 0, 1) + (tone(np.zeros((H, W)), SKY)[..., 0] * 0)
dark = np.round(np.clip(dark + (fbm(40, 14) - .5) * .35 * (dark > 0) * (dark < 1), 0, 1) * 9) / 9
out = out * (1 - dark[..., None]) + np.array([10, 9, 13.]) * dark[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).quantize(64, dither=0).convert("RGB").save(sys.argv[2], optimize=True)
