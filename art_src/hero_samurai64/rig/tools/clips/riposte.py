# Nghịch Lân Phản Trảm (motion "lunge", SkillMotion._lunge with the skill's "lunge" timing: he coils 0.30 s, springs 0.30 -> 0.40 s to 130 pt in
# front of the enemy, the blow lands at 0.44 s (impactMs 440), the finish is held 0.26 s (finishMs), then he slides home 0.66 -> 0.96 s; the clip is
# 0.95 s, the action's length (850 ms + impactMs - 340).
# The reverse cut: he sinks into a coiled low iaido crouch with the katana still in the scabbard (the scabbard turns with the hilt, one line, the
# free hand on its mouth, fire leaking at the mouth), springs, and draws as he flies: the steel runs out along the scabbard's line, which then stays
# where the draw left it until the sheathe; the blade comes round under (foreshortened) and the cut rises "/" through the enemy on two hands, the
# body rising with it onto a tall stretched finish, held; flick, the scabbard comes back to the hilt's line and the steel slides in along it.
coil = {"sode_l": (0, 0, 7), "sode_r": (0, 0, 6), "tasset_c": (0, 0, 8), "tasset_r": (0, 0, -6), "tasset_l": (0, 0, 6)}
L_BLADE = 21.6   # tsuba -> tip (art px): a blade pulled out s px shows s / L_BLADE of itself, the rest still in the scabbard
SCAB = -9.5      # the scabbard's turn from the launch to the sheathe: the draw comes out along this line and the scabbard stays on it


def sheathed(p, scab, slide, out=False):
    """p's body with the katana in the scabbard: the hilt rides the scabbard (turned by scab), pulled out by slide; out = the steel that is
    out of the mouth shows (the draw), else the blade is hidden. The free hand keeps the scabbard mouth."""
    q = {k: x for k, x in p.items() if k not in ("kat", "hand", "two", "reach")}
    q.update({"scabbard": (0, 0, scab), "slide": slide, "blade": (slide / L_BLADE, slide / L_BLADE) if out else (0.0, 0.0)})
    return q


def blend(a, b, u):
    """a pose between a and b (u 0 -> a, 1 -> b), joint by joint; a joint one of them lacks is at 0 there."""
    out = {}
    for k in set(a) | set(b):
        x, y = a.get(k), b.get(k)
        if isinstance(x, dict) or isinstance(y, dict):
            x, y = x or {}, y or {}
            out[k] = {f: tuple(p + (q - p) * u for p, q in zip(x.get(f, (0, 0)), y.get(f, (0, 0)))) for f in set(x) | set(y)}
        elif isinstance(x, tuple) or isinstance(y, tuple):
            x, y = x or (0,) * len(y), y or (0,) * len(x)
            out[k] = tuple(p + (q - p) * u for p, q in zip(x, y))
    return out


def stay(p):
    """a drawn key after the draw has started: the scabbard stays where the draw left it."""
    return merge(p, {"scabbard": (0, 0, SCAB)})


behind = merge(coil, cut((-3.5, 7.0, 0), 26, (-11, 4), 158, hair=14, two=True, head=-15, feet={"l": (6, 0), "r": (-5, 0)}))
deeper = merge(behind, {"pelvis": (-4.0, 8.0, 0), "torso": (0, 0, 29), "head": (0, 0, -17), "kat": 162, "hand": (-12, 5)})
launch = merge(coil, cut((0, 6.5, 0), 34, (-12, 3), 172, hair=22, two=True, head=-20, feet={"l": (6, -2), "r": (-8, 0)}))
# the blade comes round past us (foreshortened) as the hands drive forward, then rises along "/" on straight arms
around = merge(cut((2.5, 5.5, 0), 24, (6, -6.5), 118, hair=14, two=True, head=-16, feet={"l": (7, 0), "r": (-7, 0)}), {"blade": (0.45, 0.45)})
low_fwd = cut((3.5, 4.5, 0), 18, (6, -6), 42, hair=4, two=True, head=-12, feet={"l": (7, 0), "r": (-7, 0)})
top = merge(cut((4.5, 1.0, 0), 10, (8, -10), -58, hair=-18, two=True, head=-16, feet={"l": (7, 0), "r": (-8, -1)}), {"reach": -52})
flick = cut((2.5, 2, 0), 7, (10, -1), 54, hair=-3, feet=wide)
home = {"pelvis": (1, 1.5, 0), "torso": (0, 0, 3), "ponytail": (0, 0, -2)}
hold = merge(top, {"kat": -76, "reach": -66, "torso": (0, 0, 4), "pelvis": (4.0, 0.0, 0), "head": (0, 0, -18)})
A["skill_riposte"] = clip([
    (0, merge(READY, HID), "s"),
    # the coil: the katana stays in the scabbard and the scabbard turns with the hilt, one line, as he sinks
    (0.05, sheathed(merge(coil, cut((-1.5, 3.5, 0), 12, (-5, 3), 156, hair=6, head=-6, feet={"l": (3, 0), "r": (-2, 0)})), -2, 2.0), "o"),
    (0.11, sheathed(behind, -4, 2.5), "o"),
    (0.20, sheathed(merge(behind, {"pelvis": (-3.8, 7.5, 0), "torso": (0, 0, 27)}), -6, 2.5), "s"),
    (0.28, sheathed(deeper, -8, 3.0), "s"),
    (0.34, sheathed(launch, SCAB, 3.0), "i"),
    # the draw as he springs: the hilt runs out along the scabbard's line, the steel shows as it leaves the mouth; the scabbard stays from here on
    (0.36, sheathed(launch, SCAB, 7.0, out=True), "i"),
    (0.385, sheathed(launch, SCAB, 11.0, out=True), "l"),
    (0.40, stay(around), "l"),
    (0.415, stay(low_fwd), "l"),
    (0.445, stay(top), "o"),
    (0.52, stay(hold), "s"),
    (0.66, stay(merge(hold, {"kat": -79, "reach": -68})), "s"),
    (0.73, stay(cut((3, 2.5, 0), 9, (12, 0), 52, hair=-6, feet=wide)), "o"),
    (0.79, stay(flick), "s"),
    # the sheathe: the scabbard comes back to the hilt's line first, then the steel slides in along it
    (0.85, sheathed(blend(flick, home, 0.74), 0.0, 5.5, out=True), "s"),
    (0.88, sheathed(home, 0.0, 3.5, out=True), "s"),
    (0.95, merge(REST, HID), "s"),
], 0.95, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.06, 0.6], [0.28, 1.5], [0.38, 1.6], [0.445, 2.2], [0.6, 1.4], [0.76, 0.5], [0.95, 0]],
        "sparks": [[0, 0], [0.08, 0.6], [0.26, 1.2], [0.4, 1.4], [0.445, 2.4], [0.55, 1.0], [0.8, 0.2], [0.95, 0]],
        "heat": [[0, 0], [0.1, 0.6], [0.26, 1.2], [0.445, 1.4], [0.76, 0.8], [0.95, 0.2]]})
SMEARS.append(("skill_riposte", 0.40, 0.445, 95.0))
