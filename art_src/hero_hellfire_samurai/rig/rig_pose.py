"""Pose authoring for the Hellfire Samurai rig: two-bone IK for the arms and legs, so a pose says where a hand or a foot should be and the
joint rotations follow. Everything is in cell-0 canvas px (512 space), rotations in degrees (positive = clockwise on screen, like Godot).

A pose key is a dict (all fields optional; omitted = rest):
  t        time in seconds           ease  "s" | "l" | "i" | "o" | "b" (ease of the segment that ends at this key)
  torso    (dx, dy, rot)             head  rot | (rot, dx, dy)             root  (dx, dy) for the whole rig
  fh, bh   hand target (x, y) in the torso frame (IK)      fa, ba   (upper_rot, fore_rot) instead of IK
  flip     True = the hand with its hilt and blade is mirrored (edge up, tip turned back toward the free hand): with bw = -180 the katana lies level across the chest pointing back
  bw       blade angle on screen in degrees (-38.5 = the rest blade, 0 = level to the right, -90 = straight up)   blade   wrist rot relative to the forearm
           (the hand, hilt and blade turn together about the wrist; the forearm keeps the IK angle)
  ff, bf   ankle offset (dx, dy) from the rest ankle in the world: the feet stay planted by default (the knees bend when the torso moves)
  ffr, bfr foot angle in the world (0 = flat, like at rest)
"""
from __future__ import annotations

import math

UNREACHABLE: list = []   # filled by leg(); build_rig.py prints it so a pose never asks a foot to be further than the leg can reach
TORSO = (224.0, 392.0)
BLADE0 = -38.5
LEG = {
    "front": {"hip": (262.0, 428.0), "knee": (264.0, 460.0), "ankle": (262.0, 482.0), "parts": ("leg_front", "shin_front", "foot_front")},
    "back": {"hip": (186.0, 428.0), "knee": (176.0, 462.0), "ankle": (164.0, 480.0), "parts": ("leg_back", "shin_back", "foot_back")},
}
ARM = {
    "front": {"shoulder": (268.0, 302.0), "elbow": (272.0, 350.0), "wrist": (308.0, 343.0), "parts": ("arm_front", "fore_front")},
    "back": {"shoulder": (166.0, 290.0), "elbow": (152.0, 346.0), "wrist": (148.0, 372.0), "parts": ("arm_back", "fore_back")},
}
PARTS = ["leg_back", "shin_back", "foot_back", "leg_front", "shin_front", "foot_front", "torso", "arm_back", "fore_back", "head", "blade", "arm_front", "fore_front", "hand_front", ""]   # the pauldrons ride on the torso and need no track


def _ang(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def _len(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _wrap(deg):
    return (deg + 180.0) % 360.0 - 180.0


def _sign(root, mid, end):
    """Which side of the root->end line the joint sits on at rest: +1 / -1. Keeping it fixed keeps every bend on the same side."""
    d = (_ang(root, mid) - _ang(root, end) + math.pi) % (2 * math.pi) - math.pi
    return 1.0 if d >= 0 else -1.0


def _two_bone(root, l1, l2, target, sign):
    """World angles (rad) of two bones from `root` reaching `target`, bent to the given side."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-3, math.hypot(dx, dy)))
    a = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    th1 = math.atan2(dy, dx) + sign * a
    mid = (root[0] + l1 * math.cos(th1), root[1] + l1 * math.sin(th1))
    return th1, _ang(mid, target)


def leg(side, torso, foot=(0.0, 0.0), foot_rot=0.0):
    g = LEG[side]
    tdx, tdy, trot = torso
    r = math.radians(trot)
    c, s = math.cos(r), math.sin(r)
    vx, vy = g["hip"][0] - TORSO[0], g["hip"][1] - TORSO[1]
    hip = (TORSO[0] + tdx + c * vx - s * vy, TORSO[1] + tdy + s * vx + c * vy)   # the hip stays on the pelvis
    off = (hip[0] - g["hip"][0], hip[1] - g["hip"][1])
    l1, l2 = _len(g["hip"], g["knee"]), _len(g["knee"], g["ankle"])
    target = (g["ankle"][0] + foot[0], g["ankle"][1] + foot[1])
    d = math.hypot(target[0] - hip[0], target[1] - hip[1])
    if d > l1 + l2 + 1.0:
        UNREACHABLE.append("%s foot out of reach by %.0f px (torso %s, foot %s)" % (side, d - l1 - l2, tuple(torso), tuple(foot)))   # the leg would stretch short of its target (floating foot)
    th1, th2 = _two_bone(hip, l1, l2, target, _sign(g["hip"], g["knee"], g["ankle"]))
    rest1, rest2 = _ang(g["hip"], g["knee"]), _ang(g["knee"], g["ankle"])
    r1 = _wrap(math.degrees(th1 - rest1))
    r2 = _wrap(math.degrees(th2 - rest2) - r1)
    return {g["parts"][0]: (off[0], off[1], r1), g["parts"][1]: (0.0, 0.0, r2), g["parts"][2]: (0.0, 0.0, foot_rot - (r1 + r2))}


def arm(side, hand=None, rots=None):
    g = ARM[side]
    if rots is not None:
        return {g["parts"][0]: (0.0, 0.0, rots[0]), g["parts"][1]: (0.0, 0.0, rots[1])}, rots[0] + rots[1]
    if hand is None:
        return {g["parts"][0]: (0.0, 0.0, 0.0), g["parts"][1]: (0.0, 0.0, 0.0)}, 0.0
    l1, l2 = _len(g["shoulder"], g["elbow"]), _len(g["elbow"], g["wrist"])
    th1, th2 = _two_bone(g["shoulder"], l1, l2, hand, 1.0)
    rest1, rest2 = _ang(g["shoulder"], g["elbow"]), _ang(g["elbow"], g["wrist"])
    r1 = _wrap(math.degrees(th1 - rest1))
    r2 = _wrap(math.degrees(th2 - rest2) - r1)
    return {g["parts"][0]: (0.0, 0.0, r1), g["parts"][1]: (0.0, 0.0, r2)}, r1 + r2


def solve(key):
    """One pose key -> {part: (dx, dy, rot)}."""
    out = {p: (0.0, 0.0, 0.0) for p in PARTS}
    torso = key.get("torso", (0.0, 0.0, 0.0))
    out["torso"] = tuple(torso)
    h = key.get("head", 0.0)
    out["head"] = (h[1], h[2], h[0]) if isinstance(h, (tuple, list)) else (0.0, 0.0, h)
    if "root" in key:
        out[""] = (key["root"][0], key["root"][1], 0.0)
    fore_rot = 0.0
    parts, fore_rot = arm("front", key.get("fh"), key.get("fa"))
    out.update(parts)
    # The fist, hilt and blade are one rigid body (the blade is a child of hand_front), so the wrist turns the whole thing: `bw` / `blade` set the hand.
    flip = bool(key.get("flip", False))
    base = -(180.0 + BLADE0) if flip else BLADE0   # a mirrored blade points at (180 - BLADE0) from the hand's own axis, i.e. -(180 + BLADE0) relative to a rest blade
    out["hand_front"] = (0.0, 0.0, key["bw"] - (torso[2] + fore_rot) - base if "bw" in key else key.get("blade", 0.0))
    out["_flip"] = flip
    parts, _ = arm("back", key.get("bh"), key.get("ba"))
    out.update(parts)
    out.update(leg("front", torso, key.get("ff", (0.0, 0.0)), key.get("ffr", 0.0)))
    out.update(leg("back", torso, key.get("bf", (0.0, 0.0)), key.get("bfr", 0.0)))
    return out


def anim(duration, keys, fx=None, ramp="fire", loop=False, carry=None, blend=None, z=None):
    """Pose keys -> an animation dict in the rig.json format (canvas units)."""
    solved = [(k, solve(k)) for k in sorted(keys, key=lambda k: k["t"])]
    tracks = []
    for part in PARTS:
        ks = []
        for k, pose in solved:
            dx, dy, rot = pose[part]
            ks.append([round(k["t"], 4), round(dx, 2), round(dy, 2), round(rot, 2), k.get("ease", "s")])
        if part == "hand_front" and any(pose["_flip"] for _, pose in solved):   # the fist, hilt and blade are mirrored together while `flip` is set, so the hilt lies along the blade
            ks = [[k["t"], round(pose["hand_front"][0], 2), round(pose["hand_front"][1], 2), round(pose["hand_front"][2], 2), -1.0 if pose["_flip"] else 1.0, 1.0, k.get("ease", "s")] for k, pose in solved]
            tracks.append({"part": part, "keys": ks})
        elif any(abs(v) > 0.01 for key in ks for v in key[1:4]):
            tracks.append({"part": part, "keys": ks})
    a = {"duration": duration, "loop": loop, "ramp": ramp, "tracks": tracks}
    if fx:
        a["fx"] = fx
    if blend is not None:
        a["blend"] = blend   # cross-fade seconds when this clip starts (0 = hard cut)
    if z:
        a["z"] = z   # draw-order overrides while this clip plays, e.g. {"fore_back": 12} puts the free hand over the blade
    if carry:
        a["carry"] = carry   # the telegraph / strike that follow keep this buff look until the next idle
    return a
