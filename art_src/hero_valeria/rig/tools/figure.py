"""Valeria cell by cell from the owner's two combat pictures (source/mortal.png, corrupted.png: 64 x 64, the same layout in both).
Every cell is kept; this file reads them, cuts them into parts (cut_plan.py), goes on under the neighbours (under.py) and holds the hand edits (edits.py).
cells64.py: how picture cells lie in the working canvas and in the clips' units."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import edits  # noqa: E402
import small_head  # noqa: E402
import sword  # noqa: E402
from cells64 import OX, OY  # noqa: E402
from cut_plan import CUT, DROP  # noqa: E402
from under import UNDER  # noqa: E402

W = H = 80
LOOSE = ("hair_tips", "hair_a", "hair_b", "hair_c", "hair_d", "skirt_tip", "skirt_up", "skirt_end", "skirt_fend", "tabard_end")   # soft ends: no line where they go under
Z = ["hair_a", "hair_b", "hair_c", "hair_tips", "hair_d", "hair_back", "skirt_up", "skirt_end", "skirt_tip", "skirt_n", "skirt_fend", "skirt_f", "skirt_c", "foot_f", "shin_f", "thigh_f", "foot_n", "shin_n", "thigh_n",
     "upper_f", "raise_f", "fore_f", "hips", "torso", "tabard_end", "tabard", "tasset_f", "tasset_n", "pauldron_f", "head", "blade", "hand_f", "hand_n", "fore_n", "upper_n", "pauldron_n", "raise_n"]
GLINTS = 9
LINE = {False: (26, 18, 27), True: (21, 11, 17)}


def mask(poly, s=8):
    im = Image.new("1", (W * s, H * s)); ImageDraw.Draw(im).polygon([((x + OX) * s, (y + OY) * s) for x, y in poly], fill=1)
    return np.asarray(im)[s // 2::s, s // 2::s]


def cells(src):
    a = np.asarray(Image.open(src).convert("RGBA")); o = np.zeros((H, W, 4), np.uint8); o[OY:OY + 64, OX:OX + 64] = a[:H - OY, :W - OX]
    o[..., 3] = np.where(o[..., 3] > 127, 255, 0); o[o[..., 3] == 0] = 0
    return o


def fewer(o, k=64):
    """Near equal shades become one, so that the figure is clean pixel art and not a photo of it."""
    im = Image.fromarray(o[..., :3]).quantize(k, method=Image.Quantize.MEDIANCUT, dither=0, kmeans=4); p = np.asarray(im.convert("RGB")).copy()
    o = o.copy(); o[..., :3] = p; o[o[..., 3] == 0] = 0
    return o


def kind(c):
    r, g, b = (int(v) for v in c[:3])
    if max(r, g, b) < 62: return "dark"
    if r > 175 and g > 110 and b > 85 and r > b + 25 and g < r - 20 and b > g - 45: return "skin"
    if r > 70 and g < r * 0.45: return "red"
    return "other"


def cut(o):
    solid = o[..., 3] > 0; lab = np.full((H, W), -1)
    for i, (_, p) in enumerate(CUT): lab[mask(p) & solid & (lab < 0)] = i
    own = np.argwhere(lab >= 0)
    for y, x in np.argwhere(solid & (lab < 0)):
        q = own[((own - (y, x)) ** 2).sum(1).argmin()]; lab[y, x] = lab[q[0], q[1]]
    parts = {}
    for i, (n, _) in enumerate(CUT): g = o.copy(); g[lab != i] = 0; parts[n] = g
    return parts


def stack(parts):
    s = np.zeros((H, W, 4), np.uint8); top = np.full((H, W), -1)
    for i, k in enumerate(Z): m = parts[k][..., 3] > 0; s[m] = parts[k][m]; top[m] = i
    return s, top


def under(parts, dark):
    _, top = stack(parts); out = {}; line = LINE[dark]
    want = {"skin": ("skin",), "dark": ("dark",), "lining": ("dark",)}
    for i, k in enumerate(Z):
        if not parts[k][..., 3].any(): out[k] = parts[k]; continue
        g = parts[k].copy(); L = parts[k]; own = np.argwhere(L[..., 3] > 0); lit = np.array([q for q in own if L[q[0], q[1], :3].max() > 40] or own)
        if k in edits.HIDDEN:
            t = paint(np.zeros((H, W, 4), np.uint8), edits.HIDDEN[k], edits.PAL["corrupted" if dark else "mortal"]); m = (t[..., 3] > 0) & (g[..., 3] == 0) & (top > i); g[m] = t[m]
        for how, poly in UNDER.get(k, []):
            if k.startswith("hair"): how = "dark"
            src = np.array([q for q in own if kind(L[q[0], q[1]]) in want[how]] or own) if how in want else lit
            for y, x in np.argwhere(mask(poly) & (g[..., 3] == 0) & (top > i)):
                q = src[(((src - (y, x)) * 1.0) ** 2).sum(1).argmin()]
                if how == "mirror":
                    m = 2 * own[((own - (y, x)) ** 2).sum(1).argmin()] - (y, x)
                    if 0 <= m[0] < H and 0 <= m[1] < W and L[m[0], m[1], 3]: q = m
                g[y, x] = L[q[0], q[1]]
        drawn = np.zeros((H, W), bool)
        if k in edits.BODY:
            t = paint(np.zeros((H, W, 4), np.uint8), edits.BODY[k], edits.PAL["corrupted" if dark else "mortal"]); m = (t[..., 3] > 0) & (L[..., 3] == 0) & ((top > i) | (top < 0) | np.isin(top, [Z.index("upper_f"), Z.index("fore_f")]))   # her right side lies over the far arm;
            g[(g[..., 3] > 0) & (L[..., 3] == 0) & ((np.arange(H) - OY < 33)[:, None])] = 0; g[m] = t[m]; drawn = m
        seen = np.zeros((H, W), bool); todo = [tuple(q) for q in own]   # fill cut off from the part's own art is dropped
        while todo:
            y, x = todo.pop()
            if seen[y, x]: continue
            seen[y, x] = True
            todo += [(y + j, x + e) for j, e in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + j < H and 0 <= x + e < W and g[y + j, x + e, 3] and not seen[y + j, x + e]]
        g[~seen] = 0
        if k not in LOOSE and k not in edits.HIDDEN:
            on = np.pad(g[..., 3] > 0, 1); e = (g[..., 3] > 0) & (L[..., 3] == 0) & ~(on[:-2, 1:-1] & on[2:, 1:-1] & on[1:-1, :-2] & on[1:-1, 2:]); e &= ~drawn; g[e] = (*line, 255)
        out[k] = g
    return out


def paint(g, runs, pal):
    """runs: "y x letters|...", '.' leaves a cell, '_' clears it."""
    for r in filter(None, runs.replace("\n", "").split("|")):
        y, x, s = r.split(" ")
        for i, c in enumerate(s):
            if c == "_": g[int(y) + OY, int(x) + i + OX] = 0
            elif c != ".": g[int(y) + OY, int(x) + i + OX] = (*[int(pal[c][j:j + 2], 16) for j in (0, 2, 4)], 255)
    return g


def build(folder, dark):
    form = "corrupted" if dark else "mortal"; o = fewer(cells(Path(folder) / (form + ".png"))); parts = cut(o)
    for n in DROP: o[parts.pop(n)[..., 3] > 0] = 0
    for n, runs in edits.EDITS[form].items(): paint(parts[n], runs, edits.PAL[form])
    for n in ("raise_n", "raise_f"): parts[n] = np.zeros_like(o)   # empty slots: edits.py puts the raised arms there
    parts["blade"] = sword.draw(dark)
    full = under(parts, dark); a, b = stack(parts)[0], stack(full)[0]
    heads = {f: paint(full["head"].copy(), runs, edits.PAL[form]) for f, runs in edits.FACES[form].items()}
    for f, (slot, base, runs) in edits.KNEEL.items():
        heads[f] = paint({"cut": parts, "full": full}[base][slot].copy() if base else np.zeros_like(full[slot]), runs, edits.PAL[form])
    for d in (parts, full, heads):   # the head, once everything under and over it is drawn
        for n in d:
            if small_head.member(n): d[n] = small_head.shrink(d[n], n.startswith("head"), LINE[dark])
    # the light that runs up the blade: her steel flashes, the corrupted cracks burn
    steel = full["blade"]; on = steel[..., 3] > 0; yy, xx = np.mgrid[:H, :W]; along = ((xx - OX) - (yy - OY)) - 12; c = steel[..., :3].astype(int)
    lit = on & (along > 3) & ((c[..., 0] > c[..., 1] + 80) if dark else (c.min(2) > 75))
    for i in range(GLINTS):
        g = steel.copy(); at = 4 + i * 56 / (GLINTS - 1); near = lit & (abs(along - at) <= 2.5); core = lit & (abs(along - at) <= 1.2)
        g[near, :3] = (255, 92, 84) if dark else (255, 244, 214); g[core, :3] = (255, 208, 180) if dark else (255, 255, 255); heads["blade_%d" % i] = g
    gold = steel.copy(); up = on & (along > 3); light = c.max(2)   # the blade full of light, for the heavy blows
    for lit_all, lit_step, tints, rim_c in (("blade_gold", "blade_heat%d", ((132, 62, 24), (214, 136, 48), (250, 196, 96), (255, 240, 190)), (255, 250, 226)),
                                    ("blade_red", "blade_lit%d", ((96, 10, 30), (176, 20, 44), (236, 66, 80), (255, 214, 214)), (255, 246, 250))):
        gold = steel.copy()
        for lo, col in zip((0, 46, 96, 150) if dark else (0, 120, 205, 226), tints): gold[up & (light >= lo), :3] = col
        heads[lit_all] = gold
        for k in range(1, 7):   # the light on its way up from the hilt: a white front, the colour behind it, bare steel ahead; the last two are the full blade shimmering
            g = steel.copy(); top = 4 + 13 * k if k < 5 else 99; m = up & (along <= top); g[m] = gold[m]; front = lit & (abs(along - (top if k < 5 else (16, 42)[k - 5])) <= (3 if k < 5 else 5)); g[front, :3] = rim_c; heads[lit_step % k] = g
    heads["blade_away"] = np.zeros_like(steel)   # out of her hands: the sword is drawn by the effects (brk_spear)
    for n, of in (("blade_sunk", "blade"), ("blade_sunk_gold", "blade_gold"), ("blade_deep", "blade"), ("blade_deep_red", "blade_red")):   # Iron Breaker: driven into him, the end of the blade is not to be seen
        g = (steel if of == "blade" else heads[of]).copy(); g[on & (along > (12 if "deep" in n else 28))] = 0; heads[n] = g
    return a, full, heads, int((a != b).any(2).sum())


if __name__ == "__main__":
    S = 6; sh = Image.new("RGBA", (1500, 2200), (95, 125, 150, 255)); d = ImageDraw.Draw(sh); y0 = 8
    for dark in (False, True):
        _, parts, _, off = build(sys.argv[1], dark); print("form", "corrupted" if dark else "mortal", "parts", len(parts), "stack %d cells off" % off); x = 8; hh = 0
        for n in Z:
            im = Image.fromarray(parts[n]); b = im.getbbox() or (0, 0, 1, 1); c = im.crop(b).resize(((b[2] - b[0]) * S, (b[3] - b[1]) * S), 0); w = max(c.width, 66)
            if x + w > 1490: x = 8; y0 += hh + 22; hh = 0
            d.text((x, y0), n, fill="white"); sh.alpha_composite(c, (x, y0 + 12)); x += w + 12; hh = max(hh, c.height)
        y0 += hh + 34
    sh.crop((0, 0, 1500, y0)).convert("RGB").save(sys.argv[2])
