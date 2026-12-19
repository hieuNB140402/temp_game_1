"""Renders the baked clips as in-game pixel frames (battle view, 4 screen points per pixel) for review.

    blender -b samurai_anim.blend -P render_clips.py -- <out dir> [clip ...]

Frames at 30 fps into <out dir>/<clip>/f_NNN.png (192 x 192, the model origin always at the same pixel).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 1
sc.cycles.use_denoising = False
sc.cycles.pixel_filter_type = 'BOX'
sc.cycles.filter_width = 0.01
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = sc.render.resolution_y = 192
sc.render.resolution_percentage = 100
YAW = 45
PX_PER_M = 85 / 1.80
cam_d = bpy.data.cameras.new("clip_cam")
cam_d.type = 'ORTHO'
cam_d.ortho_scale = 192 / PX_PER_M
cam = bpy.data.objects.new("clip_cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
e = math.radians(8)
t = Vector((0.0, 0.0, 1.25))
cam.location = t + Vector((0, -math.cos(e) * 6, math.sin(e) * 6))
cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
root = bpy.data.objects["samurai_root"]
root.rotation_euler = (0, 0, math.radians(YAW))
arm = bpy.data.objects["samurai_rig"]
names = args[1:] or [a.name for a in bpy.data.actions]
for name in names:
    act = bpy.data.actions[name]
    arm.animation_data.action = act
    if hasattr(act, "slots") and len(act.slots):
        arm.animation_data.action_slot = act.slots[0]
    f0, f1 = [int(x) for x in act.frame_range]
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    for i, f in enumerate(range(f0, f1 + 1, 2)):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, name, "f_%03d.png" % i)
        bpy.ops.render.render(write_still=True)
    print("CLIP", name, (f1 - f0) // 2 + 1)
