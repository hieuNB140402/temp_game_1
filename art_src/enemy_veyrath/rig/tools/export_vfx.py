"""Veyrath's effect sheets for the game: each sheet of the kit (source/vfx/sheets, frames in veyrath_vfx_atlas.json) as an FxFlip effect,
<out>/<name>/sheet.png (the strip as drawn, 1 px = 1 art px of the 128 grid) + sheet.json (Aseprite-style frames, ms per frame from the
kit's fps, meta.pivot from its pivot_norm, meta.loop). The game plays them at px 3.3 (4 rig px x display 0.8271), the rig's own pixel size.

Usage: python -I export_vfx.py <kit source dir> <out dir> [name ...]   (out: assets/sprites/vfx/enemy_veyrath)
"""
import json
import sys
from pathlib import Path

from PIL import Image


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    atlas = json.loads((src / "vfx" / "veyrath_vfx_atlas.json").read_text(encoding="utf-8"))["animations"]
    names = sys.argv[3:] or list(atlas)
    for name in names:
        a = atlas[name]
        fw, fh, n = a["frame_size"]["w"], a["frame_size"]["h"], a["frame_count"]
        sheet = Image.open(src / "vfx" / "sheets" / f"{name}.png").convert("RGBA")
        if sheet.size != (fw * n, fh):
            raise SystemExit(f"{name}: sheet is {sheet.size}, expected {(fw * n, fh)}")
        d = out / name
        d.mkdir(parents=True, exist_ok=True)
        sheet.save(d / "sheet.png")
        ms = round(1000.0 / float(a["fps"]))
        frames = [{"filename": f"{name} {i}", "frame": {"x": i * fw, "y": 0, "w": fw, "h": fh}, "duration": ms} for i in range(n)]
        meta = {"image": "sheet.png", "size": {"w": fw * n, "h": fh}, "loop": bool(a["loop"]),
                "pivot": [round(a["pivot_norm"]["x"] * fw, 1), round(a["pivot_norm"]["y"] * fh, 1)], "additive": bool(a["additive_hint"])}
        (d / "sheet.json").write_text(json.dumps({"frames": frames, "meta": meta}, indent=1), encoding="utf-8")
        print(name, n, "frames", ms, "ms")


if __name__ == "__main__":
    main()
