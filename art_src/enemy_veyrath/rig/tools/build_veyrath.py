"""Build Veyrath's cut-out rig from the owner's kit (../../source, copied from ~/Downloads/Veyrath — Sứ Giả Hắc Dực/).

The kit is already pixel art on the 128 grid: every part is a full 128 x 128 canvas, hidden areas painted in, and the parts stacked in the
skeleton's draw_order give back demon_128.png pixel for pixel. So each part is only cropped and blown up G rig px per art px; the rig at
rest IS the reference picture. Joints, parents and draw order come from atlas/demon_skeleton.json, effect points from its markers.
Usage: python -I build_veyrath.py <source dir> <out dir>   (then copy <out> into assets/sprites/units/enemy_veyrath/rig/ without _rest.png)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import veyrath_anims  # noqa: E402
import veyrath_clean  # noqa: E402
import veyrath_hand  # noqa: E402
import veyrath_matte  # noqa: E402
import veyrath_pose  # noqa: E402
import veyrath_tail  # noqa: E402

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
G = 4                 # rig px per art px (as Malvok)
SIZE = 640            # rig viewport (square)
ANCHOR = (340, 600)   # canvas point under the feet = the unit's origin
ROOT_COL = 64         # art column whose left edge sits on the anchor (between the feet)
GROUND_ROW = 118      # the soles' last art row starts on the anchor line (as Malvok's)
DISPLAY = 0.8271      # same art pixel size as Malvok (owner, 2026-12-20)
SOFT = {"scythe_fx"}  # the blade's mist keeps its soft alpha; every other part is binary at alpha 128 (as the kit's own assembly)


def to_rig(x: float, y: float) -> list:
    return [round(float(ANCHOR[0] + (x - ROOT_COL) * G), 1), round(float(ANCHOR[1] + (y - GROUND_ROW) * G), 1)]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sk = json.loads((SRC / "atlas/demon_skeleton.json").read_text())
    bones = {b["name"]: b for b in sk["bones"]}
    ref = np.asarray(Image.open(SRC / "demon_128.png").convert("RGBA"))
    parts, rest = [], np.zeros((128, 128, 4), np.uint8)
    cells = {}
    for name in sk["draw_order"]:
        a = np.asarray(Image.open(SRC / "parts_128x128" / f"{name}.png").convert("RGBA")).copy()
        if name not in SOFT:
            a[..., 3] = np.where(a[..., 3] > 128, 255, 0)
        cells[name] = a
    veyrath_clean.fix(cells); veyrath_matte.fix(cells)
    Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(OUT / "_empty.png")
    parts.append({"name": "ground", "texture": "_empty.png", "z": 0, "parent": "", "pivot": list(ANCHOR), "origin": list(ANCHOR)})   # never moves: ground effects sit on it
    for z, name in enumerate(sk["draw_order"]):
        a = cells[name]
        ys, xs = np.nonzero(a[..., 3])
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = a[y0:y1, x0:x1]
        Image.fromarray(crop, "RGBA").resize(((x1 - x0) * G, (y1 - y0) * G), Image.NEAREST).save(OUT / f"{name}.png")
        b = bones[name]
        parent = b["parent"] if b["parent"] not in (None, "root") else ""
        parts.append({"name": name, "texture": f"{name}.png", "z": z, "parent": parent,
                      "pivot": to_rig(b["world_pos"]["x"], b["world_pos"]["y"]), "origin": to_rig(x0, y0)})
        m = a[..., 3] > 128
        rest[m] = a[m]
    parts += veyrath_hand.add(OUT, parts, G) + veyrath_tail.add(OUT, parts, G, ANCHOR)      # drawn parts, hidden unless a clip shows them
    om = ref[..., 3] > 128
    off = int(((rest[..., 3] > 0) != om).sum() + (om & (np.abs(rest[..., :3].astype(int) - ref[..., :3]).max(-1) > 0)).sum())
    print("rest pose vs demon_128.png: %d px off" % off)
    fx_points = {}
    for m in sk["markers"]:
        b = bones[m["bone"]]
        fx_points[m["name"]] = [m["bone"] if m["bone"] != "root" else "pelvis",
                                [round((m["world_pos"]["x"] - b["world_pos"]["x"]) * G, 1), round((m["world_pos"]["y"] - b["world_pos"]["y"]) * G, 1)]]
    if fx_points["ground_front"][0] == "pelvis":   # a root marker: keep it on the ground, in pelvis space
        pv = bones["pelvis"]["world_pos"]
        fx_points["ground_front"][1] = [round((18.0 - pv["x"]) * G, 1), round((114.0 - pv["y"]) * G, 1)]
    head = bones["head"]["world_pos"]
    eyes = [[round((m["world_pos"]["x"] - head["x"]) * G, 1), round((m["world_pos"]["y"] - head["y"]) * G, 1)]
            for m in sk["markers"] if m["name"].startswith("eye_glow")]
    tip = fx_points["scythe_tip"][1]
    fx_points["scythe_blade_mid"] = ["scythe", [-92.0, 52.0]]   # halfway up the blade's edge: the smears run from here to the tip
    sizes = {p["name"]: Image.open(OUT / p["texture"]).size for p in parts}
    for p in parts:   # the parts' pixels, so the clips can keep the scythe above the floor (veyrath_pose.Rig.lowest)
        ys, xs = np.nonzero(np.asarray(Image.open(OUT / p["texture"]))[..., 3] > 128)
        veyrath_pose.PIXELS[p["name"]] = [(x + 0.5 + p["origin"][0] - p["pivot"][0], y + 0.5 + p["origin"][1] - p["pivot"][1])
                                          for x, y in zip(xs[::3], ys[::3])]
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR),
           "grid": G, "parts": parts, "weapon": {"joint": "scythe", "tip": tip}, "reach": 240,
           "anims": veyrath_anims.build({p["name"]: p for p in parts}, sizes, G),
           "eyes": eyes, "fx_points": fx_points,
           # EnemyRigFx: violet eyes, and the death burns him to violet embers over dark ash, from above the wing tips down
           "eye_colors": ["c84bff", "f4d6ff", "d440ff"], "ash_colors": {"ember": "e04a8c", "fade": "5a1f6e", "ash": "3a2c3f"},
           "dissolve_h": 390,
           # the blade's smears (EnemyRigFx): pink on the first cut of Luoi Hai Doi Hac Khi, violet on the hook back up
           "smears": [{"param": "slash1", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 6, "outer": "ff4d9b", "inner": "5a1f6e"},
                      {"param": "slash2", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 6, "outer": "c84bff", "inner": "2a1038"}],
           "bursts": {"bite": {"kind": "slam", "at": "tip"}, "drag": {"kind": "scrape", "at": "tip"}}}
    for mod in veyrath_anims.EXTRA:   # a work-in-progress skill's own smears, bursts and points (VEYRATH_EXTRA)
        meta = getattr(mod, "META", {})
        rig["smears"] += meta.get("smears", [])
        rig["bursts"].update(meta.get("bursts", {}))
        rig["fx_points"].update(meta.get("fx_points", {}))
        rig.setdefault("loops", []).extend(meta.get("loops", []))
        if meta.get("rims"): rig.setdefault("rims", []).extend(meta["rims"])   # EnemyRigRim (skill 2's tail; its clips carry them too)
    import veyrath_enter
    rig["enter"] = veyrath_enter.RIG   # UnitEntrance
    veyrath_hand.hide(rig["anims"]); veyrath_tail.hide(rig["anims"])
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1, ensure_ascii=False))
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
