"""Malvok's other attack clips (Cào Nhanh, Liên Kích, Lao Đâm, Húc Sừng & Dậm, Quất Đuôi, Tiếng Hú, the Frenzy's dash-to-cleave), authored like
the Cleave in malvok_anims.py (pose keys solved by IK). Every clip names "hit": when its blow lands, in seconds; EnemyMoveDirector starts
the clip so that moment meets the FSM's impact (data/enemies.json). A combo is one clip per hit, each starting on the pose the last one
ended on, so they chain seamlessly when nothing interrupts them and still start on time after a parry recoil.

FX params (EnemyRigFx): trail (cleaver smear), claw (three rake streaks off the free claw), tailtrail (smear off the tail tip),
impact (the cleaver bites the ground), scrape (sparks where the cleaver's tip drags along the floor), stomp (the front foot slams down),
gore (sparks off the horns), dash (dust kicked up along the feet), sweep (dust under the tail tip), roar (wind streaks off the mouth and
dust blown along the ground), eyes.
Rig px: the ground is y 600, his feet x 300-450, the hero's front is about x 60 when he stands at reach."""

REST_BLADE = 152.4   # the cleaver's world angle at rest (the tip points forward and down)


def blade(deg: float) -> float:
    """bw for a cleaver pointing at this world angle (180: level forward, 270: straight up, 140: down to the floor)."""
    return deg - REST_BLADE


def moves(rig, clip, cleave: dict) -> dict:
    out = {}
    rest = {}

    # Cào Nhanh (Quick Claw Lash): the free claw drawn up behind the shoulder, then raked over the top and down across the chest of
    # the target; the head ducks in after it, the cleaver hand braces low. The upper arm turns counter-clockwise the whole way.
    coil = {"pel": (10, 8, -4), "tor": -8, "head": 4, "fw": (14, -10), "bw": 4, "ab": (-90, 30, -10), "cape": 6, "loin": -4,
            "tail": (-8, -4, -4), "jaw": -10, "fx": {"eyes": 0.6}}
    cock = dict(coil, pel=(12, 6, -6), tor=-12, head=6, ab=(-136, 40, -10), jaw=-14)
    swipe = {"pel": (-10, 10, 5), "tor": 14, "head": -2, "fw": (20, -24), "bw": 10, "ab": (-176, 0, -24), "cape": -12, "loin": 8,
             "tail": (-6, -8, -10), "jaw": -18, "ff": (-14, 0), "fx": {"claw": 1.0, "eyes": 1.0}}
    rake = dict(swipe, pel=(-14, 12, 7), tor=18, head=-4, ab=(-213, -30, -40), cape=-18, loin=10, tail=(-6, -10, -14), ff=(-16, 0))
    rake_end = dict(rake, pel=(-16, 13, 8), tor=20, ab=(-232, -30, -46), cape=-10, fx={"claw": 0.0, "eyes": 0.6})
    out["atk_claw"] = clip(rig, "atk_claw", [
        (0.0, rest), (0.22, coil, "o"), (0.40, cock, "s"), (0.46, swipe, "i"), (0.50, rake, "l"), (0.60, rake_end, "o"), (0.90, rest, "s")],
        0.9, extra={"hit": 0.50})

    # Liên Kích 3 Nhịp (Ripper Combo). 1: the claw rake, ending with the cleaver dropped low in front, its tip on the floor.
    # 2: the tip drags along the floor (sparks), then the cleaver is ripped upward through the target and on over his head.
    # 3: he spins round (his back to the hero), the tail lashes out level through the target, and he spins back.
    # Clip 1 starts 1.00 s into the attack (blow at 0.55), 2 at 1.89 (blow 0.62), 3 at 2.78 (blow 0.75): each starts as the last ends.
    drop = {"pel": (-12, 20, 8), "tor": 20, "head": -6, "fwa": (258, 464), "bw": blade(140), "ab": (-300, -20, -20), "cape": -6, "loin": 8,
            "tail": (-8, -8, -10), "jaw": -12, "ff": (-16, 0), "fx": {"claw": 0.0, "eyes": 0.7}}
    out["atk_ripper_1"] = clip(rig, "atk_ripper_1", [
        (0.0, rest), (0.28, coil, "o"), (0.47, cock, "s"), (0.51, swipe, "i"), (0.55, rake, "l"), (0.64, rake_end, "o"), (0.89, drop, "s")],
        0.89, extra={"hit": 0.55})
    drag = dict(drop, pel=(-16, 24, 10), tor=24, fwa=(250, 462), bw=blade(137), ab=(-330, -10, -10), jaw=-16, fx={"scrape": 1.0, "eyes": 1.0})
    rip = {"pel": (-14, 8, 0), "tor": 2, "head": -10, "fwa": (238, 396), "bw": blade(192), "ab": (-350, 10, -10), "cape": -16, "loin": 6,
           "tail": (-14, -10, -10), "jaw": -22, "ff": (-22, 0), "fx": {"scrape": 0.0, "trail": 1.0, "eyes": 1.0}}
    over = dict(rip, pel=(-10, 0, -6), tor=-12, head=-14, fwa=(240, 296), bw=blade(246), cape=10, loin=-8, fx={"trail": 1.0, "eyes": 1.0})
    up_hold = dict(over, pel=(-8, 2, -6), tor=-10, fwa=(246, 300), bw=blade(256), tail=(-40, -14, -10), fx={"trail": 0.0, "eyes": 0.8})
    out["atk_ripper_2"] = clip(rig, "atk_ripper_2", [
        (0.0, drop), (0.30, drag, "s"), (0.52, dict(drag, pel=(-18, 26, 11), fwa=(246, 464)), "s"), (0.62, rip, "i"), (0.70, over, "o"),
        (0.89, up_hold, "s")], 0.89, extra={"hit": 0.62})
    # the spin: x scale 1 -> -1 through 0 (a sliver) while the tail hangs low; with his back turned, "forward" is away from the hero and
    # the tail is the side that faces it. The tail straightens (mid +37) as it lashes up through chest height and on; he steps in 26 px.
    wind = dict(up_hold, pel=(-4, 8, -10), tor=-14, tail=(-16, 4, 4), ab=(-370, 0, 0), cape=14, fx={"eyes": 1.0})
    turned = dict(wind, spin=-1.0, root=(-18, 0), tail=(-18, 6, 6))
    lash = {"pel": (6, 14, -8), "tor": -10, "head": -8, "fwa": (250, 302), "bw": blade(258), "ab": (-380, 10, 0), "cape": -20, "loin": 14,
            "tail": (-66, 37, 20), "jaw": -20, "spin": -1.0, "root": (-26, 0), "bf": (10, 0), "fx": {"tailtrail": 1.0, "sweep": 1.0, "eyes": 1.0}}
    lash_end = dict(lash, tail=(-92, 20, 0), pel=(8, 16, -8), fx={"tailtrail": 1.0, "sweep": 0.0, "eyes": 0.8})
    back = dict(lash_end, spin=-1.0, root=(-14, 0), tail=(-30, 10, 6), fwa=(240, 340), bw=blade(220), fx={"tailtrail": 0.0, "eyes": 0.6})
    out["atk_ripper_3"] = clip(rig, "atk_ripper_3", [
        (0.0, up_hold), (0.30, wind, "s"), (0.46, dict(wind, spin=0.0, root=(-9, 0)), "i"), (0.56, turned, "o"),
        (0.68, dict(turned, tail=(-16, 8, 8), fx={"tailtrail": 1.0, "eyes": 1.0}), "s"), (0.75, lash, "i"), (0.84, lash_end, "o"), (1.00, back, "s"),
        (1.08, dict(back, spin=0.0, root=(-7, 0)), "i"), (1.16, {"pel": (-4, 6, 2), "tail": (-10, -4, -4)}, "o"), (1.40, rest, "s")],
        1.4, extra={"hit": 0.75})

    # Lao Đâm Rỉ Sét (Rust-Dash Thrust): sink low with the cleaver levelled like a spear at the hip, eyes flaring; the director's rush
    # (0.28-0.12 s before the blow) carries him in as he launches; the thrust is at full stretch on the blow, then he skids to a stop.
    low = {"pel": (14, 30, 8), "tor": 22, "head": -16, "fwa": (300, 440), "bw": blade(178), "ab": (20, 30, 10), "cape": 10, "loin": -6,
           "tail": (-24, -10, -6), "jaw": -8, "ff": (-8, 0), "bf": (6, 0), "fx": {"eyes": 0.4}}
    press = dict(low, pel=(18, 36, 10), tor=26, head=-18, fwa=(312, 444), jaw=-14, tail=(-36, -14, -8), fx={"eyes": 1.0})
    launch = {"pel": (-24, 24, 16), "tor": 28, "head": -18, "fwa": (236, 432), "bw": blade(180), "ab": (-30, -10, 0), "cape": -30, "loin": 20,
              "tail": (-40, -16, -8), "jaw": -18, "ff": (-50, -10), "bf": (-10, 0), "fx": {"dash": 1.0, "trail": 1.0, "eyes": 1.0}}
    thrust = dict(launch, pel=(-36, 22, 14), tor=26, fwa=(172, 424), bw=blade(181), ff=(-66, 0), cape=-44, fx={"dash": 1.0, "trail": 1.0, "eyes": 1.0})
    full = dict(thrust, pel=(-38, 22, 14), fwa=(166, 424))
    skid = dict(thrust, pel=(-32, 22, 10), tor=18, head=-12, fwa=(190, 430), cape=-20, loin=12, tail=(-18, -12, -8),
                fx={"dash": 0.0, "trail": 0.0, "eyes": 0.6})
    stand = {"pel": (-12, 8, 3), "tor": 6, "head": -4, "fw": (-4, -4), "bw": 2, "cape": 4, "ff": (-30, 0), "tail": (-6, -4, -4), "fx": {"eyes": 0.3}}
    out["atk_dash"] = clip(rig, "atk_dash", [
        (0.0, rest), (0.35, low, "o"), (0.70, press, "s"), (0.80, dict(press, pel=(19, 37, 10)), "s"), (0.86, launch, "i"), (0.98, thrust, "o"),
        (1.10, full, "l"), (1.24, skid, "o"), (1.50, stand, "s")], 1.5, extra={"hit": 1.10})
    twitch = dict(press, pel=(2, 30, 14), tor=30, head=-20, fwa=(280, 440), fx={"eyes": 1.0})
    out["atk_dash_feint"] = clip(rig, "atk_dash_feint", [
        (0.0, rest), (0.35, low, "o"), (0.80, press, "s"), (0.90, twitch, "o"), (1.04, press, "s"), (1.20, dict(press, pel=(19, 37, 10)), "s"),
        (1.26, launch, "i"), (1.38, thrust, "o"), (1.50, full, "l"), (1.64, skid, "o"), (1.90, stand, "s")], 1.9, extra={"hit": 1.50})

    # Frenzy: the dash runs straight into a shorter Cleave (blow 1.0 s into this clip, which starts as the dash clip ends)
    c = cleave
    out["atk_cleave_chain"] = clip(rig, "atk_cleave_chain", [
        (0.0, stand), (0.30, c["heave"], "o"), (0.55, c["high"], "o"), (0.76, c["creep"], "s"), (0.86, c["dip"], "s"),
        (0.93, c["over"], "i"), (1.00, c["hit"], "l"), (1.08, c["sink"], "o"), (1.20, c["jerk"], "o"), (1.36, c["yank"], "o"), (1.60, c["settle"], "s")],
        1.6, extra={"hit": 1.00})
    out["atk_cleave_chain"].setdefault("fx", {})["impact"] = [[0.0, 0.0, "l"], [0.999, 0.0, "l"], [1.0, 1.0, "l"], [1.12, 0.0, "l"]]

    # Húc Sừng & Dậm (Horn Gore / Stomp): head down, horns levelled, then driven forward and up into the target; then the front foot
    # is raised high and slammed into the floor. The cleaver is held up off the floor all the while.
    nod = {"pel": (10, 14, 6), "tor": 18, "head": 34, "jaw": -4, "fw": (8, -20), "bw": blade(170), "ab": (-20, -16, -10), "cape": 6, "loin": -4,
           "tail": (-12, -6, -4), "sp": 8, "fx": {"eyes": 0.6}}
    gather = dict(nod, pel=(16, 16, 4), tor=14, head=40, sp=10, tail=(-18, -8, -6))
    gore = {"pel": (-24, 12, 12), "tor": 28, "head": 22, "jaw": -12, "fw": (4, -20), "bw": blade(172), "ab": (10, 0, 0), "cape": -20, "loin": 12,
            "tail": (-10, -10, -12), "sp": 12, "ff": (-26, 0), "fx": {"gore": 1.0, "eyes": 1.0}}
    toss = dict(gore, pel=(-22, 8, 6), tor=14, head=4, jaw=-18, fx={"gore": 0.0, "eyes": 0.8})
    lift = {"pel": (-8, 0, -4), "tor": 4, "head": 6, "jaw": -12, "fw": (8, -18), "bw": blade(176), "ab": (-30, -20, -10), "cape": 8, "loin": -8,
            "tail": (-14, -6, -6), "sp": 4, "ff": (-28, -50), "ffr": -14, "fx": {"eyes": 0.8}}
    out["atk_horn"] = clip(rig, "atk_horn", [
        (0.0, rest), (0.25, nod, "o"), (0.42, gather, "s"), (0.50, gore, "i"), (0.60, toss, "o"), (0.82, lift, "s")], 0.82, extra={"hit": 0.50})
    high_knee = dict(lift, pel=(0, -6, -8), tor=-4, head=-4, jaw=-18, ab=(-44, -30, -16), ff=(-34, -80), ffr=-22, cape=12, fx={"eyes": 1.0})
    slam = {"pel": (-16, 22, 8), "tor": 16, "head": 8, "jaw": -16, "fw": (14, -12), "bw": blade(166), "ab": (20, 14, 6), "cape": -24, "loin": 16,
            "tail": (-8, -14, -18), "sp": 10, "ff": (-42, 0), "fx": {"stomp": 1.0, "eyes": 1.0}}
    out["atk_stomp"] = clip(rig, "atk_stomp", [
        (0.0, lift), (0.40, high_knee, "o"), (0.53, dict(high_knee, ff=(-40, -40), pel=(-6, 6, 0)), "i"), (0.60, slam, "l"),
        (0.72, dict(slam, pel=(-16, 26, 9), cape=-14, fx={"stomp": 0.0, "eyes": 0.8}), "o"), (1.15, rest, "s")], 1.15, extra={"hit": 0.60})

    # Quất Đuôi Sau (Rear Tail Whip): a glance back over the shoulder, the tail drawn in low, then cracked out and up behind him
    # through the hero standing there (the base leads, the tip snaps straight last).
    curl = {"pel": (4, 6, -3), "tor": -6, "head": -12, "jaw": -10, "fw": (6, -6), "ab": (-10, -6, 0), "cape": 6, "tail": (4, 6, 6),
            "fx": {"eyes": 0.6}}
    curl_top = dict(curl, tail=(0, 8, 8), pel=(6, 4, -4), fx={"tailtrail": 1.0, "eyes": 1.0})
    whip = {"pel": (8, 10, -6), "tor": -8, "head": -14, "jaw": -16, "fw": (6, -8), "ab": (-14, -8, 0), "cape": 12, "loin": -14,
            "tail": (-56, 36, 16), "bf": (8, 0), "fx": {"tailtrail": 1.0, "sweep": 1.0, "eyes": 1.0}}
    out["atk_tailwhip"] = clip(rig, "atk_tailwhip", [
        (0.0, rest), (0.18, curl, "o"), (0.33, curl_top, "s"), (0.40, whip, "i"),
        (0.50, dict(whip, tail=(-96, 16, -4), fx={"tailtrail": 1.0, "sweep": 0.0, "eyes": 0.6}), "o"), (0.58, dict(whip, tail=(-90, 14, -2), fx={"tailtrail": 0.0, "eyes": 0.5}), "s"), (0.80, rest, "s")], 0.8, extra={"hit": 0.40})

    # Tiếng Hú Hầm Mộ (Abyssal Roar): rear up with the arms flung wide, throw the head back and roar (the jaw drops all the way, the cape
    # and the loincloth blow out, the head shakes), close the jaw and sink into a new, lower stance.
    wide = {"pel": (6, -2, -6), "tor": -14, "head": -10, "jaw": -10, "fwa": (236, 334), "bw": blade(212), "ab": (-70, -40, -20), "cape": 12,
            "loin": -6, "sp": -6, "tail": (-14, -8, -6), "fx": {"eyes": 0.8}}
    roar = dict(wide, pel=(8, -4, -10), tor=-24, head=-32, jaw=-40, cape=-20, loin=-18, sp=-12, fx={"roar": 1.0, "eyes": 1.0})
    shake = dict(roar, head=-35, jaw=-42, tor=-25)
    out["atk_roar"] = clip(rig, "atk_roar", [
        (0.0, rest), (0.40, wide, "o"), (0.62, roar, "i"), (0.80, shake, "s"), (0.98, roar, "s"), (1.15, shake, "s"), (1.25, roar, "s"),
        (1.36, dict(wide, jaw=-6, fx={"roar": 0.0, "eyes": 0.8}), "o"),
        (1.60, {"pel": (0, 8, 3), "tor": 6, "head": -2, "fw": (6, 0), "bw": -2, "cape": 4, "tail": (-6, -4, -4), "fx": {"eyes": 0.5}}, "s")],
        1.6, extra={"hit": 1.15})
    return out
