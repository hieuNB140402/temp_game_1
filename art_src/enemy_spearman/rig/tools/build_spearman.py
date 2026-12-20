"""Build the Gargoyle Spearman's cut-out rig from the owner's kit (../../source, data copied from ~/Downloads/gargoyle_spearman_rig_b256/).

The kit is pixel art on a 64 grid (a normal enemy at the hero's x1.5, like the Gargoyle: G = 6 rig px per art px at display 0.8271).
Its 14 parts are drawn on the full 64 canvas (parts_aligned/); stacked in the slots' z order they give source_gargoyle.png back.
gargoyle_skeleton.json `bones` give each joint's rest_pos in its parent's space from the root at origin_in_source; a slot names its
bone (the torso is drawn on the pelvis bone, so the rig's "torso" part is that joint). The legs hang from the root, not the pelvis.
The kit's clips are converted by spearman_anims.py. Usage: python -I build_spearman.py <source dir> <out dir>   (copy <out> to
assets/sprites/units/enemy_spearman/rig/ without _rest.png). SPEARMAN_EXTRA=<a.py>:<b.py> adds clip modules (build(rig, warn), META).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import spearman_anims  # noqa: E402
import spearman_pose  # noqa: E402

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
G = 6                 # rig px per art px: the hero's x1.5 (owner, 2026-12-20)
SIZE = 832            # rig viewport (square): room for the long spear thrust (left) and the fall (right)
ANCHOR = (460, 640)   # canvas point under the feet = the unit's origin
GROUND = 61.0         # art row on the anchor line (the front sole's last row; the Gargoyle's too)
DISPLAY = 0.8271      # with G 6: one art pixel = 4.96 pt, the samurai's
# art-grid points measured on the parts: [bone, (col, row)]
FX_POINTS = {"spear_tip": ["spear", (4.0, 2.0)], "spear_mid": ["spear", (7.0, 14.0)], "chest": ["torso", (32.0, 31.0)],
             "head_top": ["head", (29.0, 6.0)], "mouth": ["head", (25.0, 19.0)], "claw": ["arm_left_forearm", (46.0, 47.0)],
             "ground_mid": ["leg_right", (33.0, 60.0)]}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sk = json.loads((SRC / "gargoyle_skeleton.json").read_text())
    ox, oy = sk["origin_in_source"]
    bones = {b["name"]: b for b in sk["bones"]}

    def canvas(n: str) -> tuple:
        b = bones[n]
        x, y = b["rest_pos"]
        if b["parent"]:
            px, py = canvas(b["parent"])
            return px + x, py + y
        return ox + x, oy + y

    def to_rig(x: float, y: float) -> list:
        return [round(float(ANCHOR[0] + (x - ox) * G), 1), round(float(ANCHOR[1] + (y - GROUND) * G), 1)]

    slots = sorted(sk["slots"], key=lambda s: int(s["z_index"]))
    part_of = {s["bone"]: s["name"] for s in slots}   # bone -> the part drawn on it ("pelvis" -> "torso")
    parts, rest = [], np.zeros((64, 64, 4), np.uint8)
    for z, s in enumerate(slots):
        name, bone = s["name"], s["bone"]
        a = np.asarray(Image.open(SRC / "parts_aligned" / f"{name}.png").convert("RGBA")).copy()
        a[..., 3] = np.where(a[..., 3] > 128, 255, 0)
        ys, xs = np.nonzero(a[..., 3])
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        Image.fromarray(a[y0:y1, x0:x1], "RGBA").resize(((x1 - x0) * G, (y1 - y0) * G), Image.NEAREST).save(OUT / f"{name}.png")
        par = bones[bone]["parent"]
        parent = part_of.get(par, "") if par not in (None, "root") else ""
        parts.append({"name": name, "texture": f"{name}.png", "z": z, "parent": parent, "pivot": to_rig(*canvas(bone)), "origin": to_rig(x0, y0)})
        m = a[..., 3] > 0
        rest[m] = a[m]
    ref = np.asarray(Image.open(SRC / "source_gargoyle.png").convert("RGBA"))
    om = ref[..., 3] > 128
    off = int(((rest[..., 3] > 0) != om).sum() + (om & (np.abs(rest[..., :3].astype(int) - ref[..., :3]).max(-1) > 0)).sum())
    print("rest pose vs source_gargoyle.png: %d px off" % off)
    fx_points = {}
    for name, (part, (cx, cy)) in FX_POINTS.items():
        bone = next(b for b, p in part_of.items() if p == part)
        bx, by = canvas(bone)
        fx_points[name] = [part, [round((cx - bx) * G, 1), round((cy - by) * G, 1)]]
    sizes = {p["name"]: Image.open(OUT / p["texture"]).size for p in parts}
    for p in parts:
        ys, xs = np.nonzero(np.asarray(Image.open(OUT / p["texture"]).convert("RGBA"))[..., 3] > 128)
        spearman_pose.PIXELS[p["name"]] = [(x + 0.5 + p["origin"][0] - p["pivot"][0], y + 0.5 + p["origin"][1] - p["pivot"][1])
                                           for x, y in zip(xs[::2], ys[::2])]
    spearman_anims.PART_OF.update(part_of)
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR),
           "grid": G, "parts": parts, "weapon": {"joint": "spear", "tip": fx_points["spear_tip"][1]}, "reach": 320,
           "anims": spearman_anims.build({p["name"]: p for p in parts}, sizes, G),
           "eyes": [], "fx_points": fx_points,
           # EnemyRigFx: the death crumbles him to grey stone dust (as the Gargoyle)
           "eye_colors": ["ffd27a", "fff2c8", "ffb04a"], "ash_colors": {"ember": "a89c8e", "fade": "5a524c", "ash": "34302d"},
           "dissolve_h": 370, "smears": [], "bursts": {}}
    for mod in spearman_anims.EXTRA:   # a module's own smears, bursts, points, rims and sheet loops
        meta = getattr(mod, "META", {})
        rig["smears"] += meta.get("smears", [])
        rig["bursts"].update(meta.get("bursts", {}))
        rig["fx_points"].update(meta.get("fx_points", {}))
        for key in ("rims", "loops"):
            if meta.get(key): rig.setdefault(key, []).extend(meta[key])
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": []}   # the kit's own pose, still (RigView's default clip)
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1, ensure_ascii=False))
    big = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    big.alpha_composite(Image.fromarray(rest, "RGBA").resize((64 * G, 64 * G), Image.NEAREST), tuple(int(v) for v in to_rig(0, 0)))
    big.save(OUT / "_rest.png")
    hb = next(p for p in parts if p["name"] == "head")
    hw, hh = sizes["head"]
    side = int(max(hw, hh) * 1.25) // G * G
    cx, cy = int(hb["origin"][0]) + hw // 2, int(hb["origin"][1]) + hh // 2
    big.crop((cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2)).save(OUT / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]))


if __name__ == "__main__":
    main()
