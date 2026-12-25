"""The glow round her own outline, frame by frame from the built rig: python -I rim.py <rig dir> <out dir> <sheet> <clip> <from s> <to s> (drawn behind her; the origin is her ground)."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
A = sys.argv[1:]; sys.argv = ["x", A[0]]; H = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(H / "rig/tools"), str(H / "fx")]
import preview as p  # noqa: E402
from fxkit import Frame, Z, cells, grain_of, save  # noqa: E402
from states import HOT, RED, CRIM  # noqa: E402
p.K = 1.0; a, b = float(A[4]), float(A[5]); W, HH, ox, oy = 150, 124, 40, 34; out = []; n = int(round((b - a) * 60)); rng = np.random.default_rng(5); grain = grain_of(rng, HH, W); gx, gy = (v / p.r["scale"] for v in p.r["ground"]); G = p.r["grid"]
def grow(m):
    q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; return q
for i in range(n):
    im = np.asarray(p.draw(p.r["anims"][A[3]], a + i / 60)).astype(int); bg = np.abs(im - (62, 66, 82)).sum(2) > 0; m = np.zeros(grain.shape, bool)
    for y in range(m.shape[0]):
        for x in range(m.shape[1]):
            sy, sx = int(gy + ((y + 0.5) * Z - oy - 78) * 6), int(gx + ((x + 0.5) * Z - ox - 37) * 6)
            if 0 <= sy < bg.shape[0] and 0 <= sx < bg.shape[1]: m[y, x] = bg[sy, sx]
    u = i / n; k = min(1.0, u / 0.18) * min(1.0, (1 - u) / 0.42); f = Frame(W, HH); g1 = grow(m); g2 = grow(g1); g3 = grow(g2); beat = 0.12 * math.sin(i * 0.5)
    f.put(g2 & ~g1 & (grain < 0.28 * k + beat), CRIM); f.put(g1 & ~m & (grain < 1.5 * k), RED); out.append(f)   # the line only, never a filled shape
save(Path(A[1]), A[2], out, 60, (ox + 37, oy + 78))
