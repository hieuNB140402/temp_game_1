"""The Kobold Mage's two spells (built in with KOBOLD_EXTRA), key poses of 2026-12-23 (ka.K / ka.bake). He casts from where he stands
(enemies.json "approach": "none"); the fire is in the hit data (EnemyMoveDirector "to" / "travel"), drawn by fx/fire.py. "hit" is the
moment the first ball reaches the hero (the FSM's impact).

  atk_kfire_1     leans back with the staff behind his head and a claw out in front while the fire gathers, trembles, then steps in and
                  stabs the staff at the hero: the ball leaves the tip at 0.62 s and lands at 0.95 s; the kick throws the staff up
  atk_kvolley_1   crouches, thrusts the staff at the sky (0.55 s): the fire climbs and hangs there as a small sun (0.85 s). He conducts it:
                  a chop (1.2 s), a harder one (1.65 s), then a long wind up and he drags it down (2.15 s); each lands
                  0.3 s later (1.5, 1.95, 2.45 s)
"""

import kobold_anims as ka
import kobold_pose as vp

K = ka.K


def _flame_fx(dur: float, charge: list) -> dict:
    """The staff's flame (the plain loop) and its charged look (the kit's staff_flame_charge) inside `charge` [t0, t1]."""
    t0, t1 = charge
    return {"flame": [[0.0, 1.0, "l"], [t0 - 0.005, 1.0, "l"], [t0, 0.0, "l"], [t1 - 0.005, 0.0, "l"], [t1, 1.0, "l"], [dur, 1.0, "l"]],
            "charge": [[0.0, 0.0, "l"], [t0 - 0.005, 0.0, "l"], [t0, 1.0, "l"], [t1 - 0.005, 1.0, "l"], [t1, 0.0, "l"], [dur, 0.0, "l"]]}


def fireball(rig: vp.Rig) -> list:
    coil = {"torso": 9, "head": -4, "head_crest": 4, "arm_back": 30, "arm_front": 62, "hand_front": 30, "tail": 12, "tabard": -6}
    throw = {"torso": -15, "head": 2, "head_crest": -10, "hood_collar": 4, "arm_back": 8, "arm_front": -46, "hand_front": -20, "tail": 14, "tabard": 14}
    kick = {"torso": 4, "head": 6, "head_crest": 6, "arm_back": 24, "arm_front": -18, "tail": -6, "tabard": -6}
    fc = ((4, 0), (16, 0))
    return ka.bake(rig, [K(0.0), K(0.16, (4, 0, -1, 0.9), {"torso": -5, "head": -4, "arm_back": 10, "arm_front": 22}, (-6, 0), ((0, 0), (6, 0))),
                         K(0.42, (16, 0, 5, 0.97), coil, (26, 0), fc, "o"), K(0.48, (17, 0, 5.6, 0.955), coil, (29, 0), fc, "l"), K(0.54, (17, 0, 5, 0.94), coil, (26, 0), fc, "l"),
                         K(0.58, (0, 0, -2, 0.97), dict(throw, torso=-6, arm_back=16), (-34, 0), ((-24, -14), (12, 0)), "i"),
                         K(0.62, (-22, 0, -6, 0.88), throw, (-76, 0), ((-40, 0), (12, 0)), "l"), K(0.7, (-18, 0, -5, 0.86), throw, (-66, 0), ((-40, 0), (12, 0)), "o"),
                         K(0.8, (-8, 0, 1, 0.94), kick, (-28, 0), ((-38, 0), (10, 0)), "s"), K(0.95, (-10, 0, 0, 0.93), dict(kick, torso=0, head=0), (-24, 0), ((-38, 0), (8, 0)), "s"),
                         K(1.1, (-2, 0, 0, 0.98), {"torso": -2, "arm_front": 6}, (-4, 0), ((-14, -10), (2, 0))), K(1.24, (0, 0, 0, 0.94), {"torso": -3, "head": -2}, (0, 1), e="i"), K(1.4)])


def volley(rig: vp.Rig) -> list:
    duck = {"torso": -16, "head": -8, "head_crest": 6, "arm_back": -4, "arm_front": 44, "hand_front": 20, "tail": -8, "tabard": 6}
    sky = {"torso": 10, "head": 18, "head_crest": -12, "hood_collar": -4, "arm_back": 62, "arm_front": -64, "hand_front": -30, "tail": 18, "tabard": -10}
    hold = {"torso": 6, "head": 13, "head_crest": -4, "arm_back": 52, "arm_front": -44, "hand_front": -20, "tail": 8, "tabard": -4}
    chop = {"torso": -9, "head": 0, "head_crest": -6, "arm_back": 18, "arm_front": -20, "tail": 12, "tabard": 8}
    back = {"torso": 8, "head": 10, "head_crest": 4, "arm_back": 50, "arm_front": -30, "tail": 4, "tabard": -4}
    wind = {"torso": 16, "head": 14, "head_crest": -8, "arm_back": 66, "arm_front": -78, "hand_front": -30, "tail": 20, "tabard": -12}
    drag = {"torso": -24, "head": -6, "head_crest": -12, "hood_collar": 4, "arm_back": -6, "arm_front": 30, "hand_front": 20, "tail": 18, "tabard": 16}
    f1, f2 = ((-10, 0), (14, 0)), ((-34, 0), (14, 0))
    return ka.bake(rig, [K(0.0), K(0.06, (1, 0, 0, 0.97), {"torso": -3}, (-2, 1)), K(0.26, (6, 0, -2, 0.74), duck, (-8, 1), ((-6, 0), (12, 0))), K(0.44, (6, 0, -2, 0.7), duck, (-10, 1), ((-8, 0), (14, 0)), "l"),
                         K(0.55, (2, 6, 3, 1.03), sky, (4, 0), f1, "i"), K(0.68, (3, 0, 3, 1.0), sky, (6, 0), f1, "o"), K(0.98, (3, 0, 2, 0.97), hold, (8, 0), f1),
                         K(1.11, (7, 0, 3, 0.98), back, (20, 0), f1), K(1.2, (-6, 0, -2, 0.9), chop, (-46, 0), f1, "i"), K(1.29, (-6, 0, -2, 0.88), chop, (-40, 0), f1, "o"),
                         K(1.54, (9, 0, 4, 0.98), dict(back, arm_back=56), (30, 0), f1), K(1.65, (-8, 0, -3, 0.88), dict(chop, torso=-12), (-54, 0), f1, "i"),
                         K(1.74, (-8, 0, -3, 0.86), dict(chop, torso=-12), (-46, 0), f1, "o"), K(1.98, (14, 0, 6, 1.0), wind, (40, 0), f1), K(2.06, (15, 0, 6.5, 1.01), wind, (43, 0), f1, "l"),
                         K(2.15, (-18, 0, -6, 0.76), drag, (-72, 0), f2, "i"), K(2.26, (-18, 0, -5, 0.72), drag, (-66, 0), f2, "o"), K(2.48, (-16, 0, -4, 0.76), drag, (-60, 0), f2, "l"),
                         K(2.72, (-4, 0, 0, 0.96), {"torso": -4, "head": 4, "arm_back": 12, "arm_front": 8}, (-10, 0), ((-16, -8), (4, 0))), K(2.86, (0, 0, 0, 0.94), {"torso": -3}, (0, 1), e="i"), K(3.05)])


def build(rig: vp.Rig, warn: list) -> dict:
    out = {}
    for name, keys, hit, charge in (("atk_kfire_1", fireball(rig), 0.95, [0.14, 0.74]), ("atk_kvolley_1", volley(rig), 1.5, [0.14, 2.3])):
        dur = keys[-1][0]
        out[name] = {"duration": round(dur, 3), "loop": False, "hit": hit, "tracks": vp.tracks(keys, list(rig.parts)), "fx": dict(_flame_fx(dur, charge), gather=ka._pulse(0.02, dur))}
    out["atk_kvolley_1"]["steady"] = True   # a parried shot does not throw him back (ClashFx)
    # the later shots again as clips of their own, from the volley's pose at that moment: whatever cut the volley short, he still casts the next one
    keys = volley(rig)
    for name, t0, land in (("atk_kvolley_2", 1.54, 1.95), ("atk_kvolley_3", 1.98, 2.45)):
        ks = [(round(t - t0, 4), pose, e) for t, pose, e in keys if t >= t0 - 1e-6]
        dur = ks[-1][0]
        fl = _flame_fx(dur, [0.01, 2.3 - t0])
        out[name] = {"duration": round(dur, 3), "loop": False, "hit": round(land - t0, 3), "steady": True, "tracks": vp.tracks(ks, list(rig.parts)), "fx": fl}
    return out


V = "res://assets/sprites/vfx/enemy_kobold_mage/"
META = {"loops": [{"param": "charge", "sheet": V + "staff_flame_charge", "at": "staff_tip", "loop": True},
                  {"param": "gather", "sheet": V + "fire_gather", "at": "staff_tip", "loop": False}],
        # the orb hangs above him and a little forward (the kit's sky point, lowered so it stays under the battle HUD)
        "fx_points": {"sky": ["ground", [-130.0, -478.0]]}}
