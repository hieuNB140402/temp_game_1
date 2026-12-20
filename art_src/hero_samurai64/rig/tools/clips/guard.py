# Thế Thủ Luyện Ngục (selfOnly, windupAnim skill_guard, windupMs 1400 = clip 1.65 s - 0.25): a guard ritual that sets the cold Luyện Ngục fire on the katana.
#   0.00-0.13  he sinks with the thumb on the tsuba (the scabbard turns with the hilt, one line)
#   0.13-0.235 draws along the scabbard's line onto a straight arm
#   0.235-0.30 lays the blade across his chest, the point turned back, two fingers of the free hand on the steel by the tsuba
#   0.30-0.72  wipes them along the blade to the point (the cold fire lights where they pass: the heat track, make_guard_fx.py)
#   0.745      flicks the fire off the point; 0.80 the free hand is thrown back, the sword arm drops and hangs straight
#   0.80-0.905 swings the blade forward under the body on a long straight arm and up onto the enemy (no up-and-over: the hilt must not wind a turn)
#   0.905-1.18 the set stance, a level guard on the enemy on a straight arm, held through the seals (0.92, 1.025) and the impact (1.14)
#   1.18-1.40  turns the point down past us onto the scabbard's line and slides it home (click 1.33), REST 1.40, held to 1.65
_SCAB = -8.0                                   # the scabbard's turn from the sink to the sheathe (the draw comes out along this line)
_SAYA = {"scabbard": (0, 0, _SCAB)}
_BLEN = float(np.linalg.norm(TIP - TSUBA))
_WIDE = {"l": (4, 0), "r": (-3, 0)}
_last_arm = {}


def _sheathed(p, slide, scab=_SCAB):
    """p's body with the katana in the scabbard (turned by scab), the hilt pulled out by slide; the blade hidden."""
    q = {k: x for k, x in p.items() if k not in ("kat", "hand", "two", "reach", "blade")}
    q.update({"scabbard": (0, 0, scab), "slide": slide, "blade": (0.0, 0.0)})
    return q


def _on_line(drawn, s):
    """drawn (a cut() pose) with the katana on the scabbard's line, s of the blade out of the mouth (the blade scaled to s from the tsuba
    points back down the line into the mouth)."""
    p = merge(drawn, _SAYA, {"blade": (s, s)})
    for _ in range(5):
        v = solve(p, {})
        w = fk(v, v["_root"][:2])
        ang = A0 + rot_sum(v, "scabbard")
        u = -np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        mouth = (w["scabbard"] @ np.linalg.inv(W0["scabbard"]) @ np.array([*wpt(W0, "hilt", TSUBA), 1.0]))[:2]
        err = mouth + u * _BLEN * s - wpt(w, "hilt", TSUBA)
        p = merge(p, {"kat": ang, "hand": tuple(float(x) for x in np.array(p.get("hand", (0.0, 0.0))) + err)})
    return p


def _fingers(p, frac, lift=-1.2, key=None):
    """p with the free hand's fingers (HAND_R on forearm_r) on the blade at frac (0 tsuba .. 1 point), `lift` art px off the steel
    (negative = above it, on the spine)."""
    v = solve(p, {})
    w = fk(v, v["_root"][:2])
    a = blade_at(v, frac)
    d = blade_at(v, 1.0) - blade_at(v, 0.0)
    n = np.array([d[1], -d[0]]) / max(1e-6, float(np.linalg.norm(d)))   # the side of the blade that faces up
    if n[1] > 0:
        n = -n
    tgt = a + n * (-lift)
    prev = dict(_last_arm)
    chain(v, w, "upper_arm_r", "forearm_r", HAND_R, tgt, prev)
    _last_arm.update({"upper_arm_r": list(v["upper_arm_r"]), "forearm_r": list(v["forearm_r"])})
    return merge(p, {"upper_arm_r": (0, 0, float(v["upper_arm_r"][2])), "forearm_r": (0, 0, float(v["forearm_r"][2]))})


def _free_to(p, tgt):
    """p with the free hand (HAND_R) at a world point (art px), the arm solved by IK."""
    v = solve(p, {})
    w = fk(v, v["_root"][:2])
    chain(v, w, "upper_arm_r", "forearm_r", HAND_R, np.asarray(tgt, float), dict(_last_arm))
    _last_arm.update({"upper_arm_r": list(v["upper_arm_r"]), "forearm_r": list(v["forearm_r"])})
    return merge(p, {"upper_arm_r": (0, 0, float(v["upper_arm_r"][2])), "forearm_r": (0, 0, float(v["forearm_r"][2]))})


def _tip_of(p, off=(0.0, 0.0)):
    v = solve(p, {})
    return blade_at(v, 1.0) + np.asarray(off, float)


def _across(px=0.0, dy=0.0, torso=-2.0, head=4.0, kat=186.0, hand=(-2.0, -5.0), hair=4.0, feet=None):
    return cut((-0.5 + px, 2.0 + dy, 0), torso, hand, kat, hair=hair, head=head, feet=feet or _WIDE)


_sink = {"pelvis": (-1.5, 3.5, 0), "torso": (0, 0, 9), "head": (0, 0, -6), "ponytail": (0, 0, 8), "sode_l": (0, 0, 4), "sode_r": (0, 0, 3),
         "tasset_c": (0, 0, 4), "tasset_r": (0, 0, -3), "tasset_l": (0, 0, 3), "feet": _WIDE}
_drawn = cut((1.0, 2.5, 0), 4, (0, 0), 0, hair=-6, head=-4, feet=_WIDE)
_BACK = (13.5, 19.5)                         # the free hand thrown back and up after the flick (art px, world)
_set = cut((3.0, 4.2, 0), 9, (7, -4), -6, hair=-9, head=-2, feet={"l": (6, 0), "r": (-5, 0)})

A["skill_guard"] = clip([
    (0, merge(READY, HID), "s"),
    (0.08, _sheathed(_sink, 3.0, _SCAB * 0.6), "o"),
    (0.13, _sheathed(merge(_sink, {"pelvis": (-1.8, 4.0, 0), "torso": (0, 0, 10)}), 3.6), "s"),
    # the draw: the hilt runs out along the scabbard's line, the arm straightening; the scabbard stays on that line from here to the sheathe
    (0.165, _on_line(_drawn, 0.45), "i"),
    (0.20, _on_line(merge(_drawn, {"pelvis": (1.5, 2.0, 0), "torso": (0, 0, 2)}), 1.0), "l"),
    (0.235, merge(_SAYA, cut((0.5, 1.5, 0), 0, (4, -6), 168, hair=-2, head=-2, feet=_WIDE)), "o"),
    (0.30, merge(_SAYA, _fingers(_across(), 0.08)), "o"),
    (0.36, merge(_SAYA, _fingers(_across(dy=0.4, head=6), 0.12)), "s"),
    (0.45, merge(_SAYA, _fingers(_across(dy=0.3, torso=-4, head=6), 0.35)), "i"),
    (0.54, merge(_SAYA, _fingers(_across(dy=0.2, torso=-6, head=5), 0.58)), "l"),
    (0.63, merge(_SAYA, _fingers(_across(dy=0.1, torso=-8, head=3), 0.80)), "l"),
    (0.72, merge(_SAYA, _fingers(_across(dy=0.0, torso=-9, head=2), 1.0)), "l"),
    # the flick: the fingers snap off the point, the fire leaves with them
    (0.755, merge(_SAYA, _free_to(_across(torso=-8, head=1, kat=185), _tip_of(_across(torso=-8, head=1, kat=185), (-2.0, -3.0)))), "o"),
    # the swing into the guard on the enemy, on a long straight sword arm ("reach": the arm's world angle): the arm drops and hangs straight with
    # the point trailing back, swings forward low (the blade foreshortened, turned towards us, so the point clears the floor) and comes
    # up level, the katana going on from the straight arm onto the enemy; the free arm stays thrown back
    (0.80, merge(_SAYA, _free_to(merge(cut((0.5, 2.6, 0), 1, (0, 0), 150, hair=6, head=0, feet=_WIDE), {"reach": 58}), _BACK), {"blade": (0.8, 0.8)}), "i"),
    (0.835, merge(_SAYA, _free_to(merge(cut((1.5, 3.4, 0), 5, (0, 0), 100, hair=2, head=-1, feet=_WIDE), {"reach": 40}), _BACK),
                  {"blade": (0.42, 0.42)}), "l"),
    (0.87, merge(_SAYA, _free_to(merge(cut((2.4, 4.0, 0), 8, (0, 0), 36, hair=-6, head=-2, feet=_WIDE), {"reach": 18}), _BACK),
                 {"blade": (0.8, 0.8)}), "l"),
    (0.905, merge(_SAYA, _free_to(merge(_set, {"pelvis": (3.3, 4.7, 0), "torso": (0, 0, 11), "kat": -10, "reach": -1}), _BACK)), "o"),
    (0.95, merge(_SAYA, _free_to(merge(_set, {"pelvis": (3.1, 4.4, 0), "torso": (0, 0, 10), "kat": -5, "reach": 3}), _BACK)), "s"),
    (1.02, merge(_SAYA, _free_to(merge(_set, {"kat": -5, "reach": 3}), _BACK)), "s"),
    (1.10, merge(_SAYA, _free_to(merge(_set, {"pelvis": (2.9, 4.1, 0), "kat": -6, "reach": 4}), _BACK)), "s"),
    (1.18, merge(_SAYA, _free_to(merge(_set, {"pelvis": (2.8, 4.0, 0), "kat": -6, "torso": (0, 0, 8), "reach": 5}), (14.0, 20.0))), "s"),
    # the sheathe: the blade turns down past us onto the scabbard's line and slides back in along it
    (1.22, merge(_SAYA, cut((1.5, 2.5, 0), 6, (6, 0), 100, hair=-2, feet=_WIDE), {"blade": (0.5, 0.5)}), "i"),
    (1.26, _on_line(cut((1.2, 2.2, 0), 5, (0, 0), 0, hair=-2, feet=_WIDE), 0.55), "o"),
    (1.30, _on_line(cut((1.0, 2.0, 0), 4, (0, 0), 0, hair=-2, feet=_WIDE), 0.15), "i"),
    (1.33, merge(_sheathed({"pelvis": (1.0, 2.0, 0), "torso": (0, 0, 4), "ponytail": (0, 0, -2), "feet": _WIDE}, _BLEN * 0.15)), "o"),
    (1.40, merge(REST, HID), "s"),
    (1.65, merge(REST, HID), "s"),
], 1.65, ramp="purgatory", z=BLADE_Z,
    # the blade's own pixel fire (RigPixFire) stays out while the fingers light the steel (make_guard_fx.py draws that), then the whole blade burns;
    # the heat front (the blade shader, hilt -> point) runs just ahead of the fingers: heat = (frac + 0.05) / 1.12 at the wipe keys, same eases
    fx={"flame": [[0, 0], [0.72, 0], [0.76, 0.8, "o"], [0.905, 1.3], [1.18, 1.1], [1.26, 0.3], [1.32, 0]],
        "sparks": [[0, 0], [0.72, 0], [0.76, 1.2, "o"], [0.905, 0.8], [1.18, 0.6], [1.32, 0]],
        "heat": [[0, 0], [0.30, 0.0], [0.36, 0.15], [0.45, 0.36, "i"], [0.54, 0.56, "l"], [0.63, 0.76, "l"], [0.72, 0.94, "l"], [0.755, 1.0, "o"],
                 [1.22, 1.0], [1.33, 0.3], [1.40, 0.0]]})
