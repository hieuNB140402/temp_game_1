"""The v3 model as the battle shows it: orthographic, turned, a few degrees from above, rendered 4x the game's pixel grid.

    blender -b <model .blend> -P v3_gamelook.py -- <out dir> <yaw,yaw,...> [elevation degrees]

Writes <out>/g_<yaw>.png at 4x the art pixels (the figure 85 art pixels tall: 47.2 px per metre); pixelize_v3.py
takes them down to the grid, quantizes and outlines them.
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
YAWS = [float(v) for v in argv[1].split(",")]
ELEV = float(argv[2]) if len(argv) > 2 else 8.0
os.makedirs(OUT, exist_ok=True)
PPM = float(os.environ.get("V3_PPM", 85 / 1.80))   # art pixels per metre (the pilot's rig.json)
W, H = int(os.environ.get("V3_W", 120)), int(os.environ.get("V3_H", 104))   # art pixels
SS = int(os.environ.get("V3_SS", 4))   # supersampling
ZC = 0.92

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 8
sc.cycles.use_denoising = False
sc.cycles.filter_width = 1.0
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = W * SS, H * SS
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
cam_d = bpy.data.cameras.new("cam")
cam_d.type = 'ORTHO'
cam_d.ortho_scale = W / PPM
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
e = math.radians(ELEV)
for yaw in YAWS:
    a = math.radians(-yaw)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector((0, 0, ZC)) + d * 6
    cam.rotation_euler = Euler((math.radians(90) - e, 0, a), 'XYZ')
    sc.render.filepath = os.path.join(OUT, "g_%03d.png" % int(round(yaw)) if yaw >= 0 else "g_m%03d.png" % int(round(-yaw)))
    bpy.ops.render.render(write_still=True)
print("GAMELOOK", OUT, len(YAWS))
