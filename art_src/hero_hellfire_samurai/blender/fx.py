"""Effect geometry for the samurai's clips, built from the baked blade motion so the fire follows the real cut.

    blender -b samurai_anim.blend -P fx.py -- <out_fx.blend> <rig3d.json>

- fx_trail_<clip>: a swept ribbon for every trail window of the clip; UV = (clip time, 0 inner .. 1 past the tip).
  The game shows the part swept in the last ~0.1 s (shader rig3d_trail).
- fx_ember_<clip>: ember / spark quads with all 4 corners at the spawn point; UV = (birth time, corner + 4 * kind),
  UV2 = screen velocity (right, up) in m/s. The game moves and ages them (rig3d_ember).
- fx_flame: flame tongues along the blade, skinned to the katana bone; UV = corner, UV2 = (tongue id, base size).
  They always rise up the screen; the clip's "flame" keys set their height (rig3d_flame).
rig3d.json gets each clip's "flame" keys and "fx" list. No rings, halos or domes: streaks, tongues and embers only.
"""
import json
import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT, META = args[0], args[1]
FPS = 60
R2 = 0.70710678

# per clip: trail windows (clip s) with a width scale, ember bursts (time, count, kind 0 fire / 1 spark), flame keys
FX = {
    "strike": {"trail": [(0.02, 0.10, 0.8), (0.13, 0.22, 0.8)], "burst": [(0.045, 10, 0), (0.17, 10, 0)]},
    "skill_chain": {"trail": [(0.02, 0.09, 1.0), (0.115, 0.20, 1.0), (0.25, 0.36, 1.2)],
                    "burst": [(0.045, 16, 0), (0.15, 16, 0), (0.29, 28, 0)],
                    "flame": [[0.0, 0.5], [0.24, 1.2], [0.36, 1.0], [0.66, 0.2]]},
    "parry": {"burst": [(0.05, 26, 1)], "flame": [[0.0, 0.0], [0.10, 0.0], [0.30, 0.8], [0.62, 0.9]]},
}

arm = bpy.data.objects["samurai_rig"]
root = bpy.data.objects.get("samurai_root")
if root is not None:
    root.rotation_euler = (0, 0, 0)
sc = bpy.context.scene
sc.render.fps = FPS


def set_clip(name):
    act = bpy.data.actions[name]
    arm.animation_data.action = act
    if hasattr(act, "slots") and len(act.slots):
        arm.animation_data.action_slot = act.slots[0]


def blade_at(t):
    """(hilt, tip) of the katana bone in armature (model) space at clip time t."""
    f = 1.0 + t * FPS
    sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    pb = arm.pose.bones["katana"]
    return Vector(pb.head), Vector(pb.tail)


def to_screen(v):
    """Model-space vector -> (right, up) on the battle screen (the model is shown turned 45 degrees)."""
    return R2 * (v.x - v.y), v.z


def new_object(name, bm, parent_bone=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.parent = arm
    if parent_bone:
        vg = ob.vertex_groups.new(name=parent_bone)
        vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
        mod = ob.modifiers.new("rig", 'ARMATURE')
        mod.object = arm
    return ob


def trail_mesh(clip, windows):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("fx_uv")
    across = [0.45, 0.60, 0.74, 0.86, 0.96, 1.04, 1.10]
    for t0, t1, width in windows:
        n = max(2, int(round((t1 - t0) * 120)))
        rows = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            h, tp = blade_at(t)
            d = tp - h
            mid = h + d * 0.80
            rows.append([(bm.verts.new(mid + (h + d * a - mid) * width), t, k / (len(across) - 1)) for k, a in enumerate(across)])
        for r0, r1 in zip(rows, rows[1:]):
            for k in range(len(across) - 1):
                cell = [r0[k], r0[k + 1], r1[k + 1], r1[k]]
                f = bm.faces.new([c[0] for c in cell])
                for lp, c in zip(f.loops, cell):
                    lp[uv].uv = (c[1], c[2])
    return new_object("fx_trail_" + clip, bm)


def ember_mesh(clip, bursts, rng):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("fx_uv")
    uv2 = bm.loops.layers.uv.new("fx_vel")
    for t_hit, count, kind in bursts:
        h0, p0 = blade_at(max(0.0, t_hit - 1.0 / FPS))
        h1, p1 = blade_at(t_hit)
        sx, sz = to_screen((p1 - p0) * FPS)
        for _ in range(count):
            birth = t_hit + rng.uniform(0.0, 0.07 if kind == 0 else 0.03)
            h, tp = blade_at(birth)
            at = h + (tp - h) * rng.uniform(0.45 if kind == 0 else 0.30, 1.0)
            if kind == 0:   # fire embers: carried along the cut, drifting up
                vx = sx * rng.uniform(0.15, 0.45) + rng.uniform(-0.6, 0.6)
                vz = sz * rng.uniform(0.10, 0.35) + rng.uniform(0.2, 1.6)
            else:           # clash sparks: thrown wide, mostly back toward the hero and up
                a = rng.uniform(math.radians(-40), math.radians(220))
                s = rng.uniform(1.4, 3.6)
                vx, vz = math.cos(a) * s, math.sin(a) * s
            v = bm.verts.new(at)
            v2 = [bm.verts.new(at + Vector((1e-4 * i, 0, 0))) for i in range(1, 4)]
            f = bm.faces.new([v] + v2)
            for ci, lp in enumerate(f.loops):
                lp[uv].uv = (birth, ci + 4 * kind + 0.5)
                lp[uv2].uv = (vx, vz)
    return new_object("fx_ember_" + clip, bm)


def flame_mesh(rng):
    """Tongues anchored along the blade (rest pose), skinned to the katana bone."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("fx_uv")
    uv2 = bm.loops.layers.uv.new("fx_id")
    rest = arm.data.bones["katana"]
    h, tp = Vector(rest.head_local), Vector(rest.tail_local)
    n = 11
    for i in range(n):
        f = 0.22 + 0.76 * i / (n - 1) + rng.uniform(-0.02, 0.02)
        at = h + (tp - h) * f
        size = 0.7 + 0.6 * math.sin(math.pi * f) + rng.uniform(-0.15, 0.15)
        vs = [bm.verts.new(at + Vector((1e-4 * c, 0, 0))) for c in range(4)]
        face = bm.faces.new(vs)
        for c, lp in enumerate(face.loops):
            lp[uv].uv = ((0.0, 1.0, 1.0, 0.0)[c], (0.0, 0.0, 1.0, 1.0)[c])
            lp[uv2].uv = (i + 0.5, size)
    return new_object("fx_flame", bm, parent_bone="katana")


rng = random.Random(7)
meta = json.load(open(META, encoding="utf-8"))
for clip, spec in FX.items():
    set_clip(clip)
    names = []
    if spec.get("trail"):
        names.append(trail_mesh(clip, spec["trail"]).name)
    if spec.get("burst"):
        names.append(ember_mesh(clip, spec["burst"], rng).name)
    c = meta["clips"][clip]
    c["fx"] = names
    if spec.get("flame"):
        c["flame"] = spec["flame"]
    print("FX", clip, names)
flame_mesh(rng)
set_clip("idle")
sc.frame_set(1)
json.dump(meta, open(META, "w", encoding="utf-8"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
