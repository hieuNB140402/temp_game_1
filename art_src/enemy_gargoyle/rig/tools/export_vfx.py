"""The Gargoyle's effect frames for the game: each group of the kit's vfx/vfx_<name>_<i>.png (skeleton.json `vfx_nodes`) as one FxFlip
effect, <out>/<name>/sheet.png (the frames side by side, 1 px = 1 art px of the 64 grid) + sheet.json (Aseprite-style frames, ms per
frame below, meta.pivot = the frame's centre, meta.loop). The game plays them at the rig's pixel size (6 rig px x display 0.8271).

Usage: python -I export_vfx.py <kit source dir> <out dir>   (out: assets/sprites/vfx/enemy_gargoyle)
"""
import json
import sys
from pathlib import Path

from PIL import Image

MS = {"thrust": 60, "slash": 55, "hit_spark": 55, "stun_star": 120, "die_dust": 110}   # the kit's demo plays near 24 fps; a beat slower
LOOP = {"stun_star"}


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    sk = json.loads((src / "skeleton.json").read_text(encoding="utf-8"))
    for node in sk["vfx_nodes"]:
        name = str(node["name"]).replace("vfx_", "", 1)
        frames = [Image.open(src / "vfx" / f"{node['prefix']}{i}.png").convert("RGBA") for i in range(int(node["frames"]))]
        fw, fh = frames[0].size
        if any(f.size != (fw, fh) for f in frames):
            raise SystemExit(f"{name}: frames differ in size")
        sheet = Image.new("RGBA", (fw * len(frames), fh), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            sheet.alpha_composite(f, (i * fw, 0))
        d = out / name
        d.mkdir(parents=True, exist_ok=True)
        sheet.save(d / "sheet.png")
        ms = MS.get(name, 70)
        fr = [{"filename": f"{name} {i}", "frame": {"x": i * fw, "y": 0, "w": fw, "h": fh}, "duration": ms} for i in range(len(frames))]
        meta = {"image": "sheet.png", "size": {"w": fw * len(frames), "h": fh}, "loop": name in LOOP, "pivot": [fw / 2.0, fh / 2.0]}
        (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": meta}, indent=1), encoding="utf-8")
        print(name, len(frames), "frames", (fw, fh), ms, "ms")


if __name__ == "__main__":
    main()
