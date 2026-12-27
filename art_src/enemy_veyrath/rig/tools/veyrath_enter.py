"""Veyrath comes in on the wing (2026-12-25, entrances): a soul flees across the sky, he stoops out of the upper right after it and snaps it up (SNAP), throws his
wings open, swallows it hanging in the air on two great beats, then drops on the floor (LAND) and roars at the hero with both wings spread (ROAR). fx/hunt.py draws the rest;
RIG["path"] carries him (screen px from his place), so the clip only holds the pose."""
import math

from veyrath_solve import clip, pulse

WAIT = 0.5                                                                                 # how long he only looks at the hero before he draws his breath
IN, SNAP, LAND, ROAR = 0.26, 0.56, 1.56, 1.88 + WAIT
SEC = ROAR + 1.22
STOOP = [(0.26, 470, -640), (0.32, 392, -520), (0.38, 300, -405), (0.44, 200, -312), (0.50, 100, -246), (0.56, 14, -208), (0.62, -50, -192), (0.70, -104, -200)]   # the wake is drawn along it
HANG = [(0.78, -140, -218), (0.88, -158, -234), (0.98, -146, -240), (1.08, -108, -238), (1.18, -62, -232), (1.28, -22, -234), (1.34, -4, -242), (1.41, 0, -254), (1.47, 0, -260), (1.495, 0, -246), (1.515, 0, -196), (1.535, 0, -112), (LAND - 0.008, 0, 0)]   # on over the arena in a bend, and back over his place
RIG = {"hidden": IN, "path": [[t, x, y] for t, x, y in STOOP + HANG], "shakes": [[SNAP, 6, 0.12], [LAND, 26, 0.36], [ROAR, 10, 0.3], [ROAR + 0.3, 8, 0.3], [ROAR + 0.58, 5, 0.3]], "dim": [0.42, 0.0, 0.6, 0.8]}


def enter(rig) -> dict:
    stoop = {"pel": (0, -6, -38), "tor": -18, "head": 24, "jaw": -30, "arm": (40, -70), "bw": 150, "elbow": 1.0, "fa": (34, 26, 10), "wing": 34, "wt": 26, "tail": (-34, -44), "loin": 34, "lf": (104, -58, 62), "rf": (104, -66, 66)}
    lunge = dict(stoop, pel=(-6, -4, -28), tor=-22, head=22, lf=(80, -52, 50), rf=(86, -52, 54), jaw=-44, wing=10, wt=8)
    bite = dict(stoop, pel=(-4, 0, -6), tor=-14, head=4, jaw=-2, arm=(20, -80), bw=140, wing=-16, wt=-14, tail=(-16, -30), loin=22, fa=(28, 22, 10), lf=(20, -34, 26), rf=(44, -30, 34))
    air = {"lf": (-22, -28, -10), "rf": (24, -14, 16)}
    brake = dict(air, pel=(8, -4, 9), tor=13, head=2, jaw=-2, arm=(-30, -76), bw=108, fa=(-36, -26, -12), wing=44, wt=20, tail=(4, -10), loin=-16, lf=(-34, -34, -16), rf=(16, -20, 10))
    down1 = dict(air, pel=(4, -14, 3), tor=8, head=20, jaw=-3, arm=(-62, -40), bw=66, fa=(-24, -18, -8), wing=-32, wt=-20, tail=(-8, -22), loin=4)
    up1 = dict(air, pel=(4, -2, 4), tor=9, head=30, jaw=-10, arm=(-62, -34), bw=60, fa=(-28, -20, -8), wing=38, wt=18, tail=(4, -4), loin=-8)          # it goes down his throat
    bank = dict(down1, pel=(2, -14, -10), tor=2, head=14, lf=(6, -34, 12), rf=(48, -28, 26), wing=-34, wt=-24)                                  # leaning into the bend
    down2 = dict(air, pel=(2, -14, 0), tor=1, head=8, jaw=-2, arm=(-66, -26), bw=52, fa=(-10, -8, -4), wing=-34, wt=-22, tail=(-8, -20), loin=8)
    top = dict(air, pel=(4, -8, 4), tor=5, head=-6, jaw=-20, arm=(-30, -80), bw=104, fa=(-18, -12, -6), wing=42, wt=20, tail=(-4, -16), loin=-6)
    fall = dict(air, pel=(0, 6, -3), tor=-6, head=0, jaw=-24, arm=(-56, -66), bw=92, fa=(-26, -18, -8), wing=48, wt=26, tail=(-30, -48), loin=26, lf=(-6, -10, 6), rf=(12, -4, 8))
    dive = dict(fall, pel=(0, -10, -8), tor=-14, head=10, jaw=-34, wing=62, wt=34, tail=(-40, -62), loin=40, lf=(-2, -26, 10), rf=(18, -22, 12))   # wings torn up behind him by the speed
    crash = {"pel": (-2, 74, -6), "tor": -30, "head": 8, "jaw": -8, "arm": (-78, 38), "bw": -2, "fa": (18, 14, 10), "wing": 26, "wt": 10, "tail": (6, 4), "loin": 6, "lf": (-14, 0, 0), "rf": (22, 0, 0)}
    sunk = dict(crash, pel=(-2, 80, -6), tor=-34, head=12, wing=-38, wt=-24, tail=(10, 8))                                                     # all of his weight comes down after him
    low = dict(crash, pel=(-1, 58, -3), tor=-22, head=2, jaw=-3, wing=-26, wt=-16, fa=(8, 6, 4), tail=(0, 2))                                   # he looks up at the hero, still bent over
    calm = dict(low, pel=(0, 50, -2), tor=-19, head=-3, jaw=-6, wing=-20, wt=-12, tail=(-4, -4), loin=3)                                         # one slow breath, no more
    draw = {"pel": (14, 26, 5), "tor": 8, "head": 14, "jaw": -4, "arm": (-60, 34), "bw": 4, "fa": (-18, -20, -14), "wing": -20, "wt": -14, "tail": (4, 2), "loin": -8, "lf": (-14, 0, 0), "rf": (20, 0, 0)}   # the breath
    roar = {"pel": (-4, 12, 0), "tor": -5, "head": 10, "jaw": -52, "arm": (-70, 26), "bw": 16, "fa": (-38, -30, -18), "wing": 44, "wt": 20, "tail": (-14, -34), "loin": 14, "lf": (-14, 0, 0), "rf": (20, 0, 0)}
    settle = {"pel": (1, 9, 0), "tor": -4, "head": -4, "jaw": -4, "hand": (-3, 4), "bw": -2, "fa": (4, 4, 4), "wing": -6, "wt": -4, "tail": (4, 6), "loin": 4, "lf": (-2, 0, 0), "rf": (4, 0, 0)}
    keys = [(0.0, stoop, "l"), (IN, stoop, "l"), (0.44, dict(stoop, wing=28, jaw=-38), "s"), (SNAP - 0.03, lunge, "s"), (SNAP + 0.02, bite, "o"), (0.70, brake, "s"), (0.84, bank, "s"), (0.98, up1, "s"),
            (1.12, down1, "s"), (1.24, dict(up1, head=8, jaw=-4), "s"), (1.34, down2, "s"), (1.45, top, "s"), (LAND - 0.045, dive, "s"), (LAND - 0.01, dict(dive, lf=(-14, -4, 0), rf=(18, -2, 0)), "l"), (LAND + 0.015, crash, "l"), (LAND + 0.09, sunk, "o"), (LAND + 0.2, dict(sunk, pel=(-2, 76, -6), wing=-34), "s"), (LAND + 0.2 + 0.5 * WAIT, low, "s"),
            (ROAR - 0.3, calm, "s"), (ROAR - 0.07, draw, "s"), (ROAR, roar, "o"), (ROAR + 0.42, dict(roar, pel=(-7, 14, -1), tor=-8, head=14, jaw=-55), "s"), (ROAR + 0.8, dict(roar, pel=(-3, 13, 0), head=8, jaw=-48, wing=40), "s"), (ROAR + 1.0, dict(settle, jaw=-12, wing=8), "s"), (SEC, {}, "s")]
    fx = {"eyes": [[0.0, 1.0, "s"], [0.7, 0.8, "s"], [1.0, 0.3, "s"], [1.4, 1.0, "s"], [LAND + 0.16, 0.5, "s"], [LAND + 0.3, 1.0, "s"], [ROAR + 0.92, 1.0, "s"], [SEC, 0.0, "s"]], "dust": pulse(SEC, (LAND, LAND + 0.06))}
    under = [[0.0, LAND, 5]]                                                         # the scythe is carried behind him in the air

    def shake(t: float, q: dict) -> dict:                                            # the roar goes through all of him
        if ROAR - 0.02 < t < ROAR + 0.86:
            k = math.sin(t * 118) * min(1.0, (ROAR + 0.86 - t) / 0.2)
            q["head"] += 1.8 * k; q["jaw"] += 2.5 * k; q["wing"] += 2.2 * k; q["wt"] -= 1.6 * k; q["tor"] += 0.7 * k
        return q
    out = clip(rig, "enter", keys, fx, nxt="idle", tweak=shake, zt={p: under for p in ("arm_back_upper", "arm_back_forearm", "scythe", "scythe_fx", "hand_back")})
    for tr in out["tracks"]:                                                         # an arm that has gone right round ends at 0, not at 360: it would spin back in idle
        turns = 360.0 * round(tr["keys"][-1][3] / 360.0)
        for k in tr["keys"]: k[3] = round(k[3] - turns, 2)
    return out


def build(rig, warn: list) -> dict:
    return {"enter": enter(rig)}
