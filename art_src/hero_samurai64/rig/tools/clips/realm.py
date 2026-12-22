# Khai Mở: A Tu La Giới, his ultimate (motion "leap", data/skills.json "leapArc": SkillMotion carries him; the clip only poses the body):
#   0.00-0.38  he sinks into a deep iaido crouch, the thumb on the tsuba: the katana stays in the scabbard and the scabbard turns with the hilt
#              (one line), held and pressed lower while the realm stirs under his feet (make_realm_fx.py: cracks, stones lifting)
#   0.38-0.43  he springs and draws as he leaves the ground: the steel runs out along the scabbard's line, the scabbard stays there from now on
#   0.43-0.56  the blade comes round under him and rises straight up in front of him as he climbs (the cut that tears the air open)
#   0.56-0.90  the drawn bow (the owner's call, 2026-12-22: "Cong người như cánh cung"): the hips thrown forward, both legs folded up behind him, the chest
#              open and the katana hanging down behind his back in both hands; it draws tighter and tighter while he hangs
#   0.90-1.04  the bow lets go: the whole body folds over the two-handed chop, the legs whip forward; the point strikes the floor at 1.04 (the impact)
#   1.04-1.36  down on the back knee, his weight on the hilt, the blade held in the stones while the floor splits (a hit-stop freezes the first 0.1 s)
#   1.36-1.46  wrenches it out; 1.46-1.78 back somersault home (SkillMotion carries him, "spin" turns him, "root" lifts him)
#   1.78-1.96  lands low, whips the fire off; 1.96-2.16 sheathes along the scabbard's line; REST 2.16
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
# the drawn bow: hips forward, chest open, both shins folded up behind him, the katana over and down behind his back
def _bowed(k, kat, hand, hair):
    """k = how far the bow is drawn (0..1.2)."""
    p = cut((3.0 * k, 0.5 - 0.8 * k, 0), -10 - 17 * k, hand, kat, hair=hair, two=True, head=-6 - 9 * k, feet=_tuck)
    p["knee"] = {"r": (1.0, 108 + 16 * k, 178 + 30 * k, 40 + 30 * k), "l": (1.0, 88 + 14 * k, 160 + 28 * k, 30 + 30 * k)}
    p.update({"tasset_c": (0, 0, 10 * k), "tasset_r": (0, 0, 12 * k), "tasset_l": (0, 0, 8 * k), "sode_l": (0, 0, -10 * k), "sode_r": (0, 0, -8 * k)})
    return p


_raised = _bowed(0.65, -122, (3, -21), 14)
_drawn = _bowed(1.0, -138, (1, -22), 24)
_loaded = _bowed(1.18, -146, (0, -21), 16)
# the chop: over the top, through the level, down onto the floor in front of him (legs reaching for the ground)
_over = merge(cut((2.0, 0.0, 0), -8, (6, -18), -92, hair=-8, two=True, head=-6, feet=_air), {"knee": {"r": (0.6, 100, 180, 40), "l": (0.4, 70, 130, 10)}})
_level = cut((3.5, 2.5, 0), 20, (13, -6), 0, hair=-26, two=True, head=6, feet={"l": (7, -4), "r": (-5, -3)})
_TIP_AT = (62.5, 61.4)    # where the point strikes the floor (art px; his feet 35.5, the floor 61.5)


def _hand_for(tip, kat, s, body):
    """The "hand" offset that puts the (scaled) blade's point on `tip` at angle `kat`, for a body offset (root + pelvis) (as clips/pyre.py)."""
    r = math.radians(kat - A0)
    R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
    ts = np.asarray(tip, float) - s * (R @ (TIP - TSUBA))
    return tuple(float(c) for c in (ts + R @ (GRIP - TSUBA) - GRIP - np.asarray(body, float)))


def _down(pel, torso, kat, hair, head, s=1.0, tip=_TIP_AT):
    """the chop ended on the floor: the point on `tip`, the blade (scaled s from the tsuba: the rest is in the stones) at kat."""
    p = cut(pel, torso, _hand_for(tip, kat, s, pel[:2]), kat, hair=hair, two=True, head=head, feet={"l": (6, 0), "r": (-7, -2.5)})
    p["knee"] = {"r": (1.0, 98, 187, 16)}   # down on the back knee (as clips/defeated.py)
    p["blade"] = (s, s)
    return p


_strike = _down((3.5, 8.0, 0), 34, 70, -30, 10)
_bow = _down((4.0, 8.5, 0), 41, 73, 10, 16, 0.92, (62.8, 62.0))
_hold = _down((3.6, 7.9, 0), 32, 71, 2, 6, 0.95, (62.8, 61.8))
_strain = _down((1.6, 8.0, 0), 22, 66, 8, 14, 0.95, (62.8, 61.8))
# the wrench: he throws himself back and up off both feet, the blade ripped out of the stones
_rip = cut((-2.0, 4.5, 0), -8, (9, -8), 14, hair=-16, head=-4, feet={"l": (4, 0), "r": (-5, 0)})
_leapoff = cut((-1.0, 0.5, 0), -16, (8, -12), -20, hair=-20, head=-12, feet={"l": (2, 2), "r": (-3, 1)}, root=(0, -3))
_ball = merge(cut((0, 0, 0), 26, (6, -3), 30, hair=22, head=16, feet=_tuck), {"knee": {"r": (1.0, 40, 150, -10), "l": (1.0, 20, 132, -20)}})
_open = merge(cut((0.5, 0, 0), 12, (8, -3), 60, hair=14, head=4, feet=_air), {"knee": {"r": (0.5, 90, 150, 10), "l": (0.4, 60, 110, 0)}})
_land = cut((1.0, 8.5, 0), 26, (9, -6), 52, hair=26, head=-6, feet={"l": (6, 0), "r": (-6, 0)})
_whip = cut((2.5, 5.5, 0), 12, (13, -7), 20, hair=-14, head=-4, feet={"l": (6, 0), "r": (-6, 0)})
_whipped = cut((2.2, 4.5, 0), 10, (11, -3), 52, hair=-6, head=-3, feet={"l": (5, 0), "r": (-5, 0)})
FLIP0, FLIP1, FLIP_H = 1.46, 1.78, 27.0      # the somersault home: leaves / lands (data/skills.json leapArc "leave" / "home"), how high (art px)


def _air_home(t):
    """The body of the somersault at t: opens off the floor, balls up, opens for the landing; root carries the height."""
    u = (t - FLIP0) / (FLIP1 - FLIP0)
    for (a, pa), (b, pb) in zip(_FK, _FK[1:]):
        if u <= b:
            p = pa if u < (a + b) / 2 else pb
            break
    return merge(p, {"root": (0, -FLIP_H * 4 * u * (1 - u))})


_FK = [(0.0, _leapoff), (0.4, _ball), (0.7, _ball), (1.0, _open)]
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
    (0.78, _st(_drawn), "s"),
    (0.90, _st(_loaded), "s"),
    (0.96, _st(_over), "i"),
    (0.995, _st(_level), "l"),
    (1.04, _st(_strike), "o"),
    (1.10, _st(_bow), "o"),
    (1.24, _st(_hold), "s"),
    (1.36, _st(_strain), "s"),
    (1.41, _st(_rip), "o"),
    (FLIP0, _st(_leapoff), "l"),
    (1.52, _st(_air_home(1.52)), "l"), (1.56, _st(_air_home(1.56)), "l"), (1.60, _st(_air_home(1.60)), "l"), (1.64, _st(_air_home(1.64)), "l"),
    (1.68, _st(_air_home(1.68)), "l"), (1.73, _st(_air_home(1.73)), "l"),
    (FLIP1, _st(merge(_land, {"pelvis": (1.0, 4.0, 0)})), "l"),
    (1.83, _st(_land), "o"),
    (1.89, _st(_whip), "o"),
    (1.96, _st(_whipped), "s"),
    # the sheathe: the blade comes round onto the scabbard's line and slides back in along it
    (2.02, _on_line(cut((1.8, 3.2, 0), 7, (0, 0), 0, hair=-2, feet=wide), 0.6), "s"),
    (2.07, _on_line(cut((1.4, 2.4, 0), 5, (0, 0), 0, hair=-2, feet=wide), 0.18), "i"),
    (2.10, merge({"pelvis": (1.0, 2.0, 0), "torso": (0, 0, 5), "slide": _L_BLADE * 0.18, "ponytail": (0, 0, -2), "feet": wide}, _SAYA, HID), "o"),
    (2.16, merge(REST, HID), "s"),
], 2.16, ramp="blood", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.10, 0.6], [0.36, 1.4], [0.43, 1.2], [0.56, 1.6], [0.66, 2.0], [0.90, 2.2], [1.04, 2.2], [1.20, 1.2], [1.40, 0.6], [1.86, 0.5], [2.06, 0]],
        "sparks": [[0, 0], [0.10, 0.5], [0.36, 1.2], [0.41, 1.8], [0.50, 1.0], [0.66, 1.6], [0.90, 2.0], [1.04, 2.6], [1.20, 1.0], [1.42, 0.8], [1.86, 0.6], [2.06, 0]],
        "heat": [[0, 0], [0.10, 0.6], [0.40, 1.0], [0.66, 1.3], [1.04, 1.4], [1.40, 1.0], [2.06, 0.2]]})
# the somersault turns the whole body about the hips: a full turn back, dropped again on the landing key (two keys at the same time: no unwinding)
for _tr in A["skill_realm"]["tracks"]:
    if _tr["part"] == "pelvis":
        _ks = []
        for _k in _tr["keys"]:
            _u = min(1.0, max(0.0, (_k[0] - FLIP0) / (FLIP1 - FLIP0)))
            _ks.append(_k[:3] + [round(_k[3] - 360.0 * (_u if _k[0] <= FLIP1 else 0.0), 2)] + _k[4:])
            if _k[0] == FLIP1:
                _ks.append(list(_k))
        _tr["keys"] = _ks
