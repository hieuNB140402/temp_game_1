"""How Vaelor comes into a fight (rig clip "enter", UnitEntrance): a crack of the Rift runs in along the floor and splits open where he is to stand; the greatsword, the horns and a claw come up out of it,
he hauls himself over the lip and rams the blade into the mouth of the crack: there it stops, and shuts. The floor is two sheets (fx/enter.py, its times are RIFT below), one behind him and one, the near lip,
before him. He climbs inside the rig's own picture, which ends 40 rig px under the floor line: what is deeper is not seen, and the near lip hides that edge."""
import vaelor_solve as vs
import vaelor_walk as vw
from vaelor_attacks import STAB

SECS = 1.6
RIFT = {"run": 0.20, "open": 0.18, "wide": 0.32, "narrow": 0.60, "stab": 0.95, "shut": 1.16}      # s from the start: the crack has run in; the floor splits; it is wide; it draws together under him; the blade; closed
DEPTH = [(0.0, 400), (0.26, 400), (0.35, 236), (0.44, 218), (0.58, 26), (0.65, -8), (0.72, 0), (9, 0)]   # how deep he stands (rig px)


def deep(t: float) -> float:
    for (a, u), (b, v) in zip(DEPTH, DEPTH[1:]):
        if t <= b: k = (t - a) / (b - a); return u + (v - u) * (1 - (1 - k) ** 2 if v < 230 and v > 200 or v < 0 or v == 236 else k * k * (3 - 2 * k))
    return 0.0


def enter(rig) -> dict:
    # the sword hand goes up in front of him, well clear of the shoulder: closer than that the arm turns round behind it, a whole turn, and spins back when the idle takes over
    below = {"pel": (6, 10, 2), "tor": -10, "head": -8, "hand": (-6, 4), "bw": 100, "cape": 12, "loin": -6, "claw": (306, 610, 4), "cw": 1.0}
    hold = dict(below, pel=(-2, 14, -2), tor=-19, head=-3, hand=(-30, -8), bw=104, cape=18)                                # the claw has the stone, the whole weight hangs from it
    heave = dict(below, pel=(-12, 4, -3), tor=-17, head=2, hand=(-62, -66), bw=112, cape=-22, loin=12)
    out = {"pel": (0, 20, 1), "tor": -4, "head": -2, "hand": (-42, -122), "bw": 116, "fa": (10, 14, 6), "cape": 10, "loin": -8}
    high = {"pel": (12, -4, 4), "tor": 11, "head": -9, "hand": (12, -164), "bw": 124, "fa": (-22, -16, -8), "cape": 12, "loin": -10}
    hang = dict(high, pel=(20, -13, 7), tor=17, head=-13, hand=(24, -166), bw=146, fa=(-40, -28, -14), cape=20, loin=-16)   # drawn right back over him, up on his toes: the blade's own weight pulls at him
    over = {"pel": (-12, 14, -1), "tor": -8, "head": 3, "hand": (-24, -100), "bw": 62, "fa": (14, 18, 6), "cape": -26, "loin": 14}
    stab = dict(STAB, pel=(-28, 50, -4), tor=-24, head=8, cape=-34, loin=18, fa=(34, 38, 14))
    bite = dict(STAB, pel=(-30, 60, -5), tor=-28, head=14, cape=-30, loin=14, fa=(40, 44, 16))
    sunk = dict(STAB, pel=(-26, 66, -5), tor=-28, head=6, cape=8, loin=-8, fa=(30, 34, 14))                               # the weight goes on after the blow, his knees give with it
    lean = dict(STAB, pel=(-22, 56, -4), tor=-22, head=2, fa=(24, 28, 12), cape=4)
    tug = {"pel": (-6, 26, 1), "tor": -4, "head": -4, "tip": (112, 584), "bw": -26, "fa": (6, 12, 6), "cape": 8, "loin": -8}
    free = {"pel": (6, 12, 2), "tor": 2, "head": -4, "hand": (-6, -30), "bw": 8, "fa": (-4, -2, 0), "cape": -8, "loin": 6}
    keys = [(0.0, below, "l"), (0.26, below, "l"), (0.35, dict(hold, pel=(0, 8, 0), tor=-12), "o"), (0.44, hold, "s"), (0.56, heave, "s"), (0.64, out, "s"), (0.75, high, "o"), (0.87, hang, "s"), (0.915, over, "i"),
            (RIFT["stab"], stab, "l"), (0.985, bite, "o"), (1.02, bite, "l"), (1.10, sunk, "s"), (1.24, lean, "s"), (1.35, tug, "s"), (1.44, free, "o"), (SECS, {}, "s")]
    lead = [(0.0, 0.43, 6, 0), (0.56, 0.68, -22, 0), (0.77, 0.875, -10, -66), (0.94, 1.30, -46, 0), (1.44, 9, 0, 0)]; far = [(0.0, 0.48, -8, 0), (0.63, 1.34, 10, 0), (1.50, 9, 0, 0)]

    def climb(t: float, s: dict) -> dict:
        d = deep(t); own = max(0.0, min(1.0, (t - 0.43) / 0.12)); own2 = max(0.0, min(1.0, (t - 0.48) / 0.14))         # a foot leaves the dark and finds the lip
        a, b = vw._foot(lead, t, vw.still, 30.0), vw._foot(far, t, vw.still, 30.0)
        s["lf"] = (a[0], (a[1] - d) * own + 24 * (1 - own), a[2]); s["rf"] = (b[0], (b[1] - d) * own2 + 30 * (1 - own2), b[2])
        x, y, r = s["claw"]; s["claw"] = (x, y - min(d, 236), r); s["cw"] = 0.0 if t > 0.63 else 1.0 - max(0.0, (t - 0.53) / 0.10)
        if 0.77 < t < 0.87: s["bw"] += 1.6 * (1 if int(t * 60) % 2 else -1)         # it shakes in his grip
        return s
    fx = {"rift_glow": [[0.0, 0.8, "s"], [0.6, 0.9, "s"], [0.87, 1.0, "s"], [1.05, 0.9, "s"], [1.32, 0.0, "s"], [SECS, 0.0, "s"]], "eyes": [[0.0, 1.0, "s"], [1.2, 1.0, "s"], [SECS, 0.35, "s"]]}
    c = vs.clip(rig, "enter", keys, fx, tweak=climb, swap=[(0.24, 0.57, "claw_hit", [(0.24, 6), (0.35, -4), (0.51, 2), (0.57, 20)])])
    for tr in c["tracks"]:                      # a joint that ends a whole turn away from the idle would spin back through it: the same picture, counted from 0
        turn = round(tr["keys"][-1][3] / 360.0) * 360
        for k in tr["keys"]: k[3] = round(k[3] - turn, 2)
        if tr["part"] == "pelvis":
            for k in tr["keys"]: k[2] = round(k[2] + deep(k[0]), 2)
    return c


META = {"path": [[0.0, 0, 0]], "hidden": 0.26, "shakes": [[0.02, 3, 0.16], [0.19, 7, 0.14], [0.36, 4, 0.08], [0.66, 5, 0.1], [RIFT["stab"], 20, 0.34], [1.10, 6, 0.12]]}
