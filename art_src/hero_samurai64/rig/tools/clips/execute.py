# Diêm La Trảm (EXECUTE on a staggered enemy, motion "execute": he stays home; ExecutionVfx times the effects from the action start; impactMs 1980).
# Reworked with the owner on 2026-12-22 ("Nén lực rồi bùng"); the swing's path (the half-moon) is round 4's, STEP further forward.
#   0.00-0.16  he sinks into a deep, wide iaido stance, the free hand on the scabbard mouth (the scabbard turns with the hilt, one line)
#   0.16-1.50  the power gathers: three breaths, each winds him further back over the hilt and lower, the hair and the sode lift more each time;
#              from 1.10 on the armour trembles
#   1.50-1.76  the head snaps up at the enemy, the thumb breaks the scabbard: 2/10 of the blade out (the eyes burn); the stare, trembling
#   1.76-1.80  the draw runs out along the scabbard's line as the front foot shoots out
#   1.80-1.90  one long stamping step (STEP, the whole body) with the hips through one level sweep (a flat half-moon round _T, the blade
#              foreshortened as it points at us); the crescent leaves it at the end (ExecutionVfx)
#   1.90-2.22  the momentum drags him on over the front knee, the arm thrown out at the enemy; he holds while the crescent goes through it
#   2.22-2.44  rises, flicks the fire off (chiburi), steps back; the point to the mouth and the slow sheathe; click at 2.64
#   2.64-2.90  rises back to rest (SkillMotion keeps the clip to the end: "executeStayMs")
STEP = 14.0                                    # art px: make_execute_fx.py's trace and data/skills.json qi "from" stand this much further forward
_SCAB = -10.0                                  # the scabbard's turn from the stance to the click (the draw comes out along this line)
_SAYA = {"scabbard": (0, 0, _SCAB)}
_BLEN = float(np.linalg.norm(TIP - TSUBA))
_STANCE_FEET = {"l": (5, 0), "r": (-4, 0)}
_DRAW_FEET = {"l": (7, 0), "r": (-5, 0)}
_COIL = {"sode_l": (0, 0, 5), "sode_r": (0, 0, 4), "tasset_c": (0, 0, 5), "tasset_r": (0, 0, -4), "tasset_l": (0, 0, 4)}
# the half-moon: the point runs on the lower half of an ellipse round _T (set below, from the feet), _EA wide and _EB deep, turned by _TILT (deg: the
# front end a little higher, the depth of a level cut seen from a little above): from 180 (behind him) through 90 (round towards us, low,
# the blade foreshortened) to 0 (in front); make_execute_fx.py draws its trace there
_T = np.array([35.5 + 12.0 + STEP, 61.5 - 33.0])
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


def _tip_el(p, th, kat, sc=1.0, push=(0.0, 0.0)):
    """p (a cut() pose) with the blade's point on the half-ellipse at th degrees, the blade at kat, scaled to sc (pointing at us), the whole curve moved by push."""
    c, s_ = math.cos(math.radians(_TILT)), math.sin(math.radians(_TILT))
    e = np.array([_EA * math.cos(math.radians(th)), _EB * math.sin(math.radians(th))])
    tgt = _T + np.array(push) + np.array([c * e[0] - s_ * e[1], s_ * e[0] + c * e[1]])
    p = merge(p, _SAYA, {"kat": kat, "blade": (sc, sc)})
    for _ in range(8):
        err = tgt - blade_at(solve(p, {}), 1.0)
        p = merge(p, {"hand": tuple(float(x) for x in np.array(p.get("hand", (0.0, 0.0))) + err)})
    return p


# the stance and the gathering: deep and wide; k = how far he is wound up (0..1)
_LOW_FEET = {"l": (9, 0), "r": (-8, 0)}


def _st_e(p):
    return merge(p, _SAYA)


def _wound(k, y=0.0, shake=0.0):
    """Wound up by k, y px lower on the breath, shake -1..1 of the trembling."""
    return merge(_COIL, {"pelvis": (-2.2 - 4.3 * k + 0.45 * shake, 7.6 + 2.2 * k + y, 0), "torso": (0, 0, 13 + 13 * k + 1.2 * shake), "head": (0, 0, 4 + 5 * k - 1.0 * shake),
                         "ponytail": (0, 0, 4 + 34 * k + 4 * shake), "sode_l": (0, 0, 5 + 15 * k - 5 * shake), "sode_r": (0, 0, 4 + 14 * k + 5 * shake),
                         "tasset_c": (0, 0, 5 + 7 * k + 3 * shake), "tasset_l": (0, 0, 4 + 6 * k - 3 * shake), "tasset_r": (0, 0, -4 - 4 * k), "feet": _LOW_FEET})


def _glared(y, shake=0.0):
    """The head up, the glare, still wound; a cut() pose for _on_line."""
    p = cut((-5.6 + 0.45 * shake, 9.6 + y, 0), 20 + 1.0 * shake, (0, 0), 0, hair=26 + 5 * shake, head=-26, feet=_LOW_FEET)
    p.update({"sode_l": (0, 0, 14 - 5 * shake), "sode_r": (0, 0, 12 + 5 * shake)})
    return p


def _lunge(root, pel, torso, hair, head, l, r):
    """A pose of the step: root = how far he is carried, l / r = the feet in the world (art px from their rest)."""
    return cut(pel, torso, (0, 0), 0, hair=hair, head=head, feet={"l": (l[0] - root, l[1]), "r": (r[0] - root, r[1])}, root=(root, 0))


_draw1 = _lunge(1.5, (-3.0, 8.6, 0), 18, 12, -20, (14, -4), (-8, 0))
_out = _on_line(_lunge(5.0, (-1.5, 7.4, 0), 14, 2, -17, (19, -5), (-7, 0)), 1.0)
# the sweep: the hips drive through it, the front foot stamps down with the blade in front of us, the back foot is dragged up
_sw1 = _lunge(9.0, (0.5, 7.0, 0), 8, -14, -12, (22, -4), (-2, 0))
_sw2 = _lunge(12.0, (2.0, 7.6, 0), 2, -28, -8, (24, 0), (2, 0))
_sw3 = _lunge(STEP, (3.6, 8.6, 0), -4, -36, -4, (25, 0), (4, 0))
_ft = _lunge(STEP, (4.6, 9.4, 0), 6, -34, -6, (25, 0), (4.5, 0))
_pull = _lunge(STEP, (6.6, 11.2, 0), 27, 18, -20, (25, 0), (5, 0))
_held = _lunge(STEP, (6.0, 10.6, 0), 23, 5, -18, (25, 0), (5, 0))
# the flick, the step back, the sheathe, rising
_flick = _lunge(10.0, (3.0, 6.8, 0), 6, -12, -6, (21, 0), (1, 0))
_flick.update({"hand": (11, -2), "kat": 34})
_back = _lunge(3.5, (1.6, 5.8, 0), 6, 6, -6, (13, -3), (-4, 0))
_back.update({"hand": (8, -4), "kat": 52})
_noto = cut((1.6, 6.0, 0), 9, (0, 0), 0, hair=2, head=-2, feet={"l": (10, 0), "r": (-6, 0)})
_after = merge(_COIL, {"pelvis": (1.0, 4.4, 0), "torso": (0, 0, 8), "head": (0, 0, 2), "ponytail": (0, 0, -2), "feet": {"l": (9, 0), "r": (-6, 0)}})

_gather = [(0.16, _wound(0.0, 1.2), "o")]
for _i, (_t0, _k0, _k1) in enumerate([(0.16, 0.0, 0.34), (0.60, 0.34, 0.68), (1.04, 0.68, 1.0)]):     # each breath: he swells a little, then presses down harder
    _gather += [(_t0 + 0.20, _wound(_k0 + 0.02, -1.0), "s"), (_t0 + 0.32, _wound(_k1, 0.9), "i"), (_t0 + 0.44, _wound(_k1), "o")]
_gather = [(t, q, e) for t, q, e in _gather if t < 1.40]
_gather += [(1.40 + 0.03 * n, _wound(1.0 + 0.02 * n, 0.2 + 0.1 * n, (-1) ** n), "l") for n in range(3)]
A["skill_execute"] = clip([(0, merge(READY, HID), "s")] + [(t, _sheathed(q, 1.8 if t < 0.2 else 2.0, -6.0 if t < 0.2 else _SCAB), e) for t, q, e in _gather] + [
    # the head up and the koiguchi: 2/10 of the steel out along the scabbard's line; the stare, the whole armour trembling
    (1.50, _on_line(_glared(0.0), 0.2), "o"),
] + [(1.54 + 0.035 * n, _on_line(_glared(0.08 * n, 0.8 * (-1) ** n), 0.2), "l") for n in range(6)] + [
    (1.755, _on_line(_glared(0.9), 0.2), "s"),
    # the draw along the line, then the level sweep (one frame each at 30 fps: 1.833 1.867 1.90)
    (1.78, _on_line(_draw1, 0.6), "i"),
    (1.80, _out, "l"),
    (1.833, _tip_el(_sw1, 168.0, 176.0, 1.0), "l"),
    (1.867, _tip_el(_sw2, 94.0, 104.0, 0.32), "l"),
    (1.90, _tip_el(_sw3, 6.0, 2.0, 1.0), "o"),
    (1.94, _tip_el(_ft, -4.0, -8.0, 1.0, (2, 0)), "o"),
    (2.05, _tip_el(_pull, -3.0, -4.0, 1.0, (6, 6)), "o"),
    (2.22, _tip_el(_held, -3.0, -5.0, 1.0, (5.5, 5)), "s"),
    (2.30, _st_e(_flick), "o"),
    (2.36, _st_e(merge(_flick, {"kat": 40})), "s"),
    (2.43, _st_e(_back), "s"),
    # the sheathe: the point to the mouth, the steel slides in along the scabbard's line, slow, the last of it fast: click at 2.64
    (2.50, _on_line(_noto, 0.98), "s"),
    (2.59, _on_line(merge(_noto, {"pelvis": (1.4, 5.8, 0)}), 0.45), "s"),
    (2.625, _on_line(merge(_noto, {"pelvis": (1.2, 5.6, 0)}), 0.16), "i"),
    (2.64, _sheathed(_after, 0.3), "o"),            # click
    (2.72, _sheathed(_after, 0.0, -6.0), "s"),
    (2.90, merge(REST, HID), "s"),
], 2.90, ramp="inferno", z=BLADE_Z,
    fx={"heat": [[0, 0], [1.48, 0], [1.5, 1.2], [1.78, 1.4], [1.86, 2.0], [2.0, 1.6], [2.4, 0.8], [2.64, 0]],
        # no flame through the sweep (its tongues stay where they are born: they hung in the air on its path), up on the held blade
        "flame": [[0, 0], [1.48, 0], [1.5, 0.3], [1.76, 0.4], [1.80, 0.0], [1.90, 0.0], [1.93, 1.8], [2.15, 1.0], [2.42, 0.3], [2.64, 0]],
        # no sparks in the sweep (they hung near him after the launch): at the koiguchi, the flick and the click only
        "sparks": [[0, 0], [1.48, 0], [1.5, 0.8], [1.56, 0.1], [1.78, 0.1], [1.80, 0.0], [2.24, 0.0], [2.31, 1.0], [2.42, 0.1], [2.64, 0.6], [2.68, 0]]})
EXECUTE_T = _T                                   # the half-moon's centre (art px of the rig) for the checks
# no baked smear: the half-moon's trace and the crescent are the FX (make_execute_fx.py, execute64_draw / execute64_qi, round 7's flat
# crescent: its trace is placed at the end of this sweep, its belly on the point at 1.90, make_execute_fx.py TRACE_AT)
