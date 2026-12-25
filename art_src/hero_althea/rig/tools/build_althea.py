"""Build Althea Cineris, The Amethyst Warden (the owner's 80 x 80 kit, ../../source) as a hero CutoutRig.

python -I build_althea.py <source dir> <out rig dir>      (copy <out> to assets/sprites/units/hero_althea_cineris/rig/ without _rest_art.png)

The kit (source/atlas/althea_skeleton.json): 21 bones (rest_canvas_px, no rest rotation), 21 slots (picture, z, offset from the bone),
swaps (the face, the staff's orb, the six Cinderfire frames) and 19 clips at 12 fps, linear between keys. Every bone is a joint; a bone
with one picture carries it, the others (hat, right hand, and the slots that swap) have a child part per picture. rig.json "swaps":
{slot: [every picture of it]}; a clip's "swap" {slot: [[t, picture], ...]} says which one shows (RigSwap).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import althea_anims  # noqa: E402
import althea_arms  # noqa: E402

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
G, DISPLAY, OX, OY, SIZE = 6, 0.7278, 32 * 6, 32 * 6, 144 * 6      # shown at 0.88 of the pixel the other heroes have: her body is as tall as theirs, the tip of the hat stands above
FLOOR_ART = 77.0       # the soles' last row (76) ends here


def to_rig(x, y):
    return [round(OX + x * G, 3), round(OY + y * G, 3)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    kit = json.loads((SRC / "atlas/althea_skeleton.json").read_text())
    atlas = json.loads((SRC / "atlas/althea_atlas.json").read_text())["frames"]
    sheet = Image.open(SRC / "atlas/althea_atlas.png").convert("RGBA")
    pos = {b["name"]: tuple(b["rest_canvas_px"]) for b in kit["bones"]}
    parent = {b["name"]: b["parent"] for b in kit["bones"]}
    by_bone = {}
    for s in kit["slots"]:
        by_bone.setdefault(s["bone"], []).append(s)
    Image.new("RGBA", (1, 1)).save(OUT / "_empty.png")
    parts, swaps, stack = [], {}, []

    def tex(key):
        r = atlas[key]["region"]
        im = sheet.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))
        im.resize((im.width * G, im.height * G), Image.NEAREST).save(OUT / (key + ".png"))
        return im

    def add(name, par, piv, key=None, off=(0, 0), z=0):
        o = (piv[0] + off[0], piv[1] + off[1])
        parts.append({"name": name, "texture": (key or "_empty") + ".png", "z": z, "parent": par, "pivot": to_rig(*piv), "origin": to_rig(*o)})
        if key:
            return tex(key), o

    for b in kit["bones"]:
        n = b["name"]
        if n == "root":
            continue
        par = "" if parent[n] == "root" else parent[n]
        slots = by_bone.get(n, [])
        if len(slots) == 1 and not slots[0]["alternates"] and n not in ("arm_l_shoulder", "arm_l_hand"):
            s = slots[0]
            stack.append((s["z_index"], add(n, par, pos[n], s["atlas_key"], s["sprite_offset_from_bone_px"], s["z_index"])))
            continue
        add(n, par, pos[n])
        for s in slots:
            base = "s_" + s["name"]
            stack.append((s["z_index"], add(base, n, pos[n], s["atlas_key"], s["sprite_offset_from_bone_px"], s["z_index"])))
            if s["alternates"]:
                swaps[base] = [base]
                for alt in s["alternates"]:
                    t0, t1 = atlas[s["atlas_key"]]["trim_offset"], atlas[alt]["trim_offset"]   # a variant sits where its own trim says
                    o = s["sprite_offset_from_bone_px"]
                    off = (o[0] + t1["x"] - t0["x"], o[1] + t1["y"] - t0["y"]) if s["name"] != "cinderfire" else o
                    add("s_" + alt, n, pos[n], alt, off, s["z_index"])
                    swaps[base].append("s_" + alt)
    for k, (_, corner, _) in althea_arms.POSES.items():     # the flame arm's drawn poses take the sleeve's place; the hand's and the flame's place can be empty
        althea_arms.picture(k, G).save(OUT / ("arm_%s.png" % k))
        add("s_arm_" + k, "arm_l_shoulder", pos["arm_l_shoulder"], None, corner, 18)
        parts[-1]["texture"] = "arm_%s.png" % k
        swaps.setdefault("s_arm_l_sleeve", ["s_arm_l_sleeve"]).append("s_arm_" + k)
    # The kit's "blink" keeps two upright dark dots that read as open eyes: the defeat's eyes close for good, lids down, lashes along the bottom
    im, lash, lid, skin = Image.open(OUT / "head_face_blink.png").convert("RGBA"), (0x1A, 0x11, 0x27, 255), (0xE1, 0x84, 0x75, 255), (0xFC, 0xD4, 0xB2, 255)
    for col, px in ((skin, ((5, 10), (9, 10))), (lid, ((5, 11), (6, 11), (8, 11), (9, 11))), (lash, ((4, 11), (5, 12), (6, 12), (8, 12), (9, 12)))):
        for x, y in px:
            im.paste(col, (x * G, y * G, (x + 1) * G, (y + 1) * G))
    im.save(OUT / "head_face_closed.png")
    parts.append(dict(next(q for q in parts if q["name"] == "s_head_face_blink"), name="s_head_face_closed", texture="head_face_closed.png"))
    swaps["s_head_face"].append("s_head_face_closed")
    for bone, slot in (("arm_l_hand", "s_arm_l_forearm_hand"), ("cinderfire", "s_cinderfire")):
        add(slot + "_none", bone, pos[bone])
        swaps.setdefault(slot, [slot]).append(slot + "_none")
    add("fx_shield", "hips", (62, 42), None, (0, 0), 26)    # nothing to see: the parry's shield is drawn on it, in front of her and of the enemy's blade
    rest = Image.new("RGBA", (80, 80))
    for _, (im, o) in sorted(stack, key=lambda s: s[0]):
        rest.alpha_composite(im, (int(o[0]), int(o[1])))
    ref = np.asarray(Image.open(SRC / "reconstructed/althea_clean_80x80.png").convert("RGBA")).astype(int)
    a = np.asarray(rest).astype(int)
    print("rest pose vs althea_clean_80x80.png: %d px off" % int(((a[..., 3] != ref[..., 3]) | ((ref[..., 3] > 0) & (np.abs(a - ref).max(-1) > 0))).sum()))
    rest.save(OUT / "_rest_art.png")
    ground = [round(c * DISPLAY, 4) for c in to_rig(pos["root"][0], FLOOR_ART)]
    sockets = {}
    for k, s in kit["sockets"].items():
        if s["bone"] != "root":
            sockets[k] = [s["bone"], [s["local_px"][0] * G, s["local_px"][1] * G]]
    rig = {"size": SIZE, "scale": round(DISPLAY, 6), "filter": "linear", "grid": G, "offset": [-ground[0], -ground[1]], "ground": ground,
           "ranged": True, "counter_air": {"height": 340, "leave": 0.66, "home": 0.98}, "enter": {"hidden": 0.8}, "parry_front": True, "ghost": "#54128Ab0", "swaps": swaps, "ash": {"edge": kit["animations"]["die"]["dissolve_effect"]["edge_colors"], "top": to_rig(0, 0)[1], "bottom": to_rig(0, FLOOR_ART)[1]},
           "fx_points": dict(sockets, contact=["fx_shield", [2 * G, 4 * G]], palm=["arm_l_hand", [3 * G, -2 * G]]), "parts": parts}
    althea_anims.setup(kit["animations"], G, {s["name"]: "s_" + s["name"] if "s_" + s["name"] in {p["name"] for p in parts} else s["name"] for s in kit["slots"]})
    rig["anims"] = althea_anims.build()
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1, ensure_ascii=False))
    print("parts", len(parts), "anims", len(rig["anims"]), "ground", ground)


if __name__ == "__main__":
    main()
