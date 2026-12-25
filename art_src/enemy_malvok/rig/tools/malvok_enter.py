"""How Malvok comes into a fight (rig clip "enter", UnitEntrance): the door he became stands up out of the floor; his cleaver comes through it from behind, he steps over the two halves, the broken
iron goes home into his body and he howls, not to be answered. The door and its iron are one sheet (fx/enter.py: its times are DOOR below); the clip only holds him. Times on the blow's clock, 0 = the
cleaver has gone through the door into the floor, HIT s after the start."""
import malvok_walk as mw
from malvok_attacks import HEAD_OVER, blade

HIT, SECS = 0.64, 1.6
DOOR = {"up": 0.36, "split": HIT - 0.07, "burst": HIT - 0.01, "home": 0.98, "in": 1.14}      # s from the start: it stands; the edge shows; it bursts; the iron turns back; the last piece is in him
BACK = 40.0                                                                                # rig px behind his place while the door is shut


def enter(rig, c: dict) -> dict:
    still = lambda t: 0.0
    still.far = 0.0
    def off(p: dict, k: float) -> dict: x, y, r = p.get("pel", (0, 0, 0)); return dict(p, pel=(x + k, y, r))
    over = dict(c["over"]); hit = off(c["hit"], 22); sink = off(c["sink"], 22); jerk = off(c["jerk"], 18)
    step = {"pel": (12, 2, 2), "tor": 10, "head": -6, "jaw": -14, "fw": (-4, -12), "bw": 10, "ab": (-24, -12, -4), "cape": -18, "loin": 12, "tail": (-14, -10, -8)}
    trod = {"pel": (-10, 26, 7), "tor": 16, "head": -6, "jaw": -12, "fw": (2, 0), "bw": -2, "ab": (10, 8, 2), "cape": 14, "loin": -8, "tail": (-6, -2, 2), "sp": 6}
    struck = {"pel": (2, 12, -3), "tor": -6, "head": -10, "jaw": -20, "fw": (6, -8), "bw": 6, "ab": (-24, -16, -8), "cape": -6, "loin": 4, "tail": (-14, -8, -4), "sp": -8}      # the iron comes home: it opens his chest
    howl = {"pel": (4, 6, -4), "tor": -9, "head": -22, "jaw": -42, "fw": (8, -12), "bw": 12, "ab": (-48, -30, -14), "cape": -24, "loin": -8, "tail": (-24, -14, -10), "sp": -12}
    def shiver(i: int) -> dict:
        w = 1 if i % 2 else -1
        return dict(howl, pel=(4 - 1.5 * w, 6 + w, -4), tor=-9 + 0.8 * w, head=-22 - 2.5 * w, jaw=-42 + 3 * w, cape=-24 - 6 * w, loin=-8 + 4 * w, tail=(-24 - 2 * w, -14 + 2 * w, -10 + 4 * w))
    keys = [(-HIT, off(c["high"], BACK)), (-0.2, off(dict(c["creep"], jaw=-26), BACK), "s"), (-0.12, off(dict(c["dip"], jaw=-30), BACK), "s"), (-0.05, off(over, 30), "i"), (0.0, hit, "l"), (0.08, sink, "o"), (0.15, jerk, "s"),
            (0.23, step, "o"), (0.32, trod, "i"), (0.38, dict(trod, pel=(-8, 20, 5), tor=12), "s"), (0.44, struck, "o"), (0.50, dict(struck, pel=(6, 16, -4), tor=-10, head=-4), "s"), (0.57, howl, "o")]
    keys += [(0.57 + 0.05 * (i + 1), shiver(i), "s") for i in range(5)] + [(0.96, {}, "s")]
    front = [(-9, 0.17, BACK, 0), (0.31, 9, 0, 0)]; back = [(-9, 0.30, BACK, 0), (0.42, 9, 0, 0)]
    t1 = SECS - HIT
    fx = {"eyes": [[0.0, 1.0, "s"], [0.9, 0.7, "s"], [1.12, 1.0, "s"], [1.4, 1.0, "s"], [SECS, 0.0, "s"]], "spines": mw.pulses(-HIT, t1, (DOOR["home"] - HIT + 0.05, 0.86))}
    clip = mw.walk_clip(rig, "enter", keys, front, back, still, fx, lift=40.0, extra={"z": HEAD_OVER})
    for tr in clip["tracks"]:                   # a joint that ends a whole turn away from the idle would spin back through it: the same picture, counted from 0
        if not tr.get("part") or not tr.get("keys"): continue
        turn = round(tr["keys"][-1][3] / 360.0) * 360
        for k in tr["keys"]: k[3] = round(k[3] - turn, 2)
    return clip


META = {"path": [[0.0, 0, 0]], "hidden": round(HIT - 0.11, 3), "shakes": [[0.0, 3, 0.3], [0.35, 5, 0.08], [HIT, 14, 0.24], [HIT + 0.32, 6, 0.1], [1.22, 6, 0.26]]}
