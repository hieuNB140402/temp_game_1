"""Quick look at a clip without the game: python -I pose_sheet.py <rig dir> <clip> <out.png|out.gif> <t0,t1,...|fps:N> [scale 0.5]
Also reports the parts that go under the floor (the rest pose's lowest row)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import skullbeak_pose as vp  # noqa: E402

D, clip, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
S = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
rig = json.loads((D / "rig.json").read_text())
parts = {p["name"]: p for p in rig["parts"]}
R = vp.Rig(parts)
tex = {n: Image.open(D / p["texture"]).convert("RGBA") for n, p in parts.items()}
anim = rig["anims"][clip]
sel = sys.argv[4]
ts = [i / float(sel[4:]) for i in range(int(anim["duration"] * float(sel[4:])) + 1)] if sel.startswith("fps:") else [float(v) for v in sel.split(",")]
N, gy = rig["size"], rig["ground"][1]


def frame(t: float) -> Image.Image:
    pose = vp.sample(anim, t)
    W = int(N * S)
    im = Image.new("RGBA", (W, W), (58, 56, 66, 255))
    ImageDraw.Draw(im).rectangle([0, int(gy * S), W, W], fill=(36, 34, 42, 255))
    z = dict(anim.get("z", {}))
    for n in sorted(parts, key=lambda k: z.get(k, parts[k]["z"])):
        a, b, c, d, x, y = R.matrix(pose, n)
        if abs(a * d - b * c) < 1e-6: continue
        ox, oy = parts[n]["origin"][0] - parts[n]["pivot"][0], parts[n]["origin"][1] - parts[n]["pivot"][1]
        M = np.array([[a, b, a * ox + b * oy + x], [c, d, c * ox + d * oy + y], [0, 0, 1]]) * np.array([[S], [S], [1]])
        inv = np.linalg.inv(M)
        im.alpha_composite(tex[n].transform((W, W), Image.AFFINE, tuple(inv[:2].flatten()), Image.NEAREST))
    ImageDraw.Draw(im).text((6, 4), "%s %.2f" % (clip, t), fill="white")
    return im


fr = [frame(t) for t in ts]
if out.endswith(".gif"):
    pal = fr[0].convert("RGB").quantize(255)
    q = [f.convert("RGB").quantize(palette=pal, dither=0) for f in fr]
    q[0].save(out, save_all=True, append_images=q[1:], duration=int(1000 / float(sel[4:])), loop=0)
else:
    cols = min(4, len(fr))
    sh = Image.new("RGB", (fr[0].width * cols, fr[0].height * -(-len(fr) // cols)))
    for i, f in enumerate(fr): sh.paste(f.convert("RGB"), ((i % cols) * f.width, (i // cols) * f.height))
    sh.save(out)
