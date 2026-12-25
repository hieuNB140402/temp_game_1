"""Build the Skullbeak's cut-out rig from the owner's one flat picture (../../source, data copied from ~/Downloads/quai_vat_chim/).

The picture is 108 x 95 art px on its own grid, a normal enemy's size on the 128 grid (spec 04: 90-100 rows at display 0.8271, G = 4 rig px
per art px, one art pixel = 3.31 pt). cut_parts.py cuts it into 18 parts; the joints below are ours. Clips: skullbeak_anims.py.
Usage: python -I build_skullbeak.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_skullbeak/rig/ without _*.png)
SKULLBEAK_EXTRA=<a.py>:<b.py> adds clip modules (build(rig, warn) -> {name: clip}, META).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cut_parts  # noqa: E402
import skullbeak_anims  # noqa: E402
import skullbeak_pose as vp  # noqa: E402

G = 4                 # rig px per art px
SIZE = 960            # rig viewport (square): room above for the flight
ANCHOR = (480, 880)   # canvas point under the feet = the unit's origin
FEET = (56.0, 91.0)   # the art point on it (between the feet; the far foot's front claw reaches 4 px lower)
DISPLAY = 0.8271
JOINTS = {   # part: (parent, joint in art px)
    "pelvis": ("", (60.0, 60.0)), "torso": ("pelvis", (60.0, 57.0)), "neck": ("torso", (44.0, 31.0)), "head": ("neck", (37.0, 32.0)),
    "jaw": ("head", (35.0, 38.0)), "tail": ("pelvis", (71.0, 62.0)),
    "wing_l_inner": ("torso", (36.0, 23.0)), "wing_l_outer": ("wing_l_inner", (24.5, 11.0)), "wing_l_tips": ("wing_l_outer", (9.0, 36.0)),
    "wing_r_inner": ("torso", (58.0, 26.0)), "wing_r_outer": ("wing_r_inner", (69.0, 8.0)), "wing_r_tips": ("wing_r_outer", (94.0, 36.0)),
    "thigh_l": ("pelvis", (50.0, 60.0)), "tarsus_l": ("thigh_l", (47.0, 74.0)), "foot_l": ("tarsus_l", (42.0, 83.0)),
    "thigh_r": ("pelvis", (67.0, 60.0)), "tarsus_r": ("thigh_r", (75.5, 75.0)), "foot_r": ("tarsus_r", (76.0, 86.0)),
}
FX_POINTS = {"chest": ("torso", (52.0, 38.0)), "head_top": ("head", (33.0, 25.0)), "mouth": ("jaw", (25.0, 47.0)), "beak": ("head", (18.0, 48.0)),
             "eye": ("head", (31.0, 34.5)), "ground_mid": ("foot_l", (56.0, 91.0)), "wing_l_wrist": ("wing_l_outer", (24.0, 9.0)),
             "wing_r_wrist": ("wing_r_outer", (69.0, 6.0)), "wing_l_tip": ("wing_l_tips", (10.0, 71.0)), "wing_r_tip": ("wing_r_tips", (97.0, 71.0)),
             "wing_l_mid": ("wing_l_outer", (12.0, 34.0)), "wing_r_mid": ("wing_r_outer", (90.0, 34.0))}


def to_rig(x: float, y: float) -> list:
    return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    art, _, pics, _ = cut_parts.cut(src / "front_grid.png")
    parts, rest = [], np.zeros_like(art)
    for n in cut_parts.Z:
        a = pics[n]
        ys, xs = np.nonzero(a[..., 3])
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        Image.fromarray(a[y0:y1, x0:x1]).resize((int(x1 - x0) * G, int(y1 - y0) * G), Image.NEAREST).save(out / f"{n}.png")
        par, joint = JOINTS[n]
        parts.append({"name": n, "texture": f"{n}.png", "z": len(parts), "parent": par, "pivot": to_rig(*joint), "origin": to_rig(int(x0), int(y0))})
        rest[a[..., 3] > 0] = a[a[..., 3] > 0]
        jx, jy = joint
        vp.PIXELS[n] = [((x + 0.5 - jx) * G, (y + 1.0 - jy) * G) for x, y in zip(xs.tolist(), ys.tolist())]
    print("rest pose vs the owner's picture: %d px off" % int((np.abs(rest.astype(int) - art).max(-1) > 0).sum()))
    points = {k: [p, [round((x - JOINTS[p][1][0]) * G, 1), round((y - JOINTS[p][1][1]) * G, 1)]] for k, (p, (x, y)) in FX_POINTS.items()}
    order = {p["name"]: p for p in parts}
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G,
           "parts": parts, "weapon": {"joint": "head", "tip": points["beak"][1]}, "reach": 230, "anims": skullbeak_anims.build(order),
           "eyes": [points["eye"][1]], "eye_colors": ["d01828", "ff8070", "8a1020"], "ash_colors": {"ember": "5a1a28", "fade": "1c1c28", "ash": "0c0b12"},
           "dissolve_h": 420, "fx_points": points, "smears": [], "bursts": {}}
    for mod in skullbeak_anims.EXTRA:
        meta = getattr(mod, "META", {})
        rig["smears"] += meta.get("smears", [])
        rig["bursts"].update(meta.get("bursts", {}))
        rig["fx_points"].update(meta.get("fx_points", {}))
        if meta.get("enter"): rig["enter"] = meta["enter"]
        for key in ("rims", "loops"):
            if meta.get(key): rig.setdefault(key, []).extend(meta[key])
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": []}
    (out / "rig.json").write_text(json.dumps(rig, separators=(",", ":"), ensure_ascii=False) + "\n")
    im = Image.fromarray(art)
    im.crop((8, 14, 58, 64)).resize((200, 200), Image.NEAREST).save(out / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]))


if __name__ == "__main__":
    main()
