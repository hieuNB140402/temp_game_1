"""The owner's battle backgrounds (2026-12-24, bg_ch2..5.png, 1080x1920 on a 4 px grid) into the game: one texel a block each (270x480, half a MB of video memory instead of 8; drawn nearest), and for chapters 4 and 5 a second
picture without the painted moon / sun (the game draws a live one over the fighters, SkyHud): the disc is filled from the sky around it, on the same
grid and colours.   <venv python> -I make_bg.py <folder with the owner's files> <project>"""
import sys
import numpy as np
from PIL import Image
SRC, PROJ = sys.argv[1:3]; OUT = PROJ + '/assets/sprites/backgrounds/'; G = 4
DISC = {4: (172.5, 57.5, 21), 5: (172.5, 56, 17)}   # centre x, y and radius to remove, in blocks

for n in (2, 3, 4, 5): Image.open(SRC + '/bg_ch%d.png' % n).convert('RGB').resize((1080 // G, 1920 // G), Image.NEAREST).save(OUT + 'bg_ch%d.png' % n, optimize=True)
for n, (cx, cy, r) in DISC.items():
    a = np.array(Image.open(SRC + '/bg_ch%d.png' % n).convert('RGB'))[::G, ::G].astype(float)
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    pal = np.unique(a.reshape(-1, 3), axis=0); f = a.copy(); f[m] = a[(~m) & ((xx - cx) ** 2 + (yy - cy) ** 2 <= (r + 3) ** 2)].mean(0)
    for _ in range(3000):
        s = (np.roll(f, 1, 0) + np.roll(f, -1, 0) + np.roll(f, 1, 1) + np.roll(f, -1, 1)) / 4; f[m] = s[m]
    rng = np.random.default_rng(n); t = np.zeros((h, w))   # soft clouds in the hole: smooth noise in flat streaks
    for sx, sy, k in ((9, 4, 13.0), (4, 2, 7.0)):
        q = rng.normal(size=(h // sy + 2, w // sx + 2)); t += k * np.array(Image.fromarray(q.astype('f4')).resize((w, h), Image.BICUBIC))
    edge = np.clip((r - np.hypot(xx - cx, yy - cy)) / 5, 0, 1); f[m] += (t * edge)[m][:, None] - (46 * edge[m][:, None] if n == 5 else 0)   # chapter 5: cloud, not a pale sun
    d = ((f[m][:, None, :] - pal[None]) ** 2).sum(-1); a[m] = pal[d.argmin(1)]
    Image.fromarray(a.astype('uint8')).save(OUT + 'bg_ch%d_sky.png' % n, optimize=True)
