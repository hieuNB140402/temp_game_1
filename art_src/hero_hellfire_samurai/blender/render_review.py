"""Review renders of the samurai model (EEVEE, orthographic, transparent background).

    blender -b <model.blend> -P render_review.py -- <out dir> [turntable] [battle] [pixel] [closeup]

turntable : 8 views round the model, 512x640
battle    : the in-battle angle (facing screen-right, turned 25 deg toward the screen), 512x640
pixel     : the same angle at game size (128x128, no anti-aliasing): about 100 px tall, 4 screen points per pixel
closeup   : head and shoulders, front 3/4, 512x512
ingame    : the pixel render at today's on-screen height and a larger one, for the in-game comparison
gif       : 24 turntable frames (15 deg apart), 384x480, for an animated review
"""
import math
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
WHAT = set(args[1:]) or {"turntable", "battle", "pixel", "closeup"}
os.makedirs(OUT, exist_ok=True)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'   # CPU: the GTX 750 has too little memory left beside the open Blender
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = False
sc.cycles.pixel_filter_type = 'BOX'
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.world = sc.world or bpy.data.worlds.new("w")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.02, 0.02, 0.025, 1)
    bg.inputs[1].default_value = 1.0

root = bpy.data.objects["samurai_root"]

sun_data = bpy.data.lights.new("key", 'SUN')
sun_data.energy = 3.0
sun = bpy.data.objects.new("key", sun_data)
sc.collection.objects.link(sun)
sun.rotation_euler = Vector((0.55, 0.65, -0.55)).to_track_quat('-Z', 'Y').to_euler()

cam_data = bpy.data.cameras.new("cam")
cam_data.type = 'ORTHO'
cam = bpy.data.objects.new("cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def aim(target, elev_deg, dist=6.0):
    e = math.radians(elev_deg)
    t = Vector(target)
    cam.location = t + Vector((0, -math.cos(e) * dist, math.sin(e) * dist))
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()


YAW = 45                      # battle view: facing screen-right, turned 45 deg toward the camera (owner, first review)
PX_ORTHO = 128 / (85 / 1.80)  # 85 px from the feet to the helmet top at 4 screen points per pixel
GROUPS = {"head": 1, "neck": 1, "chest": 2, "spine": 2, "body": 2, "pelvis": 3, "thigh.L": 4, "shin.L": 4, "foot.L": 4,
          "thigh.R": 5, "shin.R": 5, "foot.R": 5, "upper_arm.L": 6, "forearm.L": 7, "hand.L": 7,
          "upper_arm.R": 8, "forearm.R": 9, "hand.R": 9, "katana": 10}


def _flat(name, value_fn):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(em.outputs[0], out.inputs[0])
    value_fn(nt, em)
    return m


def _srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


class id_depth_materials:
    """Temporarily swap every mesh to flat emission: "id" = one grey level per body part (GROUPS), "depth" = camera distance."""

    def __init__(self, kind):
        self.kind = kind
        self.saved = {}

    def __enter__(self):
        mats = {}
        if self.kind == "depth":
            def depth(nt, em):
                cam_n = nt.nodes.new('ShaderNodeCameraData')
                mr = nt.nodes.new('ShaderNodeMapRange')
                mr.inputs[1].default_value, mr.inputs[2].default_value = 4.5, 7.5
                pw = nt.nodes.new('ShaderNodeMath')
                pw.operation = 'POWER'
                pw.inputs[1].default_value = 2.2
                nt.links.new(cam_n.outputs['View Z Depth'], mr.inputs[0])
                nt.links.new(mr.outputs[0], pw.inputs[0])
                nt.links.new(pw.outputs[0], em.inputs['Color'])
            dm = _flat("depth_pass", depth)
        for ob in sc.objects:
            if ob.type != 'MESH':
                continue
            self.saved[ob.name] = [sl.material for sl in ob.material_slots]
            if self.kind == "depth":
                m = dm
            else:
                g = GROUPS.get(ob.get("bone", ""), 11)
                if g not in mats:
                    v = _srgb_to_lin(g * 20 / 255.0)
                    mats[g] = _flat("id_%d" % g, lambda nt, em, v=v: em.inputs['Color'].__setattr__('default_value', (v, v, v, 1)))
                m = mats[g]
            for sl in ob.material_slots:
                sl.material = m
        return self

    def __exit__(self, *exc):
        for name, ms in self.saved.items():
            for sl, m in zip(sc.objects[name].material_slots, ms):
                sl.material = m


def relax_arms(angle=18.0):
    """Lower the A-pose arms (by the bone tags) so the in-game comparison stands like a fighter, not a mannequin."""
    from mathutils import Matrix
    for side, sx in (("L", 1), ("R", -1)):
        sh = Vector((0.23 * sx, 0.0, 1.35))
        hand = sc.objects.get("hand_" + side)
        before = hand.matrix_world @ (sum((Vector(c) for c in hand.bound_box), Vector()) / 8) if hand else None
        for ob in sc.objects:
            b = ob.get("bone", "")
            if b in ("upper_arm." + side, "forearm." + side, "hand." + side):
                a = math.radians(angle * (0.55 if ob.name.startswith("sode") else 1.0)) * sx
                ob.matrix_world = Matrix.Translation(sh) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation(-sh) @ ob.matrix_world
        if side == "R" and hand is not None:   # the sword moves with the hand but keeps pointing down
            bpy.context.view_layer.update()
            delta = hand.matrix_world @ (sum((Vector(c) for c in hand.bound_box), Vector()) / 8) - before
            for ob in sc.objects:
                if ob.get("bone", "") == "katana":
                    ob.matrix_world = Matrix.Translation(delta) @ ob.matrix_world


def shot(path, w, h, scale, target, elev, yaw_deg, samples=12, filt=1.2):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.cycles.filter_width = filt
    cam_data.ortho_scale = scale
    aim(target, elev)
    root.rotation_euler = (0, 0, math.radians(yaw_deg))
    bpy.context.view_layer.update()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("SHOT", path)


if "turntable" in WHAT:
    for k in range(8):
        shot(os.path.join(OUT, "turn_%d.png" % (k * 45)), 512, 640, 2.45, (0, 0, 1.03), 6, k * 45)
if "gif" in WHAT:
    os.makedirs(os.path.join(OUT, "gif"), exist_ok=True)
    for k in range(24):
        shot(os.path.join(OUT, "gif", "g_%02d.png" % k), 384, 480, 2.45, (0, 0, 1.03), 6, k * 15, samples=8)
if "battle" in WHAT:
    shot(os.path.join(OUT, "battle_hd.png"), 512, 640, 2.45, (0, 0, 1.03), 8, YAW)
if "pixel" in WHAT:
    shot(os.path.join(OUT, "battle_px_raw.png"), 128, 128, PX_ORTHO, (0.12, 0, 1.08), 8, YAW, samples=1, filt=0.01)
if "ingame" in WHAT:   # pixel renders at in-game sizes: body (feet to helmet top, 1.80 m) 70 px = today's height, 85 px = larger
    relax_arms()
    for tag in ("n",):
        args = (128, 128, PX_ORTHO, (0.12, 0, 1.08), 8, YAW)
        shot(os.path.join(OUT, "ingame_px_%s.png" % tag), *args, samples=1, filt=0.01)
        with id_depth_materials("id"):
            shot(os.path.join(OUT, "ingame_id_%s.png" % tag), *args, samples=1, filt=0.01)
        with id_depth_materials("depth"):
            shot(os.path.join(OUT, "ingame_depth_%s.png" % tag), *args, samples=1, filt=0.01)
if "closeup" in WHAT:
    shot(os.path.join(OUT, "closeup.png"), 512, 512, 0.85, (0, 0, 1.62), 6, 30)
