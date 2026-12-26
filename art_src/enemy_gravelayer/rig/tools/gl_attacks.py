"""The Gravelayer's attacks. Times in the tables are seconds from the blow. He is slow to begin and hard to stop: every blow is lifted where all can see it, held, and dropped with his whole weight.
He does not walk: he throws himself across (`leap`), while WAY (written into enemies.json by fx/wire.py) carries him."""
import math

import gl_pose as gp
from gl_pose import clip

PX = 4.96                       # screen px an art px
GAP = 561.6                     # from the hero to his place


def _p(a: dict, **b) -> dict:
    o = dict(a)
    for k, v in b.items(): o[k] = v if k in gp.FLAGS or k in ("wl", "wr") else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def leap(keys: list, up: float, down: float, high: float, fps: int = 60) -> list:
    """The keys sampled finely, the whole figure thrown `high` art px up between `up` and `down` (s); the game carries it across meanwhile (LEAP in the hit's `march`)."""
    out = []
    for i in range(int(round((keys[-1][0] - keys[0][0]) * fps)) + 1):
        t = min(keys[-1][0], keys[0][0] + i / fps); s = gp.sample(keys, t); u = (t - up) / (down - up); y = high * 4 * u * (1 - u) if 0 < u < 1 else 0.0
        for k in ("hip", "lf", "rf"): s[k] = (s[k][0], s[k][1] - y, s[k][2])
        for k, w in (("al", "wl"), ("ar", "wr")): s[k] = (s[k][0], s[k][1] - y * s[w], s[k][2])
        out.append((t, s, "l"))
    return out


def HOP(end: dict) -> dict:
    """pushed off the floor with both feet: he springs back to his place while the game carries him there"""
    return _p(end, hip=(1.0, -6.5, 3), tor=2, head=-3, al=(-5.0, -6.0, 14), ar=(5.0, -7.0, -14), lf=(-2, -8.0, 10), rf=(2, -7.0, 6), el=-1, er=-1)


def blow(r, keys: list, hit: float, fx: dict = None, **extra) -> dict:
    ks = [(round(k[0] + hit, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys]; return clip(r, ks, ks[-1][0], False, fx or {}, hit=hit, **extra)


# ---- 1. Lay to Rest: he sinks, throws himself across and comes down in front of the hero with all his weight; there the fists go up, the names light, a breath; then a stamp forward and both come down ----
REACH_1 = 268
UP_1, DOWN_1 = -1.36, -0.96
WAY_1 = [[UP_1, 0.0], [DOWN_1, 1.0]]


def rest(r, S: dict) -> dict:
    sink = {"hip": (1.5, 7.5, 0), "tor": -9, "hd": (-0.8, 1.6, 0), "head": -4, "al": (3.0, -2.0, -18), "ar": (5.0, -2.0, -22), "pl": 3, "pr": -2, "hot": 0}
    fly = {"hip": (-1.0, -1.0, -4), "tor": -3, "hd": (-0.5, 0, 0), "head": -4, "al": (-4.0, -14.0, 30), "ar": (8.0, -16.0, -52), "lf": (-1, -5.0, 16), "rf": (3, -4.0, 24), "pl": 6, "pr": -6, "hot": 0}
    reach = {"hip": (0.0, 0.5, 2), "tor": 3, "hd": (0, 0, 0), "head": -6, "al": (-1.0, -9.0, 14), "ar": (10.0, -12.0, -46), "lf": (-5, -0.5, -8), "rf": (4, -0.5, -4), "pl": 4, "pr": -4, "hot": 0}
    land = {"hip": (0.0, 9.0, -2), "tor": -12, "hd": (-1, 2.4, 0), "head": -5, "al": (0.0, -1.0, 4), "ar": (6.0, 2.0, -18), "lf": (-5, 0, 0), "rf": (4, 0, 0), "pl": -4, "pr": 4, "hot": 1}
    up = {"hip": (1.5, 1.8, 2), "tor": 6, "hd": (0.5, -0.4, 0), "head": -2, "al": (7.5, -48.0, 166), "el": -1, "ar": (-9.0, -52.0, -168), "er": -1, "lf": (-5, 0, 0), "rf": (4, 0, 0), "pl": 16, "pr": -14, "hot": 1}
    held = _p(up, hip=(1.2, 1.2, 1), tor=4, head=3, al=(1.5, -1.5, 6), ar=(2.0, -1.0, -6), hot=2)
    hit = {"hip": (-15.0, 7.0, -8), "tor": -26, "hd": (-1.5, 2.0, 0), "head": 18, "wl": 1, "al": (-28.0, -9.0, 66), "el": -1, "wr": 1, "ar": (-57.0, -10.0, -298), "er": -1, "lf": (-23.0, 0, 0), "rf": (-9.0, 0, 6), "pl": 6, "pr": -10, "hot": 2}
    sunk = _p(hit, hip=(-1.0, 6.0, -1), tor=-9, head=2, al=(2.0, 26.0, -40), ar=(-2.0, 24.0, -40), hot=2)
    deep = _p(sunk, hip=(0, 0.8, 0), tor=-2, head=-6, hot=1)
    end = dict(S, ar=(S["ar"][0], S["ar"][1], -360.0)); near = _p(end, ar=(0, 2.0, 0), al=(0, 2.0, 0), el=-1, er=-1)          # the elbows change sides where the arms hang straight
    k = [(-1.6, S), (UP_1 - 0.05, sink, "s"), (UP_1, _p(sink, hip=(0, -2, 0), tor=3), "q"), (-1.24, fly, "o"), (DOWN_1 - 0.04, reach, "s"), (DOWN_1 + 0.05, land, "o"), (-0.8, _p(land, hip=(0, 0.8, 0), head=-3), "s"), (-0.56, up, "s"), (-0.42, held, "s"),
         (-0.16, _p(held, tor=1, hip=(0.4, 0.5, 0)), "l"), (0.0, hit, "i"), (0.05, sunk, "l"), (0.14, deep, "o"), (0.21, _p(deep, hip=(1, 1.0, 0), hot=1), "s"), (0.31, HOP(end), "s"), (0.4, _p(HOP(end), hip=(0, 1.0, 0)), "l"),
         (0.48, _p(near, hip=(0, 4.5, 0), tor=-5, head=-5, al=(-1, 3, 4), ar=(1, 3, -4)), "q"), (0.62, _p(near, hip=(0, 3.6, 0), tor=-3, head=-3), "s"), (0.86, near, "s"), (1.0, end, "s")]
    return blow(r, leap(k, UP_1, DOWN_1, 24), 1.6)


# ---- 2. Tamp the Earth: a low leap; one fist up and down, and it stays there; then he turns his whole back into it, comes off the floor and drives the other one in, as one beats a grave flat ----
REACH_2 = 262
UP_2, DOWN_2 = -1.2, -0.86
WAY_2 = [[UP_2, 0.0], [DOWN_2, 1.0]]
JOIN_2, LEAD_2 = 0.14, 0.62     # the second clip takes over so long after the first blow, and its own blow falls LEAD_2 later


def tamp_poses(S: dict) -> tuple:
    down = {"hip": (-12.0, 11.0, -7), "tor": -31, "hd": (-1.5, 2.6, 0), "head": 16, "wl": 1, "al": (6.0, 2.0, -20), "wr": 1, "ar": (-56.0, 12.0, -318), "er": -1, "lf": (-15.0, 0, 0), "rf": (-1.0, 0, 5), "pl": 4, "pr": -10, "hot": 1}
    return down, _p(down, hip=(0, 0.8, 0), tor=-2, head=-5)


def tamp_1(r, S: dict) -> dict:
    sink = {"hip": (1.5, 7.0, 0), "tor": -9, "hd": (-0.8, 1.6, 0), "head": -4, "al": (3.0, -2.0, -18), "ar": (6.0, -3.0, -26), "hot": 0}
    fly = {"hip": (-1.0, -1.0, -5), "tor": -4, "head": -4, "al": (-2.0, -9.0, 20), "ar": (10.0, -22.0, -70), "lf": (-2, -5.0, 16), "rf": (3, -4.0, 24), "pr": -8, "hot": 0}
    land = {"hip": (0.0, 8.0, -1), "tor": -8, "hd": (-1, 2.0, 0), "head": -5, "al": (0.0, 0.0, 6), "ar": (13.0, -24.0, -84), "lf": (-3, 0, 0), "rf": (2, 0, 0), "pr": -10, "hot": 1}
    up = {"hip": (2.0, 5.0, 2), "tor": 7, "hd": (0.5, 0.6, 0), "head": -6, "al": (-3.0, -4.0, 14), "ar": (-6.0, -53.0, -164), "er": -1, "lf": (-3, 0, 0), "rf": (2, 0, 0), "pl": 0, "pr": -16, "hot": 1}
    held = _p(up, hip=(1.0, 0.8, 1), tor=4, head=-2, ar=(2.5, -0.5, -8), hot=2); down, deep = tamp_poses(S)
    hit = _p(down, hip=(0, -4.5, 0), tor=6, ar=(0.0, -20.0, 20), hot=2)
    k = [(-1.42, S), (UP_2 - 0.05, sink, "s"), (UP_2, _p(sink, hip=(0, -2, 0), tor=3), "q"), (-1.08, fly, "o"), (DOWN_2 - 0.03, _p(fly, hip=(0, 1.5, 3), lf=(-4, 4.5, -20), rf=(1, 3.5, -26)), "s"), (DOWN_2 + 0.05, land, "o"), (-0.72, _p(land, hip=(0, 0.6, 0)), "s"),
         (-0.48, up, "s"), (-0.36, held, "s"), (-0.14, _p(held, tor=1, hip=(0.4, 0.4, 0)), "l"), (0.0, hit, "i"), (0.05, down, "l"), (JOIN_2, deep, "o"), (0.9, deep, "s")]
    return blow(r, leap(k, UP_2, DOWN_2, 17), 1.42)


def tamp_2(r, S: dict) -> dict:
    _, deep = tamp_poses(S)
    turn = {"hip": (-8.0, 7.0, 0), "tor": -4, "hd": (0.0, 1.0, 0), "head": -6, "wl": 0.4, "al": (-6.0, -26.0, 84), "el": -1, "wr": 0.6, "ar": (-26.0, -2.0, -330), "er": -1, "lf": (-15.0, 0, 0), "rf": (-1.0, 0, 0), "pl": 8, "pr": -4, "hot": 1}
    up = {"hip": (-5.5, 5.5, 3), "tor": 10, "hd": (0.5, 0.0, 0), "head": -10, "al": (9.0, -48.0, 168), "el": -1, "ar": (-4.0, -4.0, -346), "er": -1, "lf": (-14.0, 0, 0), "rf": (-1.0, 0, 0), "pl": 17, "pr": 0, "hot": 1}
    held = _p(up, hip=(1.2, 0.8, 1), tor=4, head=-1, al=(2.0, -1.0, 6), hot=2); off = _p(held, hip=(-2.0, -1.0, 0), tor=-2, lf=(-2, -8, 6))
    hit = {"hip": (-14.0, 6.0, -8), "tor": -24, "hd": (-1.5, 2.0, 0), "head": 14, "wl": 1, "al": (-27.0, -9.0, 60), "el": -1, "wr": 1, "ar": (-14.0, 0.0, -345), "er": -1, "lf": (-19.0, 0, 0), "rf": (-3.0, 0, 6), "pl": 6, "pr": -6, "hot": 2}
    down = _p(hit, hip=(-1.0, 6.0, 0), tor=-10, head=-2, al=(-1.0, 26.0, -44)); low = _p(down, hip=(0, 0.8, 0), tor=-2, head=-5, hot=1); end = dict(S, ar=(S["ar"][0], S["ar"][1], -360.0)); near = _p(end, ar=(0, 2.0, 0), al=(0, 2.0, 0), el=-1, er=-1)
    k = [(-LEAD_2, deep), (-0.44, turn, "s"), (-0.28, up, "s"), (-0.21, held, "o"), (-0.12, off, "o"), (0.0, hit, "i"), (0.05, down, "l"), (0.14, low, "o"), (0.21, _p(low, hip=(1, 1.0, 0), hot=1), "s"), (0.31, HOP(end), "s"), (0.4, _p(HOP(end), hip=(0, 1.0, 0)), "l"),
         (0.48, _p(near, hip=(0, 4.5, 0), tor=-5, head=-5, al=(-1, 3, 4), ar=(1, 3, -4)), "q"), (0.62, _p(near, hip=(0, 3.6, 0), tor=-3, head=-3), "s"), (0.86, near, "s"), (1.0, end, "s")]
    return blow(r, k, LEAD_2)


# ---- 3. Headstone: he stays where he is, drives both fists into the floor, drags a headstone out of it, heaves it over his head, sags under it, and throws it with his whole body ----
HIT_3, OUT_3, FREE_3 = 1.75, -1.4, -0.42      # the blow in the clip; the fists strike the floor; the stone leaves his hands (s from the blow)


def stone_way(t: float) -> tuple:
    """Where the headstone lies between his two fists at t (s from the blow): (dx, dy) off their middle and its turn."""
    K = [(OUT_3, 0.0, 20.0, 0.0), (-1.06, 0.0, 10.0, -4.0), (-0.86, -1.0, -3.0, -62.0), (-0.74, -1.0, -6.0, -90.0), (-0.5, -0.5, -6.0, -84.0), (FREE_3, -2.0, -4.0, -112.0)]
    for a, b in zip(K, K[1:]):
        if t <= b[0]: u = max(0.0, (t - a[0]) / (b[0] - a[0])); u = u * u * (3 - 2 * u); return tuple(p + (q - p) * u for p, q in zip(a[1:], b[1:]))
    return K[-1][1:]


def stone(r, S: dict) -> dict:
    lift = {"hip": (1.0, 2.0, 1), "tor": 6, "head": -4, "al": (-1.0, -16.0, 30), "ar": (-6.0, -18.0, -40), "lf": (-3, 0, 0), "rf": (2, 0, 0), "hot": 0}
    dig = {"hip": (-5.0, 13.0, -4), "tor": -22, "hd": (-1.0, 2.4, 0), "head": 8, "wl": 1, "al": (-5.0, 24.0, -8), "wr": 1, "ar": (-37.0, 23.0, 40), "er": -1, "lf": (-6, 0, 0), "rf": (3, 0, 0), "pr": -6, "hot": 1}
    pull = _p(dig, hip=(1.0, -1.0, 1), tor=3, head=-4, al=(-0.5, -4.0, 2), ar=(0.5, -4.0, -2)); tear = _p(dig, hip=(4.0, -4.5, 3), tor=13, head=-6, al=(1.0, -22.0, 16), ar=(1.0, -22.0, -20))
    up = {"hip": (1.0, 4.0, 1), "tor": 4, "hd": (0.0, 0.8, 0), "head": -4, "wl": 1, "al": (5.0, -47.0, 166), "el": -1, "wr": 1, "ar": (-14.0, -48.0, -168), "er": -1, "lf": (-6, 0, 0), "rf": (3, 0, 0), "pl": 15, "pr": -14, "hot": 1}
    sag = _p(up, hip=(0.5, 3.0, 0), tor=-1, al=(0.5, 4.5, 0), ar=(-0.5, 4.5, 0), hot=2); back = _p(up, hip=(4.0, 2.0, 3), tor=9, head=4, al=(6.0, 2.0, 8), ar=(6.0, 3.0, -8), lf=(0, -4.0, 8), hot=2)
    free = {"hip": (-8.0, 5.0, -4), "tor": -8, "hd": (-0.5, 1.0, 0), "head": 4, "wl": 1, "al": (-17.0, -40.0, 120), "el": -1, "wr": 1, "ar": (-34.0, -42.0, -226), "er": -1, "lf": (-13, 0, 0), "rf": (1, 0, 3), "pl": 10, "pr": -14, "hot": 2}
    after = {"hip": (-12.0, 10.0, -7), "tor": -26, "hd": (-1.0, 2.0, 0), "head": 14, "wl": 1, "al": (-21.0, -2.0, 56), "el": -1, "wr": 1, "ar": (-46.0, 4.0, -304), "er": -1, "lf": (-13, 0, 0), "rf": (1, 0, 6), "pl": 2, "pr": -8, "hot": 1}
    end = dict(S, ar=(S["ar"][0], S["ar"][1], -360.0)); near = _p(end, ar=(0, 2.0, 0), al=(0, 2.0, 0), el=-1, er=-1)
    k = [(-HIT_3, S), (-1.52, lift, "s"), (OUT_3, dig, "i"), (-1.34, _p(dig, hip=(0, 1.0, 0)), "o"), (-1.2, pull, "s"), (-1.06, tear, "q"), (-0.94, _p(tear, hip=(0.5, 0.5, 0), al=(3.0, -8.0, 60), ar=(5.0, -8.0, -60)), "l"), (-0.76, up, "s"), (-0.66, sag, "s"),
         (-0.52, back, "s"), (FREE_3, free, "q"), (-0.32, after, "o"), (0.0, _p(after, hip=(0.5, 0.6, 0), tor=1, head=-6), "s"), (0.3, _p(near, hip=(-1, 4.0, 0), tor=-5, head=-3), "s"), (0.62, near, "s"), (0.8, end, "s")]
    return blow(r, k, HIT_3)


def build(r, S: dict) -> dict: return {"atk_rest_1": rest(r, S), "atk_tamp_1": tamp_1(r, S), "atk_tamp_2": tamp_2(r, S), "atk_stone_1": stone(r, S)}
