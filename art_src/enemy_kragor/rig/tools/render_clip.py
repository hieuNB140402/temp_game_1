"""Quick preview of a rig.json clip without Godot (CutoutRig's sampling and FK in Python; parts turned with nearest sampling):
a contact sheet of the given times and a GIF. python -I render_clip.py <rig dir> <anim> <out prefix> <t0,t1,..|fps:N> [scale] [keyed|plain] [frames]"""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(sys.argv[1]); rig = json.loads((R / "rig.json").read_text()); A = rig["anims"][sys.argv[2]]; out = sys.argv[3]
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
keyed = len(sys.argv) > 6 and sys.argv[6] == "keyed"
parts = {p["name"]: p for p in rig["parts"]}
tex = {n: Image.open(R / p["texture"]).convert("RGBA") for n, p in parts.items()}
dur = A["duration"]; loop = A.get("loop", False)


def ease(u, k):
    if k == "l": return u
    if k == "i": return u ** 3
    if k == "o": return 1 - (1 - u) ** 3
    if k == "b":
        c1 = 1.70158; return 1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2
    return u * u * (3 - 2 * u)


def fill(k):
    o = [0.0, 0.0, 0.0, 0.0, 1.0, 1.0, "s"]; s = 0
    for v in k:
        if isinstance(v, str): o[6] = v
        elif s < 6: o[s] = float(v); s += 1
    return o


def sample(keys, t):
    n = len(keys); i = 0
    while i < n - 1 and t >= keys[i + 1][0]: i += 1
    k0 = fill(keys[i])
    if i >= n - 1:
        if not loop: return k0[1:6]
        k1 = fill(keys[0]); t1 = k1[0] + dur
    else:
        k1 = fill(keys[i + 1]); t1 = k1[0]
    u = max(0.0, min(1.0, (t - k0[0]) / max(1e-4, t1 - k0[0]))); u = ease(u, k1[6])
    return [k0[c] + (k1[c] - k0[c]) * u for c in range(1, 6)]


def xf(t):
    v = {}
    for tr in A["tracks"]:
        p = tr["part"]; cur = v.get(p, [0, 0, 0, 1, 1])
        if "keys" in tr: cur = sample(tr["keys"], t)
        if "wave" in tr:
            w = tr["wave"]; s = math.sin(2 * math.pi * (t / dur * w.get("harm", 1) + w.get("phase", 0)))
            cur = [cur[0] + w.get("dx", 0) * s, cur[1] + w.get("dy", 0) * s, cur[2] + w.get("rot", 0) * s, cur[3] + w.get("sx", 0) * s, cur[4] + w.get("sy", 0) * s]
        v[p] = cur
    return v


def frame(t):
    v = xf(t)
    world = {}
    def get(n):
        if n in world: return world[n]
        p = parts[n]; par = p["parent"]; d = v.get(n, [0, 0, 0, 1, 1])
        rest = (p["pivot"][0] - (parts[par]["pivot"][0] if par else 0), p["pivot"][1] - (parts[par]["pivot"][1] if par else 0))
        if par:
            pp, pa = get(par)
        else:
            r = v.get("", [0, 0, 0, 1, 1]); pp, pa = (r[0], r[1]), r[2]
        lx, ly = rest[0] + d[0], rest[1] + d[1]
        c, s = math.cos(math.radians(pa)), math.sin(math.radians(pa))
        world[n] = ((pp[0] + lx * c - ly * s, pp[1] + lx * s + ly * c), pa + d[2])
        return world[n]
    for n in parts: get(n)
    zo = A.get("z", {})
    W = rig["size"]
    bg = (255, 0, 255, 255) if keyed else (52, 50, 60, 255)
    img = Image.new("RGBA", (W, W), bg)
    if not keyed:
        ImageDraw.Draw(img).rectangle([0, rig["ground"][1], W, W], fill=(34, 31, 39, 255))
    for n in sorted(parts, key=lambda n: zo.get(n, parts[n]["z"])):
        (px, py), ang = world[n]
        p = parts[n]; t_ = tex[n]
        ox, oy = p["origin"][0] - p["pivot"][0], p["origin"][1] - p["pivot"][1]   # texture top-left from the pivot
        r = int(math.hypot(max(abs(ox), abs(ox + t_.width)), max(abs(oy), abs(oy + t_.height)))) + 2
        pad = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); pad.alpha_composite(t_, (int(r + ox), int(r + oy)))
        rot = pad.rotate(-ang, resample=Image.NEAREST)
        img.alpha_composite(rot, (int(round(px - r)), int(round(py - r))))
    return img


arg = sys.argv[4]
times = [i / float(arg[4:]) for i in range(int(math.ceil(dur * float(arg[4:]))) + 1)] if arg.startswith("fps:") else [float(x) for x in arg.split(",")]
times = [min(t, dur) for t in times]
frames = [frame(t) for t in times]
if sc != 1.0:
    frames = [f.resize((int(f.width * sc), int(f.height * sc)), Image.NEAREST) for f in frames]
frames[0].save(out + ".gif", save_all=True, append_images=frames[1:], duration=int(1000 * (times[1] - times[0])) if len(times) > 1 else 100, loop=0, disposal=2)
cols = min(6, len(frames)); rows = (len(frames) + cols - 1) // cols
fw, fh = frames[0].size
sheet = Image.new("RGB", (cols * fw, rows * fh), (20, 20, 24))
for i, f in enumerate(frames):
    sheet.paste(f.convert("RGB"), ((i % cols) * fw, (i // cols) * fh))
    ImageDraw.Draw(sheet).text(((i % cols) * fw + 6, (i // cols) * fh + 4), f"{times[i]:.2f}", fill=(255, 255, 0))
sheet.save(out + "_sheet.png")
if len(sys.argv) > 7 and sys.argv[7] == "frames":   # each frame on its own as well
    for i, f in enumerate(frames):
        f.save(f"{out}_{i:02d}.png")
print("frames", len(frames))
