"""Builds the v4 Hellfire Samurai: the owner's turnaround design, simplified for pixel art, on the pilot skeleton.

    blender -b --factory-startup -P build_v4.py -- <out.blend>

Owner, 2026-12-19: v3 (the sheet's photo texture on a carved body) looked out of place; follow the old in-game sprite
instead: gritty pixel art, big readable blocks, few colours, not over-detailed (but not sloppy). So this model is
hard-surface plates only (no texture): black iron, a few glowing lava seams and cracks, glowing eyes and a burning
katana. The look comes from pixel_v4.py (and later the game shader): palette bands, grit, plate lines, outline.

Design from the sheet: a peaked helmet with tall crescent horns, a beaked mask with slit eyes, three-tier spiked
pauldrons, a V cuirass, a flame emblem at the belt, a long front tabard, a long coat torn into points at the sides and
back, spiked elbows and knees, pointed sabatons. Same frame, joints, piece names and bone tags as build_model.py
(the approved pilot rig and clips keep working): Z up, metres, facing -Y, the character's left at +X, A-pose.
Materials carry the rig's palette ids (rig.py MAT_TO_ID); their colours are only for the Blender viewport.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sam_lib as S  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/samurai_v4.blend"
rnd = random.Random(11)

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

# ------------------------------------------------------------------ materials (names = rig.py palette ids)
M = {
    "iron": S.toon("iron", "#141416", "#2a292c", "#565353"),
    "iron_plain": S.toon("iron_plain", "#141416", "#2a292c", "#565353"),
    "cloth": S.toon("cloth", "#0e0e10", "#1e1d20", "#2a292c"),
    "cape": S.toon("cape", "#0e0e10", "#1e1d20", "#3a3839"),
    "gold": S.toon("gold", "#3b1617", "#7c3d2c", "#c8923d"),
    "cord": S.toon("cord", "#291f1f", "#643026", "#7c3d2c"),
    "steel": S.toon("steel", "#b64a10", "#ff6418", "#ffbd38"),
    "ember": S.toon("e", "#000000", "#000000", "#000000", emit="#ff6418", emit_strength=2.0),
    "ember_hot": S.toon("eh", "#000000", "#000000", "#000000", emit="#ffe27a", emit_strength=2.4),
    "edge": S.toon("edge", "#000000", "#000000", "#000000", emit="#ffbd38", emit_strength=2.0),
    "crack": S.toon("crack", "#000000", "#000000", "#000000", emit="#ec5a14", emit_strength=1.6),
    "flame": S.toon("flame", "#000000", "#000000", "#000000", emit="#ec5a14", emit_strength=1.6),
}
root = bpy.data.objects.new("samurai_root", None)
S.link(root)
parts = []


def keep(ob, bone):
    ob["bone"] = bone
    parts.append(ob)
    return ob


def ell(a, rx, ry, z, bulge=0.0):
    """Point on an ellipse round the Z axis; a = 0 faces front (-Y), positive a turns toward +X."""
    return Vector((math.sin(a) * rx, -math.cos(a) * ry * (1.0 + bulge * max(0.0, math.cos(a))), z))


def mx(v):
    return Vector((-v.x, v.y, v.z))


def crack(name, f, uvs, axis, bone, r=0.014, lift=0.012):
    """A glowing lava crack on a surface: uv points through f, lifted off it away from axis(p). r 0.014 m: at
    ~47 art px per metre a crack must be about a pixel wide to survive the grid."""
    pts = []
    for u, v in uvs:
        p = f(u % 1.0, v)
        pts.append(p + (p - axis(p)).normalized() * lift)
    return keep(S.tube(name, pts, [r] * len(pts), segs=4, mat=M["crack"], smooth=False), bone)


def z_axis(p):
    return Vector((0, 0, p.z))


def spike(name, base, direction, length, r, bone, mat="iron", segs=4):
    """A pointed spike (a 4-sided cone) from base along direction."""
    d = Vector(direction).normalized()
    ob = S.cone(name, r, 0.0, length, (0, 0, 0), mat=M[mat], segs=segs)
    ob.matrix_world = Matrix.Translation(Vector(base) + d * (length / 2)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    S.apply_transform(ob)
    return keep(ob, bone)


def plate_rows(name, fn_row, rows, bone, mats=("iron", "iron_plain"), nu=6, thick=0.012):
    for r in range(rows):
        keep(S.bake(S.surface("%s_r%d" % (name, r), fn_row(r), nu, 1, mat=M[mats[r % len(mats)]], thickness=thick, smooth=False)), bone)


# ------------------------------------------------------------------ skeleton landmarks (left side), as the pilot
P = {
    "pelvis": Vector((0, 0, 0.90)), "waist": Vector((0, 0, 1.00)), "chest": Vector((0, 0, 1.20)),
    "neck": Vector((0, 0, 1.46)), "head": Vector((0, 0.0, 1.60)),
    "hip": Vector((0.12, 0.0, 0.84)), "knee": Vector((0.165, -0.015, 0.47)), "ankle": Vector((0.19, 0.02, 0.11)),
    "toe": Vector((0.19, -0.15, 0.04)),
    "sh": Vector((0.23, 0.0, 1.35)), "el": Vector((0.45, 0.0, 1.17)), "wr": Vector((0.63, -0.04, 0.98)),
}
HC = P["head"] + Vector((0, 0, 0.03))   # the head sits a little higher than the pilot's: it must clear the pauldrons

# ------------------------------------------------------------------ body under the armour (dark cloth)
names = ["pelvis", "waist", "chest", "neck", "head", "hip", "knee", "ankle", "toe", "sh", "el", "wr"]
verts = [P[n] for n in names[:5]] + [P[n] for n in ("hip", "knee", "ankle", "toe")] + [mx(P[n]) for n in ("hip", "knee", "ankle", "toe")] \
    + [P[n] for n in ("sh", "el", "wr")] + [mx(P[n]) for n in ("sh", "el", "wr")]
edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (11, 12),
         (2, 13), (13, 14), (14, 15), (2, 16), (16, 17), (17, 18)]
radii = [(0.16, 0.13), (0.15, 0.12), (0.17, 0.125), (0.065, 0.065), (0.10, 0.11),
         (0.135, 0.135), (0.12, 0.115), (0.09, 0.09), (0.05, 0.04)]
radii = radii[:5] + radii[5:9] + radii[5:9] + [(0.085, 0.085), (0.072, 0.072), (0.05, 0.048)] * 2
keep(S.skin_body("body", verts, edges, radii, root=0, mat=M["cloth"]), "body")

# ------------------------------------------------------------------ do (cuirass): V-shaped, keel down the front
DO_TOP, DO_H = 1.42, 0.44


def do_fn(u, v):
    a = u * 2 * math.pi
    z = DO_TOP - v * DO_H
    prof = [(0.0, 0.226, 0.152), (0.25, 0.262, 0.174), (0.62, 0.208, 0.152), (1.0, 0.170, 0.136)]   # broad chest, narrow waist
    for (v0, rx0, ry0), (v1, rx1, ry1) in zip(prof, prof[1:]):
        if v0 <= v <= v1:
            t = (v - v0) / (v1 - v0)
            p = ell(a, rx0 + (rx1 - rx0) * t, ry0 + (ry1 - ry0) * t, z, 0.10)
            break
    aw = a if a <= math.pi else a - 2 * math.pi
    p.y -= 0.05 * max(0.0, 1 - abs(aw) / 0.55) * (1 - 0.45 * v)
    return p


def on_do(u, v, out=0.012):
    p = do_fn(u, v)
    return p + Vector((p.x, p.y, 0)).normalized() * out


keep(S.bake(S.surface("do_chest", do_fn, 12, 4, closed_u=True, mat=M["iron"], thickness=0.013, smooth=False)), "chest")
# the sheet's lava swirls, reduced to a few strong strokes: a V under the collar and a split on each side
crack("crack_chest_v_l", do_fn, [(0.0, 0.40), (0.035, 0.30), (0.08, 0.22), (0.11, 0.17)], z_axis, "chest")
crack("crack_chest_v_r", do_fn, [(0.0, 0.40), (-0.035, 0.30), (-0.08, 0.22), (-0.11, 0.17)], z_axis, "chest")
crack("crack_chest_l", do_fn, [(0.12, 0.50), (0.15, 0.60), (0.13, 0.70)], z_axis, "chest")
crack("crack_chest_r", do_fn, [(-0.12, 0.50), (-0.15, 0.60), (-0.13, 0.70)], z_axis, "chest")
crack("crack_back", do_fn, [(0.5, 0.05), (0.49, 0.25), (0.52, 0.42), (0.5, 0.60)], z_axis, "chest")
# waist rings: the horizontal plate lines the old sprite has above the belt
for k in range(2):
    v = 0.70 + k * 0.13
    keep(S.tube("do_ring%d" % k, [on_do(i / 16, v, 0.008) for i in range(17)], [0.012] * 17, segs=4, mat=M["iron_plain"], smooth=False), "spine")
# a lava spot on the sternum (the old sprite's chest core, smaller)
cc = do_fn(0.0, 0.42)
keep(S.kite("crest_core", cc + Vector((0, -0.012, 0)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.032, 0.05, 0.05, 0.014, 0.008, mat=M["ember_hot"]), "chest")

# ------------------------------------------------------------------ obi (belt) and its flame emblem
keep(S.tube("obi", [on_do(i / 16, 1.0, 0.014) for i in range(17)], [0.03] * 17, segs=4, mat=M["cloth"], caps=False, smooth=False), "spine")


def flat_shape(name, outline, center, right, up, out, thick, mat, bone):
    """A flat plate from a 2D outline [(x, y)] in the right/up plane at center, thickness along -out."""
    c, r, u, o = Vector(center), Vector(right).normalized(), Vector(up).normalized(), Vector(out).normalized()
    bm = bmesh.new()
    vs = [bm.verts.new(c + r * x + u * y) for x, y in outline]
    f = bm.faces.new(vs)
    bmesh.ops.solidify(bm, geom=[f], thickness=thick)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return keep(S.mesh_object(name, bm, M[mat], False), bone)


FLAME = [(0, -0.05), (0.05, -0.02), (0.065, 0.03), (0.035, 0.015), (0.03, 0.06), (0.012, 0.035), (0.0, 0.085),
         (-0.012, 0.035), (-0.03, 0.06), (-0.035, 0.015), (-0.065, 0.03), (-0.05, -0.02)]
ob_c = on_do(0.0, 0.97, 0.03)
flat_shape("belt_emblem", FLAME, ob_c, (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.012, "ember", "spine")
flat_shape("belt_emblem_core", [(x * 0.45, y * 0.45 - 0.005) for x, y in FLAME], ob_c + Vector((0, -0.008, 0)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.006, "ember_hot", "spine")

# ------------------------------------------------------------------ kusazuri (tassets): 5 panels x 3 rows
for p, ang in enumerate((0, 58, -58, 125, -125)):
    a0 = math.radians(ang)
    span = 0.62 if p == 0 else 0.56

    def krow(r, a0=a0, span=span):
        ztop = 0.975 - r * 0.085

        def f(u, v):
            a = a0 + (u - 0.5) * span
            rr = 0.195 + r * 0.04 + v * 0.04
            return ell(a, rr, rr * 0.82, ztop - v * 0.10)
        return f
    bone = "pelvis" if p == 0 else ("thigh.L" if ang == 58 else "thigh.R" if ang == -58 else "pelvis")
    plate_rows("kusazuri%d" % p, krow, 3, bone)
    if p in (1, 2):
        crack("kusazuri%d_crack" % p, krow(1), [(0.35, 0.3), (0.5, 0.85)], z_axis, bone)


# ------------------------------------------------------------------ the long coat: torn into points
def coat_panel(name, a0, a1, z_top, hem, flare, r_top, bone, mat="cape", seed=0, nu=10, nv=6, cracks=()):
    """A skirt panel round the legs from angle a0 to a1 (radians, 0 = front), hanging from z_top to hem(u).
    hem is a list of hem heights at nu + 1 columns: low values are the points, high ones the notches."""
    def f(u, v):
        a = a0 + (a1 - a0) * u
        i = u * nu
        j = min(nu - 1, int(i))
        t = i - j
        zb = hem[j] + (hem[j + 1] - hem[j]) * t
        z = z_top - v * (z_top - zb)
        rr = r_top + flare * v
        return ell(a, rr, rr * 0.86, z)
    ob = keep(S.bake(S.surface(name, f, nu, nv, mat=M[mat], thickness=0.009, smooth=False)), bone)
    for k, uvs in enumerate(cracks):
        crack("%s_crack%d" % (name, k), f, uvs, z_axis, bone)
    return ob


def hem_points(n, low, high, seed, jitter=0.05):
    rr = random.Random(seed)
    return [(low - rr.random() * jitter) if i % 2 == 1 else (high + rr.random() * jitter * 0.5) for i in range(n + 1)]


# front flaps (each side of the tabard), sides, back: the sheet's hem sits about knee height at the front and lower behind
for sx, side, seed in ((1, "L", 21), (-1, "R", 23)):
    a0, a1 = (math.radians(14), math.radians(78)) if sx > 0 else (math.radians(-78), math.radians(-14))
    coat_panel("kusazuri_coat_front_%s" % side, a0, a1, 0.76, hem_points(6, 0.58, 0.68, seed), 0.06, 0.30,
               "thigh." + side, nu=6, cracks=([(0.45, 0.5), (0.4, 0.85)],))
    b0, b1 = (math.radians(80), math.radians(140)) if sx > 0 else (math.radians(-140), math.radians(-80))
    coat_panel("sash_%d" % sx, b0, b1, 0.80, hem_points(8, 0.42, 0.58, seed + 1), 0.08, 0.30, "pelvis", nu=8,
               cracks=([(0.6, 0.62), (0.54, 0.88)],))
coat_panel("cape", math.radians(138), math.radians(222), 0.86, hem_points(10, 0.24, 0.42, 31), 0.10, 0.27, "chest", nu=10,
           cracks=([(0.38, 0.65), (0.33, 0.9)], [(0.62, 0.62), (0.68, 0.86)]))


# front tabard: a long narrow panel to a point near the ankles
def tabard_fn(u, v):
    w = 0.115 - 0.035 * v
    z = 0.95 - v * 0.78
    tip = 0.10 * max(0.0, (v - 0.86) / 0.14) * (1 - abs(2 * u - 1))   # the point
    return Vector(((u - 0.5) * w * (1 - 0.9 * max(0.0, (v - 0.86) / 0.14)), -0.215 - 0.06 * v - 0.03 * math.sin(v * math.pi), z - tip))


keep(S.bake(S.surface("tabard", tabard_fn, 2, 8, mat=M["cape"], thickness=0.01, smooth=False)), "pelvis")
crack("tabard_sigil", tabard_fn, [(0.5, 0.22), (0.5, 0.34)], lambda p: Vector((0, 0, p.z)), "pelvis", lift=-0.014)

# ------------------------------------------------------------------ sode (shoulder guards): 3 tiers with spikes
def sode_rows(r):
    def f(u, v):
        a = (u - 0.5) * 0.95
        rr = 0.17 + r * 0.04 + v * 0.03   # each tier stands out from the one above: the tiers read at 85 px
        return Vector((math.cos(a) * rr, math.sin(a) * rr * 1.05, -r * 0.08 - v * 0.09))
    return f


before = len(parts)
plate_rows("pauldron_L", sode_rows, 3, "upper_arm.L", thick=0.014)
for r in range(2):   # lava glowing between the tiers
    f = sode_rows(r)
    keep(S.tube("pauldron_L_seam%d" % r, [f(u / 6, 0.96) + Vector((0.016, 0, 0)) for u in range(1, 6)], [0.012] * 5, segs=4, mat=M["crack"], smooth=False), "clavicle.L")
for r, us, ln in ((0, (0.2, 0.5, 0.8), 0.075), (1, (0.35, 0.75), 0.055), (2, (0.55,), 0.05)):
    f = sode_rows(r)
    for k, u in enumerate(us):
        b = f(u, 0.15)
        out = Vector((b.x, b.y, 0)).normalized()
        spike("pauldron_L_spike%d%d" % (r, k), b, out * 0.55 + Vector((0, 0, 1.0)), ln, 0.022, "clavicle.L")
for ob in parts[before:]:
    # modelled hanging as in the battle stance and bound to the clavicle: a plate on the arm would swing off the
    # torso when the arm comes down from the A-pose
    ob.matrix_world = Matrix.Translation(Vector((0.15, 0.0, 1.45))) @ Matrix.Rotation(math.radians(-12), 4, 'Y') @ ob.matrix_world
    S.apply_transform(ob)
for ob in list(parts[before:]):
    keep(S.mirror_x(ob, ob.name.replace("_L", "_R")), "clavicle.R")


# ------------------------------------------------------------------ arms: kote, spiked elbows, gauntlets
def arm(side, el, wr):
    d = (wr - el).normalized()
    keep(S.tube("kote_" + side, [el + d * 0.03, el + d * 0.12, wr - d * 0.01], [0.072, 0.068, 0.05], segs=5, mat=M["iron"], smooth=False, spin=0.52), "forearm." + side)
    c = el.lerp(wr, 0.55)
    keep(S.tube("kote_band_" + side, [c - d * 0.012, c + d * 0.012], [0.074, 0.072], segs=5, mat=M["iron_plain"], smooth=False, spin=0.52), "forearm." + side)
    keep(S.tube("kote_seam_" + side, [wr - d * 0.035, wr - d * 0.02], [0.06, 0.058], segs=5, mat=M["crack"], smooth=False, spin=0.52), "forearm." + side)
    side_v = d.cross(Vector((0, -1, 0))).normalized()
    up_v = d.cross(side_v).normalized()
    if up_v.z < 0:
        up_v = -up_v
    spike("elbow_spike_" + side, el + d * 0.03 + up_v * 0.05, up_v * 0.7 - d * 0.6, 0.09, 0.025, "forearm." + side)
    spike("elbow_spike2_" + side, el + d * 0.10 + up_v * 0.055, up_v * 0.8 - d * 0.3, 0.06, 0.02, "forearm." + side)
    hc = wr + d * 0.07
    keep(S.tube("hand_" + side, [wr + d * 0.005, hc, wr + d * 0.13], [0.054, 0.06, 0.042], segs=5, mat=M["iron_plain"], smooth=False, spin=0.52), "hand." + side)
    out_v = d.cross(side_v).normalized()
    if out_v.y < 0:
        out_v = -out_v
    keep(S.kite("tekko_" + side, hc + out_v * 0.05, side_v, -d, out_v, 0.045, 0.085, 0.05, 0.022, 0.01, mat=M["iron"]), "hand." + side)
    return hc


hand_L = arm("L", P["el"], P["wr"])
hand_R = arm("R", mx(P["el"]), mx(P["wr"]))

# ------------------------------------------------------------------ legs: suneate, spiked knees, pointed sabatons
for side, sx in (("L", 1), ("R", -1)):
    kn, an = Vector((P["knee"].x * sx, P["knee"].y, P["knee"].z)), Vector((P["ankle"].x * sx, P["ankle"].y, P["ankle"].z))

    def sfn(u, v, kn=kn, an=an):
        a = math.radians(-110 + u * 220)
        c = an.lerp(kn, 0.1 + v * 0.78)
        r = 0.084 + v * 0.024 + 0.032 * max(0.0, 1 - abs(2 * u - 1) / 0.34)
        return c + Vector((math.sin(a) * r, -math.cos(a) * r * 1.05, 0.0))
    keep(S.bake(S.surface("suneate_" + side, sfn, 6, 3, mat=M["iron"], thickness=0.01, smooth=False)), "shin." + side)
    crack("suneate_crack_" + side, sfn, [(0.40, 0.15), (0.55, 0.40), (0.46, 0.64), (0.56, 0.86)], lambda p, kn=kn: Vector((kn.x, kn.y, p.z)), "shin." + side)
    keep(S.kite("knee_" + side, kn + Vector((0, -0.10, 0.03)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.08, 0.11, 0.08, 0.045, 0.02, mat=M["iron"]), "shin." + side)
    spike("knee_spike_" + side, kn + Vector((0, -0.13, 0.08)), (0, -0.45, 1.0), 0.10, 0.026, "shin." + side)
    for k, z in enumerate((0.30, 0.20)):   # small spikes down the outer shin, as the sheet's greaves
        spike("shin_spike_%s%d" % (side, k), an.lerp(kn, (z - an.z) / (kn.z - an.z)) + Vector((sx * 0.10, 0.0, 0)), (sx * 1.0, 0.2, 0.6), 0.05, 0.016, "shin." + side)
    ax = P["ankle"].x * sx
    foot = [(ax - 0.065, 0.08), (ax + 0.065, 0.08), (ax + 0.07, -0.09), (ax + 0.012, -0.235), (ax - 0.012, -0.235), (ax - 0.07, -0.09)]
    keep(S.prism("sabaton_" + side, foot, lambda x, y: 0.15 if y > 0.0 else max(0.035, 0.15 + y * 0.50), mat=M["iron_plain"]), "foot." + side)
    keep(S.prism("sole_" + side, [(x * 1.04 + ax * -0.04, y * 1.03) for x, y in foot], lambda x, y: 0.018, mat=M["cloth"]), "foot." + side)
    keep(S.tube("sabaton_seam_" + side, [Vector((ax - 0.05, -0.06, 0.112)), Vector((ax, -0.10, 0.098)), Vector((ax + 0.05, -0.06, 0.112))], [0.012] * 3, segs=4, mat=M["crack"], smooth=False), "foot." + side)


# ------------------------------------------------------------------ kabuto: a faceted, peaked helmet
def hachi(u, v):
    th = u * 2 * math.pi
    s = v ** 0.75
    rx, ry, rz = 0.158, 0.17, 0.19
    peak_fwd = 0.03 * (1 - v)   # the peak leans forward a little
    return HC + Vector((math.sin(th) * rx * s, -math.cos(th) * ry * s - peak_fwd, rz * (1 - v) ** 1.15))


keep(S.bake(S.surface("kabuto_hachi", hachi, 8, 4, closed_u=True, mat=M["iron"], thickness=0.008, smooth=False)), "head")
# a ridge from the peak down the front and the back
for name, us in (("kabuto_ridge_f", 0.0), ("kabuto_ridge_b", 0.5)):
    keep(S.tube(name, [hachi(us, v) + (hachi(us, v) - HC).normalized() * 0.01 for v in (0.02, 0.35, 0.7, 0.95)], [0.013, 0.012, 0.011, 0.01], segs=4, mat=M["iron_plain"], smooth=False), "head")


def brim(u, v):
    a = (u - 0.5) * 2.2
    reach = 0.05 + 0.03 * max(0.0, 1 - abs(2 * u - 1) / 0.40)   # pointed at the front, short: the eyes must show
    return HC + Vector((math.sin(a) * (0.165 + v * reach), -math.cos(a) * (0.175 + v * (reach + 0.01)), -0.012 - v * 0.04))


keep(S.bake(S.surface("kabuto_brim", brim, 6, 1, mat=M["iron_plain"], thickness=0.012, smooth=False)), "head")


def shikoro(r):
    def f(u, v):
        a = math.radians(-118 + u * 236) + math.pi
        rr = 0.155 + r * 0.035 + v * 0.03
        return HC + Vector((math.sin(a) * rr, -math.cos(a) * rr * 1.02, -0.03 - r * 0.06 - v * 0.07))
    return f


plate_rows("kabuto_shikoro", shikoro, 2, "head", nu=6)
# crescent horns, tall and upright as the sheet: out from the helmet's sides, up, the points curling in
for sx in (1, -1):
    pts = [HC + Vector((sx * x, y, z)) for x, y, z in ((0.10, -0.06, 0.07), (0.165, -0.05, 0.15), (0.19, -0.02, 0.25), (0.165, 0.01, 0.33), (0.115, 0.03, 0.38))]
    keep(S.curve_tube("horn_%d" % sx, pts, [1.0, 0.85, 0.62, 0.36, 0.08], bevel=0.034, mat=M["iron"], res=3), "head")
    crack("horn_glow_%d" % sx, lambda u, v, pts=pts: pts[0].lerp(pts[1], 0.5) if u < 0.5 else pts[1].lerp(pts[2], 0.6),
          [(0.0, 0), (0.6, 0)], lambda p, sx=sx: HC + Vector((sx * 0.4, 0, 0.12)), "head", r=0.011, lift=0.004)
# a small lava flame on the brow (the old sprite's glowing crest)
FL = [(0, 0), (0.026, 0.03), (0.01, 0.045), (0.022, 0.08), (0.0, 0.11), (-0.022, 0.08), (-0.01, 0.045), (-0.026, 0.03)]
flat_shape("maedate", FL, HC + Vector((0, -0.19, 0.05)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.01, "ember", "head")


# ------------------------------------------------------------------ menpo: a dark beaked mask with slit eyes
def menpo(u, v):
    a = (u - 0.5) * math.radians(190)
    z = HC.z - 0.07 - v * 0.12
    r = 0.112 + 0.014 * math.sin(v * math.pi)
    fwd = 1.0 + 0.10 * max(0.0, math.cos(a)) * (1 - v * 0.2)
    beak = 0.02 * max(0.0, 1 - abs(a) / 0.45) * max(0.0, 1 - abs(v - 0.55) / 0.5)   # a short ridge down the middle
    return Vector((math.sin(a) * r, HC.y - math.cos(a) * r * fwd - beak, z))


keep(S.bake(S.surface("menpo", menpo, 6, 3, mat=M["iron"], thickness=0.01, smooth=False)), "head")
keep(S.box("eye_shadow", (0.20, 0.03, 0.04), loc=HC + Vector((0, -0.145, -0.078)), mat=M["cloth"]), "head")
for sx in (1, -1):   # slanted slits, the inner corners low: an angry look at 2 pixels a side
    EYE = [(-0.034, 0.014), (0.036, -0.002), (0.032, -0.02), (-0.03, -0.008)]
    flat_shape("eye_%d" % sx, [(x * sx, y) for x, y in EYE], HC + Vector((sx * 0.05, -0.178, -0.078)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.01, "ember_hot", "head")


def yodare(r):
    def f(u, v):
        a = (u - 0.5) * math.radians(170)
        rr = 0.10 + r * 0.018 + v * 0.012
        return Vector((math.sin(a) * rr, -math.cos(a) * rr * 0.95, 1.475 - r * 0.038 - v * 0.04))
    return f


plate_rows("yodare", yodare, 2, "neck", nu=5)


# ------------------------------------------------------------------ katana (no scabbard) in the right hand, burning
def katana():
    obs = []
    L_BLADE, SORI = 0.92, 0.04
    sec = [(-0.005, 0.0), (-0.004, 0.55), (0.0, 1.0), (0.004, 0.55), (0.005, 0.0)]
    bm = bmesh.new()
    rings, n = [], 20
    for i in range(n + 1):
        t = i / n
        w = 0.062 - 0.012 * t
        if t > 0.9:
            w *= max(0.02, (1 - t) / 0.1)
        z = 0.03 + t * L_BLADE
        cx = -SORI * t * t
        rings.append([bm.verts.new((cx + wf * w, th, z)) for th, wf in sec])
    for i in range(n):
        for s in range(len(sec)):
            q = (rings[i][s], rings[i][(s + 1) % len(sec)], rings[i + 1][(s + 1) % len(sec)], rings[i + 1][s])
            f = bm.faces.new(q)
            f.material_index = 1 if s in (1, 2) else 0
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new((-SORI + 0.004, 0, 0.03 + L_BLADE + 0.03))
    for s in range(len(sec)):
        bm.faces.new((rings[n][s], rings[n][(s + 1) % len(sec)], tip))
    blade = S.mesh_object("katana_blade", bm, M["steel"], False)
    blade.data.materials.append(M["edge"])
    obs.append(blade)
    obs.append(S.box("katana_habaki", (0.05, 0.014, 0.034), loc=(0.02, 0, 0.02), mat=M["gold"]))
    obs.append(S.tube("katana_tsuba", [(0.02, 0, -0.006), (0.02, 0, 0.01)], [0.052, 0.052], segs=8, mat=M["gold"], squash=(1.0, 0.8), smooth=False))
    obs.append(S.tube("katana_tsuka", [(0.02, 0, -0.008), (0.021, 0, -0.15), (0.02, 0, -0.29)], [0.021, 0.022, 0.02], segs=5, mat=M["cord"], squash=(1.0, 0.75), smooth=False))
    obs.append(S.ico("katana_kashira", 0.022, (0.02, 0, -0.295), scale=(1, 0.75, 0.6), mat=M["gold"], subdiv=1))
    return obs, L_BLADE, SORI


d = Vector((-0.06, -0.50, -0.86)).normalized()   # point down, a little forward (low guard)
view = Vector((math.sin(math.radians(45)), math.cos(math.radians(45)), 0.0))   # the battle camera (yaw 45) in model space
bx = view.cross(d).normalized()   # blade width across the view: the flat faces the camera
rot = Matrix((bx, d.cross(bx).normalized(), d)).transposed().to_4x4()
grip = Matrix.Translation(hand_R + d * 0.085)
obs, L_BLADE, SORI = katana()
for ob in obs:
    ob.matrix_world = grip @ rot @ ob.matrix_world
    S.apply_transform(ob)
    keep(ob, "katana")

# the flame on the blade: a flat sheet of tongues in the blade's plane, a little behind it, the tongues leaning up
up_w = Vector((0, 0, 1))
M_ = grip @ rot
bm = bmesh.new()
left, right = [], []
n = 12
for i in range(n + 1):
    t = i / n
    z = 0.06 + t * (L_BLADE - 0.02)
    c = M_ @ Vector((-SORI * t * t, 0, z))
    across = (M_.to_3x3() @ Vector((1, 0, 0))).normalized()
    hw = 0.03 + 0.018 * math.sin(t * math.pi) + (0.03 if i % 2 else 0.0) * (1 - 0.4 * t)
    lift = up_w * (0.045 if i % 2 else 0.0)
    left.append(c - across * hw + lift)
    right.append(c + across * hw + lift)
outline = right + list(reversed(left))
vs = [bm.verts.new(p - view * 0.012) for p in outline]
fc = bm.faces.new(vs)
bmesh.ops.triangulate(bm, faces=[fc])
fl = S.mesh_object("katana_flame", bm, M["flame"], False)
m = fl.modifiers.new("solid", 'SOLIDIFY')
m.thickness = 0.004
keep(S.bake(fl), "katana")

# ------------------------------------------------------------------ finish
for ob in parts:
    if ob.parent is None:
        ob.parent = root
    if ob.type == 'MESH' and ob.name != "body":
        for poly in ob.data.polygons:
            poly.use_smooth = False
tri = sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob in parts if ob.type == 'MESH')
print("PARTS", len(parts), "TRIS", tri)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
