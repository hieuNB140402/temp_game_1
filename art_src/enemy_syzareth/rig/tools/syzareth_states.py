"""Syzareth's state clips, second version: hurt, the stagger set, defeated and awaken (the change of state). Specs: syzareth_solve.py.
A blow goes through him from the hips up, each part a beat after the one under it, the wings and the tail last; his feet never give (the owner: a boss's bearing).
FX params: the sheets of art/fx/states.py (META) and the living dark, "dark" / "reach" / "aloft" / "dawn" (DreadShroud)."""
import math

from syzareth_solve import clip, pulse

HURT_SEC, STUNNED_SEC, DEATH_SEC, AWAKEN_SEC = 0.62, 3.0, 4.2, 4.8
TEAR = 2.7      # awaken: the empty air bursts
KNEEL = {"pel": (4, 104, -4), "bel": -10, "tor": -18, "head": -16, "jaw": -12, "al": (32, -8, 10), "ar": (-20, -104, -20), "wing": -42, "wm": -9, "wt": -22,
         "lf": (-50, 0, 0), "rf": (60, 6, 24), "tail": (10, 8, 4, -14)}
WRAP = {"pel": (4, 56, 0), "bel": -10, "tor": -12, "head": -26, "jaw": -4, "al": (4, -118, -28), "ar": (-14, -112, -26), "wing": -95, "wm": -30, "wt": -44, "lf": (-10, 0, 0), "rf": (16, 0, 4), "tail": (14, 18, 22, -16)}
FRONT = {"wing_r_tip": 60, "wing_r_mid": 61, "wing_r_arm": 62, "wing_l_tip": 63, "wing_l_mid": 64, "wing_l_arm": 65}


def ramp(*k) -> list:
    return [[t, v, "s"] for t, v in k]


def hurt(rig) -> dict:
    """Struck in the ring: the hips give, the chest whips open, the head last; the wings slam forward to catch him. Then he folds back over his wound and shows his teeth."""
    a = {"pel": (9, 3, 3), "bel": 6, "tor": 7, "head": 4, "jaw": -8, "al": (20, 10, 10), "ar": (12, 6, 8), "wing": -8, "tail": (-4, -4, -4, 4)}
    b = {"pel": (7, 6, 2), "bel": 6, "tor": 14, "head": 22, "jaw": -26, "al": (46, 24, 26), "ar": (30, 20, 20), "shl": 12, "wing": -24, "wm": 6, "wt": 16, "tail": (-12, -16, -20, 14)}
    c = {"pel": (2, 16, 0), "bel": -7, "tor": -15, "head": -10, "jaw": -22, "al": (30, 34, 22), "ar": (22, 26, 18), "shl": -12, "wing": 16, "wm": 2, "wt": -18, "tail": (6, 12, 18, -12)}
    d = dict(c, pel=(2, 13, 0), tor=-13, head=-21, wing=22, wt=2, jaw=-18)
    T = HURT_SEC
    keys = [(0.0, {}, "s"), (0.035, a, "o"), (0.09, b, "o"), (0.15, dict(b, head=24, wing=-28), "l"), (0.29, c, "s"), (0.36, d, "o"), (0.46, dict(d, head=-20), "l"), (T, {}, "s")]
    return clip(rig, keys, {"splash": pulse(T, (0.02, 0.09)), "dark": ramp((0.0, 1.0), (0.06, 0.25), (0.2, 0.4), (0.4, 1.5), (T, 1.0)), "eyes": ramp((0.0, 0.0), (0.1, 0.0), (0.3, 1.0), (0.48, 1.0), (T, 0.0))})


def stagger(rig) -> dict:
    """What he holds in his chest breaks loose. He is bent back over it, tears at the air, catches it with one claw, and all his weight comes down on a knee: the dark water under him stands up."""
    reel = {"pel": (20, 8, 5), "bel": 8, "tor": 16, "head": 26, "jaw": -28, "al": (92, 30, 24), "ar": (70, 26, 22), "shl": 12, "wing": -20, "wm": 8, "wt": 20, "tail": (-14, -20, -28, 18), "rf": (18, 0, 0)}
    grab = {"pel": (16, 30, 2), "bel": 0, "tor": 2, "head": 14, "jaw": -26, "al": (70, 34, 20), "ar": (-10, -100, -20), "shr": -8, "wing": 28, "wm": 10, "wt": 22, "tail": (2, 4, 6, -8), "lf": (-14, -10, 6), "rf": (38, 0, 8)}
    land = dict(KNEEL, pel=(0, 118, -6), tor=-27, head=-26, jaw=-20, wing=-4, wm=6, wt=16)
    keys = [(0.0, {}, "s"), (0.07, dict(reel, head=8, tor=9, wing=-8), "o"), (0.14, reel, "o"), (0.24, dict(reel, head=28), "l"), (0.44, grab, "s"), (0.6, land, "i"), (0.7, dict(KNEEL, pel=(4, 98, -3), tor=-14, head=-20, wing=-52), "o"), (1.0, KNEEL, "s")]
    fx = {"splash": pulse(1.0, (0.02, 0.09)), "crown": pulse(1.0, (0.59, 0.68)), "leak": pulse(1.0, (0.3, 1.0)), "dark": ramp((0.0, 1.0), (0.1, 0.3), (0.55, 0.5), (0.64, 1.5), (1.0, 0.45)),
          "eyes": ramp((0.0, 0.0), (0.1, 1.0), (0.45, 0.6), (0.62, 0.0), (1.0, 0.0))}
    return clip(rig, keys, fx, nxt="stunned")


def _sway(t: float, s: dict) -> dict:
    q = 2 * math.pi * t / STUNNED_SEC
    s = dict(s, pel=(4 + 2.0 * math.sin(q), 104 + 3.0 * math.sin(2 * q), -4), tor=-18 + 2.6 * math.sin(2 * q + 0.4), head=-16 + 8 * math.sin(q + 0.6), jaw=-12 + 5 * math.sin(2 * q - 0.6))
    s["wing"] = -42 + 3.4 * math.sin(2 * q - 0.7); s["wt"] = -22 + 4 * math.sin(2 * q - 1.3)
    s["tail"] = (10 + 2 * math.sin(q), 8 + 4 * math.sin(q - 0.8), 4 + 7 * math.sin(q - 1.5), -14 - 6 * math.sin(q - 1.5))
    s["al"] = (32 - 2.6 * math.sin(2 * q + 0.4), -8, 10)
    return s


START = _sway(0.0, dict(KNEEL))
LOW = ramp((0.0, 0.45), (0.75, 0.6), (1.5, 0.45), (2.25, 0.6), (3.0, 0.45))


def stunned(rig) -> dict:
    return clip(rig, [(0.0, KNEEL, "l"), (STUNNED_SEC, KNEEL, "l")], {"leak": [[0.0, 1.0, "l"], [STUNNED_SEC, 1.0, "l"]], "dark": LOW, "eyes": [[0.0, 0.0, "s"], [1.5, 0.35, "s"], [STUNNED_SEC, 0.0, "s"]]}, loop=True, tweak=_sway)


def hurt_stunned(rig) -> dict:
    jolt = dict(KNEEL, pel=(14, 96, 1), tor=-3, bel=-4, head=14, jaw=-28, al=(48, 4, 18), wing=-22, wt=2, tail=(0, -6, -14, 6))
    keys = [(0.0, START, "s"), (0.05, dict(jolt, head=-4), "o"), (0.1, jolt, "o"), (0.16, dict(jolt, head=16), "l"), (0.3, dict(KNEEL, pel=(0, 110, -6), tor=-24, head=-24), "s"), (0.44, START, "s")]
    return clip(rig, keys, {"splash": pulse(0.44, (0.02, 0.09)), "leak": [[0.0, 1.0, "l"], [0.44, 1.0, "l"]], "dark": ramp((0.0, 0.45), (0.08, 0.1), (0.44, 0.45)), "eyes": [[0.0, 0.0, "s"], [0.08, 0.8, "o"], [0.44, 0.0, "s"]]}, nxt="stunned")


def recover(rig) -> dict:
    """The leaking stops: he draws it all back in, the shadow comes home to him, and one stroke of the wings stands him up."""
    draw = dict(KNEEL, pel=(2, 116, -5), tor=-24, head=-22, jaw=-6, wing=22, wr=-6, wm=10, wt=20, al=(24, -14, 4), tail=(6, 4, 2, -6), core=0.8)
    rise = {"pel": (6, 34, -2), "bel": -4, "tor": -10, "head": -4, "jaw": -10, "al": (50, 22, 12), "ar": (24, -30, 0), "wing": -34, "wm": -8, "wt": -18, "tail": (6, 12, 16, -12), "lf": (-26, 0, 0), "rf": (34, 0, 8), "core": 1.1}
    tall = {"pel": (0, -2, 0), "bel": 3, "tor": 6, "head": 14, "jaw": -28, "al": (44, 28, 22), "ar": (38, 22, 18), "wing": 16, "wm": 2, "wt": 12, "tail": (-6, -10, -14, 10), "lf": (-8, 0, 0), "rf": (10, 0, 0), "core": 1.25}
    T = 1.1
    keys = [(0.0, START, "s"), (0.26, draw, "s"), (0.34, dict(draw, pel=(2, 118, -5)), "l"), (0.5, rise, "o"), (0.66, tall, "o"), (0.8, dict(tall, head=16), "l"), (T, {}, "s")]
    return clip(rig, keys, {"leak": pulse(T, (0.0, 0.16)), "crown": pulse(T, (0.36, 0.44)), "dark": ramp((0.0, 0.45), (0.3, 1.3), (0.44, 0.7), (0.7, 1.6), (T, 1.0)), "eyes": ramp((0.0, 0.0), (0.2, 1.0), (0.85, 1.0), (T, 0.0))}, nxt="idle")


def defeated(rig) -> dict:
    """He does not fall. The eclipse in his chest is hungrier than he is: it pulls his own shadow, his wings and his claws into it while he fights to stand. Then the moon slides off the sun, and for one
    breath there is a dawn."""
    reel = {"pel": (20, 8, 5), "bel": 8, "tor": 16, "head": 26, "jaw": -28, "al": (84, 30, 24), "ar": (66, 26, 22), "shl": 12, "wing": -18, "wm": 8, "wt": 20, "tail": (-14, -20, -28, 18), "rf": (14, 0, 0)}
    grab = {"pel": (6, 26, 0), "bel": -8, "tor": -18, "head": -22, "jaw": -14, "al": (4, -112, -26), "ar": (-14, -106, -24), "wing": -16, "wm": -4, "wt": -16, "tail": (6, 8, 10, -10), "lf": (-14, 0, 0), "rf": (18, 0, 0)}
    fight = {"pel": (0, 0, 0), "bel": 7, "tor": 12, "head": 24, "jaw": -30, "al": (98, 30, 20), "ar": (92, 26, 18), "wing": 22, "wm": 4, "wt": 14, "tail": (-10, -16, -22, 14), "lf": (-14, 0, 0), "rf": (18, 0, 0), "core": 1.3}
    lose = dict(fight, pel=(2, 10, 0), tor=4, head=10, al=(70, -20, -10), ar=(66, -20, -10), wing=44, wm=16, wt=30, core=1.6)
    drawn = {"pel": (4, 26, 0), "bel": -12, "tor": -16, "head": -34, "jaw": -18, "al": (16, -112, -34), "ar": (4, -108, -34), "wing": 60, "wm": 30, "wt": 50, "tail": (36, 40, 46, 10), "lf": (-6, 0, 0), "rf": (8, 0, 0), "core": 1.8}
    keys = [(0.0, {}, "s"), (0.07, dict(reel, head=8, tor=9), "o"), (0.14, reel, "o"), (0.26, dict(reel, head=28), "l"), (0.52, grab, "s"), (0.76, dict(grab, tor=-20), "l"), (0.96, fight, "o"), (1.4, dict(fight, head=27, tor=13), "l"),
            (1.72, lose, "s"), (2.08, drawn, "i"), (DEATH_SEC, drawn, "l")]

    def shake(t: float, s: dict) -> dict:
        if 0.5 < t < 2.0:
            q = math.sin(t * 88) * (0.5 if t < 0.96 else 1.3)
            s = dict(s, tor=s["tor"] + 0.9 * q, head=s["head"] + 1.7 * q, wing=s["wing"] + 1.4 * q)
        return s
    fx = {"splash": pulse(DEATH_SEC, (0.02, 0.09)), "parting": pulse(DEATH_SEC, (1.0, 1.2)), "eyes": ramp((0.0, 0.0), (0.5, 1.0), (1.9, 1.0), (2.1, 0.0), (DEATH_SEC, 0.0)),
          "dark": ramp((0.0, 1.0), (0.12, 0.3), (0.7, 1.5), (1.3, 1.8), (2.1, 0.7), (2.6, 0.5), (2.78, 0.0), (DEATH_SEC, 0.0)), "aloft": ramp((0.0, 0.0), (1.4, 0.0), (2.1, 1.0), (DEATH_SEC, 1.0)),
          "dawn": ramp((0.0, 0.0), (2.76, 0.0), (3.05, 1.0), (3.35, 1.0), (4.1, 0.0), (DEATH_SEC, 0.0)), "fade": [[0.0, 0.0, "l"], [1.4, 0.0, "l"], [2.2, 1.0, "l"], [DEATH_SEC, 1.0, "l"]]}
    return clip(rig, keys, fx, tweak=shake)


def awaken(rig) -> dict:
    """At half his life the air behind him tears. He folds his wings round himself, rolls up and is drawn into it, and it shuts: there is no one. Then the empty air cracks in two
    colours, bursts, and he climbs out of the hole, one hand on each lip, sets a foot down and stands: two."""
    draw = {"pel": (4, 12, 0), "bel": 5, "tor": 11, "head": 20, "jaw": -26, "al": (74, 26, 18), "ar": (68, 24, 16), "wing": 34, "wm": 8, "wt": 16, "tail": (-10, -14, -20, 14), "lf": (-8, 0, 0), "rf": (10, 0, 0), "core": 1.3}
    side = {"pel": (4, 34, 0), "bel": -4, "tor": -6, "head": -8, "jaw": -10, "al": (20, -70, -14), "ar": (10, -66, -12), "wing": -34, "wm": 4, "wt": 18, "tail": (4, 6, 8, -8), "lf": (-10, 0, 0), "rf": (14, 0, 2), "core": 1.0, "ty": 14}
    ball = dict(pel=(4, 150, 0), bel=-20, tor=-24, head=-120, al=(0, -120, -40), ar=(-10, -116, -40), wing=-128, wl=8, wr=-8, wm=24, wt=-30, lf=(0, -50, 0), rf=(0, -50, 0), tail=(150, 50, 50, 40), ty=176)
    half = dict(WRAP, pel=(4, 96, -2), bel=-16, tor=-18, head=-60, wing=-108, wm=-6, wt=-40, lf=(2, -30, 10), rf=(0, -30, 12), tail=(70, 34, 30, 10), ty=84)
    away = dict(ball, ty=196)
    deep = {"pel": (40, 34, 3), "bel": 2, "tor": -4, "head": -14, "jaw": -8, "al": (72, -10, 10), "ar": (70, 16, 14), "wing": -44, "wm": -16, "wt": -26, "tail": (4, 10, 14, -8), "lf": (34, -40, 20), "rf": (64, -20, 14), "ty": 20, "core": 1.4}
    grip = dict(deep, pel=(38, 36, 2), tor=-10, head=-20, jaw=-24, al=(86, 6, 20), ar=(84, 24, 20), lf=(20, -66, 24), wing=-34, ty=12)
    plant = {"pel": (18, 66, -4), "bel": -10, "tor": -18, "head": -12, "jaw": -26, "al": (52, 24, 18), "ar": (76, 26, 20), "wing": 24, "wm": 10, "wt": 26, "tail": (10, 16, 20, -12), "lf": (-6, 0, 0), "rf": (74, -6, 26), "core": 1.2}
    carry = {"pel": (6, 30, -2), "bel": -4, "tor": -8, "head": -14, "jaw": -14, "al": (40, 22, 16), "ar": (44, 22, 16), "wing": 14, "wm": 2, "wt": -10, "tail": (4, 8, 10, -6), "lf": (-6, 0, 0), "rf": (40, -26, 18)}
    king = {"pel": (0, 2, 0), "bel": 2, "tor": 3, "head": -12, "jaw": -18, "al": (36, 28, 20), "ar": (32, 24, 18), "wing": 12, "wm": 2, "wt": 4, "tail": (0, 2, 4, -2), "lf": (-6, 0, 0), "rf": (8, 0, 0), "core": 1.15}
    T = AWAKEN_SEC
    keys = [(0.0, {}, "s"), (0.34, draw, "s"), (0.46, dict(draw, head=22), "l"), (0.58, side, "i"), (0.70, half, "l"), (0.84, dict(ball, head=-126, wing=-132, ty=168), "o"), (0.94, ball, "s"), (1.14, dict(ball, ty=184), "s"), (1.58, away, "s"), (TEAR - 0.06, deep, "l"), (TEAR + 0.2, deep, "l"), (TEAR + 0.42, grip, "s"),
            (TEAR + 0.54, dict(grip, tor=-12), "l"), (TEAR + 0.74, plant, "i"), (TEAR + 0.84, dict(plant, pel=(16, 74, -5), wing=34), "o"), (TEAR + 1.08, carry, "s"), (TEAR + 1.3, king, "s"), (TEAR + 1.62, dict(king, head=-14, wing=9), "l"), (T, {}, "s")]

    def shake(t: float, s: dict) -> dict:
        if TEAR + 0.4 < t < TEAR + 0.6:      # the lips hold him back
            q = math.sin(t * 95); s = dict(s, tor=s["tor"] + 1.2 * q, al=(s["al"][0] + 1.6 * q, *s["al"][1:]))
        return s
    fx = {"shell": [[0.0, 0.0, "l"], [0.74, 0.0, "l"], [0.76, 1.0, "l"], [1.62, 1.0, "l"], [1.64, 0.0, "l"], [T, 0.0, "l"]], "eyes": ramp((0.0, 0.0), (0.3, 1.0), (0.7, 0.0), (TEAR, 0.0), (TEAR + 0.2, 1.0), (T - 0.3, 1.0), (T, 0.0)), "crown": pulse(T, (TEAR + 0.74, TEAR + 0.82)),
          "dark": ramp((0.0, 1.0), (0.36, 2.0), (0.52, 0.0), (TEAR + 0.6, 0.0), (TEAR + 0.8, 0.5), (TEAR + 1.5, 1.4), (T, 1.0)), "aloft": ramp((0.0, 0.0), (0.6, 0.0), (0.74, 0.5), (1.1, 1.0), (TEAR + 0.6, 1.0), (TEAR + 0.76, 0.0), (T, 0.0)),
          "depth": [[0.0, 0.0, "l"], [1.12, 0.0, "l"], [1.58, 1.0, "i"], [TEAR + 0.02, 1.0, "l"], [TEAR + 0.06, 0.8, "l"], [TEAR + 0.4, 0.42, "o"], [TEAR + 0.54, 0.36, "l"], [TEAR + 0.74, 0.0, "i"], [T, 0.0, "l"]]}
    arena = [{"t": 0.3, "dim": [0.6, 0.35, TEAR - 0.3 - 0.35 - 0.02, 0.10]}, {"t": 0.42, "id": V + "void_in", "at": "core", "dy": -40, "behind": True, "shake": [7, 0.2]}, {"t": 1.84, "shake": [5, 0.12]},
             {"t": TEAR - 0.6, "id": V + "crack", "at": "core", "dy": -30, "shake": [3, 0.25]}, {"t": TEAR - 0.3, "shake": [7, 0.29]},
             {"t": TEAR + 0.004, "id": V + "void_out", "at": "core", "dy": -30, "behind": True}, {"t": TEAR + 0.01, "id": V + "blast_back", "at": "core", "dy": -30, "behind": True, "shake": [26, 0.55], "stop": 0.07},
             {"t": TEAR + 0.012, "id": V + "blast_front", "at": "core", "dy": -30}, {"t": TEAR + 0.03, "id": V + "blast_floor", "at": "base"}, {"t": TEAR + 0.75, "shake": [16, 0.28]}]
    return clip(rig, keys, fx, nxt="idle", tweak=shake, form=[[1.7, "twin"]], arena=arena, zt={n: [[0.6, 1.7, z]] for n, z in FRONT.items()})


def build(rig, warn: list) -> dict:
    return {f.__name__: f(rig) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated, awaken)}


V = "res://assets/sprites/vfx/enemy_syzareth/"


# "cell": these sheets are drawn for a pixel of 2 rig px, not for the figure's 4; "free": on his picture, not in it, where its edge would cut it (EnemyRigLoops).
def both(p: str, at: str, loop: bool = False, **k) -> list:
    return [dict({"param": p, "sheet": V + "%s_%s" % (p, f), "form": "" if f == "total" else f, "at": at, "loop": loop, "level": True, "cell": 2}, **k) for f in ("total", "twin")]


META = {"loops": both("splash", "core") + both("crown", "base", z=45) + both("leak", "core", True) + both("parting", "core", z=70, free=True) + [{"param": "shell", "sheet": V + "shell_" + n, "form": "", "at": "ball", "loop": False, "level": True, "cell": 2, "z": z} for n, z in (("back", -1), ("front", 72))],
        "fx_points": {"ball": ["torso", [-0.9, 4.8]], "base": ["ground", [0.0, 6.0]], "sole_l": ["foot_l", [-14.0, 36.0]], "sole_r": ["foot_r", [6.0, 44.0]], "crown": ["head", [72.0, -102.0]], "claw_floor": ["ground", [-20.0, 4.0]]}}
