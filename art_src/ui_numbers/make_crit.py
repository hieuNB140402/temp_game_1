"""The burst behind a critical number (DamageNumber.gd): a jagged star of dark with a burning rim that is torn open from inside, and embers thrown off its points.
  <venv python with numpy> -I art_src/ui_numbers/make_crit.py assets/sprites/ui/numbers/crit.png [preview.png]
FRAMES cells in a row, W x H each, the number's middle at the middle of the cell; the game shows one every 1/30 s."""
import sys
import numpy as np
from PIL import Image

W, H, FRAMES = 90, 64, 12
rng = np.random.default_rng(33)
CX, CY = W/2, H/2
yy, xx = np.mgrid[0:H, 0:W]; dx, dy = xx+.5-CX, yy+.5-CY
ang, rad = np.arctan2(dy, dx), np.hypot(dx, dy)
SPIKES = [(a + rng.uniform(-.13, .13), l, w) for a, l, w in zip(np.linspace(-np.pi, np.pi, 13, endpoint=False), [50,27,38,24,46,30,25,52,28,40,26,44,29], rng.uniform(.12, .2, 13))]
noise = rng.random((H//3+2, W//3+2)); noise = np.kron(noise, np.ones((3, 3)))[:H, :W]*.6 + rng.random((H, W))*.4
EMBERS = [(SPIKES[i % 13][0] + rng.uniform(-.2, .2), rng.uniform(27, 41), rng.integers(1, 3), rng.uniform(.5, 1)) for i in range(22)]
INK, DEEP, RED, FIRE, GOLD, WHITE = (18,6,12), (86,10,20), (186,32,24), (255,112,30), (255,204,92), (255,250,226)


def star(k):
    """The edge of the star at size k (1 = full), as a radius for every pixel's angle."""
    body = 1/np.sqrt((np.cos(ang)/25)**2 + (np.sin(ang)/14.5)**2)   # as wide as a number of three digits
    r = body.copy()
    for a, l, w in SPIKES:
        d = np.abs((ang - a + np.pi) % (2*np.pi) - np.pi); r = np.maximum(r, body + (l-18)*.5*np.clip(1 - d/w, 0, 1)**1.3)
    return r*k


def frame(i):
    im = np.zeros((H, W, 4), np.uint8); put = lambda m, c: im.__setitem__(m, (*c, 255))
    if i == 0:
        put(rad < star(.62), GOLD); put(rad < star(.62) - 1.8, WHITE); return im
    k = [0, .98, 1.06, 1.09, 1.1, 1.11, 1.11, 1.12, 1.12, 1.13, 1.13, 1.14][i]
    e = star(k) - rad; inside = e > 0
    hole = np.clip((i-3)/8, 0, 1)                          # torn open from the middle, the points last
    keep = inside & (noise + rad/50 > hole*1.9)
    put(keep, INK); put(keep & (e < 5.6), DEEP); put(keep & (e < 3.6), RED); put(keep & (e < 2.3), FIRE); put(keep & (e < 1.1) & (i < 6), GOLD)
    if i == 1: put(inside & (e > 5) & (rad < star(.72)), WHITE)
    torn = keep & ~(np.roll(keep, 1, 0) & np.roll(keep, -1, 0) & np.roll(keep, 1, 1) & np.roll(keep, -1, 1)) & (e > 3)
    put(torn, FIRE if i < 8 else RED)
    for a, far, s, v in EMBERS:                            # thrown off, slowing, then falling a little
        t = i/(FRAMES-1); q = 13 + (far*1.05-13)*(1-(1-t)**2.4); x = CX + np.cos(a)*q*1.02; y = CY + np.sin(a)*q*.8 + 7*t*t
        if t > .55 + .45*v: continue
        c = GOLD if t < .3 else (FIRE if t < .65 else RED); n = int(s) if t < .5 else 1
        x, y = int(x), int(y)
        if 0 <= x < W-n and 0 <= y < H-n: im[y:y+n, x:x+n] = (*c, 255)
    return im


sheet = np.concatenate([frame(i) for i in range(FRAMES)], 1); im = Image.fromarray(sheet); im.save(sys.argv[1]); print(im.size)
if len(sys.argv) > 2:
    p = Image.new('RGBA', (W*6*3, H*2*3), (74, 84, 90, 255))
    for i in range(FRAMES): c = Image.fromarray(frame(i)).resize((W*3, H*3), 0); p.alpha_composite(c, ((i % 6)*W*3, (i//6)*H*3))
    p.save(sys.argv[2])
