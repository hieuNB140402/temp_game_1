"""Build Aldric Veyr, The Eclipse Bastion (the owner's 64 x 64 kit, ../../source) as a hero CutoutRig.

python -I build_aldric.py <source dir> <out rig dir>      (copy <out> to assets/sprites/units/hero_aldric_veyr/rig/ without _rest.png)

The kit (source/godot/aldric_veyr_rig.json): 21 bones (local_position in the parent, rest_world_pos on the 64 canvas, no rest rotation),
22 cropped parts (source/parts/<name>.png, pivot_px from the atlas), 19 clips keyed frame by frame (fps 10-12; a channel with no key at a
frame is at rest there), a shield with three faces (back / angled / front, an "attachment" track) and the left arm drawn in front of the
body while the shield is up (a "z_index" track). Here every bone with a picture is a part (the hips and the shield are bare joints; the
shield's faces are its three children, shown one at a time by scale 1 / 0), the sword is the part "blade" (the hero rig's weapon joint),
the root bone is the rig root (part ""). Clips are converted by aldric_anims.py. Same pixel as the samurai: G 6 at scale 0.8271.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import aldric_anims  # noqa: E402

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
G = 6                  # rig px per art px: the samurai's x1.5
DISPLAY = 0.8271       # rig.json "scale" (RigView): 4.96 pt an art pixel
OX = OY = 40 * G       # art (0, 0) in the rig; the rig covers art -40 .. 104 both ways (room for the swings and the dodge)
SIZE = 144 * G
FLOOR_ART = 62.0       # the soles' last row (61) ends here
FACES = {"shield_back": 1, "shield_front_angled": 24, "shield_front": 26}   # the shield's faces and their draw order


CLIP_OF = {"basic_cut": "aldric_iron", "counter": "aldric_counter", "counter_air": "aldric_counter_air", "enter": "aldric_enter", "skill_ultimate": "aldric_bastion", "skill_judgment": "aldric_judgment"}
CLIP_OF.update({"skill_" + n: "aldric_" + n for n in ("rend", "pierce", "ram", "combo", "quake", "bulwark", "ironwall", "warcry", "collapse", "triple")}, skill_shieldslam="aldric_edge", skill_ram="aldric_charge", skill_combo="aldric_threefold", skill_quake="aldric_sunder", skill_bulwark="aldric_fortress", skill_ironwall="aldric_phalanx", skill_warcry="aldric_host", skill_collapse="aldric_ruin", skill_triple="aldric_forge", skill_judgment="aldric_heaven", skill_rend="aldric_rip", skill_pierce="aldric_spit")


def to_rig(x: float, y: float) -> list:
    return [round(OX + x * G, 3), round(OY + y * G, 3)]


TOL = (0.03, 0.03, 0.04, 0.002, 0.002)      # rig px, rig px, degrees, scales: far below one art pixel (6 rig px)


def thin(keys: list) -> list:
    """Drop the keys of a baked track that a straight line between their neighbours gives back within TOL (the moves are baked at 120 keys a second)."""
    if len(keys) < 3 or any(k[6:] != ["l"] for k in keys):
        return keys
    out, i = [keys[0]], 0
    while i < len(keys) - 1:
        j = i + 1
        while j + 1 < len(keys):
            a, b = keys[i], keys[j + 1]
            span = b[0] - a[0]
            if span <= 0.003 or abs(b[3] - a[3]) > 90:
                break
            if any(abs(a[c + 1] + (b[c + 1] - a[c + 1]) * (k[0] - a[0]) / span - k[c + 1]) > TOL[c] for k in keys[i + 1:j + 1] for c in range(5)):
                break
            j += 1
        out.append(keys[j])
        i = j
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    kit = json.loads((SRC / "godot" / "aldric_veyr_rig.json").read_text())
    reg = kit["atlas"]["regions"]
    bones = {b["name"]: b for b in kit["skeleton"]["bones"]}
    parts, rest = [], np.zeros((64, 64, 4), np.uint8)
    Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(OUT / "_empty.png")

    def add(name: str, tex: str, parent: str, pivot_art: tuple, z: int, img: Image.Image = None, piv_px: tuple = (0, 0)) -> None:
        if img is None:
            parts.append({"name": name, "texture": tex, "z": z, "parent": parent, "pivot": to_rig(*pivot_art), "origin": to_rig(*pivot_art)})
            return
        a = np.asarray(img.convert("RGBA")).copy()
        a[..., 3] = np.where(a[..., 3] > 128, 255, 0)
        Image.fromarray(a, "RGBA").resize((a.shape[1] * G, a.shape[0] * G), Image.NEAREST).save(OUT / tex)
        ox, oy = pivot_art[0] - piv_px[0], pivot_art[1] - piv_px[1]
        parts.append({"name": name, "texture": tex, "z": z, "parent": parent, "pivot": to_rig(*pivot_art), "origin": to_rig(ox, oy)})
        return a, (ox, oy)

    stack = []
    for n, b in bones.items():
        if n == "root":
            continue
        parent = "" if b["parent"] in (None, "root") else ("blade" if b["parent"] == "sword" else b["parent"])
        pos = tuple(b["rest_world_pos"])
        att = b.get("default_attachment")
        if n == "shield":
            add("shield", "_empty.png", parent, pos, 0)
            for face, z in FACES.items():
                r = reg[face]
                res = add(face, face + ".png", "shield", pos, z, Image.open(SRC / "parts" / (face + ".png")), tuple(r["pivot_px"]))
                if face == "shield_back":
                    stack.append((z, res))
            continue
        if not att:
            add(n, "_empty.png", parent, pos, 0)
            continue
        name = "blade" if n == "sword" else n
        r = reg[att]
        res = add(name, att + ".png", parent, pos, int(b["z_index"]), Image.open(SRC / "parts" / (att + ".png")), tuple(r["pivot_px"]))
        stack.append((int(b["z_index"]), res))
    for z, (a, (ox, oy)) in sorted(stack, key=lambda s: s[0]):   # the rest pose, painted in draw order
        h, w = a.shape[:2]
        x0, y0 = int(round(ox)), int(round(oy))
        m = a[..., 3] > 0
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            if 0 <= y0 + y < 64 and 0 <= x0 + x < 64:
                rest[y0 + y, x0 + x] = a[y, x]
    ref = np.asarray(Image.open(SRC / "original_64x64.png").convert("RGBA"))
    om = ref[..., 3] > 128
    off = int(((rest[..., 3] > 0) != om).sum() + (om & (rest[..., 3] > 0) & (np.abs(rest[..., :3].astype(int) - ref[..., :3]).max(-1) > 0)).sum())
    print("rest pose vs original_64x64.png: %d px off" % off)
    Image.fromarray(rest, "RGBA").resize((64 * G, 64 * G), Image.NEAREST).save(OUT / "_rest_art.png")
    # the battle card's portrait (HudLive.head_crop: a rig-only unit ships its own): a square of the helmet and shoulders, cut
    # from the rest art around the top rows of the figure
    on = rest[..., 3] > 0
    top = int(np.nonzero(on.any(1))[0][0])
    cols = np.nonzero(on[top:top + 14].any(0))[0]
    cx, side = int(round((cols[0] + cols[-1] + 1) / 2)), 22
    y0, x0 = max(0, top - 1), max(0, cx - side // 2)
    Image.fromarray(rest[y0:y0 + side, x0:x0 + side], "RGBA").resize((side * G, side * G), Image.NEAREST).save(OUT / "portrait.png")
    # the blade's tip: the sword picture's pixel furthest from its grip, as an offset from the blade joint (rig px)
    sw = np.asarray(Image.open(SRC / "parts" / "sword.png").convert("RGBA"))
    ys, xs = np.nonzero(sw[..., 3] > 128)
    pv = np.array(reg["sword"]["pivot_px"])
    d = (xs + 0.5 - pv[0]) ** 2 + (ys + 0.5 - pv[1]) ** 2
    k = int(np.argmax(d))
    tip = [round(float(xs[k] + 0.5 - pv[0]) * G, 2), round(float(ys[k] + 0.5 - pv[1]) * G, 2)]
    g_rig = to_rig(float(bones["root"]["rest_world_pos"][0]), FLOOR_ART)
    ground = [round(c * DISPLAY, 4) for c in g_rig]   # a hero rig's "ground" / "offset" are in shown px (rig px x scale), as the samurai's
    rig = {"size": SIZE, "scale": DISPLAY, "filter": "linear", "grid": G, "offset": [-ground[0], -ground[1]], "ground": ground,
           "blade": {"tip": tip}, "parts": parts, "strike_reach": 199, "death_shown": True, "counter_step": [0.08, 0.16, 205.0], "counter_front": True, "counter_air": {"height": 330}, "fx_points": {"contact": ["shield_front", [72, -6]]},
           "hidden": [f for f in FACES if f != "shield_back"]}   # RigZ: the shield's front faces show only in a clip that keys them
    import aldric_pose
    for p in parts:   # opaque pixel centres from each pivot (rig px), for the floor checks of aldric_anims
        im = np.asarray(Image.open(OUT / p["texture"]).convert("RGBA"))
        ys, xs = np.nonzero(im[..., 3] > 128)
        aldric_pose.PIXELS[p["name"]] = [(x + 0.5 + p["origin"][0] - p["pivot"][0], y + 0.5 + p["origin"][1] - p["pivot"][1]) for x, y in zip(xs[::2], ys[::2])]
    aldric_anims.setup(kit, {p["name"]: p for p in parts}, G, g_rig)
    rig["anims"] = aldric_anims.build()
    import aldric_v3
    (Path(__file__).resolve().parents[2] / "fx" / "tips.json").write_text(json.dumps(aldric_v3.TIPS))
    import importlib
    import aldric_dress
    marches = {}
    for clip, mod in CLIP_OF.items():
        m = importlib.import_module(mod)
        if hasattr(m, "march"): marches[clip] = m.march()
    import aldric_enter
    rig["enter"] = {"path": aldric_enter.path(), "hidden": aldric_enter.HIDDEN, "walks": True, "shakes": [[aldric_enter.STEP1, 7, 0.12], [aldric_enter.STEP2, 9, 0.13], [aldric_enter.POUND, 26, 0.3]]}   # UnitEntrance
    aldric_dress.dress(rig, SRC, OUT, marches)
    for a in rig["anims"].values():
        for t in a["tracks"]:
            t["keys"] = thin(t["keys"])
    (OUT / "rig.json").write_text(json.dumps(rig, ensure_ascii=False, separators=(",", ":")))
    print("parts", len(rig["parts"]), "anims", len(rig["anims"]), "tip", tip, "ground", ground)


if __name__ == "__main__":
    main()
