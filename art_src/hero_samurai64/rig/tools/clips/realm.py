# Khai Mở: A Tu La Giới, his ultimate (motion "leap", data/skills.json "leapArc": SkillMotion carries him; the clip only poses the body):
#   0.00-0.38  he sinks into a deep iaido crouch, the thumb on the tsuba: the katana stays in the scabbard and the scabbard turns with the hilt
#              (one line), held and pressed lower while the realm stirs under his feet (make_realm_fx.py: cracks, stones lifting)
#   0.38-0.43  he springs and draws as he leaves the ground: the steel runs out along the scabbard's line, the scabbard stays there from now on
#   0.43-0.56  the blade comes round under him and rises straight up in front of him as he climbs (the cut that tears the air open)
#   0.56-0.66  over into both hands, raised behind his head, legs tucked, at the top of the leap
#   0.66-0.90  held at the top, arched back, the blade loaded behind him while the realm tears open in front of him
#   0.90-1.04  he drops on the enemy with one vertical two-handed chop; the point strikes the floor at 1.04 (the impact)
#   1.04-1.34  stays crouched over the blade while the floor splits across the arena (a hit-stop freezes the first 0.1 s)
#   1.34-1.42  rises and flicks the fire off; 1.42-1.60 hops back home (the motion); 1.60-1.86 sheathes along the scabbard's line; REST 1.86
_L_BLADE = float(np.linalg.norm(TIP - TSUBA))   # tsuba -> tip (art px)
_SCAB = -10.0                                     # the scabbard's turn from the launch to the sheathe: the draw comes out along it
_SAYA = {"scabbard": (0, 0, _SCAB)}
_coil = {"sode_l": (0, 0, 7), "sode_r": (0, 0, 6), "tasset_c": (0, 0, 8), "tasset_r": (0, 0, -6), "tasset_l": (0, 0, 6)}
_DEEP = {"l": (6, 0), "r": (-5, 0)}


def _sheathed(p, scab, slide, out=False):
    """p's body with the katana in the scabbard (turned by scab), the hilt pulled out by slide; out = the steel out of the mouth shows."""
    q = {k: x for k, x in p.items() if k not in ("kat", "hand", "two", "reach", "blade")}
    q.update({"scabbard": (0, 0, scab), "slide": slide, "blade": (slide / _L_BLADE, slide / _L_BLADE) if out else (0.0, 0.0)})
    return q


def _on_line(drawn, s):
    """drawn (a cut() pose) with the katana on the scabbard's line, s of the blade out of the mouth (the blade, scaled to s from the tsuba,
    points back down the line into the mouth)."""
    p = merge(drawn, _SAYA, {"blade": (s, s)})
    for _ in range(5):
        v = solve(p, {})
        w = fk(v, v["_root"][:2])
        ang = A0 + rot_sum(v, "scabbard")
        u = -np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        mouth = (w["scabbard"] @ np.linalg.inv(W0["scabbard"]) @ np.array([*wpt(W0, "hilt", TSUBA), 1.0]))[:2]
        err = mouth + u * _L_BLADE * s - wpt(w, "hilt", TSUBA)
        p = merge(p, {"kat": ang, "hand": tuple(float(x) for x in np.array(p.get("hand", (0.0, 0.0))) + err)})
    return p


def _st(p):
    """a drawn key after the draw has started: the scabbard stays where the draw left it."""
    return merge(p, _SAYA)


_sink = merge(_coil, cut((-3.0, 6.5, 0), 24, (-6, 3), 156, hair=12, head=-14, feet=_DEEP))
_deep = merge(_sink, {"pelvis": (-3.8, 8.0, 0), "torso": (0, 0, 29), "head": (0, 0, -17), "ponytail": (0, 0, 16)})
# the spring: the legs drive him up, the body still folded over the hilt
_push = merge(_coil, cut((-1.0, 3.0, 0), 20, (-6, 2), 156, hair=20, head=-12, feet={"l": (5, 1), "r": (-4, 1)}))
_tuck = {"l": (1, -11), "r": (-4, -12)}          # in the air: the knees drawn up
_tuck2 = {"l": (2, -9), "r": (-3, -13)}
_air = {"l": (4, -4), "r": (-4, -3)}
# the blade comes round past us (foreshortened) under him, then rises straight up in front of him on a straight arm
_under = merge(cut((1.5, 3.0, 0), 14, (4, -2), 112, hair=16, head=-10, feet=_air), {"blade": (0.5, 0.5)})
_fwd = merge(cut((2.5, 2.0, 0), 8, (6, -5), 30, hair=8, head=-6, feet=_air), {"reach": 10})
_rise = merge(cut((2.0, 0.5, 0), -2, (4, -10), -62, hair=-6, head=-8, feet=_tuck), {"reach": -66})
_up = merge(cut((1.0, 0.0, 0), -8, (2, -14), -96, hair=-10, head=-10, feet=_tuck), {"reach": -96})
# raised high over his head in both hands, the point back, at the top of the leap; arched further back while he hangs
_raised = cut((-0.5, 0.5, 0), -10, (3, -21), -122, hair=10, two=True, head=-10, feet=_tuck)
_loaded = cut((-1.0, 0.5, 0), -16, (1, -21), -140, hair=13, two=True, head=-13, feet=_tuck2)
# the chop: over the top, through the level, down onto the floor in front of him (legs reaching for the ground)
_over = cut((1.0, 0.5, 0), -4, (6, -18), -92, hair=-4, two=True, head=-6, feet=_air)
_level = cut((3.5, 2.5, 0), 14, (13, -6), 0, hair=-14, two=True, head=4, feet={"l": (3, -1), "r": (-3, -1)})
_TIP_AT = (62.5, 61.4)    # where the point strikes the floor (art px; his feet 35.5, the floor 61.5)


def _hand_for(tip, kat, s, body):
    """The "hand" offset that puts the (scaled) blade's point on `tip` at angle `kat`, for a body offset (root + pelvis) (as clips/pyre.py)."""
    r = math.radians(kat - A0)
    R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
    ts = np.asarray(tip, float) - s * (R @ (TIP - TSUBA))
    return tuple(float(c) for c in (ts + R @ (GRIP - TSUBA) - GRIP - np.asarray(body, float)))


def _down(pel, torso, kat, hair, head, s=1.0, tip=_TIP_AT):
    """the chop ended on the floor: the point on `tip`, the blade (scaled s from the tsuba: the rest is in the stones) at kat."""
    p = cut(pel, torso, _hand_for(tip, kat, s, pel[:2]), kat, hair=hair, two=True, head=head, feet={"l": (7, 0), "r": (-7, 0)})
    p["blade"] = (s, s)
    return p


_strike = _down((4.0, 7.0, 0), 30, 70, -22, 10)
_bow = _down((4.0, 7.8, 0), 33, 72, -14, 12, 0.95, (62.8, 61.8))
_hold = _down((3.6, 6.8, 0), 28, 71, -8, 9, 0.95, (62.8, 61.8))
_flick = cut((2.5, 3.0, 0), 9, (11, -4), 40, hair=-4, feet={"l": (5, 0), "r": (-4, 0)})
# the hop home (SkillMotion slides him back on the floor, the clip lifts him): the blade low and back, the knees up
_hop = merge(cut((0.5, 1.5, 0), 0, (8, -3), 60, hair=12, head=-4, feet={"l": (3, -5), "r": (-3, -4)}), {"root": (0, -7)})
_home = {"pelvis": (1, 1.5, 0), "torso": (0, 0, 3), "ponytail": (0, 0, -2)}
A["skill_realm"] = clip([
    (0, merge(READY, HID), "s"),
    # the sink: the katana stays in the scabbard and the scabbard turns with the hilt, one line
    (0.10, _sheathed(_sink, -5, 2.5), "o"),
    (0.20, _sheathed(merge(_sink, {"pelvis": (-3.4, 7.2, 0), "torso": (0, 0, 26)}), -7, 2.8), "s"),
    (0.32, _sheathed(_deep, -9, 3.0), "s"),
    (0.37, _sheathed(_deep, _SCAB, 3.2), "s"),
    # the spring and the draw: the hilt runs out along the scabbard's line, the steel shows as it leaves the mouth
    (0.39, _sheathed(_push, _SCAB, 6.0, out=True), "i"),
    (0.41, _sheathed(_push, _SCAB, 11.0, out=True), "l"),
    (0.43, _st(_under), "l"),
    (0.46, _st(_fwd), "l"),
    (0.50, _st(_rise), "o"),
    (0.56, _st(_up), "s"),
    (0.64, _st(_raised), "o"),
    (0.78, _st(cut((-0.5, 0.0, 0), -14, (2, -22), -132, hair=12, two=True, head=-12, feet=_tuck2)), "s"),
    (0.90, _st(_loaded), "s"),
    (0.96, _st(_over), "i"),
    (0.995, _st(_level), "l"),
    (1.04, _st(_strike), "o"),
    (1.12, _st(_bow), "s"),
    (1.34, _st(_hold), "s"),
    (1.40, _st(_flick), "o"),
    (1.50, _st(_hop), "o"),
    (1.58, _st(merge(_hop, {"root": (0, -1.5), "kat": 64, "ponytail": (0, 0, 4)})), "i"),
    (1.62, _st(cut((2.0, 3.0, 0), 7, (9, -5), 74, hair=-4, feet=wide)), "o"),
    (1.66, _st(cut((2.0, 2.5, 0), 6, (8, -4), 86, hair=-2, feet=wide)), "s"),
    # the sheathe: the blade comes round onto the scabbard's line and slides back in along it
    (1.72, _on_line(cut((1.5, 2.2, 0), 6, (0, 0), 0, hair=-2, feet=wide), 0.6), "s"),
    (1.77, _on_line(cut((1.2, 2.0, 0), 5, (0, 0), 0, hair=-2, feet=wide), 0.18), "i"),
    (1.80, merge({"pelvis": (1.0, 2.0, 0), "torso": (0, 0, 5), "slide": _L_BLADE * 0.18, "ponytail": (0, 0, -2), "feet": wide}, _SAYA, HID), "o"),
    (1.86, merge(REST, HID), "s"),
], 1.86, ramp="blood", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.10, 0.6], [0.36, 1.4], [0.43, 1.2], [0.56, 1.6], [0.66, 2.0], [0.90, 2.2], [1.04, 2.2], [1.20, 1.2], [1.40, 0.6], [1.62, 0.3], [1.80, 0]],
        "sparks": [[0, 0], [0.10, 0.5], [0.36, 1.2], [0.41, 1.8], [0.50, 1.0], [0.66, 1.6], [0.90, 2.0], [1.04, 2.6], [1.20, 1.0], [1.42, 0.4], [1.80, 0]],
        "heat": [[0, 0], [0.10, 0.6], [0.40, 1.0], [0.66, 1.3], [1.04, 1.4], [1.40, 1.0], [1.80, 0.2]]})
