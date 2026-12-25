"""Build the Black Tide Caller's cut-out rig from the owner's two pictures (../../source): 64 x 64 art px at the hero's pixel (G = 6 rig px per art px at display 0.8271 = 4.96
pt). cut_parts.py cuts the 27 parts, the joints below are ours; clips: cantor_anims.py. The black moon on the staff is a looped sheet (../../fx/tide.py), so it is not a part.
Usage: python -I build_cantor.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_eclipse_cantor/rig/)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cantor_anims  # noqa: E402
import cantor_enter  # noqa: E402
import cantor_pose as cp  # noqa: E402
import cut_parts  # noqa: E402

G = 6
SIZE = 832
ANCHOR = (440, 660)
FEET = (36.0, 61.0)
VFX = "res://assets/sprites/vfx/enemy_eclipse_cantor/"
JOINTS = {"ground": ("", FEET), "hip": ("", (35.0, 38.0)), "hips": ("hip", (35.0, 38.0)), "torso": ("hip", (35.0, 37.0)), "head": ("torso", (35.0, 23.0)), "cape_l": ("torso", (31.0, 25.0)), "cape_r": ("torso", (40.0, 25.0)),
          "thigh_l": ("hip", cp.LEGS["l"][3]), "shin_l": ("hip", cp.LEGS["l"][4]), "foot_l": ("", cp.LEGS["l"][5]), "thigh_r": ("hip", cp.LEGS["r"][3]), "shin_r": ("hip", cp.LEGS["r"][4]), "foot_r": ("", cp.LEGS["r"][5]),
          "robe_l": ("hip", (30.0, 38.0)), "robe_m": ("hip", (34.0, 38.0)), "robe_r": ("hip", (39.0, 38.0)), "pad_l": ("torso", (28.0, 24.0)), "pad_r": ("torso", (41.0, 24.0)),
          "arm_upper": ("torso", cp.SHOULDER), "arm_fore": ("arm_upper", cp.ELBOW), "arm_hand": ("arm_fore", cp.WRIST), "staff": ("arm_hand", cp.GRIP),
          "free_upper": ("torso", (45.5, 26.0)), "free_fore": ("free_upper", (47.0, 32.0)), "free_hand": ("free_fore", (47.0, 38.5)),
          "cast_upper": ("torso", (43.5, 28.5)), "cast_fore": ("cast_upper", (49.0, 30.0)), "cast_hand": ("cast_fore", (54.5, 30.0))}
POINTS = {"chest": ("torso", (34.0, 30.0)), "head_top": ("head", (35.0, 4.0)), "halo": ("head", (36.0, 3.5)), "moon": ("staff", (10.0, 14.5)), "palm": ("cast_hand", (62.0, 29.0)), "base": ("ground", FEET),
          "staff_foot": ("staff", (17.0, 60.5)), "knee": ("ground", (34.0, 61.0)), "back": ("torso", (38.0, 22.0))}
LOOPS = [{"param": p, "sheet": VFX + n, "at": at, "loop": loop, "level": True, **({"z": z} if z else {})} for p, n, at, loop, z in (
    ("pool", "tide_pool", "base", True, -20), ("still", "tide_still", "base", True, -20), ("drain", "tide_drain", "base", False, -20), ("rise", "tide_rise", "base", False, -20), ("drip", "tide_drop", "moon", True, -19), ("lift", "tide_lift_b", "base", False, -19),
    ("moon", "staff_moon", "moon", True, 0), ("flare", "moon_flare", "moon", True, 0), ("dry", "moon_dry", "moon", True, 0), ("lift", "tide_lift_f", "base", False, 0), ("spark", "tide_hit", "chest", False, 0), ("splash", "tide_splash", "base", False, 0), ("daze", "tide_daze", "halo", True, 0),
    ("take", "tide_take", "base", False, 0), ("sw1", "swing_1", "base", False, 0), ("sw2", "swing_2", "base", False, 0))]
PAD = 9   # empty cells round a cloth part, for its waves to move into
CLOTH = {"cape_l": (4, 27, 1.5, 0.9, 2.5, 0.0), "cape_r": (4, 27, 1.8, 1.1, 2.5, 0.9), "robe_l": (3, 17, 0.8, 0.5, 2.9, 1.6), "robe_m": (3, 17, 0.8, 0.4, 2.9, 2.4), "robe_r": (3, 17, 0.9, 0.6, 2.9, 3.1)}   # top, rows, sway, lift, speed, phase


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


cp.Rig.at = staticmethod(to_rig)


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    _, _, pics, _ = cut_parts.cut(src); parts = []; Image.new("RGBA", (1, 1)).save(out / "_empty.png")
    for n in ["ground", "hip"] + [z for z in cut_parts.Z if z != "orb"]:
        par, joint = JOINTS[n]
        if n not in pics: parts.append({"name": n, "texture": "_empty.png", "z": 0, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(*joint)}); continue
        a = pics[n]; ys, xs = np.nonzero(a[..., 3]); x0, y0 = int(xs.min()), int(ys.min()); c = a[y0:ys.max() + 1, x0:xs.max() + 1]
        if n in CLOTH: c = np.pad(c, ((PAD, PAD), (PAD, PAD), (0, 0))); x0 -= PAD; y0 -= PAD
        Image.fromarray(c).resize((c.shape[1] * G, c.shape[0] * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": len(parts) - 14, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
    pt = {k: [p, [round((x - JOINTS[p][1][0]) * G, 1), round((y - JOINTS[p][1][1]) * G, 1)]] for k, (p, (x, y)) in POINTS.items()}
    eye = lambda x: [round((x - 35.0) * G, 1), round((17.0 - 23.0) * G, 1)]
    done, left = [], list(parts)   # parents first (CutoutRig joins them in four passes only); z stays the drawing order
    while left: nxt = next(p for p in left if not p["parent"] or p["parent"] in {q["name"] for q in done}); done.append(nxt); left.remove(nxt)
    rig = {"size": SIZE, "scale": 1, "display": 0.8271, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": done,
           "weapon": {"joint": "staff", "tip": pt["moon"][1]}, "reach": 0, "swaps": {"free_" + b: ["free_" + b, "cast_" + b] for b in ("upper", "fore", "hand")}, "anims": cantor_anims.build(cp.Rig({p["name"]: p for p in done})),
           "eyes": [eye(32.0), eye(35.0)], "fx_points": pt, "eye_colors": ["a03cff", "f4e8ff", "5a1c9c"], "ash_colors": {"ember": "a04ce8", "fade": "2c1048", "ash": "100c18"}, "dissolve_h": 370, "smears": [], "bursts": {}, "loops": LOOPS, "cloth": {n: dict(zip(("top", "rows", "sway", "lift", "speed", "phase"), (v[0] + PAD, *v[1:]))) for n, v in CLOTH.items()}}
    rig["enter"] = {"path": cantor_enter.path(), "dim": [0.34, 0.01, 0.72, 0.4], "shakes": [[0.71, 6, 0.18]]}
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [], "fx": {"moon": cp.on(1.0)}}
    (out / "rig.json").write_text(json.dumps(rig, ensure_ascii=False)); root = next((p for p in Path(__file__).resolve().parents if (p / "tools/rig/slim_rig.py").exists()), None)
    if root: sys.path.insert(0, str(root / "tools" / "rig")); import slim_rig; slim_rig.slim_file(out / "rig.json")
    im = Image.fromarray(cut_parts.stack(pics, cut_parts.CAST)); im.crop((21, 2, 49, 30)).resize((168, 168), 0).save(out / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]), "rig.json", (out / "rig.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
