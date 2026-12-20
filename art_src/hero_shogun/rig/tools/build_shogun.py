"""Build the pixel samurai from the owner's 128 x 128 parts (~/Downloads/samurai-sprite, copied to ../../source) as a CutoutRig.

python -I build_shogun.py <source dir> <out rig dir>

The parts stay pixel for pixel as drawn (x4, one art pixel = 4 rig px, like Malvok). Poses are written in art pixels and degrees:
a pose is {part: (dx, dy, rot, sx, sy)} plus helpers that the builder solves into joint rotations:
  "feet":  {"front": (dx, dy), "back": (dx, dy)}  ankle offsets from rest; the legs are solved with two-bone IK so planted feet stay put
  "arm":   world angle (deg) of the sword arm, shoulder -> hand; "kat": world angle of the blade (tsuba -> tip); "slide": hilt slide (px)
           along the blade axis towards the hilt end (drawing it out of the scabbard); no "kat" = sheathed
  "two":   True = the scabbard hand joins the hilt (two-handed cut, IK on the front arm)
Positive rotation is clockwise (y down). He faces right.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
G = 4
OX, OY = 192, 336
SIZE = 896
DISPLAY = 0.72        # 114 rows -> about 330 pt tall in battle (hero; see the size rule)
atlas = json.loads((SRC / "shogun_atlas.json").read_text())["frames"]
skel = {b["name"]: b for b in json.loads((SRC / "shogun_skeleton.json").read_text())["bones"]}


def bone(n):
    b = skel[n]["world_canvas_px"]
    return np.array([b["x"], b["y"]], float)


# name, texture (owner part), parent, pivot (art), z
PARTS = [
    ("hip", None, "", bone("hip"), 0),
    ("ribbon", "hair_ribbon_back", "head", bone("ribbon"), 1),
    ("ponytail", "ponytail", "head", bone("ponytail"), 2),
    ("sode_back", "sode_back", "torso", bone("sode_back"), 3),
    ("thigh_back", "leg_back_thigh", "hip", bone("thigh_back"), 4),
    ("shin_back", "leg_back_shin", "thigh_back", bone("shin_back"), 5),
    ("thigh_front", "leg_front_thigh", "hip", bone("thigh_front"), 6),
    ("shin_front", "leg_front_shin", "thigh_front", bone("shin_front"), 7),
    ("kusazuri_back", "kusazuri_back", "hip", bone("kusazuri_back"), 8),
    ("torso", "torso", "hip", bone("torso"), 9),
    ("kusazuri_front", "kusazuri_front", "hip", bone("kusazuri_front"), 10),
    ("kusazuri_center", "kusazuri_center", "hip", bone("kusazuri_center"), 11),
    ("blade", "blade", "hilt", np.array([63.0, 62.0]), 12),
    ("scabbard", "scabbard", "hip", bone("scabbard"), 13),
    ("hilt", "hilt_tsuba", "hand_hilt", bone("hand_hilt"), 14),
    ("arm_back", "arm_back", "torso", bone("arm_back"), 15),
    ("hand_hilt", "hand_hilt", "arm_back", bone("hand_hilt"), 16),
    ("head", "head", "torso", bone("head"), 17),
    ("eyes", "eye_closed", "head", np.array([75.0, 30.0]), 18),
    ("arm_front_upper", "arm_front_upper", "torso", bone("arm_front_upper"), 19),
    ("arm_front_lower", "arm_front_lower", "arm_front_upper", bone("arm_front_lower"), 20),
    ("hand_scabbard", "hand_scabbard", "arm_front_lower", bone("hand_scabbard"), 21),
    ("sode_front", "sode_front", "torso", bone("sode_front"), 22),
]
PIV = {p[0]: p[3] for p in PARTS}
PAR = {p[0]: p[2] for p in PARTS}
ORDER = [p[0] for p in PARTS]
TOPO = []   # parents before children (for FK)
while len(TOPO) < len(ORDER):
    for n in ORDER:
        if n not in TOPO and (PAR[n] == "" or PAR[n] in TOPO):
            TOPO.append(n)
ANKLE = {"front": np.array([33.0, 117.0]), "back": np.array([96.0, 117.0])}   # planted points in the art (above the soles)
LEG = {"front": ("thigh_front", "shin_front"), "back": ("thigh_back", "shin_back")}
TSUBA, TIP, HILT_END = np.array([63.0, 62.0]), np.array([18.0, 88.0]), np.array([88.0, 53.0])
A0 = math.degrees(math.atan2(*(TIP - TSUBA)[::-1]))          # rest blade angle, tsuba -> tip (about 150)
ARM0 = math.degrees(math.atan2(*(PIV["hand_hilt"] - PIV["arm_back"])[::-1]))   # rest sword-arm angle (about 111)
GRIP2 = np.array([82.0, 56.0])   # where the scabbard hand takes the hilt (towards the hilt end), in the rest art


def rest(n):
    return PIV[n] - (PIV[PAR[n]] if PAR[n] else np.zeros(2))


def mat(d, rot, sx=1.0, sy=1.0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.array([[c * sx, -s * sy, d[0]], [s * sx, c * sy, d[1]], [0, 0, 1.0]])


def fk(v, root=(0.0, 0.0)):
    """World transforms (art space) of every joint for the values v[part] = [dx, dy, rot, sx, sy]."""
    w = {"": mat(root, 0.0)}
    for n in TOPO:
        x = v.get(n, [0, 0, 0, 1, 1])
        w[n] = w[PAR[n]] @ mat(rest(n) + np.array(x[:2]), x[2], x[3], x[4])
    return w


def wpt(w, n, p_art):
    """World position of the rest-art point p_art carried by joint n."""
    q = np.array([*(np.asarray(p_art) - PIV[n]), 1.0])
    return (w[n] @ q)[:2]


def wang(w, n):
    return math.degrees(math.atan2(w[n][1, 0], w[n][0, 0]))


def near(a, ref):
    """The angle equal to a (mod 360) closest to ref, so keys never spin the long way round."""
    return a + 360.0 * round((ref - a) / 360.0)


def ik2(origin, l1, l2, b1, b2, target, bend, parent_ang):
    """Two-bone IK in the parent's frame: returns (rot1, rot2) so the chain reaches target; bend = +1 / -1 keeps the knee side."""
    d = np.asarray(target) - origin
    dist = float(np.clip(np.linalg.norm(d), abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3))
    base = math.degrees(math.atan2(d[1], d[0]))
    a = math.degrees(math.acos((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))
    k_ang = base + bend * a
    knee = origin + l1 * np.array([math.cos(math.radians(k_ang)), math.sin(math.radians(k_ang))])
    a2 = math.degrees(math.atan2(*(np.asarray(target) - knee)[::-1]))
    rot1 = k_ang - parent_ang - b1
    rot2 = a2 - (parent_ang + rot1) - b2
    return rot1, rot2


def bend_sign(o, k, e):
    cr = (k - o)[0] * (e - k)[1] - (k - o)[1] * (e - k)[0]
    return -1.0 if cr > 0 else 1.0


W0 = None   # rest world transforms (set in main)


def solve(pose, prev):
    """Joint values for one pose dict (art px / deg), the legs and arms solved; prev = the previous key's values (angle continuity)."""
    v = {n: [0.0, 0.0, 0.0, 1.0, 1.0] for n in ORDER}
    for n, x in pose.items():
        if n in v:
            x = list(x) + [1.0, 1.0][len(x) - 3:] if len(x) < 5 else list(x)
            v[n] = [float(c) for c in x]
    v["eyes"][3] = v["eyes"][4] = float(pose.get("blink", 0.0))
    root = pose.get("root", (0.0, 0.0))
    # legs: planted ankles (rest + offsets, they move with the root)
    for side, (th, sh) in LEG.items():
        w = fk(v, root)
        tgt = ANKLE[side] + np.array(pose.get("feet", {}).get(side, (0.0, 0.0))) + np.array(root)
        o = wpt(w, th, PIV[th])
        l1 = float(np.linalg.norm(PIV[sh] - PIV[th]))
        l2 = float(np.linalg.norm(ANKLE[side] - PIV[sh]))
        b1 = math.degrees(math.atan2(*(PIV[sh] - PIV[th])[::-1]))
        b2 = math.degrees(math.atan2(*(ANKLE[side] - PIV[sh])[::-1]))
        r1, r2 = ik2(o, l1, l2, b1, b2, tgt, bend_sign(PIV[th], PIV[sh], ANKLE[side]), wang(w, "hip"))
        v[th][2], v[sh][2] = near(r1, prev.get(th, [0, 0, 0])[2]), near(r2, prev.get(sh, [0, 0, 0])[2])
    # sword arm and katana
    ax = (HILT_END - TSUBA) / np.linalg.norm(HILT_END - TSUBA)
    slide = float(pose.get("slide", 0.0))
    w = fk(v, root)
    if "kat" in pose:   # drawn: the arm at its angle, the katana turned about the grip
        v["arm_back"][2] = near(pose.get("arm", ARM0) - wang(w, "torso") - ARM0, prev.get("arm_back", [0, 0, 0])[2])
        w = fk(v, root)
        r = near(pose["kat"] - wang(w, "hand_hilt") - A0, prev.get("hilt", [0, 0, 0])[2])
        c, si = math.cos(math.radians(r)), math.sin(math.radians(r))
        v["hilt"] = [(c * ax[0] - si * ax[1]) * slide, (si * ax[0] + c * ax[1]) * slide, r, 1.0, 1.0]
    else:   # sheathed: the katana rides with the scabbard (the hip), the sword hand follows it
        wh = w["scabbard"] @ np.linalg.inv(W0["scabbard"]) @ W0["hilt"]
        wh = wh @ mat(ax * slide, 0.0)
        g = wh[:2, 2]
        sh = wpt(w, "arm_back", PIV["arm_back"])
        v["arm_back"][2] = near(math.degrees(math.atan2(*(g - sh)[::-1])) - wang(w, "torso") - ARM0, prev.get("arm_back", [0, 0, 0])[2])
        w = fk(v, root)
        loc = np.linalg.inv(w["hand_hilt"]) @ wh
        v["hilt"] = [loc[0, 2], loc[1, 2], near(math.degrees(math.atan2(loc[1, 0], loc[0, 0])), prev.get("hilt", [0, 0, 0])[2]), 1.0, 1.0]
    w = fk(v, root)
    up, lo, hd = "arm_front_upper", "arm_front_lower", "hand_scabbard"
    if pose.get("two"):
        tgt = wpt(w, "hilt", GRIP2)
    elif up not in pose:   # the free hand keeps the scabbard
        tgt = (w["scabbard"] @ np.linalg.inv(W0["scabbard"]) @ np.array([*PIV[hd], 1.0]))[:2]
    else:
        tgt = None
    if tgt is not None:
        o = wpt(w, up, PIV[up])
        l1 = float(np.linalg.norm(PIV[lo] - PIV[up]))
        l2 = float(np.linalg.norm(PIV[hd] - PIV[lo]))
        b1 = math.degrees(math.atan2(*(PIV[lo] - PIV[up])[::-1]))
        b2 = math.degrees(math.atan2(*(PIV[hd] - PIV[lo])[::-1]))
        r1, r2 = ik2(o, l1, l2, b1, b2, tgt, bend_sign(PIV[up], PIV[lo], PIV[hd]), wang(w, "torso"))
        v[up][2], v[lo][2] = near(r1, prev.get(up, [0, 0, 0])[2]), near(r2, prev.get(lo, [0, 0, 0])[2])
    v["_root"] = [root[0], root[1], 0.0, 1.0, 1.0]
    return v


def clip(keys, duration, loop=False, **extra):
    """keys: [(t, pose, ease)]; every part gets a track (rest where a pose leaves it alone)."""
    tracks, prev, vals = {}, {}, []
    for t, pose, ease in keys:
        v = solve(pose, prev)
        prev = v
        vals.append((t, v, ease))
    out = []
    for n in ORDER + ["_root"]:
        ks = []
        for t, v, ease in vals:
            x = v[n]
            ks.append([round(t, 4), round(x[0] * G, 2), round(x[1] * G, 2), round(x[2], 2), round(x[3], 3), round(x[4], 3), ease])
        if all(k[1:6] == [0, 0, 0, 1, 1] for k in ks):
            continue
        out.append({"part": "" if n == "_root" else n, "keys": ks})
    a = {"duration": duration, "loop": loop, "tracks": out}
    a.update(extra)
    a["_vals"] = vals   # for the preview sheet and the baked smears; dropped before rig.json is written
    return a


# ---------------------------------------------------------------- poses
REST = {}
SHEATH = {}
READY = {"hip": (1, 3, 0), "torso": (0, 0, 5), "head": (0, 0, -4), "feet": {}, "ponytail": (0, 0, -4), "ribbon": (0, 0, -6), "kusazuri_front": (0, 0, 3)}


def merge(*ps):
    r = {}
    for p in ps:
        for k, x in p.items():
            r[k] = dict(r.get(k, {}), **x) if isinstance(x, dict) and isinstance(r.get(k), dict) else x
    return r


def cut(hip, torso, arm, kat, hair=0.0, slide=0.0, two=False, head=None, feet=None, front_arm=None, root=None):
    p = {"hip": hip, "torso": (0, 0, torso), "head": (0, 0, -torso * 0.6 if head is None else head), "arm": arm, "kat": kat, "slide": slide,
         "ponytail": (0, 0, hair), "ribbon": (0, 0, hair * 1.5), "sode_front": (0, 0, hair * 0.3), "sode_back": (0, 0, hair * 0.3),
         "kusazuri_front": (0, 0, -hair * 0.25), "kusazuri_back": (0, 0, -hair * 0.2), "kusazuri_center": (0, 0, -hair * 0.2)}
    if two:
        p["two"] = True
    if feet:
        p["feet"] = feet
    if front_arm:
        p["arm_front_upper"] = (0, 0, front_arm[0])
        p["arm_front_lower"] = (0, 0, front_arm[1])
    if root:
        p["root"] = root
    return p


def anims():
    A = {}
    # idle: breath, hair and armour sway, a blink (waves on top of the rest pose; the eyes stay shut only at the blink)
    A["idle"] = {"duration": 2.0, "loop": True, "tracks": [
        {"part": "torso", "wave": {"dy": 0.8 * G, "rot": -0.8, "phase": 0.0}},
        {"part": "head", "wave": {"rot": 1.2, "dy": 0.2 * G, "phase": 0.08}},
        {"part": "ponytail", "wave": {"rot": 5.0, "phase": 0.18}},
        {"part": "ribbon", "wave": {"rot": 8.0, "phase": 0.3}},
        {"part": "sode_front", "wave": {"rot": 3.0, "phase": 0.12}},
        {"part": "sode_back", "wave": {"rot": -2.5, "phase": 0.15}},
        {"part": "arm_front_upper", "wave": {"rot": 1.0, "phase": 0.1}},
        {"part": "arm_back", "wave": {"rot": -0.8, "phase": 0.1}},
        {"part": "kusazuri_front", "wave": {"rot": 2.0, "phase": 0.25}},
        {"part": "kusazuri_center", "wave": {"rot": 1.5, "phase": 0.28}},
        {"part": "kusazuri_back", "wave": {"rot": -1.5, "phase": 0.3}},
        {"part": "eyes", "keys": [[0, 0, 0, 0, 0, 0, "l"], [1.30, 0, 0, 0, 0, 0, "l"], [1.31, 0, 0, 0, 1, 1, "l"], [1.40, 0, 0, 0, 1, 1, "l"], [1.41, 0, 0, 0, 0, 0, "l"], [2.0, 0, 0, 0, 0, 0, "l"]]},
    ]}
    # telegraph: iaido ready, knees bent, the thumb frees the blade a little (koiguchi)
    A["telegraph"] = clip([(0, REST, "s"), (0.16, merge(READY, {"slide": 2.5}), "o"), (0.4, merge(READY, {"slide": 3}), "s")],
                          0.4, ramp="fire")
    # strike: the draw-cut (the dash ends on it), follow-through, chiburi flick, back into the scabbard
    A["strike"] = clip([
        (0, merge(READY, {"slide": 3}), "s"),
        (0.035, cut((4, 3, 0), 8, 40, 60, hair=-8, slide=14), "l"),
        (0.075, cut((7, 4, 0), 13, -12, -6, hair=-18, front_arm=(28, 10)), "o"),
        (0.17, cut((7, 4, 0), 12, -4, 8, hair=-12, front_arm=(30, 12)), "s"),
        (0.30, cut((4, 3, 0), 6, 30, 55, hair=-4, front_arm=(12, 4)), "s"),
        (0.42, {"hip": (2, 2, 0), "torso": (0, 0, 3), "slide": 10, "ponytail": (0, 0, 2)}, "s"),
        (0.52, REST, "s"),
    ], 0.52, ramp="fire", fx={"sparks": [[0, 0], [0.06, 0.8], [0.2, 0]]})
    # parry: an upright block at chest height on contact, then carried over the head and held, burning
    block = cut((-2, 3, 0), -4, -20, -84, hair=6, front_arm=(-10, -20))
    raised = cut((-1, 1, 0), -8, -100, -168, hair=4, two=True, head=-10)
    A["parry"] = clip([(0, block, "o"), (0.08, block, "s"), (0.24, raised, "o"), (0.62, raised, "s")], 0.62, ramp="spark", blend=0.0,
                      fx={"sparks": [[0, 0], [0.08, 0], [0.09, 2.0], [0.2, 0]]})
    # counter: from the raised katana, coil, ONE two-handed chop with a lunge, hold, flick, sheathe
    coil = cut((-3, 2, 0), -14, -112, -190, hair=8, two=True, head=-12)
    chop = cut((10, 8, 0), 22, 25, 35, hair=-20, two=True, head=8, feet={"front": (-2, 0)})
    A["counter"] = clip([(0, raised, "s"), (0.12, raised, "s"), (0.19, coil, "s"), (0.26, chop, "o"), (0.45, merge(chop, {"kat": 40}), "s"),
                         (0.62, cut((5, 4, 0), 8, 35, 70, hair=-6), "s"), (0.78, REST, "s")], 0.78, ramp="fire",
                        fx={"flame": [[0, 1.2], [0.19, 1.6], [0.26, 2.2], [0.6, 0.4], [0.78, 0]], "sparks": [[0, 0.6], [0.19, 1.0], [0.26, 2.4], [0.6, 0]]})
    # dodge: a quick hop back, leaning away, the hair thrown forward
    A["parry_dodge"] = clip([(0, REST, "s"), (0.08, {"root": (-10, -3), "hip": (0, 2, 0), "torso": (0, 0, -9), "head": (0, 0, -6), "ponytail": (0, 0, 16), "ribbon": (0, 0, 22),
                                                     "arm_front_upper": (0, 0, -12), "feet": {"front": (-3, -3), "back": (-2, -4)}}, "o"),
                             (0.2, {"root": (-14, 0), "hip": (0, 4, 0), "torso": (0, 0, -5), "head": (0, 0, -3), "ponytail": (0, 0, 8), "ribbon": (0, 0, 12)}, "s"),
                             (0.4, REST, "s")], 0.4, ramp="fire")
    # hurt: thrown back by the blow, then settling
    A["hurt"] = clip([(0, REST, "s"), (0.07, {"hip": (-4, 1, 0), "torso": (0, 0, -13), "head": (0, 0, -12), "ponytail": (0, 0, 20), "ribbon": (0, 0, 26),
                                              "arm_front_upper": (0, 0, -16), "arm_front_lower": (0, 0, -10), "sode_front": (0, 0, -8), "sode_back": (0, 0, 6)}, "o"),
                      (0.2, {"hip": (-2, 2, 0), "torso": (0, 0, -5), "head": (0, 0, -4), "ponytail": (0, 0, 8), "ribbon": (0, 0, 10)}, "s"), (0.42, REST, "s")], 0.42, ramp="fire")
    # Xích Hỏa Liên Trảm: draw-cut, rising cut, two-handed overhead chop, flick, sheathe (the blade burns)
    A["skill_chain"] = clip([
        (0, merge(READY, {"slide": 3}), "s"),
        (0.03, cut((4, 3, 0), 8, 40, 60, hair=-8, slide=14), "l"),
        (0.07, cut((7, 4, 0), 13, -12, -6, hair=-18, front_arm=(28, 10)), "o"),
        (0.14, cut((5, 5, 0), 16, 50, 110, hair=-14, front_arm=(24, 8)), "s"),
        (0.21, cut((6, 2, 0), 2, -80, -60, hair=-10, front_arm=(20, 6)), "o"),
        (0.30, cut((2, 1, 0), -10, -110, -185, hair=6, two=True, head=-10), "s"),
        (0.37, cut((11, 8, 0), 24, 30, 40, hair=-22, two=True, head=8, feet={"front": (-2, 0)}), "o"),
        (0.50, cut((10, 8, 0), 22, 35, 48, hair=-14, two=True, head=8, feet={"front": (-2, 0)}), "s"),
        (0.58, {"hip": (4, 3, 0), "torso": (0, 0, 6), "slide": 10, "ponytail": (0, 0, -2)}, "s"),
        (0.66, REST, "s"),
    ], 0.66, ramp="fire", fx={"flame": [[0, 0.5], [0.3, 1.2], [0.4, 2.0], [0.66, 0.2]],
                              "heat": [[0, 0.2], [0.3, 1.0], [0.66, 0.4]], "sparks": [[0, 0], [0.05, 0], [0.07, 1.6], [0.38, 2.4], [0.6, 0]]})
    # defeated: down on one knee, head bowed, the free hand on the floor
    A["defeated"] = clip([(0, REST, "s"), (0.25, {"hip": (-2, 6, 0), "torso": (0, 0, 14), "head": (0, 0, 12), "ponytail": (0, 0, 10), "feet": {}}, "s"),
                          (0.95, {"hip": (-2, 15, 0), "torso": (0, 0, 26), "head": (0, 0, 22), "ponytail": (0, 0, 18), "ribbon": (0, 0, 20), "arm_front_upper": (0, 0, 30),
                                  "arm_front_lower": (0, 0, 20)}, "s")], 0.95, ramp="fire",
                         fx={"heat": [[0, 1], [0.3, 0.9], [0.95, 0.0, "l"]], "flame": [[0, 0.5], [0.3, 0.3], [0.55, 0]]})
    # every other clip the battle asks for falls back to one of these, so the old HD sprites never show
    for n in ["skill_brand", "skill_grudge", "skill_oath", "skill_ward", "skill_eruption", "skill_rush", "skill_guard", "skill_step", "skill_wave", "skill_pyre",
              "skill_absorb", "skill_riposte", "skill_body", "skill_mark", "skill_sever", "skill_realm"]:
        A[n] = A["skill_chain"]
    A["skill_execute"] = A["counter"]
    for a in A.values():   # the closed-eye layer is shown only by the idle blink
        if not any(t.get("part") == "eyes" for t in a["tracks"]):
            a["tracks"].append({"part": "eyes", "keys": [[0, 0, 0, 0, 0, 0, "l"], [a["duration"], 0, 0, 0, 0, 0, "l"]]})
    return A


TEX = {}


def render(v):
    """The pose in art pixels (nearest, like the art) on a 256 x 200 canvas, art (0, 0) at (64, 40)."""
    from PIL import ImageDraw
    root = v.get("_root", [0, 0])[:2]
    w = fk(v, root)
    can = Image.new("RGBA", (256, 200), (0, 0, 0, 0))
    sx, sy = 64, 40
    for name, tex, parent, piv, z in PARTS:
        if tex is None or abs(v[name][3]) < 1e-3 or abs(v[name][4]) < 1e-3:
            continue
        if tex not in TEX:
            TEX[tex] = Image.open(SRC / "parts" / f"{tex}.png").convert("RGBA")
        im = TEX[tex]
        ss = atlas[tex]["spriteSourceSize"]
        m = np.linalg.inv(w[name])
        # output (X, Y) -> world (X - sx, Y - sy) -> joint local -> rest art (+ pivot) -> texture (- origin)
        a, b, c = m[0, 0], m[0, 1], m[0, 2] + piv[0] - ss["x"] - m[0, 0] * sx - m[0, 1] * sy
        d, e, f = m[1, 0], m[1, 1], m[1, 2] + piv[1] - ss["y"] - m[1, 0] * sx - m[1, 1] * sy
        layer = im.transform(can.size, Image.AFFINE, (a, b, c, d, e, f), resample=Image.NEAREST)
        can.alpha_composite(layer)
    return can


def preview(vals, out):
    from PIL import ImageDraw
    rows = [n for n in ("telegraph", "strike", "parry", "counter", "parry_dodge", "hurt", "skill_chain", "defeated") if n in vals]
    cols = max(len(vals[n]) for n in rows)
    cw, ch = 256 * 2, 200 * 2
    sheet = Image.new("RGB", (cw * cols, ch * len(rows)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    for r, n in enumerate(rows):
        for c, (t, v, _e) in enumerate(vals[n]):
            im = render(v)
            bg = Image.new("RGBA", im.size, (88, 94, 106, 255))
            ImageDraw.Draw(bg).line([(0, 40 + 126), (256, 40 + 126)], fill=(60, 64, 74, 255))
            bg.alpha_composite(im)
            sheet.paste(bg.convert("RGB").resize((cw, ch), Image.NEAREST), (c * cw, r * ch))
            dr.text((c * cw + 6, r * ch + 4), f"{n} {t:.3f}s", fill=(255, 255, 0))
    sheet.save(out)
    print("preview", out, sheet.size)


# ---------------------------------------------------------------- baked smears (pixel slash streaks along the real blade path)
SMEARS = [("strike", 0.035, 0.075), ("counter", 0.19, 0.26), ("skill_chain", 0.03, 0.07), ("skill_chain", 0.14, 0.21), ("skill_chain", 0.30, 0.37)]
MAX_SWEEP = 100.0
FIRE = [(74, 14, 10), (150, 28, 16), (226, 96, 30), (247, 183, 51), (255, 240, 176)]   # dark red .. white-hot


def ease(u, k):
    if k == "l":
        return u
    if k == "i":
        return u ** 3
    if k == "o":
        return 1 - (1 - u) ** 3
    if k == "b":
        c1 = 1.70158
        return 1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2
    return u * u * (3 - 2 * u)


def sample(vals, t):
    """The joint values at time t, interpolated like CutoutRig._sample (the ease of the key a segment ends on)."""
    i = 0
    while i < len(vals) - 1 and t >= vals[i + 1][0]:
        i += 1
    if i >= len(vals) - 1:
        return vals[-1][1]
    t0, v0, _ = vals[i]
    t1, v1, e1 = vals[i + 1]
    u = ease(min(1.0, max(0.0, (t - t0) / max(1e-4, t1 - t0))), e1)
    return {n: [a + (b - a) * u for a, b in zip(v0[n], v1[n])] for n in v0}


def blade_at(v, f):
    w = fk(v, v["_root"][:2])
    return wpt(w, "blade", TSUBA + (TIP - TSUBA) * f)


def bake_smear(vals, t0, t1, n=16):
    """The cut's swept area as pixel art (art px): a crescent thick at the newest end, a white-hot edge on the tip side."""
    from PIL import ImageDraw
    # only the last part of the swing (at most MAX_SWEEP degrees of blade turn), so a big wind-up never draws a near circle
    probe = [t0 + (t1 - t0) * k / 59 for k in range(60)]
    ang = []
    for t in probe:
        v = sample(vals, t)
        d = blade_at(v, 1.0) - blade_at(v, 0.0)
        ang.append(math.degrees(math.atan2(d[1], d[0])))
    acc = [0.0]
    for k in range(1, 60):
        acc.append(acc[-1] + abs(near(ang[k], ang[k - 1]) - ang[k - 1]))
    for k in range(60):
        if acc[-1] - acc[k] <= MAX_SWEEP:
            t0 = probe[k]
            break
    ts = [t0 + (t1 - t0) * k / (n - 1) for k in range(n)]
    vs = [sample(vals, t) for t in ts]
    tip = [blade_at(v, 1.0) for v in vs]
    inner = [blade_at(v, 0.92 - 0.5 * (k / (n - 1))) for k, v in enumerate(vs)]   # thin tail, thick head
    poly = tip + inner[::-1]
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, y0 = int(math.floor(min(xs))) - 2, int(math.floor(min(ys))) - 2
    W, H = int(math.ceil(max(xs))) - x0 + 3, int(math.ceil(max(ys))) - y0 + 3
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in poly], fill=255)
    m = np.asarray(mask) > 0
    out = np.zeros((H, W, 4), np.uint8)
    fade = np.zeros((H, W, 4), np.uint8)
    yy, xx = np.nonzero(m)
    for py, px in zip(yy, xx):
        q = np.array([px + x0 + 0.5, py + y0 + 0.5])
        best = (1e9, 0, 0.0)
        for k in range(n):
            a, b = inner[k], tip[k]
            ab = b - a
            r = float(np.clip(np.dot(q - a, ab) / max(1e-6, np.dot(ab, ab)), 0, 1))
            d = float(np.linalg.norm(a + ab * r - q))
            if d < best[0]:
                best = (d, k, r)
        u = best[1] / (n - 1)
        score = 0.7 * u + 0.45 * best[2] - 0.08
        ci = 0 if score < 0.28 else 1 if score < 0.46 else 2 if score < 0.64 else 3 if score < 0.82 else 4
        out[py, px] = (*FIRE[ci], 255)
        if u > 0.4 and (px + py) % 3 != 0:
            fade[py, px] = (*FIRE[max(0, ci - 1)], 255)
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    out[edge & (out[..., 0] < 200)] = (*FIRE[0], 255)   # a dark-red rim, except on the hot edge
    return Image.fromarray(out), Image.fromarray(fade), (x0, y0)


def add_smears(rig, vals):
    """Each cut gets two parts on the rig root (the full streak, then a broken one as it dies away), hidden in every other clip."""
    shown = {}
    for i, (name, t0, t1) in enumerate(SMEARS):
        full, fade, (x0, y0) = bake_smear(vals[name], t0, t1)
        for kind, im, a, b in (("a", full, t0 + 0.6 * (t1 - t0), t1 + 0.05), ("b", fade, t1 + 0.05, t1 + 0.11)):
            pn = f"smear{i}{kind}"
            im.resize((im.width * G, im.height * G), Image.NEAREST).save(OUT / f"{pn}.png")
            org = [float(G * x0 + OX), float(G * y0 + OY)]
            rig["parts"].append({"name": pn, "texture": f"{pn}.png", "z": 40, "parent": "", "pivot": org, "origin": org})
            shown.setdefault(name, []).append((pn, a, b))
    names = [f"smear{i}{k}" for i in range(len(SMEARS)) for k in "ab"]
    for cname, a in rig["anims"].items():
        own = {pn: (ta, tb) for pn, ta, tb in shown.get(cname, [])}
        have = {t.get("part") for t in a["tracks"]}
        for pn in names:
            if pn in have:
                continue
            d = a["duration"]
            if pn in own:
                ta, tb = own[pn]
                ks = [[0, 0, 0, 0, 0, 0, "l"], [ta - 0.001, 0, 0, 0, 0, 0, "l"], [ta, 0, 0, 0, 1, 1, "l"], [tb, 0, 0, 0, 1, 1, "l"], [tb + 0.001, 0, 0, 0, 0, 0, "l"], [d, 0, 0, 0, 0, 0, "l"]]
            else:
                ks = [[0, 0, 0, 0, 0, 0, "l"], [d, 0, 0, 0, 0, 0, "l"]]
            a["tracks"].append({"part": pn, "keys": ks})


def check_rest():
    """The IK must give the rest pose back for the rest targets (zero rotations), or the knee / elbow side is wrong."""
    v = solve({}, {})
    bad = {n: round(v[n][2], 2) for n in ORDER if abs(v[n][2]) > 0.05 or abs(v[n][0]) > 0.05 or abs(v[n][1]) > 0.05}
    print("rest check (should be empty):", bad)


def main():
    global W0
    W0 = fk({})
    check_rest()
    OUT.mkdir(parents=True, exist_ok=True)
    parts = []
    for name, tex, parent, piv, z in PARTS:
        if tex is None:
            Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(OUT / f"{name}.png")
            origin = piv
        else:
            im = Image.open(SRC / "parts" / f"{tex}.png").convert("RGBA")
            im.resize((im.width * G, im.height * G), Image.NEAREST).save(OUT / f"{name}.png")
            ss = atlas[tex]["spriteSourceSize"]
            origin = np.array([ss["x"], ss["y"]], float)
        parts.append({"name": name, "texture": f"{name}.png", "z": z, "parent": parent,
                      "pivot": [float(G * piv[0] + OX), float(G * piv[1] + OY)], "origin": [float(G * origin[0] + OX), float(G * origin[1] + OY)]})
    ground = [G * 64 + OX, G * 126 + OY]
    # a hero rig's "scale" draws the viewport at that size and its "offset" / "ground" / blade tip are in screen units (RigView, RigFx)
    rig = {"size": SIZE, "scale": DISPLAY, "filter": "linear", "grid": G, "offset": [-ground[0] * DISPLAY, -ground[1] * DISPLAY],
           "ground": [ground[0] * DISPLAY, ground[1] * DISPLAY],
           "blade": {"tip": [float(v) for v in (TIP - TSUBA) * G * DISPLAY]}, "parts": parts, "anims": anims()}
    vals = {n: a.pop("_vals") for n, a in rig["anims"].items() if "_vals" in a}
    for a in rig["anims"].values():
        a.pop("_vals", None)
    add_smears(rig, vals)
    rig["strike_reach"] = 225   # the attack dash stops this far (pt) from the enemy: the blade, not the body, reaches him
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1))
    if len(sys.argv) > 3:
        preview(vals, Path(sys.argv[3]))
    print("parts", len(parts), "anims", len(rig["anims"]), "ground", ground)


if __name__ == "__main__":
    main()
