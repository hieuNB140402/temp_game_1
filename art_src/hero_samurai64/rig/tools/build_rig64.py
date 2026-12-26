"""Build the 64 x 64 chibi samurai (~/Downloads/samurai_godot_rig, copied to ../../source) as a hero CutoutRig.

python -I build_rig64.py <source dir> <out rig dir> [G, default 6] [preview.png]

G = rig px per art px: 6 = x1.5 (5 pt, the owner's choice 2026-12-19); 4 draws one art pixel like Malvok's (x1, 3.3 pt). The parts stay pixel for pixel.
Poses are in art px and degrees (y down, positive rotation clockwise, he faces right):
  part: (dx, dy, rot[, sx, sy])     extra on top of what the solver sets
  "hand": (dx, dy)  the sword hand, from its rest place on the hilt (world; moves with the pelvis offset and "root")
  "reach": (drawn) the sword arm straight out at this world angle, instead of "hand"
  "kat":  world angle of the blade, tsuba -> tip (0 forward, -90 up, 90 down), unwrapped: from one key to the next the blade turns through the
          numbers in between (172 -> -4 sweeps down and under, -175 -> 30 goes up and over); sheathed = 154. No "kat" = sheathed (rides the scabbard)
  "slide": sheathed only, how far the hilt is pulled out along the blade (px)
  "two":  the free hand joins the hilt; else it keeps the scabbard mouth
  "feet": {"r": (dx, dy), "l": (dx, dy)} ankle offsets; the legs are solved with two-bone IK, the feet kept flat
  "root": (dx, dy) the whole body
"""
import shutil, json
import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
G = int(sys.argv[3]) if len(sys.argv) > 3 else 6
DISPLAY = 0.8271      # the enemy rigs' display scale: G 4 = Malvok's pixel, G 6 = x1.5
OX = OY = 40 * G      # art (0, 0) in the rig; the rig covers art -40 .. 104 both ways (room for the swings)
SIZE = 144 * G
atlas = json.loads((SRC / "atlas.json").read_text())["frames"]
skel = {b["name"]: b for b in json.loads((SRC / "skeleton.json").read_text())["bones"]}


def piv(n):
    p = skel[n]["sprite_pivot_px"]
    return np.array([p["x"], p["y"]], float)


TSUBA, TIP, HILT_END = np.array([33.5, 36.2]), np.array([14.0, 45.5]), np.array([44.5, 32.5])
GRIP = np.array([39.5, 34.2])       # the sword hand (forearm_l) on the hilt at rest
GRIP2 = np.array([43.5, 32.8])      # where the free hand takes the hilt (by the pommel) for a two-handed cut
HAND_R = np.array([31.0, 37.3])     # the free hand (forearm_r) at the scabbard mouth
ANKLE = {"r": piv("foot_r"), "l": piv("foot_l")}
LEG = {"r": ("thigh_r", "shin_r", "foot_r"), "l": ("thigh_l", "shin_l", "foot_l")}

BLADE_IN_Z = 11                     # the same blade while it goes home: drawn just under the scabbard, so the steel really disappears into it (noto())
# name, texture, parent, pivot (art), z.  The katana is split: the hilt rides the sword hand, the blade (on the hilt) is hidden in the
# scabbard at rest and drawn over the body (clip "z") when out; it is scaled to 0 at the sheathed keys of a drawn clip.
PARTS = [(n, n, (skel[n]["parent"] if skel[n]["parent"] != "root" else ""), piv(n), int(skel[n]["attachment"]["z_index"]))
         for n in skel if n not in ("root", "katana")]
PARTS += [("hilt", "hilt", "forearm_l", TSUBA, 17), ("blade", "blade", "hilt", TSUBA, 11), ("blade_in", "blade", "hilt", TSUBA, BLADE_IN_Z)]
PIV = {p[0]: p[3] for p in PARTS}
PAR = {p[0]: p[2] for p in PARTS}
ORDER = [p[0] for p in PARTS]
TOPO = []
while len(TOPO) < len(ORDER):
    for n in ORDER:
        if n not in TOPO and (PAR[n] == "" or PAR[n] in TOPO):
            TOPO.append(n)
A0 = math.degrees(math.atan2(*(TIP - TSUBA)[::-1]))   # rest blade angle (about 154)
BLADE_Z = {"blade": 17}


def rest(n):
    return PIV[n] - (PIV[PAR[n]] if PAR[n] else np.zeros(2))


def mat(d, rot, sx=1.0, sy=1.0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.array([[c * sx, -s * sy, d[0]], [s * sx, c * sy, d[1]], [0, 0, 1.0]])


def fk(v, root=(0.0, 0.0)):
    w = {"": mat(root, 0.0)}
    for n in TOPO:
        x = v.get(n, [0, 0, 0, 1, 1])
        w[n] = w[PAR[n]] @ mat(rest(n) + np.array(x[:2]), x[2], x[3], x[4])
    return w


def wpt(w, n, p):
    return (w[n] @ np.array([*(np.asarray(p) - PIV[n]), 1.0]))[:2]


def wang(w, n):
    return math.degrees(math.atan2(w[n][1, 0], w[n][0, 0]))


def near(a, ref):
    return a + 360.0 * round((ref - a) / 360.0)


def ik2(origin, l1, l2, b1, b2, target, bend, parent_ang):
    d = np.asarray(target) - origin
    dist = float(np.clip(np.linalg.norm(d), abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3))
    base = math.degrees(math.atan2(d[1], d[0]))
    a = math.degrees(math.acos((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))
    k_ang = base + bend * a
    knee = origin + l1 * np.array([math.cos(math.radians(k_ang)), math.sin(math.radians(k_ang))])
    a2 = math.degrees(math.atan2(*(np.asarray(target) - knee)[::-1]))
    rot1 = k_ang - parent_ang - b1
    return rot1, a2 - (parent_ang + rot1) - b2


def bend_sign(o, k, e):
    cr = (k - o)[0] * (e - k)[1] - (k - o)[1] * (e - k)[0]
    return -1.0 if cr > 0 else 1.0


def chain(v, w, up, lo, end_rest, target, prev):
    """Two-bone IK: rotate up / lo so the rest point end_rest (carried by lo) reaches target."""
    o = wpt(w, up, PIV[up])
    l1, l2 = float(np.linalg.norm(PIV[lo] - PIV[up])), float(np.linalg.norm(end_rest - PIV[lo]))
    b1 = math.degrees(math.atan2(*(PIV[lo] - PIV[up])[::-1]))
    b2 = math.degrees(math.atan2(*(end_rest - PIV[lo])[::-1]))
    r1, r2 = ik2(o, l1, l2, b1, b2, target, bend_sign(PIV[up], PIV[lo], end_rest), wang(w, PAR[up]) if PAR[up] else 0.0)
    v[up][2], v[lo][2] = near(r1, prev.get(up, [0, 0, 0])[2]), near(r2, prev.get(lo, [0, 0, 0])[2])


W0 = None


def rot_sum(v, n):
    """The world turn of joint n: the sum of its own and its parents' rotations (each kept continuous by near())."""
    t = 0.0
    while n:
        t += v[n][2]
        n = PAR[n]
    return t


def solve(pose, prev):
    v = {n: [0.0, 0.0, 0.0, 1.0, 1.0] for n in ORDER}
    for n, x in pose.items():
        if n in v and n not in ("blade", "blade_in"):
            x = list(x) if len(x) >= 5 else list(x) + [1.0, 1.0]
            v[n] = [float(c) for c in x]
    root = np.array(pose.get("root", (0.0, 0.0)), float)
    for side, (th, sh, ft) in LEG.items():   # planted ankles, feet kept flat
        w = fk(v, root)
        tgt = ANKLE[side] + np.array(pose.get("feet", {}).get(side, (0.0, 0.0))) + root
        chain(v, w, th, sh, ANKLE[side], tgt, prev)
        w = fk(v, root)
        v[ft][2] += -(wang(w, sh) - wang(W0, sh))
        if side in pose.get("knee", {}):   # this leg gives way: (share, thigh, shin, foot), the two bones' world directions (90 down, 180 back) and the foot's turn
            u, d1, d2, fr = pose["knee"][side]
            w, dirs = fk(v, root), []
            for a, b, d in ((PIV[th], PIV[sh], d1), (PIV[sh], ANKLE[side], d2)):
                dirs.append(d - math.degrees(math.atan2(*(b - a)[::-1])))
            t1, t2 = dirs[0] - wang(w, PAR[th]), dirs[1] - dirs[0]
            v[th][2] += (near(t1, v[th][2]) - v[th][2]) * u
            v[sh][2] += (near(t2, v[sh][2]) - v[sh][2]) * u
            v[ft][2] += (near(fr - dirs[1], v[ft][2]) - v[ft][2]) * u
    w = fk(v, root)
    body = root + np.array(v["pelvis"][:2])
    if "kat" in pose:   # drawn: the grip at the hand target, the blade at its angle
        r = pose["kat"] - A0   # as authored, unwrapped: the keys' numbers say which way the blade turns
        tgt = GRIP + np.array(pose.get("hand", (0.0, 0.0))) + body
        if "reach" in pose:   # the arm thrown out straight at that world angle (the hand at 96 % of the arm's length from the shoulder)
            sh = wpt(w, "upper_arm_l", PIV["upper_arm_l"])
            arm = float(np.linalg.norm(PIV["forearm_l"] - PIV["upper_arm_l"]) + np.linalg.norm(GRIP - PIV["forearm_l"]))
            ra = math.radians(pose["reach"])
            tgt = sh + 0.96 * arm * np.array([math.cos(ra), math.sin(ra)])
        wk = mat(tgt - mat((0, 0), r)[:2, :2] @ (GRIP - TSUBA), r)
        v["_kat"] = [0, 0, r, 1, 1]
    else:               # sheathed: the katana rides the scabbard, pulled out by "slide"
        ax = (TSUBA - TIP) / np.linalg.norm(TSUBA - TIP)
        wk = w["scabbard"] @ np.linalg.inv(W0["scabbard"]) @ W0["hilt"] @ mat(ax * float(pose.get("slide", 0.0)), 0.0)
        tgt = (wk @ np.array([*(GRIP - TSUBA), 1.0]))[:2]
        r = rot_sum(v, "scabbard")
        v["_kat"] = [0, 0, r, 1, 1]
    chain(v, w, "upper_arm_l", "forearm_l", GRIP, tgt, prev)
    w = fk(v, root)
    loc = np.linalg.inv(w["forearm_l"]) @ wk
    rh = rest("hilt")
    # the hilt's own turn = the blade's world turn (kept continuous key to key) minus the arm's, so a sweep goes the way the keys say, never the short way round
    v["hilt"] = [loc[0, 2] - rh[0], loc[1, 2] - rh[1], r - rot_sum(v, "forearm_l"), 1.0, 1.0]
    if "blade" in pose:
        v["blade"] = [0.0, 0.0, 0.0] + list(pose["blade"])
    v["blade_in"] = [0.0, 0.0, 0.0] + list(pose.get("blade_in", (0.0, 0.0)))
    w = fk(v, root)
    if "upper_arm_r" not in pose:   # the free hand: on the hilt for a two-handed cut, else at the scabbard mouth
        tgt = wpt(w, "hilt", GRIP2) if pose.get("two") else (w["scabbard"] @ np.linalg.inv(W0["scabbard"]) @ np.array([*HAND_R, 1.0]))[:2]
        chain(v, w, "upper_arm_r", "forearm_r", HAND_R, tgt, prev)
    v["_root"] = [root[0], root[1], 0.0, 1.0, 1.0]
    return v


def clip(keys, duration, loop=False, **extra):
    vals, prev = [], {}
    for t, pose, ease in keys:
        prev = solve(pose, prev)
        vals.append((t, prev, ease))
    out = []
    for n in ORDER + ["_root"]:
        ks = [[round(t, 4), round(v[n][0] * G, 2), round(v[n][1] * G, 2), round(v[n][2], 2), round(v[n][3], 3), round(v[n][4], 3), e] for t, v, e in vals]
        if all(k[1:6] == [0, 0, 0, 1, 1] for k in ks):
            continue
        out.append({"part": "" if n == "_root" else n, "keys": ks})
    a = {"duration": duration, "loop": loop, "tracks": out}
    a.update(extra)
    a["_vals"], a["_keys"] = vals, keys
    return a


def bake(vals):
    out = []
    for n in ORDER + ["_root"]:
        ks = [[round(t, 4), round(v[n][0] * G, 2), round(v[n][1] * G, 2), round(v[n][2], 2), round(v[n][3], 3), round(v[n][4], 3), e] for t, v, e in vals]
        if not all(k[1:6] == [0, 0, 0, 1, 1] for k in ks):
            out.append({"part": "" if n == "_root" else n, "keys": ks})
    return out


def unwind(vals, at):
    """A joint that ends the clip whole turns away from the standing pose would spin back while the game blends to idle: the turns are taken off in 0.1 ms at `at`, where nothing is seen to move."""
    off = {n: 360.0 * round(vals[-1][1][n][2] / 360.0) for n in ORDER}
    if not any(off.values()):
        return vals
    i = next(k for k, x in enumerate(vals) if x[0] >= at - 1e-6)
    less = lambda v: {n: ([x[0], x[1], x[2] - off.get(n, 0.0)] + list(x[3:])) for n, x in v.items()}
    return vals[:i + 1] + [(vals[i][0] + 0.0001, less(vals[i][1]), "l")] + [(t, less(v), e) for t, v, e in vals[i + 1:]]


def merge(*ps):
    r = {}
    for p in ps:
        for k, x in p.items():
            r[k] = dict(r.get(k, {}), **x) if isinstance(x, dict) and isinstance(r.get(k), dict) else x
    return r


def lerp_pose(a, b, u):
    """Between two poses: every number, a missing part counts as rest."""
    out = {}
    for k in set(a) | set(b):
        x, y = a.get(k), b.get(k)
        if k == "two":
            if x or y: out[k] = True
        elif isinstance(x, dict) or isinstance(y, dict):
            out[k] = {j: tuple(p + (q - p) * u for p, q in zip((x or {}).get(j, (0.0,) * 9), (y or {}).get(j, (0.0,) * 9))) for j in set(x or {}) | set(y or {})}
        elif isinstance(x, (tuple, list)) or isinstance(y, (tuple, list)):
            n = max(len(x or ()), len(y or ())); f = lambda z: tuple(z or ()) + (0.0, 0.0, 0.0, 1.0, 1.0)[len(z or ()):n]
            out[k] = tuple(p + (q - p) * u for p, q in zip(f(x), f(y)))
        else:
            x, y = (y if x is None and k in ("kat", "reach") else x or 0.0), (x if y is None and k in ("kat", "reach") else y or 0.0)
            out[k] = x + (y - x) * u
    return out


def pose_at(keys, t):
    for (t0, a, _), (t1, b, e) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp_pose(a, b, ease(min(1.0, max(0.0, (t - t0) / max(1e-4, t1 - t0))), e))
    return keys[-1][1]


BLEN = float(np.linalg.norm(TIP - TSUBA))


def noto(a, click, aim=0.13, find=0.035, slide=0.17, scab=None):
    """The sheathing of every clip (the owner's call, 2026-12-24: "Dut logic tu mui kiem den het thanh kiem"): from the last drawn pose the point swings down under him
    to the scabbard's mouth (aim s), finds it (find s), and the whole blade goes in along the scabbard's line, its full length, behind the scabbard's picture (slide s):
    the guard meets the mouth at `click`. The body keeps the clip's own moves; only the sword arm and the steel are laid over it."""
    keys = a["_keys"]
    last = max(i for i, k in enumerate(keys) if "kat" in k[1] and k[1].get("blade", (1.0, 1.0))[0] > 0.02)
    t1, t2, t0 = click - slide - find, click - slide, click - slide - find - aim
    drop = lambda p: {k: x for k, x in p.items() if k not in ("kat", "hand", "two", "reach", "blade", "slide", "upper_arm_r", "forearm_r", "upper_arm_l", "forearm_l", "hilt")}      # both arms are worked out here
    was = sample(a["_vals"], t0)
    body = [(t, drop(p), e) for t, p, e in keys]
    p0 = pose_at(keys[:last + 1], t0)
    w = fk(was, was["_root"][:2]); q0 = wpt(w, "hilt", TSUBA); k0 = near(rot_sum(was, "hilt") + A0, p0["kat"])      # where the sword really is at that moment
    kl = near(keys[last][1]["kat"], k0) if abs(near(keys[last][1]["kat"], k0) - keys[last][1]["kat"]) < 1 else keys[last][1]["kat"]
    turn = scab if scab is not None else keys[min(last + 1, len(keys) - 1)][1].get("scabbard", (0, 0, 0))[2]
    s0 = p0.get("scabbard", (0, 0, 0))[2]
    out = [k for k in keys if k[0] < t0 - 1e-4]
    n = int(round((click - t0) * 120)); reach = 0.0
    for i in range(n + 1):
        t = t0 + (click - t0) * i / n; b = pose_at(body, t); u = min(1.0, (t - t0) / aim); u = u * u * (3 - 2 * u)
        b["scabbard"] = (0.0, 0.0, s0 + (turn - s0) * u - 5.0 * math.sin(math.pi * min(1.0, (t - t0) / (click - t0))))      # the free hand brings the mouth up to the point
        b["head"] = tuple(np.array(tuple(b.get("head", (0, 0, 0)))[:3]) + (0, 0, 6.0 * u * (1 - max(0.0, (t - t2) / slide) * 0.6)))                                         # his eyes on it
        v = solve(dict(b, blade=(0.0, 0.0)), {}); w = fk(v, v["_root"][:2]); m = w["scabbard"] @ np.linalg.inv(W0["scabbard"]); mouth = (m @ np.array([*TSUBA, 1.0]))[:2]
        ang = near(A0 + rot_sum(v, "scabbard"), kl); d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        z = max(0.0, (t - t2) / slide); s = 1.0 - (z * z * (3 - 2 * z) * 0.55 + z ** 3 * 0.45); q = mouth - d * BLEN * s; k = ang
        if u < 1.0:
            k = k0 + (ang - k0) * u; tip1 = mouth; dk = np.array([math.cos(math.radians(k)), math.sin(math.radians(k))]); r0 = q0 + dk * BLEN; q = q0 + (q - q0) * u + np.array([1.5, -3.5]) * math.sin(math.pi * u)      # the hand goes out and up while the point comes under
        r = k - A0; grip = q + mat((0, 0), r)[:2, :2] @ (GRIP - TSUBA); root = np.array(b.get("root", (0.0, 0.0))) + np.array(tuple(b.get("pelvis", (0, 0, 0)))[:2]); inn = t >= t1 - 1e-6
        p = dict(b, kat=k, hand=tuple(float(c) for c in grip - GRIP - root), blade=(0.0, 0.0) if inn else (1.0, 1.0), blade_in=(1.0, 1.0) if inn else (0.0, 0.0))
        v = solve(p, {}); w = fk(v, v["_root"][:2]); reach = max(reach, float(np.linalg.norm(wpt(w, "forearm_l", GRIP) - grip)))
        out.append((t, p, "l"))
    first = True
    for j in range(5):                                                               # the guard on the mouth, the hand settles
        t = click + 0.0015 + 0.02 * j; b = pose_at(body, t); b.update(slide=max(0.0, 0.9 - 0.3 * j), blade=(0.0, 0.0)); b.setdefault("scabbard", (0.0, 0.0, 0.0)); c = pose_at(body, t).get("scabbard", (0, 0, 0))[2]; b["scabbard"] = (0.0, 0.0, turn + (c - turn) * j / 4)
        if t < a["duration"] - 0.004: out.append((t, b, "l"))
    out += [(t, dict(p, blade=(0.0, 0.0)), e) for t, p, e in keys if t > out[-1][0] + 0.004 and "kat" not in p]
    vals = clip(out, a["duration"])["_vals"]
    arms, prev = ("upper_arm_r", "forearm_r"), None
    from_t, held = t0, was
    for (ta, va, _a), (tb, vb, _b) in zip(vals, vals[1:]):      # a two-handed cut lets go of the hilt in one frame just before: that hand travels too
        if t0 - 0.12 < ta < t0 + 1e-4 and tb - ta < 0.035 and abs(near(vb["upper_arm_r"][2], va["upper_arm_r"][2]) - va["upper_arm_r"][2]) > 40:
            from_t, held = ta, va
    for t, v, _e in vals:
        if t < from_t - 1e-4:
            continue
        u = min(1.0, (t - from_t) / (aim * 0.9)); u = u * u * (3 - 2 * u)
        for m in ORDER:                      # every joint goes on from where it was, the short way: no arm turns a full circle
            ref = (prev or held)[m][2]; v[m][2] = near(v[m][2], ref)
            if m in arms and u < 1.0:        # the free arm leaves the clip's last drawn pose smoothly
                goal = near(v[m][2], held[m][2]); v[m][2] = held[m][2] + (goal - held[m][2]) * u
        prev = v
    vals = unwind(vals, click + 0.0015)
    c = bake(vals)
    a["tracks"], a["_vals"], a["_keys"] = [dict(k, keys=thin(k["keys"])) for k in c], vals, out
    return reach


# clip: (the click, options). The click is where the hs_sheathe cue goes (data/audio.json: 30 ms before it).
NOTO = {"basic_twin": (1.08, {}), "skill_chain3": (1.26, {}), "skill_wave2": (1.18, {}), "skill_riposte": (1.24, {}), "skill_pyre": (1.76, {}), "skill_absorb": (1.34, {}), "skill_body": (1.35, {}),
        "skill_guard": (1.40, {}), "skill_mark": (0.80, {"aim": 0.10, "slide": 0.14}), "skill_step": (1.21, {}), "skill_step_home": (0.57, {}), "skill_sever_home": (0.57, {}), "counter": (0.75, {"aim": 0.10, "slide": 0.14}), "counter_air": (1.05, {"aim": 0.10, "slide": 0.14}),
        "skill_realm": (2.10, {}), "skill_execute": (2.66, {}), "enter": (1.96, {}), "morning": (4.9, {"aim": 0.42, "find": 0.12, "slide": 0.46})}

REST = {}
READY = {"pelvis": (0.5, 1.5, 0), "torso": (0, 0, 4), "head": (0, 0, -3), "ponytail": (0, 0, -4), "tasset_c": (0, 0, 3), "slide": 1.5}
HID = {"blade": (0.0, 0.0)}   # the blade is in the scabbard (a drawn clip's sheathed keys)


def cut(pelvis, torso, hand, kat, hair=0.0, two=False, head=None, feet=None, root=None):
    p = {"pelvis": pelvis, "torso": (0, 0, torso), "head": (0, 0, -torso * 0.6 if head is None else head), "hand": hand, "kat": kat,
         "ponytail": (0, 0, hair), "sode_r": (0, 0, hair * 0.3), "sode_l": (0, 0, hair * 0.3),
         "tasset_r": (0, 0, -hair * 0.25), "tasset_l": (0, 0, -hair * 0.2), "tasset_c": (0, 0, -hair * 0.2)}
    if two:
        p["two"] = True
    if feet:
        p["feet"] = feet
    if root:
        p["root"] = root
    return p


def anims():
    A = {}
    A["idle"] = {"duration": 2.0, "loop": True, "tracks": [
        *({"part": n, "keys": [[0.0, 0, 0, 0, 0.0, 0.0, "l"], [2.0, 0, 0, 0, 0.0, 0.0, "l"]]} for n in ("blade", "blade_in")),      # both blades are in the scabbard: they showed under it in mid breath
        {"part": "torso", "wave": {"dy": 0.5 * G, "rot": -0.8, "phase": 0.0}},
        {"part": "head", "wave": {"rot": 1.5, "dy": 0.25 * G, "phase": 0.08}},
        {"part": "ponytail", "wave": {"rot": 6.0, "phase": 0.18}},
        {"part": "sode_r", "wave": {"rot": 3.0, "phase": 0.12}},
        {"part": "sode_l", "wave": {"rot": -2.5, "phase": 0.15}},
        {"part": "upper_arm_r", "wave": {"rot": 1.2, "phase": 0.1}},
        {"part": "tasset_r", "wave": {"rot": 2.5, "phase": 0.25}},
        {"part": "tasset_c", "wave": {"rot": 2.0, "phase": 0.28}},
        {"part": "tasset_l", "wave": {"rot": -2.0, "phase": 0.3}},
    ]}
    A["telegraph"] = clip([(0, REST, "s"), (0.16, merge(READY, {"slide": 1.2}), "o"), (0.4, READY, "s")], 0.4, ramp="fire")
    # strike: iaido draw-cut (the dash ends on it), follow-through, chiburi flick, back into the scabbard
    A["strike"] = clip([
        (0, merge(READY, HID), "s"),
        (0.035, cut((2, 1.5, 0), 6, (6, -1), 40, hair=-6), "l"),
        (0.075, cut((3, 2, 0), 9, (12, -4), -10, hair=-14), "o"),
        (0.17, cut((3, 2, 0), 8, (11, -3), 2, hair=-9), "s"),
        (0.30, cut((2, 1.5, 0), 5, (8, 1), 50, hair=-4), "s"),
        (0.42, merge({"pelvis": (1, 1, 0), "torso": (0, 0, 2), "slide": 4, "ponytail": (0, 0, 2)}, HID), "s"),
        (0.52, merge(REST, HID), "s"),
    ], 0.52, ramp="fire", z=BLADE_Z, fx={"sparks": [[0, 0], [0.06, 0.8], [0.2, 0]]})
    block = cut((-1, 1.5, 0), -3, (4, -6), -75, hair=5)
    raised = cut((-0.5, 0.5, 0), -6, (2, -16), -150, hair=4, head=-6)
    A["parry"] = clip([(0, block, "o"), (0.08, block, "s"), (0.24, raised, "o"), (0.62, raised, "s")], 0.62, ramp="spark", blend=0.0, z=BLADE_Z,
                      fx={"sparks": [[0, 0], [0.08, 0], [0.09, 2.0], [0.2, 0]]})
    coil = cut((-1.5, 1, 0), -10, (0, -17), -175, hair=7, head=-8)
    chop = cut((4, 3, 0), 14, (12, -2), 30, hair=-16, two=True, head=5, feet={"r": (-1, 0)})
    A["counter"] = clip([(0, raised, "s"), (0.12, raised, "s"), (0.19, coil, "s"), (0.26, chop, "o"), (0.45, merge(chop, {"kat": 40}), "s"),
                         (0.62, cut((2, 2, 0), 5, (8, 1), 60, hair=-5), "s"), (0.78, merge(REST, HID), "s")], 0.78, ramp="fire", z=BLADE_Z,
                        fx={"flame": [[0, 1.0], [0.19, 1.4], [0.26, 2.0], [0.6, 0.4], [0.78, 0]], "sparks": [[0, 0.4], [0.19, 0.8], [0.26, 2.0], [0.6, 0]]})
    A["parry_dodge"] = clip([(0, REST, "s"), (0.08, {"root": (-6, -2), "pelvis": (0, 1, 0), "torso": (0, 0, -8), "head": (0, 0, -6), "ponytail": (0, 0, 16),
                                                     "upper_arm_r": (0, 0, -14), "feet": {"r": (-2, -2), "l": (-1, -3)}}, "o"),
                             (0.2, {"root": (-8, 0), "pelvis": (0, 2, 0), "torso": (0, 0, -4), "head": (0, 0, -3), "ponytail": (0, 0, 8)}, "s"),
                             (0.4, REST, "s")], 0.4, ramp="fire")
    A["hurt"] = clip([(0, REST, "s"), (0.07, {"pelvis": (-2, 0.5, 0), "torso": (0, 0, -11), "head": (0, 0, -10), "ponytail": (0, 0, 20),
                                              "upper_arm_r": (0, 0, -18), "forearm_r": (0, 0, -10), "sode_r": (0, 0, -8), "sode_l": (0, 0, 6)}, "o"),
                      (0.2, {"pelvis": (-1, 1, 0), "torso": (0, 0, -4), "head": (0, 0, -3), "ponytail": (0, 0, 8)}, "s"), (0.42, REST, "s")], 0.42, ramp="fire")
    # Xích Hỏa Liên Trảm: draw-cut, rising cut, overhead two-handed chop, flick, sheathe (the blade burns)
    A["skill_chain"] = clip([
        (0, merge(READY, HID), "s"),
        (0.03, cut((2, 1.5, 0), 6, (6, -1), 40, hair=-6), "l"),
        (0.07, cut((3, 2, 0), 9, (12, -4), -10, hair=-14), "o"),
        (0.14, cut((3, 2.5, 0), 11, (10, 2), 70, hair=-10), "s"),
        (0.21, cut((3, 1, 0), 2, (10, -10), -70, hair=-8), "o"),
        (0.30, cut((1, 0.5, 0), -8, (3, -17), -160, hair=5, head=-6), "s"),
        (0.37, cut((5, 3.5, 0), 15, (13, -1), 35, hair=-18, two=True, head=5, feet={"r": (-1, 0)}), "o"),
        (0.50, cut((5, 3.5, 0), 14, (13, 0), 45, hair=-11, two=True, head=5, feet={"r": (-1, 0)}), "s"),
        (0.58, merge({"pelvis": (2, 1.5, 0), "torso": (0, 0, 4), "slide": 4, "ponytail": (0, 0, -2)}, HID), "s"),
        (0.66, merge(REST, HID), "s"),
    ], 0.66, ramp="fire", z=BLADE_Z, fx={"flame": [[0, 0.4], [0.3, 1.0], [0.4, 1.7], [0.66, 0.2]],
                                         "heat": [[0, 0.2], [0.3, 1.0], [0.66, 0.4]], "sparks": [[0, 0], [0.05, 0], [0.07, 1.4], [0.38, 2.0], [0.6, 0]]})
    # Huyết Hỏa Đao Khí, a double (stays in place): an iaido crouch held while fire leaks from the scabbard mouth -> the draw cut rises "/" on a straight,
    # driven arm and leaves its blade of fire hanging in the air -> the katana circles on overhead into both hands -> the falling diagonal leaves
    # the second: the two make an X that flies at the enemy at 0.60 s and lands at 0.72 s (QI, FxLayers / data/karma_fx.json) -> hold, flick, sheathe.
    crouch = {"pelvis": (-2.5, 5.5, 0), "torso": (0, 0, 19), "head": (0, 0, -11), "ponytail": (0, 0, 16), "sode_l": (0, 0, 6), "sode_r": (0, 0, 5),
              "tasset_c": (0, 0, 7), "tasset_r": (0, 0, -5), "tasset_l": (0, 0, 5), "scabbard": (0, 0, -6), "slide": 2.5, "feet": {"l": (5, 0), "r": (-3, 0)}}
    wide = {"l": (3, 0), "r": (-2, 0)}
    rise = merge(cut((3.5, 1, 0), 3, (0, 0), -46, hair=-15, head=3, feet=wide), {"reach": -42})
    over = cut((0, 1, 0), -10, (2, -17), -152, hair=7, two=True, head=-7, feet=wide)
    fall = cut((4.5, 4, 0), 16, (14, 0), 38, hair=-18, two=True, head=6, feet={"l": (4, 0), "r": (-2, 0)})
    A["skill_wave"] = clip([
        (0, merge(READY, HID), "s"),
        (0.10, merge(crouch, HID), "o"),
        (0.17, merge(crouch, {"pelvis": (-2.2, 5.0, 0), "torso": (0, 0, 18)}, HID), "s"),
        (0.24, merge(crouch, {"pelvis": (-2.8, 6.2, 0), "torso": (0, 0, 21), "head": (0, 0, -12), "slide": 3.5}, HID), "s"),
        (0.26, cut((1.5, 2.5, 0), 12, (8, -2), 150, hair=6, head=-4, feet=wide), "i"),
        (0.285, merge(cut((2.5, 2, 0), 9, (0, 0), 40, hair=-6, feet=wide), {"reach": 14}), "l"),
        (0.31, rise, "o"),
        (0.37, merge(rise, {"kat": -58, "reach": -50, "torso": (0, 0, 1)}), "s"),
        (0.44, over, "s"),
        (0.51, fall, "o"),
        (0.62, merge(fall, {"kat": 46, "pelvis": (4.5, 3.6, 0)}), "s"),
        (0.76, cut((3, 2.5, 0), 9, (12, 0), 52, hair=-6, feet=wide), "s"),
        (0.84, cut((2.5, 2, 0), 7, (10, 1), 80, hair=-3, feet=wide), "o"),
        (0.88, cut((2.5, 2, 0), 7, (10, 1), 66, hair=-2, feet=wide), "s"),
        (0.98, merge({"pelvis": (1, 1.5, 0), "torso": (0, 0, 3), "slide": 4, "ponytail": (0, 0, -2)}, HID), "s"),
        (1.08, merge(REST, HID), "s"),
    ], 1.08, ramp="fire", z=BLADE_Z,
        fx={"flame": [[0, 0], [0.08, 0.6], [0.24, 1.3], [0.26, 1.2], [0.31, 1.6], [0.44, 1.1], [0.51, 1.8], [0.62, 1.2], [0.9, 0.5], [1.0, 0]],
            "sparks": [[0, 0], [0.1, 0.6], [0.24, 1.4], [0.27, 1.6], [0.36, 0.6], [0.5, 1.8], [0.6, 0.8], [0.9, 0.2], [1.08, 0]],
            "heat": [[0, 0], [0.25, 0.6], [0.31, 1.0], [0.9, 0.8], [1.05, 0.2]]})
    # Địa Ngục Xung Kích (motion "pierce": SkillMotion holds him 0.14 s, then he bursts through the enemy and stops 150 behind it at 0.34 s, holds 0.22 s,
    # slides home in 0.3 s): an iaido crouch, the launch bent low with the katana still sheathed, the draw as he passes through, a level cut on a straight arm
    # held behind the enemy while the cut opens on it (FxLayers / data/karma_fx.json), then the flick and the sheathe on the way home.
    low = {"pelvis": (-2, 5, 0), "torso": (0, 0, 20), "head": (0, 0, -10), "ponytail": (0, 0, 14), "sode_l": (0, 0, 5), "sode_r": (0, 0, 4),
           "tasset_c": (0, 0, 6), "tasset_r": (0, 0, -4), "tasset_l": (0, 0, 4), "scabbard": (0, 0, -6), "slide": 2.5, "feet": {"l": (5, 0), "r": (-3, 0)}}
    lunge = {"l": (7, 0), "r": (-5, 0)}
    through = merge(cut((5, 4, 0), 12, (0, 0), -6, hair=-20, head=4, feet=lunge), {"reach": -4})   # the level cut ends on a straight arm
    A["skill_rush"] = clip([
        (0, merge(READY, HID), "s"),
        (0.08, merge(low, HID), "o"),
        (0.14, merge(low, {"pelvis": (-2.4, 5.6, 0), "torso": (0, 0, 22)}, HID), "s"),
        (0.24, merge(low, {"pelvis": (1, 5, 0), "torso": (0, 0, 30), "head": (0, 0, -16), "ponytail": (0, 0, 24), "slide": 3.5,
                           "feet": {"l": (5, -3), "r": (-6, 0)}}, HID), "i"),
        # the draw is level: the blade comes out of the scabbard already pointing at the enemy (it grows from the tsuba, as if turned towards us)
        # and the arm throws it forward along a flat line; no swing from below
        (0.265, merge(cut((2, 4.5, 0), 22, (-1, 2), -2, hair=-8, head=-12, feet={"l": (6, -1), "r": (-6, 0)}), {"blade": (0.2, 0.2)}), "l"),
        (0.30, merge(cut((3, 4.5, 0), 18, (7, 0), -3, hair=-12, head=-8, feet={"l": (6, -1), "r": (-6, 0)}), {"blade": (1.0, 1.0)}), "l"),
        (0.34, through, "o"),
        (0.42, merge(through, {"kat": 3, "reach": 1, "torso": (0, 0, 10)}), "s"),
        (0.56, merge(through, {"kat": 6, "reach": 3, "pelvis": (4, 3.5, 0), "torso": (0, 0, 8)}), "s"),
        (0.64, cut((3, 2.5, 0), 7, (10, 1), 38, hair=-4, feet=wide), "o"),
        (0.70, cut((2.5, 2, 0), 6, (10, 1), 28, hair=-2, feet=wide), "s"),
        (0.78, merge({"pelvis": (1, 1.5, 0), "torso": (0, 0, 3), "slide": 4, "ponytail": (0, 0, -2)}, HID), "s"),
        (0.86, merge(REST, HID), "s"),
    ], 0.86, ramp="fire", z=BLADE_Z,
        fx={"flame": [[0, 0], [0.08, 0.6], [0.22, 1.0], [0.30, 1.2], [0.34, 2.0], [0.5, 1.2], [0.7, 0.4], [0.86, 0]],
            "sparks": [[0, 0], [0.1, 0.4], [0.3, 1.0], [0.34, 2.2], [0.45, 0.8], [0.86, 0]],
            "heat": [[0, 0], [0.3, 0.8], [0.34, 1.2], [0.7, 0.9], [0.86, 0.3]]})
    A["defeated"] = clip([(0, REST, "s"), (0.25, {"pelvis": (-1, 3, 0), "torso": (0, 0, 12), "head": (0, 0, 10), "ponytail": (0, 0, 10)}, "s"),
                          (0.95, {"pelvis": (-1, 7, 0), "torso": (0, 0, 22), "head": (0, 0, 18), "ponytail": (0, 0, 18), "upper_arm_r": (0, 0, 30),
                                  "forearm_r": (0, 0, 20)}, "s")], 0.95, ramp="fire",
                         fx={"heat": [[0, 1], [0.3, 0.9], [0.95, 0.0, "l"]], "flame": [[0, 0.5], [0.3, 0.3], [0.55, 0]]})
    for n in ["skill_guard", "skill_step", "skill_pyre",
              "skill_absorb", "skill_riposte", "skill_body", "skill_mark", "skill_sever", "skill_realm"]:
        A[n] = A["skill_chain"]
    A["skill_execute"] = A["counter"]
    # one file per skill clip, so several skills can be made at once without touching this file: clips/*.py are the approved ones, and
    # RIG_EXTRA_CLIPS (paths joined by os.pathsep) adds work in progress, which replaces an approved file of the same name. Each file runs
    # with this module's helpers and anims()'s locals (A, clip, cut, merge, READY, HID, REST, BLADE_Z, crouch, wide, low, lunge...); it sets
    # A["skill_x"] and may append to SMEARS / QI.
    for n in ("telegraph", "hurt", "parry_dodge", "defeated"):      # the katana stays in the scabbard: its blade must not show under it
        if not any(t["part"] == "blade" for t in A[n]["tracks"]):
            A[n]["tracks"].append({"part": "blade", "keys": [[0.0, 0, 0, 0, 0.0, 0.0, "l"], [A[n]["duration"], 0, 0, 0, 0.0, 0.0, "l"]]})
    for f in clip_files():
        exec(compile(f.read_text(encoding="utf-8"), str(f), "exec"), {**globals(), **locals()})
    if os.environ.get("NOTO", "1") == "1":
        for n, (click, o) in NOTO.items():
            print("noto", n, click, "arm short by", round(noto(A[n], click, **o), 1), "px")
    for n in ("skill_chain", "skill_wave", "skill_rush"):      # replaced by clips/chain.py, wave.py, rush.py (2026-12-22)
        del A[n]
    return A


TOL = (0.03, 0.03, 0.04, 0.002, 0.002)      # rig px, rig px, degrees, scales


def thin(keys):
    """Drop the keys of a baked track that a straight line between their neighbours gives back within TOL."""
    if len(keys) < 3 or any(k[6:] != ["l"] for k in keys):
        return keys
    out, i = [keys[0]], 0
    while i < len(keys) - 1:
        j = i + 1
        while j + 1 < len(keys):
            a, b = keys[i], keys[j + 1]
            span = b[0] - a[0]
            if abs(b[3] - a[3]) > 90 or any(abs(a[c + 1] + (b[c + 1] - a[c + 1]) * (k[0] - a[0]) / span - k[c + 1]) > TOL[c] for k in keys[i + 1:j + 1] for c in range(5)):
                break
            j += 1
        out.append(keys[j])
        i = j
    return out


def smooth_at(keys, t):
    """The value of a channel [(t, value), ...] at t, eased between its keys (the baked clips' channels)."""
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            u = max(0.0, (t - a) / (b - a))
            return va + (vb - va) * u * u * (3 - 2 * u)
    return keys[-1][1]


def quick_at(keys, t, lin=False):
    """Like smooth_at, but keys closer than 0.045 s (a cut) run straight."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            return va + (vb - va) * (u if lin or b - a < 0.045 else u * u * (3 - 2 * u))
    return keys[-1][1]


def road(cfg, t):
    """(share of the way, the moment of the way there it shows): a march clip runs in with cfg["go"] and home between BACK0 and BACK1 on the same steps in reverse."""
    f = t if t <= cfg["BACK0"] else max(0.0, cfg["GO1"] * (1 - (t - cfg["BACK0"]) / (cfg["BACK1"] - cfg["BACK0"])))
    return quick_at(cfg["go"], f, True), f


def road_foot(cfg, side, t):
    """The ankle's place from its rest: planted on the stones by cfg["feet"][side] = [(from, to, x), ...], lifted between."""
    w, f = road(cfg, t)
    b, pl = w * cfg["WAY"] + ANKLE[side][0], cfg["feet"][side]
    for i, (a, z, x) in enumerate(pl):
        if a <= f <= z:
            return x - b, 0.0
        if i + 1 < len(pl) and z < f < pl[i + 1][0]:
            u = (f - z) / (pl[i + 1][0] - z)
            return x + (pl[i + 1][2] - x) * u * u * (3 - 2 * u) - b, -5.5 * math.sin(math.pi * u)
    return pl[-1][2] - b, 0.0


def clip_files():
    extra = [Path(x) for x in os.environ.get("RIG_EXTRA_CLIPS", "").split(os.pathsep) if x.strip()]
    own = sorted((Path(__file__).resolve().parent / "clips").glob("*.py"))
    return [f for f in own if f.name not in {e.name for e in extra}] + extra


# ---------------------------------------------------------------- baked smears (pixel slash streaks along the real blade path)
SMEARS = [("strike", 0.035, 0.075)]      # (clip, from, to[, sweep]); clips/*.py add their own
QI = []   # cuts that leave a blade of fire in the air: their tip path goes to qi.json
MAX_SWEEP = 100.0
FIRE = [(74, 14, 10), (150, 28, 16), (226, 96, 30), (247, 183, 51), (255, 240, 176)]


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
    return wpt(fk(v, v["_root"][:2]), "blade", TSUBA + (TIP - TSUBA) * f)


def bake_smear(vals, t0, t1, n=16, sweep=None):
    from PIL import ImageDraw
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
        if acc[-1] - acc[k] <= (sweep or MAX_SWEEP):
            t0 = probe[k]
            break
    vs = [sample(vals, t0 + (t1 - t0) * k / (n - 1)) for k in range(n)]
    tip = [blade_at(v, 1.0) for v in vs]
    inner = [blade_at(v, 0.92 - 0.5 * (k / (n - 1))) for k, v in enumerate(vs)]
    poly = tip + inner[::-1]
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, y0 = int(math.floor(min(xs))) - 2, int(math.floor(min(ys))) - 2
    W, H = int(math.ceil(max(xs))) - x0 + 3, int(math.ceil(max(ys))) - y0 + 3
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in poly], fill=255)
    m = np.asarray(mask) > 0
    out, fade = np.zeros((H, W, 4), np.uint8), np.zeros((H, W, 4), np.uint8)
    for py, px in zip(*np.nonzero(m)):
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
        if u > 0.5 and best[2] > 0.55:   # the fading frame: a thin tail on the tip side of the newest part, one step cooler (solid, no hatching)
            fade[py, px] = (*FIRE[max(0, ci - 1)], 255)
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    out[edge & (out[..., 0] < 200)] = (*FIRE[0], 255)
    return Image.fromarray(out), Image.fromarray(fade), (x0, y0)


def add_smears(rig, vals):
    shown = {}
    for i, sm in enumerate(SMEARS):
        name, t0, t1 = sm[:3]
        full, fade, (x0, y0) = bake_smear(vals[name], t0, t1, sweep=sm[3] if len(sm) > 3 else None)
        for kind, im, a, b in (("a", full, t0 + 0.6 * (t1 - t0), t1 + 0.05), ("b", fade, t1 + 0.05, t1 + 0.11)):
            pn = f"smear{i}{kind}"
            pinned = Path(__file__).resolve().parent / "clips" / "smears" / f"{name}_{kind}.png"      # an approved drawing the owner kept when its clip was redone
            if pinned.exists():
                shutil.copyfile(pinned, OUT / f"{pn}.png")
            else:
                im.resize((im.width * G, im.height * G), Image.NEAREST).save(OUT / f"{pn}.png")
            org = [float(G * x0 + OX), float(G * y0 + OY)]
            rig["parts"].append({"name": pn, "texture": f"{pn}.png", "z": 40, "parent": "", "pivot": org, "origin": org})
            shown.setdefault(name, []).append((pn, a, b))
    names = [f"smear{i}{k}" for i in range(len(SMEARS)) for k in "ab"]
    for cname, a in rig["anims"].items():
        own = {pn: (ta, tb) for pn, ta, tb in shown.get(cname, [])}
        d = a["duration"]
        for pn in names:
            if pn in own:
                ta, tb = own[pn]
                ks = [[0, 0, 0, 0, 0, 0, "l"], [ta - 0.001, 0, 0, 0, 0, 0, "l"], [ta, 0, 0, 0, 1, 1, "l"], [tb, 0, 0, 0, 1, 1, "l"], [tb + 0.001, 0, 0, 0, 0, 0, "l"], [d, 0, 0, 0, 0, 0, "l"]]
            else:
                ks = [[0, 0, 0, 0, 0, 0, "l"], [d, 0, 0, 0, 0, 0, "l"]]
            a["tracks"].append({"part": pn, "keys": ks})


# ---------------------------------------------------------------- textures and preview
def texture(name):
    """(image, top-left in art px) of a part: the owner's trimmed part, or the katana split into hilt / blade at the tsuba."""
    if name in ("hilt", "blade", "blade_in"):
        fr = atlas["katana.png"]["spriteSourceSize"]
        im = Image.open(SRC / "parts_trimmed" / "katana.png").convert("RGBA")
        a = np.asarray(im).copy()
        cut_x = int(32 - fr["x"]) + 1   # source x <= 32 is the blade
        if name == "hilt":
            a[:, :cut_x] = 0
        else:
            a[:, cut_x:] = 0
        return Image.fromarray(a), np.array([fr["x"], fr["y"]], float)
    fr = atlas[f"{name}.png"]["spriteSourceSize"]
    return Image.open(SRC / "parts_trimmed" / f"{name}.png").convert("RGBA"), np.array([fr["x"], fr["y"]], float)


TEX = {}


def render(v, zo=None):
    root = v.get("_root", [0, 0])[:2]
    w = fk(v, root)
    can = Image.new("RGBA", (128, 100), (0, 0, 0, 0))
    sx, sy = 32, 20
    zs = {p[0]: (zo or {}).get(p[0], p[4]) for p in PARTS}
    for name in sorted(ORDER, key=lambda n: zs[n]):
        if abs(v[name][3]) < 1e-3 or abs(v[name][4]) < 1e-3:
            continue
        if name not in TEX:
            TEX[name] = texture(name)
        im, org = TEX[name]
        m = np.linalg.inv(w[name])
        a, b, c = m[0, 0], m[0, 1], m[0, 2] + PIV[name][0] - org[0] - m[0, 0] * sx - m[0, 1] * sy
        d, e, f = m[1, 0], m[1, 1], m[1, 2] + PIV[name][1] - org[1] - m[1, 0] * sx - m[1, 1] * sy
        can.alpha_composite(im.transform(can.size, Image.AFFINE, (a, b, c, d, e, f), resample=Image.NEAREST))
    return can


def preview(rig, vals, out):
    from PIL import ImageDraw
    only = [a for a in sys.argv[5:]]   # optional: the clips to show
    rows = [n for n in (only or ("telegraph", "strike", "parry", "counter", "parry_dodge", "hurt", "skill_chain", "defeated")) if n in vals]
    cols = max(len(vals[n]) for n in rows)
    cw, ch = 128 * 3, 100 * 3
    sheet = Image.new("RGB", (cw * cols, ch * len(rows)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    for r, n in enumerate(rows):
        for c, (t, v, _e) in enumerate(vals[n]):
            im = render(v, rig["anims"][n].get("z"))
            bg = Image.new("RGBA", im.size, (88, 94, 106, 255))
            ImageDraw.Draw(bg).line([(0, 20 + 62), (128, 20 + 62)], fill=(60, 64, 74, 255))
            bg.alpha_composite(im)
            sheet.paste(bg.convert("RGB").resize((cw, ch), Image.NEAREST), (c * cw, r * ch))
            dr.text((c * cw + 6, r * ch + 4), f"{n} {t:.3f}s", fill=(255, 255, 0))
    sheet.save(out)
    print("preview", out, sheet.size)


def main():
    global W0
    W0 = fk({})
    v = solve({}, {})
    bad = {n: [round(c, 2) for c in v[n][:3]] for n in ORDER if max(abs(c) for c in v[n][:3]) > 0.05}
    print("rest check (should be empty):", bad)
    OUT.mkdir(parents=True, exist_ok=True)
    parts = []
    for name, tex, parent, pv, z in PARTS:
        im, org = texture(name)
        im.resize((im.width * G, im.height * G), Image.NEAREST).save(OUT / f"{name}.png")
        parts.append({"name": name, "texture": f"{name}.png", "z": z, "parent": parent,
                      "pivot": [float(G * pv[0] + OX), float(G * pv[1] + OY)], "origin": [float(G * org[0] + OX), float(G * org[1] + OY)]})
    ground = [G * 35.5 + OX, G * 61.5 + OY]
    rig = {"size": SIZE, "scale": DISPLAY, "filter": "linear", "grid": G, "offset": [-ground[0] * DISPLAY, -ground[1] * DISPLAY],
           "ground": [ground[0] * DISPLAY, ground[1] * DISPLAY],
           "blade": {"tip": [float(c) for c in (TIP - TSUBA) * G * DISPLAY]}, "parts": parts, "anims": anims(),
           "strike_reach": round(40 * G * DISPLAY), "ghost": "#00000000", "parry_front": True, "death_shown": True, "counter_step": [0.09, 0.15, 196.0],
           "counter_trail": {"dashGhost": {"every": 58, "body": [0.48, 0.05, 0.09, 0.3], "rim": [0.96, 0.38, 0.15, 0.75], "life": [0.06, 0.2]}}}      # ghost: no plain afterimages when he dodges, his own shade stands there (state_hero_hellfire_samurai_parry_dodge)
    vals = {n: a.pop("_vals") for n, a in rig["anims"].items() if "_vals" in a}
    for a in rig["anims"].values():
        a.pop("_vals", None), a.pop("_keys", None)
    if len(sys.argv) > 4:
        preview(rig, vals, Path(sys.argv[4]))
    add_smears(rig, vals)
    qi = {"root": [35.5, 61.5], "px": G * DISPLAY, "cuts": []}
    for name, t0, t1, sw in QI:   # the tip path of the cut's visible sweep, in art px
        probe = [t0 + (t1 - t0) * k / 39 for k in range(40)]
        qi["cuts"].append({"clip": name, "t0": t0, "t1": t1, "sweep": sw, "tip": [[round(float(c), 2) for c in blade_at(sample(vals[name], t), 1.0)] for t in probe]})
    (OUT / "qi.json").write_text(json.dumps(qi))
    rig["enter"] = rig["anims"]["enter"].pop("way")      # how he comes into a fight (UnitEntrance)
    marches = {n: a.pop("march") for n, a in rig["anims"].items() if "march" in a}      # the body's road of the "march" clips (data/skills.json)
    (OUT / "march.json").write_text(json.dumps(marches))
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1))
    print("parts", len(rig["parts"]), "anims", len(rig["anims"]), "G", G, "px", round(G * DISPLAY, 2), "pt, height", round(60 * G * DISPLAY), "pt")


if __name__ == "__main__":
    main()
