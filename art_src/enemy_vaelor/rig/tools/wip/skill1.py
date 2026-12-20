"""Vaelor, skill 1: Trảm Trọng Lực (Heavy Cleave), work in progress (build with VAELOR_EXTRA=<this file>).

One clip, one heavy blow (the owner's GIF 04_skill1_heavy_cleave, stretched about 2x):
  atk_cleave_1  he leans in and lowers the greatsword until its edge bites the floor ahead of him, then ploughs it along the stone as
                he closes in (sparks stream off the edge: EnemyRigBursts "scrape"); the blade is drawn back under him, he sinks into a
                coil, the eyes blaze and he holds still (the tell: a glint on the blade). Then he rips the sword up out of the floor and
                swings it up through the hero in a great rising arc (an ember-red smear, the blade rimmed red-hot; the kit's black and
                red heavy_cleave_arc and lava_impact_burst play on the hero from data/enemies.json) and on over his head; a hold up
                there, then he steps back and lowers the sword to rest. The plough has in-between keys (_mix) so the edge never sinks
                into the floor between them; the blow stays inside the rig's 640 px viewport (the horizontal cut is pulled in).
FX params: cleave_drag (sparks off the blade's edge while it ploughs), cleave_arc (the blade's smear), cleave_rim (the blade's hard red
rim, EnemyRigRim), eyes. The sword is drawn over the hero-side leg in this clip (clip "z"; no pixel changes at rest).
The sword is posed by its grip and its blade's angle (_arm: two-bone IK on the sword arm), so the path of the blow is authored directly.
Rig px: 4 rig px = 1 art px; the ground is y 600; he faces left; the sword is in the hero-side hand (arm_back_*).
"""
import math

import vaelor_pose as vp
from vaelor_anims import _planted
from vaelor_moves import STEP, SWORD_TIP, _clip, _keep_up, _stepped

HIT = 1.58             # the rising blade has just cut up through the hero: it bursts out above his head
DUR = 2.90
LUNGE = STEP * 1.1     # the hero-side foot's step in on the blow
FLOOR = 602.0          # the blade's lowest pixel while it ploughs (the soles' last row is 604)
REST_BLADE = math.degrees(math.atan2(SWORD_TIP[1], SWORD_TIP[0]))   # the blade's direction at rest (142.7 deg: down-left)
ARM = ("arm_back_upper", "arm_back_forearm", "sword")
Z = {"sword": 8, "arm_back_forearm": 8}   # over the hero-side leg (5-7), under the far leg, the loincloth and the torso

META = {
    "smears": [
        # the rising cut: a wide swath, ember orange at the tip's edge into deep red, from the middle of the blade to the tip
        {"param": "cleave_arc", "tip": "sword_tip", "mid": "sword_mid", "len": 8, "outer": "ff6a2a", "inner": "8a0e14"},
    ],
    "bursts": {"cleave_drag": {"kind": "scrape", "at": "cleave_edge"}},
    "fx_points": {"cleave_edge": ["sword", [-150.0, 150.0]]},   # the lower corner of the blade's end: what touches the floor
    # EnemyRigRim: the blade glows red-hot round its edge while it rises (pale ember inside, deep red outside), so it reads at game size
    "rims": [{"param": "cleave_rim", "parts": ["sword"], "inner": "ffb070", "outer": "c0141a", "lift": 0.5}],
}


def _arm(rig: vp.Rig, pose: dict, grip: tuple, blade: float, warn: list) -> dict:
    """Sword arm by IK: the grip (the sword joint) at `grip`, the blade pointing `blade` deg (world, y down: 90 = straight down,
    180 = at the hero, 270 = straight up). The elbow keeps the bend it has at rest. Changes pose in place and returns it."""
    up, fo, sw = ARM
    hx, hy, par_a = rig.world(dict(pose, **{up: (0, 0, 0)}), up)
    l1 = math.dist(rig.pivot[up], rig.pivot[fo])
    l2 = math.dist(rig.pivot[fo], rig.pivot[sw])
    d = math.dist((hx, hy), grip)
    if d > l1 + l2 - 0.5:
        if d > l1 + l2 + 4:
            warn.append("sword arm short by %.1f px" % (d - l1 - l2))
        d = l1 + l2 - 0.5
    d = max(d, abs(l1 - l2) + 0.5)
    rx, ry = rig.pivot[fo][0] - rig.pivot[up][0], rig.pivot[fo][1] - rig.pivot[up][1]
    ux, uy = rig.pivot[sw][0] - rig.pivot[up][0], rig.pivot[sw][1] - rig.pivot[up][1]
    bend = 1.0 if (ux * ry - uy * rx) >= 0 else -1.0
    base = math.atan2(grip[1] - hy, grip[0] - hx)
    th = base + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    kx, ky = hx + l1 * math.cos(th), hy + l1 * math.sin(th)
    sh = math.atan2(grip[1] - ky, grip[0] - kx)
    rest_th = math.atan2(ry, rx)
    rest_sh = math.atan2(rig.pivot[sw][1] - rig.pivot[fo][1], rig.pivot[sw][0] - rig.pivot[fo][0])
    a1 = vp._wrap(math.degrees(th - rest_th) - par_a)
    a2 = vp._wrap(math.degrees(sh - rest_sh) - math.degrees(th - rest_th))
    a3 = vp._wrap(blade - REST_BLADE - (par_a + a1 + a2))
    pose[up], pose[fo], pose[sw] = (0.0, 0.0, round(a1, 2)), (0.0, 0.0, round(a2, 2)), (0.0, 0.0, round(a3, 2))
    return pose


def _bite(rig: vp.Rig, pose: dict, grip: tuple, warn: list, lo: float = 95.0, hi: float = 178.0) -> dict:
    """The grip at `grip` and the blade turned (between lo and hi deg) until its lowest pixel lies on the floor line: the edge bites."""
    for _ in range(40):
        mid = (lo + hi) * 0.5
        _arm(rig, pose, grip, mid, warn)
        if rig.lowest(pose, "sword") > FLOOR: lo = mid   # too steep: it goes through the floor, turn it up toward the hero
        else: hi = mid
    if abs(rig.lowest(pose, "sword") - FLOOR) > 1.0:
        warn.append("the blade cannot bite the floor from grip %s" % (grip,))
    return pose


def _mix(a: dict, b: dict, u: float) -> dict:
    """A body pose `u` of the way from a to b (the plough's in-between keys, so the blade's edge stays on the floor between them)."""
    z = (0.0, 0.0, 0.0)
    return {n: tuple(x + (y - x) * u for x, y in zip(a.get(n, z), b.get(n, z))) for n in set(a) | set(b)}


def _body(**kw) -> dict:
    return {n: (v if isinstance(v, tuple) else (0.0, 0.0, float(v))) for n, v in kw.items()}


def cleave(rig: vp.Rig, warn: list) -> dict:
    # wind-up: he leans in and the blade's edge bites the floor ahead, then ploughs it back toward him (he closes in meanwhile) -------
    lean = _body(pelvis=(-6, 8, -2), torso=-9, head=5, arm_front_upper=-10, arm_front_forearm=-6, hand_front=-4, cape=-4, loincloth=3)
    drag1 = _body(pelvis=(-2, 14, -2), torso=-13, head=8, arm_front_upper=-16, arm_front_forearm=-10, hand_front=-6, cape=-8, loincloth=4)
    coil = _body(pelvis=(6, 22, -3), torso=-17, head=12, arm_front_upper=-24, arm_front_forearm=-14, hand_front=-10, cape=-10, loincloth=6)
    peak = _body(pelvis=(8, 25, -3), torso=-19, head=13, arm_front_upper=-26, arm_front_forearm=-15, hand_front=-12, cape=-11, loincloth=6)
    tremble = _body(pelvis=(9, 26, -3), torso=-19.5, head=13.5, arm_front_upper=-26, arm_front_forearm=-15, hand_front=-9, cape=-11,
                    loincloth=6)
    k = {"lean": _bite(rig, _planted(rig, lean, warn), (196.0, 430.0), warn),
         "drag0": _bite(rig, _planted(rig, _mix(lean, drag1, 0.5), warn), (205.0, 435.0), warn),
         "drag1": _bite(rig, _planted(rig, drag1, warn), (214.0, 440.0), warn),
         "drag2": _bite(rig, _planted(rig, _mix(drag1, coil, 0.5), warn), (224.0, 419.0), warn),
         "coil": _bite(rig, _planted(rig, coil, warn), (234.0, 398.0), warn),
         "peak": _bite(rig, _planted(rig, peak, warn), (236.0, 397.0), warn),
         "tremble": _bite(rig, _planted(rig, tremble, warn), (237.0, 398.0), warn)}
    # the blow: torn out of the floor, up through the hero and on over his head ------------------------------------------------------
    rip = _body(pelvis=(-14, 18, -3), torso=-13, head=8, arm_front_upper=-16, arm_front_forearm=-8, hand_front=-6, cape=-6, loincloth=8)
    cut = _body(pelvis=(-28, 10, -2), torso=-6, head=3, arm_front_upper=6, arm_front_forearm=6, hand_front=3, cape=0, loincloth=10)
    through = _body(pelvis=(-32, 4, -1), torso=0, head=0, arm_front_upper=14, arm_front_forearm=8, hand_front=4, cape=4, loincloth=8)
    rise = _body(pelvis=(-30, 0, 1), torso=4, head=-3, arm_front_upper=18, arm_front_forearm=9, hand_front=5, cape=6, loincloth=2)
    over = _body(pelvis=(-26, -4, 2), torso=7, head=-5, arm_front_upper=20, arm_front_forearm=10, hand_front=6, cape=8, loincloth=-4)
    top = _body(pelvis=(-24, -2, 2), torso=6, head=-4, arm_front_upper=18, arm_front_forearm=9, hand_front=5, cape=6, loincloth=-3)
    lower = _body(pelvis=(-10, 4, 0), torso=-2, head=1, arm_front_upper=4, arm_front_forearm=2, cape=2, loincloth=2)
    settle = _body(pelvis=(-2, 3, 0), torso=-1, cape=1)
    k["rip"] = _arm(rig, _stepped(rig, rip, LUNGE * 0.5, 16.0, warn), (200.0, 440.0), 142.0, warn)
    k["cut"] = _arm(rig, _stepped(rig, cut, LUNGE, 0.0, warn), (222.0, 386.0), 197.0, warn)
    k["through"] = _arm(rig, _stepped(rig, through, LUNGE, 0.0, warn), (186.0, 318.0), 232.0, warn)
    k["rise"] = _arm(rig, _stepped(rig, rise, LUNGE, 0.0, warn), (208.0, 268.0), 262.0, warn)
    k["over"] = _arm(rig, _stepped(rig, over, LUNGE, 0.0, warn), (226.0, 242.0), 282.0, warn)
    k["top"] = _arm(rig, _stepped(rig, top, LUNGE, 0.0, warn), (228.0, 247.0), 278.0, warn)
    k["lower"] = _arm(rig, _stepped(rig, lower, LUNGE * 0.4, 16.0, warn), (222.0, 398.0), 210.0, warn)
    k["settle"] = _planted(rig, settle, warn)
    for n in ("rip", "cut", "through", "rise", "over", "top", "lower", "settle"):
        _keep_up(rig, k[n], warn)
    keys = [(0.0, {}, "s", {"eyes": 0.35}),
            (0.40, k["lean"], "o", {"eyes": 0.6, "cleave_drag": 1.0}),               # the edge bites the floor
            (0.66, k["drag0"], "l", {}),                                             # the plough (he closes in meanwhile)
            (0.92, k["drag1"], "l", {"eyes": 0.8}),
            (1.08, k["drag2"], "l", {}),
            (1.24, k["coil"], "o", {"eyes": 1.0}),                                   # coiled, the blade drawn under him
            (1.32, k["peak"], "o", {"cleave_drag": 0.0}),                            # the hold (a glint on the blade)
            (1.46, k["tremble"], "s", {"cleave_arc": 0.0, "cleave_rim": 1.0}),
            (1.50, k["rip"], "i", {"cleave_arc": 1.0}),                              # torn out of the floor
            (1.54, k["cut"], "l", {}),                                               # up through the hero
            (HIT, k["through"], "l", {}),                                            # the blow: the blade bursts out above him
            (1.66, k["rise"], "o", {}),
            (1.86, k["over"], "o", {"cleave_arc": 0.0, "eyes": 0.9}),                # on over his head
            (2.10, k["top"], "s", {"cleave_rim": 0.0}),
            (2.46, k["lower"], "s", {"eyes": 0.6}),
            (2.70, k["settle"], "s", {"eyes": 0.45}),
            (DUR, {}, "s", {"eyes": 0.35})]
    clip = _clip(rig, keys, DUR, hit=HIT)
    clip["z"] = dict(Z)
    return {"atk_cleave_1": clip}


def build(rig: vp.Rig, warn: list) -> dict:
    return cleave(rig, warn)
