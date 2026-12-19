"""Builds the Hellfire Samurai model (upgraded design) and saves it as a .blend.

    blender -b --factory-startup -P build_model.py -- <out.blend>

Design (owner, 2026-12-19): black iron armour laced with crimson cords and split by glowing lava cracks, a horned
kabuto with a demon menpo and glowing eyes, long tattered sash tails and a torn half-cape, a katana with no scabbard
("Vo Vo Chi Kiem") held point-down in a low guard. Angular, flat-shaded armour (owner, first review: fewer round or
boxy blocks): a V-shaped cuirass with a keel, a peaked helmet, pointed knee guards, sabatons and gauntlets. Reads at
about 85 px tall (4 screen points per pixel). A-pose for rigging. Frame: Z up, metres, facing -Y, the character's left at +X. Each piece records the
bone it will follow in its "bone" property.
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

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/samurai_model.blend"
rnd = random.Random(7)

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

# ------------------------------------------------------------------ materials (review look)
M = {
    "iron": S.toon("iron", "#0e0d12", "#1d1c23", "#3f3b47", rim="#c9481a"),
    "iron_plain": S.toon("iron_plain", "#0e0d12", "#1d1c23", "#3f3b47", rim="#c9481a"),
    "lacing": S.toon("lacing", "#1a0608", "#3a0b0f", "#5a1218"),
    "mask": S.toon("mask", "#1d0709", "#5a1016", "#9a2230"),
    "cloth": S.toon("cloth", "#0d0507", "#22090c", "#3d1114"),
    "cape": S.toon("cape", "#140405", "#3a0b0e", "#6a1517"),
    "gold": S.toon("gold", "#6e4a14", "#c4943a", "#f3d27c"),
    "cord": S.toon("cord", "#1d0508", "#4a0d10", "#7a1818"),
    "bone": S.toon("bone", "#6c6470", "#a99f90", "#f1e7cf"),
    "steel": S.toon("steel", "#2c2d37", "#5f6170", "#b9b7c6"),
    "ember": S.toon("e", "#000000", "#000000", "#000000", emit="#ff9d45", emit_strength=2.2),
    "ember_hot": S.toon("eh", "#000000", "#000000", "#000000", emit="#ffd27c", emit_strength=2.6),
    "edge": S.toon("edge", "#000000", "#000000", "#000000", emit="#ff7a2a", emit_strength=1.4),
    "crack": S.toon("crack", "#000000", "#000000", "#000000", emit="#ff6a1c", emit_strength=1.15),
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


def crack(name, f, uvs, axis, bone, r=0.011, lift=0.015):
    """A glowing lava crack drawn on a surface: uv points through f, lifted off it away from axis(p)."""
    pts = []
    for u, v in uvs:
        p = f(u % 1.0, v)
        out = p - axis(p)
        pts.append(p + out.normalized() * lift)
    return keep(S.tube(name, pts, [r] * len(pts), segs=5, mat=M["crack"]), bone)


def z_axis(p):
    return Vector((0, 0, p.z))


# ------------------------------------------------------------------ skeleton landmarks (left side)
P = {
    "pelvis": Vector((0, 0, 0.90)), "waist": Vector((0, 0, 1.00)), "chest": Vector((0, 0, 1.20)),
    "neck": Vector((0, 0, 1.46)), "head": Vector((0, 0.0, 1.60)),
    "hip": Vector((0.12, 0.0, 0.84)), "knee": Vector((0.165, -0.015, 0.47)), "ankle": Vector((0.19, 0.02, 0.11)),
    "toe": Vector((0.19, -0.15, 0.04)),
    "sh": Vector((0.23, 0.0, 1.35)), "el": Vector((0.45, 0.0, 1.17)), "wr": Vector((0.63, -0.04, 0.98)),
}
HC = P["head"]

# ------------------------------------------------------------------ body: hakama and sleeves under the armour
names = ["pelvis", "waist", "chest", "neck", "head", "hip", "knee", "ankle", "toe", "sh", "el", "wr"]
verts = [P[n] for n in names[:5]] + [P[n] for n in ("hip", "knee", "ankle", "toe")] + [mx(P[n]) for n in ("hip", "knee", "ankle", "toe")] \
    + [P[n] for n in ("sh", "el", "wr")] + [mx(P[n]) for n in ("sh", "el", "wr")]
edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (11, 12),
         (2, 13), (13, 14), (14, 15), (2, 16), (16, 17), (17, 18)]
radii = [(0.16, 0.13), (0.15, 0.12), (0.17, 0.125), (0.065, 0.065), (0.10, 0.11),
         (0.135, 0.135), (0.12, 0.115), (0.09, 0.09), (0.05, 0.04)] * 1
radii = radii[:5] + radii[5:9] + radii[5:9] + [(0.085, 0.085), (0.072, 0.072), (0.05, 0.048)] * 2
keep(S.skin_body("body", verts, edges, radii, root=0, mat=M["cloth"]), "body")


def laced_rows(name, fn_row, rows, cords, bone, mat_plate="iron", crack_rows=(0,), nu=6):
    """Rows of lamellar plates (fn_row(row) -> surface fn(u, v)) laced with crimson cords at the given u's."""
    for r in range(rows):
        mat = M[mat_plate] if r in crack_rows else M["iron_plain"]
        keep(S.bake(S.surface("%s_r%d" % (name, r), fn_row(r), nu, 1, mat=mat, thickness=0.011, smooth=False)), bone)
    for c, u in enumerate(cords):
        pts = []
        for r in range(rows):
            f = fn_row(r)
            for v in (0.05, 0.95):
                pts.append(f(u, v))
        out = []
        for i, p in enumerate(pts):
            f = fn_row(min(rows - 1, i // 2))
            nrm = (f(min(1, u + 0.02), 0.5) - f(max(0, u - 0.02), 0.5)).cross(f(u, 0.9) - f(u, 0.1)).normalized()
            out.append(p - nrm * 0.016)
        keep(S.tube("%s_cord%d" % (name, c), out, [0.012] * len(out), segs=5, mat=M["lacing"], caps=True), bone)


# ------------------------------------------------------------------ do (cuirass)
DO_TOP, DO_H = 1.42, 0.44


def do_fn(u, v):
    a = u * 2 * math.pi
    z = DO_TOP - v * DO_H
    prof = [(0.0, 0.222, 0.15), (0.25, 0.258, 0.172), (0.62, 0.212, 0.155), (1.0, 0.172, 0.138)]   # broad chest, narrow waist
    for (v0, rx0, ry0), (v1, rx1, ry1) in zip(prof, prof[1:]):
        if v0 <= v <= v1:
            t = (v - v0) / (v1 - v0)
            p = ell(a, rx0 + (rx1 - rx0) * t, ry0 + (ry1 - ry0) * t, z, 0.10)
            break
    aw = a if a <= math.pi else a - 2 * math.pi
    p.y -= 0.045 * max(0.0, 1 - abs(aw) / 0.55) * (1 - 0.45 * v)   # keel down the front
    return p


def on_do(u, v, out=0.012):
    p = do_fn(u, v)
    return p + Vector((p.x, p.y, 0)).normalized() * out


keep(S.bake(S.surface("do_chest", do_fn, 16, 6, closed_u=True, mat=M["iron"], thickness=0.013, smooth=False)), "chest")
crack("crack_chest_a", do_fn, [(0.03, 0.42), (0.05, 0.34), (0.04, 0.27), (0.08, 0.20), (0.10, 0.12), (0.13, 0.05)], z_axis, "chest")
crack("crack_chest_b", do_fn, [(0.08, 0.20), (0.115, 0.245), (0.15, 0.22)], z_axis, "chest")
crack("crack_chest_c", do_fn, [(-0.02, 0.52), (-0.05, 0.58), (-0.04, 0.64), (-0.085, 0.70)], z_axis, "chest")
crack("crack_chest_d", do_fn, [(-0.05, 0.10), (-0.085, 0.18), (-0.12, 0.25)], z_axis, "chest")
keep(S.tube("do_trim", [on_do((i / 16 - 0.5) * 0.36 % 1.0, 0.0, 0.006) for i in range(17)], [0.012] * 17, segs=4, mat=M["gold"], smooth=False), "chest")
for k in range(2):
    v = 0.66 + k * 0.14
    keep(S.tube("do_lace%d" % k, [on_do((i / 20 - 0.5) * 0.40 % 1.0, v, 0.01) for i in range(21)], [0.011] * 21, segs=5, mat=M["lacing"]), "spine")
# chest crest: an ember diamond on the keel, in a gold frame
cc = do_fn(0.0, 0.42)
keep(S.kite("crest_frame", cc + Vector((0, -0.006, 0)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.05, 0.085, 0.075, 0.018, 0.01, mat=M["gold"]), "chest")
keep(S.kite("crest_core", cc + Vector((0, -0.016, 0)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.03, 0.06, 0.05, 0.014, 0.008, mat=M["ember_hot"]), "chest")
# obi + knot at the back
keep(S.tube("obi", [on_do(i / 24, 1.0, 0.012) for i in range(25)], [0.026] * 25, segs=6, mat=M["cord"], caps=False), "spine")
keep(S.ico("obi_knot", 0.05, (0.0, 0.165, 0.99), scale=(1.4, 0.8, 0.9), mat=M["cord"]), "spine")

# ------------------------------------------------------------------ kusazuri (tassets): 5 panels x 4 rows, flaring
for p, ang in enumerate((0, 58, -58, 125, -125)):
    a0 = math.radians(ang)
    span = 0.62 if p == 0 else 0.56

    def krow(r, a0=a0, span=span):
        ztop = 0.975 - r * 0.083
        r0 = 0.19 + r * 0.038

        def f(u, v):
            a = a0 + (u - 0.5) * span
            rr = r0 + v * 0.04
            dip = 0.025 * (1 - abs(2 * u - 1)) * v * (r == 3)   # the lowest row ends in a point
            return ell(a, rr, rr * 0.82, ztop - v * 0.10 - dip)
        return f
    bone = "pelvis" if p == 0 else ("thigh.L" if ang == 58 else "thigh.R" if ang == -58 else "pelvis")
    laced_rows("kusazuri%d" % p, krow, 4, (0.3, 0.7), bone)
    if p in (0, 2):
        crack("kusazuri%d_crack" % p, krow(0), [(0.15, 0.2), (0.32, 0.8), (0.48, 0.5), (0.62, 0.95)], z_axis, bone, lift=0.014)

# ------------------------------------------------------------------ sode (shoulder guards): 5 laced rows, tilted out
def sode_rows(r):
    def f(u, v):
        a = (u - 0.5) * 1.15
        rr = 0.19 + r * 0.02 + v * 0.02
        return Vector((math.cos(a) * rr, math.sin(a) * rr * 1.05, -r * 0.074 - v * 0.084))
    return f


before = len(parts)
laced_rows("sode_L", sode_rows, 5, (0.3, 0.7), "upper_arm.L", crack_rows=(0, 1))
keep(S.tube("sode_L_trim", [sode_rows(0)(u / 6, 0.0) for u in range(7)], [0.011] * 7, segs=4, mat=M["gold"], smooth=False), "upper_arm.L")
crack("sode_L_crack0", sode_rows(0), [(0.15, 0.2), (0.3, 0.75), (0.42, 0.45), (0.58, 0.85)], z_axis, "upper_arm.L", lift=0.014)
crack("sode_L_crack1", sode_rows(1), [(0.6, 0.1), (0.7, 0.7), (0.86, 0.5)], z_axis, "upper_arm.L", lift=0.014)
for ob in parts[before:]:
    ob.matrix_world = Matrix.Translation(Vector((0.14, 0.0, 1.46))) @ Matrix.Rotation(math.radians(-30), 4, 'Y') @ ob.matrix_world
    S.apply_transform(ob)
for ob in list(parts[before:]):
    keep(S.mirror_x(ob, ob.name.replace("_L", "_R")), "upper_arm.R")

# ------------------------------------------------------------------ arms: kote + gauntlets
def arm(side, el, wr):
    d = (wr - el).normalized()
    keep(S.tube("kote_" + side, [el + d * 0.03, el + d * 0.12, wr - d * 0.01], [0.07, 0.066, 0.05], segs=6, mat=M["iron"], smooth=False, spin=0.52), "forearm." + side)
    c = el.lerp(wr, 0.5)
    keep(S.tube("kote_band_" + side, [c - d * 0.012, c + d * 0.012], [0.071, 0.069], segs=6, mat=M["gold"], smooth=False, spin=0.52), "forearm." + side)
    hc = wr + d * 0.07
    keep(S.tube("hand_" + side, [wr + d * 0.005, hc, wr + d * 0.13], [0.052, 0.058, 0.04], segs=6, mat=M["iron_plain"], smooth=False, spin=0.52), "hand." + side)
    side_v = d.cross(Vector((0, -1, 0))).normalized()
    out_v = d.cross(side_v).normalized()
    if out_v.y < 0:
        out_v = -out_v   # the back of the hand faces +Y (behind) in the A-pose
    keep(S.kite("tekko_" + side, hc + out_v * 0.05, side_v, -d, out_v, 0.045, 0.085, 0.05, 0.02, 0.01, mat=M["mask"]), "hand." + side)
    return hc


hand_L = arm("L", P["el"], P["wr"])
hand_R = arm("R", mx(P["el"]), mx(P["wr"]))

# ------------------------------------------------------------------ legs: suneate, knee guards, armoured boots
for side, sx in (("L", 1), ("R", -1)):
    kn, an = Vector((P["knee"].x * sx, P["knee"].y, P["knee"].z)), Vector((P["ankle"].x * sx, P["ankle"].y, P["ankle"].z))

    def sfn(u, v, kn=kn, an=an):
        a = math.radians(-110 + u * 220)
        c = an.lerp(kn, 0.1 + v * 0.78)
        r = 0.082 + v * 0.022 + 0.03 * max(0.0, 1 - abs(2 * u - 1) / 0.34)   # tapers to the ankle, keel in front
        return c + Vector((math.sin(a) * r, -math.cos(a) * r * 1.05, 0.0))
    keep(S.bake(S.surface("suneate_" + side, sfn, 6, 3, mat=M["iron"], thickness=0.009, smooth=False)), "shin." + side)
    crack("suneate_crack_" + side, sfn, [(0.42, 0.15), (0.55, 0.42), (0.47, 0.66), (0.56, 0.86)], lambda p, kn=kn: Vector((kn.x, kn.y, p.z)), "shin." + side, lift=0.013)
    for k in (0,):
        a = math.radians(k * 40)
        p0 = an.lerp(kn, 0.14) + Vector((math.sin(a) * 0.112, -math.cos(a) * 0.118, 0))
        p1 = an.lerp(kn, 0.84) + Vector((math.sin(a) * 0.104, -math.cos(a) * 0.110, 0))
        keep(S.tube("suneate_rib_%s%d" % (side, k), [p0, p1], [0.008, 0.008], segs=5, mat=M["gold"]), "shin." + side)
    keep(S.kite("knee_" + side, kn + Vector((0, -0.10, 0.03)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.075, 0.1, 0.075, 0.04, 0.02, mat=M["iron"]), "shin." + side)
    ax = P["ankle"].x * sx
    foot = [(ax - 0.065, 0.08), (ax + 0.065, 0.08), (ax + 0.07, -0.09), (ax + 0.02, -0.215), (ax - 0.02, -0.215), (ax - 0.07, -0.09)]
    keep(S.prism("sabaton_" + side, foot, lambda x, y: 0.15 if y > 0.0 else max(0.04, 0.15 + y * 0.48), mat=M["iron_plain"]), "foot." + side)
    keep(S.prism("sole_" + side, [(x * 1.04 + ax * -0.04, y * 1.03) for x, y in foot], lambda x, y: 0.018, mat=M["cord"]), "foot." + side)

# ------------------------------------------------------------------ kabuto
def hachi(u, v):
    th = u * 2 * math.pi
    ph = v * math.radians(96)
    rx, ry, rz = 0.155, 0.168, 0.17
    return HC + Vector((math.sin(ph) * math.sin(th) * rx, -math.sin(ph) * math.cos(th) * ry, max(0.0, math.cos(ph)) ** 0.8 * rz))


keep(S.bake(S.surface("kabuto_hachi", hachi, 16, 5, closed_u=True, mat=M["iron"], thickness=0.007, smooth=False)), "head")
crack("crack_hachi_a", hachi, [(0.07, 0.38), (0.095, 0.52), (0.075, 0.64), (0.105, 0.80)], lambda p: HC, "head", lift=0.012)
crack("crack_hachi_b", hachi, [(0.86, 0.32), (0.835, 0.47), (0.865, 0.62), (0.845, 0.78)], lambda p: HC, "head", lift=0.012)
keep(S.cone("kabuto_tehen", 0.03, 0.0, 0.05, HC + Vector((0, 0, 0.185)), mat=M["gold"], segs=6), "head")


def brim(u, v):
    a = (u - 0.5) * 2.2
    reach = 0.075 + 0.05 * max(0.0, 1 - abs(2 * u - 1) / 0.45)   # pointed at the front
    return HC + Vector((math.sin(a) * (0.165 + v * reach), -math.cos(a) * (0.175 + v * (reach + 0.01)), -0.012 - v * 0.035))


keep(S.bake(S.surface("kabuto_brim", brim, 8, 1, mat=M["iron_plain"], thickness=0.01, smooth=False)), "head")
keep(S.tube("kabuto_brim_edge", [brim(i / 8, 1.0) + Vector((0, 0, 0.004)) for i in range(9)], [0.008] * 9, segs=4, mat=M["gold"], smooth=False), "head")


def shikoro(r):
    def f(u, v):
        a = math.radians(-118 + u * 236) + math.pi
        rr = 0.16 + r * 0.048 + v * 0.048
        return HC + Vector((math.sin(a) * rr, -math.cos(a) * rr * 1.02, -0.03 - r * 0.055 - v * 0.065))
    return f


laced_rows("kabuto_shikoro", shikoro, 4, (0.2, 0.5, 0.8), "head", crack_rows=(0,))
for sx in (1, -1):
    def ffn(u, v, sx=sx):
        return HC + Vector((sx * (0.15 + u * 0.10), -0.10 + u * 0.04, -0.02 - v * 0.11 + u * 0.05))
    keep(S.bake(S.surface("kabuto_fuki_%d" % sx, ffn, 3, 3, mat=M["mask"], thickness=0.01)), "head")
    keep(S.tube("kabuto_fuki_edge_%d" % sx, [ffn(u / 3, 0.0) for u in range(4)], [0.007] * 4, segs=4, mat=M["gold"]), "head")
# kuwagata horns: thick crescents sweeping up and out
for sx in (1, -1):
    pts = [HC + Vector((sx * x, y, z)) for x, y, z in ((0.035, -0.16, 0.06), (0.09, -0.19, 0.13), (0.165, -0.18, 0.25), (0.215, -0.13, 0.36), (0.205, -0.07, 0.45))]
    keep(S.curve_tube("horn_%d" % sx, pts, [1.0, 0.9, 0.66, 0.4, 0.1], bevel=0.032, mat=M["iron"]), "head")
keep(S.box("horn_base", (0.13, 0.025, 0.05), loc=HC + Vector((0, -0.165, 0.055)), mat=M["gold"], bevel=0.01), "head")
flame = [(0, 0), (0.034, 0.035), (0.014, 0.055), (0.036, 0.10), (0.0, 0.145), (-0.036, 0.10), (-0.014, 0.055), (-0.034, 0.035)]
bm = bmesh.new()
vs = [bm.verts.new(HC + Vector((x, -0.176, 0.065 + z))) for x, z in flame]
bm.faces.new(vs)
fl = S.mesh_object("maedate", bm, M["ember"], False)
m = fl.modifiers.new("solid", 'SOLIDIFY')
m.thickness = 0.01
keep(S.bake(fl), "head")

# ------------------------------------------------------------------ menpo (demon mask), eyes, throat guard
def menpo(u, v):
    a = (u - 0.5) * math.radians(196)
    z = HC.z - 0.082 - v * 0.115
    r = 0.112 + 0.012 * math.sin(v * math.pi) + 0.022 * abs(math.sin(a)) * max(0.0, 1 - abs(v - 0.4) / 0.3)   # cheekbones
    fwd = 1.0 + 0.22 * max(0.0, math.cos(a)) * (1 - v * 0.3)
    nose = 0.03 * max(0.0, 1 - abs(a) / 0.32) * max(0.0, 1 - abs(v - 0.12) / 0.22)
    jaw = 0.02 * max(0.0, math.cos(a)) * max(0.0, (v - 0.6) / 0.4)
    return Vector((math.sin(a) * r, HC.y - math.cos(a) * r * fwd - nose - jaw, z))


keep(S.bake(S.surface("menpo", menpo, 10, 5, mat=M["mask"], thickness=0.008, smooth=False)), "head")
for sx in (1, -1):
    keep(S.ico("eye_%d" % sx, 0.036, HC + Vector((sx * 0.056, -0.15, -0.066)), scale=(1.25, 0.35, 0.48), mat=M["ember_hot"], subdiv=1), "head")
keep(S.box("eye_shadow", (0.20, 0.03, 0.03), loc=HC + Vector((0, -0.135, -0.066)), mat=M["cloth"]), "head")
keep(S.box("mouth", (0.11, 0.014, 0.03), loc=HC + Vector((0, -0.168, -0.15)), mat=M["ember"]), "head")
for k in range(4):
    x = (k - 1.5) * 0.024
    keep(S.cone("fang_%d" % k, 0.011, 0.0, 0.034 if k in (0, 3) else 0.022, HC + Vector((x, -0.174, -0.13)), mat=M["bone"], segs=5, rot=(math.pi, 0, 0)), "head")


def yodare(r):
    def f(u, v):
        a = (u - 0.5) * math.radians(170)
        rr = 0.10 + r * 0.016 + v * 0.012
        return Vector((math.sin(a) * rr, -math.cos(a) * rr * 0.95, 1.475 - r * 0.036 - v * 0.04))
    return f


laced_rows("yodare", yodare, 3, (0.3, 0.7), "neck", crack_rows=(), nu=5)

# ------------------------------------------------------------------ sash tails + torn half-cape
def ragged(name, path, width, n_len, tear, mat, bone, seed):
    rr = random.Random(seed)
    cut = [1.0 - rr.random() * tear for _ in range(5)]

    def fn(u, v):
        c = cut[min(4, int(u * 4.999))]
        f = v if v <= 0.6 else 0.6 + (v - 0.6) * c   # monotonic: no folds
        i = min(len(path) - 2, int(f * (len(path) - 1)))
        t = f * (len(path) - 1) - i
        return path[i].lerp(path[i + 1], t) + Vector(((u - 0.5) * width, 0, 0))
    return keep(S.bake(S.surface(name, fn, 4, n_len, mat=mat, thickness=0.005)), bone)


for sx, seed in ((1, 3), (-1, 5)):
    path = [Vector((sx * x, y, z)) for x, y, z in ((0.045, 0.2, 0.99), (0.07, 0.27, 0.80), (0.095, 0.35, 0.58), (0.12, 0.43, 0.37), (0.14, 0.50, 0.18))]
    ragged("sash_%d" % sx, path, 0.10, 10, 0.4, M["cape"], "spine", seed)


def cape_fn(u, v):
    x = (u - 0.5) * (0.46 + v * 0.34)
    return Vector((x, 0.16 + v * 0.17 + 0.035 * math.sin(u * math.pi * 3 + v * 2.2), 1.38 - v * 0.86))


cape = S.surface("cape", cape_fn, 16, 14, mat=M["cape"], thickness=0.006)
b = bmesh.new()
b.from_mesh(cape.data)
cols, rows = 16, 14
depth = [rnd.choice((0, 1, 2, 3, 4, 5)) for _ in range(cols)]
kill = []
for f in b.faces:
    c = f.calc_center_median()
    v = (1.38 - c.z) / 0.86
    u = min(cols - 1, max(0, int((c.x / (0.46 + v * 0.34) + 0.5) * cols)))
    row = min(rows - 1, int(v * rows))
    if row >= rows - depth[u] or (row in (8, 9) and u in (4, 11) and rnd.random() < 0.7):
        kill.append(f)
bmesh.ops.delete(b, geom=kill, context='FACES')
b.to_mesh(cape.data)
b.free()
keep(S.bake(cape), "chest")

# ------------------------------------------------------------------ katana (no scabbard), in the right hand
def katana():
    obs = []
    L_BLADE, SORI = 0.92, 0.04
    sec = [(-0.0045, 0.0), (-0.0036, 0.55), (0.0, 1.0), (0.0036, 0.55), (0.0045, 0.0)]  # (thickness, spine 0 -> edge 1)
    bm = bmesh.new()
    rings, n = [], 26
    for i in range(n + 1):
        t = i / n
        w = 0.058 - 0.012 * t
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
    blade = S.mesh_object("katana_blade", bm, M["steel"], True)
    blade.data.materials.append(M["edge"])
    obs.append(blade)
    obs.append(S.box("katana_habaki", (0.05, 0.014, 0.034), loc=(0.02, 0, 0.02), mat=M["gold"]))
    obs.append(S.tube("katana_tsuba", [(0.02, 0, -0.006), (0.02, 0, 0.008)], [0.05, 0.05], segs=14, mat=M["gold"], squash=(1.0, 0.8)))
    obs.append(S.tube("katana_tsuka", [(0.02, 0, -0.008), (0.021, 0, -0.15), (0.02, 0, -0.29)], [0.02, 0.021, 0.019], segs=8, mat=M["cord"], squash=(1.0, 0.75)))
    obs.append(S.ico("katana_kashira", 0.021, (0.02, 0, -0.295), scale=(1, 0.75, 0.6), mat=M["gold"], subdiv=1))
    return obs


d = Vector((-0.06, -0.50, -0.86)).normalized()   # point down, a little forward (low guard)
view = Vector((math.sin(math.radians(45)), math.cos(math.radians(45)), 0.0))   # battle camera direction in model space (yaw 45)
bx = view.cross(d).normalized()   # blade width axis: across the view, so the flat faces the camera
rot = Matrix((bx, d.cross(bx).normalized(), d)).transposed().to_4x4()
twist = Matrix.Identity(4)
grip = Matrix.Translation(hand_R + d * 0.085)
for ob in katana():
    ob.matrix_world = grip @ twist @ rot @ ob.matrix_world
    S.apply_transform(ob)
    keep(ob, "katana")

# ------------------------------------------------------------------ finish
HARD = {"iron", "iron_plain", "mask", "gold", "bone", "steel", "edge", "ember", "ember_hot"}
for ob in parts:
    if ob.parent is None:
        ob.parent = root
    if ob.type == 'MESH' and ob.data.materials and ob.data.materials[0].name in HARD:
        for poly in ob.data.polygons:
            poly.use_smooth = False
tri = sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob in parts if ob.type == 'MESH')
print("PARTS", len(parts), "TRIS", tri)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
