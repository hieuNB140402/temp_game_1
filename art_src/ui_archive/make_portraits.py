"""Brings the pictures of tools/rig/archive_portraits.gd (1400 px, the unit's feet at 700, 1200, rig size) to the art grid of each enemy.
Usage: <venv python> -I make_portraits.py <folder with the captures> <project folder>
One pixel of the result is one pixel of the owner's art; the game shows it larger with hard pixels."""
import sys
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2] + "/assets/sprites/ui/archive/"
CELL = {"enemy_gargoyle": 6, "enemy_spearman": 6, "enemy_kobold_mage": 6, "enemy_eclipsed_knight": 4, "enemy_sunpiercer": 4, "enemy_bloodmail": 6, "enemy_gravelayer": 6, "enemy_lantern_warlock": 6, "enemy_eclipse_cantor": 6, "enemy_skullbeak": 4, "enemy_malvok": 4, "enemy_vaelor": 4, "enemy_veyrath": 4, "enemy_azkarn": 4, "enemy_auremont": 4}
for name, g in CELL.items():
    a = np.asarray(Image.open("%s/%s.png" % (SRC, name)).convert("RGBA"))
    best = None
    for oy in range(g):          # the offset at which the cells are flattest is the grid
        for ox in range(g):
            b = a[oy:, ox:]
            h, w = b.shape[0] // g, b.shape[1] // g
            c = b[: h * g, : w * g].reshape(h, g, w, g, 4).astype(np.float32)
            v = c.var(axis=(1, 3)).sum()
            if best is None or v < best[0]:
                best = (v, c)
    c = best[1]
    q = c[:, g // 2, :, g // 2].astype(np.uint8)
    q[q[..., 3] < 128] = 0
    q[q[..., 3] >= 128, 3] = 255
    ys, xs = np.nonzero(q[..., 3])
    im = Image.fromarray(q[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1], "RGBA")
    im.save(OUT + name + ".png", optimize=True)
    print(name, im.size)
