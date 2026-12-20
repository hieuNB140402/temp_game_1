"""Parts under the floor in a clip of Aldric's rig: samples every clip at 30 fps, transforms each shown part's opaque pixels (a part at
scale 0, a hidden shield face, is skipped) and reports how far below the soles' last row (rig y 612) any of them goes, in rig px.
Usage: python -I floor_check.py <rig dir> [clip ...]"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import aldric_pose as vp

D = Path(sys.argv[1])
rig = json.loads((D / "rig.json").read_text())
parts = {p["name"]: p for p in rig["parts"]}
R = vp.Rig(parts)
FLOOR = rig["ground"][1] / rig["scale"]
pix = {}
for n, p in parts.items():
    a = np.asarray(Image.open(D / p["texture"]))[..., 3] > 128
    ys, xs = np.nonzero(a)
    pts = np.stack([xs + 0.5 + p["origin"][0] - p["pivot"][0], ys + 0.5 + p["origin"][1] - p["pivot"][1]], 1)
    pix[n] = pts[::7]


def ease(u, k):
    if k == "l": return u
    if k == "i": return u * u
    if k == "o": return 1 - (1 - u) ** 2
    return u * u * (3 - 2 * u)


def sample(anim, t):
    pose = {}
    for tr in anim["tracks"]:
        n = tr["part"]; v = list(pose.get(n, (0, 0, 0, 1)))
        if "keys" in tr:
            ks = tr["keys"]
            if t <= ks[0][0]: v = ks[0][1:5]
            elif t >= ks[-1][0]: v = ks[-1][1:5]
            else:
                for a, b in zip(ks, ks[1:]):
                    if a[0] <= t <= b[0]:
                        u = ease((t - a[0]) / max(1e-6, b[0] - a[0]), b[6] if len(b) > 6 else "s")
                        v = [a[i] + (b[i] - a[i]) * u for i in (1, 2, 3, 4)]
                        break
        if "wave" in tr:
            w = tr["wave"]; s = math.sin(2 * math.pi * (t / anim["duration"] * w.get("harm", 1) + w.get("phase", 0)))
            v = [v[0] + w.get("dx", 0) * s, v[1] + w.get("dy", 0) * s, v[2] + w.get("rot", 0) * s, v[3] if len(v) > 3 else 1]
        pose[n] = tuple(v)
    return pose


clips = sys.argv[2:] or list(rig["anims"])
for c in clips:
    a = rig["anims"][c]; worst = (0.0, "", 0.0)
    for i in range(int(a["duration"] * 30) + 1):
        t = min(a["duration"], i / 30)
        full = sample(a, t)
        tracked = {tr["part"] for tr in a["tracks"]}
        pose = {k: tuple(v[:3]) for k, v in full.items()}
        for n in parts:
            if len(pix[n]) == 0: continue   # the hips and the shield joints have no picture
            if n in rig.get("hidden", []) and n not in tracked: continue
            if n in full and len(full[n]) > 3 and full[n][3] < 0.5: continue
            x, y, ang = R.world(pose, n)
            cs, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            yy = y + pix[n][:, 0] * sn + pix[n][:, 1] * cs
            m = float(yy.max()) - FLOOR
            if m > worst[0]: worst = (m, n, t)
    print("%-13s %s" % (c, "OK" if worst[0] <= 0 else "%.1f px under the floor: %s at %.2f s" % worst))
