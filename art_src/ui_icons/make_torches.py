"""The Torch, what a run of the campaign costs (PLAN Task 20.181): an iron claw that grips burning coals, made of solid shapes (signed distances), lit, then brought
down to flat tones. The owner picked it out of three (2026-12-26) and wants it the same on both sides and whole inside every frame and button.
  <python with numpy, scipy, Pillow> -I make_torches.py <project>
writes assets/sprites/ui/torch/{lit,spent}.png (96 x 144, for the board) and {lit,spent}_s.png (a short handle, cut to the figure, for chips and buttons)."""
import sys, os
import numpy as np
from scipy import ndimage as nd
from PIL import Image
W, H = 96, 144
S = 0.05                       # one pixel in model units: the picture is 4.8 x 7.2
TILT = 0.30                    # seen a little from above
def ramp(*h): return np.array([[int(c[i:i+2], 16) for i in (0, 2, 4)] for c in h], float)
MAT = {'iron': ramp('08080c', '14151b', '22242d', '343742', '4b4f5c', '6b707e', '979ba6', 'c9ccd2'),
       'wood': ramp('0c0707', '1a0f0d', '2b1912', '40261a', '573524', '714931', '8e6242', 'ab8059'),
       'cord': ramp('0d0909', '1d1512', '33251c', '4c382a', '68503b', '866a4e', 'a58865', 'c4a981'),
       'coal': ramp('060506', '0f0c0d', '1a1617', '272122', '362e2e', '483e3c', '5e524e', '7a6c66')}
NAMES = list(MAT)
HOT = ramp('4a0f10', '7a1914', 'b13117', 'dd5a1c', 'f58a2b', 'ffb84a', 'ffe08a', 'fff6d0')

def ln(v): return np.sqrt((v ** 2).sum(-1))
def cap(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); d = b - a
    t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return ln(p - a - t[..., None] * d) - (ra + (rb - ra) * t)
def curve(p, pts, radii):
    return np.min([cap(p, a, b, r, q) for a, b, r, q in zip(pts, pts[1:], radii, radii[1:])], 0)
def ring(p, y, R, r, tall=1.0):
    q = np.hypot(p[..., 0], p[..., 2]) - R; return np.hypot(q, (p[..., 1] - y) / tall) * (1 if tall <= 1 else 1) - r
def tube(p, y0, y1, r0, r1):
    t = np.clip((p[..., 1] - y0) / (y1 - y0), 0, 1); r = np.hypot(p[..., 0], p[..., 2]) - (r0 + (r1 - r0) * t)
    return np.maximum(r, np.maximum(y0 - p[..., 1], p[..., 1] - y1))
def turn(a, r, y): return (np.sin(a) * r, y, np.cos(a) * r)
def wob(p, f, s=0.0): return np.sin(p[..., 0] * f + s) * np.sin(p[..., 1] * f * 1.13 + s * 2.1) * np.sin(p[..., 2] * f * 0.91 + s * 0.7)

def shaft(p, top, foot):
    a = np.arctan2(p[..., 0], p[..., 2])
    d = tube(p, foot, top, 0.235, 0.33) + 0.022 * np.abs(np.sin(a * 4)) + 0.014 * np.sin(p[..., 1] * 3 + a * 11) + 0.02 * wob(p, 5.5)
    return d * 0.8
def grip(p, y0, y1, r):
    """Leather wound round the shaft."""
    a = np.arctan2(p[..., 0], p[..., 2]); u = (p[..., 1] * 5.2 + a / (2 * np.pi)) % 1.0
    return tube(p, y0, y1, r, r + 0.03) - 0.05 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) + 0.02
def coals(p, y, R, n=15, seed=3):
    g = np.random.default_rng(seed); out = np.full(p.shape[:-1], 9.0)
    for i in range(n):
        a, r = g.uniform(0, 6.28), R * np.sqrt(g.uniform(0, 1)); c = np.array([np.sin(a) * r, y + 0.30 * (1 - (r / R) ** 2) + g.uniform(-.1, .1), np.cos(a) * r])
        q = np.abs(p - c) @ (np.linalg.qr(g.normal(size=(3, 3)))[0] * 1.0)
        out = np.minimum(out, np.max(np.abs((p - c) @ np.linalg.qr(g.normal(size=(3, 3)))[0]) * [1.0, 1.25, 0.95], -1) - g.uniform(.2, .32))
    return out * 0.85

def claw(p):
    """An iron claw grips the coals."""
    iron = [ring(p, .0, .36, .10), ring(p, -.16, .33, .07), ring(p, -1.55, .33, .055), ring(p, -2.75, .29, .055), ring(p, -3.2, .27, .07), ln(p - [0, -3.45, 0]) - .25, cap(p, (0, -3.6, 0), (0, -3.85, 0), .10, .02)]
    for i in range(5):
        a = i * 2 * np.pi / 5 + np.pi / 5              # the same on the left and on the right, the fifth behind the fire
        pts = [turn(a, .30, .0), turn(a, .78, .16), turn(a, 1.10, .56), turn(a, 1.14, 1.02), turn(a, .98, 1.42), turn(a, .66, 1.70)]
        iron.append(curve(p, pts, [.15, .125, .13, .10, .085, .008]))
        for q, r in ((1, .165), (2, .18), (3, .145)): iron.append(ln(p - np.array(pts[q])) - r)          # knuckles
        iron.append(cap(p, turn(a, 1.16, .56), turn(a, 1.42, .70), .07, .008))                             # spurs
        iron.append(curve(p, [turn(a + .628, .33, -.1), turn(a + .628, .43, -.5), turn(a + .628, .36, -.95)], [.09, .075, .012]))
    return {'iron': np.min(iron, 0), 'wood': shaft(p, -.1, -3.2), 'cord': grip(p, -2.68, -1.62, .30), 'coal': coals(p, .62, .66, 16, 8)}


def march(f, short):
    ys, xs = np.mgrid[0:H, 0:W]; u = (xs - W / 2 + .5) * S; v = -(ys - 80 + .5) * S
    c, s = np.cos(TILT), np.sin(TILT); up, back = np.array([0, c, -s]), np.array([0, s, c])
    o = u[..., None] * np.array([1., 0, 0]) + v[..., None] * up + 4.0 * back
    def g(q):
        y = q[..., 1]; return f(np.stack([q[..., 0], np.where(y < -.6, -.6 + (y + .6) * short, y), q[..., 2]], -1))     # the handle shorter than it is built
    d = np.zeros((H, W)); 
    for _ in range(70):
        D = np.min(list(g(o - d[..., None] * back).values()), 0); d += np.clip(D, -.05, .4) * .8; d = np.minimum(d, 8.5)
    p = o - d[..., None] * back; m = g(p); keys = list(m); V = np.array([m[k] for k in keys]); hit = V.min(0) < .02; mat = np.array([NAMES.index(k) for k in keys])[V.argmin(0)]
    e = .02; n = np.stack([np.min(list(g(p + e * np.eye(3)[i]).values()), 0) - np.min(list(g(p - e * np.eye(3)[i]).values()), 0) for i in range(3)], -1); n /= ln(n)[..., None] + 1e-9
    ao = np.zeros((H, W))
    for h in (.08, .2, .4): ao += np.clip(h - np.min(list(g(p + n * h).values()), 0), 0, 1) / h / 3
    return p, n, hit, mat, 1 - .75 * np.clip(ao, 0, 1), p, back

def noise(shape, cell, seed):
    g = np.random.default_rng(seed); z = nd.zoom(g.uniform(-1, 1, (shape[0] // cell[0] + 4, shape[1] // cell[1] + 4)), cell, order=3); return z[:shape[0], :shape[1]]
def fire(cx, foot, wide, tall, drift, seed):
    """The heat of a flame, 0 to 1: a body that narrows, torn into licks by a noise that grows with the height."""
    ys, xs = np.mgrid[0:H, 0:W].astype(float); t = (foot - ys) / tall
    def even(z, k=.80): m = -z[:, ::-1]; return z * (1 - k / 2) + m * k / 2                          # nearly the same on both sides
    warp = even(noise((H, W), (13, 9), seed)) * 8.0 * np.clip(t, 0, 1.2) + even(noise((H, W), (6, 5), seed + 1)) * 3.2 * np.clip(t * 1.6, 0, 1.2)
    x = (xs - cx - drift * np.clip(t, 0, 2) ** 1.3 + warp) / wide
    env = np.where(t < .22, .78 + 1.0 * np.clip(t, 0, 1), np.clip(1 - (t - .22) / .80, 0, 1) ** .80)
    h = 0
    for off, wd, top in ((0, .62, 1.0), (-.52, .44, .70), (.52, .44, .70), (-.24, .38, .85), (.24, .38, .85)):  # five tongues
        tt = t / top; e = np.where(tt < .25, .8 + .8 * np.clip(tt, 0, 1), np.clip(1 - (tt - .25) / .76, 0, 1) ** .78)
        h = np.maximum(h, 1 - np.abs(x - off * (1 - .35 * t)) / (wd * e + 1e-6))
    h = np.where(t < 1.03, h, 0) * np.clip((t + .16 - .10 * np.abs(noise((H, W), (40, 5), seed + 9))) / .16, 0, 1)      # rounded and torn at the foot
    return np.clip(h, 0, 1) ** 1.25 * np.clip(1.0 - .38 * t, .3, 1.0)

def render(lit, small=False):
    p, n, hit, mat, ao, q, back = march(claw, 2.6 if small else 1.30)
    key = np.array([-.62, .55, .56]); key /= np.sqrt(key @ key); half = key + back; half /= np.sqrt(half @ half)
    dif = np.clip(n @ key, 0, 1); spec = np.clip(n @ half, 0, 1) ** 22; edge = np.clip(-(n @ np.array([-.8, .1, .1])), 0, 1) * .16
    base = .12 + .55 * dif + edge
    tone = base * (.45 + .55 * ao) * 6.6
    iron, wood, cord, coal = (mat == i for i in range(4))
    tone += np.where(iron, spec * 3.0 + .55 * wob(q, 13, 2) - .25, 0)
    tone += np.where(wood, .75 * np.sin(np.arctan2(q[..., 0], q[..., 2]) * 13 + 1.6 * np.sin(q[..., 1] * 2.2)) + .5 * wob(q, 9), 0)
    tone += np.where(cord, .6 * np.sin(q[..., 1] * 34 + q[..., 0] * 22) * .8 + spec, 0)
    tone += np.where(coal, spec * 1.2, 0)
    im = np.zeros((H, W, 4)); idx = np.clip(np.round(tone), 1, 7).astype(int)
    for i, k in enumerate(NAMES): im[hit & (mat == i)] = np.append([0, 0, 0], 255); im[hit & (mat == i), :3] = MAT[k][idx[hit & (mat == i)]]
    src = np.array([0, 1.75, 0.35]); L = src - q; far = ln(L); L /= far[..., None]
    if lit:                                                                                # the fire lights what is under it
        w = np.clip((n * L).sum(-1) * .85 + .22, 0, 1) * np.clip(2.1 / (far + .35) - .42, 0, 1.4) * (.4 + .6 * ao)
        w = np.round(np.clip(w, 0, 1) * 5) / 5
        warm = HOT[np.clip(np.round(1.2 + w * 4.0 + (idx - 3) * .45), 0, 6).astype(int)]
        mix = np.where(hit, np.clip(w * 1.0, 0, .72), 0)[..., None]; im[..., :3] = im[..., :3] * (1 - mix) + warm * mix
    cr = np.abs(wob(q, 7, .6) + .5 * wob(q, 15, 1.7))                                      # cracks of ember
    hotmat = (mat == 3) & hit
    if lit:
        g = hotmat
        v = np.clip(6.6 - cr * 13 - np.clip(.9 - q[..., 1], 0, 1) * 1.2, 0, 7); im[g & (v > 1.2), :3] = HOT[v[g & (v > 1.2)].astype(int)]
    else:
        v = np.clip(3.4 - cr * 62, 0, 3); im[hotmat & (v > 1.0), :3] = HOT[v[hotmat & (v > 1.0)].astype(int)]
    a = hit; ink = nd.binary_dilation(a) & ~a; im[ink] = (9, 7, 10, 255)
    if lit:
        ux = (47.5, 69, 23 if small else 21, 52 if small else 57, 0, 33)
        h = fire(*ux); lev = np.floor(h * 8.3 + .35).astype(int); lev = np.clip(lev, 0, 8)
        depth = p @ back; front = hit & (depth > .42) & (mat == 0)      # the near side of the cage stands before the fire
        on = (lev > 0) & ~front; im[on, :3] = HOT[lev[on] - 1]; im[on, 3] = 255
        g = np.random.default_rng(ux[5])
        for _ in range(0 if small else 9):                                                                   # sparks
            x, y = int(ux[0] + ux[4] * .8 + g.normal() * 17), int(g.uniform(3, 46))
            if 1 < x < W - 2 and im[y, x, 3] == 0: im[y, x] = np.append(HOT[g.integers(2, 6)], 255); im[y + 1, x] = np.append(HOT[g.integers(1, 4)], 255) if g.uniform() < .5 else im[y + 1, x]
    return Image.fromarray(np.clip(im, 0, 255).astype('uint8'), 'RGBA')

if __name__ == '__main__':
    out = os.path.join(sys.argv[1], 'assets/sprites/ui/torch'); os.makedirs(out, exist_ok=True); box = None
    for on in (True, False):
        name = 'lit' if on else 'spent'; render(on).save(os.path.join(out, name + '.png')); im = render(on, True)
        if box is None: b = im.getbbox(); half = max(48 - b[0], b[2] - 48); box = (48 - half, b[1], 48 + half, b[3])     # both cut alike, the shaft in the middle
        im.crop(box).save(os.path.join(out, name + '_s.png')); print(name, box)
