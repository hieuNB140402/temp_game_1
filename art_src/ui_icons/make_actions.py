"""The pictures on PARRY and DODGE, 64 x 64, the same for every hero. PARRY is a solar eclipse: the black sun that takes the blow, its corona, the diamond ring where the light
breaks out again. DODGE is a lunar eclipse: the moon slips into the shadow and turns copper, its phases left behind it.
Usage: <venv python> -I make_actions.py <source64> <out folder>      (writes act_parry.png and act_dodge.png, and the bodies alone as act_*_plain.png)"""
import sys
import numpy as np
from PIL import Image
SRC, OUT = sys.argv[1:3]
S = 64
yy, xx = np.mgrid[0:S, 0:S].astype(float) + .5
hexs = lambda *h: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in h], float)
GOLD = hexs("3a1408", "7a2c0c", "c05a14", "f0941e", "ffc84a", "fff0a8", "fffdf0")
COPPER = hexs("240a14", "42101a", "6e1a1e", "9c2c24", "c84a30", "ea7a48")
SILVER = hexs("4a7090", "82aecb", "b4dcee", "e2f6fc", "ffffff")


def noise(seed, n):
    r = np.random.default_rng(seed); g = r.random((n + 1, n + 1))
    u, v = xx / S * n, yy / S * n; i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j; fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
    return (g[j, i] * (1 - fu) + g[j, i + 1] * fu) * (1 - fv) + (g[j + 1, i] * (1 - fu) + g[j + 1, i + 1] * fu) * fv


def pick(ramp, v): return ramp[np.clip((v * len(ramp)).astype(int), 0, len(ramp) - 1)]


def lay(im, mask, rgb): im[mask, :3] = rgb[mask] if np.ndim(rgb) == 3 else rgb; im[mask, 3] = 255


def outline(im, col=(12, 8, 12)):
    o = im[..., 3] > 0; p = np.pad(o, 1); ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~o; im[ring] = (*col, 255)


def star(im, cx, cy, long, ramp=GOLD):
    dx, dy = np.abs(xx - cx), np.abs(yy - cy); d = np.hypot(dx, dy)
    v = np.maximum.reduce([1.25 - d / (long * .42), np.clip(1 - dx / long, 0, 1) * np.clip(1.6 - dy / 1.6, 0, 1.6), np.clip(1 - dy / long, 0, 1) * np.clip(1.6 - dx / 1.6, 0, 1.6)])
    m = v > .16; lay(im, m, pick(ramp[2:], np.clip(v, 0, .999)))


def save(im, name): Image.fromarray(im.astype(np.uint8), "RGBA").save(f"{OUT}/{name}.png")


def sun(cx, cy, r0, reach):
    im = np.zeros((S, S, 4)); d = np.hypot(xx - cx, yy - cy); t = np.arctan2(yy - cy, xx - cx)
    rays = np.full_like(t, .30)   # long streamers and short ones between, each a spike
    for at, long, wide in ((-.80, 1.0, .20), (2.35, 1.0, .20), (.72, .78, .17), (-2.42, .78, .17), (0, .62, .15), (3.1416, .62, .15), (1.5708, .66, .15), (-1.5708, .66, .15),
                           (.36, .46, .10), (-.40, .48, .10), (1.15, .46, .10), (1.95, .48, .10), (2.75, .46, .10), (-2.80, .46, .10), (-1.98, .48, .10), (-1.20, .46, .10)):
        off = np.abs((t - at + np.pi) % (2 * np.pi) - np.pi); rays = np.maximum(rays, .30 + (long - .30) * np.clip(1 - off / wide, 0, 1) ** 1.25)
    v = 1 - (d - r0) / (reach * rays)
    lay(im, (v > .06) & (d >= r0), pick(GOLD[1:], np.clip(v, 0, .999) ** 1.15))
    disc = d < r0
    lay(im, disc, hexs("0a070c")[0])
    lay(im, disc & (d > r0 - 5) & (np.hypot(xx - cx + 3, yy - cy + 3) > r0 - 1), hexs("2a1420")[0])    # the dark body has a side
    lay(im, disc & (np.abs(noise(4, 9) - .5) < .035) & (d < r0 - 3), hexs("221019")[0])
    lay(im, np.abs(d - r0) < .75, hexs("fff6c8")[0])   # the limb
    return im


def parry():
    im = sun(32, 32, 15.5, 25); star(im, 43, 21, 13); outline(im); save(im, "act_parry_plain")
    im = sun(32, 32, 16.5, 24)   # the one in the game: a blade across the black sun, the light breaks out where it was struck
    sw = Image.open(SRC + "/12_sword.png").convert("RGBA"); a = np.asarray(sw).astype(float); m = a[..., 3] > 127
    p = np.pad(m, 1); ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m; im[ring] = (10, 6, 10, 255)
    im[m] = np.concatenate([np.clip(a[m][:, :3] * 1.2 + 12, 0, 255), np.full((m.sum(), 1), 255.)], 1)
    star(im, 39, 25, 13); outline(im); save(im, "act_parry")


def ball(im, cx, cy, r, shade_dx, shade_dy, shade_r, craters=True):
    d = np.hypot(xx - cx, yy - cy); on = d < r
    z = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)); lit = np.clip(.28 + .72 * (z * .62 - (xx - cx) / r * .34 - (yy - cy) / r * .42), 0, 1)
    seas = np.where(noise(11, 5) > .56, -.17, 0) + (noise(3, 14) - .5) * .16
    for x, y, q in ((-.35, .38, .20), (.30, -.42, .15), (.42, .30, .23), (-.12, -.12, .12), (-.55, -.18, .11), (.05, .68, .12)) if craters else ():
        c = np.hypot(xx - cx - x * r, yy - cy - y * r) / (q * r); seas = seas + np.where(c < .8, -.16, 0) + np.where((c >= .8) & (c < 1.1), .15 * np.sign((yy - cy - y * r) + (xx - cx - x * r) + .01), 0)
    s = np.hypot(xx - cx - shade_dx, yy - cy - shade_dy) - shade_r   # < 0: inside the earth's shadow
    lay(im, on, pick(COPPER, np.clip(lit + seas, 0, .999)))
    lay(im, on & (s > 0), pick(SILVER, np.clip(.30 + lit * .75 + seas, 0, .999)))
    lay(im, on & (s > -1.6) & (s <= 0), hexs("5ad0e0")[0])      # the thin blue-green edge a real one has
    lay(im, on & (s > -3.4) & (s <= -1.6), hexs("f08a50")[0])


def ghost(im, cx, cy, r, bite, col):
    d = np.hypot(xx - cx, yy - cy); m = (d < r) & (np.hypot(xx - cx + bite, yy - cy) > r - .5); lay(im, m, hexs(col)[0])


def dodge():
    im = np.zeros((S, S, 4)); ball(im, 32, 32, 27, 19, -16, 34)
    outline(im, (14, 10, 22)); save(im, "act_dodge_plain")
    im = np.zeros((S, S, 4))   # the one in the game: it slides aside, its phases still hanging where it was
    ghost(im, 47, 32, 14.5, 2.4, "3a7cab"); ghost(im, 39.5, 32, 18, 3.2, "6cb8dc"); ghost(im, 30.5, 32, 21, 4.2, "c4eefa")
    ball(im, 23, 32, 21, 14, -13, 26); outline(im, (14, 10, 22)); save(im, "act_dodge")


parry(); dodge()
