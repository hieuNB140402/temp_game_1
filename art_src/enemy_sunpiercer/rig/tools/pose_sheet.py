"""Quick look at a clip without the game: python -I pose_sheet.py <rig dir> <vfx dir> <clip> <out.png|out.gif> <t0,t1,...|fps:N> [scale 0.5]. It draws the two standing fires too."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

D, V, clip, out, sel = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]; S = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5
rig = json.loads((D / "rig.json").read_text()); parts = {p["name"]: p for p in rig["parts"]}; tex = {n: Image.open(D / p["texture"]).convert("RGBA") for n, p in parts.items()}; anim = rig["anims"][clip]
N, gy = rig["size"], rig["ground"][1]; ts = [i / float(sel[4:]) for i in range(int(anim["duration"] * float(sel[4:])) + (0 if anim.get("loop") else 1))] if sel.startswith("fps:") else [float(v) for v in sel.split(",")]
EASE = {"l": lambda u: u, "i": lambda u: u ** 3, "o": lambda u: 1 - (1 - u) ** 3}
sheets = {}
for l in rig["loops"]:
    d = V / l["sheet"].split("/")[-1]
    if (d / "sheet.json").exists(): sheets[l["param"]] = (json.loads((d / "sheet.json").read_text()), Image.open(d / "sheet.png").convert("RGBA"), l)


def sample(t: float) -> dict:
    pose = {}
    for tr in anim["tracks"]:
        ks = [[*k[:1], *(list(k[1:-1]) + [0, 0, 0, 1, 1][len(k) - 2:]), k[-1]] if isinstance(k[-1], str) else [*k, *[0, 0, 0, 0, 1, 1][len(k):], "s"] for k in tr["keys"]]; v = ks[0][1:6] if t < ks[0][0] else ks[-1][1:6]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t < b[0]: u = EASE.get(b[6], lambda u: u * u * (3 - 2 * u))((t - a[0]) / (b[0] - a[0])); v = [a[i] + (b[i] - a[i]) * u for i in range(1, 6)]; break
        pose[tr["part"]] = v
    return pose


def off(t: float) -> set:
    out = set()
    for slot, parts_ in rig.get("swaps", {}).items():
        shown = slot
        for k in anim.get("swap", {}).get(slot, []):
            if k[0] <= t + 1e-4: shown = k[1]
        out |= {p for p in parts_ if p != shown}
    return out


def frame(t: float) -> Image.Image:
    pose, M, gone = sample(t), {}, off(t)
    def mat(n):
        if n in M: return M[n]
        p = parts[n]; par = p["parent"]; dx, dy, r, sx, sy = pose.get(n, [0, 0, 0, 1, 1]); q = parts[par]["pivot"] if par else (0, 0); c, s = np.cos(np.radians(r)), np.sin(np.radians(r))
        if n in rig.get("hidden", []) and n not in pose: sx = sy = 0
        m = np.array([[c * sx, -s * sy, p["pivot"][0] - q[0] + dx], [s * sx, c * sy, p["pivot"][1] - q[1] + dy], [0, 0, 1]]); M[n] = (mat(par) @ m) if par else m; return M[n]
    W = int(N * S); im = Image.new("RGBA", (W, W), (58, 56, 66, 255)); ImageDraw.Draw(im).rectangle([0, int(gy * S), W, W], fill=(36, 34, 42, 255))
    def draw(pic, m):
        m = np.diag([S, S, 1]) @ m
        if abs(np.linalg.det(m[:2, :2])) > 1e-6: im.alpha_composite(pic.transform((W, W), Image.AFFINE, tuple(np.linalg.inv(m)[:2].flatten()), Image.NEAREST))
    items = [(parts[n]["z"], n, None) for n in parts] + [(l.get("z", 40), k, (j, pic, l)) for k, (j, pic, l) in sheets.items()]
    for z, n, sh in sorted(items, key=lambda q: q[0]):
        if n in gone: continue
        if sh is None: o = np.eye(3); o[0, 2], o[1, 2] = parts[n]["origin"][0] - parts[n]["pivot"][0], parts[n]["origin"][1] - parts[n]["pivot"][1]; draw(tex[n], mat(n) @ o); continue
        j, pic, l = sh; ks = anim.get("fx", {}).get(l["param"], [[0, 0]]); on = [k for k in ks if k[0] <= t + 1e-6]
        if l.get("loop"):
            if not on or on[-1][1] < 0.5: continue
            i = int(t * 1000 / j["frames"][0]["duration"]) % len(j["frames"])
        else:
            st = [b[0] for a, b in zip(ks, ks[1:]) if a[1] < 0.5 <= b[1] and b[0] <= t]
            if not st: continue
            i = int((t - st[-1]) * 1000 / j["frames"][0]["duration"])
            if i >= len(j["frames"]): continue
        f = j["frames"][i]["frame"]; part, (x, y) = rig["fx_points"][l["at"]]; m = mat(part) @ np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)
        if l.get("level"): m[:2, :2] = np.eye(2)
        g = rig["grid"]; pv = j["meta"]["pivot"]; draw(pic.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])), m @ np.array([[g, 0, -pv[0] * g], [0, g, -pv[1] * g], [0, 0, 1]], float))
    im = im.crop((int(W * .1), int(W * .1), int(W * .9), int(W * .86))); ImageDraw.Draw(im).text((6, 4), "%s %.2f" % (clip, t), fill="white"); return im


fr = [frame(t) for t in ts]
if out.endswith(".gif"):
    q = [f.convert("RGB").quantize(128, dither=0) for f in fr]; q[0].save(out, save_all=True, append_images=q[1:], duration=int(1000 / float(sel[4:])), loop=0)
else:
    cols = min(4, len(fr)); sh = Image.new("RGB", (fr[0].width * cols, fr[0].height * -(-len(fr) // cols)))
    for i, f in enumerate(fr): sh.paste(f.convert("RGB"), ((i % cols) * f.width, (i // cols) * f.height))
    sh.save(out)
