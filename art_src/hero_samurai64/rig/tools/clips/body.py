# Bất Diệt Hỏa Thân (selfOnly, windupAnim skill_body, windupMs 1150: the clip is 1.40 s, the action's length; he is home by 1.17 s).
# He sinks with the thumb on the tsuba (the scabbard turns with the hilt, one line, fire leaking at the mouth) -> draws along the scabbard's line on a
# straight arm and swings the katana up overhead into both hands, rising tall -> chops it down in front of him and drives the point into the stones
# (0.42 s) -> the fire climbs the blade into his hands and takes his body; he folds over it, shaking (the owner's call, 2026-12-22: "Chịu lửa rồi gầm lên"),
# then springs open, the free arm flung wide, head back, roaring (make_body_fx.py draws the fire on this clip: the climb, the blaze off his back, at its
# peak at the impact 0.89 s when the buff and the Luyện Ngục stance land) -> pulls the sword out, flicks, the scabbard comes back to the hilt's line and the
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


def _suffer():
    """0.62 - 0.80: the fire runs up his arms into his chest; he folds over the hilt, shaking, lower with every beat."""
    out = []
    for i in range(10):
        u, k = i / 9.0, 1.0 if i % 2 else -1.0
        out.append((round(0.62 + 0.18 * u, 3), _stay(_planted((-1.5 + 0.7 * k, 7.0 + 3.0 * u, 0), 23 + 6 * u + 2.0 * k, 16 + 5 * u - 3 * k, -10 + 9 * k, sink=0.86)), "l"))
    return out


def _roar(pel, torso, head, hair, arm, sink=0.86, root=(0.0, 0.0)):
    """the set pose: the sword hand on the pommel of the planted katana, the free arm thrown wide to `arm` (world art px)."""
    p = _planted(pel, torso, head, hair, sink=sink, root=root)
    p.update(sode_l=(0, 0, -9), sode_r=(0, 0, 11))
    p.pop("two", None)
    return _free_to(p, arm)


_coil = {"sode_l": (0, 0, 6), "sode_r": (0, 0, 5), "tasset_c": (0, 0, 6), "tasset_r": (0, 0, -5), "tasset_l": (0, 0, 5)}
_sink = merge(_coil, {"pelvis": (-2.0, 4.5, 0), "torso": (0, 0, 14), "head": (0, 0, -8), "ponytail": (0, 0, 10), "feet": {"l": (4, 0), "r": (-3, 0)}})
_deep = merge(_sink, {"pelvis": (-2.6, 5.6, 0), "torso": (0, 0, 18), "head": (0, 0, -11), "ponytail": (0, 0, 14)})
_rise = merge(cut((2.0, 1.5, 0), 2, (0, 0), -30, hair=-10, head=-2, feet=_FEET), {"reach": -28})
_over = merge(cut((0.0, 0.0, 0), -10, (2, -18), -120, hair=8, two=True, head=-8, feet={"l": (3, 0), "r": (-2, 0)}), {"root": (0, -2.0)})
_top = merge(cut((1.0, -1.0, 0), -15, (5, -20), -98, hair=16, two=True, head=-13, feet={"l": (3, 0), "r": (-3, 0)}), {"root": (0, -5.0)})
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
    # the chop down in front of him, the whole weight behind it, and the point into the stones
    (0.40, _stay(merge(_planted((4.0, 5.0, 0), 18, 4, -18, sink=1.0, kat=62, tip=(61.0, 52.0)), {"root": (0, 0)})), "i"),
    (0.43, _stay(_planted((4.0, 8.5, 0), 28, 8, -20, sink=0.86)), "o"),
    (0.50, _stay(_planted((3.0, 5.6, 0), 17, 2, 6, sink=0.86)), "s"),
    # the fire is in his hands: he rears from it ...
    (0.56, _stay(_planted((1.5, 3.6, 0), 4, -4, 14, sink=0.86)), "o"),
] + _suffer() + [
    # ... and throws it open: up off his heels, the free arm flung wide, chest out, head back, roaring as the blaze stands up behind him
    (0.845, _stay(_planted((0.0, 7.0, 0), 18, 14, -10, sink=0.86)), "i"),
    (0.86, _stay(_roar((2.7, 4.5, 0), 8, 2, -16, (12.0, 38.0), root=(0.0, -0.7))), "l"),
    (0.875, _stay(_roar((2.9, 1.8, 0), -5, -8, -26, (8.0, 28.0), root=(0.0, -1.4))), "l"),
    (0.89, _stay(_roar((3.0, -0.5, 0), -15, -16, -30, (7.0, 21.0), root=(0.0, -2.0))), "o"),
    (0.925, _stay(_roar((2.6, 0.4, 0), -18, -20, 26, (5.0, 24.0), root=(0.0, -2.0))), "s"),
    (0.955, _stay(_roar((3.0, 0.2, 0), -17, -19, 14, (6.0, 22.0), root=(0.0, -2.0))), "s"),
    (0.99, _stay(_roar((2.6, 0.8, 0), -15, -16, 24, (6.0, 25.0), root=(0.0, -1.5))), "s"),
    # the sword pulled out of the stones and flicked wide, the last fire thrown off it
    (1.05, _stay(merge(cut((2.5, 3.0, 0), 6, _hand_for((60.0, 54.0), 80, 1.0, (2.5, 3.0)), 80, hair=-10, head=0, feet=_FEET), {"blade": (1.0, 1.0)})), "o"),
    (1.09, _stay(cut((2.5, 2.6, 0), 0, (14, -4), -4, hair=-14, head=-4, feet=_FEET)), "o"),
    (1.13, _stay(cut((2.5, 3.0, 0), 8, (11, 0), 56, hair=4, feet=_FEET)), "o"),
    (1.17, _stay(cut((2.3, 2.8, 0), 8, (10, 0), 54, hair=2, feet=_FEET)), "s"),
    # the sheathe: the blade turns under onto the scabbard's line and slides home, his eyes on it
    (1.22, merge(cut((1.8, 2.4, 0), 6, (5, 0), 112, head=5, hair=0, feet=_FEET), {"blade": (0.95, 0.95), "scabbard": (0, 0, _SCAB * 0.5)}), "s"),
    (1.29, merge(cut((1.2, 2.0, 0), 5, (0, 0), 152, head=9, hair=-2, feet=_FEET), {"blade": (0.12, 0.12)}), "s"),
    (1.33, merge({"pelvis": (0.8, 2.0, 0), "torso": (0, 0, 4), "head": (0, 0, 7), "slide": 0.5, "ponytail": (0, 0, -2), "feet": _FEET}, HID), "s"),
    (1.40, merge(REST, HID), "s"),
], 1.40, ramp="fire", z=BLADE_Z,
    # the blade's own pixel fire (RigPixFire) burns through the draw and the chop, sinks while the fire sheet climbs the planted blade
    # (make_body_fx.py draws it there, 0.47 - 0.97 s), and comes back when the sword is pulled out
    fx={"flame": [[0, 0], [0.07, 0.5], [0.17, 1.2], [0.25, 1.4], [0.36, 1.8], [0.42, 2.0], [0.46, 0.2], [0.96, 0.2], [1.02, 1.6], [1.1, 0.6], [1.18, 0]],
        "sparks": [[0, 0], [0.08, 0.6], [0.2, 1.2], [0.36, 1.4], [0.42, 2.2], [0.47, 0.3], [0.96, 0.3], [1.02, 1.0], [1.18, 0]],
        "heat": [[0, 0], [0.1, 0.5], [0.25, 0.9], [0.43, 1.2], [0.89, 1.4], [1.1, 0.8], [1.25, 0.2]]})
SMEARS.append(("skill_body", 0.36, 0.40, 110.0))
