#!/usr/bin/env python3
"""Veyrath's single diagonal stroke (Đêm Tàn Cánh Rách, hit 2): the "/" stroke alone, cut out of the kit's x_slash_cross sheet (frames 0 to 4),
so hit 3 can complete the cross with the full sheet. Every pixel farther than BAND art px from the "/" line (x + y = 96) is cleared.
  python3 -I tools/fx/veyrath_x_single.py   (from the project root; writes assets/sprites/vfx/enemy_veyrath/x_slash_single/)
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

SRC = Path("assets/sprites/vfx/enemy_veyrath/x_slash_cross")
OUT = Path("assets/sprites/vfx/enemy_veyrath/x_slash_single")
BAND = 7.0


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = json.loads((SRC / "sheet.json").read_text())
    a = np.asarray(Image.open(SRC / "sheet.png").convert("RGBA")).copy()
    for f in meta["frames"]:
        r = f["frame"]
        ys, xs = np.mgrid[0:r["h"], 0:r["w"]]
        far = np.abs(xs + ys - (r["w"] - 1 + r["h"] - 1) / 2.0) > BAND
        a[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]][far] = 0
    Image.fromarray(a, "RGBA").save(OUT / "sheet.png")
    for f in meta["frames"]:
        f["filename"] = f["filename"].replace("x_slash_cross", "x_slash_single")
    (OUT / "sheet.json").write_text(json.dumps(meta, indent=1))
    print("wrote", OUT, len(meta["frames"]), "frames")


if __name__ == "__main__":
    main()
