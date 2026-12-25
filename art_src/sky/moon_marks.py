"""The marks of the moon's cycle under the Hollow Eclipse (SkyHud): python3 -I art_src/sky/moon_marks.py assets/sprites/vfx/sky/moon_marks.png
Four phases (as moon_0..3.png: half gone, a sickle, dead, full) in two rows, 15 x 15 cells each at the battle's pixel: a small one set in iron, waiting its turn,
and the one that is now, larger, with thorns and the light of its phase."""
import sys
import numpy as np
from PIL import Image
N = 15; yy, xx = np.mgrid[0:N, 0:N] - (N - 1) / 2; r = np.hypot(xx, yy); INK = (12, 9, 18)
MOON = [(120, 114, 146), (190, 184, 208), (240, 236, 248)]; SHADE = (30, 25, 52); SHADE2 = (18, 14, 32)
RIM = [((104, 96, 130), (186, 176, 214)), ((104, 96, 130), (186, 176, 214)), ((110, 26, 74), (214, 66, 138)), ((150, 144, 178), (255, 252, 255))]
sheet = np.zeros((N * 2, N * 4, 4), np.uint8)
for k in range(4):
    for on in (0, 1):
        a = np.zeros((N, N, 4), np.uint8); R = 4.6 if on else 3.4
        def put(m, c): a[m] = (*c, 255)
        dark, light = RIM[k]
        if on:                                                                     # thorns at the four quarters
            for u, v in ((xx, yy), (yy, xx)): put((np.abs(u) <= 1 - (np.abs(v) - 5) / 2.2) & (np.abs(v) > 4) & (np.abs(v) < 7.5), light); put((np.abs(u) < 0.5) & (np.abs(v) > 4) & (np.abs(v) < 7.5), light)
        put(r < R + 1.15, dark if on else (52, 48, 66)); put(r < R, MOON[1])
        put((r < R) & (xx + yy < -R * 0.55), MOON[2]); put((r < R) & (xx + yy > R * 0.75), MOON[0])
        if k < 3:
            cut = {0: 3.2, 1: 1.5, 2: 0.0}[k] * R / 4.6; sh = (np.hypot(xx - cut, yy) < R + 0.35) & (r < R) if k < 2 else r < R; put(sh, SHADE if k < 2 else INK); put(sh & (xx > 1), SHADE2 if k < 2 else (34, 12, 34))
        else:
            for u, v in ((-1.5, 0), (1, 2), (1.5, -1.5)): put((np.hypot(xx - u, yy - v) < 0.7) & (r < R - 1), MOON[0])
        if on: ring = (r >= R) & (r < R + 1.15) & (xx + yy < 0); put(ring, light)
        m = a[..., 3] > 0; g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; put(g & ~m, INK)
        if not on: a[..., :3] = (a[..., :3] * 0.72).astype(np.uint8)
        sheet[on * N:(on + 1) * N, k * N:(k + 1) * N] = a
Image.fromarray(sheet).save(sys.argv[1])
