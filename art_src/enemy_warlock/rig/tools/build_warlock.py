"""Build the Lantern Warlock's cut-out rig from the owner's one picture (../../source/full.png, copied from ~/Downloads/warrior_3_S_seed_f01.png): 64 x 64 art px at the
hero's pixel (G = 6 rig px per art px at display 0.8271 = 4.96 pt). cut_parts.py cuts the 17 parts, the joints below are ours; clips: warlock_anims.py. The fire in the
lantern is a looped sheet (../../fx/lamp.py), so its three parts are not in the rig.
Usage: python -I build_warlock.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_lantern_warlock/rig/ without _rest.png)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cut_parts  # noqa: E402
import warlock_anims  # noqa: E402
import warlock_enter  # noqa: E402
import warlock_pose as wp  # noqa: E402

G = 6
SIZE = 832
ANCHOR = (440, 660)
FEET = (37.0, 61.0)
VFX = "res://assets/sprites/vfx/enemy_lantern_warlock/"
FIRE = ("flame", "wisp_near", "wisp_far")
JOINTS = {"hip": ("", (37.0, 38.0)), "ground": ("", FEET), "leg_back": ("", (43.5, 61.0)), "leg_front": ("", (31.0, 60.0)),
          "skirt_mid": ("hip", (37.0, 38.0)), "skirt_back": ("hip", (42.0, 38.0)), "skirt_front": ("hip", (32.5, 38.0)), "torso": ("hip", (37.0, 38.0)), "head": ("torso", (37.0, 22.0)),
          "arm_lamp_upper": ("torso", (30.5, 28.5)), "arm_lamp_fore": ("arm_lamp_upper", (23.5, 29.0)), "hand_lamp": ("arm_lamp_fore", (18.5, 28.5)),
          "lantern": ("hand_lamp", (15.8, 30.0)), "glass": ("lantern", (15.8, 30.0)), "arm_free_upper": ("torso", (46.0, 27.0)), "arm_free_lower": ("arm_free_upper", (48.5, 38.0))}
POINTS = {"chest": ("torso", (36.0, 30.0)), "head_top": ("head", (36.0, 4.0)), "halo": ("head", (36.0, 8.5)), "lamp": ("lantern", (15.8, 43.0)), "palm": ("arm_free_lower", (52.0, 48.0)), "base": ("ground", (37.0, 61.0)),
          "under_lamp": ("ground", (16.0, 61.0)), "knee": ("ground", (34.0, 61.0))}
LOOPS = [{"param": "palm", "sheet": VFX + "palm_fire", "at": "palm", "loop": True, "level": True}, {"param": "fire", "sheet": VFX + "lamp_fire", "at": "lamp", "loop": True}, {"param": "flare", "sheet": VFX + "lamp_flare", "at": "lamp", "loop": True},
         {"param": "spark", "sheet": VFX + "soul_hit", "at": "chest", "loop": False, "level": True}, {"param": "wisps", "sheet": VFX + "stun_wisps", "at": "halo", "loop": True, "level": True},
         {"param": "dust", "sheet": VFX + "robe_dust", "at": "knee", "loop": False}, {"param": "crash", "sheet": VFX + "lamp_crash", "at": "under_lamp", "loop": False},
         {"param": "claim", "sheet": VFX + "hell_claim", "at": "knee", "loop": False}]


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


wp.Rig.at = staticmethod(to_rig)


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    art, _, pics = cut_parts.cut(src / "full.png"); parts = []; Image.new("RGBA", (1, 1)).save(out / "_empty.png")
    for n in ["ground", "hip"] + [z for z in cut_parts.Z if z not in FIRE]:
        par, joint = JOINTS[n]
        if n not in pics: parts.append({"name": n, "texture": "_empty.png", "z": 0, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(*joint)}); continue
        a = pics[n]; ys, xs = np.nonzero(a[..., 3]); x0, y0 = int(xs.min()), int(ys.min()); c = a[y0:ys.max() + 1, x0:xs.max() + 1]
        Image.fromarray(c).resize((c.shape[1] * G, c.shape[0] * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": len(parts), "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
    pt = {k: [p, [round((x - JOINTS[p][1][0]) * G, 1), round((y - JOINTS[p][1][1]) * G, 1)]] for k, (p, (x, y)) in POINTS.items()}
    eye = lambda x: [round((x - 37.0) * G, 1), round((16.5 - 22.0) * G, 1)]
    order = {p["name"]: p for p in parts}
    done, left = [], list(parts)   # parents first (CutoutRig joins them in four passes only); z stays the drawing order
    while left: nxt = next(p for p in left if not p["parent"] or p["parent"] in {q["name"] for q in done}); done.append(nxt); left.remove(nxt)
    parts = done
    solver = wp.Rig(order)
    rig = {"size": SIZE, "scale": 1, "display": 0.8271, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": parts,
           "weapon": {"joint": "lantern", "tip": pt["lamp"][1]}, "reach": 0, "anims": warlock_anims.build(solver), "eyes": [eye(32.5), eye(36.5)], "fx_points": pt,
           "eye_colors": ["e01828", "ff9088", "8a0c18"], "ash_colors": {"ember": "2a9cf0", "fade": "12345a", "ash": "10101a"}, "dissolve_h": 370, "smears": [], "bursts": {}, "loops": LOOPS}
    rig["enter"] = {"path": warlock_enter.path(), "walks": True, "dim": [0.42, 0.01, 0.78, 0.42]}
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [], "fx": {"fire": wp.on(1.0)}}
    (out / "rig.json").write_text(json.dumps(rig, ensure_ascii=False)); root = next((p for p in Path(__file__).resolve().parents if (p / "tools/rig/slim_rig.py").exists()), None)
    if root: sys.path.insert(0, str(root / "tools" / "rig")); import slim_rig; slim_rig.slim_file(out / "rig.json")
    (out / "_enter.json").write_text(json.dumps(solver.lamp_way))   # where the flame is on his way in, for ../../fx/procession.py
    im = Image.fromarray(cut_parts.stack(pics)); im.crop((22, 2, 50, 30)).resize((168, 168), 0).save(out / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]), "rig.json", (out / "rig.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
