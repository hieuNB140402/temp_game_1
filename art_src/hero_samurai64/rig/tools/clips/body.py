# Bất Diệt Hỏa Thân (selfOnly, windupAnim skill_body, windupMs 1150: the clip is 1.40 s, the action's length; he is home by 1.17 s).
# He sinks with the thumb on the tsuba (the scabbard turns with the hilt, one line, fire leaking at the mouth) -> draws along the scabbard's line on a
# straight arm and swings the katana up overhead into both hands, rising tall -> chops it down in front of him and drives the point into the stones
# (0.42 s) -> straightens into the set pose: upright, wide, both hands stacked on the pommel of the planted sword, chest out, head up (the roar) while
# the fire climbs out of the stones up the blade into his hands and takes his body (make_body_fx.py: the climb, the blaze off his back, at its peak at
# the impact 0.89 s when the buff and the Luyện Ngục stance land) -> pulls the sword out, flicks, the scabbard comes back to the hilt's line and the
# steel slides in along it.
_L_BLADE = 21.6   # tsuba -> tip (art px)
_SCAB = -9.0      # the scabbard's turn from the draw to the sheathe
_FEET = {"l": (5, 0), "r": (-4, 0)}
_TIP = np.array([54.0, 61.3])   # where the point goes into the stones (the floor is y 61.5)


def _sheathed(p, scab, slide, out=False):
    """p's body with the katana in the scabbard (turned by scab), pulled out by slide; out = the steel out of the mouth shows (the draw)."""
    q = {k: x for k, x in p.items() if k not in ("kat", "hand", "two", "reach", "blade")}
    q.update({"scabbard": (0, 0, scab), "slide": slide, "blade": (slide / _L_BLADE, slide / _L_BLADE) if out else (0.0, 0.0)})
    return q


def _blend(a, b, u):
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


def _stay(p):
    """a drawn key after the draw has started: the scabbard stays where the draw left it."""
    return merge(p, {"scabbard": (0, 0, _SCAB)})


def _hand_for(tip, kat, s, body):
    """The "hand" offset that puts the (scaled) blade's point on `tip` at angle `kat`, for a body offset (root + pelvis)."""
    r = math.radians(kat - A0)
    R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
    ts = np.asarray(tip, float) - s * (R @ (TIP - TSUBA))
    return tuple(float(c) for c in (ts + R @ (GRIP - TSUBA) - GRIP - np.asarray(body, float)))


def _planted(pel, torso, head, hair, sink=0.9, kat=90.0, feet=None, root=(0.0, 0.0), tip=None):
    body = (pel[0] + root[0], pel[1] + root[1])
    p = cut(pel, torso, _hand_for(_TIP if tip is None else tip, kat, sink, body), kat, hair=hair, two=True, head=head, feet=feet or _FEET)
    p["blade"] = (sink, sink)
    if root != (0.0, 0.0):
        p["root"] = root
    return p


_last_arm = {}


def _free_to(p, tgt):
    """p with the free hand (HAND_R) at a world point (art px), the arm solved by IK."""
    v = solve(p, {})
    w = fk(v, v["_root"][:2])
    chain(v, w, "upper_arm_r", "forearm_r", HAND_R, np.asarray(tgt, float), dict(_last_arm))
    _last_arm.update({"upper_arm_r": list(v["upper_arm_r"]), "forearm_r": list(v["forearm_r"])})
    return merge(p, {"upper_arm_r": (0, 0, float(v["upper_arm_r"][2])), "forearm_r": (0, 0, float(v["forearm_r"][2]))})


def _roar(pel, torso, head, hair, arm, sink=0.86):
    """the set pose: the sword hand on the pommel of the planted katana, the free arm thrown wide to `arm` (world art px)."""
    p = _planted(pel, torso, head, hair, sink=sink)
    p.pop("two", None)
    return _free_to(p, arm)


_coil = {"sode_l": (0, 0, 6), "sode_r": (0, 0, 5), "tasset_c": (0, 0, 6), "tasset_r": (0, 0, -5), "tasset_l": (0, 0, 5)}
_sink = merge(_coil, {"pelvis": (-2.0, 4.5, 0), "torso": (0, 0, 14), "head": (0, 0, -8), "ponytail": (0, 0, 10), "feet": {"l": (4, 0), "r": (-3, 0)}})
_deep = merge(_sink, {"pelvis": (-2.6, 5.6, 0), "torso": (0, 0, 18), "head": (0, 0, -11), "ponytail": (0, 0, 14)})
_rise = merge(cut((2.0, 1.5, 0), 2, (0, 0), -30, hair=-10, head=-2, feet=_FEET), {"reach": -28})
_over = merge(cut((0.0, 0.0, 0), -10, (2, -18), -120, hair=8, two=True, head=-8, feet={"l": (3, 0), "r": (-2, 0)}), {"root": (0, -2.0)})
_top = merge(_over, {"kat": -128, "torso": (0, 0, -12), "head": (0, 0, -10), "root": (0, -2.5)})
_flick = cut((2.0, 2.0, 0), 6, (10, -1), 52, hair=-3, feet=_FEET)
_home = {"pelvis": (1, 1.5, 0), "torso": (0, 0, 3), "ponytail": (0, 0, -2)}

A["skill_body"] = clip([
    (0, merge(READY, HID), "s"),
    # the sink: thumb on the tsuba, the scabbard turns with the hilt (one line)
    (0.07, _sheathed(_sink, -4.0, 2.0), "o"),
    (0.17, _sheathed(_deep, _SCAB, 3.0), "s"),
    # the draw along the scabbard's line, the arm straightening; the scabbard stays on that line from here to the sheathe
    (0.195, _sheathed(_deep, _SCAB, 7.0, out=True), "i"),
    (0.215, _sheathed(_deep, _SCAB, 11.0, out=True), "l"),
    (0.245, _stay(_rise), "o"),
    # up overhead into both hands, rising tall onto the toes
    (0.30, _stay(_over), "o"),
    (0.36, _stay(_top), "s"),
    # the chop down in front of him and the point into the stones
    (0.40, _stay(merge(_planted((2.5, 4.0, 0), 14, 6, -14, sink=1.0, kat=62, tip=(61.0, 52.0)), {"root": (0, 0)})), "i"),
    (0.43, _stay(_planted((2.5, 5.0, 0), 18, 9, -12, sink=0.86)), "o"),
    (0.50, _stay(_planted((2.0, 4.6, 0), 16, 8, -6, sink=0.86)), "s"),
    # he straightens into the set pose: the sword hand stays on the pommel, the free arm is thrown wide and up, chest out, head back (the roar)
    # as the fire takes him
    (0.60, _stay(_roar((0.5, 2.8, 0), -4, -8, 10, (4.0, 30.0))), "o"),
    (0.76, _stay(_roar((0.3, 2.5, 0), -7, -11, 16, (3.0, 32.0))), "s"),
    (0.89, _stay(_roar((0.2, 2.3, 0), -8, -12, 20, (3.0, 33.0))), "s"),
    (0.98, _stay(_roar((0.4, 2.6, 0), -5, -8, 14, (6.0, 37.0))), "s"),
    # the sword pulled out of the stones, the flick
    (1.03, _stay(merge(cut((1.5, 2.5, 0), 8, _hand_for((60.0, 57.0), 86, 1.0, (1.5, 2.5)), 86, hair=4, two=True, head=0, feet=_FEET), {"blade": (1.0, 1.0)})), "o"),
    (1.07, _stay(_flick), "o"),
    (1.10, _stay(merge(_flick, {"kat": 60})), "s"),
    # the sheathe: the scabbard comes back to the hilt's line first, then the steel slides in along it
    (1.135, _sheathed(_blend(_flick, _home, 0.74), 0.0, 5.5, out=True), "s"),
    (1.16, _sheathed(_home, 0.0, 3.5, out=True), "s"),
    (1.19, merge(REST, HID), "s"),
    (1.40, merge(REST, HID), "s"),
], 1.40, ramp="fire", z=BLADE_Z,
    # the blade's own pixel fire (RigPixFire) burns through the draw and the chop, sinks while the fire sheet climbs the planted blade
    # (make_body_fx.py draws it there, 0.47 - 0.97 s), and comes back when the sword is pulled out
    fx={"flame": [[0, 0], [0.07, 0.5], [0.17, 1.2], [0.25, 1.4], [0.36, 1.8], [0.42, 2.0], [0.46, 0.2], [0.96, 0.2], [1.02, 1.6], [1.1, 0.6], [1.18, 0]],
        "sparks": [[0, 0], [0.08, 0.6], [0.2, 1.2], [0.36, 1.4], [0.42, 2.2], [0.47, 0.3], [0.96, 0.3], [1.02, 1.0], [1.18, 0]],
        "heat": [[0, 0], [0.1, 0.5], [0.25, 0.9], [0.43, 1.2], [0.89, 1.4], [1.1, 0.8], [1.25, 0.2]]})
SMEARS.append(("skill_body", 0.36, 0.40, 110.0))
