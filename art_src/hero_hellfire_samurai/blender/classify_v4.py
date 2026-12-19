"""v4: the sheet-textured v3 mesh turned into pixel-art regions, one class per face (no photo texture in the game).

    blender -b <v4 base .blend from build_v3.py> -P classify_v4.py -- <out .blend>

Classes (the face attribute "cls"): 1 iron, 3 lava, 4 lava hot, 5 core (eyes), 6 blade, 7 hilt and guard.
Lava comes from where the drawing glows: a per-vertex glow score read from the projected texture, smoothed over the
mesh, kept only in patches (a lone glowing face is dropped), so the cracks read as clean clusters at 85 px.
"""
import os
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
THR = float(os.environ.get("V4_LAVA", "0.5"))
ob = bpy.data.objects["samurai_v3"]
me = ob.data
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE')
W, H = img.size
tex = np.empty(W * H * 4, np.float32)
img.pixels.foreach_get(tex)
tex = tex.reshape(H, W, 4)[..., :3]   # bottom-up, like UVs; sRGB values

nv, nf = len(me.vertices), len(me.polygons)
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers["uv"].data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
lv = np.empty(len(me.loops), np.int32)
me.loops.foreach_get("vertex_index", lv)
ls = np.empty(nf, np.int32)
me.polygons.foreach_get("loop_start", ls)
lt = np.empty(nf, np.int32)
me.polygons.foreach_get("loop_total", lt)
part = np.empty(nf, np.int32)
me.attributes["part"].data.foreach_get("value", part)
names = ob["parts"].split(",")
PID = {n: i for i, n in enumerate(names)}
fidx = np.repeat(np.arange(nf), lt)   # the face of every loop


def sample(u):
    x = np.clip((u[:, 0] * W).astype(int), 0, W - 1)
    y = np.clip((u[:, 1] * H).astype(int), 0, H - 1)
    return tex[y, x]


def glow_of(c):
    r, g, b = c[:, 0], c[:, 1], c[:, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    orange = (r > 0.45) & (r >= g) & (g >= b * 0.9) & (r - b > 0.32)
    return orange.astype(np.float32), (orange & (lum > 0.62)).astype(np.float32)


# per face: the corners, the centre and the points half way to each corner, read from the texture
cen = np.zeros((nf, 2), np.float32)
np.add.at(cen, fidx, uv)
cen /= lt[:, None]
samples = [cen, uv]
g_face = np.zeros(nf, np.float32)
h_face = np.zeros(nf, np.float32)
cnt = np.zeros(nf, np.float32)
for pts, owner in ((cen, np.arange(nf)), (uv, fidx), ((uv + cen[fidx]) / 2, fidx)):
    g, h = glow_of(sample(pts))
    np.add.at(g_face, owner, g)
    np.add.at(h_face, owner, h)
    np.add.at(cnt, owner, 1)
g_face /= cnt
h_face /= cnt
# per vertex (the mean of its faces), smoothed along the edges
gv = np.zeros(nv, np.float32)
hv = np.zeros(nv, np.float32)
cv = np.zeros(nv, np.float32)
np.add.at(gv, lv, g_face[fidx])
np.add.at(hv, lv, h_face[fidx])
np.add.at(cv, lv, 1)
gv /= np.maximum(cv, 1)
hv /= np.maximum(cv, 1)
ed = np.empty(len(me.edges) * 2, np.int32)
me.edges.foreach_get("vertices", ed)
ed = ed.reshape(-1, 2)
for _ in range(int(os.environ.get("V4_SMOOTH", "1"))):
    for arr in (gv, hv):
        acc = arr.copy()
        n = np.ones(nv, np.float32)
        np.add.at(acc, ed[:, 0], arr[ed[:, 1]])
        np.add.at(acc, ed[:, 1], arr[ed[:, 0]])
        np.add.at(n, ed[:, 0], 1)
        np.add.at(n, ed[:, 1], 1)
        arr[:] = acc / n
# faces: lava where most corners glow
vg = np.zeros(nf, np.float32)
vh = np.zeros(nf, np.float32)
np.add.at(vg, fidx, gv[lv])
np.add.at(vh, fidx, hv[lv])
vg /= lt
vh /= lt
cls = np.ones(nf, np.int32)
skin = np.isin(part, [PID[n] for n in ("body", "arm_l", "arm_r", "horn_l", "horn_r") if n in PID])
cls[skin & (vg > THR)] = 3
cls[skin & (vg > THR) & (vh > 0.45)] = 4
# drop lone lava faces (no lava face shares an edge with them)
ek = {}
for f in range(nf):
    vs = lv[ls[f]:ls[f] + lt[f]]
    for a, b in zip(vs, np.roll(vs, -1)):
        ek.setdefault((min(a, b), max(a, b)), []).append(f)
nb = [[] for _ in range(nf)]
for fs in ek.values():
    if len(fs) == 2:
        nb[fs[0]].append(fs[1])
        nb[fs[1]].append(fs[0])
lava = cls >= 3
lone = np.array([lava[f] and not any(lava[g] for g in nb[f]) for f in range(nf)])
cls[lone] = 1
# the eyes: the hottest glow on the front of the helmet (the sheet's eye slits), at least a few faces each
co = np.empty(nv * 3, np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
fc = np.zeros((nf, 3), np.float32)
np.add.at(fc, fidx, co[lv])
fc /= lt[:, None]
for sx in (1, -1):
    eye = np.array([sx * 0.035, -0.115, 1.655])
    near = np.nonzero(skin & (np.linalg.norm(fc - eye, axis=1) < 0.03))[0]
    cls[near] = 5
cls[part == PID["blade"]] = 6
cls[np.isin(part, [PID["hilt"], PID["guard"]])] = 7
# the detail map the game samples instead of the photo texture: R = the drawing's tone (blurred so it does not
# alias at 85 px), G = glow (thickened so thin cracks survive the art grid), B = hot glow
def box2(a_, r):
    for ax in (0, 1):
        c = np.cumsum(np.pad(a_, [(r + 1, r) if i == ax else (0, 0) for i in range(a_.ndim)]), axis=ax)
        n = a_.shape[ax]
        a_ = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis=ax) - np.take(c, range(0, n), axis=ax)) / (2 * r + 1)
    return a_


lum = tex @ np.array([0.299, 0.587, 0.114], np.float32)
gt, ht = glow_of(tex.reshape(-1, 3))
gt, ht = gt.reshape(H, W), ht.reshape(H, W)
DR = int(os.environ.get("V4_GLOW_GROW", "5"))
detail = np.stack([np.clip(box2(lum, 4) * 2.5, 0, 1), np.clip(box2(gt, DR) * 3, 0, 1), np.clip(box2(ht, DR) * 3, 0, 1)], -1)
dimg = bpy.data.images.new("samurai_v4_detail", W, H, alpha=False)
dimg.pixels.foreach_set(np.concatenate([detail, np.ones((H, W, 1), np.float32)], -1).ravel())
dimg.filepath_raw = os.path.splitext(OUT)[0] + "_detail.png"
dimg.file_format = 'PNG'
dimg.save()
dimg.colorspace_settings.name = 'Non-Color'
ob["detail"] = dimg.filepath_raw
a = me.attributes.get("cls") or me.attributes.new("cls", 'INT', 'FACE')
a.data.foreach_set("value", cls)
print("CLASSES", {int(k): int(v) for k, v in zip(*np.unique(cls, return_counts=True))}, "lone lava dropped", int(lone.sum()))
for p in me.polygons:
    p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
