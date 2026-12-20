"""The Gargoyle Spearman's effect frames for the game: each group of the kit's vfx/vfx_<group>_NN.png (vfx_stun_ring.png is one frame)
as one FxFlip effect, <out>/<group>/sheet.png (the frames side by side, 1 px = 1 art px of the 64 grid) + sheet.json (frames, ms per frame
below, meta.pivot = the frame's centre, meta.loop). The game plays them at the rig's pixel size (6 rig px x display 0.8271).

Usage: python -I export_vfx.py <kit source dir> <out dir>   (out: assets/sprites/vfx/enemy_spearman)
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

MS = {"thrust": 60, "slash": 60, "hit_spark": 80, "dust": 100, "stun_star": 150, "stun_ring": 600}
LOOP = {"stun_star", "stun_ring"}


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    groups: dict = {}
    for f in sorted((src / "vfx").glob("vfx_*.png")):
        m = re.match(r"vfx_(.+?)(?:_(\d+))?$", f.stem)
        groups.setdefault(m.group(1), []).append(f)
    for name, files in groups.items():
        frames = [Image.open(f).convert("RGBA") for f in files]
        fw, fh = frames[0].size
        if any(fr.size != (fw, fh) for fr in frames):
            raise SystemExit(f"{name}: frames differ in size")
        sheet = Image.new("RGBA", (fw * len(frames), fh), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            sheet.alpha_composite(fr, (i * fw, 0))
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
