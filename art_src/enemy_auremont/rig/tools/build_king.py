"""Build King Auremont's cut-out rig from the owner's 128 x 128 picture (G 4).
Usage: python -I build_king.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_auremont/rig/)
KING_EXTRA=<a.py>:<b.py> adds clip modules (build(rig, warn) -> {name: clip}, META)."""
import importlib.util
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cape  # noqa: E402
import cut_parts as cp  # noqa: E402
import hands  # noqa: E402
import king_pose as vp  # noqa: E402
import king_solve  # noqa: E402
import king_states  # noqa: E402
import king_unveil  # noqa: E402
import king_decree  # noqa: E402
import king_grasp  # noqa: E402
import king_tribute  # noqa: E402
import king_throne  # noqa: E402
import king_nights  # noqa: E402
import king_noon  # noqa: E402

G, SIZE, DISPLAY = 4, 1000, 0.7031      # 85% of Syzareth: a man, and it is seen (the owner, 2026-12-26)
ANCHOR, FEET = (500, 860), (65.0, 123.5)
FRAMES, FPS = 8, 10
FX_POINTS = {"chest": ("torso", (60, 46)), "core": ("core", (57.5, 44.5)), "head_top": ("head", (60, 13)), "ground_mid": ("ground", (65, 123.5)), "palm_l": ("hand_l", (39, 77)), "grasp": ("hand_l", (38.5, 84)), "shoulder_l": ("arm_l", cp.JOINTS["arm_l"][1]), "palm_r": ("hand_r", (84, 79)), "mouth": ("head", (57, 28))}
EYES = [(56.8, 23.2), (60.6, 23.2)]
MODS = [king_states, king_unveil, king_decree, king_grasp, king_tribute, king_throne, king_nights, king_noon]
for f in filter(None, os.environ.get("KING_EXTRA", "").split(":")):
    spec = importlib.util.spec_from_file_location(Path(f).stem, f); m = importlib.util.module_from_spec(spec); sys.modules[Path(f).stem] = m; spec.loader.exec_module(m); MODS.append(m)


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


def burn(a: np.ndarray, k: int) -> np.ndarray:
    """The sun in his chest beats like a heart: two short swells, then rest. The drawing stays, only its light moves."""
    o = a.copy(); u = k / FRAMES; g = 1.0 + 0.34 * (math.exp(-((u - 0.18) / 0.09) ** 2) + 0.6 * math.exp(-((u - 0.45) / 0.09) ** 2)) - 0.1; m = a[..., 3] > 0; o[m, :3] = np.clip(a[m][:, :3] * g, 0, 255).astype(np.uint8); return o


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); a = cp.load(src); pics = cp.cut(a)[1]
    print("rest pose vs the owner's picture: %d px off" % int((np.abs(cp.rest(pics).astype(int) - a).max(-1) > 0).sum()))
    Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(out / "ground.png"); J = {k: cp.JOINTS[k][1] for k in ("forearm_l", "hand_l", "forearm_r", "hand_r")}; own = {}      # in every state the same small gauntlets as in his moves, the cuff over the wrist (the owner, 2026-12-26)
    for s, e in (("l", (0, 0)), ("r", (int(round(J["hand_r"][1] - J["hand_l"][1])), int(round(J["hand_r"][0] - J["hand_l"][0]))))):
        a0, b0 = J["forearm_" + s], J["hand_" + s]; L = math.dist(a0, b0); own["hand_" + s] = np.roll(hands.loose(pics["hand_l"]), e, (0, 1)); own["forearm_" + s] = hands.cuff(pics["forearm_" + s], b0, ((b0[0] - a0[0]) / L, (b0[1] - a0[1]) / L))
    parts = [{"name": "ground", "texture": "ground.png", "z": 0, "parent": "", "pivot": list(ANCHOR), "origin": list(ANCHOR)}]
    for n in cp.Z:
        par, joint, _ = cp.JOINTS[n]; fr = [burn(pics[n], k) for k in range(FRAMES)] if n == "core" else [own.get(n, pics[n])]; ys, xs = np.nonzero(pics[n][..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        st = np.concatenate([f[y0:y1, x0:x1] for f in fr], axis=1); Image.fromarray(st).resize((st.shape[1] * G, st.shape[0] * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": len(parts), "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
    for n, t in cp.plates(a).items():
        if n.startswith("wrist"): t = np.zeros_like(t); q = cp.JOINTS[cp.ELBOW[n][0]][1]; t[int(q[1]), int(q[0])] = (0, 0, 0, 1)      # nothing: the cuff covers the joint
        j, par, _ = cp.ELBOW[n]; ys, xs = np.nonzero(t[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; im = Image.fromarray(t[y0:y1, x0:x1]); im.resize((im.width * G, im.height * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": max(p["z"] for p in parts if p["name"] in (j, par)) + 0.5, "parent": par, "pivot": to_rig(*cp.JOINTS[j][1]), "origin": to_rig(x0, y0)})
    S, E, Wr = (cp.JOINTS[k][1] for k in ("arm_l", "forearm_l", "hand_l")); whole = a.copy(); whole[~(cp.mask([(34, 38), (50, 38), (50, 60), (47, 66), (44, 71), (33, 71)]) & (a[..., 3] > 0))] = 0
    for slot, n, t in (("hand_l", "hand_l_open", hands.opened(pics["hand_l"])), ("hand_l", "hand_l_fist", hands.shut(pics["hand_l"])), ("arm_l", "arm_l_out", hands.limb(whole, S, E, [(0, 5.2), (0.5, 5.4), (1, 4.8)])), ("forearm_l", "forearm_l_out", hands.cuff(hands.limb(whole, E, Wr, [(0, 4.8), (0.3, 5.0), (0.75, 4.0), (1, 4.0)]), Wr, ((Wr[0] - E[0]) / math.dist(E, Wr), (Wr[1] - E[1]) / math.dist(E, Wr))))):
        ys, xs = np.nonzero(t[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; im = Image.fromarray(t[y0:y1, x0:x1]); im.resize((im.width * G, im.height * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": next(p["z"] for p in parts if p["name"] == "forearm_l") - 0.3 if slot == "hand_l" else next(p["z"] for p in parts if p["name"] == slot), "parent": slot, "pivot": to_rig(*cp.JOINTS[slot][1]), "origin": to_rig(x0, y0)})
    parts.append({"name": "wrist_l_out", "texture": "ground.png", "z": 0, "parent": "wrist_l", "pivot": to_rig(*cp.JOINTS["hand_l"][1]), "origin": to_rig(*cp.JOINTS["hand_l"][1])})      # nothing: the cuff covers the joint
    hz = next(p["z"] for p in parts if p["name"] == "hand_l_fist")
    def piece(n, par, joint, t, z):
        ys, xs = np.nonzero(t[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; im = Image.fromarray(t[y0:y1, x0:x1]); im.resize((im.width * G, im.height * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": z, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
    at = {p["name"]: p for p in parts}      # his right hand rests behind his back: behind him there, and a second set in front for when he needs it ("_fore")
    for k, (n, z) in enumerate((("hand_r", 0.40), ("wrist_r", 0.42), ("forearm_r", 0.44), ("elbow_r", 0.46), ("arm_r", 0.5))):
        if n != "arm_r": parts.append(dict(at[n], name=n + "_fore", parent=n, pivot=at[n]["pivot"]))
        at[n]["z"] = z
    whole_r = pics["arm_r"].copy(); m = pics["forearm_r"][..., 3] > 0; whole_r[m] = pics["forearm_r"][m]; Sr, Er, Wq = (cp.JOINTS[k][1] for k in ("arm_r", "forearm_r", "hand_r")); up = at["torso"]["z"]; dx = int(round(Wq[0] - Wr[0])); dy = int(round(Wq[1] - Wr[1]))      # the right arm that reaches for the sword
    piece("arm_r_out", "arm_r", Sr, hands.limb(whole_r, Sr, Er, [(0, 5.2), (0.5, 5.4), (1, 4.8)]), up + 1.6); piece("forearm_r_out", "forearm_r", Er, hands.cuff(hands.limb(whole_r, Er, Wq, [(0, 4.8), (0.3, 5.0), (0.75, 4.0), (1, 4.0)]), Wq, ((Wq[0] - Er[0]) / math.dist(Er, Wq), (Wq[1] - Er[1]) / math.dist(Er, Wq))), up + 1.7)
    piece("hand_r_grip", "hand_r", Wq, np.roll(hands.shut(pics["hand_l"]), (dy, dx), (0, 1)), hz); piece("hand_r_open", "hand_r", Wq, np.roll(hands.opened(pics["hand_l"]), (dy, dx), (0, 1)), up + 1.55); parts.append({"name": "wrist_r_out", "texture": "ground.png", "z": 0, "parent": "wrist_r", "pivot": to_rig(*Wq), "origin": to_rig(*Wq)})
    for i, (n, par, joint, t) in enumerate(cape.parts()): piece(n, par, joint, t, 0.1 + 0.01 * i)
    for i, p in enumerate(sorted(parts, key=lambda p: p["z"])): p["rank"] = i
    same = {}      # the hand's other shapes stay on its own level
    for p in parts: same.setdefault(p["z"], p["rank"])
    for p in parts: p["z"] = same[p["z"]]; del p["rank"]
    order = {p["name"]: p for p in parts}; deep = lambda n: 1 + deep(order[n]["parent"]) if order[n]["parent"] else 0; parts.sort(key=lambda p: deep(p["name"]))
    loc = lambda p, xy: [round(to_rig(*xy)[i] - order[p]["pivot"][i], 1) for i in (0, 1)]; points = {k: [p, loc(p, xy)] for k, (p, xy) in FX_POINTS.items()}; rv, warn, anims = vp.Rig(order), [], {}
    for m in MODS: anims.update(m.build(rv, warn))
    for w in sorted(set(warn)): print("  ", w)
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "nearest", "snap": True, "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": parts, "swaps": {"hand_l": ["hand_l", "hand_l_open", "hand_l_fist"], "arm_l": ["arm_l", "arm_l_out"], "forearm_l": ["forearm_l", "forearm_l_out"], "wrist_l": ["wrist_l", "wrist_l_out"], "arm_r": ["arm_r", "arm_r_out"], "hand_r": ["hand_r", "hand_r_fore", "hand_r_grip", "hand_r_open"], "forearm_r": ["forearm_r", "forearm_r_fore", "forearm_r_out"], "wrist_r": ["wrist_r", "wrist_r_fore", "wrist_r_out"], "elbow_r": ["elbow_r", "elbow_r_fore"]},
           "flicker": {"fps": FPS, "frames": FRAMES, "parts": ["core"]}, "weapon": {"joint": "hand_l", "tip": points["palm_l"][1]}, "reach": 220, "anims": anims,
           "eyes": [loc("head", e) for e in EYES], "eye_colors": ["ff4a18", "ffe0a0", "ff7a20"], "ash_colors": {"ember": "ff9a30", "fade": "7a1a14", "ash": "17131c"}, "dissolve_h": 450, "fx_points": points, "smears": [], "bursts": {}}
    for mod in MODS:
        meta = getattr(mod, "META", {}); rig["smears"] += meta.get("smears", []); rig["bursts"].update(meta.get("bursts", {})); rig["fx_points"].update(meta.get("fx_points", {})); rig.setdefault("loops", []).extend(meta.get("loops", []))
        if "enter" in meta: rig["enter"] = meta["enter"]
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": []}
    (out / "rig.json").write_text(json.dumps(rig, separators=(",", ":"), ensure_ascii=False) + "\n"); Image.fromarray(a).crop((46, 10, 75, 42)).resize((29 * 7, 32 * 7), 0).save(out / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]))


if __name__ == "__main__": main()
