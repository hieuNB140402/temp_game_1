"""Build Malvok's cut-out rig: every part is scaled into rig space, turned to its rest angle, re-gridded onto one shared pixel grid (G rig px per art
pixel, aligned to the canvas) with the source palette, and written as a part PNG; rig.json gets parts (pivot, origin, z, parent) and the clips from
malvok_anims.py. Usage: build_malvok.py <work> <out_dir> [G] [--no-anims]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk  # noqa: E402

W = Path(sys.argv[1])
OUT = Path(sys.argv[2])
G = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 5
WITH_ANIMS = "--no-anims" not in sys.argv
FAITHFUL = "--faithful" in sys.argv
FULL_PNG = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--full=")), "")
ART = 16                    # full.png is a 16x blow-up of 128x128 pixel art: every edge sits on x, y = 0 mod 16


def _red(rgb: np.ndarray) -> np.ndarray:
    return (rgb[..., 0] > 150) & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 90)   # parts cut from full.png by faithful_parts.py (the rig at rest is the reference picture)
U = 4                       # supersampling while re-gridding
SIZE = 640                  # rig viewport (square)
ANCHOR = (340, 600)         # canvas point under the feet = the unit's origin
HEIGHT_RIG = 354            # horn tip to ground, rig px (1.25x the samurai's 283)
TOP_Y = 177                 # horn tip, full px
S_RIG = HEIGHT_RIG / (sk.GROUND_Y - TOP_Y)
ROOT_X = sk.ROOT_POS[0]
GROUND_REF = sk.GROUND_Y
DISPLAY = 1.0
if FAITHFUL:   # one art pixel of the reference = one G-px cell of the rig, on the same grid; the view is shrunk to keep the planned height
    S_RIG = G / ART
    ROOT_X, GROUND_REF, TOP_REF = 1120.0, 1888.0, 176.0   # the root column and the feet's last art row, snapped to the art grid
    DISPLAY = HEIGHT_RIG / ((GROUND_REF - TOP_REF) * S_RIG)
ANIM_K = S_RIG / (HEIGHT_RIG / (sk.GROUND_Y - TOP_Y))   # the clips are authored at the 354 px scale

NAMES = {   # skeleton part -> rig part name (front = the near, sword side)
    "pelvis": "pelvis", "torso": "torso", "head": "head", "jaw": "jaw", "cape": "cape", "pauldron_r": "arm_back", "fore_r": "fore_back",
    "claw_r": "claw_back", "arm_l": "arm_front", "fore_l": "fore_front", "claw_l": "claw_front", "cleaver": "cleaver", "loincloth": "loincloth",
    "thigh_l": "thigh_front", "shin_l": "shin_front", "foot_l": "foot_front", "thigh_r": "thigh_back", "shin_r": "shin_back", "foot_r": "foot_back",
    "tail_base": "tail_base", "tail_tip": "tail_mid", "tail_mid": "tail_tip", "spine_0": "spine_0", "spine_1": "spine_1", "spine_2": "spine_2",
}


def to_rig(p):
    return ((p[0] - ROOT_X) * S_RIG + ANCHOR[0], (p[1] - GROUND_REF) * S_RIG + ANCHOR[1])


def source(name: str) -> Image.Image:
    if FAITHFUL:
        return Image.open(W / "faithful" / f"{name}.png").convert("RGBA")
    return Image.open(W / ("cleaver.png" if name == "cleaver" else f"sheet_{name}.png")).convert("RGBA")


def palette() -> np.ndarray:
    ims = [source(n) for n in sk.PARTS]
    w = sum(i.width for i in ims); h = max(i.height for i in ims)
    strip = Image.new("RGBA", (w, h), (0, 0, 0, 0)); x = 0
    for i in ims:
        strip.alpha_composite(i, (x, 0)); x += i.width
    a = np.asarray(strip)
    px = a[a[:, :, 3] > 200][:, :3]
    q = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8), "RGB").quantize(colors=48, method=Image.MEDIANCUT)
    pal = np.array(q.getpalette()[:48 * 3], float).reshape(-1, 3)
    pal = np.vstack([pal, [[35, 31, 32]]])   # the outline colour of the reference (#231F20)
    return pal


def regrid(name: str, t: dict, pal: np.ndarray):
    im = source(name)
    k = t["scale"] * S_RIG * U
    im = im.convert("RGBa").resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert("RGBA")
    px, py = t["pivot"][0] * k, t["pivot"][1] * k
    r = int(max(px, im.width - px, py, im.height - py)) + 4
    pad = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    pad.alpha_composite(im, (int(round(r - px)), int(round(r - py))))
    rot = pad.convert("RGBa").rotate(-t["angle"], resample=Image.BICUBIC).convert("RGBA")
    wx, wy = to_rig(t["pos"])
    cx, cy = wx * U, wy * U
    canvas = Image.new("RGBA", (SIZE * U, SIZE * U), (0, 0, 0, 0))
    canvas.alpha_composite(rot, (int(round(cx - r)), int(round(cy - r))))
    a = np.asarray(canvas).astype(np.float32)
    c = G * U
    n = SIZE // G
    al = a[:, :, 3] / 255.0
    ys, xs = np.where(al > 0.02)
    if len(ys) == 0:
        return None
    # work on the cells the part touches only
    cy0, cy1 = ys.min() // c, ys.max() // c + 1
    cx0, cx1 = xs.min() // c, xs.max() // c + 1
    sub = a[cy0 * c:cy1 * c, cx0 * c:cx1 * c]
    hh, ww = cy1 - cy0, cx1 - cx0
    sa = sub[:, :, 3] / 255.0
    rgb = sub[:, :, :3]
    idx = ((rgb.reshape(-1, 1, 3) - pal[None, :, :]) ** 2).sum(2).argmin(1).reshape(sa.shape)
    lum = (pal * [0.3, 0.59, 0.11]).sum(1)
    weight = np.where(lum < 55, 1.35, 1.0)   # dark lines win ties, so the outlines of the source survive
    cells_a = sa.reshape(hh, c, ww, c).mean(axis=(1, 3))
    on = cells_a >= 0.5
    blocks = idx.reshape(hh, c, ww, c).transpose(0, 2, 1, 3).reshape(hh, ww, c * c)
    bal = (sa > 0.5).reshape(hh, c, ww, c).transpose(0, 2, 1, 3).reshape(hh, ww, c * c)
    col = np.zeros((hh, ww), np.int32)
    for yy, xx in zip(*np.where(on)):
        v = blocks[yy, xx][bal[yy, xx]]
        if len(v) == 0:
            v = blocks[yy, xx]
        cnt = np.bincount(v, minlength=len(pal)) * weight
        col[yy, xx] = int(cnt.argmax())
    # inner outline: silhouette cells take the darkest colour unless they already are dark
    dark = int(lum.argmin())
    padded = np.pad(on, 1)
    edge = on & ~(padded[:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, :-2] & padded[1:-1, 2:])
    col[edge & (lum[col] > 60)] = dark
    if not on.any():
        return None
    yy, xx = np.where(on)
    y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    out[:, :, :3] = pal[col[y0:y1, x0:x1]].astype(np.uint8)
    out[:, :, 3] = np.where(on[y0:y1, x0:x1], 255, 0)
    x0 += cx0; x1 += cx0; y0 += cy0; y1 += cy0
    tex = Image.fromarray(out, "RGBA").resize(((x1 - x0) * G, (y1 - y0) * G), Image.NEAREST)
    return tex, (int(x0 * G), int(y0 * G)), (round(wx, 1), round(wy, 1))


def regrid_exact(name: str, t: dict, bbox0):
    """A full-space crop onto the rig grid, one art pixel per cell: the cell takes the median of its centre (the reference blends 1 px at each edge)."""
    a = np.asarray(source(name)).astype(np.float32)
    c = G * U                                                    # = ART: a cell of the reference is exactly one rig cell
    X0 = int(bbox0[0] - ROOT_X) + ANCHOR[0] * U
    Y0 = int(bbox0[1] - GROUND_REF) + ANCHOR[1] * U
    px, py = X0 % c, Y0 % c
    hh, ww = -(-(a.shape[0] + py) // c), -(-(a.shape[1] + px) // c)
    pad = np.zeros((hh * c, ww * c, 4), np.float32)
    pad[py:py + a.shape[0], px:px + a.shape[1]] = a
    inner = pad.reshape(hh, c, ww, c, 4)[:, c // 4:3 * c // 4, :, c // 4:3 * c // 4].transpose(0, 2, 1, 3, 4).reshape(hh, ww, -1, 4)
    on = inner[:, :, :, 3].mean(2) > 128
    rgb = np.zeros((hh, ww, 3), np.float32)
    for yy, xx in zip(*np.where(on)):
        v = inner[yy, xx]
        rgb[yy, xx] = np.median(v[v[:, 3] > 128][:, :3], axis=0)
    if not on.any():
        return None
    yy, xx = np.where(on)
    y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    out[:, :, :3] = np.clip(rgb[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    out[:, :, 3] = np.where(on[y0:y1, x0:x1], 255, 0)
    tex = Image.fromarray(out, "RGBA").resize(((x1 - x0) * G, (y1 - y0) * G), Image.NEAREST)
    cx0, cy0 = (X0 - px) // c, (Y0 - py) // c
    wx, wy = to_rig(t["pos"])
    return tex, (int((cx0 + x0) * G), int((cy0 + y0) * G)), (round(wx, 1), round(wy, 1))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    tr = sk.solve(W)
    if FAITHFUL:   # full-space crops: no rest rotation, no sheet scale, the pivot is where the joint sits in the crop
        fm = json.loads((W / "faithful.json").read_text())
        tr = {n: dict(t, angle=0, scale=1.0, pivot=tuple(fm[n]["pivot"]), bbox=tuple(fm[n]["bbox"])) for n, t in tr.items() if n in fm}
    pal = None if FAITHFUL else palette()
    parts = []
    rest = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for name in sorted(tr, key=lambda n: tr[n]["z"]):
        res = regrid_exact(name, tr[name], tr[name]["bbox"]) if FAITHFUL else regrid(name, tr[name], pal)
        if res is None:
            continue
        tex, origin, pivot = res
        rn = NAMES[name]
        tex.save(OUT / f"{rn}.png")
        parent = NAMES.get(tr[name]["parent"], "") if tr[name]["parent"] else ""
        parts.append({"name": rn, "texture": f"{rn}.png", "z": tr[name]["z"], "parent": parent, "pivot": list(pivot), "origin": list(origin)})
        rest.alpha_composite(tex, origin)
    import malvok_clean
    parts = malvok_clean.clean(OUT, parts, G, SIZE)
    Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(OUT / "_empty.png")
    parts.append({"name": "ground", "texture": "_empty.png", "z": 0, "parent": "", "pivot": list(ANCHOR), "origin": list(ANCHOR)})   # never moves: ground effects sit on it
    rig = {"size": SIZE, "scale": 1, "display": round(DISPLAY, 4), "filter": "linear", "offset": [-ANCHOR[0], -ANCHOR[1]], "ground": [ANCHOR[0], ANCHOR[1]], "grid": G, "parts": parts}
    cl = sk.load_cleaver(W)
    tip = [round((cl["tip"][0] - cl["grip"][0]) * S_RIG, 2), round((cl["tip"][1] - cl["grip"][1]) * S_RIG, 2)]
    rig["weapon"] = {"joint": "cleaver", "tip": tip}
    rig["reach"] = 240   # how far in front of the hero he stops for a melee blow (the cleaver's tip lands at the hero's front foot)
    if WITH_ANIMS:
        import malvok_anims
        rig["anims"] = malvok_anims.build({p["name"]: p for p in parts}, G, tip,
                                         {p["name"]: Image.open(OUT / p["texture"]).size for p in parts}, k=ANIM_K)
        parts += malvok_clean.gaps(OUT, parts, rig["anims"], malvok_anims.Rig, malvok_anims.sample_tracks, G, SIZE)
        parts += malvok_clean.lunge_gaps(OUT, [p for p in parts], rig["anims"], malvok_anims.Rig, malvok_anims.sample_tracks, G, SIZE)
        import malvok_hand
        parts += malvok_hand.add(OUT, parts, G)
        malvok_clean.hide(rig["anims"])
    else:
        rig["anims"] = {"idle": {"duration": 2.0, "loop": True, "tracks": []}}
    if WITH_ANIMS: import malvok_enter; rig["enter"] = malvok_enter.META
    rig["eyes"] = find_eyes(parts)
    # effect anchors measured on the part textures (joint-space px): the free claw's fingertips and a point up its fingers, the tail's
    # last curl and a point along the straight length before it, the front horn's tip, the mouth, the sole of the front foot
    rig["fx_points"] = {"claw": ["claw_back", [-41, 59]], "claw_mid": ["claw_back", [-22, 36]], "tail": ["tail_tip", [-8, 18]],
                        "tail_mid": ["tail_mid", [40, 18]], "horn": ["head", [-74, -120]], "mouth": ["jaw", [-50, 12]], "sole": ["foot_front", [-36, 24]],
                        "spine0": ["spine_0", [57, -76]], "spine1": ["spine_1", [68, -39]], "spine2": ["spine_2", [40, -61]], "chest": ["torso", [-30, -60]], "crown": ["head", [-20, -118]], "knee": ["ground", [10, 2]], "sole_back": ["foot_back", [-30, 24]], "tip": ["cleaver", [-144.64, 75.56]]}
    V = "res://assets/sprites/vfx/enemy_malvok/"   # effect sheets the clips' fx params start (EnemyRigLoops; art_src/enemy_malvok/fx/)
    rig["loops"] = [{"param": "drag", "sheet": V + "drag_sparks", "at": "tip", "loop": True, "level": True}, {"param": "spark", "sheet": V + "blood_chips", "at": "chest", "loop": False}, {"param": "stars", "sheet": V + "stun_star", "at": "crown", "loop": True, "level": True},
                    {"param": "dust", "sheet": V + "knee_dust", "at": "knee", "loop": False}]
    # Spined Carapace (EnemyPassives): while he is braced these parts glow and embers rise off their tips (PassiveHud)
    rig["glow"] = {"parts": ["spine_0", "spine_1", "spine_2"], "tips": ["spine0", "spine1", "spine2"]}
    # smears besides the cleaver's (EnemyRigFx): three rake streaks off the claw's fingertips (gap: across the fingers), the tail's lash
    rig["smears"] = [{"param": "claw", "tip": "claw", "mid": "claw_mid", "copies": 3, "gap": [6, 5], "len": 4, "outer": "f6e7cf", "inner": "6b1d26"},
                     {"param": "tailtrail", "tip": "tail", "mid": "tail_mid", "len": 6, "outer": "cdb58f", "inner": "3a2c27"}]
    # which fx param fires which ground / contact effect, and where (EnemyRigBursts)
    rig["bursts"] = {"impact": {"kind": "cleave", "at": "tip"}, "stomp": {"kind": "slam", "at": "sole"}, "gore": {"kind": "gore", "at": "horn"},
                     "scrape": {"kind": "scrape", "at": "tip"}, "dash": {"kind": "run", "at": "sole"}, "sweep": {"kind": "sweep", "at": "tail"},
                     "roar": {"kind": "roar", "at": "mouth"}}
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1))
    sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools/rig"))
    import slim_rig
    slim_rig.slim_file(OUT / "rig.json")
    rest.save(OUT / "_rest.png")
    hp = next(p for p in parts if p["name"] == "head")
    hw, hh = Image.open(OUT / "head.png").size
    side = int(max(hw, hh) * 1.25) // G * G
    cx, cy = hp["origin"][0] + hw // 2 + 6 * G, hp["origin"][1] + hh // 2 + 4 * G
    rest.crop((cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2)).save(OUT / "portrait.png")


def find_eyes(parts):
    """Red glints of the head texture, as points in head-joint space (EnemyRigFx flares them)."""
    from scipy import ndimage
    hp = next(p for p in parts if p["name"] == "head")
    if FAITHFUL:   # the eyes of the reference, in head-joint space
        f = np.asarray(Image.open(FULL_PNG).convert("RGBA")).astype(int)
        lab, n = ndimage.label(_red(f[:, :, :3]) & (f[:, :, 3] > 200))
        sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
        pts = []
        for i in range(1, n + 1):
            if sizes[i - 1] >= 0.4 * sizes.max():
                yy, xx = np.where(lab == i)
                wx, wy = to_rig((xx.mean(), yy.mean()))
                pts.append([round(wx - hp["pivot"][0], 1), round(wy - hp["pivot"][1], 1)])
        print("eyes", pts)
        return pts
    a = np.asarray(Image.open(OUT / "head.png").convert("RGBA")).astype(int)
    red = (a[:, :, 0] > 110) & (a[:, :, 0] - a[:, :, 1] > 60) & (a[:, :, 0] - a[:, :, 2] > 55) & (a[:, :, 3] > 0)
    lab, n = ndimage.label(red)
    pts = []
    sizes = [int((lab == i).sum()) for i in range(1, n + 1)]
    for i in range(1, n + 1):
        yy, xx = np.where(lab == i)
        if len(yy) < 0.6 * max(sizes):
            continue
        pts.append([round(float(xx.mean()) + hp["origin"][0] - hp["pivot"][0], 1), round(float(yy.mean()) + hp["origin"][1] - hp["pivot"][1], 1)])
    print("eyes", pts)
    return pts
    print("parts", len(parts), "S_RIG", round(S_RIG, 4), "grid", G)


if __name__ == "__main__":
    main()
