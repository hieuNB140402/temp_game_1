"""Build Kragor's cut-out rig from the cut parts (work/parts/cut: 128 crops, one pixel per art pixel): each part scaled x G (nearest) onto the
rig grid, the joints from skeleton.py, the clips from kragor_anims.py. The rig at rest is the approved picture, at Malvok's pixel size (grid 4,
display 0.8271). python -I build_kragor.py <cut dir> <out dir>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk
import kragor_anims

CUT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
G = 4
SIZE = 640
ANCHOR = (340, 600)   # the space the clips are authored in
SHIFT = (80, 40)      # then everything moves into a 720 px viewport, so the claws reaching for the hero and the raised arms stay inside
SIZE_OUT = 720
DISPLAY = 0.8271       # Malvok's: one art pixel is the same size on screen


def to_rig(p):
    return ((p[0] - sk.ROOT_COL) * G + ANCHOR[0], (p[1] - sk.GROUND_Y) * G + ANCHOR[1])


def art_pt(part, p):
    """An art point (128 px) in the part's joint space (rig px)."""
    j = to_rig(sk.PARTS[part][1]); q = to_rig(p)
    return [round(q[0] - j[0], 1), round(q[1] - j[1], 1)]


def main():
    meta = json.loads((CUT / "parts.json").read_text())
    parts = []
    rest = Image.new("RGBA", (SIZE_OUT, SIZE_OUT), (0, 0, 0, 0))
    for n in sorted(meta, key=lambda n: sk.PARTS[n][2]):
        x0, y0, x1, y1 = meta[n]["bbox"]
        tex = Image.open(CUT / f"{n}.png").convert("RGBA")
        tex = tex.resize((tex.width * G, tex.height * G), Image.NEAREST)
        tex.save(OUT / f"{n}.png")
        o = to_rig((x0, y0))
        origin = [int(round(o[0])), int(round(o[1]))]
        par = sk.PARTS[n][0]
        parts.append({"name": n, "texture": f"{n}.png", "z": sk.PARTS[n][2], "parent": par, "pivot": [round(v, 1) for v in to_rig(sk.PARTS[n][1])],
                      "origin": origin})
        rest.alpha_composite(tex, (origin[0] + SHIFT[0], origin[1] + SHIFT[1]))
    out_anchor = [ANCHOR[0] + SHIFT[0], ANCHOR[1] + SHIFT[1]]
    rig = {"size": SIZE_OUT, "scale": 1, "display": DISPLAY, "filter": "linear", "offset": [-out_anchor[0], -out_anchor[1]], "ground": out_anchor, "grid": G,
           "parts": parts}
    # the near claws are the "weapon" (EnemyRigFx's own smear, the burst point "tip"): their tips, from the claw joint
    rig["weapon"] = {"joint": "claws_front", "tip": art_pt("claws_front", (7.0, 86.0))}
    rig["reach"] = 205   # how far in front of the hero he stops: the near claws' tips land at the hero's chest
    clean = np.asarray(Image.open(CUT.parent.parent / "grid" / "full_clean_128.png").convert("RGBA")).astype(int)
    red = (clean[:, :, 0] > 200) & (clean[:, :, 1] < 120) & (clean[:, :, 3] > 0)
    from scipy import ndimage as ndi
    lab, k = ndi.label(red)
    rig["eyes"] = [art_pt("head", (float(np.nonzero(lab == i)[1].mean()) + 0.5, float(np.nonzero(lab == i)[0].mean()) + 0.5)) for i in range(1, k + 1)]
    rig["fx_points"] = {
        "claw_f": ["claws_front", art_pt("claws_front", (7.0, 86.0))], "claw_f_mid": ["claws_front", art_pt("claws_front", (15.0, 76.0))],
        "claw_b": ["claws_back", art_pt("claws_back", (113.0, 96.0))], "claw_b_mid": ["claws_back", art_pt("claws_back", (112.0, 84.0))],
        "knuckle_f": ["fist_front", art_pt("fist_front", (20.0, 70.0))], "knuckle_b": ["mount_back", art_pt("mount_back", (111.0, 72.0))],
        "mouth": ["jaw", art_pt("jaw", (42.0, 42.0))], "head": ["head", art_pt("head", (46.0, 22.0))], "chest": ["torso", art_pt("torso", (66.0, 44.0))],
        "sole_f": ["foot_front", art_pt("foot_front", (40.0, 112.0))], "sole_b": ["foot_back", art_pt("foot_back", (98.0, 118.0))],
        "spine0": ["ridge", art_pt("ridge", (56.0, 8.0))], "spine1": ["ridge", art_pt("ridge", (63.0, 6.0))], "spine2": ["ridge", art_pt("ridge", (74.0, 12.0))],
    }
    # the claws' rake streaks (EnemyRigFx smears: three, across the blades), the doc's bone and dried blood
    rig["smears"] = [{"param": "rake_f", "tip": "claw_f", "mid": "claw_f_mid", "copies": 3, "gap": [7, -5], "len": 5, "outer": "e2cfa6", "inner": "6b1d26"},
                     {"param": "rake_b", "tip": "claw_b", "mid": "claw_b_mid", "copies": 3, "gap": [7, 2], "len": 5, "outer": "e2cfa6", "inner": "6b1d26"}]
    rig["bursts"] = {"pebbles": {"kind": "slam", "at": "claw_b"}, "xmark": {"kind": "xmark", "at": "claw_f_mid"}, "glint_f": {"kind": "glint", "at": "claw_f", "copies": 3, "gap": [7, -5]},
                     "glint_b": {"kind": "glint", "at": "claw_b", "copies": 3, "gap": [7, 2]}, "cross": {"kind": "cross", "at": "chest"}, "daze": {"kind": "daze", "at": "head"},
                     "fall": {"kind": "slam", "at": "chest"}, "breath": {"kind": "breath", "at": "mouth"},
                     "roar": {"kind": "roar", "at": "mouth"}}
    rig["glow"] = {"parts": ["ridge"], "tips": ["spine0", "spine1", "spine2"]}
    rig["dissolve_h"] = 300
    rig["anims"] = kragor_anims.build({p["name"]: p for p in parts}, {p["name"]: Image.open(OUT / p["texture"]).size for p in parts})
    for p in parts:   # authored at 640; the absolute places move into the bigger viewport (the tracks are relative)
        p["pivot"] = [round(p["pivot"][0] + SHIFT[0], 1), round(p["pivot"][1] + SHIFT[1], 1)]
        p["origin"] = [p["origin"][0] + SHIFT[0], p["origin"][1] + SHIFT[1]]
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1))
    rest.save(OUT / "_rest.png")
    hp = next(p for p in parts if p["name"] == "head")
    hw, hh = Image.open(OUT / "head.png").size
    side = int(max(hw, hh) * 1.3) // G * G
    cx, cy = hp["origin"][0] + hw // 2 + 4 * G, hp["origin"][1] + hh // 2 + 6 * G
    rest.crop((cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2)).save(OUT / "portrait.png")
    print("parts", len(parts), "eyes", rig["eyes"])


main()
