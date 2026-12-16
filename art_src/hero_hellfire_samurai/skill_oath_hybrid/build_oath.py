#!/usr/bin/env python3
"""Blood Oath (self-buff) clip, 12 frames: the samurai raises the katana upright, blood runs from his gripping hand and soaks the blade,
a blood seal opens at his feet, the blade blazes crimson and the whole body glows with the oath. 2D bodies + 3D blade/aura/seal/drip
(tools/pixel3d/WeaponRig.gd, 'blood' ramp).

  python3 build_oath.py plan
  godot --path . --resolution 256x256 -s tools/pixel3d/render_weapon.gd -- <abs plan.json> <abs weapon dir>
  python3 build_oath.py compose
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skill_grudge_hybrid"))
import build_grudge as bg  # noqa: E402  (blood palette, shared helpers)

bh, bf = bg.bh, bg.bf
CELL = 512

# (cell, blade region, body ref, front, level, flame, sparks, aura, ring, drip, trail_from)
SPEC = [
    (0, (290, 100, 500, 350), (296, 342), 0.00, 0.00, 0.0, 0.0, 0.00, 0.00, 0.0, None),   # stance, dark blade
    (8, (250, 150, 512, 420), (280, 360), 0.00, 0.00, 0.0, 0.0, 0.15, 0.00, 0.0, None),   # raises the katana upright
    (9, (250, 150, 512, 420), (280, 360), 0.00, 0.00, 0.0, 0.0, 0.25, 0.00, 0.8, None),   # first blood from the gripping hand
    (8, (250, 150, 512, 420), (280, 360), 0.25, 0.50, 0.0, 0.2, 0.35, 0.30, 0.9, None),   # blood climbs the blade, the seal opens
    (9, (250, 150, 512, 420), (280, 360), 0.50, 0.70, 0.3, 0.4, 0.50, 0.60, 0.7, None),
    (8, (250, 150, 512, 420), (280, 360), 0.80, 0.85, 0.6, 0.6, 0.65, 0.85, 0.4, None),
    (3, (0, 100, 200, 345), (190, 320), 1.00, 1.00, 1.0, 0.8, 0.80, 1.00, 0.0, None),    # swears: blade raised, blazing
    (5, (0, 100, 200, 345), (190, 320), 1.00, 1.00, 1.2, 1.0, 1.00, 1.00, 0.0, None),
    (4, (0, 100, 200, 345), (190, 320), 1.00, 1.00, 1.2, 1.0, 1.00, 1.00, 0.0, None),    # peak: the buff lands here
    (5, (0, 100, 200, 345), (190, 320), 1.00, 1.00, 0.9, 0.8, 0.80, 0.85, 0.0, None),
    (3, (0, 100, 200, 345), (190, 320), 1.00, 0.90, 0.6, 0.5, 0.55, 0.55, 0.0, None),
    (0, (290, 100, 500, 350), (296, 342), 1.00, 0.70, 0.3, 0.3, 0.35, 0.30, 0.0, None),   # settles, the blade keeps glowing
]


def plan() -> None:
    atlas = Image.open(bh.ATLAS).convert("RGBA")
    (HERE / "bodies").mkdir(exist_ok=True)
    frames = []
    for i, (cell, region, ref, front, level, flame, sparks, aura, ring, drip, trail) in enumerate(SPEC):
        body = bf.cell_of(atlas, cell)
        near, tip = bh.find_blade(body, region, ref)
        bh.erase_blade(body, near, tip)
        e = bh.blade_entry(near, tip, level, front, flame, sparks, 4000 + i, (trail,) if trail is not None else None)
        l, t, r, b = body.getbbox()
        e.update({"ramp": "blood", "aura": aura, "aura_center": [(l + r) / 2, t + 0.55 * (b - t)], "aura_rx": (r - l) * 0.55, "aura_ry": (b - t) * 0.5})
        e.update({"ring": ring, "ring_center": [(l + r) / 2, b - 30], "ring_rx": max(120.0, (r - l) * 0.85), "ring_ry": 24.0})
        e.update({"drip": drip, "drip_from": [e["hilt"][0] + 6, e["hilt"][1] + 14]})
        frames.append(e)
        body.save(HERE / "bodies" / f"b{i:02d}.png")
        print(i, "cell", cell, "angle", round(e["angle"], 1), "scale", round(e["scale"], 2), "hilt", [round(c) for c in e["hilt"]])
    (HERE / "plan.json").write_text(json.dumps({"frames": frames}, indent=1))


def compose() -> None:
    plan_data = json.loads((HERE / "plan.json").read_text())["frames"]
    out = HERE / "out"
    (out / "frames").mkdir(parents=True, exist_ok=True)
    frames = []
    for i, fr in enumerate(plan_data):
        body = Image.open(HERE / "bodies" / f"b{i:02d}.png").convert("RGBA")
        level = max(float(fr["level"]), 0.7 * float(fr["aura"]), 0.6 * float(fr["ring"]))
        layer, glow = bh.process_layer(Image.open(HERE / "weapon" / f"w{i:02d}.png"), level, bg.PAL, bg.HOT, (210, 30, 60))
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
