# Đoạn Hồn Trảm (motion "pierce" with the skill's "pierce" timing: he stays still 0.34 s, vanishes, is behind the enemy at 0.39 s and holds
# there to 1.01 s, then slides home in 0.3 s; impactMs 800, the clip is 1.31 s, the action's length = 850 ms + impactMs - 340).
#   0.00-0.10  he settles into a still iaido stance, the free hand on the scabbard mouth (the scabbard turns with the hilt, one line)
#   0.10-0.28  nothing moves but the thumb: it pushes the tsuba out of the mouth (koiguchi), a cold glint on the steel
#   0.28-0.34  the draw starts along the scabbard's line (seen for a frame), and he is gone (SkillMotion hides him for the pass)
#   0.39-0.52  behind the enemy, his back to it, the finish of a falling cut "\" held on a straight arm, the point low (never through the floor)
#   0.52-0.60  the flick (chiburi), 0.60-0.78 the slow sheathe along the scabbard's line; the tsuba clicks home at 0.78
#   0.80       the impact: only now the cut opens on the enemy (make_sever_fx.py); he stands still, hand on the hilt, to 1.01; home
_SCAB = -10.0                                  # the scabbard's turn from the stance to the click (the draw comes out along this line)
_SAYA = {"scabbard": (0, 0, _SCAB)}
_BLEN = float(np.linalg.norm(TIP - TSUBA))
_STANCE_FEET = {"l": (5, 0), "r": (-4, 0)}
_coil = {"sode_l": (0, 0, 5), "sode_r": (0, 0, 4), "tasset_c": (0, 0, 5), "tasset_r": (0, 0, -4), "tasset_l": (0, 0, 4)}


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


# the stance: low but upright, weight forward, eyes on the enemy
_stance = merge(_coil, {"pelvis": (-1.5, 4.0, 0), "torso": (0, 0, 12), "head": (0, 0, -9), "ponytail": (0, 0, 8), "feet": _STANCE_FEET})
_still = merge(_stance, {"pelvis": (-1.7, 4.4, 0), "torso": (0, 0, 13), "head": (0, 0, -10)})
_draw = cut((0.5, 4.4, 0), 16, (0, 0), 0, hair=2, head=-12, feet={"l": (6, 0), "r": (-5, 0)})
# behind the enemy, his back to it: the cut is over before he is seen; low in the lunge, the blade trails back at the enemy (compact: the
# point stays on screen and above the stones), the free hand on the scabbard mouth
_LUNGE = {"l": (7, 0), "r": (-6, 0)}
_fin = cut((3.0, 5.0, 0), 18, (12, 3), 160, hair=-16, head=-4, feet=_LUNGE)
_fin2 = merge(_fin, {"pelvis": (3.1, 5.2, 0), "torso": (0, 0, 19), "ponytail": (0, 0, -9), "kat": 159, "hand": (12, 3.3)})
_after = merge(_coil, {"pelvis": (1.0, 3.2, 0), "torso": (0, 0, 8), "head": (0, 0, -6), "ponytail": (0, 0, -2), "feet": _LUNGE})
_noto = cut((2.0, 4.2, 0), 12, (0, 0), 0, hair=-4, head=-6, feet=_LUNGE)
A["skill_sever"] = clip([
    (0, merge(READY, HID), "s"),
    (0.10, _sheathed(_stance, 2.0, -6.0), "o"),
    (0.17, _sheathed(_still, 2.2, _SCAB), "s"),
    # the still, slow draw along the scabbard's line: the steel comes out of the mouth, cold
    (0.21, _on_line(_draw, 0.08), "s"),
    (0.29, _on_line(_draw, 0.3), "l"),
    (0.335, _on_line(merge(_draw, {"pelvis": (0.8, 4.5, 0), "torso": (0, 0, 17)}), 0.48), "i"),
    (0.37, _fin, "o"),                               # unseen: he is passing through
    (0.56, _fin2, "s"),
    # the sheathe: the point to the mouth, then the steel slides in along the scabbard's line, slow, the last of it fast: click at 0.785
    (0.62, _on_line(_noto, 0.98), "s"),
    (0.72, _on_line(merge(_noto, {"pelvis": (1.8, 4.0, 0)}), 0.5), "s"),
    (0.765, _on_line(merge(_noto, {"pelvis": (1.6, 3.8, 0)}), 0.18), "i"),
    (0.785, _sheathed(_after, 0.3), "o"),            # click
    (0.86, _sheathed(_after, 0.0, -6.0), "s"),
    (1.01, _sheathed(merge(_after, {"pelvis": (0.8, 2.6, 0), "torso": (0, 0, 6)}), 0.0, -3.0), "s"),
    (1.20, merge(REST, HID), "s"),
    (1.31, merge(REST, HID), "s"),
], 1.31, ramp="spark", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.1, 0.3], [0.29, 0.6], [0.34, 0.9], [0.39, 0.8], [0.56, 0.5], [0.72, 0.2], [0.785, 0]],
        "sparks": [[0, 0], [0.2, 0.3], [0.33, 1.0], [0.39, 1.4], [0.5, 0.3], [0.765, 0.2], [0.785, 1.2], [0.84, 0]],
        "heat": [[0, 0], [0.2, 0.6], [0.3, 1.0], [0.62, 1.0], [0.785, 0.4], [1.0, 0]]})
