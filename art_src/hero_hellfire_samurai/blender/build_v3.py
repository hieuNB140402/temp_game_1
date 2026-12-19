"""Hellfire Samurai v3 model from the turnaround sheet: meshes, horns, sword and colours.

    blender -b -P build_v3.py -- <mask dir> <carve .npz> <out .blend> [points .npz for fit_check]

The carved parts (carve_v3.py) become meshes (voxel remesh, smoothing). Horns and the sword are built from centre
lines measured on the sheet. Every vertex takes its colour from the sheet's front, back and side views, weighted by
how squarely it faces each view and only where it is visible there (a z-buffer per view); the sword and the ruler
are never sampled; vertices no view sees take their neighbours' colour. Colours go in the "col" attribute (linear).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index("--") + 1:]
MD, CARVE, OUT = argv[0], argv[1], argv[2]
PTS = argv[3] if len(argv) > 3 else None

G, TOP = 684.5, 105.0
K = (G - TOP) / 1.80
KF = 2 * K
CXF, CXB, CYS = 219.5, 1125.5, 812.5
GF = 2 * G   # ground row, full-size px

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def srgb_to_lin(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# ------------------------------------------------------------------ carved parts -> meshes
def occ_mesh(name, occ, xs, ys, r0):
    """Boundary quads of an occupancy grid occ[z_row, x, y], outward facing."""
    vox = xs[1] - xs[0]
    P = np.pad(occ, 1)
    nz, nx, ny = P.shape
    quads = []
    for ax in range(3):
        a = np.take(P, range(0, P.shape[ax] - 1), axis=ax)
        b = np.take(P, range(1, P.shape[ax]), axis=ax)
        for sign, sel in ((1, a & ~b), (-1, b & ~a)):
            idx = np.argwhere(sel)
            if len(idx) == 0:
                continue
            idx[:, ax] += 1   # the boundary plane between padded cells p-1 and p sits at lattice index p
            o = [np.array(v) for v in ([0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0])]
            u, w = [(1, 2), (0, 2), (0, 1)][ax]
            c = []
            for du, dw in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = idx.copy()
                q[:, u] += du
                q[:, w] += dw
                c.append(q)
            if sign < 0:
                c = c[::-1]
            quads.append(np.stack(c, 1))
    Q = np.concatenate(quads)   # (n, 4, 3) lattice corners (z, x, y) in padded index space
    flat = (Q[..., 0] * (nx + 1) + Q[..., 1]) * (ny + 1) + Q[..., 2]
    uniq, inv = np.unique(flat.ravel(), return_inverse=True)
    lz = uniq // ((nx + 1) * (ny + 1))
    lx = (uniq // (ny + 1)) % (nx + 1)
    ly = uniq % (ny + 1)
    # padded lattice index p is the boundary before cell p-1: cell c spans [c-0.5, c+0.5] around its centre
    X = xs[0] + (lx - 1.5) * vox
    Y = ys[0] + (ly - 1.5) * vox
    Z = (G - (r0 + lz - 1.5)) / K
    verts = np.stack([X, Y, Z], 1)
    faces = inv.reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def apply_mods(ob, mods):
    bpy.context.view_layer.objects.active = ob
    for kind, kw in mods:
        m = ob.modifiers.new(kind, kind)
        for k_, v in kw.items():
            setattr(m, k_, v)
        bpy.ops.object.modifier_apply(modifier=m.name)


BLUR = tuple(int(v) for v in os.environ.get("V3_BLUR", "0,0,0").split(","))   # box radii in rows, x, y (voxels)


def box_blur(occ, radii):
    """Separable box blur of a 0/1 volume, thresholded back at one half: rounds off one-row steps."""
    f = occ.astype(np.float32)
    for ax, r in enumerate(radii):
        if r <= 0:
            continue
        pad = [(0, 0)] * 3
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(f, pad), axis=ax, dtype=np.float32)
        n = f.shape[ax]
        f = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis=ax) - np.take(c, range(0, n), axis=ax)) / (2 * r + 1)
    return f >= 0.5


d = np.load(CARVE)
parts = {}
for name in ("body", "arm_l", "arm_r"):
    occ = box_blur(d[name], BLUR) if any(BLUR) else d[name]
    ob = occ_mesh(name, occ, d["xs"], d["ys"], int(d["r0"]))
    apply_mods(ob, [("REMESH", dict(mode='VOXEL', voxel_size=0.006, adaptivity=0.0)),
                    ("SMOOTH", dict(factor=0.6, iterations=4))])
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.separate(type='LOOSE')
    bpy.ops.object.mode_set(mode='OBJECT')
    pieces = sorted(bpy.context.selected_objects, key=lambda o: -len(o.data.vertices))
    big = len(pieces[0].data.vertices)
    keep_ = [o for o in pieces if len(o.data.vertices) >= 0.03 * big]   # loose bits: where the sheet's sword cuts the outline
    for o in pieces:
        if len(o.data.vertices) < 0.03 * big:
            bpy.data.objects.remove(o, do_unlink=True)
    print("LOOSE", name, len(pieces), "pieces, kept", len(keep_))
    bpy.ops.object.select_all(action='DESELECT')
    for o in keep_:
        o.select_set(True)
    bpy.context.view_layer.objects.active = keep_[0]
    if len(keep_) > 1:
        bpy.ops.object.join()
    ob = keep_[0]
    ob.name = name
    parts[name] = ob


# ------------------------------------------------------------------ horns and sword (measured centre lines)
def tube(name, pts, radii, ring=8, cap=True):
    bm = bmesh.new()
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = Vector(p)
        t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))).normalized()
        b = t.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / ring) + b * math.sin(2 * math.pi * k / ring)) * max(r, 0.0006))
                      for k in range(ring)])
    for r0_, r1_ in zip(rings, rings[1:]):
        for k in range(ring):
            bm.faces.new([r0_[k], r0_[(k + 1) % ring], r1_[(k + 1) % ring], r1_[k]])
    if cap:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def sheet_pt(yfull, dx_px, depth_px):
    return (dx_px / KF, -(depth_px - 2 * CYS) / KF, (GF - yfull) / KF)


# horns: (sheet row, front offset from the centre, side column, width), full-size px
HORN = [(150, 50, 1625, 1.5), (160, 60, 1627, 6), (180, 71, 1636, 10), (200, 77, 1640, 13), (220, 79, 1645, 17),
        (240, 75, 1649, 22), (260, 64, 1651, 30), (285, 52, 1651, 36), (315, 44, 1648, 34)]
for side, sx in (("l", 1), ("r", -1)):
    pts = [sheet_pt(y, sx * dx, c) for y, dx, c, w in HORN]
    parts["horn_" + side] = tube("horn_" + side, pts, [w / 2 / KF for *_, w in HORN], ring=8)

# the katana: guard at the right fist, blade forward-down-out (front and side views), hilt back up toward the belt
GUARD = Vector((-0.356, 0.0, 0.795))
DK = Vector((-0.326, -0.715, -0.618)).normalized()
BLADE = 0.935
side_ax = DK.cross(Vector((0, 0, 1))).normalized()
up_ax = side_ax.cross(DK).normalized()   # the blade's back (spine) side


def blade_mesh():
    bm = bmesh.new()
    n = 14
    rows = []
    for i in range(n + 1):
        t = i / n
        sori = 0.022 * math.sin(math.pi * t)
        c = GUARD + DK * (BLADE * t) + up_ax * sori
        wdt = 0.048 * (1 - 0.45 * t ** 3) if i < n else 0.0   # the sheet's blade reads wide: a glowing edge
        th = 0.0045
        rows.append([bm.verts.new(c + up_ax * (wdt * 0.5)), bm.verts.new(c + side_ax * th),
                     bm.verts.new(c - up_ax * (wdt * 0.5)), bm.verts.new(c - side_ax * th)])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            try:
                bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
            except ValueError:
                pass
    bm.faces.new(rows[0][::-1])
    me = bpy.data.meshes.new("blade")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("blade", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


parts["blade"] = blade_mesh()
parts["hilt"] = tube("hilt", [GUARD - DK * t for t in (0.0, 0.08, 0.16, 0.24, 0.32, 0.345)],
                     [0.016, 0.017, 0.017, 0.017, 0.018, 0.012], ring=8)
parts["guard"] = tube("guard", [GUARD + DK * 0.006, GUARD - DK * 0.006], [0.036, 0.036], ring=8)

# ------------------------------------------------------------------ lighter meshes for the game
TARGET = dict(zip(("body", "arm_l", "arm_r"), (int(v) for v in os.environ.get("V3_TRIS", "26000,5000,5000").split(","))))
for name, tris in TARGET.items():
    ob = parts[name]
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    apply_mods(ob, [("DECIMATE", dict(decimate_type='COLLAPSE', ratio=min(1.0, tris / max(1, n))))])
for ob in parts.values():
    for p in ob.data.polygons:
        p.use_smooth = True
print("TRIS", {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in parts.items()})


if PTS:   # dense surface samples for fit_check (about 1.5 mm apart, so the silhouettes have no holes)
    tris = []
    for ob in parts.values():
        me = ob.data
        me.calc_loop_triangles()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        t = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", t)
        tris.append(co[t.reshape(-1, 3)])
    T = np.concatenate(tris)
    L = np.max(np.linalg.norm(T[:, [1, 2, 0]] - T, axis=2), 1)
    nsub = np.clip(np.ceil(L / 0.0015).astype(int), 1, 60)
    pts = []
    for n in np.unique(nsub):
        tt = T[nsub == n]
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
        keep = (i + j) <= n
        a_, b_ = (i[keep] / n).astype(np.float32), (j[keep] / n).astype(np.float32)
        c_ = 1 - a_ - b_
        pts.append((tt[:, None, 0] * a_[None, :, None] + tt[:, None, 1] * b_[None, :, None] + tt[:, None, 2] * c_[None, :, None]).reshape(-1, 3))
    np.savez_compressed(PTS, points=np.concatenate(pts).astype(np.float32))
    print("POINTS", sum(len(p) for p in pts))

# ------------------------------------------------------------------ one mesh, one UV atlas
PART_NAMES = list(parts)
for i, (name, ob) in enumerate(parts.items()):
    a = ob.data.attributes.new("part", 'INT', 'FACE')
    a.data.foreach_set("value", np.full(len(ob.data.polygons), i, np.int32))
bpy.ops.object.select_all(action='DESELECT')
for ob in parts.values():
    ob.select_set(True)
skin = parts["body"]
bpy.context.view_layer.objects.active = skin
bpy.ops.object.join()
skin.name = skin.data.name = "samurai_v3"
skin["parts"] = ",".join(PART_NAMES)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')
skin.data.uv_layers.active.name = "uv"

TEX = int(os.environ.get("V3_TEX", "1024"))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 1
bake_mat = bpy.data.materials.new("bake")
bake_mat.use_nodes = True
bnt = bake_mat.node_tree
bnt.nodes.clear()
b_out = bnt.nodes.new("ShaderNodeOutputMaterial")
b_em = bnt.nodes.new("ShaderNodeEmission")
b_geo = bnt.nodes.new("ShaderNodeNewGeometry")
b_tex = bnt.nodes.new("ShaderNodeTexImage")
bnt.links.new(b_em.outputs[0], b_out.inputs[0])
skin.data.materials.clear()
skin.data.materials.append(bake_mat)


def bake(source, margin):
    img = bpy.data.images.new("bake_" + source, TEX, TEX, alpha=True, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    img.generated_color = (0, 0, 0, 0)
    for l in list(b_em.inputs[0].links):
        bnt.links.remove(l)
    if source == "cover":
        b_em.inputs[0].default_value = (1, 1, 1, 1)
    else:
        bnt.links.new(b_geo.outputs["Position" if source == "pos" else "Normal"], b_em.inputs[0])
    b_tex.image = img
    bnt.nodes.active = b_tex
    bpy.ops.object.bake(type='EMIT', margin=margin, margin_type='EXTEND', use_clear=True)
    a = np.empty(TEX * TEX * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(TEX, TEX, 4)[..., :3]


bpy.ops.object.select_all(action='DESELECT')
skin.select_set(True)
bpy.context.view_layer.objects.active = skin
TP = bake("pos", 4).reshape(-1, 3)
TN = bake("nor", 4).reshape(-1, 3)
cover = bake("cover", 0)[..., 0].reshape(-1) > 0.5
used = np.linalg.norm(TN, axis=1) > 0.5   # covered texels and their margin
TN[used] /= np.linalg.norm(TN[used], axis=1)[:, None]
print("TEXELS", int(cover.sum()), "of", TEX * TEX, "covered;", int(used.sum()), "with margin")
# which part a texel belongs to: the nearest face centre of the joined mesh, by UV (a coarse lookup grid)
me = skin.data
uvs = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers["uv"].data.foreach_get("uv", uvs)
uvs = uvs.reshape(-1, 2)
pid = np.empty(len(me.polygons), np.int32)
me.attributes["part"].data.foreach_get("value", pid)
ls = np.empty(len(me.polygons), np.int32)
me.polygons.foreach_get("loop_start", ls)
lt = np.empty(len(me.polygons), np.int32)
me.polygons.foreach_get("loop_total", lt)
part_img = np.full((TEX, TEX), -1, np.int32)
for f in range(len(me.polygons)):   # rasterize each face's UV bounding box (islands never overlap; margins do)
    q = uvs[ls[f]:ls[f] + lt[f]] * TEX
    x0, y0 = np.floor(q.min(0)).astype(int)
    x1, y1 = np.ceil(q.max(0)).astype(int)
    part_img[max(0, y0 - 3):y1 + 3, max(0, x0 - 3):x1 + 3] = np.where(
        part_img[max(0, y0 - 3):y1 + 3, max(0, x0 - 3):x1 + 3] < 0, pid[f], part_img[max(0, y0 - 3):y1 + 3, max(0, x0 - 3):x1 + 3])
part_tex = part_img.reshape(-1)   # bake images are bottom-up like UVs: row = v * TEX

# ------------------------------------------------------------------ texel colours from the sheet
full = __import__("ref_lib").load_rgb()   # sRGB, top-down rows, full size
HF, WF = full.shape[:2]
rgb_h = np.load(os.path.join(MD, "rgb_half.npy"))
def _erode(m_, n_):
    for _ in range(n_):
        e_ = m_.copy()
        e_[1:] &= m_[:-1]; e_[:-1] &= m_[1:]; e_[:, 1:] &= m_[:, :-1]; e_[:, :-1] &= m_[:, 1:]
        m_ = e_
    return m_


# the sword's glow spills past its outline onto the hand and the coat: keep a margin around it
masks = {n: np.load(os.path.join(MD, n + "_mask.npy")) & _erode(np.load(os.path.join(MD, n + "_care.npy")), int(os.environ.get("V3_CARE_ERODE", "0")))
         for n in ("front", "back", "side", "q34")}
_lum = rgb_h @ np.array([0.299, 0.587, 0.114], np.float32)
_sat = rgb_h.max(2) - rgb_h.min(2)
paper = (_lum > 0.78) & (_sat < 0.16)   # the paper and the grid, seen through anti-aliased edges
for n_ in list(masks):
    m_ = masks[n_] & ~paper
    for _ in range(2):   # two half-size pixels in from the outline
        e_ = m_.copy()
        e_[1:] &= m_[:-1]; e_[:-1] &= m_[1:]; e_[:, 1:] &= m_[:, :-1]; e_[:, :-1] &= m_[:, 1:]
        m_ = e_
    masks[n_] = m_
QA, QCX = math.radians(32.0), 549.0   # the sheet's own 3/4 view (fit_check: turned 32 degrees, column 549)
qs, qc = math.sin(QA), math.cos(QA)
VIEWS = {   # name: (direction toward the camera, half-size column of a point, mask)
    "front": (np.array([0, -1, 0.0]), lambda P: CXF + P[:, 0] * K, "front"),
    "back": (np.array([0, 1, 0.0]), lambda P: CXB - P[:, 0] * K, "back"),
    "side": (np.array([-1, 0, 0.0]), lambda P: CYS - P[:, 1] * K, "side"),
    "side_l": (np.array([1, 0, 0.0]), lambda P: CYS - P[:, 1] * K, "side"),   # the drawn side, mirrored
    "q34": (np.array([-qs, -qc, 0.0]), lambda P: QCX + (P[:, 0] * qc - P[:, 1] * qs) * K, "q34"),
    "q34_l": (np.array([qs, -qc, 0.0]), lambda P: QCX + (-P[:, 0] * qc - P[:, 1] * qs) * K, "q34"),
}
QW = float(os.environ.get("V3_QW", "0.4"))   # the 3/4 drawing is the least consistent with the other three
W8 = {"front": 1.0, "back": 1.0, "side": 1.0, "side_l": 0.8, "q34": QW, "q34_l": 0.8 * QW}   # mirrored views count less
SKIN = np.isin(part_tex, [PART_NAMES.index(n) for n in ("body", "arm_l", "arm_r", "horn_l", "horn_r")]) & used
idx = np.nonzero(SKIN)[0]
P, N = TP[idx], TN[idx]
row_h = G - P[:, 2] * K
H2, W2 = masks["front"].shape
acc = np.zeros((len(idx), 3), np.float32)
wsum = np.zeros(len(idx), np.float32)
SHARP = float(os.environ.get("V3_SHARP", "10"))   # > 0: each texel takes (almost only) the view it faces most squarely
if os.environ.get("V3_Q34", "1") == "0":
    VIEWS = {k_: v_ for k_, v_ in VIEWS.items() if not k_.startswith("q34")}
fmax = np.max(np.stack([np.clip(N @ v_[0], 0, 1) for v_ in VIEWS.values()]), 0)
for vn, (dirv, colf, mname) in VIEWS.items():
    col_h = colf(P)
    dep = -(P @ dirv)
    zb = np.full((H2, W2), 1e9, np.float32)
    u = np.round(col_h).astype(int)
    v = np.round(row_h).astype(int)
    for du in (-1, 0, 1):
        for dv in (-1, 0, 1):
            uu, vv = u + du, v + dv
            ok = (uu >= 0) & (uu < W2) & (vv >= 0) & (vv < H2)
            np.minimum.at(zb, (vv[ok], uu[ok]), dep[ok])
    ok = (u >= 0) & (u < W2) & (v >= 0) & (v < H2)
    uc, vc = np.clip(u, 0, W2 - 1), np.clip(v, 0, H2 - 1)
    f_ = np.clip(N @ dirv, 0, 1)
    facing = np.exp(SHARP * (f_ - fmax)) * (f_ > 0.05) if SHARP > 0 else f_ ** float(os.environ.get("V3_FACE_POW", "6"))
    good = ok & (dep <= zb[vc, uc] + 0.015) & masks[mname][vc, uc] & (facing > 1e-4)
    uf = np.clip(np.round(2 * col_h + 0.5).astype(int), 0, WF - 1)   # the full-size sheet for the colour itself
    vf = np.clip(np.round(2 * row_h + 0.5).astype(int), 0, HF - 1)
    w = facing * good * W8[vn]
    acc += full[vf, uf] * w[:, None]
    wsum += w
    print("VIEW", vn, "sees", round(float(good.mean()), 3))
seen = wsum > 1e-5
IRON = np.array([0.075, 0.07, 0.08], np.float32)   # the sheet's shadowed black armour, for what no view shows
colour = np.tile(IRON, (len(idx), 1))
colour[seen] = acc[seen] / wsum[seen][:, None]
CELL = 0.012
cells = np.floor(P / CELL).astype(np.int64)
key = lambda c: (c[:, 0] + 512) * 1048576 + (c[:, 1] + 512) * 1024 + (c[:, 2] + 512)  # noqa: E731
ks, inv = np.unique(key(cells[seen]), return_inverse=True)
csum = np.zeros((len(ks), 3), np.float32)
np.add.at(csum, inv, colour[seen])
cmean = csum / np.bincount(inv)[:, None]
todo = np.nonzero(~seen)[0]
for rad in range(0, 5):
    if len(todo) == 0:
        break
    found = np.zeros(len(todo), bool)
    acc_ = np.zeros((len(todo), 3), np.float32)
    cnt_ = np.zeros(len(todo), np.float32)
    rng = range(-rad, rad + 1)
    for dx in rng:
        for dy in rng:
            for dz in rng:
                if max(abs(dx), abs(dy), abs(dz)) != rad:
                    continue
                kk = key(cells[todo] + np.array([dx, dy, dz]))
                j = np.clip(np.searchsorted(ks, kk), 0, len(ks) - 1)
                hit = ks[j] == kk
                acc_[hit] += cmean[j[hit]]
                cnt_[hit] += 1
    found = cnt_ > 0
    colour[todo[found]] = acc_[found] / cnt_[found][:, None]
    todo = todo[~found]
print("UNSEEN filled from neighbours", int((~seen).sum() - len(todo)), "left dark", len(todo))
print("SKIN TEXELS", len(idx), "seen", round(float(seen.mean()), 3))
TEXC = np.zeros((TEX * TEX, 3), np.float32)
TEXC[idx] = colour
# the built parts: measured colours as functions of the texel's position
for name in ("blade", "hilt", "guard"):
    sel = np.nonzero((part_tex == PART_NAMES.index(name)) & used)[0]
    Q = TP[sel]
    if name.startswith("horn"):   # orange-glowing base, dark brown to the tip (the sheet)
        t = np.clip((Q[:, 2] - 1.63) / (1.89 - 1.63), 0, 1)[:, None]
        c = (1 - t) * np.array([0.62, 0.27, 0.08]) + t * np.array([0.13, 0.09, 0.08])
    elif name == "blade":   # a yellow-white core, orange to the edges and the tip
        rel = Q - np.array(GUARD)
        across = np.abs(rel @ np.array(up_ax)) / 0.024
        along = (rel @ np.array(DK)) / BLADE
        hot = np.clip(1 - across, 0, 1)[:, None] * np.clip(1.1 - along, 0, 1)[:, None]
        c = (1 - hot) * np.array([1.0, 0.45, 0.10]) + hot * np.array([1.0, 0.93, 0.62])
    elif name == "hilt":   # the wrap's diamonds: gold cord over dark brown
        along = ((np.array(GUARD) - Q) @ np.array(DK)) / 0.03
        diamond = (np.abs((along % 1.0) - 0.5) < 0.18)[:, None]
        c = np.where(diamond, np.array([0.70, 0.52, 0.24]), np.array([0.22, 0.13, 0.07]))
    else:
        c = np.tile(np.array([0.16, 0.14, 0.13]), (len(sel), 1))
    TEXC[sel] = c
alb = bpy.data.images.new("samurai_v3_albedo", TEX, TEX, alpha=False)
alb.pixels.foreach_set(np.concatenate([TEXC, np.ones((TEX * TEX, 1), np.float32)], 1).ravel())
alb.filepath_raw = os.path.splitext(OUT)[0] + "_albedo.png"
alb.file_format = 'PNG'
alb.save()
alb.colorspace_settings.name = 'sRGB'
print("ALBEDO", alb.filepath_raw)

# a flat (unlit) material that shows the texture as it is: the review renders and the Blender file
for im in [i for i in bpy.data.images if i.name.startswith("bake_")]:
    bpy.data.images.remove(im)
bpy.data.materials.remove(bake_mat)
mat = bpy.data.materials.new("samurai_v3_flat")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputMaterial")
e_ = nt.nodes.new("ShaderNodeEmission")
t_ = nt.nodes.new("ShaderNodeTexImage")
t_.image = alb
t_.interpolation = 'Closest'
nt.links.new(t_.outputs["Color"], e_.inputs[0])
nt.links.new(e_.outputs[0], o_.inputs[0])
skin.data.materials.clear()
skin.data.materials.append(mat)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
