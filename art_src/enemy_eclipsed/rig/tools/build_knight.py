"""Build the Eclipsed Knight's cut-out rig from the owner's four pictures (../../source): 128 x 128 art px, G = 4 rig px per art px, display 0.745 = 2.98 pt (the owner wanted him a tenth smaller than the other normals).
Usage: python -I build_knight.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_eclipsed_knight/rig/ without _*.png)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cut_parts  # noqa: E402
import knight_anims  # noqa: E402
import knight_pose as kp  # noqa: E402

G, SIZE, ANCHOR, FEET = 4, 960, (480, 760), (68.0, 120.0)
VFX = "res://assets/sprites/vfx/enemy_eclipsed_knight/"
JOINTS = {"ground": ("", FEET), "pelvis": ("", (66.0, 72.0)), "torso": ("pelvis", (65.0, 69.0)), "sun": ("torso", (64.0, 38.0)), "pauldron_l": ("torso", (51.0, 41.0)),
          "arm_upper": ("torso", (46.0, 43.0)), "arm_fore": ("arm_upper", (44.0, 62.0)), "hand": ("arm_fore", (38.0, 84.0)), "sword": ("hand", (38.0, 84.0)),
          "tabard": ("pelvis", (65.0, 75.0)), "tabard_k": ("pelvis", (65.0, 75.0)), "thigh_l": ("pelvis", (57.0, 75.0)), "shin_l": ("thigh_l", (49.5, 90.5)), "foot_l": ("shin_l", (51.0, 110.0)),
          "thigh_r": ("pelvis", (74.0, 74.0)), "shin_r": ("thigh_r", (84.0, 92.0)), "foot_r": ("shin_r", (93.0, 111.0)),
          "hip_w": ("pelvis", (67.0, 74.0)), "tab_w": ("hip_w", (67.0, 86.0)), "thigh_n": ("pelvis", (69.0, 80.0)), "shin_n": ("thigh_n", cut_parts.WKNEE), "foot_n": ("shin_n", cut_parts.WANKLE),
          "thigh_f": ("pelvis", (66.0, 80.0)), "shin_f": ("thigh_f", cut_parts.WKNEE), "foot_f": ("shin_f", cut_parts.WANKLE),
          "cape": ("torso", (82.0, 58.0)), "rags": ("cape", (96.0, 82.0)), "talon": ("cape", (107.0, 75.0)), "cape_l": ("torso", (55.0, 64.0)), "cape_in": ("pelvis", (68.0, 88.0)),
          "shoulder_a": ("torso", (75.0, 46.0)), "arm_a": ("shoulder_a", (82.0, 61.0)), "hand_a": ("arm_a", (77.5, 95.0)),
          "wisp_1": ("shoulder_a", (86.0, 42.0)), "wisp_2": ("shoulder_a", (89.0, 50.0)), "wisp_3": ("shoulder_a", (90.0, 60.0)),
          "shoulder_b": ("torso", (75.0, 46.0)), "upper_b": ("shoulder_b", (81.0, 50.0)), "arm_b": ("upper_b", (90.0, 52.0)), "hand_b": ("arm_b", (98.0, 26.0))}
POINTS = {"slam": ("ground", (0.5, 124.0)), "chest": ("torso", (61.0, 57.0)), "core": ("torso", (58.5, 63.5)), "sun": ("sun", (64.0, 24.0)), "sun_mid": ("torso", (64.0, 18.0)), "head_top": ("sun", (64.0, 6.0)), "fist": ("sword", (38.0, 84.0)), "sword_tip": ("sword", (-5.2, 121.2)),
          "sword_mid": ("sword", (16.0, 102.6)), "claw": ("hand_a", (74.0, 110.0)), "palm": ("hand_a", (74.0, 104.0)), "talon_1": ("hand_a", (63.0, 118.0)), "talon_2": ("hand_a", (71.0, 122.0)), "talon_3": ("hand_a", (81.0, 119.0)), "claw_b": ("hand_b", (92.0, 14.0)), "base": ("ground", FEET), "knee": ("ground", (52.0, 120.0)), "sole": ("foot_l", (47.0, 120.0)), "sole_f": ("foot_f", (47.0, 122.0)), "sole_n": ("foot_n", (47.0, 122.0))}
LOOPS = [{"param": "corona", "sheet": VFX + "corona", "at": "sun", "loop": True, "level": True, "z": cut_parts.ORDER_A.index("sun")}, {"param": "blaze", "sheet": VFX + "blade_fire", "at": "fist", "loop": True}, {"param": "blazedown", "sheet": VFX + "blade_fire_down", "at": "fist", "loop": True}]
ORDER = cut_parts.ORDER_A[:-1] + cut_parts.Z_ARM_B + ["pauldron_l"]


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); art, _, _, pics, _ = cut_parts.cut(src); parts = []; Image.new("RGBA", (1, 1)).save(out / "_empty.png")
    for n in ["ground"] + ORDER:
        par, joint = JOINTS[n]
        if n == "ground": parts.append({"name": n, "texture": "empty.png", "z": 0, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(*joint)}); Image.new("RGBA", (1, 1)).save(out / "empty.png"); continue
        a = pics[n]; ys, xs = np.nonzero(a[..., 3]); x0, y0 = int(xs.min()), int(ys.min()); c = a[y0:ys.max() + 1, x0:xs.max() + 1]; ox, oy = cut_parts.OFF.get(n, (0, 0)); xs, ys, x0, y0 = xs - ox, ys - oy, x0 - ox, y0 - oy
        Image.fromarray(c).resize((c.shape[1] * G, c.shape[0] * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": ORDER.index(n) + (1 if ORDER.index(n) >= ORDER.index("sun") else 0), "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
        kp.PIXELS[n] = [((x + 0.5 - joint[0]) * G, (y + 1.0 - joint[1]) * G) for x, y in zip(xs.tolist(), ys.tolist())]
    pt = {k: [p, [round((x - JOINTS[p][1][0]) * G, 1), round((y - JOINTS[p][1][1]) * G, 1)]] for k, (p, (x, y)) in POINTS.items()}
    order = {p["name"]: p for p in parts}; kp.HAND[:] = order["hand"]["pivot"]; anims = knight_anims.build(kp.Rig(order)); done, left = [], list(parts)
    while left: q = next(p for p in left if not p["parent"] or p["parent"] in {d["name"] for d in done}); done.append(q); left.remove(q)
    rig = {"size": SIZE, "scale": 1, "display": 0.745, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": done, "hidden": list(kp.SET_B) + ["tabard_k"] + cut_parts.WALK,
           "weapon": {"joint": "sword", "tip": pt["sword_tip"][1]}, "reach": 240, "anims": anims, "eyes": [], "fx_points": pt, "eye_colors": ["ff5a2a", "ffd0a0", "a01414"],
           "ash_colors": {"ember": "ff5a2a", "fade": "4a1016", "ash": "1a1418"}, "dissolve_h": 480, "smears": [], "bursts": {}, "loops": list(LOOPS)}
    for m in knight_anims.META:
        if "enter" in m: rig["enter"] = m["enter"]   # how he comes in (UnitEntrance)
        rig["loops"] += m.get("loops", []); rig["fx_points"].update(m.get("fx_points", {}))
        for k in ("rims", "swaps"): rig.update({k: rig.get(k, []) + m[k]} if k in m else {})
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [], "fx": {k: [[0.0, 1.0, "l"], [1.0, 1.0, "l"]] for k in ("corona", "blaze")}}
    (out / "rig.json").write_text(json.dumps(rig, ensure_ascii=False)); root = next((p for p in Path(__file__).resolve().parents if (p / "tools/rig/slim_rig.py").exists()), None)
    if root: sys.path.insert(0, str(root / "tools" / "rig")); import slim_rig; slim_rig.slim_file(out / "rig.json")
    im = Image.fromarray(cut_parts.stack(pics, cut_parts.ORDER_A)); im.crop((36, 2, 92, 58)).resize((224, 224), 0).save(out / "portrait.png"); (out / "_empty.png").unlink()
    print("parts", len(done), "anims", len(rig["anims"]), "rig.json", (out / "rig.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
