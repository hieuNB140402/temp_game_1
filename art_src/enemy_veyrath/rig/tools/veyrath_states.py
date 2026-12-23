"""Veyrath's state clips, reworked 2026-12-23 (specs solved per frame by veyrath_solve.py): hurt, the stagger set and defeated.
FX params: eyes, chips (bone splinters and black ichor off the chest), dust (his knee on the stones), wisps (small skulls circling the horns), crack (the point
of the scythe bites the floor), smoke, fade."""
import math

from veyrath_solve import clip, pulse

HURT_SEC, STUNNED_SEC, DEATH_SEC = 0.6, 2.4, 3.2
HOOK = (184.0, 602.0)     # where the scythe's point is hooked in the floor
# on one knee, hanging on the haft, the wings fallen round him
KNEEL = {"pel": (4, 70, 0), "tor": -9, "head": -7, "jaw": -9, "tip": HOOK, "bw": -4, "fa": (6, 4, 8), "wing": -24, "wt": -8, "tail": (8, -4), "loin": -4,
         "lf": (-8, 0, 0), "rf": (34, 22, -60), "rb": 1.0}


def hurt(rig) -> dict:
    """The blow lands under the ribs: his chest and skull are thrown back, both wings burst open to hold him; he skids half a step and hisses at the hero."""
    hit = {"pel": (20, 3, 6), "tor": 10, "head": 14, "jaw": -16, "hand": (24, -20), "bw": -12, "fa": (-22, -18, -14), "wing": 20, "wt": 8, "tail": (-14, -30), "loin": 14,
           "lf": (12, -10, -8), "rf": (20, 0, 0)}
    skid = {"pel": (24, 12, 3), "tor": 3, "head": 2, "jaw": -6, "hand": (24, -2), "bw": 4, "fa": (-8, -6, -6), "wing": 6, "tail": (6, 10), "loin": -8, "lf": (18, 0, 0), "rf": (20, 0, 0)}
    low = {"pel": (14, 16, -1), "tor": -7, "head": -4, "jaw": -17, "hand": (6, 8), "bw": 6, "fa": (8, 8, 10), "wing": -7, "tail": (4, -6), "loin": -4, "lf": (10, 0, 0), "rf": (12, 0, 0)}
    keys = [(0.0, {}, "s"), (0.07, hit, "o"), (0.13, dict(hit, pel=(23, 5, 6)), "l"), (0.24, skid, "s"), (0.37, low, "s"), (HURT_SEC, {}, "s")]
    return clip(rig, "hurt", keys, {"chips": pulse(HURT_SEC, (0.015, 0.08)), "eyes": [[0.0, 0.0, "s"], [0.07, 0.3, "o"], [0.36, 1.0, "s"], [HURT_SEC, 0.0, "s"]]})


def stagger(rig) -> dict:
    """His guard breaks: flung upright with the wings thrown wide, they beat once for balance and fail; the scythe hooks the floor and he comes down on a knee."""
    reel = {"pel": (22, 0, 9), "tor": 14, "head": 20, "jaw": -20, "hand": (34, -34), "bw": -26, "fa": (-30, -20, -14), "wing": 30, "wt": 10, "tail": (-20, -40), "loin": 18,
            "lf": (10, -12, -10), "rf": (22, 0, 0)}
    beat = {"pel": (30, -4, 5), "tor": 7, "head": 9, "jaw": -12, "hand": (32, -26), "bw": -14, "fa": (-20, -12, -8), "wing": -14, "wt": -14, "tail": (8, 6), "loin": -8, "lf": (24, -6, 0), "rf": (28, 0, 0)}
    drop = {"pel": (14, 36, -3), "tor": -10, "head": -10, "jaw": -12, "tip": (HOOK[0], HOOK[1] - 8), "bw": -8, "fa": (4, 0, 4), "wing": 16, "wt": 10, "tail": (-10, -18), "loin": 10,
            "lf": (0, 0, 0), "rf": (34, 6, -22), "rb": 1.0}
    land = dict(KNEEL, pel=(2, 74, -1), tor=-14, head=-13, jaw=-14, wing=-6, wt=4)
    keys = [(0.0, {}, "s"), (0.09, reel, "o"), (0.2, dict(reel, pel=(26, 2, 9), wing=26), "l"), (0.4, beat, "s"), (0.54, drop, "i"), (0.64, land, "i"),
            (0.8, dict(KNEEL, pel=(4, 67, 0), wing=-30, wt=-12), "o"), (1.0, KNEEL, "s")]
    fx = {"chips": pulse(1.0, (0.015, 0.08)), "crack": pulse(1.0, (0.55, 0.62)), "dust": pulse(1.0, (0.64, 0.7)), "wisps": pulse(1.0, (0.74, 1.0)),
          "eyes": [[0.0, 0.0, "s"], [0.09, 1.0, "o"], [0.45, 0.4, "s"], [0.66, 0.0, "s"], [1.0, 0.0, "s"]]}
    return clip(rig, "stagger", keys, fx, nxt="stunned")


def _sway(t: float, s: dict) -> dict:
    q = 2 * math.pi * t / STUNNED_SEC
    s["pel"] = (4 + 2.6 * math.sin(q), 70 + 2.4 * math.sin(2 * q), 0)
    s["tor"] = -9 + 1.7 * math.sin(2 * q + 0.4)
    s["head"] = -7 + 5.5 * math.sin(q + 0.6)
    s["jaw"] = -9 + 3 * math.sin(2 * q - 0.6)
    s["bw"] = -4 + 1.2 * math.sin(q)
    s["wing"] = -24 + 2.6 * math.sin(2 * q - 0.7)
    s["wt"] = -8 + 2.4 * math.sin(2 * q - 1.3)
    s["fa"] = (6 + 2 * math.sin(q - 0.5), 4 + 3 * math.sin(q - 0.9), 8)
    s["tail"] = (8, -4 + 5 * math.sin(q - 1.2))
    return s


def stunned(rig) -> dict:
    """He hangs on the haft: heavy breaths through the open jaw, the skull rolling, the fallen wings heaving."""
    fx = {"wisps": [[0.0, 1.0, "l"], [STUNNED_SEC, 1.0, "l"]], "eyes": [[0.0, 0.0, "s"], [1.2, 0.35, "s"], [STUNNED_SEC, 0.0, "s"]]}
    return clip(rig, "stunned", [(0.0, KNEEL, "l"), (STUNNED_SEC, KNEEL, "l")], fx, loop=True, tweak=_sway)


START = _sway(0.0, dict(KNEEL))


def hurt_stunned(rig) -> dict:
    jolt = dict(KNEEL, pel=(12, 62, 4), tor=2, head=8, jaw=-20, bw=-8, fa=(-10, -8, -6), wing=-4, wt=6, tail=(0, -20))
    keys = [(0.0, START, "s"), (0.07, jolt, "o"), (0.14, dict(jolt, pel=(14, 64, 4)), "l"), (0.28, dict(KNEEL, pel=(2, 72, -1), tor=-12, head=-12, wing=-30), "s"), (0.42, START, "s")]
    return clip(rig, "hurt_stunned", keys, {"chips": pulse(0.42, (0.015, 0.08)), "wisps": [[0.0, 1.0, "l"], [0.42, 1.0, "l"]], "eyes": [[0.0, 0.0, "s"], [0.07, 0.8, "o"], [0.42, 0.0, "s"]]}, nxt="stunned")


def recover(rig) -> dict:
    """The eyes light again: he gathers himself on the haft, one great wing beat lifts him off his knee and tears the scythe out of the stone."""
    brace = dict(KNEEL, pel=(-2, 75, -3), tor=-15, head=-13, bw=-2, wing=26, wt=12, tail=(6, 4))
    rise = {"pel": (0, 24, 0), "tor": -9, "head": 2, "jaw": -8, "tip": HOOK, "bw": -13, "fa": (-8, -4, -4), "wing": -20, "wt": -16, "tail": (4, 12), "loin": 10, "lf": (-8, 0, 0), "rf": (22, 2, -14), "rb": 1.0}
    rip = {"pel": (8, -4, 4), "tor": 8, "head": 11, "jaw": -22, "hand": (14, -44), "bw": 16, "fa": (-24, -16, -14), "wing": 28, "wt": 12, "tail": (-14, -30), "loin": -10, "lf": (-6, 0, 0), "rf": (10, 0, 0)}
    set_ = {"pel": (2, 12, -1), "tor": -6, "head": -6, "jaw": -6, "hand": (-4, 4), "bw": 2, "fa": (6, 6, 6), "wing": -6, "tail": (6, 8), "loin": 4, "lf": (-2, 0, 0), "rf": (4, 0, 0)}
    keys = [(0.0, START, "s"), (0.18, brace, "s"), (0.36, rise, "o"), (0.42, dict(rise, pel=(1, 21, 0)), "l"), (0.56, rip, "o"), (0.66, dict(rip, wing=24), "l"), (0.8, set_, "s"), (1.0, {}, "s")]
    fx = {"wisps": pulse(1.0, (0.0, 0.18)), "crack": pulse(1.0, (0.43, 0.5)), "dust": pulse(1.0, (0.3, 0.36)), "eyes": [[0.0, 0.0, "s"], [0.2, 0.2, "s"], [0.42, 1.0, "o"], [0.7, 1.0, "s"], [1.0, 0.0, "s"]]}
    return clip(rig, "recover", keys, fx, nxt="idle")


def defeated(rig) -> dict:
    """Thrown back, he falls on the hooked scythe; the wings beat twice to carry him away, lift him off the knee and break; the skull sinks, the eyes go out
    and violet fire eats him from the wing tips down."""
    reel = {"pel": (26, 0, 11), "tor": 16, "head": 23, "jaw": -22, "hand": (36, -38), "bw": -30, "fa": (-34, -22, -16), "wing": 34, "wt": 12, "tail": (-24, -46), "loin": 20, "lf": (12, -14, -12), "rf": (26, 0, 0)}
    drop = {"pel": (14, 38, -3), "tor": -11, "head": -11, "jaw": -14, "tip": (HOOK[0], HOOK[1] - 8), "bw": -8, "fa": (4, 0, 4), "wing": 14, "wt": 8, "tail": (-10, -18), "loin": 10, "lf": (0, 0, 0), "rf": (34, 6, -22), "rb": 1.0}
    land = dict(KNEEL, pel=(2, 74, -1), tor=-15, head=-14, wing=-10)
    up1 = dict(KNEEL, pel=(4, 64, 0), tor=-6, head=2, jaw=-14, wing=30, wt=14, tail=(0, -14))
    beat = dict(KNEEL, pel=(2, 38, 0), tor=-5, head=9, jaw=-20, bw=-12, wing=-22, wt=-18, fa=(-8, -6, -6), rf=(32, 6, -34), tail=(6, 10))
    up2 = dict(beat, pel=(2, 43, 0), wing=24, wt=16, head=10, jaw=-24, tail=(-4, -16))
    broken = dict(KNEEL, pel=(2, 73, -1), tor=-15, head=-14, jaw=-12, wing=-30, wt=-6, bw=-3)
    still = dict(KNEEL, pel=(2, 76, -1), tor=-17, head=-19, jaw=-14, wing=-40, wt=-12, bw=-2, fa=(12, 10, 10), tail=(8, 2))
    keys = [(0.0, {}, "s"), (0.1, reel, "o"), (0.24, dict(reel, pel=(30, 3, 11), wing=30), "l"), (0.5, drop, "i"), (0.6, land, "i"), (0.86, up1, "s"), (1.04, beat, "s"), (1.24, up2, "s"),
            (1.3, dict(up2, wing=22), "l"), (1.5, broken, "i"), (1.62, dict(broken, pel=(2, 70, -1), tor=-13), "o"), (2.0, still, "s"), (DEATH_SEC, still, "l")]
    def shake(t: float, s: dict) -> dict:
        if 1.0 < t < 1.36:   # the effort
            q = math.sin(t * 95) * min(1.0, (t - 1.0) / 0.12)
            s["tor"] += 0.9 * q; s["head"] += 1.6 * q; s["wing"] += 1.8 * q
        return s
    fx = {"chips": pulse(DEATH_SEC, (0.015, 0.08)), "crack": pulse(DEATH_SEC, (0.5, 0.57)), "dust": pulse(DEATH_SEC, (0.6, 0.66), (1.5, 1.56)),
          "eyes": [[0.0, 0.0, "s"], [0.1, 1.0, "o"], [0.6, 0.3, "s"], [1.0, 1.0, "s"], [1.34, 1.0, "s"], [1.6, 0.0, "s"], [DEATH_SEC, 0.0, "l"]],
          "smoke": pulse(DEATH_SEC, (2.05, 2.9)), "fade": [[0.0, 0.0, "l"], [2.1, 0.0, "l"], [2.95, 1.0, "l"], [DEATH_SEC, 1.0, "l"]]}
    return clip(rig, "defeated", keys, fx, tweak=shake)


def build(rig, warn: list) -> dict:
    return {"hurt": hurt(rig), "stagger": stagger(rig), "stunned": stunned(rig), "hurt_stunned": hurt_stunned(rig), "recover": recover(rig), "defeated": defeated(rig)}


V = "res://assets/sprites/vfx/enemy_veyrath/"
META = {"loops": [{"param": "wisps", "sheet": V + "soul_skulls", "at": "horns", "loop": True, "level": True}, {"param": "chips", "sheet": V + "bone_chips", "at": "chest", "loop": False, "level": True},
                  {"param": "dust", "sheet": V + "knee_ash", "at": "knee", "loop": False, "level": True}, {"param": "crack", "sheet": V + "hook_crack", "at": "hook", "loop": False, "level": True}],
        "fx_points": {"horns": ["head", [-14.0, -92.0]], "chest": ["torso", [-10.0, -54.0]], "knee": ["ground", [14.0, 2.0]], "hook": ["ground", [HOOK[0] - 340.0, 2.0]]}}
