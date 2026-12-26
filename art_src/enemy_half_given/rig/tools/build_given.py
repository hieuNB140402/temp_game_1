"""Build the Half-Given's cut-out rig from the owner's 128 x 128 picture (G 4, "snap": the whole figure on one grid).
Usage: python -I build_given.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_half_given/rig/)
GIVEN_EXTRA=<a.py>:<b.py> adds clip modules (build(rig, stand) -> {name: clip}, META)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cut_parts as cp  # noqa: E402
import given_anims  # noqa: E402
import given_pose as pp  # noqa: E402
import matte  # noqa: E402

G, SIZE, DISPLAY = 4, 1000, 0.775           # 300 pt from the soles to the crown, 340 to the horns
ANCHOR, FEET = (500, 860), (63.0, 119.0)
POINTS = {"chest": ("torso", (58.0, 58.0)), "brand": ("torso", (57.5, 55.0)), "head_top": ("head", (57.0, 25.0)), "mouth": ("head", (57.0, 40.0)), "horn_l": ("head", (47.0, 25.0)), "horn_r": ("head", (68.0, 23.0)), "tip": ("sword", (6.5, 16.0)), "mid": ("sword", (17.0, 40.0)),
          "eye": ("sword", (29.0, 66.0)), "pommel": ("sword", (38.0, 86.0)), "claw": ("hand_r", (83.0, 86.0)), "palm": ("hand_r", (83.0, 80.0)), "base": ("ground", FEET), "back": ("torso", (72.0, 50.0))}
EYES = [(53.5, 35.5), (58.5, 35.5)]


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


pp.Rig.at = staticmethod(to_rig)
JOINTS = {"ground": ("", FEET), "hip": ("", (61.0, 78.0)), **{n: (p, j) for n, (p, j, _) in cp.JOINTS.items()}}


GONE = np.zeros((128, 128, 4), np.uint8)                                                      # heat 4: the sword is no more (it falls apart as he dies)


def drawings(n: str, z: int, a: np.ndarray, raw: np.ndarray) -> list:
    """(name, z, picture) of every drawing of a part: as drawn, glowing, the blade out of the fire, and the sword arm again in front of him."""
    o = [(n, z, a)] + [(f"{n}_h{k}", z, cp.lit(a, k, n)) for k in (1, 2, 3) if n in cp.HOT] + [(f"{n}_t{k}", z, cp.hot_blade(raw, k)) for k in (1, 2, 3) if n == "sword"] + [("sword_t4", z, GONE)] * (n == "sword") + [(f"sword_t{k}", z, cp.in_him(raw if v else a, v)) for k, v in cp.IN_HIM if n == "sword"]
    return o + [(m + "_f", z + (70 if m[:7] == "sword_t" and int(m[7:]) > 4 else 40), p) for m, _, p in o if n in cp.FRONT]      # turned on himself it lies over his own arm


def solver(pics: dict, parts: dict) -> pp.Rig:
    r = pp.Rig(parts); r.hots = cp.HOT; r.fronts = cp.FRONT; r.points = {}
    for n, a in pics.items(): px, py = r.pivot[n]; r.points[n] = [(x - px, y - py) for q in np.argwhere(a[..., 3] > 0) for x, y in [to_rig(q[1] + 0.5, q[0] + 1)]]
    return r


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    a = cp.load(src); lab, was, _ = cp.cut(a); a = matte.grade(a, lab == cp.NAMES.index("sword")); pics = cp.cut(a)[1]; print("rest pose vs the owner's picture: %d px off" % int((np.abs(cp.rest(pics).astype(int) - a).max(-1) > 0).sum()))
    Image.new("RGBA", (4, 4)).save(out / "ground.png"); parts = []
    for i, n in enumerate(["ground", "hip"] + cp.Z):
        par, joint = JOINTS[n]; z = i * 2 - 26
        if n not in pics: parts.append({"name": n, "texture": "ground.png", "z": 0, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(*joint)}); continue
        ys, xs = np.nonzero(pics[n][..., 3]); box = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); org = to_rig(int(xs.min()), int(ys.min()))
        for m, z, whole in drawings(n, i * 2 - 26, pics[n], was[n]):
            c = whole[box]; k = m != n; m.endswith("_f") or Image.fromarray(np.repeat(np.repeat(c, G, 0), G, 1)).save(out / f"{m}.png")
            parts.append({"name": m, "texture": f"{m.removesuffix('_f')}.png", "z": z, "parent": n if k else par, "pivot": to_rig(*joint), "origin": org})
    done, left = [], list(parts)   # parents first (CutoutRig joins them in four passes only); z stays the drawing order
    while left: nxt = next(p for p in left if not p["parent"] or p["parent"] in {q["name"] for q in done}); done.append(nxt); left.remove(nxt)
    pt = {k: [p, [round((x - JOINTS[p][1][0]) * G, 1), round((y - JOINTS[p][1][1]) * G, 1)]] for k, (p, (x, y)) in POINTS.items()}; hx, hy = JOINTS["head"][1]
    base = {p["name"]: p for p in done if p["name"] in JOINTS}
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "nearest", "snap": True, "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": done,
           "weapon": {"joint": "sword", "tip": pt["tip"][1]}, "reach": 300, "swaps": {n: [p["name"] for p in done if p["name"] == n or p["parent"] == n and p["name"] not in JOINTS] for n in dict.fromkeys(cp.HOT + cp.FRONT)}, "anims": given_anims.build(solver(pics, base)),
           "eyes": [[round((x - hx) * G, 1), round((y - hy) * G, 1)] for x, y in EYES], "fx_points": pt, "eye_colors": ["ff5a1c", "ffd870", "b82a12"], "ash_colors": {"ember": "ff8a2a", "fade": "6a1c12", "ash": "17131a"}, "dissolve_h": 430, "smears": [], "bursts": {}, "loops": []}
    for m in given_anims.EXTRA:
        meta = getattr(m, "META", {}); rig["loops"] += meta.get("loops", []); rig["fx_points"].update(meta.get("fx_points", {}))
        if "enter" in meta: rig["enter"] = meta["enter"]
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [], "fx": {}}
    (out / "rig.json").write_text(json.dumps(rig, ensure_ascii=False)); root = next((p for p in Path(__file__).resolve().parents if (p / "tools/rig/slim_rig.py").exists()), Path.home() / "Android/Game/temp_game_1")
    sys.path.insert(0, str(root / "tools" / "rig")); import slim_rig; slim_rig.slim_file(out / "rig.json")
    Image.fromarray(a).crop((42, 12, 74, 44)).resize((192, 192), 0).save(out / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]), "rig.json", (out / "rig.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
