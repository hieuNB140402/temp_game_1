"""Vaelor's effect sheets for the game: each sheet of the kit (source/vfx/sheets, frames in vfx_metadata.json) as an FxFlip effect,
<out>/<name>/sheet.png (the strip as drawn, 1 px = 1 art px of the 128 grid) + sheet.json (Aseprite-style frames, ms per frame from the
kit's fps, meta.pivot from its anchor_ratio, meta.loop, meta.additive from blend_mode "add"). The game plays them at px 3.3
(4 rig px x display 0.8271), the rig's own pixel size.

Usage: python -I export_vfx.py <kit source dir> <out dir> [name ...]   (out: assets/sprites/vfx/enemy_vaelor)
"""
import json
import sys
from pathlib import Path

from PIL import Image


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    meta_all = json.loads((src / "vfx" / "vfx_metadata.json").read_text(encoding="utf-8"))["vfx"]
    for name in sys.argv[3:] or list(meta_all):
        a = meta_all[name]
        fw, fh = a["frame_size"]
        n = a["frame_count"]
        sheet = Image.open(src / "vfx" / a["file"]).convert("RGBA")
        if sheet.size != (fw * n, fh):
            raise SystemExit(f"{name}: sheet is {sheet.size}, expected {(fw * n, fh)}")
        d = out / name
        d.mkdir(parents=True, exist_ok=True)
        sheet.save(d / "sheet.png")
        ms = round(1000.0 / float(a["fps"]))
        frames = [{"filename": f"{name} {i}", "frame": {"x": i * fw, "y": 0, "w": fw, "h": fh}, "duration": ms} for i in range(n)]
        meta = {"image": "sheet.png", "size": {"w": fw * n, "h": fh}, "loop": bool(a["loop"]),
                "pivot": [round(a["anchor_ratio"][0] * fw, 1), round(a["anchor_ratio"][1] * fh, 1)], "additive": a["blend_mode"] == "add"}
        (d / "sheet.json").write_text(json.dumps({"frames": frames, "meta": meta}, indent=1), encoding="utf-8")
        print(name, n, "frames", ms, "ms", "add" if meta["additive"] else "")


if __name__ == "__main__":
    main()
