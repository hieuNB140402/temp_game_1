"""Bakes a Skullbeak clip frame by frame from a few key poses: the feet are solved on every frame, a wing that reaches the stones rests on
them, and the wing tips, the tail and the jaw trail the body on springs.

A key is (t, pose, ease of the segment that ends there). Besides the parts of skullbeak_pose.py a pose may hold:
  "@l", "@r"  (dx, dy, rot): the ankle's target, from its rest place on the floor (a step, a lifted foot, spread claws)
  "free"      (1, 0, 0): no feet are solved, the legs stand as the pose says (a stoop drawn out into one line)
  "air"       (u, 0, 0): 0 the feet stay on the floor, 1 they hang from the body ("@" offsets are then from the hips)"""
import math

import skullbeak_pose as vp

FPS = 30
FLOOR = {"l": 890.0, "r": 898.0}   # rig y of the stones under the near and the far wing
SPRING = {"wing_l_tips": (15.0, 0.42), "wing_r_tips": (14.0, 0.42), "tail": (17.0, 0.5), "jaw": (34.0, 0.6)}   # part: (rad/s, damping)
WING = {"l": ("wing_l_inner", "wing_l_outer", "wing_l_tips", 1.0), "r": ("wing_r_inner", "wing_r_outer", "wing_r_tips", -1.0)}


def at(keys: list, t: float) -> dict:
    if t <= keys[0][0]: return dict(keys[0][1])
    for (t0, a, _), (t1, b, e) in zip(keys, keys[1:]):
        if t < t1: return vp.mix(a, b, vp.ease((t - t0) / (t1 - t0), e))
    return dict(keys[-1][1])


def legs(rig: vp.Rig, pose: dict, warn: list) -> None:
    air = pose.pop("air", (0.0,))[0]
    if pose.pop("free", (0.0,))[0] > 0.5:      # the legs are posed part by part
        for side in ("l", "r"): pose.pop("@" + side, None)
        return
    hang = {n: v for n, v in pose.items() if n == "pelvis"}
    for side in ("l", "r"):
        o = pose.pop("@" + side, (0.0, 0.0, 0.0))
        ft = vp.LEGS[side][2]
        x, y = rig.pivot[ft]
        if air > 0.0:
            px, py = rig.pivot["pelvis"]
            hx, hy = rig.point(hang, "pelvis", (x - px, y - py))
            x, y = x + (hx - x) * air, y + (hy - y) * air
        rig.plant(pose, side, (x + o[0], y + o[1]), o[2], warn)


def rest_wings(rig: vp.Rig, pose: dict) -> None:
    """A wing under the floor opens from the wrist until it lies on it."""
    for side, (inner, outer, tips, sg) in WING.items():
        for part, step in ((outer, 2.0), (tips, 2.0), (inner, 1.5)):
            for _ in range(40 if part != inner else 24):
                if max(rig.lowest(pose, tips), rig.lowest(pose, outer)) <= FLOOR[side]: break
                v = vp.full(pose.get(part, (0.0, 0.0, 0.0)))
                pose[part] = (v[0], v[1], v[2] + sg * step, v[3], v[4])


def rest_tail(rig: vp.Rig, pose: dict) -> None:
    for _ in range(40):
        if rig.lowest(pose, "tail") <= FLOOR["r"]: break
        v = vp.full(pose.get("tail", (0.0, 0.0, 0.0)))
        pose["tail"] = (v[0], v[1], v[2] - 2.0, v[3], v[4])


def bake(rig: vp.Rig, keys: list, dur: float, warn: list, loop: bool = False, wings: bool = True, sway=None) -> list:
    """The clip's tracks. sway(t) -> pose is added to every frame (a tremble, a breath)."""
    n = int(round(dur * FPS))
    raw = [at(keys, i / FPS) for i in range(n + 1)]
    if sway: raw = [vp.add(p, sway(i / FPS)) if True else p for i, p in enumerate(raw)]
    for part, (w, z) in SPRING.items():
        goal = [vp.full(p.get(part, (0.0, 0.0, 0.0)))[2] for p in raw]
        x, v = goal[0], 0.0
        for lap in range(3 if loop else 1):
            got = []
            for i in range(n + 1):
                for s in range(8):
                    g = goal[max(0, i - 1)] + (goal[i] - goal[max(0, i - 1)]) * (s + 1) / 8.0
                    v += (w * w * (g - x) - 2 * z * w * v) / (8 * FPS)
                    x += v / (8 * FPS)
                got.append(x)
        if loop: got[-1] = got[0]
        else:
            for i in range(max(0, n - 4), n + 1): got[i] += (goal[i] - got[i]) * (1 - (n - i) / 5.0)
        for i, p in enumerate(raw):
            o = vp.full(p.get(part, (0.0, 0.0, 0.0)))
            p[part] = (o[0], o[1], min(got[i], 3.0) if part == "jaw" else got[i], o[3], o[4])
    out = []
    for i, p in enumerate(raw):
        legs(rig, p, warn)
        if wings: rest_wings(rig, p)
        rest_tail(rig, p)
        out.append((min(dur, i / FPS), p, "l"))
    return vp.tracks(out, list(rig.parts))
