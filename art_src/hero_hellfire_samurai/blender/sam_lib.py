"""Mesh, curve and material helpers for the Hellfire Samurai model (Blender 5.x, background mode).

Frame: Z up, metres, the character faces -Y (Blender's front view), its left side at +X (".L"), feet on z = 0.
Everything is built through the data API (no bpy.ops), so the scripts run with `blender -b -P`.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def mesh_object(name, bm, mat=None, smooth=True, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        ob.data.materials.append(mat)
    return link(ob, coll)


def surface(name, fn, nu, nv, closed_u=False, mat=None, thickness=0.0, bevel=0.0, smooth=True, coll=None, flip=False):
    """A quad surface through fn(u, v) -> Vector, u in [0, 1] over nu steps, v in [0, 1] over nv steps.
    thickness > 0 adds a Solidify (outward along the normal), bevel > 0 a Bevel; both are applied by bake()."""
    bm = bmesh.new()
    cols = nu if closed_u else nu + 1
    grid = []
    for j in range(nv + 1):
        row = []
        for i in range(cols):
            row.append(bm.verts.new(fn(i / nu, j / nv)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            a, b = grid[j][i], grid[j][(i + 1) % cols]
            c, d = grid[j + 1][(i + 1) % cols], grid[j + 1][i]
            bm.faces.new((d, c, b, a) if flip else (a, b, c, d))
    ob = mesh_object(name, bm, mat, smooth, coll)
    if thickness > 0.0:
        m = ob.modifiers.new("solid", 'SOLIDIFY')
        m.thickness = thickness
        m.offset = 1.0
        m.use_even_offset = False   # even offset blows up at folds
    if bevel > 0.0:
        m = ob.modifiers.new("bevel", 'BEVEL')
        m.width = bevel
        m.segments = 2
        m.limit_method = 'ANGLE'
    return ob


def bake(ob):
    """Applies the object's modifiers into its mesh (evaluated copy), keeping materials."""
    if not ob.modifiers:
        return ob
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def tube(name, pts, radii, segs=12, mat=None, caps=True, coll=None, squash=(1.0, 1.0), smooth=True, spin=0.0):
    """A tube along a polyline with one radius per point (rx = r * squash[0], ry = r * squash[1] in the local frame)."""
    bm = bmesh.new()
    rings = []
    n = len(pts)
    for k in range(n):
        p = Vector(pts[k])
        t = (Vector(pts[min(k + 1, n - 1)]) - Vector(pts[max(k - 1, 0)])).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0))
        x = t.cross(up).normalized()
        y = x.cross(t).normalized()
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs + spin
            ring.append(bm.verts.new(p + x * math.cos(a) * radii[k] * squash[0] + y * math.sin(a) * radii[k] * squash[1]))
        rings.append(ring)
    for k in range(n - 1):
        for s in range(segs):
            bm.faces.new((rings[k][s], rings[k][(s + 1) % segs], rings[k + 1][(s + 1) % segs], rings[k + 1][s]))
    if caps:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_object(name, bm, mat, smooth, coll)


def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, coll=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    ob = mesh_object(name, bm, mat, False, coll)
    ob.location = loc
    ob.rotation_euler = rot
    if bevel > 0.0:
        m = ob.modifiers.new("bevel", 'BEVEL')
        m.width = bevel
        m.segments = 2
    return ob


def ico(name, radius, loc, scale=(1, 1, 1), mat=None, subdiv=2, coll=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    ob = mesh_object(name, bm, mat, True, coll)
    ob.location = loc
    return ob


def cone(name, r1, r2, depth, loc, mat=None, segs=8, rot=(0, 0, 0), coll=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=depth)
    ob = mesh_object(name, bm, mat, False, coll)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def curve_tube(name, pts, radii, bevel=1.0, mat=None, coll=None, res=4):
    """A tapered Bezier tube (horns, cords): radius per point times `bevel`; converted to a mesh."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = res
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p, r in zip(sp.bezier_points, pts, radii):
        bp.co = Vector(p)
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
        bp.radius = r
    ob = bpy.data.objects.new(name, cu)
    link(ob, coll)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    mo = bpy.data.objects.new(name, me)
    for p in me.polygons:
        p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    return link(mo, coll)


def skin_body(name, verts, edges, radii, root=0, mat=None, subdiv=2, coll=None):
    """An organic body from a vertex skeleton (Skin + Subdivision modifiers, applied)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([Vector(v) for v in verts], edges, [])
    ob = bpy.data.objects.new(name, me)
    link(ob, coll)
    ob.modifiers.new("skin", 'SKIN')
    layer = me.skin_vertices[0].data
    for i, r in enumerate(radii):
        layer[i].radius = r
        layer[i].use_root = (i == root)
    sub = ob.modifiers.new("subd", 'SUBSURF')
    sub.levels = subdiv
    sub.render_levels = subdiv
    if mat is not None:
        me.materials.append(mat)
    bake(ob)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def place(ob, loc=None, rot=None, scale=None, pivot=None):
    """Moves an object; with `pivot` the rotation turns about that world point."""
    if rot is not None and pivot is not None:
        pv = Vector(pivot)
        m = Matrix.Translation(pv) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Translation(-pv)
        ob.matrix_world = m @ ob.matrix_world
        return ob
    if loc is not None:
        ob.location = loc
    if rot is not None:
        ob.rotation_euler = rot
    if scale is not None:
        ob.scale = scale
    return ob


def prism(name, outline, z_of, mat=None, coll=None):
    """A flat-shaded solid from a closed footprint outline [(x, y), ...] (counter-clockwise seen from above):
    the bottom at z = 0, each top vertex at z_of(x, y). Used for wedge-shaped sabatons."""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, 0.0)) for x, y in outline]
    hi = [bm.verts.new((x, y, z_of(x, y))) for x, y in outline]
    n = len(outline)
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_object(name, bm, mat, False, coll)


def kite(name, center, right, up, out, w, h_top, h_bot, ridge, thick, mat=None, coll=None):
    """A pointed, ridged plate (knee guard, back of the hand): four points (top, right, bottom, left) round
    `center` in the plane of `right`/`up`, the middle pushed out along `out` by `ridge`, a flat back."""
    c, r, u, o = Vector(center), Vector(right).normalized(), Vector(up).normalized(), Vector(out).normalized()
    bm = bmesh.new()
    rim = [bm.verts.new(c + u * h_top), bm.verts.new(c + r * w), bm.verts.new(c - u * h_bot), bm.verts.new(c - r * w)]
    tip = bm.verts.new(c + o * ridge)
    back = [bm.verts.new(v.co - o * thick) for v in rim]
    for i in range(4):
        bm.faces.new((rim[i], rim[(i + 1) % 4], tip))
        bm.faces.new((back[(i + 1) % 4], back[i], rim[i], rim[(i + 1) % 4]))
    bm.faces.new(list(reversed(back)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_object(name, bm, mat, False, coll)


def mirror_x(ob, name):
    """A copy mirrored across x = 0 (".L" <-> ".R"), with the mesh flipped so normals stay outward."""
    me = ob.data.copy()
    me.transform(ob.matrix_world)
    me.transform(Matrix.Scale(-1, 4, Vector((1, 0, 0))))
    me.flip_normals()
    mo = bpy.data.objects.new(name, me)
    return link(mo, ob.users_collection[0] if ob.users_collection else None)


def apply_transform(ob):
    ob.data.transform(ob.matrix_world)
    ob.matrix_world = Matrix.Identity(4)
    return ob


# ---------------------------------------------------------------- materials (review look: EEVEE cel bands)

def _rgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [x ** 2.2 for x in c] + [1.0]


KEY_DIR = (0.45, -0.50, 0.74)   # toward the key light: upper front-right, the side the hero faces


def toon(name, shade, base, light, crack=None, crack_scale=9.0, crack_cover=0.45, emit=None, emit_strength=4.0, rim=None):
    """Three flat light bands (shade / base / light) from a Diffuse -> Shader to RGB ramp, optional lava cracks
    (Voronoi edges masked by noise) and an optional constant emission colour. Look only for review renders;
    the game's look comes from its own shader."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial')
    if emit is not None:
        e = N.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = _rgb(emit)
        e.inputs['Strength'].default_value = emit_strength
        L.new(e.outputs[0], out.inputs[0])
        m["toon"] = True
        return m
    # cel bands from N.L with a fixed key light (upper front-left on screen); renderer-independent (Cycles CPU or EEVEE)
    geo = N.new('ShaderNodeNewGeometry')
    dot = N.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = KEY_DIR
    L.new(geo.outputs['Normal'], dot.inputs[0])
    half = N.new('ShaderNodeMath')
    half.operation = 'MULTIPLY_ADD'
    half.inputs[1].default_value = 0.5
    half.inputs[2].default_value = 0.5
    L.new(dot.outputs['Value'], half.inputs[0])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    el = ramp.color_ramp.elements
    el[0].position = 0.0
    el[0].color = _rgb(shade)
    el[1].position = 0.52
    el[1].color = _rgb(base)
    e3 = el.new(0.86)
    e3.color = _rgb(light)
    L.new(half.outputs[0], ramp.inputs[0])
    em = N.new('ShaderNodeEmission')
    L.new(ramp.outputs[0], em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.0
    shader = em.outputs[0]
    if rim is not None:
        lw = N.new('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.25
        rr = N.new('ShaderNodeMath')
        rr.operation = 'GREATER_THAN'
        rr.inputs[1].default_value = 0.72
        L.new(lw.outputs['Facing'], rr.inputs[0])
        re = N.new('ShaderNodeEmission')
        re.inputs['Color'].default_value = _rgb(rim)
        mx = N.new('ShaderNodeMixShader')
        L.new(rr.outputs[0], mx.inputs[0])
        L.new(shader, mx.inputs[1])
        L.new(re.outputs[0], mx.inputs[2])
        shader = mx.outputs[0]
    if crack is not None:
        tc = N.new('ShaderNodeTexCoord')
        vor = N.new('ShaderNodeTexVoronoi')
        vor.feature = 'DISTANCE_TO_EDGE'
        vor.inputs['Scale'].default_value = crack_scale
        ns = N.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = 3.0
        ns.inputs['Detail'].default_value = 2.0
        L.new(tc.outputs['Object'], ns.inputs['Vector'])
        warp = N.new('ShaderNodeVectorMath')
        warp.operation = 'MULTIPLY_ADD'
        warp.inputs[1].default_value = (0.08, 0.08, 0.08)
        L.new(ns.outputs['Color'], warp.inputs[0])
        L.new(tc.outputs['Object'], warp.inputs[2])
        L.new(warp.outputs[0], vor.inputs['Vector'])
        line = N.new('ShaderNodeMath')
        line.operation = 'LESS_THAN'
        line.inputs[1].default_value = 0.045
        L.new(vor.outputs['Distance'], line.inputs[0])
        ns2 = N.new('ShaderNodeTexNoise')
        ns2.inputs['Scale'].default_value = 1.6
        L.new(tc.outputs['Object'], ns2.inputs['Vector'])
        cov = N.new('ShaderNodeMath')
        cov.operation = 'GREATER_THAN'
        cov.inputs[1].default_value = 1.0 - crack_cover
        L.new(ns2.outputs['Fac'], cov.inputs[0])
        mask = N.new('ShaderNodeMath')
        mask.operation = 'MULTIPLY'
        L.new(line.outputs[0], mask.inputs[0])
        L.new(cov.outputs[0], mask.inputs[1])
        ce = N.new('ShaderNodeEmission')
        ce.inputs['Color'].default_value = _rgb(crack)
        ce.inputs['Strength'].default_value = 3.0
        mx2 = N.new('ShaderNodeMixShader')
        L.new(mask.outputs[0], mx2.inputs[0])
        L.new(shader, mx2.inputs[1])
        L.new(ce.outputs[0], mx2.inputs[2])
        shader = mx2.outputs[0]
    L.new(shader, out.inputs[0])
    m["toon"] = True
    return m
