"""The Sunpiercer's states: hurt, the stagger set and defeated. The blow comes from the left. Stunned he is on one knee in the second picture's legs, the bow planted like a staff, one hand over the ring.
FX params: burst (the ring struck: embers fly out behind him), skid (his heels), knee (the knee and the bow's foot on the stones), low (the ring guttering), relit (it catches again), out (the death)."""
import math

from archer_pose import clip, pulse

STUNNED_SEC = 2.4
# the pelvis of the second picture stands (44, 20) further than the first's: the same place in both is pel_d = pel_s - (44, 20)
HIT = {"fol": 1., "pel": (20, 2, 5), "tor": 17, "head": (-3, 0, -16), "bh": (-6, -26), "bw": 30, "rh": (10, -34), "rw": -28, "lf": (10, -16, -14), "rf": (16, 0, 0), "flap": 24, "pau": 10}
FLY = dict(HIT, pel=(32, 8, 6), tor=20, head=(2, 0, 10), bh=(-10, -34), bw=40, rh=(14, -44), rw=-40, lf=(24, -10, -8), rf=(28, 0, 0), flap=30)
SKID = {"fol": 1., "pel": (42, 26, 1), "tor": 3, "head": (2, 3, 12), "bh": (4, -14), "bw": 8, "rh": (4, -12), "rw": 10, "lf": (32, 0, 0), "rf": (42, 0, 0), "flap": -16, "pau": -5}
KNEEL = {"set": "d", "fol": 0., "pel": (4, 86, 0), "tor": -17, "head": (-4, 6, -13), "bh": (0, 162), "bw": -15, "pull": 0., "on": 0., "cl": 1., "shw": 42, "lf": (4, 0, 0), "rf": (-2, -20, 44), "kr": -1., "es": -1., "flap": 10}


def hurt(rig) -> dict:
    """The blade strikes the ring: the chest is thrown back over the hips and the head snaps after it, bow and free arm fly up, the front foot leaves the stones; the heels plough back, he sinks, catches himself on
    bent knees with the bow across him, and walks the weight back to his place."""
    sink = dict(SKID, pel=(36, 34, -2), tor=-11, head=(-3, 4, -6), bh=(6, -10), bw=-6, rh=(2, -10), rw=6, lf=(26, 0, 0), rf=(36, 0, 0), flap=-10); push = {"fol": 1., "pel": (10, 12, 0), "tor": -5, "head": (-1, 1, 4), "bh": (2, -6), "bw": -3, "rh": (0, -8), "lf": (5, 0, 0), "rf": (10, 0, 0), "flap": 6}
    return clip(rig, "hurt", [(0.0, {}, "s"), (0.05, HIT, "o"), (0.11, FLY, "l"), (0.21, SKID, "o"), (0.31, sink, "s"), (0.46, push, "s"), (0.58, {}, "s")], {"burst": pulse(0.58, (0.015, 0.08)), "skid": pulse(0.58, (0.12, 0.18))})


def ring(c: dict, off: tuple) -> dict:
    """In the second picture's part of a clip the ring gutters from off[0] to off[1]."""
    end = c["duration"]; a, b = off; f = c["fx"]; d = f["ring_d"]; at = lambda t: [k for k in d if k[0] <= t + 1e-6][-1][1] if d[0][0] <= t else 0.0; ts = sorted({0.0, end, *[k[0] for k in d], *[max(0.0, a - 0.001), a, b - 0.001, b]}); ts = [t for t in ts if 0 <= t <= end]
    f["low"] = [[round(t, 4), at(t) if a <= t < b or (b >= end and t >= a) else 0.0, "l"] for t in ts]; f["ring_d"] = [[round(t, 4), 0.0 if a <= t < b or (b >= end and t >= a) else at(t), "l"] for t in ts]; return c


REEL_D = {"set": "d", "es": -1., "fol": 1., "pel": (-8, 4, 6), "tor": 14, "head": (2, 0, 14), "bh": (-6, -30), "bw": 26, "pull": 0., "on": 0., "sh": (70, -40), "shw": 60, "lf": (28, 0, 0), "rf": (26, -14, -10), "flap": 20}
DROP = {"set": "d", "fol": 0., "pel": (6, 44, 2), "tor": -8, "head": (-2, 4, -10), "bh": (0, 96), "bw": -10, "pull": 0., "on": 0., "cl": 0.6, "shw": 40, "lf": (10, 0, 0), "rf": (6, -8, 16), "kr": -1., "es": -1., "flap": 22}
LAND = dict(KNEEL, pel=(2, 92, 0), tor=-24, head=(-6, 9, -22), flap=-6, bw=-18)


def stagger(rig) -> dict:
    """The guard breaks: he is flung open, reels back two steps, the ring goes dark for a moment and the strength goes out of him with it: the knee crashes on the stones, the bow's foot is rammed down beside it and he hangs on it."""
    keys = [(0.0, {}, "s"), (0.06, HIT, "o"), (0.14, dict(FLY, pel=(36, 16, 8)), "l"), (0.157, REEL_D, "l"), (0.3, dict(REEL_D, pel=(10, 26, 3), tor=9, head=(3, 2, 18), bh=(4, -20), bw=10, sh=(50, 40), shw=10, lf=(34, 0, 0), rf=(26, 0, 0), flap=-10), "o"), (0.44, DROP, "s"), (0.55, LAND, "i"), (0.68, dict(KNEEL, pel=(5, 83, 0), tor=-13, head=(-3, 4, -8)), "o"), (0.84, dict(KNEEL, tor=-19), "s"), (1.0, KNEEL, "s")]
    return ring(clip(rig, "stagger", keys, {"burst": pulse(1.0, (0.015, 0.08)), "skid": pulse(1.0, (0.18, 0.24)), "knee": pulse(1.0, (0.55, 0.61))}, nxt="stunned"), (0.4, 1.0))


def _sway(t: float, s: dict) -> dict:
    q = 2 * math.pi * t / STUNNED_SEC; s["pel"] = (4, 86 + 1.6 * math.sin(2 * q), 0); s["tor"] = -17 + 2.0 * math.sin(2 * q + 0.4); s["head"] = (-4, 6 + 1.6 * math.sin(2 * q), -13 + 4.0 * math.sin(q + 0.6)); s["bw"] = -15 + 1.2 * math.sin(q); s["flap"] = 10 + 2.0 * math.sin(2 * q - 0.8); return s


def stunned(rig) -> dict: return ring(clip(rig, "stunned", [(0.0, KNEEL, "l"), (STUNNED_SEC, KNEEL, "l")], {}, loop=True, tweak=_sway), (0.0, STUNNED_SEC))


START = _sway(0.0, dict(KNEEL))


def hurt_stunned(rig) -> dict:
    jolt = dict(KNEEL, pel=(10, 78, 3), tor=-4, head=(2, 2, 12), bw=-4, bh=(18, 158), flap=26)
    return ring(clip(rig, "hurt_stunned", [(0.0, START, "s"), (0.05, jolt, "o"), (0.11, dict(jolt, pel=(12, 80, 3), head=(3, 2, 16)), "l"), (0.25, dict(LAND), "s"), (0.42, START, "s")], {"burst_d": pulse(0.42, (0.015, 0.08))}, nxt="stunned"), (0.0, 0.42))


def recover(rig) -> dict:
    """The ring draws the light of the place in and catches again. He bows over it, then the fire goes through him: he drives up off the bow, chest thrown out, the bow swept back to his side."""
    low_ = dict(KNEEL, pel=(2, 92, 0), tor=-25, head=(-6, 9, -24)); rise = dict(KNEEL, pel=(-4, 40, 0), tor=-13, head=(-2, 4, -10), bh=(-4, 92), bw=-8, cl=0.8, rf=(0, -8, 14), flap=-14); up = {"set": "d", "es": -1., "fol": 1., "pel": (-22, -4, 3), "tor": 9, "head": (2, -1, 14), "bh": (0, 6), "bw": 12, "pull": 0., "on": 0., "sh": (56, 40), "shw": -60, "lf": (0, 0, 0), "rf": (-40, -8, 0), "flap": 20}
    ups = {"fol": 1., "pel": (18, 6, 3), "tor": 10, "head": (2, -1, 14), "bh": (-6, -22), "bw": 20, "rh": (10, -24), "rw": -24, "rf": (6, 0, 0), "flap": 20}
    return ring(clip(rig, "recover", [(0.0, START, "s"), (0.2, low_, "s"), (0.3, dict(low_, pel=(3, 90, 0), tor=-22), "s"), (0.46, rise, "i"), (0.56, up, "o"), (0.577, ups, "l"), (0.72, {"fol": 1., "pel": (6, 12, -1), "tor": -6, "head": (-1, 2, -4), "bh": (4, -8), "bw": -5, "rh": (0, -10), "rw": 8, "flap": -10}, "s"), (0.95, {}, "s")],
                {"relit": pulse(0.95, (0.1, 0.16))}, nxt="idle"), (0.0, 0.3))


ASH_AT, DEATH_SEC = 1.24, 3.0
GAZE = dict(KNEEL, pel=(2, 80, 0), tor=1, head=(4, -2, 27), bh=(10, 150), bw=-9, cl=0., sh=(118, 196), shw=-70, flap=4)


def defeated(rig) -> dict:
    """He goes down on the bow as when the guard breaks, the ring all but dark. Then it burns up once more, his hand falls open, and he raises his face: the one light he never shot down is leaving him. The drop of the sun climbs out of his
    chest, and the ash that had gathered round it has nothing left to hold to (sheet ash_fall, from ASH_AT)."""
    d = DEATH_SEC; g = ASH_AT; bow = dict(KNEEL, pel=(4, 86, 0), tor=-20, head=(-5, 7, -18))
    keys = [(0.0, {}, "s"), (0.06, HIT, "o"), (0.14, dict(FLY, pel=(36, 16, 8)), "l"), (0.157, REEL_D, "l"), (0.3, dict(REEL_D, pel=(10, 26, 3), tor=9, head=(3, 2, 18), bh=(4, -20), bw=10, sh=(50, 40), shw=10, lf=(34, 0, 0), rf=(26, 0, 0), flap=-10), "o"), (0.42, DROP, "s"), (0.52, LAND, "i"), (0.66, bow, "o"), (0.76, bow, "s"), (1.08, GAZE, "s"), (g, dict(GAZE, tor=2, head=(4, -2, 29)), "s"), (g + 0.002, dict(GAZE, gone=1), "l"), (d, dict(GAZE, gone=1), "l")]
    return ring(clip(rig, "defeated", keys, {"burst": pulse(d, (0.015, 0.08)), "skid": pulse(d, (0.18, 0.24)), "knee": pulse(d, (0.52, 0.58)), "ashfall": pulse(d, (g, g + 0.06))}), (0.38, 0.82))


def build(rig) -> dict: return {f.__name__: f(rig) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated)}


V = "res://assets/sprites/vfx/enemy_sunpiercer/"
META = {"loops": [{"param": "low", "sheet": V + "ring_low", "at": "ring_d", "loop": True, "level": True, "z": 14}, {"param": "relit", "sheet": V + "ring_relit", "at": "ring_d", "loop": False, "level": True, "z": 15}, {"param": "burst", "sheet": V + "ring_burst", "at": "ring", "loop": False, "level": True}, {"param": "burst_d", "sheet": V + "ring_burst", "at": "ring_d", "loop": False, "level": True},
                  {"param": "skid", "sheet": V + "heel_skid", "at": "heels", "loop": False, "level": True}, {"param": "knee", "sheet": V + "knee_dust", "at": "kneel", "loop": False, "level": True}, {"param": "ashfall", "sheet": V + "ash_fall", "at": "base", "loop": False, "level": True, "z": 20}],
        "fx_points": {"heels": ["ground", [30.0, 4.0]], "kneel": ["ground", [40.0, 4.0]]}}
