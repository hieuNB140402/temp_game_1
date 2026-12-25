"""Build Azkarn's cut-out rig from the owner's 128 x 128 picture (G 4: the other S bosses' pixel and height).
Usage: python -I build_azkarn.py <source dir> <out dir>   (copy <out> to assets/sprites/units/enemy_azkarn/rig/)
AZKARN_EXTRA=<a.py>:<b.py> adds clip modules (build(rig, warn) -> {name: clip}, META)."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import azkarn_anims  # noqa: E402
import azkarn_pose as vp  # noqa: E402
import cut_parts as cp  # noqa: E402

G, SIZE, DISPLAY = 4, 1000, 0.8271
ANCHOR, FEET = (500, 860), (62.0, 126.0)   # the unit's origin on the canvas; the stone lies 3 art px under his foot: he floats
FRAMES, FPS = 8, 9
TURNS = [3.75, 7.5, 11.25, 15.0, 18.75, 22.5, 26.25, 30.0, 33.75, 37.5, 41.25]   # the ring of fire drawn anew at each of these angles: a turned picture would lose its pixels
FX_POINTS = {"chest": ("torso", (65, 52)), "core": ("core", (66, 51.5)), "head_top": ("head", (64, 24)), "ground_mid": ("ground", (62, 126)), "halo_mid": ("halo", (64, 47.5)),
             "palm": ("hand_l", (38.5, 65)), "blade_eye": ("scythe", (108, 94.5)), "blade_tip": ("scythe", (79, 113.5)), "blade_horn": ("scythe", (111, 75)), "spear": ("scythe", (119, 104)), "butt": ("scythe", (36, 30)), "blade_in": ("scythe", (97, 84.5))}
EYES = [(61.0, 39.0), (63.8, 39.0)]


def to_rig(x: float, y: float) -> list: return [round(ANCHOR[0] + (x - FEET[0]) * G, 1), round(ANCHOR[1] + (y - FEET[1]) * G, 1)]


def burn(a: np.ndarray, n: str, k: int) -> np.ndarray:
    """Fire that lives in place: light runs outward along the ring's spikes and round it; the drawing never moves by less than a pixel."""
    o = a.copy(); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] + 0.5
    cx, cy = (64.0, 47.5) if n == "halo" else (66.0, 51.5); r, th = np.hypot(xx - cx, yy - cy), np.arctan2(yy - cy, xx - cx)
    w = np.sin(math.tau * (k / FRAMES) - (r - 27) * 0.55 + 0.9 * np.sin(4 * th)) if n == "halo" else np.sin(math.tau * k / FRAMES - r * 0.9)
    g = 1.0 + (0.17 if n == "halo" else 0.2) * np.round(w * 2) / 2; m = a[..., 3] > 0
    o[m, :3] = np.clip(a[m][:, :3] * g[m][:, None], 0, 255).astype(np.uint8)
    return o


def smooth(a: np.ndarray, times: int) -> np.ndarray:
    """Scale2x, again and again: the drawing's stairs become slopes, no new colour appears."""
    for _ in range(times):
        p = np.pad(a, ((1, 1), (1, 1), (0, 0))); c, u, d, l, r = p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
        eq = lambda x, y: (x == y).all(-1)[..., None]; ok = ~eq(u, d) & ~eq(l, r); o = np.zeros((a.shape[0] * 2, a.shape[1] * 2, 4), a.dtype)
        o[::2, ::2], o[::2, 1::2] = np.where(eq(l, u) & ok, l, c), np.where(eq(u, r) & ok, r, c); o[1::2, ::2], o[1::2, 1::2] = np.where(eq(l, d) & ok, l, c), np.where(eq(d, r) & ok, r, c)
        a = o
    return a


def turned(a: np.ndarray, deg: float) -> np.ndarray:
    """The ring at another hour: each pixel takes the colour most of it would show; the thin outer line is drawn anew, a pixel thick and unbroken."""
    k = 8; yy, xx = np.mgrid[0:128, 0:128] + 0.5; r = np.hypot(xx - 64, yy - 47.5); th = np.degrees(np.arctan2(yy - 47.5, xx - 64)); near = np.abs((th + 22.5) % 45 - 22.5)
    core = a.copy(); core[(r > 32.4) & (near > 9)] = 0; line = a[(r > 32.4) & (near > 12) & (a[..., 3] > 0)]; red = np.median(line[:, :3], axis=0)
    big = smooth(core, 3); Y, X = (np.mgrid[0:128 * k, 0:128 * k] + 0.5) / k; X, Y = X - 64, Y - 47.5; c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    u, v = np.floor((X * c + Y * s + 64) * k).astype(int), np.floor((-X * s + Y * c + 47.5) * k).astype(int); ok = (u >= 0) & (v >= 0) & (u < 128 * k) & (v < 128 * k)
    code = (big.astype(np.int64) * [1 << 24, 1 << 16, 1 << 8, 1]).sum(-1); code[big[..., 3] == 0] = -1; names, idx = np.unique(code, return_inverse=True); idx = idx.reshape(code.shape)
    pal = np.array([[c >> 24 & 255, c >> 16 & 255, c >> 8 & 255, 255] for c in names[1:].tolist()], np.uint8)
    f = np.zeros_like(idx); f[ok] = idx[v[ok], u[ok]]; f = f.reshape(128, k, 128, k).transpose(0, 2, 1, 3).reshape(128, 128, k * k); o = np.zeros_like(a)
    for y, x in np.argwhere((f > 0).sum(-1) >= k * k * 0.42): o[y, x] = pal[np.bincount(f[y, x][f[y, x] > 0]).argmax() - 1]
    for i in range(1440):
        t = math.radians(i / 4); g = abs((i / 4 - deg + 22.5) % 45 - 22.5)
        if g > 9.5 and not 21.5 < g:
            x, y = int(math.floor(64 + 34.2 * math.cos(t))), int(math.floor(47.5 + 34.2 * math.sin(t)))
            if o[y, x, 3] == 0: o[y, x] = (*red.astype(int), 255)
    return o


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    a = cp.load(src); pics = cp.cut(a)[1]
    print("rest pose vs the owner's picture: %d px off" % int((np.abs(cp.rest(pics).astype(int) - a).max(-1) > 0).sum()))
    Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(out / "ground.png")
    parts = [{"name": "ground", "texture": "ground.png", "z": 0, "parent": "", "pivot": list(ANCHOR), "origin": list(ANCHOR)}]
    for n in cp.Z:
        par, joint, _ = cp.JOINTS[n]; fr = [burn(pics[n], n, k) for k in range(FRAMES)] if n in ("halo", "core") else [pics[n]]
        ys, xs = np.nonzero(pics[n][..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        st = np.concatenate([f[y0:y1, x0:x1] for f in fr], axis=1); Image.fromarray(st).resize((st.shape[1] * G, st.shape[0] * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": len(parts), "parent": par, "pivot": to_rig(*joint), "origin": to_rig(x0, y0)})
    turns = ["halo"]
    for i, deg in enumerate(TURNS):
        t = turned(pics["halo"], deg); ys, xs = np.nonzero(t[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; n = "halo_%d" % (i + 1); turns.append(n)
        im = Image.fromarray(t[y0:y1, x0:x1]); im.resize((im.width * G, im.height * G), 0).save(out / f"{n}.png")
        parts.append({"name": n, "texture": f"{n}.png", "z": 1, "parent": "halo", "pivot": to_rig(*cp.JOINTS["halo"][1]), "origin": to_rig(x0, y0)})
    order = {p["name"]: p for p in parts}; deep = lambda n: 1 + deep(order[n]["parent"]) if order[n]["parent"] else 0
    parts.sort(key=lambda p: deep(p["name"]))
    piv = lambda p: order[p]["pivot"]; loc = lambda p, xy: [round(to_rig(*xy)[i] - piv(p)[i], 1) for i in (0, 1)]
    points = {k: [p, loc(p, xy)] for k, (p, xy) in FX_POINTS.items()}
    rig = {"size": SIZE, "scale": 1, "display": DISPLAY, "filter": "nearest", "snap": True, "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": list(ANCHOR), "grid": G, "parts": parts, "swaps": {"halo": turns},
           "flicker": {"fps": FPS, "frames": FRAMES, "parts": ["halo", "core"]}, "weapon": {"joint": "scythe", "tip": points["blade_tip"][1]}, "reach": 300, "anims": azkarn_anims.build(order),
           "eyes": [loc("head", e) for e in EYES], "eye_colors": ["ff4a18", "ffe0a0", "ff7a20"], "ash_colors": {"ember": "ff9a30", "fade": "7a1a14", "ash": "17131c"}, "dissolve_h": 420, "fx_points": points, "smears": [], "bursts": {}}
    for mod in [azkarn_anims.azkarn_states] + azkarn_anims.EXTRA:
        meta = getattr(mod, "META", {}); rig["smears"] += meta.get("smears", []); rig["bursts"].update(meta.get("bursts", {})); rig["fx_points"].update(meta.get("fx_points", {})); rig.setdefault("loops", []).extend(meta.get("loops", []))
        if "enter" in meta: rig["enter"] = meta["enter"]      # UnitEntrance
    rig["anims"]["rest"] = {"duration": 1.0, "loop": True, "tracks": []}
    (out / "rig.json").write_text(json.dumps(rig, separators=(",", ":"), ensure_ascii=False) + "\n")
    Image.fromarray(a).crop((50, 22, 79, 54)).resize((29 * 7, 32 * 7), 0).save(out / "portrait.png")
    print("parts", len(parts), "anims", len(rig["anims"]))


if __name__ == "__main__": main()
