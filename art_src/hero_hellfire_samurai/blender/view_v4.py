"""Makes a review .blend of the v4 samurai to open in Blender: the rigged model with its clips, a viewport material in
the v4 colours (packed, no outside files), the battle camera, Material Preview shading and the idle clip on the timeline.

    blender -b samurai_v4_anim.blend -P view_v4.py -- <out.blend>

The pixel look itself is made by pixel_v4.py from renders; Blender's viewport shows the plain 3D model.
"""
import math
import sys

import bpy
from mathutils import Euler, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
# lighter than the game's iron so the shapes read in the viewport's lighting
COL = {0: "#6a6668", 1: "#4a484c", 2: "#6a6668", 3: "#343236", 4: "#4a484c", 5: "#a0583a", 6: "#7a3a2a", 7: "#7a7473",
       8: "#ffa22a", 9: "#f2520f", 10: "#ffe27a", 11: "#ffe27a", 12: "#f2520f", 13: "#f2520f"}
GLOW = {8, 9, 10, 11, 12, 13}

img = bpy.data.images.new("samurai_v4_view_palette", 16, 2, alpha=False)
px = [0.2, 0.2, 0.2, 1.0] * 32
for i in range(16):
    h = COL.get(i, "#3a3839").lstrip("#")
    px[i * 4:i * 4 + 3] = [int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)]
    g = 1.0 if i in GLOW else 0.0
    px[(16 + i) * 4:(16 + i) * 4 + 3] = [g, g, g]
img.pixels = px
img.pack()

mat = bpy.data.materials.new("samurai_v4_view")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
N = nt.nodes.new
out = N("ShaderNodeOutputMaterial")
attr = N("ShaderNodeAttribute")
attr.attribute_name = "mid"
sep = N("ShaderNodeSeparateColor")
nt.links.new(attr.outputs["Color"], sep.inputs[0])


def tex(row_v):
    comb = N("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs[0], comb.inputs[0])
    comb.inputs[1].default_value = row_v
    t = N("ShaderNodeTexImage")
    t.image = img
    t.interpolation = 'Closest'
    t.extension = 'EXTEND'
    nt.links.new(comb.outputs[0], t.inputs[0])
    return t


base, glow = tex(0.25), tex(0.75)
dif = N("ShaderNodeBsdfDiffuse")
nt.links.new(base.outputs["Color"], dif.inputs["Color"])
em = N("ShaderNodeEmission")
em.inputs["Strength"].default_value = 1.6
nt.links.new(base.outputs["Color"], em.inputs["Color"])
mix = N("ShaderNodeMixShader")
nt.links.new(glow.outputs["Color"], mix.inputs[0])
nt.links.new(dif.outputs[0], mix.inputs[1])
nt.links.new(em.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs[0])
# keep only the rigged mesh: rig.py leaves the separate A-pose pieces in the file (hidden)
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and ob.name != "samurai_mesh":
        bpy.data.objects.remove(ob)
mesh = bpy.data.objects["samurai_mesh"]
mesh.hide_viewport = mesh.hide_render = False
mesh.hide_set(False)
mesh.data.materials.clear()
mesh.data.materials.append(mat)
for m in list(bpy.data.materials):
    if m != mat:
        bpy.data.materials.remove(m)
for im in list(bpy.data.images):
    if im != img:
        bpy.data.images.remove(im)

sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = bpy.data.actions["idle"]
arm.animation_data_create()
arm.animation_data.action = act
if getattr(act, "slots", None):
    arm.animation_data.action_slot = act.slots[0]
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, int(act.frame_range[1])
sc.frame_set(1)

cam_d = bpy.data.cameras.new("battle_cam")
cam_d.type = 'ORTHO'
cam_d.ortho_scale = 2.71
cam = bpy.data.objects.new("battle_cam", cam_d)
sc.collection.objects.link(cam)
yaw, e = math.radians(-45), math.radians(8)
cam.location = Vector((0, 0, 0.92)) + Vector((math.sin(yaw) * math.cos(e), -math.cos(yaw) * math.cos(e), math.sin(e))) * 6
cam.rotation_euler = Euler((math.radians(90) - e, 0, yaw), 'XYZ')
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 512, 448

for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == 'VIEW_3D':
            for sp in area.spaces:
                if sp.type == 'VIEW_3D':
                    sp.shading.type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
