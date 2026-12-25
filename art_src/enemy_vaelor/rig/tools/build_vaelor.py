"""Build Vaelor's cut-out rig from the owner's kit (../../source, data copied from ~/Downloads/Vaelor - Kẻ Canh Giữ Vết Nứt/).

The kit is pixel art on the 128 grid: 19 parts cropped tight (hidden areas painted in), each with its place on the 128 canvas
(`atlas_frames[part].canvas_pos`) and its joint (`bones[].world_position`, the part's pivot). Stacked in `draw_order` they give the
reference picture back, so each part is only blown up G rig px per art px; the rig at rest IS the picture. The kit has no effect
markers: the sword tip, the eyes and the chest rune are measured from the parts (see FX_POINTS).
Usage: python -I build_vaelor.py <source dir> <out dir>   (then copy <out> into assets/sprites/units/enemy_vaelor/rig/ without _rest.png)
VAELOR_EXTRA=<a.py>:<b.py> adds work-in-progress skill modules (rig/tools/wip/), as VEYRATH_EXTRA does for Veyrath.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import vaelor_anims  # noqa: E402
import vaelor_hand  # noqa: E402
import vaelor_pose  # noqa: E402

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
G = 4                 # rig px per art px (as Malvok and Veyrath)
SIZE = 640            # rig viewport (square)
ANCHOR = (340, 600)   # canvas point under the feet = the unit's origin
ROOT_COL = 72         # art column of the kit's root bone (between the feet)
GROUND_ROW = 117      # the rear sole's last art row starts on the anchor line
DISPLAY = 0.8271      # same art pixel size as Malvok (owner, 2026-12-20)
# art-grid points measured on the parts: [bone, (col, row)]
FX_POINTS = {"sword_tip": ["sword", (5.0, 106.0)], "sword_mid": ["sword", (22.0, 95.0)], "sword_hilt": ["sword", (44.0, 76.0)],
             "chest_rune": ["torso", (68.0, 55.0)], "mouth": ["head", (57.0, 41.0)], "hand_front_claw": ["hand_front", (90.0, 82.0)],
             "ground_front": ["pelvis", (30.0, 117.0)]}
EYES = [(55.0, 33.5), (61.5, 33.5)]   # the two red eye pixels on the head part


def to_rig(x: float, y: float) -> list:
    return [round(float(ANCHOR[0] + (x - ROOT_COL) * G), 1), round(float(ANCHOR[1] + (y - GROUND_ROW) * G), 1)]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sk = json.loads((SRC / "skeleton_atlas.json").read_text())
    bones = {b["name"]: b for b in sk["bones"]}
    frames = sk["atlas_frames"]
    parts, rest = [], np.zeros((128, 128, 4), np.uint8)
    for z, name in enumerate(sk["draw_order"]):
        f = frames[name]
        a = np.asarray(Image.open(SRC / f["file"]).convert("RGBA")).copy()
        a[..., 3] = np.where(a[..., 3] > 128, 255, 0)   # binary alpha (only the blade had a few soft pixels)
        x0, y0 = int(f["canvas_pos"][0]), int(f["canvas_pos"][1])
        h, w = a.shape[:2]
        Image.fromarray(a, "RGBA").resize((w * G, h * G), Image.NEAREST).save(OUT / f"{name}.png")
        b = bones[name]
        parent = b["parent"] if b["parent"] not in (None, "root") else ""
        px, py = b["world_position"]
        parts.append({"name": name, "texture": f"{name}.png", "z": z, "parent": parent, "pivot": to_rig(px, py), "origin": to_rig(x0, y0)})
        m = a[..., 3] > 0
        rest[y0:y0 + h, x0:x0 + w][m] = a[m]
    ys, xs = np.nonzero(rest[..., 3])
    print("rest pose: rows %d-%d (%d tall), cols %d-%d" % (ys.min(), ys.max(), ys.max() - ys.min() + 1, xs.min(), xs.max()))
    Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(OUT / "_empty.png")
    parts.append({"name": "ground", "texture": "_empty.png", "z": 0, "parent": "", "pivot": list(ANCHOR), "origin": list(ANCHOR)})   # never moves: ground effects sit on it
    parts += vaelor_hand.add(OUT, parts, G)
    fx_points = {}
    for name, (bone, (cx, cy)) in FX_POINTS.items():
        bp = bones[bone]["world_position"]
        fx_points[name] = [bone, [round((cx - bp[0]) * G, 1), round((cy - bp[1]) * G, 1)]]
    hp = bones["head"]["world_position"]
    eyes = [[round((x - hp[0]) * G, 1), round((y - hp[1]) * G, 1)] for x, y in EYES]
    sizes = {p["name"]: Image.open(OUT / p["texture"]).size for p in parts}
    for p in parts:   # the parts' pixels, so the clips can keep the sword above the floor (vaelor_pose.Rig.lowest)
        ys, xs = np.nonzero(np.asarray(Image.open(OUT / p["texture"]))[..., 3] > 128)
        vaelor_pose.PIXELS[p["name"]] = [(x + 0.5 + p["origin"][0] - p["pivot"][0], y + 0.5 + p["origin"][1] - p["pivot"][1])
                                         for x, y in zip(xs[::3], ys[::3])]
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR),
           "grid": G, "parts": parts, "weapon": {"joint": "sword", "tip": fx_points["sword_tip"][1]}, "reach": 240,
           "anims": vaelor_anims.build({p["name"]: p for p in parts}, sizes, G),
           "eyes": eyes, "fx_points": fx_points,
           # EnemyRigFx: ember-red eyes; the death burns him to lava embers over black ash
           "eye_colors": ["ff3b2a", "ffd0a0", "ff6a2a"], "ash_colors": {"ember": "ff5a2a", "fade": "4a1410", "ash": "2a2224"},
           "dissolve_h": 420, "smears": [], "bursts": {}}
    for mod in vaelor_anims.EXTRA:   # a work-in-progress skill's own smears, bursts, points and rims (VAELOR_EXTRA)
        meta = getattr(mod, "META", {})
        rig["smears"] += meta.get("smears", [])
        rig["bursts"].update(meta.get("bursts", {}))
        rig["fx_points"].update(meta.get("fx_points", {}))
        if meta.get("rims"): rig.setdefault("rims", []).extend(meta["rims"])
        if meta.get("loops"): rig.setdefault("loops", []).extend(meta["loops"])   # EnemyRigFx: a looping kit sheet at a point while a param is up
    import vaelor_enter; rig["enter"] = vaelor_enter.META
    vaelor_hand.hide(rig["anims"])
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1, ensure_ascii=False))
    sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "rig"))
    import slim_rig
    slim_rig.slim_file(OUT / "rig.json")
    big = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    big.alpha_composite(Image.fromarray(rest, "RGBA").resize((128 * G, 128 * G), Image.NEAREST), tuple(int(v) for v in to_rig(0, 0)))
    big.save(OUT / "_rest.png")
    hb = parts[[p["name"] for p in parts].index("head")]
    hw, hh = sizes["head"]
    side = int(max(hw, hh) * 1.25) // G * G
    cx, cy = int(hb["origin"][0]) + hw // 2, int(hb["origin"][1]) + hh // 2
    big.crop((cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2)).save(OUT / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]), "eyes", eyes)


if __name__ == "__main__":
    main()
