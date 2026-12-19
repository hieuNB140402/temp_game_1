"""Rigs the Hellfire Samurai model: an armature, one joined mesh skinned to it, one palette toon material.

    blender -b samurai_model.blend -P rig.py -- <out_rigged.blend> <palette.png>

- Bones follow the "bone" tag build_model.py put on every piece; hard armour is bound rigidly (weight 1 to one bone,
  shoulder guards and side tassets shared with the bone above), the cloth body, the cape and the sash tails get
  smooth weights along their bones.
- Every piece's look is one palette id, written to the "mid" corner colour (r = (id + 0.5) / 16); the palette image
  holds 4 rows per id (shade, base, light, rim). The same image and shader logic drive the game, so a whole
  character is one mesh, one material, one draw call.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT, PALETTE_PNG = args[0], args[1]

# ------------------------------------------------------------------ palette (shade, base, light, rim); rim alpha 0 = no rim
PAL = [
    ("iron", "#0e0d12", "#1d1c23", "#3f3b47", "#6b2412"),
    ("lacing", "#1a0608", "#3a0b0f", "#5a1218", None),
    ("mask", "#1d0709", "#5a1016", "#9a2230", None),
    ("cloth", "#0d0507", "#22090c", "#3d1114", None),
    ("cape", "#140405", "#3a0b0e", "#6a1517", None),
    ("gold", "#6e4a14", "#c4943a", "#f3d27c", None),
    ("cord", "#1d0508", "#4a0d10", "#7a1818", None),
    ("bone", "#6c6470", "#a99f90", "#f1e7cf", None),
    ("steel", "#2c2d37", "#5f6170", "#b9b7c6", None),
    ("ember", "#ffb04a", "#ffb04a", "#ffb04a", None),
    ("ember_hot", "#ffe08a", "#ffe08a", "#ffe08a", None),
    ("edge", "#ff8a30", "#ff8a30", "#ff8a30", None),
    ("crack", "#ff7a22", "#ff7a22", "#ff7a22", None),
    ("fx_fire", "#d8481a", "#ffa53c", "#ffd36a", "#fff4c8"),    # effect ramps (fx.py), dark -> hot; never on the body
    ("fx_spark", "#ff9a3a", "#ffd36a", "#fff0a8", "#ffffff"),
]
MAT_TO_ID = {"iron": 0, "iron_plain": 0, "lacing": 1, "mask": 2, "cloth": 3, "cape": 4, "gold": 5, "cord": 6, "bone": 7,
             "steel": 8, "e": 9, "eh": 10, "edge": 11, "crack": 12, "flame": 13}
N_IDS = 16


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]


img = bpy.data.images.new("samurai_palette", N_IDS, 4, alpha=True)
px = [0.0] * (N_IDS * 4 * 4)
for i, (_, *rows) in enumerate(PAL):
    for band, h in enumerate(rows):
        c = hex_rgb(h) + [1.0] if h else hex_rgb(rows[2]) + [0.0]
        o = (band * N_IDS + i) * 4
        px[o:o + 4] = c
img.pixels = px
img.filepath_raw = PALETTE_PNG
img.file_format = 'PNG'
img.save()
img.colorspace_settings.name = 'sRGB'

# ------------------------------------------------------------------ armature (A-pose, metres, Z up, facing -Y)
def mxv(v):
    return Vector((-v.x, v.y, v.z))


L = {
    "root": ((0, 0, 0), (0, 0, 0.3), None),
    "pelvis": ((0, 0, 0.90), (0, 0, 1.00), "root"),
    "spine": ((0, 0, 1.00), (0, 0, 1.20), "pelvis"),
    "chest": ((0, 0, 1.20), (0, 0, 1.44), "spine"),
    "neck": ((0, 0, 1.44), (0, 0, 1.53), "chest"),
    "head": ((0, 0, 1.53), (0, 0, 1.80), "neck"),
}
SIDE = {
    "thigh": ((0.12, 0, 0.84), (0.165, -0.015, 0.47), "pelvis"),
    "shin": ((0.165, -0.015, 0.47), (0.19, 0.02, 0.11), "thigh"),
    "foot": ((0.19, 0.02, 0.11), (0.19, -0.17, 0.03), "shin"),
    "clavicle": ((0.05, 0, 1.40), (0.23, 0, 1.35), "chest"),
    "upper_arm": ((0.23, 0, 1.35), (0.45, 0, 1.17), "clavicle"),
    "forearm": ((0.45, 0, 1.17), (0.63, -0.04, 0.98), "upper_arm"),
}
for name, (h, t, par) in SIDE.items():
    for side, f in (("L", lambda v: Vector(v)), ("R", lambda v: mxv(Vector(v)))):
        L["%s.%s" % (name, side)] = (tuple(f(h)), tuple(f(t)), ("%s.%s" % (par, side)) if par not in L else par)
for side, f in (("L", lambda v: Vector(v)), ("R", lambda v: mxv(Vector(v)))):
    el, wr = f((0.45, 0, 1.17)), f((0.63, -0.04, 0.98))
    d = (wr - el).normalized()
    L["hand." + side] = (tuple(wr), tuple(wr + d * 0.13), "forearm." + side)
# the katana bone runs from the guard to the tip, along the blade (build_model.py: grip = hand + d * 0.085)
wrR, elR = mxv(Vector((0.63, -0.04, 0.98))), mxv(Vector((0.45, 0, 1.17)))
hand_c = wrR + (wrR - elR).normalized() * 0.07
dk = Vector((-0.06, -0.50, -0.86)).normalized()
grip = hand_c + dk * 0.085
L["katana"] = (tuple(grip), tuple(grip + dk * 0.98), "hand.R")
L["katana_tip"] = (tuple(grip + dk * 0.98), tuple(grip + dk * 1.0), "katana")   # a marker: the game reads the blade from two bone origins
chain = lambda pts: list(zip(pts, pts[1:]))  # noqa: E731
for i, (h, t) in enumerate(chain([(0, 0.17, 1.38), (0, 0.24, 1.10), (0, 0.30, 0.82), (0, 0.34, 0.52)])):
    L["cape.%d" % (i + 1)] = (h, t, "chest" if i == 0 else "cape.%d" % i)
for side, sx in (("L", 1), ("R", -1)):
    pts = [(sx * 0.045, 0.2, 0.99), (sx * 0.07, 0.27, 0.80), (sx * 0.095, 0.35, 0.58), (sx * 0.14, 0.50, 0.18)]
    for i, (h, t) in enumerate(chain(pts)):
        L["sash.%s.%d" % (side, i + 1)] = (h, t, "pelvis" if i == 0 else "sash.%s.%d" % (side, i))

arm_data = bpy.data.armatures.new("samurai_rig")
arm = bpy.data.objects.new("samurai_rig", arm_data)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
order = []


def add(name):
    if name in arm_data.edit_bones:
        return arm_data.edit_bones[name]
    h, t, par = L[name]
    pb = add(par) if par else None
    eb = arm_data.edit_bones.new(name)
    eb.head, eb.tail = Vector(h), Vector(t)
    eb.align_roll(Vector((0, -1, 0)) if abs((Vector(t) - Vector(h)).normalized().y) < 0.9 else Vector((0, 0, 1)))
    if pb:
        eb.parent = pb
        eb.use_connect = (pb.tail - eb.head).length < 1e-4
    eb.use_deform = name not in ("root", "katana_tip")
    order.append(name)
    return eb


for n in L:
    add(n)
bpy.ops.object.mode_set(mode='OBJECT')
SEG = {n: (Vector(h), Vector(t)) for n, (h, t, _) in L.items()}


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (a + ab * t - p).length, t


def nearest(p, names, k=2, power=4.0):
    ds = sorted((seg_dist(p, *SEG[n])[0], n) for n in names)[:k]
    w = [(1.0 / max(1e-4, d) ** power, n) for d, n in ds]
    s = sum(x for x, _ in w)
    return {n: x / s for x, n in w}


def along_chain(p, names):
    """Blend between consecutive chain bones by the point's position along them."""
    best = min(names, key=lambda n: seg_dist(p, *SEG[n])[0])
    d, t = seg_dist(p, *SEG[best])
    i = names.index(best)
    if t > 0.5 and i + 1 < len(names):
        return {best: 1.5 - t, names[i + 1]: t - 0.5}
    if t < 0.5 and i > 0:
        return {best: 0.5 + t, names[i - 1]: 0.5 - t}
    return {best: 1.0}


BODY_BONES = ["pelvis", "spine", "chest", "neck", "head"] + ["%s.%s" % (b, s) for b in ("thigh", "shin", "foot", "upper_arm", "forearm", "hand") for s in "LR"]
CAPE = ["chest", "cape.1", "cape.2", "cape.3"]


def weights_for(ob, co):
    tag = ob.get("bone", "")
    name = ob.name
    if tag == "body":
        return nearest(co, BODY_BONES)
    if name == "cape":
        return along_chain(co, CAPE)
    if name.startswith("sash_"):
        side = "L" if name.endswith("_1") else "R"
        return along_chain(co, ["pelvis"] + ["sash.%s.%d" % (side, i) for i in (1, 2, 3)])
    if name.startswith("sode_"):
        side = name[5]
        return {"clavicle." + side: 0.5, "upper_arm." + side: 0.5}
    if tag in ("thigh.L", "thigh.R") and name.startswith("kusazuri"):
        return {tag: 0.7, "pelvis": 0.3}
    return {tag: 1.0}


# ------------------------------------------------------------------ join every piece into one mesh
parts = [o for o in bpy.data.objects if o.type == 'MESH' and "bone" in o]
bm = bmesh.new()
deform = bm.verts.layers.deform.verify()
mid = bm.loops.layers.float_color.new("mid")
mid_uv = bm.loops.layers.uv.new("mid_uv")
plate = bm.loops.layers.float_color.new("plate")   # one value per piece: the pixel look draws a line where plates meet   # the same id as a UV for the game (u = palette column; UVs are never colour-converted)
groups = [n for n in order if n not in ("root", "katana_tip")]
gi = {n: i for i, n in enumerate(groups)}
for pi, ob in enumerate(parts):
    pv = ((pi * 37) % 251 + 0.5) / 256.0
    t = bmesh.new()
    t.from_mesh(ob.data)
    bmesh.ops.transform(t, matrix=ob.matrix_world, verts=t.verts)
    vmap = {}
    for v in t.verts:
        nv = bm.verts.new(v.co)
        for bname, w in weights_for(ob, v.co).items():
            nv[deform][gi[bname]] = w
        vmap[v] = nv
    mats = [m.name if m else "iron" for m in ob.data.materials] or ["iron"]
    for f in t.faces:
        try:
            nf = bm.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            continue   # a duplicate face (overlapping caps)
        nf.smooth = f.smooth
        pid = MAT_TO_ID.get(mats[min(f.material_index, len(mats) - 1)], 0)
        for lp in nf.loops:
            lp[mid] = ((pid + 0.5) / N_IDS, 0.0, 0.0, 1.0)
            lp[mid_uv].uv = ((pid + 0.5) / N_IDS, 0.5)
            lp[plate] = (pv, 0.0, 0.0, 1.0)
    t.free()
me = bpy.data.meshes.new("samurai_mesh")
bm.normal_update()
bm.to_mesh(me)
bm.free()
mesh_ob = bpy.data.objects.new("samurai_mesh", me)
bpy.context.scene.collection.objects.link(mesh_ob)
for n in groups:
    mesh_ob.vertex_groups.new(name=n)
me.color_attributes.active_color = me.color_attributes["mid"]
mesh_ob.parent = arm
mod = mesh_ob.modifiers.new("rig", 'ARMATURE')
mod.object = arm

# ------------------------------------------------------------------ palette toon material (Blender look = game look)
KEY = Vector((0.45, -0.50, 0.74)).normalized()   # world-fixed key light, upper front-right of the battle camera
mat = bpy.data.materials.new("samurai_toon")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
N = nt.nodes.new
out = N('ShaderNodeOutputMaterial')
em = N('ShaderNodeEmission')
nt.links.new(em.outputs[0], out.inputs[0])
attr = N('ShaderNodeAttribute')
attr.attribute_name = "mid"
sep = N('ShaderNodeSeparateColor')
nt.links.new(attr.outputs['Color'], sep.inputs[0])
geo = N('ShaderNodeNewGeometry')
dot = N('ShaderNodeVectorMath')
dot.operation = 'DOT_PRODUCT'
dot.inputs[1].default_value = KEY
nt.links.new(geo.outputs['Normal'], dot.inputs[0])
half = N('ShaderNodeMath')
half.operation = 'MULTIPLY_ADD'
half.inputs[1].default_value, half.inputs[2].default_value = 0.5, 0.5
nt.links.new(dot.outputs['Value'], half.inputs[0])
b1 = N('ShaderNodeMath')
b1.operation = 'GREATER_THAN'
b1.inputs[1].default_value = 0.52
b2 = N('ShaderNodeMath')
b2.operation = 'GREATER_THAN'
b2.inputs[1].default_value = 0.86
nt.links.new(half.outputs[0], b1.inputs[0])
nt.links.new(half.outputs[0], b2.inputs[0])
band = N('ShaderNodeMath')
band.operation = 'ADD'
nt.links.new(b1.outputs[0], band.inputs[0])
nt.links.new(b2.outputs[0], band.inputs[1])


def tex_at(row_socket):
    """Palette pixel (id from "mid".r, row from a socket giving a band index 0..3)."""
    v = N('ShaderNodeMath')
    v.operation = 'MULTIPLY_ADD'
    v.inputs[1].default_value, v.inputs[2].default_value = 0.25, 0.125
    nt.links.new(row_socket, v.inputs[0])
    comb = N('ShaderNodeCombineXYZ')
    nt.links.new(sep.outputs[0], comb.inputs[0])
    nt.links.new(v.outputs[0], comb.inputs[1])
    tx = N('ShaderNodeTexImage')
    tx.image = img
    tx.interpolation = 'Closest'
    tx.extension = 'EXTEND'
    nt.links.new(comb.outputs[0], tx.inputs[0])
    return tx


band_tex = tex_at(band.outputs[0])
rim_row = N('ShaderNodeValue')
rim_row.outputs[0].default_value = 3.0
rim_tex = tex_at(rim_row.outputs[0])
lw = N('ShaderNodeLayerWeight')
lw.inputs[0].default_value = 0.5
rim_on = N('ShaderNodeMath')
rim_on.operation = 'GREATER_THAN'
rim_on.inputs[1].default_value = 0.8
nt.links.new(lw.outputs['Facing'], rim_on.inputs[0])
rim_mask = N('ShaderNodeMath')
rim_mask.operation = 'MULTIPLY'
nt.links.new(rim_on.outputs[0], rim_mask.inputs[0])
nt.links.new(rim_tex.outputs['Alpha'], rim_mask.inputs[1])
mix = N('ShaderNodeMix')
mix.data_type = 'RGBA'
nt.links.new(rim_mask.outputs[0], mix.inputs['Factor'])
nt.links.new(band_tex.outputs['Color'], mix.inputs['A'])
nt.links.new(rim_tex.outputs['Color'], mix.inputs['B'])
nt.links.new(mix.outputs['Result'], em.inputs['Color'])
me.materials.append(mat)

# the separate pieces stay in the file (hidden, out of renders) for reference; the rig is what renders
keep = bpy.data.collections.new("pieces")
bpy.context.scene.collection.children.link(keep)
for ob in parts:
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    keep.objects.link(ob)
keep.hide_render = True
bpy.context.view_layer.layer_collection.children["pieces"].exclude = True
root = bpy.data.objects.get("samurai_root")
if root:
    arm.parent = root   # render_review.py turns samurai_root for the yaw
print("BONES", len(arm_data.bones), "VERTS", len(me.vertices), "TRIS", sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
