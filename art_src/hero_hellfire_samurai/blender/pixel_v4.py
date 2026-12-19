"""v4 pixel-art look: a small G-buffer of the rigged model, painted with the old in-game sprite's palette.

    blender -b <v4 anim .blend> -P pixel_v4.py -- <out dir> <yaw,yaw,...> [elevation]
    env V4_ACTION (default idle), V4_FRAMES (default 1; a comma list renders several)

One art pixel per render pixel, sampled at the pixel centre (no anti-aliasing), the steps the game shader will run:
  G-buffer: palette id ("mid"), key light N.L, view depth; plate id, grit (a 3D cell noise on the rest pose, so the
  speckle sticks to the armour when it moves), N.z.
  Iron in five tone bands at fixed N.L cuts (no shimmer between frames), lone pixels merged, a few grit speckles,
  lit top edges on plates, a dark line where a plate passes behind another, a 1-pixel warm glow round lava,
  lava and the burning blade lit by themselves (blade core hot, flame darkening outward), a 1-pixel outline.
Writes <out>/a_<action>_<frame>_<yaw>.png (art pixels) and x4_... (4 screen points per pixel).
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Euler, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
YAWS = [float(v) for v in argv[1].split(",")]
ELEV = float(argv[2]) if len(argv) > 2 else 8.0
ACTION = os.environ.get("V4_ACTION", "idle")
FRAMES = [int(v) for v in os.environ.get("V4_FRAMES", "1").split(",")]
os.makedirs(OUT, exist_ok=True)
PPM = float(os.environ.get("V4_PPM", 85 / 1.80))
W, H = int(os.environ.get("V4_W", 128)), int(os.environ.get("V4_H", 112))
ZC = float(os.environ.get("V4_ZC", "0.92"))
# the key light, fixed in the model's world: upper left and in front of the battle camera (yaw 45), as the old sprite
KEY = Vector([float(v) for v in os.environ.get("V4_KEY", "-0.64,-0.14,0.755").split(",")]).normalized()
GRIT = float(os.environ.get("V4_GRIT", "60"))      # cells across the model's rest bounding box (~3 cm cells)


def hx(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


# the old sprite's colours (read off assets/sprites/units/hero_hellfire_samurai/idle.png at its art grid)
IRON = [hx(c) for c in ("#121214", "#1c1b1e", "#29282b", "#3a3839", "#565353")]
PAL = {k: hx(v) for k, v in dict(
    OUT="#0b0d12", LINE="#0e0e11", WARM="#4a2219", WARM2="#7c3d2c",
    T0="#3b1617", T1="#7c3d2c", T2="#c8923d",            # warm trim (tsuba, habaki)
    H0="#291f1f", H1="#643026",                          # hilt wrap
    L0="#b8300e", L1="#f2520f", L2="#ffa22a", L3="#ffe27a").items()}
# fixed N.L cuts between the five iron bands (tuned once on the idle frame to the old sprite's tone shares)
CUTS = [float(v) for v in os.environ.get("V4_CUTS", "-0.06,0.24,0.41,0.67").split(",")]
EDGE = float(os.environ.get("V4_EDGE", "0.05"))   # metres of depth step that draw a line
IRON_IDS = {0: 0.0, 1: -0.08, 2: 0.0, 3: -0.30, 4: -0.16, 7: 0.1}   # id -> N.L offset (cloth and coat darker)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 1
sc.cycles.use_denoising = False
sc.cycles.filter_width = 0.01
sc.cycles.pixel_filter_type = 'BOX'
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'OPEN_EXR'
sc.render.image_settings.color_depth = '32'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'


def gbuf_material(name, channels):
    """An emission material whose RGB are three scalar sockets made by channels(nt, new) -> [r, g, b]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    new = nt.nodes.new
    o = new("ShaderNodeOutputMaterial")
    em = new("ShaderNodeEmission")
    nt.links.new(em.outputs[0], o.inputs[0])
    comb = new("ShaderNodeCombineColor")
    for i, s in enumerate(channels(nt, new)):
        nt.links.new(s, comb.inputs[i])
    nt.links.new(comb.outputs[0], em.inputs[0])
    return m


def attr_r(nt, new, name):
    a = new("ShaderNodeAttribute")
    a.attribute_name = name
    a.attribute_type = 'GEOMETRY'
    sp = new("ShaderNodeSeparateColor")
    nt.links.new(a.outputs["Color"], sp.inputs[0])
    return sp.outputs[0]


def math_node(nt, new, op, a, b=None, c=None):
    m = new("ShaderNodeMath")
    m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def pass_g(nt, new):
    geo = new("ShaderNodeNewGeometry")
    dot = new("ShaderNodeVectorMath")
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = KEY
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    camd = new("ShaderNodeCameraData")
    return [attr_r(nt, new, "mid"), math_node(nt, new, 'MULTIPLY_ADD', dot.outputs["Value"], 0.5, 0.5),
            math_node(nt, new, 'DIVIDE', camd.outputs["View Z Depth"], 10.0)]


def pass_p(nt, new):
    tc = new("ShaderNodeTexCoord")
    sc_ = new("ShaderNodeVectorMath")
    sc_.operation = 'SCALE'
    sc_.inputs["Scale"].default_value = GRIT
    nt.links.new(tc.outputs["Generated"], sc_.inputs[0])
    fl = new("ShaderNodeVectorMath")
    fl.operation = 'FLOOR'
    nt.links.new(sc_.outputs[0], fl.inputs[0])
    wn = new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = '3D'
    nt.links.new(fl.outputs[0], wn.inputs["Vector"])
    geo = new("ShaderNodeNewGeometry")
    sp = new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sp.inputs[0])
    return [attr_r(nt, new, "plate"), wn.outputs["Value"], math_node(nt, new, 'MULTIPLY_ADD', sp.outputs["Z"], 0.5, 0.5)]


MAT_G = gbuf_material("gbuf_g", pass_g)
MAT_P = gbuf_material("gbuf_p", pass_p)
MESHES = [ob for ob in bpy.data.objects if ob.type == 'MESH' and ob.visible_get()]


def use(m):
    for ob in MESHES:
        ob.data.materials.clear()
        ob.data.materials.append(m)


arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
if arm is not None and ACTION in bpy.data.actions:
    act = bpy.data.actions[ACTION]
    arm.animation_data_create()
    arm.animation_data.action = act
    if getattr(act, "slots", None):
        arm.animation_data.action_slot = act.slots[0]

cam_d = bpy.data.cameras.new("cam")
cam_d.type = 'ORTHO'
cam_d.ortho_scale = W / PPM
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
e = math.radians(ELEV)


def nb(a, dy, dx, fill):
    """The neighbour at (y + dy, x + dx) of every pixel (fill outside the image)."""
    out = np.full_like(a, fill)
    ys = slice(max(0, -dy), a.shape[0] - max(0, dy))
    yd = slice(max(0, dy), a.shape[0] - max(0, -dy))
    xs = slice(max(0, -dx), a.shape[1] - max(0, dx))
    xd = slice(max(0, dx), a.shape[1] - max(0, -dx))
    out[ys, xs] = a[yd, xd]
    return out


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def mode3(lab, keep):
    """Each pixel takes the label most of its 3x3 neighbours share (within keep): lone pixels go, clusters stay."""
    best = lab.copy()
    bestn = np.zeros(lab.shape, int)
    for v in np.unique(lab[keep]):
        m = (lab == v) & keep
        n = sum(nb(m, dy, dx, False).astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        upd = keep & (n > bestn)
        best[upd] = v
        bestn[upd] = n[upd]
    return best


def paint(g, p):
    alpha = g[..., 3] > 0.5
    pid = np.clip((g[..., 0] * 16).astype(int), 0, 15)
    ndl = g[..., 1] * 2 - 1
    dep = np.where(alpha, g[..., 2] * 10, 99.0)
    plate = np.round(p[..., 0] * 256).astype(int)
    grit = p[..., 1]
    nz = p[..., 2] * 2 - 1
    iron = alpha & np.isin(pid, list(IRON_IDS))
    lava = alpha & np.isin(pid, (9, 10, 12))
    blade = alpha & np.isin(pid, (8, 11))
    flame = alpha & (pid == 13)
    trim, hilt = alpha & (pid == 5), alpha & (pid == 6)
    out = np.zeros((H, W, 4), np.float32)
    rgb = out[..., :3]
    # iron: five bands at fixed cuts, then lone pixels merged within each plate
    off = np.zeros((H, W), np.float32)
    for i, o in IRON_IDS.items():
        off[pid == i] = o
    band = np.digitize(ndl + off, CUTS)
    band = np.where(iron, band, -1)
    band = mode3(band, iron)
    # lit top edges: the pixel above is outside or a plate farther away, and the plate faces up
    above_d, above_a = nb(dep, -1, 0, 99.0), nb(alpha, -1, 0, False)
    top = iron & (~above_a | (above_d > dep + 0.02)) & (nz > 0.15)
    band[top] = np.minimum(4, band[top] + 1)
    # grit: sparse speckles one band up or down, fixed to the armour
    band[iron & (grit > 0.84)] += 1
    band[iron & (grit < 0.08)] -= 1
    band = np.clip(band, 0, 4)
    for i in range(5):
        rgb[iron & (band == i)] = IRON[i]
    # a dark line where this pixel is behind its neighbour across a plate seam or a depth step
    line = np.zeros_like(alpha)
    for dy, dx in N4:
        nd, npl, na = nb(dep, dy, dx, 99.0), nb(plate, dy, dx, -1), nb(alpha, dy, dx, False)
        line |= alpha & na & (((npl != plate) & (dep > nd + 0.01)) | (dep - nd > EDGE))
    glowing = lava | blade | flame
    rgb[line & ~glowing & ~top] = PAL["LINE"]
    # warm glow round the lava
    near_lava = np.zeros_like(alpha)
    for dy, dx in N4:
        near_lava |= nb(lava, dy, dx, False)
    warm = iron & near_lava & ~line
    rgb[warm & (band <= 1)] = PAL["WARM"]
    rgb[warm & (band >= 2)] = PAL["WARM2"]
    # lava: hot ids bright, cracks by light
    lit = ndl > 0.15
    rgb[alpha & (pid == 9)] = PAL["L1"]
    rgb[alpha & (pid == 12) & lit] = PAL["L1"]
    rgb[alpha & (pid == 12) & ~lit] = PAL["L0"]
    rgb[alpha & (pid == 10)] = PAL["L3"]
    rgb[trim] = np.where((ndl > 0.55)[trim][:, None], PAL["T2"], np.where((ndl > 0.1)[trim][:, None], PAL["T1"], PAL["T0"]))
    rgb[hilt] = np.where(lit[hilt][:, None], PAL["H1"], PAL["H0"])
    # the burning blade: core hot, the flame round it darkening outward
    rgb[blade] = PAL["L3"]
    rgb[blade & (pid == 8) & ~lit] = PAL["L2"]
    near_blade = np.zeros_like(alpha)
    edge_out = np.zeros_like(alpha)
    for dy, dx in N4:
        near_blade |= nb(blade, dy, dx, False)
        edge_out |= ~nb(alpha, dy, dx, False)
    rgb[flame] = PAL["L1"]
    rgb[flame & near_blade] = PAL["L2"]
    rgb[flame & edge_out] = PAL["L0"]
    # outline: one pixel round the silhouette (the flame's outline is its own dark red, lighter than the iron's)
    ring = np.zeros_like(alpha)
    ring_fl = np.zeros_like(alpha)
    for dy, dx in N4:
        ring |= nb(alpha & ~flame, dy, dx, False)
        ring_fl |= nb(flame, dy, dx, False)
    ring &= ~alpha
    rgb[ring] = PAL["OUT"]
    out[..., 3] = alpha | ring
    stats = {i: float(((band == i) & iron).sum()) / max(1, iron.sum()) for i in range(5)}
    q = np.quantile((ndl + off)[iron], [0.34, 0.53, 0.76, 0.93])   # the old sprite's iron tone shares
    stats["q"] = " ".join("%.2f" % v for v in q)
    stats["lava"] = float((lava | blade | flame).sum()) / max(1, alpha.sum())
    return out, stats


def save(arr, path, up=1):
    if up > 1:
        arr = np.repeat(np.repeat(arr, up, 0), up, 1)
    h, w = arr.shape[:2]
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(arr[::-1]).ravel())
    im.filepath_raw = path
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def render(pas, mat, tag):
    use(mat)
    exr = os.path.join(OUT, "%s_%s.exr" % (pas, tag))
    sc.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(exr)
    g = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(g)
    bpy.data.images.remove(im)
    os.remove(exr)
    return g.reshape(H, W, 4)[::-1]


for fr in FRAMES:
    sc.frame_set(fr)
    for yaw in YAWS:
        a = math.radians(-yaw)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = Vector((0, 0, ZC)) + d * 6
        cam.rotation_euler = Euler((math.radians(90) - e, 0, a), 'XYZ')
        tag = "%s_%03d_%s" % (ACTION, fr, ("%03d" % int(round(yaw))) if yaw >= 0 else ("m%03d" % int(round(-yaw))))
        art, stats = paint(render("g", MAT_G, tag), render("p", MAT_P, tag))
        save(art, os.path.join(OUT, "a_%s.png" % tag))
        save(art, os.path.join(OUT, "x4_%s.png" % tag), 4)
        print("BANDS", tag, " ".join("%.2f" % stats[i] for i in range(5)), "| cuts for the old shares:", stats["q"], "| glow share %.3f" % stats["lava"])
print("PIXEL_V4", OUT)
