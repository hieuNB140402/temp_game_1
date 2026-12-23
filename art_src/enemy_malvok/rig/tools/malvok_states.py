"""Malvok's state clips (hurt, stagger, stunned, hurt_stunned, recover, defeated), authored like malvok_anims.py (pose keys solved by IK).
  hurt          0.60  the blow turns his chest and throws the head back, he gives one heavy step, then leans back in with a snarl
  stagger       1.00  his guard breaks: flung back, a stumble, the back knee gives and he catches himself on the planted cleaver; next stunned
  stunned       2.60  loop: his weight hangs on the cleaver, the head lolls, a slow laboured breath
  hurt_stunned  0.42  a flinch on the knee; next stunned
  recover       1.00  he wrenches himself up along the cleaver, shakes the head, tears the blade out; next idle
  defeated      3.00  down on the knee, one try to rise on the cleaver, the arm gives, the head sinks and he burns to ash
FX params: spark (blood and scale chips off the chest), dust (his weight on the stones), stars (circling the head), smoke, fade, eyes."""
import math

PLANT = {"tip": (150, 606), "bw": -22}   # the cleaver stuck in the floor in front of him, his crutch
KNEE = {"pel": (10, 58, 1), "tor": 2, "head": 7, "jaw": -16, "ab": (16, 14, 6), "cape": 12, "loin": 26, "ff": (-26, 0), "bk": (386, 567), "bka": -8,
        "bfr": -125, "tail": (-30, 2, 2), "troot": 1.0, "gap": 1.0, "sp": 4, **PLANT}


def _pulse(t: float, dur: float) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, t - 0.005), 0.0, "l"], [t, 1.0, "l"], [t + 0.06, 0.0, "l"], [dur, 0.0, "l"]]


def _up(dur: float) -> list:
    return [[0.0, 1.0, "l"], [dur, 1.0, "l"]]


def states(rig, clip, death) -> dict:
    out = {}
    rest = {}
    hit = {"pel": (16, 0, -7), "tor": -17, "head": -24, "jaw": -26, "fw": (16, -14), "bw": 20, "ab": (-34, -20, -10), "cape": -22, "loin": 14,
           "tail": (-18, -12, -12), "sp": -8, "root": (6, 0), "fx": {"eyes": 0.2}}
    back = {"pel": (22, 8, -4), "tor": -8, "head": -12, "jaw": -20, "fw": (12, -10), "bw": 12, "ab": (-26, -10, -4), "cape": -8, "loin": 4,
            "tail": (-10, -8, -8), "bf": (22, -16), "root": (8, 0), "fx": {"eyes": 0.4}}
    brace = {"pel": (16, 16, 4), "tor": 12, "head": -8, "jaw": -22, "fw": (8, -8), "bw": -4, "ab": (14, 12, 8), "cape": 8, "loin": -4,
             "tail": (-8, -4, -4), "bf": (26, 0), "sp": 6, "root": (6, 0), "fx": {"eyes": 1.0}}
    out["hurt"] = clip(rig, "hurt", [(0.0, rest), (0.07, hit, "o"), (0.13, dict(hit, root=(8, 0)), "l"), (0.24, back, "s"), (0.34, brace, "s"),
                                     (0.42, dict(brace, pel=(14, 14, 3), jaw=-18), "s"), (0.60, rest, "s")], 0.60)
    out["hurt"]["fx"]["spark"] = _pulse(0.02, 0.60)

    # the guard breaks: flung back, one stumbling step, then the back knee goes and the cleaver is slammed down as a crutch
    reel = {"pel": (24, -4, -10), "tor": -22, "head": -30, "jaw": -34, "fwa": (250, 372), "bw": 52, "ab": (-62, -34, -16), "cape": -26, "loin": 18,
            "tail": (-24, -14, -12), "sp": -10, "bf": (18, -14), "fx": {"eyes": 1.0}}
    totter = {"pel": (22, 12, 0), "tor": 4, "head": 8, "jaw": -14, "fw": (6, -26), "bw": 6, "ab": (10, 8, 4), "cape": 8, "loin": -6,
              "tail": (-8, -4, -2), "bf": (30, 0), "ff": (-8, 0), "fx": {"eyes": 0.5}}
    drop = dict(KNEE, pel=(12, 40, 0), tor=4, head=2, bk=(392, 534), bka=6, bfr=-70, gap=0.0, loin=12, fx={"eyes": 0.3})
    sink = dict(KNEE, pel=(9, 63, 2), tor=7, head=12, jaw=-12, cape=20, ab=(28, 22, 12), sp=8, fx={"eyes": 0.0})
    calm = dict(KNEE, fx={"eyes": 0.0})
    out["stagger"] = clip(rig, "stagger", [(0.0, rest), (0.09, reel, "o"), (0.22, dict(reel, pel=(26, -2, -10)), "l"), (0.44, totter, "s"),
                                           (0.58, drop, "i"), (0.66, sink, "l"), (0.78, sink, "l"), (1.00, calm, "s")], 1.0, extra={"next": "stunned"})
    out["stagger"]["fx"].update({"spark": _pulse(0.02, 1.0), "dust": _pulse(0.65, 1.0), "stars": [[0.0, 0.0, "l"], [0.70, 0.0, "l"], [0.71, 1.0, "l"], [1.0, 1.0, "l"]]})

    dur, n, keys = 2.6, 16, []
    for i in range(n + 1):
        u = i / n
        def w(k, lag):
            return math.sin(2 * math.pi * (k * u - lag)) - math.sin(-2 * math.pi * lag)
        k = KNEE
        keys.append((u * dur, dict(k, pel=(k["pel"][0] + 3.0 * w(1, 0), k["pel"][1] + 2.0 * w(2, 0), k["pel"][2]), tor=k["tor"] + 2.6 * w(1, 0.05),
                                   head=k["head"] + 5.0 * w(1, 0.16), jaw=k["jaw"] - 5.0 * w(2, 0.1), cape=k["cape"] + 3.0 * w(1, 0.2),
                                   ab=(16 + 4 * w(1, 0.1), 14 + 4 * w(1, 0.18), 6), tail=(-30 + 1.5 * w(1, 0.2), 2 + 4 * w(1, 0.3), 2 + 6 * w(1, 0.4)),
                                   loin=26 + 2 * w(1, 0.2)), "l"))
    out["stunned"] = clip(rig, "stunned", keys, dur, loop=True)
    out["stunned"]["fx"] = {"stars": _up(dur)}

    flinch = dict(KNEE, pel=(14, 54, -2), tor=-8, head=-10, jaw=-28, ab=(-10, -4, 0), cape=-8, loin=32, sp=-6, fx={"eyes": 0.8})
    out["hurt_stunned"] = clip(rig, "hurt_stunned", [(0.0, calm), (0.06, flinch, "o"), (0.14, flinch, "l"), (0.42, calm, "s")], 0.42, extra={"next": "stunned"})
    out["hurt_stunned"]["fx"].update({"spark": _pulse(0.02, 0.42), "stars": _up(0.42)})

    # up again: he gathers low over the hilt, heaves himself up along the blade, shakes the skull clear, tears the point out of the stones
    gather = dict(KNEE, pel=(4, 60, 3), tor=10, head=6, cape=16, sp=8, fx={"eyes": 0.4})
    heave = {"pel": (6, 26, 4), "tor": 16, "head": -8, "jaw": -26, "ab": (-6, -4, 0), "cape": -8, "loin": 6, "tail": (-14, -8, -8), "ff": (-20, 0),
             "bf": (4, 0), "sp": -4, "fx": {"eyes": 1.0}, "tip": (152, 606), "bw": -14}
    half = dict(gather, pel=(8, 40, 4), tor=14, head=0, jaw=-18, bk=(392, 532), bka=8, bfr=-66, gap=0.0, loin=14)
    foot = {k: v for k, v in dict(half, pel=(8, 32, 4), bf=(18, -10), bfr=-24, tail=(-22, -2, -4), loin=10).items() if k not in ("bk", "bka", "troot", "gap")}   # the back foot swings under him
    shake = dict(heave, pel=(4, 12, 1), tor=8, head=14, jaw=-8, cape=6, tip=(150, 600), bw=-6)
    roar = {"pel": (6, 4, -4), "tor": -8, "head": -18, "jaw": -32, "fw": (6, -10), "bw": 10, "ab": (-40, -24, -12), "cape": -14, "loin": -8, "sp": -10,
            "tail": (-16, -10, -8), "ff": (-10, 0), "fx": {"eyes": 1.0}}
    out["recover"] = clip(rig, "recover", [(0.0, calm), (0.16, gather, "s"), (0.26, half, "s"), (0.34, foot, "s"), (0.46, heave, "o"), (0.56, shake, "s"), (0.68, roar, "o"),
                                           (0.78, dict(roar, head=-20, jaw=-34), "s"), (1.0, rest, "s")], 1.0, extra={"next": "idle"})
    out["recover"]["fx"]["stars"] = [[0.0, 1.0, "l"], [0.14, 0.0, "l"], [1.0, 0.0, "l"]]

    out["defeated"] = death(rig, reel, totter, drop, sink)
    out["defeated"]["fx"].update({"spark": _pulse(0.02, 3.1), "dust": _pulse(0.60, 3.1)})
    for c in ("stagger", "stunned", "hurt_stunned", "recover", "defeated"):   # on the knee the head hangs in front of the sword arm: skull and jaw stay in view
        out[c]["z"] = {"jaw": 24, "head": 23}
    return out
