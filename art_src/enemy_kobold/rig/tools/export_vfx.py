"""The Kobold Mage's effect frames for the game: each of the kit's vfx_sequences (data/kobold_mage_skeleton.json: frames, fps, loop) as
one FxFlip effect, <out>/<sequence>/sheet.png (the frames side by side, 1 px = 1 art px of the 64 grid) + sheet.json (frames, ms per
frame = 1000 / fps, meta.pivot = the kit's pivot from vfx_meta.json, meta.loop). Frames of different sizes are padded to one cell with
their pivots on one point. The game plays them at the rig's pixel size (6 rig px x display 0.8271).

Usage: python -I export_vfx.py <kit source dir> <out dir>   (out: assets/sprites/vfx/enemy_kobold_mage)
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    seqs = json.loads((src / "data" / "kobold_mage_skeleton.json").read_text())["vfx_sequences"]
    meta = json.loads((src / "vfx_meta.json").read_text())
    for name, s in seqs.items():
        ids = [f.split("/")[-1] for f in s["frames"]]
        ims = [Image.open(src / meta[i]["path"]).convert("RGBA") for i in ids]
        pv = [tuple(meta[i]["pivot"]) for i in ids]
        left = max(p[0] for p in pv)
        top = max(p[1] for p in pv)
        right = max(im.width - p[0] for im, p in zip(ims, pv))
        bottom = max(im.height - p[1] for im, p in zip(ims, pv))
        fw, fh = int(math.ceil(left + right)), int(math.ceil(top + bottom))
        sheet = Image.new("RGBA", (fw * len(ims), fh), (0, 0, 0, 0))
        for k, (im, p) in enumerate(zip(ims, pv)):
            sheet.alpha_composite(im, (k * fw + int(round(left - p[0])), int(round(top - p[1]))))
        d = out / name
        d.mkdir(parents=True, exist_ok=True)
        sheet.save(d / "sheet.png")
        ms = int(round(1000.0 / float(s.get("fps", 12))))
        fr = [{"filename": f"{name} {k}", "frame": {"x": k * fw, "y": 0, "w": fw, "h": fh}, "duration": ms} for k in range(len(ims))]
        m = {"image": "sheet.png", "size": {"w": fw * len(ims), "h": fh}, "loop": bool(s.get("loop", False)), "pivot": [left, top]}
        (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": m}, indent=1), encoding="utf-8")
        print(name, len(ims), "frames", (fw, fh), ms, "ms", "loop" if s.get("loop") else "")


if __name__ == "__main__":
    main()
