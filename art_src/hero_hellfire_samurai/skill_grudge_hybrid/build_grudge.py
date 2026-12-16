#!/usr/bin/env python3
"""Grudge Slash windup (12 frames): the samurai takes the pain, kneels, and pours his grudge into a crimson blade, then rises and swings.
2D bodies (existing atlas cells) + a 3D katana / flame / aura / trail layer in the 'blood' colour ramp (tools/pixel3d/WeaponRig.gd).

  python3 build_grudge.py plan
  godot --path . --resolution 256x256 -s tools/pixel3d/render_weapon.gd -- <abs plan.json> <abs weapon dir>
  python3 build_grudge.py compose
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skill_brand_hybrid"))
import build_hybrid as bh  # noqa: E402

bf = bh.bf
CELL = 512
BLOOD = ["#4a0c1c", "#8a1428", "#c01c34", "#e8404f", "#ff8f93", "#ffd9d9"]
BLOOD_RGB = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in BLOOD]
PAL = bh.PAL + BLOOD_RGB
HOT = set(BLOOD_RGB) | bh.FIRE_PAL

# (cell, blade search region, body reference, front, level, flame, sparks, aura, trail_from)
SPEC = [
    (0, (290, 100, 500, 350), (296, 342), 0.00, 0.00, 0.0, 0.0, 0.0, None),   # ready stance, dark blade
    (10, (270, 330, 512, 500), (270, 350), 0.00, 0.00, 0.0, 0.0, 0.30, None),  # the blow lands: arms drop, rage starts to smoke
    (11, (270, 330, 512, 500), (270, 350), 0.12, 0.30, 0.2, 0.0, 0.45, None),
    (12, (200, 380, 512, 500), (215, 440), 0.30, 0.55, 0.5, 0.3, 0.65, None),  # kneels: the blade drinks the grudge
    (13, (200, 380, 512, 500), (215, 440), 0.60, 0.75, 0.8, 0.5, 0.85, None),
    (12, (200, 380, 512, 500), (215, 440), 0.90, 0.90, 1.0, 0.7, 1.00, None),
    (13, (200, 380, 512, 500), (215, 440), 1.00, 1.00, 1.2, 0.9, 1.00, None),
    (14, (230, 330, 512, 500), (250, 380), 1.00, 1.00, 1.3, 0.9, 0.80, None),  # rises
    (7, (270, 330, 512, 500), (290, 385), 1.00, 1.00, 1.3, 0.8, 0.60, None),
    (3, (0, 100, 200, 345), (190, 320), 1.00, 1.00, 1.2, 0.7, 0.40, -30.0),    # swings up: crimson arc
    (5, (0, 100, 200, 345), (190, 320), 1.00, 1.00, 1.1, 0.6, 0.25, None),
    (4, (0, 100, 200, 345), (190, 320), 1.00, 1.00, 0.9, 0.4, 0.15, None),
]


def plan() -> None:
    atlas = Image.open(bh.ATLAS).convert("RGBA")
    (HERE / "bodies").mkdir(exist_ok=True)
    frames = []
    for i, (cell, region, ref, front, level, flame, sparks, aura, trail) in enumerate(SPEC):
        body = bf.cell_of(atlas, cell)
        near, tip = bh.find_blade(body, region, ref)
        bh.erase_blade(body, near, tip)
        entry = bh.blade_entry(near, tip, level, front, flame, sparks, 3000 + i, (trail,) if trail is not None else None)
        l, t, r, b = body.getbbox()
        entry.update({"ramp": "blood", "aura": aura, "aura_center": [(l + r) / 2, t + 0.55 * (b - t)], "aura_rx": (r - l) * 0.55, "aura_ry": (b - t) * 0.5})
        frames.append(entry)
        body.save(HERE / "bodies" / f"b{i:02d}.png")
        print(i, "cell", cell, "angle", round(entry["angle"], 1), "scale", round(entry["scale"], 2), "hilt", [round(c) for c in entry["hilt"]])
    (HERE / "plan.json").write_text(json.dumps({"frames": frames}, indent=1))


def compose() -> None:
    plan_data = json.loads((HERE / "plan.json").read_text())["frames"]
    out = HERE / "out"
    (out / "frames").mkdir(parents=True, exist_ok=True)
    frames = []
    for i, fr in enumerate(plan_data):
        body = Image.open(HERE / "bodies" / f"b{i:02d}.png").convert("RGBA")
        layer, glow = bh.process_layer(Image.open(HERE / "weapon" / f"w{i:02d}.png"), max(float(fr["level"]), 0.7 * float(fr["aura"])), PAL, HOT, (210, 30, 60))
        f = body.copy()
        f.alpha_composite(glow)
        f.alpha_composite(layer)
        f.save(out / "frames" / f"f{i:02d}.png")
        frames.append(f)
    sheet = Image.new("RGBA", (4 * CELL, 3 * CELL), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.alpha_composite(f, ((i % 4) * CELL, (i // 4) * CELL))
    sheet.save(out / "sheet.png")
    prev = Image.new("RGBA", (4 * 400, 3 * 330), (60, 60, 72, 255))
    for i, f in enumerate(frames):
        prev.alpha_composite(f.crop((20, 100, 500, 500)).resize((400, 333), Image.NEAREST), ((i % 4) * 400, (i // 4) * 330))
    prev.convert("RGB").save(out / "preview.png")
    print("composed", len(frames))


if __name__ == "__main__":
    {"plan": plan, "compose": compose}[sys.argv[1]]()
