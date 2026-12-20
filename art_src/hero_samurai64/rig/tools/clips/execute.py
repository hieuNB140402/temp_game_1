# Diêm La Trảm (EXECUTE on a staggered enemy, motion "execute": he stays home; ExecutionVfx times the effects from the action start; impactMs 1980).
# Round 8: round 4's swing (its keys and poses as they were), the blade's flame and sparks off through the sweep (round 6).
#   0.00-0.16  he sinks into a deep, wide iaido stance (hips low, knees bent, feet planted), the free hand on the scabbard mouth (the scabbard
#              turns with the hilt, one line)
#   0.16-1.50  the head bowed a little, still: the power gathers (the hair and the sode lift a little in its updraft, he sinks a little more)
#   1.50       the head comes up at the enemy and the thumb breaks the scabbard: 2/10 of the blade out along the scabbard's line (the eyes burn)
#   1.50-1.76  the stare, the steel showing at the mouth, still low
#   1.76-1.80  the draw runs out along the scabbard's line (the scabbard stays put from here)
#   1.80-1.90  one level sweep across at chest height (seen from the side: the point goes back, round towards us, forward: a flat half-moon
#              round T, the blade foreshortened as it points at us); the crescent leaves it at the end (ExecutionVfx); 1.90-2.12 held, the
#              arm thrown out level at the enemy
#   2.12-2.48  the flick (chiburi), the point to the mouth and the slow sheathe along the scabbard's line; click at 2.48
#   2.48-2.72  rises back to rest (SkillMotion keeps the clip to the end: "executeStayMs")
_SCAB = -10.0                                  # the scabbard's turn from the stance to the click (the draw comes out along this line)
_SAYA = {"scabbard": (0, 0, _SCAB)}
_BLEN = float(np.linalg.norm(TIP - TSUBA))
_STANCE_FEET = {"l": (5, 0), "r": (-4, 0)}
_DRAW_FEET = {"l": (7, 0), "r": (-5, 0)}
_COIL = {"sode_l": (0, 0, 5), "sode_r": (0, 0, 4), "tasset_c": (0, 0, 5), "tasset_r": (0, 0, -4), "tasset_l": (0, 0, 4)}
# the half-moon: the point runs on the lower half of an ellipse round _T (set below, from the feet), _EA wide and _EB deep, turned by _TILT (deg: the
# front end a little higher, the depth of a level cut seen from a little above): from 180 (behind him) through 90 (round towards us, low,
# the blade foreshortened) to 0 (in front); make_execute_fx.py draws its trace there
_T = np.array([35.5 + 12.0, 61.5 - 33.0])
_EA, _EB, _TILT = 34.0, 15.0, -6.0


def _sheathed(p, slide, scab=_SCAB):
    """p's body with the katana in the scabbard (turned by scab), the hilt pulled out by slide; the blade hidden."""
    q = {k: x for k, x in p.items() if k not in ("kat", "hand", "two", "reach", "blade")}
    q.update({"scabbard": (0, 0, scab), "slide": slide, "blade": (0.0, 0.0)})
    return q


def _mouth(p):
    v = solve(p, {})
    w = fk(v, v["_root"][:2])
    return (w["scabbard"] @ np.linalg.inv(W0["scabbard"]) @ np.array([*wpt(W0, "hilt", TSUBA), 1.0]))[:2]


def _on_line(drawn, s):
    """drawn (a cut() pose) with the katana on the scabbard's line, s of the blade out of the mouth (the blade scaled to s from the tsuba
    points back down the line into the mouth)."""
    p = merge(drawn, _SAYA, {"blade": (s, s)})
    for _ in range(5):
        v = solve(p, {})
        w = fk(v, v["_root"][:2])
        ang = A0 + rot_sum(v, "scabbard")
        u = -np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        err = _mouth(p) + u * _BLEN * s - wpt(w, "hilt", TSUBA)
        p = merge(p, {"kat": ang, "hand": tuple(float(x) for x in np.array(p.get("hand", (0.0, 0.0))) + err)})
    return p


def _tip_el(p, th, kat, sc=1.0):
    """p (a cut() pose) with the blade's point on the half-ellipse at th degrees, the blade at kat, scaled to sc (pointing at us)."""
    c, s_ = math.cos(math.radians(_TILT)), math.sin(math.radians(_TILT))
    e = np.array([_EA * math.cos(math.radians(th)), _EB * math.sin(math.radians(th))])
    tgt = _T + np.array([c * e[0] - s_ * e[1], s_ * e[0] + c * e[1]])
    p = merge(p, _SAYA, {"kat": kat, "blade": (sc, sc)})
    for _ in range(8):
        err = tgt - blade_at(solve(p, {}), 1.0)
        p = merge(p, {"hand": tuple(float(x) for x in np.array(p.get("hand", (0.0, 0.0))) + err)})
    return p


# the stance and the gathering: deep and wide, still, the head bowed a little (world tilt = torso + head)
_LOW_FEET = {"l": (9, 0), "r": (-8, 0)}
_bow = merge(_COIL, {"pelvis": (-2.2, 8.4, 0), "torso": (0, 0, 15), "head": (0, 0, 5), "ponytail": (0, 0, 6), "feet": _LOW_FEET})
_bow2 = merge(_bow, {"pelvis": (-2.4, 8.9, 0), "torso": (0, 0, 16), "head": (0, 0, 6), "ponytail": (0, 0, 11), "sode_l": (0, 0, 8), "sode_r": (0, 0, 7)})
_bow3 = merge(_bow, {"pelvis": (-2.6, 9.3, 0), "torso": (0, 0, 17), "head": (0, 0, 6), "ponytail": (0, 0, 16), "sode_l": (0, 0, 11),
                     "sode_r": (0, 0, 10), "tasset_c": (0, 0, 9), "tasset_l": (0, 0, 7)})
# the head up, the glare, still low; the draw uncoils him forward but keeps him down
_glare = merge(_COIL, cut((-2.4, 9.2, 0), 15, (0, 0), 0, hair=8, head=-19, feet=_LOW_FEET))
_glare2 = merge(_glare, {"pelvis": (-2.5, 9.4, 0), "head": (0, 0, -20)})
_draw1 = cut((-1.0, 8.6, 0), 12, (0, 0), 0, hair=4, head=-16, feet=_LOW_FEET)
_draw2 = cut((0.0, 8.0, 0), 9, (0, 0), 0, hair=0, head=-13, feet={"l": (10, 0), "r": (-8, 0)})
_out = _on_line(_draw2, 1.0)
# the sweep: the body turning through it, still low
_SW_FEET = {"l": (11, 0), "r": (-8, 0)}
_sw1 = cut((0.6, 7.6, 0), 6, (0, 0), 0, hair=-4, head=-10, feet=_SW_FEET)
_sw2 = cut((1.6, 7.0, 0), 2, (0, 0), 0, hair=-10, head=-8, feet=_SW_FEET)
_sw3 = cut((2.6, 6.6, 0), -2, (0, 0), 0, hair=-14, head=-6, feet=_SW_FEET)
_ft = cut((2.9, 6.6, 0), -3, (0, 0), 0, hair=-16, head=-6, feet=_SW_FEET)
_held = cut((2.8, 6.8, 0), -2, (0, 0), 0, hair=-10, head=-6, feet=_SW_FEET)
# the flick, the sheathe, rising
_flick = cut((2.4, 6.6, 0), 4, (10, 0), 34, hair=-2, head=-6, feet=_SW_FEET)
_noto = cut((1.6, 6.4, 0), 8, (0, 0), 0, hair=-2, head=-6, feet=_SW_FEET)
_after = merge(_COIL, {"pelvis": (1.0, 4.4, 0), "torso": (0, 0, 7), "head": (0, 0, -6), "ponytail": (0, 0, -2), "feet": {"l": (9, 0), "r": (-7, 0)}})

A["skill_execute"] = clip([
    (0, merge(READY, HID), "s"),
    (0.16, _sheathed(_bow, 1.8, -6.0), "o"),
    (0.40, _sheathed(_bow, 2.0, _SCAB), "s"),
    (0.95, _sheathed(_bow2, 2.0, _SCAB), "s"),
    (1.44, _sheathed(_bow3, 2.0, _SCAB), "s"),
    # the head up and the koiguchi: 2/10 of the steel out along the scabbard's line
    (1.50, _on_line(_glare, 0.2), "o"),
    (1.76, _on_line(_glare2, 0.2), "s"),
    # the draw along the line, then the level sweep (one frame each at 30 fps: 1.833 1.867 1.90)
    (1.78, _on_line(_draw1, 0.6), "i"),
    (1.80, _out, "l"),
    (1.833, _tip_el(_sw1, 168.0, 176.0, 1.0), "l"),
    (1.867, _tip_el(_sw2, 94.0, 104.0, 0.32), "l"),
    (1.90, _tip_el(_sw3, 6.0, 2.0, 1.0), "o"),
    (1.94, _tip_el(_ft, -4.0, -8.0, 1.0), "o"),
    (2.12, _tip_el(_held, -3.0, -6.0, 1.0), "s"),
    (2.20, _flick, "o"),
    # the sheathe: the point to the mouth, the steel slides in along the scabbard's line, slow, the last of it fast: click at 2.48
    (2.30, _on_line(_noto, 0.98), "s"),
    (2.42, _on_line(merge(_noto, {"pelvis": (1.4, 6.0, 0)}), 0.5), "s"),
    (2.465, _on_line(merge(_noto, {"pelvis": (1.2, 5.6, 0)}), 0.16), "i"),
    (2.48, _sheathed(_after, 0.3), "o"),            # click
    (2.56, _sheathed(_after, 0.0, -6.0), "s"),
    (2.72, merge(REST, HID), "s"),
], 2.72, ramp="inferno", z=BLADE_Z,
    fx={"heat": [[0, 0], [1.48, 0], [1.5, 1.2], [1.78, 1.4], [1.86, 2.0], [2.0, 1.6], [2.3, 0.8], [2.48, 0]],
        # no flame through the sweep (its tongues stay where they are born: they hung in the air on its path), up on the held blade
        "flame": [[0, 0], [1.48, 0], [1.5, 0.3], [1.76, 0.4], [1.80, 0.0], [1.90, 0.0], [1.93, 1.8], [2.05, 1.0], [2.3, 0.3], [2.48, 0]],
        # no sparks in the sweep (they hung near him after the launch): at the koiguchi, the flick and the click only
        "sparks": [[0, 0], [1.48, 0], [1.5, 0.8], [1.56, 0.1], [1.78, 0.1], [1.80, 0.0], [2.14, 0.0], [2.23, 1.0], [2.3, 0.1], [2.48, 0.6], [2.52, 0]]})
EXECUTE_T = _T                                   # the half-moon's centre (art px of the rig) for the checks
# no baked smear: the half-moon's trace and the crescent are the FX (make_execute_fx.py, execute64_draw / execute64_qi, round 7's flat
# crescent: its trace is placed at the end of this sweep, its belly on the point at 1.90, make_execute_fx.py TRACE_AT)
