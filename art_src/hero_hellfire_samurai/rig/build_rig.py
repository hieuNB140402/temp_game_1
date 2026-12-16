#!/usr/bin/env python3
"""Cut-out rig for the Hellfire Samurai: splits the stance cell (atlas cell 0) into body parts and writes part PNGs (half resolution,
256-space) plus rig.json (parts, pivots, hierarchy, z-order) into assets/sprites/units/hero_hellfire_samurai/rig/.
Animations live in rig_anims.py and are merged into rig.json by `python3 build_rig.py build`.

  python3 build_rig.py overlay   # polygons drawn over the cell (check the cut)
  python3 build_rig.py build     # parts + rig.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "art_src/hero_hellfire_samurai/skill_brand_hybrid"))
import build_hybrid as bh  # noqa: E402

bf = bh.bf
OUT = ROOT / "assets/sprites/units/hero_hellfire_samurai/rig"
BASE_CELL = 0
FILTER = "linear"   # "nearest" keeps hard pixels but rotated parts show stair-step noise; "linear" rotates smoothly

# name: (z, parent, polygon in cell-0 canvas px, pivot in cell-0 canvas px). Parents form the transform hierarchy; z is the draw order.
# Limbs are split at the elbow / knee / ankle with a few px of overlap so a rotated joint never shows a gap.
PARTS = {
    "shin_back": (0, "leg_back", [(138, 458), (194, 458), (190, 488), (136, 488)], (176, 462)),
    "foot_back": (1, "shin_back", [(130, 478), (182, 478), (180, 499), (130, 499)], (164, 480)),
    "leg_back": (2, "", [(150, 424), (216, 420), (214, 452), (200, 466), (150, 466)], (186, 428)),
    "shin_front": (3, "leg_front", [(236, 454), (296, 454), (296, 488), (236, 488)], (264, 460)),
    "foot_front": (4, "shin_front", [(236, 476), (298, 476), (298, 499), (236, 499)], (262, 482)),
    "leg_front": (5, "", [(234, 418), (294, 422), (294, 462), (236, 462)], (262, 428)),
    "torso": (6, "", [(176, 276), (262, 276), (264, 298), (266, 362), (280, 366), (280, 432), (166, 432), (164, 366), (180, 366), (182, 300)], (224, 392)),
    "fore_back": (7, "arm_back", [(126, 340), (176, 340), (172, 358), (164, 392), (126, 392), (124, 356)], (152, 346)),
    "arm_back": (8, "torso", [(134, 304), (186, 304), (194, 314), (176, 326), (172, 352), (126, 352), (124, 330), (132, 316)], (166, 290)),
    "pauldron_back": (9, "torso", [(136, 266), (188, 262), (196, 296), (186, 312), (142, 312), (134, 296)], (166, 290)),   # shoulder armour stays on the shoulder
    "head": (10, "torso", [(184, 200), (258, 200), (260, 264), (242, 280), (200, 280), (184, 260)], (222, 274)),
    # The fist, the katana's hilt and the blade are ONE rigid body that turns about the wrist: the blade is a child of the hand, never of the forearm,
    # otherwise a katana swung far from its rest angle comes loose from the fist. The hand overlaps the forearm by ~14 px (the forearm copy stays
    # underneath) so a bent wrist shows no gap.
    "blade": (11, "hand_front", [], (308, 343)),
    "fore_front": (12, "arm_front", [(266, 326), (312, 326), (312, 372), (284, 378), (266, 374)], (272, 350)),
    "hand_front": (13, "fore_front", [(296, 324), (334, 324), (334, 374), (296, 378)], (308, 343)),
    "arm_front": (14, "torso", [(250, 306), (292, 306), (296, 326), (272, 330), (272, 376), (262, 372), (256, 346), (250, 324)], (268, 302)),
    "pauldron_front": (15, "torso", [(254, 282), (290, 288), (298, 312), (256, 312), (248, 298)], (268, 302)),
}
BLADE_NEAR_REGION = ((290, 100, 500, 350), (296, 342))


def dist_seg(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - (ax + t * dx), p[1] - (ay + t * dy))


def blade_axis(cell):
    near, tip = bh.find_blade(cell, *BLADE_NEAR_REGION)
    d = (tip[0] - near[0], tip[1] - near[1])
    n = math.hypot(*d)
    return (near[0] + d[0] / n * 4, near[1] + d[1] / n * 4), tip


def masks(cell):
    """Per part L mask (cell-sized). The blade is a capsule along the detected blade axis, minus the front arm polygon."""
    out = {}
    arm = Image.new("L", cell.size, 0)
    for nm in ("arm_front", "fore_front"):
        ImageDraw.Draw(arm).polygon(PARTS[nm][2], fill=255)
    # The blade reaches ~6 px into the hand (the fist is drawn over it) so the seam between the baked blade root in the hand and the blade
    # never shows a dark line when the two are resampled together.
    hand = Image.new("L", cell.size, 0)
    ImageDraw.Draw(hand).polygon(PARTS["hand_front"][2], fill=255)
    arm.paste(255, mask=hand.filter(ImageFilter.MinFilter(13)))
    for name, (z, parent, poly, pivot) in PARTS.items():
        m = Image.new("L", cell.size, 0)
        if poly:
            ImageDraw.Draw(m).polygon(poly, fill=255)
        else:
            a, b = blade_axis(cell)
            px = m.load()
            ap = arm.load()
            for y in range(cell.height):
                for x in range(cell.width):
                    if cell.getpixel((x, y))[3] > 0 and ap[x, y] == 0 and dist_seg((x, y), a, b) <= 13:
                        px[x, y] = 255
        out[name] = m
    return out


COLORS = {"leg_back": (80, 160, 255), "shin_back": (120, 200, 255), "foot_back": (60, 110, 255), "leg_front": (60, 220, 200), "shin_front": (120, 255, 230), "foot_front": (40, 170, 150),
          "torso": (255, 255, 255), "arm_back": (255, 200, 60), "fore_back": (255, 230, 130), "head": (255, 90, 200), "blade": (255, 120, 40), "arm_front": (120, 255, 90), "fore_front": (180, 255, 140), "hand_front": (255, 255, 120), "pauldron_back": (255, 160, 60), "pauldron_front": (90, 220, 60)}


def overlay():
    atlas = Image.open(bh.ATLAS).convert("RGBA")
    cell = bf.cell_of(atlas, BASE_CELL)
    box = (110, 190, 450, 505)
    sc = 3
    bg = Image.new("RGBA", cell.size, (60, 60, 74, 255))
    bg.alpha_composite(cell)
    big = bg.crop(box).resize(((box[2] - box[0]) * sc, (box[3] - box[1]) * sc), Image.NEAREST)
    d = ImageDraw.Draw(big)
    m = masks(cell)
    for name, (z, parent, poly, pivot) in PARTS.items():
        col = COLORS[name]
        if poly:
            pts = [((x - box[0]) * sc, (y - box[1]) * sc) for x, y in poly]
            d.line(pts + [pts[0]], fill=col + (255,), width=2)
        else:
            px = m[name].load()
            for y in range(box[1], box[3]):
                for x in range(box[0], box[2]):
                    if px[x, y]:
                        d.point(((x - box[0]) * sc + 1, (y - box[1]) * sc + 1), fill=col + (255,))
        cx, cy = ((pivot[0] - box[0]) * sc, (pivot[1] - box[1]) * sc)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=col + (255,), width=2)
        d.text((cx + 7, cy - 6), name, fill=col + (255,))
    big.convert("RGB").save(HERE / "overlay.png")
    print("overlay saved")


def shrink(img: Image.Image, k: int) -> Image.Image:
    """512-space RGBA -> 512/k space: area average on premultiplied colour, then a crisp alpha cut (the rig is drawn with nearest filtering)."""
    if k == 1:
        return img
    w, h = img.size
    w2, h2 = (w + k - 1) // k, (h + k - 1) // k
    src = img.load()
    out = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    dst = out.load()
    for y in range(h2):
        for x in range(w2):
            r = g = b = a = n = 0
            for dy in range(k):
                for dx in range(k):
                    xx, yy = x * k + dx, y * k + dy
                    if xx < w and yy < h:
                        pr, pg, pb, pa = src[xx, yy]
                        r += pr * pa
                        g += pg * pa
                        b += pb * pa
                        a += pa
                        n += 1
            if a * 2 >= 255 * k * k:   # at least half of the source pixels in the cell are opaque
                dst[x, y] = (round(r / a), round(g / a), round(b / a), 255)
    return out


def scale_anims(anims: dict, f: float) -> dict:
    """Multiply every translation (keys dx, dy and wave dx, dy) by f; rotations, scales, times and fx values are unit-free."""
    out = json.loads(json.dumps(anims))
    for a in out.values():
        for tr in a.get("tracks", []):
            for key in tr.get("keys", []):
                nums = [i for i, v in enumerate(key) if not isinstance(v, str)]
                for i in nums[1:3]:   # nums[0] is t; the next two are dx, dy
                    key[i] = key[i] * f
            if "wave" in tr:
                for c in ("dx", "dy"):
                    if c in tr["wave"]:
                        tr["wave"][c] *= f
    return out


def build(res: int = 256) -> None:
    k = 512 // res
    atlas = Image.open(bh.ATLAS).convert("RGBA")
    cell = bf.cell_of(atlas, BASE_CELL)
    m = masks(cell)
    OUT.mkdir(parents=True, exist_ok=True)
    parts = []
    for name, (z, parent, poly, pivot) in sorted(PARTS.items(), key=lambda kv: kv[1][0]):
        part = Image.new("RGBA", cell.size, (0, 0, 0, 0))
        part.paste(cell, mask=m[name])
        bbox = part.getbbox()
        l, t, r, b = bbox[0] - 2 - (bbox[0] % k), bbox[1] - 2 - (bbox[1] % k), bbox[2] + 2, bbox[3] + 2
        crop = shrink(part.crop((l, t, r, b)), k)
        crop.save(OUT / f"{name}.png")
        parts.append({"name": name, "texture": f"{name}.png", "z": z, "parent": parent, "pivot": [pivot[0] / k, pivot[1] / k], "origin": [l / k, t / k]})
    anims = {}
    sys.path.insert(0, str(HERE))
    import rig_anims
    import rig_skills
    anims.update(scale_anims(rig_anims.ANIMS, res / 256))     # base set is authored in 256-space px
    anims.update(scale_anims(rig_skills.ANIMS, res / 512))    # skill clips are authored in canvas px
    near, tip = blade_axis(cell)
    pv = PARTS["blade"][3]
    blade = {"tip": [(tip[0] - pv[0]) / k, (tip[1] - pv[1]) / k]}
    meta = {"size": res, "scale": k, "filter": FILTER, "offset": [-256, -488], "ground": [225, 488], "blade": blade, "parts": parts, "anims": anims}
    (OUT / "rig.json").write_text(json.dumps(meta, indent=1))
    import rig_pose
    for w in sorted(set(rig_pose.UNREACHABLE)):
        print("WARN leg:", w)
    print("rig.json:", len(parts), "parts,", len(anims), "animations, res", res)


if __name__ == "__main__":
    if sys.argv[1] == "overlay":
        overlay()
    else:
        build(int(sys.argv[2]) if len(sys.argv) > 2 else 256)
