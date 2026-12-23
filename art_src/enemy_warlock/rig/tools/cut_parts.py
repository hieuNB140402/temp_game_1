"""Cut the Lantern Warlock into rig parts. The owner's picture (source/full.png, 64 x 64, its own pixel grid) is one flat drawing, so the parts are cut here by
owner() pixel for pixel, then each is continued under its neighbours (UNDER) so that no hole opens when a joint turns.
Two things are changed: five light specks of the old background on the outline are dropped, and the see-through panes of the lantern get dark glass, because the
flame inside is a part of its own and moves.
Usage: python -I cut_parts.py <full.png> <out dir>   -> <part>.png on the 64 x 64 canvas, _labels.png (the cut in colours), _apart.png (the parts side by side)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

N = 64
SPECKS = [(27, 16), (27, 20), (27, 24), (27, 42), (50, 31)]
Z = ["leg_back", "leg_front", "skirt_mid", "skirt_back", "skirt_front", "arm_lamp_fore", "arm_lamp_upper", "glass", "flame", "lantern", "wisp_near", "wisp_far", "hand_lamp",
     "torso", "arm_free_upper", "arm_free_lower", "head"]   # back to front
GLASS = (9, 22, 44, 255)


def blue(p) -> bool: return int(p[2]) > int(p[0]) + 60 and int(p[2]) > 100


def owner(x: int, y: int, p) -> str:
    if x <= 22 and 33 <= y <= 46 and blue(p):
        return "wisp_near" if x <= 10 else "wisp_far" if x >= 21 else "flame"
    if 21 <= x <= 22 and 40 <= y <= 46: return "wisp_far" if blue(p) or int(p[2]) > int(p[0]) + 30 else "lantern"
    if y == 33 and 14 <= x <= 17: return "lantern"
    if y >= 34 and x <= 20: return "flame" if y in (44, 45) and x in (15, 16) and int(p[:3].astype(int).sum()) > 500 else "lantern"
    if 30 <= y <= 33 and x in (12, 13, 18, 19) and not (y == 33 and x > 19): return "lantern"
    if y <= 21: return "head"
    if (x <= 19 and y <= 33) or (x == 20 and y <= 27): return "hand_lamp"
    if x <= 29 and y >= 27 and (y <= 32 or x + y <= 61): return "arm_lamp_fore" if x <= 23 and y <= 31 else "arm_lamp_upper"   # the hanging sleeve is one piece
    if x <= 24 and y <= 38: return "arm_lamp_upper"
    if (24 <= y <= 26 and x >= 47) or (27 <= y <= 31 and x >= 43) or (32 <= y <= 37 and x >= 44): return "arm_free_upper"
    if (38 <= y <= 40 and x >= 47) or (41 <= y <= 47 and x >= 48) or (48 <= y <= 51 and x >= 52): return "arm_free_lower"
    if y <= 38: return "torso"
    if (y >= 53 and 29 <= x <= 33) or (y >= 56 and x <= 33): return "leg_front"
    if (y == 55 and 41 <= x <= 45) or (y >= 56 and 41 <= x <= 46): return "leg_back"
    if x < 34: return "skirt_front"
    return "skirt_back" if x >= 39 + (y > 46) else "skirt_mid"


# (part, polygon): continued there; it takes the cloth that is drawn there, else the nearest cloth of its own
UNDER = [("arm_lamp_upper", [(27, 25), (35, 25), (35, 33), (27, 33)]), ("arm_lamp_fore", [(21, 24), (27, 24), (30, 27), (30, 32), (27, 36), (22, 36), (20, 33), (20, 26)]),   # the elbow, inside the wide sleeve
         ("hand_lamp", [(17, 26), (23, 26), (23, 30), (17, 30)]), ("arm_lamp_fore", [(16, 26), (21, 26), (21, 30), (16, 30)]),
         ("torso", [(29, 20), (43, 20), (43, 23), (29, 23)]), ("torso", [(29, 38), (45, 38), (46, 42), (29, 42)]), ("torso", [(41, 23), (50, 24), (50, 38), (41, 38)]),
         ("arm_free_upper", [(42, 23), (49, 23), (49, 28), (42, 28)]), ("arm_free_upper", [(45, 37), (51, 37), (51, 41), (45, 41)]), ("arm_free_lower", [(45, 34), (52, 34), (52, 39), (45, 39)]),
         ("skirt_front", [(29, 35), (37, 35), (37, 53), (32, 53)]), ("skirt_back", [(36, 35), (45, 35), (45, 45), (37, 53)]), ("skirt_mid", [(30, 36), (44, 36), (44, 53), (31, 53)]),
         ("head", [(31, 21), (42, 21), (41, 24), (32, 24)]),
         ("leg_front", [(29, 43), (35, 43), (34, 54), (29, 54)]), ("leg_back", [(39, 43), (45, 43), (46, 56), (41, 56)])]
CLOTH = {"torso", "arm_free_upper", "arm_free_lower", "arm_lamp_upper", "arm_lamp_fore", "hand_lamp", "skirt_front", "skirt_mid", "skirt_back", "leg_front", "leg_back", "head"}


def mask(poly: list) -> np.ndarray:
    im = Image.new("1", (N * 10, N * 10)); ImageDraw.Draw(im).polygon([(x * 10, y * 10) for x, y in poly], fill=1)
    return np.asarray(im)[5::10, 5::10]


def cut(src: Path) -> tuple:
    a = np.asarray(Image.open(src).convert("RGBA")).copy()
    for x, y in SPECKS: a[y, x] = 0
    lab = np.full((N, N), "", object)
    for y, x in np.argwhere(a[..., 3] > 0): lab[y, x] = owner(x, y, a[y, x])
    lum = a[..., :3].astype(int).sum(2); parts = {}
    for n in Z:
        p = np.zeros_like(a); m = lab == n; p[m] = a[m]
        for part, poly in UNDER:
            if part != n: continue
            own = np.argwhere(m & (lum < 260) & (lum > 60))
            for y, x in np.argwhere(mask(poly) & (p[..., 3] == 0)):
                o = lab[y, x]
                if o == "" or Z.index(o) < Z.index(n): continue            # it would show
                if o in CLOTH and lum[y, x] < 260 and not n.startswith("leg"): p[y, x] = a[y, x]; continue
                same = own[own[:, 1] == x] if n.startswith("leg") and (own[:, 1] == x).any() else own
                q = same[np.abs(same - (y, x)).sum(1).argmin()]; p[y, x] = a[q[0], q[1]]
        parts[n] = p
    g = parts["glass"]                                                      # the panes: what is open or lit between the lantern's bars
    for y in range(39, 46):
        xs = np.nonzero(lab[y] == "lantern")[0]
        for x in range(xs.min() + 1, xs.max()):
            if lab[y, x] != "lantern": g[y, x] = GLASS
    return a, lab, parts


def stack(parts: dict) -> np.ndarray:
    o = np.zeros((N, N, 4), np.uint8)
    for n in Z: m = parts[n][..., 3] > 0; o[m] = parts[n][m]
    return o


if __name__ == "__main__":
    a, lab, parts = cut(Path(sys.argv[1])); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    for n, p in parts.items(): Image.fromarray(p).save(out / f"{n}.png")
    s = stack(parts); d = (s != a).any(2); pane = parts["glass"][..., 3] > 0
    print(len(Z), "parts;", int((d & ~pane).sum()), "px off when stacked,", int((d & pane).sum()), "px of glass added;", {n: int((lab == n).sum()) for n in Z})
    pal = [(60, 230, 120), (140, 240, 170), (170, 90, 230), (220, 60, 160), (250, 150, 210), (60, 120, 230), (90, 190, 240), (30, 60, 90), (255, 255, 255), (240, 160, 60), (0, 220, 255), (0, 160, 255),
           (250, 230, 60), (230, 60, 60), (30, 160, 70), (120, 255, 60), (230, 220, 170)]
    k = 14; v = np.zeros((N, N, 3), np.uint8) + 40
    for n, c in zip(Z, pal): v[lab == n] = (np.array(c) * 0.62 + a[lab == n][:, :3] * 0.6).clip(0, 255)
    Image.fromarray(v).resize((N * k, N * k), 0).save(out / "_labels.png")
    k = 7; cols = 6; sh = Image.new("RGB", (cols * 210, 3 * 250), (125, 128, 138)); dr = ImageDraw.Draw(sh)
    for i, n in enumerate(Z):
        im = Image.fromarray(parts[n]); b = im.getbbox(); im = im.crop(b); im = im.resize((im.width * k, im.height * k), 0); x, y = i % cols * 210 + 10, i // cols * 250
        sh.paste(im, (x, y + 26), im); dr.text((x, y + 8), "%d. %s" % (i + 1, n), fill="white")
    sh.save(out / "_apart.png")
