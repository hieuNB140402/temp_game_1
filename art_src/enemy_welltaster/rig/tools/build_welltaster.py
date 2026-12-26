"""Build the Welltaster's cut-out rig from the owner's picture: 128 x 128 art px, 4 rig px an art px. cut_parts.py cuts the parts, the joints below are ours; clips: wt_anims.py.
Every part with green veins has two more pictures (_h1 flared, _h2 dark), swapped by a clip's `hot`.
Usage: python -I build_welltaster.py <native.png> <out dir>   (copy <out> to assets/sprites/units/enemy_welltaster/rig/)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import cut_parts  # noqa: E402
import wt_anims
import wt_enter  # noqa: E402
import wt_pose as gp  # noqa: E402

G = 4
SIZE = 1000            # 250 cells ("snap": the whole figure is shown on that one grid)
ANCHOR = (500, 860)
FEET = (66.0, 123.0)   # he hovers: his toes are four cells above the floor
DISPLAY = 0.8271
A_, L_ = gp.ARMS, gp.LEGS
JOINTS = {"ground": ("", FEET), "hip": ("", (66.0, 74.0)), "hips": ("hip", (66.0, 74.0)), "torso": ("hip", (66.0, 67.0)), "head": ("torso", (56.0, 48.0)), "pad_near": ("torso", (73.0, 50.0))}
for _s, _r in (("far", (49.0, 45.0)), ("near", (76.0, 44.0))): JOINTS.update({"wc_" + _s: ("torso", _r), "wb_" + _s: ("wc_" + _s, cut_parts.WRIST[_s]), "wa_" + _s: ("wb_" + _s, cut_parts.WRIST[_s])})
for _i, _n in enumerate(cut_parts.TAIL): JOINTS[_n] = (cut_parts.TAIL[_i - 1] if _i else "hip", tuple(float(v) for v in cut_parts.PATH[_i]))
for _s, _p in (("l", "torso"), ("r", "torso")): u, f, h, S, E, W = A_[_s]; JOINTS.update({u: (_p, S), f: (u, E), h: (f, W)})
for _s in "lr": u, f, h, S, E, W = L_[_s]; JOINTS.update({u: ("hip", S), f: (u, E), h: (f, W)})
POINTS = {"chest": ("torso", (58.0, 61.0)), "head_top": ("head", (52.0, 34.0)), "palm": ("hand_far", (32.0, 74.0)), "claw": ("hand_near", (86.0, 86.0)), "eyes": ("head", (48.5, 45.5)), "mouth": ("head", (50.0, 54.0)), "tail_tip": ("tail_14", (48.0, 113.0)), "base": ("ground", FEET)}

VFX = "res://assets/sprites/vfx/enemy_welltaster/"
LOOPS = [{"param": p, "sheet": VFX + n, "at": at, "loop": loop, "level": True} for p, n, at, loop in (
    ("flame", "palm_flame", "palm", True), ("slop", "slop", "palm", False), ("land", "land", "base", False), ("pour", "pour", "base", False), ("pool", "pool", "base", True), ("drink", "drink", "base", False), ("gust", "gust", "base", False), ("clear", "clear", "palm", False))]


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


gp.Rig.at = staticmethod(to_rig)


def twice(k: np.ndarray) -> np.ndarray:
    p = np.pad(k, 1); h, w = k.shape; B, D, F, H = p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[2:, 1:-1]; o = np.repeat(np.repeat(k, 2, 0), 2, 1); q = (B != H) & (D != F)
    for y, x, m, v in ((0, 0, q & (D == B), D), (0, 1, q & (B == F), F), (1, 0, q & (D == H), D), (1, 1, q & (H == F), F)): t = o[y::2, x::2]; t[m] = v[m]
    return o


def smooth(c: np.ndarray) -> np.ndarray:
    """Four times as large by the Scale2x rule: turned and sampled once a cell the edges stay clean lines; unturned it gives the drawing back."""
    v = c.astype(np.int64); o = twice(twice(np.where(v[..., 3] > 0, (v[..., 0] << 16 | v[..., 1] << 8 | v[..., 2]) + 1, 0))); r = np.zeros((*o.shape, 4), np.uint8); m = o > 0; z = o[m] - 1
    r[m] = np.stack([z >> 16, z >> 8 & 255, z & 255, np.full(z.shape, 255)], 1).astype(np.uint8); return r


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    A, pics = cut_parts.cut(src); parts = []; Image.new("RGBA", (1, 1)).save(out / "_empty.png")
    for i, n in enumerate(["ground", "hip"] + cut_parts.Z):
        par, joint = JOINTS[n]; z = i * 2 - 60
        if n not in pics: parts.append({"name": n, "texture": "_empty.png", "z": 0, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(*joint)}); continue
        a = pics[n]; ys, xs = np.nonzero(a[..., 3]); x0, y0 = int(xs.min()), int(ys.min()); box = (slice(y0, ys.max() + 1), slice(x0, xs.max() + 1))
        Image.fromarray(smooth(a[box])).save(out / f"{n}.png"); parts.append({"name": n, "texture": f"{n}.png", "z": z, "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
        if n in gp.HOTS:
            for k in (1, 2): Image.fromarray(smooth(cut_parts.lit(a, k)[box])).save(out / f"{n}_h{k}.png"); parts.append({"name": f"{n}_h{k}", "texture": f"{n}_h{k}.png", "z": z, "parent": n, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
    pt = {k: [p, [round((x - JOINTS[p][1][0]) * G, 1), round((y - JOINTS[p][1][1]) * G, 1)]] for k, (p, (x, y)) in POINTS.items()}; hx, hy = JOINTS["head"][1]
    eye = lambda x, y: [round((x - hx) * G, 1), round((y - hy) * G, 1)]
    done, left = [], list(parts)   # parents first (CutoutRig joins them in four passes only); z stays the drawing order
    while left: nxt = next(p for p in left if not p["parent"] or p["parent"] in {q["name"] for q in done}); done.append(nxt); left.remove(nxt)
    r = gp.Rig({p["name"]: p for p in done if not p["name"].endswith(("_h1", "_h2"))}); r.points = {}
    for n, a in pics.items(): px, py = r.pivot[n]; r.points[n] = [(x - px, y - py) for q in np.argwhere(a[..., 3] > 0) for x, y in [to_rig(q[1] + 0.5, q[0] + 1)]]
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "nearest", "snap": True, "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": done,
           "weapon": {"joint": "hand_far", "tip": pt["palm"][1]}, "reach": 260, "swaps": {n: [n, n + "_h1", n + "_h2"] for n in gp.HOTS}, "anims": wt_anims.build(r),
           "eyes": [eye(45.5, 45.5), eye(51.5, 45.5)], "fx_points": pt, "eye_colors": ["5ad83c", "d8ff9c", "1d5a16"], "ash_colors": {"ember": "7be04a", "fade": "1f3a1c", "ash": "1e1a22"}, "dissolve_h": 460, "smears": [], "bursts": {}, "loops": LOOPS, "cloth": {},
           "enter": {"still": [VFX + "home_well", 0, 0], "path": wt_enter.road(), "pit": 20, "shakes": [[0.07, 3.0, 0.1], [0.19, 3.0, 0.1], [0.76, 4.0, 0.12], [wt_enter.OUT, 12.0, 0.24]]}}
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": [], "fx": {}}
    (out / "rig.json").write_text(json.dumps(rig, ensure_ascii=False)); print("parts", len(parts), "anims", len(rig["anims"]), "rig.json", (out / "rig.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
