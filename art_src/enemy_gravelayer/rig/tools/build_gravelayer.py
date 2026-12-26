"""Build the Gravelayer's cut-out rig from the owner's picture: 85 x 85 art px at the hero's pixel (G = 6 rig px an art px). cut_parts.py cuts the 17 parts, the joints below are ours;
clips: gl_anims.py. Every part with names cut into it has three more pictures (_h1 awake, _h2 at full light, _h3 dark), swapped by a clip's `hot`.
Usage: python -I build_gravelayer.py <native.png> <out dir>   (copy <out> to assets/sprites/units/enemy_gravelayer/rig/)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cut_parts  # noqa: E402
import gl_anims  # noqa: E402
import gl_pose as gp  # noqa: E402

G = 6
SIZE = 1020            # 170 cells ("snap": the whole figure is shown on that one grid)
ANCHOR = (510, 822)
FEET = (43.0, 82.0)
DISPLAY = 0.8271
A_, L_ = gp.ARMS, gp.LEGS
JOINTS = {"ground": ("", FEET), "hip": ("", (42.0, 54.0)), "hips": ("hip", (42.0, 54.0)), "torso": ("hip", (42.0, 46.0)), "head": ("torso", (38.0, 29.0)), "pad_far": ("torso", (23.0, 27.0)), "pad_near": ("torso", (61.0, 26.0))}
for _s, _p in (("l", "torso"), ("r", "torso")): u, f, h, S, E, W = A_[_s]; JOINTS.update({u: (_p, S), f: (u, E), h: (f, W)})
for _s in "lr": u, f, h, S, E, W = L_[_s]; JOINTS.update({u: ("hip", S), f: (u, E), h: (f, W)})
POINTS = {"chest": ("torso", (41.0, 36.0)), "head_top": ("head", (37.0, 12.0)), "fist_far": ("fist_far", (13.0, 61.0)), "fist_near": ("fist_near", (70.0, 61.0)), "eyes": ("head", (36.0, 21.5)), "base": ("ground", FEET)}

VFX = "res://assets/sprites/vfx/enemy_gravelayer/"
LOOPS = [{"param": p, "sheet": VFX + n, "at": at, "loop": loop, "level": True} for p, n, at, loop in (("chips", "stone_chips", "chest", False), ("slam", "fist_dust", "fist_far", False), ("grit", "grit", "chest", True), ("names", "names_leave", "base", False), ("heap", "heap_dust", "base", False))]


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


gp.Rig.at = staticmethod(to_rig)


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
    for i, n in enumerate(["ground", "hip"] + cut_parts.Z):
        par, joint = JOINTS[n]; z = i * 2 - 26
        if n not in pics: parts.append({"name": n, "texture": "_empty.png", "z": 0, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(*joint)}); continue
        a = pics[n]; ys, xs = np.nonzero(a[..., 3]); x0, y0 = int(xs.min()), int(ys.min()); box = (slice(y0, ys.max() + 1), slice(x0, xs.max() + 1))
        Image.fromarray(smooth(a[box])).save(out / f"{n}.png"); parts.append({"name": n, "texture": f"{n}.png", "z": z, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
        if n in gp.HOTS:
            for k in (1, 2, 3): Image.fromarray(smooth(cut_parts.lit(a, k)[box])).save(out / f"{n}_h{k}.png"); parts.append({"name": f"{n}_h{k}", "texture": f"{n}_h{k}.png", "z": z, "parent": n, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
    pt = {k: [p, [round((x - JOINTS[p][1][0]) * G, 1), round((y - JOINTS[p][1][1]) * G, 1)]] for k, (p, (x, y)) in POINTS.items()}; hx, hy = JOINTS["head"][1]
    eye = lambda x, y: [round((x - hx) * G, 1), round((y - hy) * G, 1)]
    done, left = [], list(parts)   # parents first (CutoutRig joins them in four passes only); z stays the drawing order
    while left: nxt = next(p for p in left if not p["parent"] or p["parent"] in {q["name"] for q in done}); done.append(nxt); left.remove(nxt)
    r = gp.Rig({p["name"]: p for p in done if not p["name"].endswith(("_h1", "_h2", "_h3"))}); r.points = {}
    for n, a in pics.items(): px, py = r.pivot[n]; r.points[n] = [(x - px, y - py) for q in np.argwhere(a[..., 3] > 0) for x, y in [to_rig(q[1] + 0.5, q[0] + 1)]]
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "nearest", "snap": True, "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": done,
           "weapon": {"joint": "fist_far", "tip": pt["fist_far"][1]}, "reach": 300, "swaps": {n: [n, n + "_h1", n + "_h2", n + "_h3"] for n in gp.HOTS}, "anims": gl_anims.build(r),
           "eyes": [eye(33.5, 21.5), eye(39.5, 21.5)], "fx_points": pt, "eye_colors": ["38bfe0", "c8f8ff", "1c5a70"], "ash_colors": {"ember": "58d4f0", "fade": "24434c", "ash": "2a2824"}, "dissolve_h": 460, "smears": [], "bursts": {}, "loops": LOOPS, "cloth": {}, "enter": {"still": [VFX + "cairn", 0, 0], "shakes": [[0.12, 3.0, 0.1], [0.44, 5.0, 0.1], [0.74, 6.0, 0.12], [0.98, 11.0, 0.2]]}}
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [], "fx": {}}
    (out / "rig.json").write_text(json.dumps(rig, ensure_ascii=False)); print("parts", len(parts), "anims", len(rig["anims"]), "rig.json", (out / "rig.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
