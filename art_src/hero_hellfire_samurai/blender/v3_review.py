"""Side-by-side of the v3 model and the turnaround sheet, at the sheet's own scale (orthographic, unshaded colours).

    blender -b <model .blend> -P v3_review.py -- <mask dir> <out dir> [q34 yaw degrees] [armature pose: rest]

Writes <out>/v_<view>.png renders (the sheet's half-size scale, transparent background).
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
MD, OUT = argv[0], argv[1]
Q34 = float(argv[2]) if len(argv) > 2 else 34.0
os.makedirs(OUT, exist_ok=True)
G, TOP = 684.5, 105.0
K = (G - TOP) / 1.80
SIZE = 640
ZC = 0.95

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 4
sc.cycles.use_denoising = False
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = SIZE
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'

mat = bpy.data.materials.new("v3_flat")
mat.use_nodes = True
nt = mat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
attr = nt.nodes.new("ShaderNodeAttribute")
attr.attribute_name = "col"
attr.attribute_type = 'GEOMETRY'
em = nt.nodes.new("ShaderNodeEmission")
outn = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(attr.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs["Emission"], outn.inputs["Surface"])
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob.visible_get() and not any(m and m.name.startswith("samurai_v3") for m in ob.data.materials):
        ob.data.materials.clear()
        ob.data.materials.append(mat)

cam_d = bpy.data.cameras.new("cam")
cam_d.type = 'ORTHO'
cam_d.ortho_scale = SIZE / K
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
VIEWS = {"front": 0.0, "q34": Q34, "side": 90.0, "back": 180.0}
for name, yaw in VIEWS.items():
    # yaw = the model's turn seen from the front camera: the camera orbits the other way
    a = math.radians(-yaw)
    pos = Vector((math.sin(a) * 5, -math.cos(a) * 5, ZC))
    cam.location = pos
    cam.rotation_euler = Euler((math.radians(90), 0, a), 'XYZ')
    sc.render.filepath = os.path.join(OUT, "v_%s.png" % name)
    bpy.ops.render.render(write_still=True)
print("RENDERED", OUT)
