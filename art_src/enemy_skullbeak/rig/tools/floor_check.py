"""Parts under the floor: python -I floor_check.py <rig dir> [clip ...]. Samples each clip at 30 fps; the lowest row allowed is the rest
pose's (the far foot's front claw, rig y 896)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import skullbeak_pose as vp  # noqa: E402

D = Path(sys.argv[1])
rig = json.loads((D / "rig.json").read_text())
parts = {p["name"]: p for p in rig["parts"]}
R = vp.Rig(parts)
for n, p in parts.items():
    ys, xs = np.nonzero(np.asarray(Image.open(D / p["texture"]))[..., 3] > 128)
    pts = np.stack([xs + 0.5 + p["origin"][0] - p["pivot"][0], ys + 0.5 + p["origin"][1] - p["pivot"][1]], 1)[::5]
    vp.PIXELS[n] = pts
for c in sys.argv[2:] or list(rig["anims"]):
    a, worst = rig["anims"][c], {}
    for i in range(int(a["duration"] * 30) + 1):
        pose = vp.sample(a, i / 30)
        for n in parts:
            _, _, cc, d, _, y = R.matrix(pose, n)
            m = float((vp.PIXELS[n] @ np.array([cc, d])).max()) + y - 896.0
            if m > max(2.0, worst.get(n, (0, 0))[0]): worst[n] = (round(m, 1), round(i / 30, 2))
    print("%-13s %s" % (c, "OK" if not worst else "under the floor (px, at s): %s" % worst))
