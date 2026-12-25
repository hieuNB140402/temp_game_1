"""Build Bloodmail's cut-out rig from the owner's sheet (../../source): 64 x 64 art px at the hero's pixel (G = 6 rig px an art px at display 0.8271 = 4.96 pt). cut_parts.py cuts
the 19 parts, the joints below are ours; clips: bm_anims.py. Every part with cracks has three more pictures (_h1 awake, _h2 burning, _h3 run dry), swapped by a clip's `hot`.
Usage: python -I build_bloodmail.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_bloodmail/rig/)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import bm_anims  # noqa: E402
import bm_enter  # noqa: E402
import bm_pose as bp  # noqa: E402
import cut_parts  # noqa: E402

G = 6
SIZE = 834             # 139 cells: with "snap" the game shows the figure on that one grid, so every number here must be a multiple of G
ANCHOR = (438, 660)
FEET = (33.0, 61.0)
VFX = "res://assets/sprites/vfx/enemy_bloodmail/"
LF, LN = bp.LEGS["l"], bp.LEGS["r"]
JOINTS = {"ground": ("", FEET), "hip": ("", (32.5, 39.0)), "hips": ("hip", (32.5, 39.0)), "torso": ("hip", (32.0, 36.0)), "head": ("torso", (31.5, 21.0)), "tab": ("hip", (30.5, 37.5)),
          "thigh_far": ("hip", LF[3]), "shin_far": ("thigh_far", LF[4]), "foot_far": ("shin_far", LF[5]), "thigh_near": ("hip", LN[3]), "shin_near": ("thigh_near", LN[4]), "foot_near": ("shin_near", LN[5]),
          "pad_far": ("torso", (25.0, 22.0)), "far_upper": ("torso", bp.FAR[3]), "far_fore": ("far_upper", bp.FAR[4]), "far_hand": ("far_fore", bp.FAR[5]),
          "pad_near": ("torso", (39.5, 22.0)), "near_upper": ("torso", bp.NEAR[3]), "near_fore": ("near_upper", bp.NEAR[4]), "near_hand": ("near_fore", bp.NEAR[5]), "glaive": ("near_hand", bp.GRIP)}
POINTS = {"chest": ("torso", (31.0, 27.0)), "head_top": ("head", (32.0, 5.0)), "stump": ("torso", (40.5, 26.5)), "visor": ("head", (30.0, 20.0)), "halo": ("head", (31.5, 4.0)), "tip": ("glaive", bp.TIP), "blade": ("glaive", bp.HEAD), "butt": ("glaive", (60.0, 29.5)), "base": ("ground", FEET), "palm": ("far_hand", (21.0, 41.0)), "back": ("torso", (37.0, 24.0))}
LOOPS = [{"param": p, "sheet": VFX + n, "at": at, "loop": loop, "level": True, **({"z": z} if z else {})} for p, n, at, loop, z in (
    ("drip", "blade_drip", "tip", True, 0), ("spurt", "blood_spurt", "chest", False, 0), ("leak", "visor_leak", "visor", True, 0), ("climb", "blood_climb", "base", False, 0), ("gush", "blood_gush", "base", False, 0), ("last", "blood_last", "base", False, -40), ("dust", "heap_dust", "base", False, 0))]
CLOTH = {"tab": (3, 13, 0.9, 0.5, 2.7, 0.0)}   # top, rows, sway, lift, speed, phase
PAD = 6


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


bp.Rig.at = staticmethod(to_rig)


def solver(pics: dict, parts: dict) -> bp.Rig:
    r = bp.Rig(parts); r.points = {}
    for n, a in pics.items(): px, py = r.pivot[n]; r.points[n] = [(x - px, y - py) for q in np.argwhere(a[..., 3] > 0) for x, y in [to_rig(q[1] + 0.5, q[0] + 1)]]
    return r


def smooth(c: np.ndarray) -> np.ndarray:
    """Three times as large by the Scale3x rule, then doubled: turned and sampled once a cell the edges stay clean lines (RotSprite's way); unturned it gives the drawing back."""
    v = c.astype(np.int64); k = np.where(v[..., 3] > 0, (v[..., 0] << 16 | v[..., 1] << 8 | v[..., 2]) + 1, 0); p = np.pad(k, 1); h, w = k.shape
    A, B, C, D, E, F, G_, H, I = (p[y:y + h, x:x + w] for y in range(3) for x in range(3)); o = np.repeat(np.repeat(E, 3, 0), 3, 1); eq = lambda a, b: a == b; n = lambda a, b: a != b; q = (n(B, H) & n(D, F))
    def put(y, x, m, val): t = o[y::3, x::3]; t[m] = val[m]
    put(0, 0, q & eq(D, B), D); put(0, 1, q & ((eq(D, B) & n(E, C)) | (eq(B, F) & n(E, A))), B); put(0, 2, q & eq(B, F), F); put(1, 0, q & ((eq(D, B) & n(E, G_)) | (eq(D, H) & n(E, A))), D)
    put(1, 2, q & ((eq(B, F) & n(E, I)) | (eq(H, F) & n(E, C))), F); put(2, 0, q & eq(D, H), D); put(2, 1, q & ((eq(D, H) & n(E, I)) | (eq(H, F) & n(E, G_))), H); put(2, 2, q & eq(H, F), F)
    r = np.zeros((h * 3, w * 3, 4), np.uint8); m = o > 0; z = o[m] - 1; r[m] = np.stack([z >> 16, z >> 8 & 255, z & 255, np.full(z.shape, 255)], 1).astype(np.uint8); return np.repeat(np.repeat(r, 2, 0), 2, 1)


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    A, pics = cut_parts.cut(src); parts = []; Image.new("RGBA", (1, 1)).save(out / "_empty.png")
    def save(name, c): Image.fromarray(np.repeat(np.repeat(c, G, 0), G, 1) if name in CLOTH else smooth(c)).save(out / f"{name}.png")
    for i, n in enumerate(["ground", "hip"] + cut_parts.Z):
        par, joint = JOINTS[n]; z = i * 2 - 26
        if n not in pics: parts.append({"name": n, "texture": "_empty.png", "z": 0, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(*joint)}); continue
        a = pics[n]; ys, xs = np.nonzero(a[..., 3]); x0, y0 = int(xs.min()), int(ys.min()); box = (slice(y0, ys.max() + 1), slice(x0, xs.max() + 1)); c = a[box]
        if n in CLOTH: c = np.pad(c, ((PAD, PAD), (PAD, PAD), (0, 0))); x0 -= PAD; y0 -= PAD
        save(n, c); parts.append({"name": n, "texture": f"{n}.png", "z": z, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
        if n in bp.HOTS:
            for k in (1, 2, 3): save(f"{n}_h{k}", cut_parts.lit(a, k)[box]); parts.append({"name": f"{n}_h{k}", "texture": f"{n}_h{k}.png", "z": z, "parent": n, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
    pt = {k: [p, [round((x - JOINTS[p][1][0]) * G, 1), round((y - JOINTS[p][1][1]) * G, 1)]] for k, (p, (x, y)) in POINTS.items()}; hx, hy = JOINTS["head"][1]
    eye = lambda x, y: [round((x - hx) * G, 1), round((y - hy) * G, 1)]
    done, left = [], list(parts)   # parents first (CutoutRig joins them in four passes only); z stays the drawing order
    while left: nxt = next(p for p in left if not p["parent"] or p["parent"] in {q["name"] for q in done}); done.append(nxt); left.remove(nxt)
    rig = {"size": SIZE, "scale": 1, "display": 0.8271, "filter": "nearest", "snap": True, "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": done, "enter": bm_enter.META,
           "weapon": {"joint": "glaive", "tip": pt["tip"][1]}, "reach": 300, "swaps": {n: [n, n + "_h1", n + "_h2", n + "_h3"] for n in bp.HOTS}, "anims": bm_anims.build(solver(pics, {p["name"]: p for p in done if not p["name"].endswith(("_h1", "_h2", "_h3"))})),
           "eyes": [eye(28.0, 15.5), eye(31.0, 14.5)], "fx_points": pt, "eye_colors": ["d8202c", "ffd2a0", "7a1420"], "ash_colors": {"ember": "d8303a", "fade": "3f1520", "ash": "15131c"}, "dissolve_h": 370, "smears": [], "bursts": {}, "loops": LOOPS,
           "cloth": {n: dict(zip(("top", "rows", "sway", "lift", "speed", "phase"), (v[0] + PAD, *v[1:]))) for n, v in CLOTH.items()}}
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [], "fx": {}}
    (out / "rig.json").write_text(json.dumps(rig, ensure_ascii=False)); root = next((p for p in Path(__file__).resolve().parents if (p / "tools/rig/slim_rig.py").exists()), Path.home() / "Android/Game/temp_game_1")
    if root: sys.path.insert(0, str(root / "tools" / "rig")); import slim_rig; slim_rig.slim_file(out / "rig.json")
    Image.fromarray(A).crop((21, 3, 49, 31)).resize((168, 168), 0).save(out / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]), "rig.json", (out / "rig.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
