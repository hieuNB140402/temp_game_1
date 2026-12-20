# Hỏa Ngục Dấu Ấn (motion "stay", impactMs 480, stayMs 720): a quick iaido brand. He sinks with the thumb on the tsuba while the scabbard turns
# level with the hilt (one line), the steel runs out forward along that line (0.10 - 0.15 s), comes round towards us and snaps up in a short
# flick on a straight arm that throws the burning brand off the point at the enemy (0.19 s); holds the point on him while the brand flies and
# sears into his chest (0.29 s) and its fire climbs over his head; a chiburi flick (0.34 s), the scabbard comes back to the hilt's line and the
# steel slides home: the tsuba clicks at 0.48 s and the mark over the enemy ignites (the impact). Effects: fx/make_mark_fx.py.
_L = 21.6      # tsuba -> tip (art px): a blade pulled out s px shows s / _L of itself
_SC = 18.0     # the scabbard turned level for the draw: the steel runs out forward along this line; it stays there until the sheathe


def _sh(p, scab, slide, out=False):
    """p's body with the katana in the scabbard (turned by scab, the hilt riding it), pulled out by slide; out = the steel out of the mouth shows."""
    q = {k: x for k, x in p.items() if k not in ("kat", "hand", "two", "reach")}
    q.update({"scabbard": (0, 0, scab), "slide": slide, "blade": (slide / _L, slide / _L) if out else (0.0, 0.0)})
    return q


def _mix(a, b, u):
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


def _st(p):
    """a drawn key: the scabbard stays where the draw left it."""
    return merge(p, {"scabbard": (0, 0, _SC)})


_MK_FEET = {"l": (5, 0), "r": (-4, 0)}
_mk_coil = {"pelvis": (-1.5, 3.8, 0), "torso": (0, 0, 14), "head": (0, 0, -9), "ponytail": (0, 0, 10), "sode_l": (0, 0, 5), "sode_r": (0, 0, 4),
            "tasset_c": (0, 0, 5), "tasset_r": (0, 0, -4), "tasset_l": (0, 0, 4), "feet": {"l": (4, 0), "r": (-3, 0)}}
_mk_lean = merge(_mk_coil, {"pelvis": (1.0, 3.6, 0), "torso": (0, 0, 18), "head": (0, 0, -12), "ponytail": (0, 0, 4), "feet": _MK_FEET})
# the flick: the point comes up past the enemy's chest on a straight arm (the brand leaves it as it points at him)
_mk_low = merge(cut((3.0, 3.4, 0), 12, (0, 0), 3, hair=-10, head=-6, feet=_MK_FEET), {"reach": 3})
_mk_up = merge(cut((3.5, 2.6, 0), 6, (0, 0), -22, hair=-16, head=-3, feet=_MK_FEET), {"reach": -16})
_mk_hold = merge(_mk_up, {"kat": -19, "reach": -15, "torso": (0, 0, 4), "pelvis": (3.5, 2.4, 0)})
_mk_flick = cut((2.5, 2.2, 0), 8, (10, -3), 40, hair=-4, feet=wide)
_mk_home = {"pelvis": (1, 1.5, 0), "torso": (0, 0, 3), "ponytail": (0, 0, -2)}
A["skill_mark"] = clip([
    (0, merge(READY, HID), "s"),
    # the coil: the thumb on the tsuba, the scabbard turns level and the hilt turns with it (one line)
    (0.06, _sh(_mk_coil, 8.0, 2.0), "o"),
    (0.10, _sh(merge(_mk_coil, {"pelvis": (-1.8, 4.2, 0), "torso": (0, 0, 16)}), _SC, 3.0), "s"),
    # the draw: the hilt runs out forward along the scabbard's line, the steel shows as it leaves the mouth
    (0.125, _sh(_mk_lean, _SC, 8.0, out=True), "i"),
    (0.145, _sh(_mk_lean, _SC, 13.0, out=True), "l"),
    # free of the mouth the blade turns towards us and grows out of the tsuba already pointing at the enemy (a level draw, no swing from
    # below), the arm thrown out straight; then it snaps up: the flick
    (0.158, _st(merge(cut((2.2, 3.6, 0), 15, (4, -1), -2, hair=-8, head=-10, feet=_MK_FEET), {"blade": (0.15, 0.15)})), "l"),
    (0.178, _st(merge(_mk_low, {"blade": (1.0, 1.0)})), "o"),
    (0.20, _st(_mk_up), "o"),
    (0.26, _st(_mk_hold), "s"),
    (0.32, _st(merge(_mk_hold, {"kat": -20, "reach": -16})), "s"),
    # chiburi, then the sheathe: the scabbard comes back to the hilt's line first, the steel slides in along it, the tsuba clicks (0.48)
    (0.36, _st(_mk_flick), "o"),
    (0.39, _st(merge(_mk_flick, {"kat": 46})), "s"),
    (0.43, _sh(_mix(_mk_flick, _mk_home, 0.7), 0.0, 6.0, out=True), "s"),
    (0.465, _sh(_mk_home, 0.0, 2.5, out=True), "s"),
    (0.48, merge(READY, {"slide": 0.0, "pelvis": (0.5, 2.2, 0), "torso": (0, 0, 6)}, HID), "o"),
    (0.60, merge(READY, HID), "s"),
    (0.72, merge(REST, HID), "s"),
], 0.72, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.06, 0.6], [0.14, 0.8], [0.17, 0.8], [0.20, 1.8], [0.30, 1.4], [0.40, 0.6], [0.48, 0]],
        "sparks": [[0, 0], [0.06, 0.6], [0.12, 1.2], [0.19, 2.4], [0.26, 1.0], [0.40, 0.3], [0.48, 1.4], [0.56, 0]],
        "heat": [[0, 0], [0.1, 0.6], [0.2, 1.2], [0.40, 0.8], [0.6, 0.2]]})
