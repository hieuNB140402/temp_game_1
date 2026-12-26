"""spent.py <rig dir> <out.npy>: the king as he kneels at SPENT_AT s of "defeated" (150 x 150 art px, offset 15), and <out>_head.npy, his head alone: what fx/dawn.py burns away."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import king_pose as vp  # noqa: E402
import sheet  # noqa: E402
from king_states import SPENT_AT  # noqa: E402

d = Path(sys.argv[1]); R = json.loads((d / "rig.json").read_text())


def pose(cl, u, only=None):
    an = R["anims"][cl]; hid = set()
    for sl, al in R["swaps"].items():
        sh = sl
        for q in an.get("swap", {}).get(sl, []):
            if u + 1e-4 >= q[0]: sh = q[1]
        hid |= set(al) - {sh}
    if only: hid |= {p["name"] for p in R["parts"]} - set(only)
    return sheet.draw(d, R, vp.sample(an, u), hid, w=150, h=150, ox=15, oy=0)


np.save(sys.argv[2], pose("defeated", SPENT_AT)); np.save(sys.argv[2].replace(".npy", "_head.npy"), pose("defeated", SPENT_AT, ["head"]))
