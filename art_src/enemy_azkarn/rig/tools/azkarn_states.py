"""Azkarn's state clips. The ring is his clock: a blow knocks it off its hour, a stagger lets all the hours he has held back run at once, and his death is the hour passing at last.
Specs: azkarn_solve.py. FX params: the sheets of art/fx/states.py (META)."""
import math

from azkarn_solve import clip, hours, pulse, ramp, spin

HURT_SEC, STUNNED_SEC, DEATH_SEC = 0.6, 3.0, 4.2
HANG = {"hip": (5, 14, -6), "tor": -18, "head": -24, "hl": (0, 24), "hr": (5, -8), "scy": -131, "ring": (3, 9, 0), "leg": (-24, 62), "far": 18, "sq": 0.82}
REEL = {"hip": (5, 1, 6), "tor": 14, "head": 20, "hl": (-3, -26), "hr": (10, -20), "scy": -40, "ring": (7, -2, 0), "leg": (-20, 16), "far": -14}


def hurt(rig) -> dict:
    a = {"hip": (2, 0, 3), "tor": 6, "head": 2, "hl": (2, -4), "hr": (2, -2), "scy": -5, "ring": (0, 0, 0)}
    b = {"hip": (4, 0, 5), "tor": 12, "head": 18, "hl": (6, -14), "hr": (6, -6), "scy": -18, "ring": (6, -2, 0), "leg": (-14, 12), "far": -10, "core": 1.35, "pad": 8}
    c = {"hip": (1, 3, -3), "tor": -11, "head": -15, "hl": (19, -9), "hr": (2, -1), "scy": 7, "ring": (-3, 1, 0), "core": 0.85, "pad": -4}
    T = HURT_SEC
    keys = [(0.0, {}, "s"), (0.035, a, "o"), (0.09, b, "o"), (0.15, dict(b, head=20, ring=(8, -2, 0)), "l"), (0.29, c, "s"), (0.42, dict(c, head=-13, ring=(1, 0, 0)), "l"), (T, {}, "s")]
    return clip(rig, keys, {"sparks": pulse(T, (0.02, 0.09)), "eyes": ramp((0.0, 0.0), (0.14, 0.0), (0.3, 1.0), (0.46, 1.0), (T, 0.0))}, swap=hours((0.0, 0), (0.04, -2), (0.08, -4), (0.2, -3), (0.27, -1), (0.31, 1), (0.36, 0)))


LIMP = {"hip": (2, 2, 4), "tor": -4, "head": -34, "hl": (6, 14), "al": (0, 0, 30), "hr": (-6, 8), "scy": 46, "ring": (0, -2, 0), "leg": (-8, 16), "far": -14}


def stagger(rig) -> dict:
    """The blow puts him out like a lamp. He drops, and the ring he wears catches him with a jerk: he hangs under it like a puppet while all the hours he held back run at once."""
    fall = {"hip": (4, 9, 2), "tor": -2, "head": -6, "hl": (8, 2), "al": (0, 0, 10), "hr": (0, 2), "scy": 18, "ring": (3, 0, 0), "leg": (-14, 30), "far": -8}
    jerk = dict(LIMP, hip=(2, -1, 5), tor=-1, head=-46, hl=(7, 17), al=(0, 0, 38), scy=62, ring=(0, 1, 0), leg=(-4, 8))
    keys = [(0.0, {}, "s"), (0.05, dict(REEL, head=4, tor=7), "o"), (0.13, REEL, "o"), (0.24, dict(REEL, head=23), "l"), (0.40, fall, "i"), (0.46, dict(fall, hip=(4, 10, 3), head=-20, ring=(2, 3, 0)), "l"), (0.58, jerk, "o"), (0.78, dict(LIMP, hip=(2, 4, 4), head=-28, scy=38), "s"), (1.0, LIMP, "s")]
    run = [(0.0, 0), (0.05, -3)] + [(t, n) for t, n in spin(0.2, 1.0, lambda u: 12 + 18 * u)]; n1 = run[-1][1] % 12
    return clip(rig, keys, {"sparks": pulse(1.0, (0.02, 0.09)), "spill": pulse(1.0, (0.46, 1.0)), "eyes": ramp((0.0, 0.0), (0.1, 1.0), (0.22, 1.0), (0.34, 0.0), (1.0, 0.0))}, nxt="stunned", swap=hours(*[(t, (n - n1) % 12) for t, n in run]))


def _sway(t: float, s: dict) -> dict:
    """A hanged man's swing: the hips lead, head, hands and scythe come after, each later than the one before; a small tug whenever the ring stumbles."""
    q = 2 * math.pi * t / STUNNED_SEC; w = lambda ph, n=1: math.sin(n * q - ph); tug = max(0.0, math.sin(2 * q + 0.6)) ** 6
    return dict(s, hip=(2 + 2.4 * w(0), 2 + 0.8 * w(0.4, 2) - 1.6 * tug, 4 + 3.4 * w(0.2)), tor=-4 + 1.6 * w(0.5), head=-34 + 7 * w(0.9) - 5 * tug, hl=(6 + 2.0 * w(0.7), 14 + 0.6 * w(0.4, 2)), al=(0, 0, 30 + 8 * w(1.2)), hr=(-6 + 2.0 * w(0.6), 8 - tug),
                scy=46 + 7 * w(1.4), ring=(0.6 * w(0.3, 3), -2 - 1.2 * tug, 0), leg=(-8 + 3 * w(0.9), 16 + 4 * w(1.3)), far=-14 + 4 * w(1.1))


def _run(dur: float, turns: int) -> dict:
    """The hours race, stumble and race again; a whole number of faces fits the loop."""
    out = []
    for i in range(int(dur * 30)):
        u = i / (dur * 30); n = turns * 12 * (u - 0.045 * math.sin(4 * math.pi * u))
        if not out or int(n) != out[-1][1]: out.append((i / 30, int(n)))
    return hours(*out)


def stunned(rig) -> dict:
    return clip(rig, [(0.0, LIMP, "l"), (STUNNED_SEC, LIMP, "l")], {"spill": [[0.0, 1.0, "l"], [STUNNED_SEC, 1.0, "l"]], "eyes": [[0.0, 0.0, "l"], [STUNNED_SEC, 0.0, "l"]]}, loop=True, tweak=_sway, swap=_run(STUNNED_SEC, 6))


def hurt_stunned(rig) -> dict:
    s0 = _sway(0.0, dict(LIMP)); jolt = dict(LIMP, hip=(8, 0, 10), tor=5, head=-4, hl=(-2, 6), al=(0, 0, 10), hr=(0, 5), scy=22, ring=(5, -3, 0), leg=(-22, 28), far=-24, core=1.3)
    keys = [(0.0, s0, "s"), (0.05, dict(jolt, head=-20), "o"), (0.1, jolt, "o"), (0.16, dict(jolt, head=2), "l"), (0.32, dict(LIMP, hip=(-1, 3, 0), head=-44, scy=54), "s"), (0.44, s0, "s")]
    return clip(rig, keys, {"sparks": pulse(0.44, (0.02, 0.09)), "spill": [[0.0, 1.0, "l"], [0.44, 1.0, "l"]], "eyes": [[0.0, 0.0, "l"], [0.44, 0.0, "l"]]}, nxt="stunned", swap=hours((0.0, 0), (0.04, -2), (0.08, -5), (0.2, -4), (0.26, -3), (0.32, -2), (0.38, -1), (0.42, 0)))


def recover(rig) -> dict:
    """His fist shuts and the clock stops dead at his hour; the head comes up last, with its eyes lit."""
    s0 = _sway(0.0, dict(LIMP)); fist = dict(LIMP, hip=(1, 3, 1), head=-36, hl=(2, 8), al=(0, 0, 0), hr=(-2, 4), scy=30); shut = dict(fist, hl=(14, -10), al=(0, 0, -10), tor=-10, head=-20, core=0.7, ring=(0, 2, 0), leg=(-2, 6), far=-4)
    rise = {"hip": (0, -4, 2), "tor": 5, "head": 10, "hl": (-6, -14), "hr": (6, -8), "scy": -26, "ring": (0, -2, 0), "leg": (6, 6), "far": 6, "core": 1.4, "pad": 6}
    T = 1.1; out = [(t, n) for t, n in spin(0.0, 0.34, lambda u: 26)]; n1 = out[0][1]
    keys = [(0.0, s0, "s"), (0.24, fist, "s"), (0.34, shut, "i"), (0.5, dict(shut, core=0.75, head=-16), "l"), (0.68, rise, "o"), (0.8, dict(rise, head=8, scy=-20), "l"), (T, {}, "s")]
    return clip(rig, keys, {"spill": pulse(T, (0.0, 0.3)), "strike": pulse(T, (0.35, 0.44)), "eyes": ramp((0.0, 0.0), (0.3, 0.0), (0.42, 1.0), (0.85, 1.0), (T, 0.0))}, nxt="idle", swap=hours(*[(t, n - n1) for t, n in out], (0.35, 1), (0.39, 0)))


def defeated(rig) -> dict:
    """He keeps his feet under him by the scythe and looks at the ring: it is burning down like a fuse. He puts out a hand to hold it; the hour passes through his fingers. The black sun in his chest is
    only a sun, and he looks at it as he goes to ash."""
    hold = dict(HANG, hip=(3, 8, -2), tor=-6, head=2, hl=(6, 4), leg=(-10, 28), ring=(0, 3, 0), sq=0.9)
    plead = dict(hold, hip=(1, 5, 2), tor=6, head=22, hl=(-10, -36), al=(0, 0, 24), leg=(-6, 18))
    lost = dict(plead, hl=(-8, -30), head=16, tor=2, hip=(1, 7, 0)); bow = dict(HANG, hip=(2, 10, -3), tor=-10, head=-26, hl=(16, -4), al=(0, 0, 40), leg=(-14, 36), ring=(0, 3, 0))
    keys = [(0.0, {}, "s"), (0.05, dict(REEL, head=4, tor=7), "o"), (0.13, REEL, "o"), (0.26, dict(REEL, head=23), "l"), (0.44, dict(REEL, hip=(5, 4, 1), tor=2, head=6, scy=-90, hr=(9, -24), hl=(4, -8)), "s"), (0.58, dict(hold, hip=(3, 12, -5), tor=-16, head=-16), "i"),
            (0.78, hold, "o"), (1.2, plead, "s"), (1.95, dict(plead, head=25, hl=(-12, -38)), "l"), (2.3, lost, "s"), (2.8, bow, "s"), (3.3, dict(bow, head=-30), "l"), (DEATH_SEC, dict(bow, head=-30), "l")]

    def shake(t: float, s: dict) -> dict:
        if 1.2 < t < 2.2: q = math.sin(t * 80) * min(1.0, (t - 1.2) * 1.5); s = dict(s, tor=s["tor"] + 0.9 * q, hl=(s["hl"][0] + 0.5 * q, s["hl"][1]))
        if t >= 0.80: s = dict(s, size=0.00001)      # from here the ring is the sheet "fuse"
        return s
    fx = {"sparks": pulse(DEATH_SEC, (0.02, 0.09)), "thud": pulse(DEATH_SEC, (0.57, 0.66)), "fuse": pulse(DEATH_SEC, (0.78, 0.9)), "sun": pulse(DEATH_SEC, (2.42, 2.6)), "eyes": ramp((0.0, 0.0), (0.5, 0.0), (0.8, 1.0), (2.2, 1.0), (2.7, 0.0), (DEATH_SEC, 0.0)),
          "fade": [[0.0, 0.0, "l"], [2.95, 0.0, "l"], [3.85, 1.0, "l"], [DEATH_SEC, 1.0, "l"]]}
    return clip(rig, keys, fx, tweak=shake, swap=hours((0.0, 0), (0.05, -3), (0.12, -5), (0.3, -4), (0.4, -3), (0.5, -2), (0.58, -1), (0.66, 0)))


def build(rig, warn: list) -> dict: return {f.__name__: f(rig) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated)}


V = "res://assets/sprites/vfx/enemy_azkarn/"
L = lambda p, at, loop=False, **k: dict({"param": p, "sheet": V + p, "at": at, "loop": loop, "level": True}, **k)
META = {"loops": [L("sparks", "core"), L("spill", "halo_mid", True), L("thud", "butt_floor", z=45), L("strike", "halo_mid", z=1), L("fuse", "ring_place", z=0), L("sun", "core", z=60)],
        "fx_points": {"butt_floor": ["ground", [123.0, 4.0]], "ring_place": ["torso", [-4.0, -47.0]]}}
