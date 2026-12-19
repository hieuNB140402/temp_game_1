"""Writes the game's rig.json for the 3D samurai from the Blender pipeline's clip metadata (system python).

    python3 make_rig_json.py <rig3d.json from clips.py + fx.py> <out rig.json>

Camera: the battle view (45-degree turn, 8-degree elevation), 85 px from the feet to the helmet top (1.80 m), x4 on screen.
The feet land 31 points left of the actor's origin, where the cut-out rig put them.
"""
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
m = json.load(open(src, encoding="utf-8"))
PX, FEET, S = [176, 160], [72, 150], 4
out = {
    "_doc": "3D rig (art_src/hero_hellfire_samurai/blender): a skinned glTF drawn unshaded with a palette toon look at 1 px per art pixel, then x4.",
    "model": "res://assets/sprites/units/hero_hellfire_samurai/rig3d/samurai.glb",
    "palette": "res://assets/sprites/units/hero_hellfire_samurai/rig3d/palette.png",
    "px": PX, "feet_px": FEET, "ppm": 85 / 1.80, "elev": 8.0, "yaw": 45.0, "light": [0.45, 0.74, 0.50],
    "size": max(PX), "scale": S, "offset": [-(FEET[0] * S) - 31, -(FEET[1] * S)],
    "blade": ["katana", "katana_tip"],
    "anims": {},
}
for name, c in m["clips"].items():
    a = {"duration": c["duration"], "loop": c["loop"]}
    if c.get("hits"):
        a["hit"] = c["hits"][0]
        a["hits"] = c["hits"]
    for k in ("blend", "fx", "flame"):
        if k in c and c[k] not in (None, []):
            a[k] = c[k]
    out["anims"][name] = a
json.dump(out, open(dst, "w", encoding="utf-8"), indent=1)
print("RIG", dst, sorted(out["anims"]))
