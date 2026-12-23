"""Vaelor's state clips, reworked 2026-12-23 (specs solved per frame by vaelor_solve.py): hurt, the stagger set and defeated.
FX params: eyes, chips (armour splinters off the chest), dust (his knee on the stones), wisps (soul flames circling the horns), crack (the point of the
greatsword splits the floor), smoke, fade."""
import math

import vaelor_solve as vs
from vaelor_solve import clip, pulse

HURT_SEC, STUNNED_SEC, DEATH_SEC = 0.6, 2.4, 3.0
# on one knee, hanging on the greatsword stuck upright in front of him
STAB = (188.0, 602.0)
KNEEL = {"pel": (10, 82, 2), "tor": -10, "head": -13, "tip": STAB, "bw": -55, "fa": (10, 16, 10), "cape": 12, "loin": -8, "lf": (-22, 0, 0), "rf": (34, 22, -70), "rb": 1.0}


def hurt(rig) -> dict:
    """The blow lands on the breastplate: he is driven back half a step, the greatsword jerks up; he catches himself and squares up again, growling."""
    hit = {"pel": (22, 6, 6), "tor": 11, "head": 15, "hand": (26, -26), "bw": 26, "fa": (24, 34, 12), "cape": -16, "loin": 12, "lf": (14, -10, -8), "rf": (26, 0, 0), "pau": 5}
    skid = {"pel": (26, 14, 3), "tor": 3, "head": 2, "hand": (26, -4), "bw": 6, "fa": (12, 14, 6), "cape": 5, "loin": -6, "lf": (20, 0, 0), "rf": (26, 0, 0)}
    low = {"pel": (16, 16, -1), "tor": -8, "head": -7, "hand": (6, 6), "bw": -4, "fa": (4, 6, 14), "cape": 7, "loin": -4, "lf": (12, 0, 0), "rf": (16, 0, 0)}
    keys = [(0.0, {}, "s"), (0.07, hit, "o"), (0.13, dict(hit, pel=(25, 8, 6)), "l"), (0.24, skid, "s"), (0.36, low, "s"), (HURT_SEC, {}, "s")]
    return clip(rig, "hurt", keys, {"chips": pulse(HURT_SEC, (0.015, 0.08)), "eyes": [[0.0, 0.4, "s"], [0.07, 0.2, "o"], [0.34, 1.0, "s"], [HURT_SEC, 0.5, "s"]]})


def stagger(rig) -> dict:
    """His guard breaks: flung upright, a stumble back, the sword swings down and bites; the knee follows it to the floor."""
    reel = {"pel": (24, 0, 9), "tor": 15, "head": 22, "hand": (34, -44), "bw": 48, "fa": (34, 44, 14), "cape": -22, "loin": 16, "lf": (10, -12, -10), "rf": (22, 0, 0), "pau": 8}
    sway = {"pel": (32, 10, 4), "tor": 6, "head": 8, "hand": (30, -34), "bw": 22, "fa": (18, 20, 8), "cape": 6, "loin": -8, "lf": (24, 0, 0), "rf": (34, 0, 0)}
    drop = {"pel": (18, 42, -3), "tor": -12, "head": -14, "tip": (STAB[0], STAB[1] - 6), "bw": -44, "fa": (8, 10, 6), "cape": -8, "loin": 6, "lf": (-4, 0, 0), "rf": (34, 6, -24), "rb": 1.0}
    land = dict(KNEEL, pel=(8, 82, 1), tor=-15, head=-22, cape=4)
    keys = [(0.0, {}, "s"), (0.09, reel, "o"), (0.2, dict(reel, pel=(28, 2, 9)), "l"), (0.4, sway, "s"), (0.54, drop, "i"), (0.64, land, "i"), (0.8, dict(KNEEL, pel=(10, 79, 2), tor=-8), "o"), (1.0, KNEEL, "s")]
    fx = {"chips": pulse(1.0, (0.015, 0.08)), "crack": pulse(1.0, (0.55, 0.62)), "dust": pulse(1.0, (0.64, 0.7)), "wisps": pulse(1.0, (0.74, 1.0)),
          "eyes": [[0.0, 0.4, "s"], [0.09, 1.0, "o"], [0.4, 0.6, "s"], [0.66, 0.0, "s"], [1.0, 0.0, "s"]]}
    return clip(rig, "stagger", keys, fx, nxt="stunned")


def stunned(rig) -> dict:
    """He hangs on the hilt: heavy breaths, the head rolling, the blade creaking a degree each way in the crack."""
    def sway(t: float, s: dict) -> dict:
        q = 2 * math.pi * t / STUNNED_SEC
        s["pel"] = (10 + 3 * math.sin(q), 82 + 2.6 * math.sin(2 * q), 2)
        s["tor"] = -10 + 1.8 * math.sin(2 * q + 0.4)
        s["head"] = -13 + 6.5 * math.sin(q + 0.6)
        s["bw"] = -55 + 1.3 * math.sin(q)
        s["cape"] = 12 + 2.5 * math.sin(2 * q - 0.8)
        s["fa"] = (10 + 2 * math.sin(q - 0.5), 16 + 3 * math.sin(q - 0.9), 10)
        return s
    fx = {"wisps": [[0.0, 1.0, "l"], [STUNNED_SEC, 1.0, "l"]], "eyes": [[0.0, 0.0, "s"], [1.2, 0.35, "s"], [STUNNED_SEC, 0.0, "s"]]}
    return clip(rig, "stunned", [(0.0, KNEEL, "l"), (STUNNED_SEC, KNEEL, "l")], fx, loop=True, tweak=sway)


START = dict(KNEEL, tor=-10 + 1.8 * math.sin(0.4), head=-13 + 6.5 * math.sin(0.6))


def hurt_stunned(rig) -> dict:
    jolt = dict(KNEEL, pel=(18, 74, 5), tor=2, head=8, bw=-51, fa=(20, 28, 12), cape=-6)
    keys = [(0.0, START, "s"), (0.07, jolt, "o"), (0.14, dict(jolt, pel=(20, 76, 5)), "l"), (0.28, dict(KNEEL, pel=(8, 81, 1), tor=-13, head=-19), "s"), (0.42, START, "s")]
    return clip(rig, "hurt_stunned", keys, {"chips": pulse(0.42, (0.015, 0.08)), "wisps": [[0.0, 1.0, "l"], [0.42, 1.0, "l"]], "eyes": [[0.0, 0.0, "s"], [0.07, 0.8, "o"], [0.42, 0.0, "s"]]}, nxt="stunned")


def recover(rig) -> dict:
    """The runes light again: he heaves himself up on the hilt, rips the blade out of the stone and levels it."""
    brace = dict(KNEEL, pel=(2, 88, -3), tor=-17, head=-20, bw=-57, cape=16)
    rise = {"pel": (6, 30, 0), "tor": -9, "head": -2, "tip": STAB, "bw": -48, "fa": (-6, 4, 6), "cape": -10, "loin": 8, "lf": (-22, 0, 0), "rf": (30, 6, -22), "rb": 1.0}
    rip = {"pel": (10, 4, 3), "tor": 7, "head": 8, "hand": (6, -52), "bw": 26, "fa": (20, 30, 12), "cape": -20, "loin": 10, "lf": (-20, 0, 0), "rf": (12, 0, 0)}
    set_ = {"pel": (2, 12, -1), "tor": -7, "head": -8, "hand": (-4, 2), "bw": 4, "fa": (2, 6, 14), "cape": 8, "loin": -5, "lf": (-8, 0, 0), "rf": (4, 0, 0)}
    keys = [(0.0, START, "s"), (0.14, brace, "s"), (0.36, rise, "o"), (0.44, dict(rise, pel=(8, 26, 1)), "s"), (0.56, rip, "o"), (0.72, set_, "s"), (0.95, {}, "s")]
    fx = {"wisps": pulse(0.95, (0.0, 0.16)), "crack": pulse(0.95, (0.45, 0.52)), "eyes": [[0.0, 0.0, "s"], [0.2, 0.2, "s"], [0.4, 1.0, "o"], [0.95, 0.5, "s"]]}
    return clip(rig, "recover", keys, fx, nxt="idle")


def defeated(rig) -> dict:
    """Thrown back, he falls on the sword he stabs into the floor, forces himself half up once more with the eyes blazing; the arm gives, the head sinks
    onto the breastplate, and the lava that lived in him burns him to ash."""
    reel = {"pel": (28, 0, 11), "tor": 17, "head": 25, "hand": (36, -46), "bw": 54, "fa": (38, 48, 14), "cape": -24, "loin": 18, "lf": (12, -14, -12), "rf": (26, 0, 0), "pau": 8}
    drop = {"pel": (18, 44, -3), "tor": -13, "head": -15, "tip": (STAB[0], STAB[1] - 6), "bw": -44, "fa": (8, 10, 6), "cape": -8, "loin": 6, "lf": (-4, 0, 0), "rf": (34, 6, -24), "rb": 1.0}
    land = dict(KNEEL, pel=(8, 82, 1), tor=-16, head=-24, cape=4)
    heave = dict(KNEEL, pel=(4, 58, -2), tor=-4, head=6, bw=-51, fa=(-4, 6, 16), cape=-6, rf=(34, 16, -48))
    fall = dict(KNEEL, pel=(6, 82, 2), tor=-20, head=-30, bw=-57, fa=(20, 18, 8), cape=16)
    still = dict(fall, pel=(6, 83, 2), tor=-23, head=-34, fa=(24, 16, 6), cape=18)
    keys = [(0.0, {}, "s"), (0.1, reel, "o"), (0.24, dict(reel, pel=(32, 3, 11)), "l"), (0.5, drop, "i"), (0.6, land, "i"), (0.78, KNEEL, "s"), (1.1, heave, "s"), (1.32, dict(heave, pel=(4, 56, -2), head=8), "s"),
            (1.52, fall, "i"), (1.62, dict(fall, pel=(6, 79, 2), tor=-18), "o"), (1.95, still, "s"), (DEATH_SEC, still, "l")]
    def shake(t: float, s: dict) -> dict:
        if 0.9 < t < 1.34:   # the effort
            q = math.sin(t * 95) * min(1.0, (t - 0.9) / 0.2)
            s["tor"] += 0.9 * q; s["head"] += 1.6 * q
        return s
    fx = {"chips": pulse(DEATH_SEC, (0.015, 0.08)), "crack": pulse(DEATH_SEC, (0.5, 0.57)), "dust": pulse(DEATH_SEC, (0.6, 0.66), (1.52, 1.58)),
          "eyes": [[0.0, 0.0, "s"], [0.1, 1.0, "o"], [0.6, 0.2, "s"], [1.0, 1.0, "s"], [1.34, 1.0, "s"], [1.56, 0.0, "s"], [DEATH_SEC, 0.0, "l"]],
          "smoke": pulse(DEATH_SEC, (1.95, 2.75)), "fade": [[0.0, 0.0, "l"], [2.0, 0.0, "l"], [2.8, 1.0, "l"], [DEATH_SEC, 1.0, "l"]]}
    return clip(rig, "defeated", keys, fx, tweak=shake)


def build(rig, warn: list) -> dict:
    return {"hurt": hurt(rig), "stagger": stagger(rig), "stunned": stunned(rig), "hurt_stunned": hurt_stunned(rig), "recover": recover(rig), "defeated": defeated(rig)}


V = "res://assets/sprites/vfx/enemy_vaelor/"
META = {"loops": [{"param": "wisps", "sheet": V + "soul_flames", "at": "horns", "loop": True, "level": True}, {"param": "chips", "sheet": V + "armor_chips", "at": "chest_rune", "loop": False, "level": True},
                  {"param": "dust", "sheet": V + "knee_dust", "at": "knee", "loop": False, "level": True}, {"param": "crack", "sheet": V + "stab_crack", "at": "stab", "loop": False, "level": True}],
        "fx_points": {"horns": ["head", [2.0, -118.0]], "knee": ["ground", [22.0, 2.0]], "stab": ["ground", [STAB[0] - 340.0, 2.0]]}}
