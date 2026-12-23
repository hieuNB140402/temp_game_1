"""The fire in the Lantern Warlock's lantern, 60 fps, one cell = one art px: python -I lamp.py <full.png> <out dir>   (out: assets/sprites/vfx/enemy_lantern_warlock)
  lamp_fire  the flame behind the bars and the two tongues that leak out at its sides, in the picture's own blues (1.0 s loop; pivot = the rig point "lamp"). The bars stay
             in front: a cell of the lantern itself is never painted."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "rig" / "tools"))
import cut_parts  # noqa: E402
import fxkit as fk  # noqa: E402

RAMP = [(10, 70, 160, 255), (10, 108, 205, 255), (24, 156, 236, 255), (62, 200, 252, 255), (140, 236, 255, 255), (246, 255, 255, 255)]


def main() -> None:
    _, lab, parts = cut_parts.cut(Path(sys.argv[1])); bars = parts["lantern"][..., 3] > 0; frames = []; N = 60
    x0, x1, y0, y1 = 4, 27, 26, 50
    class F: pass
    for i in range(N):
        t = i / N * 2 * math.pi; a = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); step = i // 4                                   # it is drawn at 15 pictures a second, as pixel fire is
        T = step * 4 / N * 2 * math.pi
        def put(x, y, v):
            if v <= 0 or not (x0 <= x < x1 and y0 <= y < y1) or bars[y, x]: return
            a[y - y0, x - x0] = RAMP[min(5, int(v))]
        for x in range(12, 20):                                                                                                # inside: a body of fire on the bowl
            u = (x + 0.5 - 15.8 - 0.5 * math.sin(T + 0.8)) / 3.9; h = (1 - u * u) * 6.4 + 1.1 * math.sin(T * 2 + x * 1.7) + 0.8 * math.sin(T * 3 - x)
            for k in range(8):
                if k < h: put(x, 45 - k, 5.4 - abs(u) * 2.4 - k * 0.62 + 0.4 * math.sin(T * 2 + x + k))
        for side, bx, top in ((-1, 10, 11.0), (1, 21, 5.0)):                                                                   # the tongues outside
            h = top + 1.6 * math.sin(T * 2 + side) + 1.0 * math.sin(T * 3 + 1.4)
            for k in range(14):
                if k > h: break
                w = 1.6 * (1 - k / (h + 1)) + 0.5; c = bx + side * (0.9 * math.sin(k * 0.62 - T * 2 + side) + min(k, 4) * 0.22)
                for x in range(int(c - 2), int(c + 4)):
                    if abs(x - c) <= w and (k < h - 1.5 or (k + step) % 2 == 0): put(x, 45 - k - (side > 0), 3.6 - k * 0.26 - abs(x - c) * 0.8)
        f = F(); f.a = a; frames.append(f)
    fk.save(Path(sys.argv[2]), "lamp_fire", frames, 60, (15.8 - x0, 43.0 - y0), True)


main()
