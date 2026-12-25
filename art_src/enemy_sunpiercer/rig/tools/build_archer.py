"""Build the Sunpiercer's cut-out rig from the owner's two pictures (../../source): 128 x 128 art px, G = 4 rig px per art px, display 0.70 = 2.8 pt, the Eclipsed Knight's size.
Usage: python -I build_archer.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_sunpiercer/rig/ without _*.png)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import archer_anims  # noqa: E402
import archer_pose as ap  # noqa: E402
import cut_parts as cp  # noqa: E402

G, SIZE = ap.G, 960
VFX = "res://assets/sprites/vfx/enemy_sunpiercer/"
JOINTS = {"s_pelvis": ("", (65, 62)), "s_torso": ("s_pelvis", (65, 60)), "s_head": ("s_torso", (65, 33.5)), "s_thigh_l": ("s_pelvis", (57.5, 73)), "s_shin_l": ("s_thigh_l", (55.5, 90.5)), "s_foot_l": ("s_shin_l", (55, 111)), "s_thigh_r": ("s_pelvis", (72, 75)), "s_shin_r": ("s_thigh_r", (76.5, 91)), "s_foot_r": ("s_shin_r", (82, 111)),
          "s_flap_l": ("s_pelvis", (55, 64)), "s_flap_c": ("s_pelvis", (66, 66)), "s_flap_r": ("s_pelvis", (73, 67)), "s_upper_l": ("s_torso", (52, 42.5)), "s_fore_l": ("s_upper_l", (51.5, 53)), "s_hand_l": ("s_fore_l", (42.5, 64.5)), "s_bow": ("s_hand_l", (40, 67)), "s_string_a": ("s_bow", (40, 67)), "s_string_b": ("s_bow", (40, 67)),
          "s_upper_r": ("s_torso", (79, 44.5)), "s_fore_r": ("s_upper_r", (82, 54.5)), "s_hand_r": ("s_fore_r", (83, 68.5)), "s_paul_l": ("s_torso", (54, 37)), "s_paul_r": ("s_torso", (76, 38)),
          "d_pelvis": ("", (71, 67)), "d_torso": ("d_pelvis", (71, 65)), "d_head": ("d_torso", (67, 39)), "d_thigh_l": ("d_pelvis", (66, 76)), "d_shin_l": ("d_thigh_l", (51.5, 91)), "d_foot_l": ("d_shin_l", (50, 111)), "d_thigh_r": ("d_pelvis", (76, 77)), "d_shin_r": ("d_thigh_r", (91, 92.5)), "d_foot_r": ("d_shin_r", (105, 111.5)),
          "s_knee_l": ("s_thigh_l", (55.5, 90.5)), "s_knee_r": ("s_thigh_r", (76.5, 91)), "d_knee_l": ("d_thigh_l", (51.5, 91)), "d_knee_r": ("d_thigh_r", (91, 92.5)), "d_flap_l": ("d_pelvis", (66, 70)), "d_flap_c": ("d_pelvis", (78, 74)), "d_flap_r": ("d_pelvis", (82, 74)), "d_upper_b": ("d_torso", (59, 44.5)), "d_fore_b": ("d_upper_b", (47, 46.4)), "d_hand_b": ("d_fore_b", (35.5, 44)), "d_bow": ("d_hand_b", (30, 41)), "d_arrow": ("d_bow", (30, 41)),
          "d_upper_s": ("d_torso", (79, 44)), "d_paul_s": ("d_torso", (79, 44)), "d_fore_s": ("d_torso", (92, 42)), "d_hand_s": ("d_torso", (74.5, 41.5)), **{"d_str_%d" % i: ("d_bow", (30, 41)) for i in range(cp.PULLS)}}
POINTS = {"chest": ("s_torso", (62, 43)), "ring": ("s_torso", (62.5, 43)), "ring_d": ("d_torso", (70, 52)), "head_top": ("s_head", (66, 13)), "bow_s": ("s_bow", (40, 67)), "bow_d": ("d_bow", (30, 41)), "nock": ("d_hand_s", (64.5, 40.5)), "arrow_tip": ("d_arrow", (6, 40.5)), "arrow": ("d_arrow", (30, 40.5)), "bow_tip": ("s_bow", (29, 19)), "base": ("ground", (66, 124)), "palm": ("s_hand_r", (80, 76))}
LOOPS = [{"param": "ring_s", "sheet": VFX + "ring_fire", "at": "ring", "loop": True, "level": True}, {"param": "ring_d", "sheet": VFX + "ring_fire", "at": "ring_d", "loop": True, "level": True, "z": 14}, {"param": "bow_s", "sheet": VFX + "bow_fire_s", "at": "bow_s", "loop": True, "z": 1}, {"param": "bow_d", "sheet": VFX + "bow_fire_d", "at": "bow_d", "loop": True, "z": 18}]


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); _, pics = cp.cut(src); parts = []; o = [round(v, 1) for v in ap.to_rig(66, 124)]
    Image.new("RGBA", (1, 1)).save(out / "empty.png"); parts.append({"name": "ground", "texture": "empty.png", "z": 0, "parent": "", "pivot": o, "origin": o})
    for n, par, j in (("torso", "s_torso", (65, 60)), ("head", "s_head", (65, 33.5))): q = [round(v, 1) for v in ap.to_rig(*j)]; parts.append({"name": n, "texture": "empty.png", "z": 0, "parent": par, "pivot": q, "origin": q})   # the joints the game looks for by name
    for order in (cp.ORDER_S, cp.ORDER_D):
        for z, n in enumerate(order):
            par, joint = JOINTS[n]; a = pics[n]; ys, xs = np.nonzero(a[..., 3]); x0, y0 = int(xs.min()), int(ys.min()); c = a[y0:ys.max() + 1, x0:xs.max() + 1]; Image.fromarray(c).resize((c.shape[1] * G, c.shape[0] * G), 0).save(out / f"{n}.png")
            parts.append({"name": n, "texture": f"{n}.png", "z": z + (1 if z >= 2 and n[0] == "s" else 0), "parent": par or "ground", "pivot": [round(v, 1) for v in ap.to_rig(*joint, n[0])], "origin": [round(v, 1) for v in ap.to_rig(x0, y0, n[0])]})
    pt = {k: [p, [round((x - (JOINTS[p][1][0] if p != "ground" else 66)) * G, 1), round((y - (JOINTS[p][1][1] if p != "ground" else 124)) * G, 1)]] for k, (p, (x, y)) in POINTS.items()}
    done, left = [], list(parts)
    while left: q = next(p for p in left if not p["parent"] or p["parent"] in {d["name"] for d in done}); done.append(q); left.remove(q)
    rig = {"size": SIZE, "scale": 1, "display": 0.70, "filter": "linear", "offset": [-480, -760], "ground": [480, 760], "grid": G, "parts": done, "hidden": [], "swaps": {"d_str_0": ["d_str_%d" % i for i in range(cp.PULLS)]}, "weapon": {"joint": "s_bow", "tip": pt["bow_tip"][1]}, "reach": 0,
           "anims": archer_anims.build(ap.Rig({p["name"]: p for p in done})), "eyes": [], "fx_points": pt, "eye_colors": ["ff8a2a", "ffe0a0", "b03010"], "ash_colors": {"ember": "ff6a20", "fade": "5a1a10", "ash": "1a1416"}, "dissolve_h": 470, "death_shown": True, "smears": [], "bursts": {}, "loops": list(LOOPS)}
    for m in archer_anims.META: rig["loops"] += m.get("loops", []); rig["fx_points"].update(m.get("fx_points", {})); rig.update({k: m[k] for k in ("enter",) if k in m})
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [{"part": "d_pelvis", "keys": [[0.0, 0, 0, 0, 0.0, 0.0, "l"], [1.0, 0, 0, 0, 0.0, 0.0, "l"]]}], "fx": {k: [[0.0, 1.0, "l"], [1.0, 1.0, "l"]] for k in ("ring_s", "bow_s")}}
    (out / "rig.json").write_text(json.dumps(rig, ensure_ascii=False)); root = next((p for p in Path(__file__).resolve().parents if (p / "tools/rig/slim_rig.py").exists()), None)
    if root: sys.path.insert(0, str(root / "tools" / "rig")); import slim_rig; slim_rig.slim_file(out / "rig.json")
    im = Image.fromarray(cp.stack(pics, cp.ORDER_S)); im.crop((38, 10, 94, 66)).resize((224, 224), 0).save(out / "portrait.png"); print("parts", len(done), "anims", len(rig["anims"]), "rig.json", (out / "rig.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
