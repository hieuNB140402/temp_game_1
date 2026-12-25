"""Build the Gargoyle's cut-out rig from the owner's kit (../../source, data copied from ~/Downloads/gargoyle_rig_package/).

The kit is pixel art on a 64 grid (a normal enemy at the hero's own x1.5: G = 6 rig px per art px at display 0.8271, one art pixel =
4.96 pt, like the samurai). Its 16 parts are drawn on the full 64 canvas (parts_canvas64/, hidden areas painted in); stacked in the
slots' z order they give source/gargoyle_original.png back. Joints and parents come from skeleton.json `bones` (canvas_pos); the
pelvis is a joint with no picture (a transparent pixel here). The kit's own clips (skeleton.json `animations`) are converted by
gargoyle_anims.py. Usage: python -I build_gargoyle.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_gargoyle/rig/
without _rest.png). GARGOYLE_EXTRA=<a.py>:<b.py> adds work-in-progress clip modules (their build(rig, warn) and META).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import gargoyle_anims  # noqa: E402
import gargoyle_pose  # noqa: E402

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
G = 6                 # rig px per art px: the hero's x1.5 (owner, 2026-12-20)
SIZE = 704            # rig viewport (square): room for the thrust and the fall
ANCHOR = (400, 640)   # canvas point under the feet = the unit's origin
ROOT = (34.0, 61.0)   # the kit's root (between the feet, on the ground line)
DISPLAY = 0.8271      # with G 6: one art pixel = 4.96 pt, the samurai's
# art-grid points measured on the parts: [bone, (col, row)]
FX_POINTS = {"dagger_tip": ["dagger", (3.0, 20.0)], "dagger_mid": ["dagger", (8.0, 30.0)], "chest": ["torso", (33.0, 31.0)],
             "head_top": ["head", (28.0, 4.0)], "mouth": ["head", (25.0, 18.0)], "claw": ["arm_left_forearm", (49.0, 47.0)],
             "ground_mid": ["pelvis", (34.0, 60.0)]}
ANKLES = {"leg_right_shin": (22.0, 56.0), "leg_left_shin": (43.0, 57.0)}   # where the foot meets the shin, for leg IK


def to_rig(x: float, y: float) -> list:
    return [round(float(ANCHOR[0] + (x - ROOT[0]) * G), 1), round(float(ANCHOR[1] + (y - ROOT[1]) * G), 1)]


def _web(a: np.ndarray) -> None:
    """The kit's far wing has a hole between its root and its membrane (hidden by the mantle at rest): sky shows through as soon as
    the wing or the chest turns. Fill it with the membrane's own dark tones."""
    tones = [(51, 50, 52), (43, 43, 46), (60, 57, 57)]
    for y in range(18, 29):
        xs = np.nonzero(a[y, 35:47, 3])[0] + 35
        if len(xs) < 2: continue
        for x in range(xs.min(), xs.max()):
            if a[y, x, 3] == 0: a[y, x] = (*tones[(x + (y // 3)) % 3], 255)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sk = json.loads((SRC / "skeleton.json").read_text())
    bones = {b["name"]: b for b in sk["bones"]}
    slots = sorted(sk["slots"], key=lambda s: int(s["z_index"]))
    parts, rest = [], np.zeros((64, 64, 4), np.uint8)
    Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(OUT / "_empty.png")
    pb = bones["pelvis"]
    parts.append({"name": "pelvis", "texture": "_empty.png", "z": 0, "parent": "", "pivot": to_rig(*pb["canvas_pos"]), "origin": to_rig(*pb["canvas_pos"])})
    parts.append({"name": "ground", "texture": "_empty.png", "z": 0, "parent": "", "pivot": list(ANCHOR), "origin": list(ANCHOR)})   # never moves: ground effects sit on it
    for z, s in enumerate(slots):
        name = s["name"]
        a = np.asarray(Image.open(SRC / "parts_canvas64" / f"{name}.png").convert("RGBA")).copy()
        a[..., 3] = np.where(a[..., 3] > 128, 255, 0)
        if name == "wing_left": _web(a)
        ys, xs = np.nonzero(a[..., 3])
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        Image.fromarray(a[y0:y1, x0:x1], "RGBA").resize(((x1 - x0) * G, (y1 - y0) * G), Image.NEAREST).save(OUT / f"{name}.png")
        b = bones[s["bone"]]
        parent = b["parent"] if b["parent"] not in (None, "root") else ""
        parts.append({"name": name, "texture": f"{name}.png", "z": z + 1, "parent": parent, "pivot": to_rig(*b["canvas_pos"]), "origin": to_rig(x0, y0)})
        m = a[..., 3] > 0
        rest[m] = a[m]
    ref = np.asarray(Image.open(SRC / "source" / "gargoyle_original.png").convert("RGBA"))
    om = ref[..., 3] > 128
    off = int(((rest[..., 3] > 0) != om).sum() + (om & (np.abs(rest[..., :3].astype(int) - ref[..., :3]).max(-1) > 0)).sum())
    print("rest pose vs gargoyle_original.png: %d px off" % off)
    fx_points = {}
    for name, (bone, (cx, cy)) in FX_POINTS.items():
        bp = bones[bone]["canvas_pos"]
        fx_points[name] = [bone, [round((cx - bp[0]) * G, 1), round((cy - bp[1]) * G, 1)]]
    for shin, (cx, cy) in ANKLES.items():
        gargoyle_pose.ANKLE[shin] = tuple(to_rig(cx, cy))
    sizes = {p["name"]: Image.open(OUT / p["texture"]).size for p in parts}
    for p in parts:
        ys, xs = np.nonzero(np.asarray(Image.open(OUT / p["texture"]).convert("RGBA"))[..., 3] > 128)
        gargoyle_pose.PIXELS[p["name"]] = [(x + 0.5 + p["origin"][0] - p["pivot"][0], y + 0.5 + p["origin"][1] - p["pivot"][1])
                                           for x, y in zip(xs[::2], ys[::2])]
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR),
           "grid": G, "parts": parts, "weapon": {"joint": "dagger", "tip": fx_points["dagger_tip"][1]}, "reach": 200,
           "anims": gargoyle_anims.build({p["name"]: p for p in parts}, sizes, G),
           "eyes": [], "fx_points": fx_points,
           # EnemyRigFx: the death crumbles him to grey stone dust
           "eye_colors": ["ffd27a", "fff2c8", "ffb04a"], "ash_colors": {"ember": "a89c8e", "fade": "5a524c", "ash": "34302d"},
           "dissolve_h": 360, "smears": [], "bursts": {}}
    for mod in gargoyle_anims.EXTRA:   # a module's own smears, bursts, points, rims and sheet loops
        meta = getattr(mod, "META", {})
        rig["smears"] += meta.get("smears", [])
        rig["bursts"].update(meta.get("bursts", {}))
        rig["fx_points"].update(meta.get("fx_points", {}))
        if meta.get("enter"): rig["enter"] = meta["enter"]
        for key in ("rims", "loops"):
            if meta.get(key): rig.setdefault(key, []).extend(meta[key])
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1, ensure_ascii=False))
    sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "rig"))
    import slim_rig
    slim_rig.slim_file(OUT / "rig.json")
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
