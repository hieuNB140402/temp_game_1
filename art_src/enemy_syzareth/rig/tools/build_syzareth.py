"""Build Syzareth's cut-out rig: one skeleton, two sets of pictures (RigForm: the black "total" beside rig.json, the gold and silver "twin" in twin/).
The pictures are on the common 128 grid (source/total.png, twin.png, made by twin.py from the 124 x 124 figure the owner approved): G = 4 rig px per art px.
Usage: python -I build_syzareth.py <source dir> <out dir>    (copy <out> to assets/sprites/units/enemy_syzareth/rig/ without _*.png)
SYZARETH_EXTRA=<a.py>:<b.py> adds clip modules (build(rig, warn) -> {name: clip}, META)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cut_parts as cp  # noqa: E402
import flames  # noqa: E402
import syzareth_anims  # noqa: E402
import syzareth_pose as vp  # noqa: E402

G = 4
SIZE = 1000
ANCHOR = (500, 860)    # canvas point under the feet = the unit's origin
FEET = (61.0, 122.0)   # the point on it, in art px like the joints
DISPLAY = 0.8271
FX_POINTS = {"chest": ("torso", (57, 52)), "core": ("core", (56, 53)), "head_top": ("head", (57, 24)), "mouth": ("jaw", (56, 41)), "ground_mid": ("ground", (61, 122)),
             "claw_l": ("hand_l", (39, 88)), "claw_r": ("hand_r", (79, 87)), "tail_tip": ("tail_c", (97, 80)), "knee_l": ("thigh_l", (50, 97)), "knee_r": ("thigh_r", (69, 98)),
             "cuff_l": ("hand_l", (49.5, 89.5)), "cuff_r": ("hand_r", (70.5, 90.0)), "wing_l_root": ("wing_l_arm", (55.5, 69.75)), "wing_r_root": ("wing_r_arm", (68.5, 69.75)), "wing_l_wrist": ("wing_l_arm", (42, 18)), "wing_r_wrist": ("wing_r_arm", (76, 17)), "wing_l_tip": ("wing_l_tip", (12, 37)), "wing_r_tip": ("wing_r_tip", (117, 37))}
SHROUD = {"total": {"rim": ["f8741c", "f8741c"], "pool": ["2c0a0c", "2c0a0c"], "air": ["2a0b0d", "2a0b0d"], "drip": ["4a1012", "4a1012"]},      # coals under ash
          "twin": {"rim": ["ffc454", "c6d2f4"], "pool": ["4a2408", "1e1a44"], "air": ["4a2a0c", "1c1a42"], "drip": ["8a4a12", "3a3678"]}}        # the sun's side, the moon's
EYES = [(53.5, 35.0), (58.0, 34.5)]


def to_rig(x: float, y: float) -> list:   # x, y in art px
    return [round(ANCHOR[0] + (x - FEET[0]) * cp.K * G, 1), round(ANCHOR[1] + (y - FEET[1]) * cp.K * G, 1)]


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    (out / "twin").mkdir(parents=True, exist_ok=True)
    pics, art = {}, {}
    for f in cp.FORMS:
        art[f] = cp.load(src, f)
        pics[f] = cp.cut(art[f])[1]
        print(f, "rest pose vs the owner's picture: %d px off" % int((np.abs(cp.rest(pics[f]).astype(int) - art[f]).max(-1) > 0).sum()))
    Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(out / "ground.png"); Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(out / "twin/ground.png")
    parts = [{"name": "ground", "texture": "ground.png", "z": 0, "parent": "", "pivot": list(ANCHOR), "origin": list(ANCHOR)}]
    moved = {}
    for n in cp.Z:
        par, joint, _ = cp.JOINTS[n]
        org = {}
        for f in cp.FORMS:
            fr = flames.frames(pics[f][n], f, n) if n in flames.PARTS else [pics[f][n]]
            solid = np.any([a[..., 3] > 0 for a in fr], axis=0)
            ys, xs = np.nonzero(solid)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            strip = np.concatenate([a[y0:y1, x0:x1] for a in fr], axis=1)
            Image.fromarray(strip).resize((strip.shape[1] * G, strip.shape[0] * G), Image.NEAREST).save(out / ("" if f == "total" else "twin") / f"{n}.png")
            org[f] = to_rig(x0 / cp.K, y0 / cp.K)
            if f == "total":
                a = pics[f][n]; ys, xs = np.nonzero(a[..., 3])
                vp.PIXELS[n] = [((x + 0.5 - joint[0] * cp.K) * G, (y + 1.0 - joint[1] * cp.K) * G) for x, y in zip(xs.tolist(), ys.tolist())]
        parts.append({"name": n, "texture": f"{n}.png", "z": len(parts), "parent": par, "pivot": to_rig(*joint), "origin": org["total"]})
        if org["twin"] != org["total"]: moved[n] = org["twin"]
    order = {p["name"]: p for p in parts}
    deep = lambda n: 1 + deep(order[n]["parent"]) if order[n]["parent"] else 0
    parts.sort(key=lambda p: deep(p["name"]))   # parents first: CutoutRig makes the joints in four passes over the list, the hands are six deep
    piv = lambda p: order[p]["pivot"]
    points = {k: [p, [round(to_rig(*xy)[i] - piv(p)[i], 1) for i in (0, 1)]] for k, (p, xy) in FX_POINTS.items()}
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "snap": True,
           "parts": parts, "swaps": {}, "forms": {"twin": {"dir": "twin/", "origins": moved}, "total": {"dir": "", "origins": {}}},
           "flicker": {"fps": flames.FPS, "frames": flames.FRAMES, "parts": flames.PARTS},
           "weapon": {"joint": "hand_l", "tip": points["claw_l"][1]}, "reach": 240, "anims": syzareth_anims.build(order),
           "eyes": [[round(to_rig(*e)[i] - piv("head")[i], 1) for i in (0, 1)] for e in EYES], "eye_colors": ["ff4a18", "ffe0a0", "ff7a20"],
           "ash_colors": {"ember": "ff7a20", "fade": "6a1a10", "ash": "17131c"}, "dissolve_h": 500, "shroud": SHROUD, "fx_points": points, "smears": [], "bursts": {}}
    for mod in [syzareth_anims.syzareth_states] + syzareth_anims.EXTRA:
        meta = getattr(mod, "META", {})
        rig["smears"] += meta.get("smears", []); rig["bursts"].update(meta.get("bursts", {})); rig["fx_points"].update(meta.get("fx_points", {}))
        if "enter" in meta: rig["enter"] = meta["enter"]      # UnitEntrance
        for key in ("rims", "loops"):
            if meta.get(key): rig.setdefault(key, []).extend(meta[key])
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": []}
    (out / "rig.json").write_text(json.dumps(rig, separators=(",", ":"), ensure_ascii=False) + "\n")
    Image.fromarray(art["total"]).crop((44, 12, 78, 51)).resize((272, 312), Image.NEAREST).save(out / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]))


if __name__ == "__main__":
    main()
