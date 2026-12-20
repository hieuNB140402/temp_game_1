# U Minh Bộ (motion "shadow_step", data/skills.json "shadowStep"): he sinks into an iaido crouch and comes apart into the shadow at his feet (0.14 - 0.21),
# climbs out of it coiled behind the enemy facing its back (the game flips the sprite; 0.25 - 0.32), draws (0.31 - 0.39) and thrusts up through its back
# (impact 0.45), drives it in, tears it out with a twist, flicks the fire off and goes back into the shadow (0.69) - or, when the enemy answers at once,
# sheathes where he stands (0.72 - 0.86).
# Scabbard and katana are one line until the draw: the sheathed keys carry the hilt on the scabbard; the draw pulls the steel out along the scabbard's
# line (on_line: the visible blade runs from the tsuba back into the mouth), and only then does the blade come round past us (foreshortened) into the
# thrust; the scabbard keeps its angle from the draw to the sheathe, which goes back in along the same line.
sink = merge(low, {"pelvis": (-2.6, 6.6, 0), "torso": (0, 0, 24), "head": (0, 0, -13), "ponytail": (0, 0, 18), "slide": 3.5,
                   "feet": {"l": (5, 0), "r": (-3, 0)}})
coil = merge(low, {"pelvis": (0.5, 5.5, 0), "torso": (0, 0, 28), "head": (0, 0, -15), "ponytail": (0, 0, 22), "slide": 3.5,
                   "feet": {"l": (5, -2), "r": (-6, 0)}})
SAYA = {"scabbard": low["scabbard"]}   # the scabbard stays put from the draw to the sheathe
BLADE_LEN = float(np.linalg.norm(TIP - TSUBA))


def on_line(drawn, s):
    """drawn (a cut() pose) with the katana on the scabbard's line, s of the blade out of the mouth: the hand is placed so the tsuba sits
    s x the blade's length up the line from the mouth, and the blade (scaled to s from the tsuba) points back down the line into it."""
    p = merge(drawn, SAYA, {"blade": (s, s)})
    for _ in range(4):
        v = solve(p, {})
        w = fk(v, v["_root"][:2])
        ang = A0 + rot_sum(v, "scabbard")
        u = -np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        mouth = (w["scabbard"] @ np.linalg.inv(W0["scabbard"]) @ np.array([*wpt(W0, "hilt", TSUBA), 1.0]))[:2]
        err = mouth + u * BLADE_LEN * s - wpt(w, "hilt", TSUBA)
        p = merge(p, {"kat": ang, "hand": tuple(float(x) for x in np.array(p.get("hand", (0.0, 0.0))) + err)})
    if os.environ.get("STEP_DEBUG"):
        v = solve(p, {})
        w = fk(v, v["_root"][:2])
        print("on_line s %.2f kat %.1f hand (%.2f, %.2f) fist gap %.2f" % (s, p["kat"], *p["hand"],
              float(np.linalg.norm(wpt(w, "forearm_l", GRIP) - wpt(w, "hilt", GRIP)))))
    return p


UP = -10   # the thrust rises a little: the enemy stands taller than him
stab = merge(cut((6, 4.6, 0), 17, (0, 0), UP, hair=-20, head=3, feet={"l": (8, 0), "r": (-6, 0)}, root=(2, 0)), SAYA, {"reach": UP})
rise = cut((1.0, 5.3, 0), 26, (0, 0), 0, hair=-4, head=-14, feet={"l": (5, -1.5), "r": (-6, 0)})
rise2 = cut((2.0, 4.8, 0), 22, (0, 0), 0, hair=-8, head=-12, feet={"l": (6, -1), "r": (-6, 0)})
flick = cut((2, 3, 0), 9, (10, -1), 47, hair=-4, feet=wide)
A["skill_step"] = clip([
    (0, merge(READY, HID), "s"),
    (0.10, merge(sink, HID), "o"),
    (0.16, merge(sink, {"pelvis": (-2.8, 7.2, 0), "torso": (0, 0, 26)}, HID), "s"),
    (0.20, merge(sink, {"pelvis": (-2.8, 7.2, 0), "torso": (0, 0, 26)}, HID), "s"),
    (0.24, merge(coil, HID), "s"),      # unseen: he is in the shadow
    (0.31, merge(coil, {"pelvis": (0.2, 6.0, 0), "torso": (0, 0, 30)}, HID), "s"),
    # the draw: the steel slides out along the scabbard as he rises, then comes round past us, low, and drives straight up into the back
    (0.335, on_line(rise, 0.3), "l"),
    (0.36, on_line(rise2, 0.62), "o"),
    (0.385, merge(cut((3, 4.5, 0), 19, (3, 1), 100, hair=-10, head=-9, feet={"l": (7, -1), "r": (-6, 0)}), SAYA, {"blade": (0.32, 0.32)}), "l"),
    (0.41, merge(cut((4, 4.5, 0), 17, (6, -1), 15, hair=-14, head=-6, feet={"l": (7, -1), "r": (-6, 0)}, root=(1, 0)), SAYA, {"blade": (0.85, 0.85)}), "l"),
    (0.44, stab, "o"),
    (0.53, merge(stab, {"kat": UP + 2, "reach": UP + 1, "pelvis": (6.5, 4.9, 0), "torso": (0, 0, 19), "root": (2.6, 0)}), "s"),
    # torn out with a twist, the fire flicked off down to the side
    (0.58, merge(cut((2.5, 3.5, 0), 8, (5, -1), 24, hair=-6, head=0, feet=lunge, root=(1, 0)), SAYA), "i"),
    (0.63, merge(cut((3, 2.5, 0), 6, (11, -2), 42, hair=-10, feet=wide), SAYA), "o"),
    (0.69, merge(flick, SAYA), "s"),
    # the sheathe (seen when he stays behind): the blade comes round past us onto the scabbard's line and slides back in along it
    (0.73, merge(cut((1.5, 2.5, 0), 7, (6, 0), 100, hair=-2, feet=wide), SAYA, {"blade": (0.5, 0.5)}), "s"),
    (0.77, on_line(cut((1.2, 2.2, 0), 6, (0, 0), 0, hair=-2, feet=wide), 0.55), "s"),
    (0.81, on_line(cut((1.0, 2.0, 0), 5, (0, 0), 0, hair=-2, feet=wide), 0.18), "i"),
    (0.84, merge({"pelvis": (1.0, 2.0, 0), "torso": (0, 0, 5), "slide": BLADE_LEN * 0.18, "ponytail": (0, 0, -2), "feet": wide}, SAYA, HID), "o"),
    (0.92, merge(REST, HID), "s"),
], 0.92, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.1, 0.5], [0.3, 0.6], [0.36, 1.0], [0.41, 1.4], [0.44, 2.0], [0.53, 1.6], [0.63, 0.8], [0.84, 0]],
        "sparks": [[0, 0], [0.335, 0.6], [0.36, 0.4], [0.44, 2.2], [0.53, 1.0], [0.59, 1.6], [0.65, 0.4], [0.9, 0]],
        "heat": [[0, 0], [0.3, 0.6], [0.44, 1.2], [0.63, 0.9], [0.92, 0.2]]})
