"""Exports the rigged, animated samurai to glTF binary for Godot (skinned mesh, all bones, one animation per action).

    blender -b samurai_anim.blend -P export_glb.py -- <out.glb>
"""
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
arm = bpy.data.objects["samurai_rig"]
mesh = bpy.data.objects["samurai_mesh"]
root = bpy.data.objects.get("samurai_root")
if root is not None:
    root.rotation_euler = (0, 0, 0)   # the game turns the model itself
for ob in bpy.context.view_layer.objects:
    ob.select_set(False)
arm.select_set(True)
mesh.select_set(True)
for ob in bpy.data.objects:
    if ob.name.startswith("fx_"):
        ob.select_set(True)   # effect meshes (fx.py)
bpy.context.view_layer.objects.active = arm
arm.animation_data.action = bpy.data.actions["idle"]
bpy.ops.export_scene.gltf(
    filepath=out, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS',
    export_force_sampling=True, export_frame_step=1, export_skins=True, export_def_bones=False, export_texcoords=True,
    export_normals=True, export_materials='NONE', export_vertex_color='NONE', export_yup=True, export_apply=False,
    export_optimize_animation_size=False, export_anim_single_armature=True, export_reset_pose_bones=True)
print("EXPORTED", out)
