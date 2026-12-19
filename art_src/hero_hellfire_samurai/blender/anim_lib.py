"""Pose solver for the samurai rig: key poses are written as body-level parameters (pelvis offset and turn, torso and
head turn, ankle targets, the sword's grip point and direction, the off hand's target) and solved to bone rotations
with two-bone IK; poses between keys are interpolated parameter by parameter (positions eased, directions slerped),
so the sword sweeps in arcs instead of cutting through the body. Clips are baked at FPS into one action each.
The cape and sash chains get a damped-spring lag driven by how their attachment points move.

Frame (as rig.py): armature space = model space, Z up, the character faces -Y, its left at +X.
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

FPS = 60
UP = Vector((0, 0, 1))


def _q(rot):
    """(z, x, y) degrees -> quaternion: turn about Z, then lean about X (forward is +x), then tilt about Y."""
    z, x, y = rot
    return (Quaternion(UP, math.radians(z)) @ Quaternion(Vector((1, 0, 0)), math.radians(x)) @
            Quaternion(Vector((0, 1, 0)), math.radians(y)))


def ease(u, kind):
    u = max(0.0, min(1.0, u))
    if kind == "lin":
        return u
    if kind == "in":
        return u * u * u
    if kind == "out":
        return 1 - (1 - u) ** 3
    if kind == "snap":   # very fast then settle: an impact
        return 1 - (1 - u) ** 5
    return u * u * (3 - 2 * u)


class Rig:
    def __init__(self, arm_ob):
        self.ob = arm_ob
        self.pb = arm_ob.pose.bones
        self.rest = {b.name: b.matrix_local.copy() for b in arm_ob.data.bones}
        self.parent = {b.name: (b.parent.name if b.parent else None) for b in arm_ob.data.bones}
        self.order = []
        seen = set()

        def visit(b):
            if b.name in seen:
                return
            if b.parent:
                visit(b.parent)
            seen.add(b.name)
            self.order.append(b.name)
        for b in arm_ob.data.bones:
            visit(b)
        r = self.rest
        self.head = {n: m.translation.copy() for n, m in r.items()}
        self.dir = {n: (m.to_3x3() @ Vector((0, 1, 0))).normalized() for n, m in r.items()}
        self.len = {b.name: b.length for b in arm_ob.data.bones}
        # the sword's rest layout relative to the right hand (rig.py): grip = wrist + d_fore * 0.07 + d_blade * 0.085
        self.hand_off = self.dir["forearm.R"] * 0.07 + self.dir["katana"] * 0.085
        self.spring = {}

    # ------------------------------------------------------------- forward kinematics with absolute rotations
    def solve(self, p):
        """p: a resolved parameter dict -> {bone: absolute rotation (armature space)}, {bone: pose matrix}."""
        Q = {n: Quaternion() for n in self.order}
        Q["pelvis"] = _q(p["pelvis_rot"])
        rc = _q(p["chest_rot"])
        Q["spine"] = Q["pelvis"] @ Quaternion().slerp(rc, 0.45)
        Q["chest"] = Q["pelvis"] @ rc
        rh = _q(p["head_rot"])
        Q["neck"] = Q["chest"] @ Quaternion().slerp(rh, 0.4)
        Q["head"] = Q["chest"] @ rh
        for s in "LR":
            Q["clavicle." + s] = Q["chest"] @ _q(p.get("clav_" + s, (0, 0, 0)))
        M = {}
        pelvis_off = Vector(p["pelvis_loc"])

        def pose_of(n):
            par = self.parent[n]
            if par is None:
                h = self.head[n]
            else:
                h = M[par] @ (self.rest[par].inverted() @ self.head[n])
            if n == "pelvis":
                h = self.head[n] + pelvis_off
            return Matrix.Translation(h) @ Q[n].to_matrix().to_4x4() @ self.rest[n].to_3x3().to_4x4()

        def place(names):
            for n in names:
                M[n] = pose_of(n)

        place(["root", "pelvis", "spine", "chest", "neck", "head", "clavicle.L", "clavicle.R"])
        # legs: two-bone IK to the ankle targets, knees toward the pelvis' front
        fwd = Q["pelvis"] @ Vector((0, -1, 0))
        for s, sx in (("L", 1), ("R", -1)):
            place(["thigh." + s])
            hip = M["thigh." + s].translation
            pole = (fwd + Vector((sx * 0.25, 0, 0))).normalized()
            knee = self._ik(hip, Vector(p["ankle_" + s]), self.len["thigh." + s], self.len["shin." + s], pole)
            Q["thigh." + s] = self._aim("thigh." + s, knee - hip)
            place(["thigh." + s])
            Q["shin." + s] = self._aim("shin." + s, Vector(p["ankle_" + s]) - knee)
            place(["shin." + s])
            Q["foot." + s] = _q((p.get("foot_yaw_" + s, 0.0), p.get("foot_pitch_" + s, 0.0), 0))
            place(["foot." + s])
        # sword hand: the grip point and blade direction give the hand; the arm reaches it with IK
        d = Vector(p["sword_dir"]).normalized()
        qs = Quaternion(d, math.radians(p.get("sword_twist", 0.0))) @ self.dir["katana"].rotation_difference(d)
        Q["hand.R"] = qs
        wr = Vector(p["grip"]) - qs @ self.hand_off
        self._arm("R", wr, p.get("elbow_R", (-1.0, 0.35, -0.5)), Q, M, place)
        Q["hand.R"] = Q["katana"] = qs   # rotations are absolute, so the blade gets the hand's own
        place(["hand.R", "katana"])
        # off hand: on the hilt (two-handed) or at its own target
        if p.get("two_hand", 0.0) > 0.5:
            hc = Vector(p["grip"]) - d * 0.20   # the left hand sits below the right on the hilt
            ql = qs
            wl = hc - ql @ (self.dir["forearm.L"] * 0.07)
        else:
            ql = _q(p.get("lhand_rot", (0, 0, 0)))
            wl = Vector(p["lwrist"])
        self._arm("L", wl, p.get("elbow_L", (1.0, 0.35, -0.5)), Q, M, place)
        Q["hand.L"] = ql
        place(["hand.L"])
        # cape and sash: hang from their parents, swung back by the spring state
        for chain, base, axis_src in (("cape", "chest", "chest"), ("sash.L", "pelvis", "pelvis"), ("sash.R", "pelvis", "pelvis")):
            sw = self.spring.get(chain, 0.0)
            hang = Quaternion().slerp(Q[base], 0.35)   # mostly world-down, a little with the body
            names = [n for n in self.order if n.startswith(chain + ".")]
            side_ax = Q[axis_src] @ Vector((1, 0, 0))
            for i, n in enumerate(names):
                ang = sw * (0.55 + 0.45 * i) + p.get(chain + "_sway", 0.0) * math.sin(p.get("_t", 0.0) * 2.6 - i * 0.7)
                Q[n] = Quaternion(side_ax, ang) @ hang
                place([n])
        place([n for n in self.order if n not in M])
        return Q, M

    def _arm(self, s, wrist, pole_v, Q, M, place):
        sh = M["clavicle." + s] @ (self.rest["clavicle." + s].inverted() @ self.head["upper_arm." + s])
        pole = (Q["chest"] @ Vector(pole_v)).normalized()
        el = self._ik(sh, wrist, self.len["upper_arm." + s], self.len["forearm." + s], pole)
        Q["upper_arm." + s] = self._aim("upper_arm." + s, el - sh)
        place(["upper_arm." + s])
        Q["forearm." + s] = self._aim("forearm." + s, wrist - el)
        place(["forearm." + s])

    def _aim(self, n, v):
        return self.dir[n].rotation_difference(v.normalized())

    @staticmethod
    def _ik(a, t, la, lb, pole):
        d = t - a
        dist = max(1e-4, min(d.length, (la + lb) * 0.999))
        u = d.normalized()
        cos_a = max(-1.0, min(1.0, (la * la + dist * dist - lb * lb) / (2 * la * dist)))
        w = pole - u * pole.dot(u)
        w = w.normalized() if w.length > 1e-5 else Vector((0, -1, 0))
        return a + u * la * cos_a + w * la * math.sqrt(max(0.0, 1 - cos_a * cos_a))

    # ------------------------------------------------------------- write the solved pose as bone keys
    def apply(self, M, frame=None):
        for n in self.order:
            pb = self.pb[n]
            par = self.parent[n]
            if par is None:
                basis = self.rest[n].inverted() @ M[n]
            else:
                basis = (M[par] @ self.rest[par].inverted() @ self.rest[n]).inverted() @ M[n]
            loc, rot, _ = basis.decompose()
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = rot
            pb.location = loc if n == "pelvis" else Vector()
            pb.scale = Vector((1, 1, 1))
            if frame is not None:
                pb.keyframe_insert("rotation_quaternion", frame=frame, group=n)
                if n == "pelvis":
                    pb.keyframe_insert("location", frame=frame, group=n)


def lerp_params(a, b, u):
    out = {}
    for k in a:
        va, vb = a[k], b.get(k, a[k])
        if k == "sword_dir":
            qa = Vector((0, 0, 1)).rotation_difference(Vector(va).normalized())
            qb = Vector((0, 0, 1)).rotation_difference(Vector(vb).normalized())
            out[k] = tuple(qa.slerp(qb, u) @ Vector((0, 0, 1)))
        elif isinstance(va, (tuple, list)):
            out[k] = tuple(x + (y - x) * u for x, y in zip(va, vb))
        elif isinstance(va, (int, float)):
            out[k] = va + (vb - va) * u
        else:
            out[k] = va if u < 0.5 else vb
    return out


def sample(keys, t):
    """keys: [(time, ease_into_this_key, params)], params merged forward (a key lists only what changes)."""
    full = []
    cur = {}
    for tk, ek, pk in keys:
        cur = dict(cur)
        cur.update(pk)
        full.append((tk, ek, cur))
    if t <= full[0][0]:
        return dict(full[0][2])
    for (t0, _, p0), (t1, e1, p1) in zip(full, full[1:]):
        if t0 <= t <= t1:
            return lerp_params(p0, p1, ease((t - t0) / max(1e-6, t1 - t0), e1))
    return dict(full[-1][2])


def bake_clip(rig, name, keys, duration, loop=False, cape_gain=1.0):
    """Bakes one clip into its own action (60 fps keys), with the cape/sash spring run over the clip
    (twice for loops, so the second pass starts in the settled state)."""
    ob = rig.ob
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    ob.animation_data_create()
    ob.animation_data.action = act
    n = int(round(duration * FPS))
    state = {c: [0.0, 0.0] for c in ("cape", "sash.L", "sash.R")}
    anchors = {"cape": ("chest", Vector((0, 0.17, 1.38))), "sash.L": ("pelvis", Vector((0.045, 0.2, 0.99))), "sash.R": ("pelvis", Vector((-0.045, 0.2, 0.99)))}
    passes = 2 if loop else 1
    for pss in range(passes):
        prev, prev_v = {}, {}
        for f in range(n + 1):
            t = f / FPS
            p = sample(keys, t)
            p["_t"] = t
            rig.spring = {c: s[0] for c, s in state.items()}
            Q, M = rig.solve(p)
            dt = 1.0 / FPS
            for c, (bone, local_pt) in anchors.items():
                w = M[bone] @ (rig.rest[bone].inverted() @ local_pt)
                v = (w - prev[c]) / dt if c in prev else Vector()
                acc = (v - prev_v[c]) / dt if c in prev_v else Vector()
                prev[c], prev_v[c] = w, v
                fwd_acc = -acc.y + 0.4 * acc.z   # moving forward or up swings the cloth back (positive angle = back)
                x, xv = state[c]
                k, damp = 140.0, 2 * 0.32 * math.sqrt(140.0)
                xa = -k * x - damp * xv + 0.045 * cape_gain * fwd_acc
                xv += xa * dt
                x = max(-0.6, min(1.3, x + xv * dt))
                state[c] = [x, xv]
            if pss == passes - 1:
                rig.apply(M, frame=f + 1)
    for fc in _fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return act


def _fcurves(act):
    """F-curves of an action (Blender 5 keeps them in layers / strips / channelbags)."""
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out.extend(bag.fcurves)
    return out
