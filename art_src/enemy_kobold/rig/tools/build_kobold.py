"""Build the Kobold Mage's cut-out rig from the owner's kit (../../source, data copied from ~/Downloads/kobold_mage_rig/).

The kit is pixel art on a 64 grid (a normal enemy at the hero's x1.5, like the Gargoyle: G = 6 rig px per art px at display 0.8271).
Its 15 parts are drawn on the full 64 canvas (parts_aligned_64x64/); stacked in the slots' z order they give
source/kobold_mage_original.png back. data/kobold_mage_skeleton.json `bones` give each joint's rest x / y in its parent's space from
the root at meta.ground_origin_canvas; a slot names its bone (the robe is drawn on the hip, the staff hand on the grip). The four eye
overlays (overlays/, also on the 64 canvas) are parts on the eye_overlay joint, hidden unless a clip shows them (rig.json "hidden",
CutoutRig RigZ). The staff's flame is not a part: it is the kit's flame sheet looped at the staff tip (EnemyRigLoops "flame").
The kit's clips are converted by kobold_anims.py. Usage: python -I build_kobold.py <source dir> <out dir>   (copy <out> to
assets/sprites/units/enemy_kobold_mage/rig/ without _rest.png). KOBOLD_EXTRA=<a.py>:<b.py> adds clip modules (build(rig, warn), META).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import kobold_anims  # noqa: E402
import kobold_pose  # noqa: E402

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
G = 6                 # rig px per art px: the hero's x1.5 (owner, 2026-12-20)
SIZE = 832            # rig viewport (square): room for the staff raised to the sky and the fall on his back (right)
ANCHOR = (420, 640)   # canvas point under the feet = the unit's origin
GROUND = 61.0         # art row on the anchor line (the front sole's last row)
DISPLAY = 0.8271      # with G 6: one art pixel = 4.96 pt, the samurai's
EYES = ("eye_blink", "eye_hurt", "eye_stun", "eye_dead")
# art-grid points: [part, (col, row)] ("staff_tip" is the kit's staff_tip joint, measured in build)
FX_POINTS = {"chest": ["torso", (33.0, 31.0)], "head_top": ["head", (31.0, 4.0)], "mouth": ["head", (24.0, 16.0)],
             "hand": ["hand_back_fingers", (19.0, 33.0)]}

# Cells the kit left empty under other parts: nothing shows of them at rest, but the background came through at the collar as the head and the collar moved
# (2026-12-26). part: [(first col, row, a letter a cell)], letters in FILL_INK; every cell must lie under a part drawn later (`fill` checks).
FILL = {
    # the shirt goes on up under the collar's point (a hole of two rows); the neck inside the collar; the shoulder under the front arm
    "torso": [(29, 28, "bccbg"), (29, 29, "abcbag"),
              (28, 22, "kkkkkkkk"), (27, 23, "kkkkkkkddd"), (36, 24, "ddd"), (37, 25, "dro"), (38, 26, "rmo"), (39, 27, "rmo"), (39, 28, "dro")],
    # the hood's hem goes down into the collar
    "head": [(38, 21, "rdro"), (36, 22, "mrdrrdo"), (34, 23, "rmmrdrrdo"), (33, 24, "ooooooooo")],
}
FILL_INK = {"a": "503c36", "b": "554037", "c": "422d27", "g": "b8854a", "k": "26181e", "o": "1d1217", "d": "55252b", "r": "622a2d", "m": "733333"}


def fill(name: str, a: np.ndarray, above: np.ndarray) -> None:
    """Draws FILL[name] into the part's 64 x 64 picture; `above`: what the parts over it cover at rest."""
    for x0, y, cells in FILL.get(name, []):
        for i, c in enumerate(cells):
            if a[y, x0 + i, 3] > 0: continue
            assert above[y, x0 + i], f"{name}: the cell {(x0 + i, y)} would show at rest"
            a[y, x0 + i] = (*bytes.fromhex(FILL_INK[c]), 255)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sk = json.loads((SRC / "data" / "kobold_mage_skeleton.json").read_text())
    origin = sk["meta"]["ground_origin_canvas"]
    ox, oy = float(origin["x"]), float(origin["y"])
    bones = {b["name"]: b for b in sk["bones"]}

    def canvas(n: str) -> tuple:
        b = bones[n]
        x, y = float(b["rest"]["x"]), float(b["rest"]["y"])
        if b["parent"]:
            px, py = canvas(b["parent"])
            return px + x, py + y
        return ox + x, oy + y

    def to_rig(x: float, y: float) -> list:
        return [round(float(ANCHOR[0] + (x - ox) * G), 1), round(float(ANCHOR[1] + (y - GROUND) * G), 1)]

    slots = sorted(sk["slots"], key=lambda s: int(s["z"]))
    part_of = {s["bone"]: s["name"] for s in slots if str(s.get("attachment") or "").startswith("part/")}
    hip = next(b for b, p in part_of.items() if p == "robe_lower")
    part_of[hip] = "hip"                     # an empty joint: the robe is squashed when he sinks, what it carries is not
    part_of["eye_overlay"] = "eye_overlay"   # a bare joint for the overlays (the kit keys none of its own)

    def parent_part(bone: str) -> str:
        par = bones[bone]["parent"]
        while par not in (None, "root") and par not in part_of:
            par = bones[par]["parent"]
        return part_of.get(par, "") if par not in (None, "root") else ""

    Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(OUT / "_empty.png")
    parts, rest = [], np.zeros((64, 64, 4), np.uint8)
    at = to_rig(*canvas(hip))
    parts.append({"name": "hip", "texture": "_empty.png", "z": 0, "parent": "", "pivot": at, "origin": at})
    parts.append({"name": "ground", "texture": "_empty.png", "z": 0, "parent": "", "pivot": list(ANCHOR), "origin": list(ANCHOR)})   # never moves

    def add(name: str, bone: str, png: Path, parent: str) -> None:
        a = np.asarray(Image.open(png).convert("RGBA")).copy()
        a[..., 3] = np.where(a[..., 3] > 128, 255, 0)
        above = np.zeros((64, 64), bool)
        after = [s["name"] for s in slots]
        for n in after[after.index(name) + 1:] if name in FILL else []:
            q = SRC / "parts_aligned_64x64" / f"{n}.png"
            if q.exists() and not n.startswith("staff"): above |= np.asarray(Image.open(q).convert("RGBA"))[..., 3] > 128
        fill(name, a, above)
        ys, xs = np.nonzero(a[..., 3])
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        Image.fromarray(a[y0:y1, x0:x1], "RGBA").resize(((x1 - x0) * G, (y1 - y0) * G), Image.NEAREST).save(OUT / f"{name}.png")
        parts.append({"name": name, "texture": f"{name}.png", "z": len(parts), "parent": parent, "pivot": to_rig(*canvas(bone)),
                      "origin": to_rig(x0, y0)})
        if name not in EYES:
            m = a[..., 3] > 0
            rest[m] = a[m]

    for s in slots:
        name, bone, att = s["name"], s["bone"], str(s.get("attachment") or "")
        if name == "eye_overlay":   # the joint, then the four expressions on it (shown one at a time)
            parts.append({"name": "eye_overlay", "texture": "_empty.png", "z": len(parts), "parent": parent_part("eye_overlay"),
                          "pivot": to_rig(*canvas("eye_overlay")), "origin": to_rig(*canvas("eye_overlay"))})
            for e in EYES:
                add(e, "eye_overlay", SRC / "overlays" / f"{e}.png", "eye_overlay")
            continue
        if not att.startswith("part/"):
            continue   # the staff flame: a looped sheet (EnemyRigLoops), not a part
        add(name, bone, SRC / "parts_aligned_64x64" / f"{name}.png", "hip" if name == "robe_lower" else parent_part(bone))
    ref = np.asarray(Image.open(SRC / "source" / "kobold_mage_original.png").convert("RGBA"))
    om = ref[..., 3] > 128
    flame = np.asarray(Image.open(SRC / "parts_aligned_64x64" / "staff_flame.png").convert("RGBA"))[..., 3] > 128
    off = int((((rest[..., 3] > 0) | flame) != om).sum() + (om & ~flame & (np.abs(rest[..., :3].astype(int) - ref[..., :3]).max(-1) > 0)).sum())
    print("rest pose (+ the flame part) vs kobold_mage_original.png: %d px off" % off)
    fx_points = {}
    for name, (part, (cx, cy)) in FX_POINTS.items():
        bone = next(b for b, p in part_of.items() if p == part)
        bx, by = canvas(bone)
        fx_points[name] = [part, [round((cx - bx) * G, 1), round((cy - by) * G, 1)]]
    tx, ty = canvas("staff_tip")
    sx, sy = canvas("staff")
    fx_points["staff_tip"] = ["staff", [round((tx - sx) * G, 1), round((ty - sy) * G, 1)]]
    sizes = {p["name"]: Image.open(OUT / p["texture"]).size for p in parts}
    for p in parts:
        ys, xs = np.nonzero(np.asarray(Image.open(OUT / p["texture"]).convert("RGBA"))[..., 3] > 128)
        kobold_pose.PIXELS[p["name"]] = [(x + 0.5 + p["origin"][0] - p["pivot"][0], y + 0.5 + p["origin"][1] - p["pivot"][1])
                                         for x, y in zip(xs[::2], ys[::2])]
    kobold_anims.PART_OF.update(part_of)
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR),
           "grid": G, "parts": parts, "weapon": {"joint": "staff", "tip": fx_points["staff_tip"][1]}, "reach": 0,
           "hidden": list(EYES), "anims": kobold_anims.build({p["name"]: p for p in parts}, sizes, G),
           "eyes": [], "fx_points": fx_points,
           # EnemyRigFx: the death burns him away to embers and ash (a fire mage)
           "eye_colors": ["ffb04a", "ffe2a0", "ff7a2a"], "ash_colors": {"ember": "ff8a3a", "fade": "6a3a2a", "ash": "2e2420"},
           "dissolve_h": 370, "smears": [], "bursts": {}}
    for mod in kobold_anims.EXTRA:   # a module's own smears, bursts, points, rims and sheet loops
        meta = getattr(mod, "META", {})
        rig["smears"] += meta.get("smears", [])
        rig["bursts"].update(meta.get("bursts", {}))
        rig["fx_points"].update(meta.get("fx_points", {}))
        if meta.get("enter"): rig["enter"] = meta["enter"]
        for key in ("rims", "loops"):
            if meta.get(key): rig.setdefault(key, []).extend(meta[key])
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [], "fx": {"flame": [[0.0, 1.0, "l"], [1.0, 1.0, "l"]]}}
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
