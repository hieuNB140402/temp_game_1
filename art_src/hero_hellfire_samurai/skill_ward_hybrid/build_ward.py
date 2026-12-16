#!/usr/bin/env python3
"""Burning Ward (defensive self-buff) clip, 12 frames: the samurai plants his feet, brings the katana upright in guard and a cage of hellfire
rises around him (flame columns on a ground ellipse that lean inwards, plus embers orbiting at chest height). The back half of the ring is
drawn behind the 2D body, the front half over it. 2D bodies + 3D layers (tools/pixel3d/WeaponRig.gd and WardRig.gd, 'fire' ramp).

  python3 build_ward.py plan
  godot --path . --resolution 256x256 -s tools/pixel3d/render_weapon.gd -- <abs plan.json> <abs weapon dir>
  python3 build_ward.py compose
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
R_STANCE = (290, 100, 500, 350)
R_LOW = (270, 330, 512, 500)
R_UP = (250, 150, 512, 420)

# (cell, blade region, body ref, blade level, front, flame, sparks, ward, orbit)
SPEC = [
    (0, R_STANCE, (296, 342), 1.00, 1.0, 0.3, 0.0, 0.00, 0.00),   # ready stance
    (2, R_STANCE, (296, 342), 1.00, 1.0, 0.4, 0.1, 0.00, 0.00),
    (10, R_LOW, (270, 350), 1.00, 1.0, 0.5, 0.2, 0.18, 0.00),     # plants the blade: the ring ignites at his feet
    (11, R_LOW, (270, 350), 1.00, 1.0, 0.6, 0.3, 0.38, 0.00),
    (8, R_UP, (280, 360), 1.00, 1.0, 0.8, 0.4, 0.58, 0.30),       # katana upright in guard, the cage rises
    (9, R_UP, (280, 360), 1.00, 1.0, 1.0, 0.5, 0.78, 0.60),
    (8, R_UP, (280, 360), 1.00, 1.0, 1.2, 0.6, 1.00, 0.90),
    (9, R_UP, (280, 360), 1.00, 1.0, 1.2, 0.7, 1.00, 1.00),
    (8, R_UP, (280, 360), 1.00, 1.0, 1.3, 0.7, 1.00, 1.00),       # peak: the ward is up
    (9, R_UP, (280, 360), 1.00, 1.0, 1.0, 0.5, 0.92, 0.90),
    (2, R_STANCE, (296, 342), 1.00, 1.0, 0.7, 0.3, 0.66, 0.60),   # eases back to the stance, the cage settles
    (0, R_STANCE, (296, 342), 1.00, 1.0, 0.5, 0.2, 0.42, 0.30),
]


def plan() -> None:
    atlas = Image.open(bh.ATLAS).convert("RGBA")
    (HERE / "bodies").mkdir(exist_ok=True)
    frames = []
    for i, (cell, region, ref, level, front, flame, sparks, ward, orbit) in enumerate(SPEC):
        body = bf.cell_of(atlas, cell)
        near, tip = bh.find_blade(body, region, ref)
        bh.erase_blade(body, near, tip)
        e = bh.blade_entry(near, tip, level, front, flame, sparks, 5000 + i)
        l, t, r, b = body.getbbox()
        px = body.split()[3].point(lambda v: 255 if v > 127 else 0).load()
        xs = [x for y in range(t, b) for x in range(l, r) if px[x, y]]
        cx = sum(xs) / len(xs)   # body centroid: the bbox is widened by the blade stub
        e.update({"ward": ward, "ward_center": [cx, b - 26], "ward_rx": 140.0, "ward_ry": 34.0, "ward_h": 130.0, "ward_spin": i * 0.37, "ward_seed": 700 + i})
        e.update({"orbit": orbit, "orbit_center": [cx, t + 0.55 * (b - t)], "orbit_rx": 105.0, "orbit_ry": 26.0})
        frames.append(e)
        body.save(HERE / "bodies" / f"b{i:02d}.png")
        print(i, "cell", cell, "angle", round(e["angle"], 1), "scale", round(e["scale"], 2), "ring", round(e["ward_rx"]))
    (HERE / "plan.json").write_text(json.dumps({"frames": frames}, indent=1))


def compose() -> None:
    plan_data = json.loads((HERE / "plan.json").read_text())["frames"]
    out = HERE / "out"
    (out / "frames").mkdir(parents=True, exist_ok=True)
    frames = []
    for i, fr in enumerate(plan_data):
        level = 0.6 if float(fr["ward"]) > 0.3 else 1.0   # a big wall of fire needs a calmer halo
        f = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
        back = HERE / "weapon" / f"b{i:02d}.png"
        if back.exists():                                   # back half of the ring: behind the body
            layer_b, glow_b = bh.process_layer(Image.open(back), level)
            f.alpha_composite(glow_b)
            f.alpha_composite(layer_b)
        f.alpha_composite(Image.open(HERE / "bodies" / f"b{i:02d}.png").convert("RGBA"))
        layer, glow = bh.process_layer(Image.open(HERE / "weapon" / f"w{i:02d}.png"), level)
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
