"""Packs effect sheets for the game: python -I pack.py <vfx dir> [--rgba name,name]. Every frame loses its empty border (spriteSourceSize / sourceSize put it back: FxFlip), equal
frames are stored once, what is left is laid out tightly, and a pixel is one byte: the number of its colour in meta "palette" (FxFlip.ink). The pictures do not
change; the memory they take open does (Veyrath: 520 MB -> 39 MB). Run it after drawing; a packed sheet is left alone.
A sheet of more than 256 colours, or one named after --rgba (drawn additive: the palette's material would take that place), keeps its four bytes a pixel."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PAD = 1


def pack(d: Path, rgba: bool = False) -> tuple:
    j = json.loads((d / "sheet.json").read_text()); im = np.array(Image.open(d / "sheet.png").convert("RGBA"))
    if j["meta"].get("packed"): b = im.shape[0] * im.shape[1] / (4 if "palette" in j["meta"] else 1); return b, b
    cells, of = {}, []
    for f in j["frames"]:
        r = f["frame"]; a = im[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]]; ys, xs = np.nonzero(a[..., 3])
        x0, y0, x1, y1 = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(ys) else (0, 0, 1, 1)
        c = a[y0:y1, x0:x1]; key = (c.shape, c.tobytes()); cells.setdefault(key, c); t = f.get("spriteSourceSize", {"x": 0, "y": 0}); o = f.get("sourceSize", r)   # a sheet that came trimmed keeps its offset
        of.append((key, int(x0) + t["x"], int(y0) + t["y"], o["w"], o["h"]))
    order = sorted(cells, key=lambda k: (-k[0][0], -k[0][1])); best = None
    widest = max(k[0][1] for k in cells) + PAD
    for W in sorted({widest} | {w for w in range(128, 4097, 64) if w >= widest}):                                          # shelves, the tallest first; try every width
        x = y = h = 0; at = {}
        for k in order:
            ch, cw = k[0][0] + PAD, k[0][1] + PAD
            if x + cw > W: x, y, h = 0, y + h, 0
            at[k] = (x, y); x += cw; h = max(h, ch)
        H = y + h
        if H <= 4096 and (best is None or W * H < best[0]): best = (W * H, W, H, at)
    _, W, H, at = best; out = np.zeros((H, W, 4), np.uint8)
    for k, (x, y) in at.items(): out[y:y + k[0][0], x:x + k[0][1]] = cells[k]
    for f, (k, x0, y0, w, h) in zip(j["frames"], of):
        x, y = at[k]; f["frame"] = {"x": x, "y": y, "w": k[0][1], "h": k[0][0]}
        f["spriteSourceSize"] = {"x": x0, "y": y0, "w": k[0][1], "h": k[0][0]}; f["sourceSize"] = {"w": w, "h": h}
    j["meta"].update(size={"w": W, "h": H}, packed=True)
    out[out[..., 3] == 0] = 0; col, num = np.unique(out.reshape(-1, 4).copy().view(np.uint32), return_inverse=True)
    pal = col.view(np.uint8).reshape(-1, 4); rgba = rgba or len(pal) > 256
    if not rgba: j["meta"]["palette"] = ["%02x%02x%02x%02x" % tuple(c) for c in pal.tolist()]; out = num.reshape(H, W).astype(np.uint8)
    Image.fromarray(out).save(d / "sheet.png", optimize=True); (d / "sheet.json").write_text(json.dumps(j, separators=(",", ":")))
    return im.shape[0] * im.shape[1], W * H / (1 if rgba else 4)


if __name__ == "__main__":
    a = b = 0; keep = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[2] == "--rgba" else []
    for p in sorted(Path(sys.argv[1]).glob("*/sheet.json")): x, y = pack(p.parent, p.parent.name in keep); a += x; b += y
    print("open in memory: %.0f MB -> %.0f MB" % (a * 4e-6, b * 4e-6))
