"""Syzygy (twin form, what he opens it with; the last of the seven): he reaches up, takes hold of the light and pulls it down, and the arena goes out piece by piece, one with every
blow. He is only a black shape with burning eyes, ring and flames ("veil"). Six blows come out of the dark, each a vast likeness of him of which nothing shows but the lit rim
(fx/eclipse.py): from the right, from behind, from above, out of the floor, from the right again, from both sides. Then he swallows himself ("depth"). Silence. An eye half the sky wide
opens, finds the hero, and what it looks at is no more. Clock: s from the start of the attack."""
from syzareth_halves import _part
from syzareth_solve import clip

IMPACT = {1: 1.90, 2: 2.50, 3: 3.00, 4: 3.42, 5: 3.76, 6: 4.10, 7: 6.30}
SPAN = {1: (0.0, 2.08), 2: (2.08, 2.66), 3: (2.66, 3.14), 4: (3.14, 3.54), 5: (3.54, 3.89), 6: (3.89, 4.50), 7: (4.50, 8.0)}
PULL = 1.02          # he drags the light down: the first piece goes out
GONE = 5.02          # he has swallowed himself
AIR = {"lf": (4, 6, -28), "rf": (10, 10, -24)}
F = lambda **k: dict(dict(AIR, ty=46, pel=(0, 0, 0), jaw=-24), **k)
FOLD = F(ty=16, pel=(4, 10, 2), bel=-8, tor=-14, head=20, jaw=-6, al=(38, -110, -24), ar=(38, -110, -24), wing=-24, wt=-18)
REACH = F(ty=70, bel=11, tor=19, head=-26, jaw=-36, al=(168, 10, 20), ar=(168, 10, 20), wing=52, wm=12, wt=26, tail=(-6, -10, -14, 10))
DRAG = F(ty=20, pel=(-4, 20, -4), bel=-14, tor=-28, head=26, jaw=-40, al=(34, -26, -20), ar=(34, -26, -20), wing=-22, wm=-8, wt=-26, tail=(16, 20, 24, 0))
LOOM = F(bel=2, tor=3, head=8, jaw=-20, al=(70, 6, 6), ar=(70, 6, 6), wing=32, wm=8, wt=18)
UP_L = F(ty=54, bel=8, tor=16, head=-8, jaw=-22, al=(162, 18, 8), ar=(74, 0, 0), shl=-10, wing=40, wl=10, wt=22)
CUT_L = F(ty=34, pel=(-10, 10, -6), bel=-12, tor=-24, head=16, jaw=-40, al=(46, -14, 0), ar=(96, 14, 0), shl=-16, wing=-4, wt=-14)
LOW_R = F(ty=36, pel=(-8, 8, -5), bel=-10, tor=-22, head=14, jaw=-20, al=(60, 0, 0), ar=(4, -64, -16), wing=8, wr=-20)
CUT_R = F(ty=58, pel=(8, 0, 6), bel=8, tor=16, head=-12, jaw=-40, al=(48, -10, 0), ar=(152, 20, 8), shr=-14, wing=30, wr=18, wt=16)
HIGH = F(ty=68, bel=10, tor=19, head=-16, jaw=-26, al=(164, 14, 8), ar=(164, 14, 8), wing=54, wm=12, wt=28)
FALL = F(ty=26, pel=(-4, 18, -4), bel=-14, tor=-28, head=24, jaw=-40, al=(38, -12, 0), ar=(38, -12, 0), wing=-24, wm=-8, wt=-26)
RISE = F(ty=64, bel=9, tor=16, head=-20, jaw=-40, al=(150, 22, 10), ar=(150, 22, 10), wing=46, wm=12, wt=26)
CROSS_L = F(ty=44, pel=(-8, 6, -5), bel=-10, tor=-22, head=12, jaw=-40, al=(84, -70, -10), ar=(110, 16, 0), shl=-20, wing=8, wl=-16)
WIDE6 = F(ty=56, bel=11, tor=20, head=-14, jaw=-28, al=(120, 26, 8), ar=(120, 26, 8), wing=54, wm=14, wt=28)
CLAP = F(ty=36, pel=(-6, 14, -4), bel=-12, tor=-24, head=18, jaw=-40, al=(64, -104, 0), ar=(64, -104, 0), wing=-30, wm=-8, wt=-24)
OPEN = F(ty=60, bel=9, tor=15, head=-20, jaw=-34, al=(104, 14, 10), ar=(104, 14, 10), wing=48, wm=12, wt=26, core=1.5)
SHUT = F(ty=40, bel=-15, tor=-28, head=30, jaw=-4, al=(30, -134, -30), ar=(30, -134, -30), wing=-50, wm=-20, wt=-46, core=0.5, tail=(24, 30, 34, 0))
BACK = {"pel": (0, 60, -3), "bel": -11, "tor": -21, "head": 22, "jaw": -10, "al": (18, -24, 0), "ar": (18, -24, 0), "wing": -8, "wt": -12, "lf": (-44, 0, 0), "rf": (54, 0, 0)}
KEYS = [(0.0, {}), (0.36, FOLD), (0.80, REACH, "o"), (0.92, dict(REACH, tor=22, ty=74), "l"), (PULL + 0.06, DRAG, "i"), (1.18, dict(DRAG, tor=-32), "o"), (1.52, LOOM), (1.78, UP_L), (1.82, dict(UP_L, tor=19), "l"), (1.90, CUT_L, "i"), (1.99, dict(CUT_L, tor=-28), "o"), (2.08, CUT_L, "l"),
        (2.36, LOW_R), (2.42, dict(LOW_R, tor=-25), "l"), (2.50, CUT_R, "i"), (2.59, dict(CUT_R, tor=20), "o"), (2.66, CUT_R, "l"), (2.88, HIGH), (2.93, dict(HIGH, tor=22), "l"), (3.00, FALL, "i"), (3.08, dict(FALL, tor=-32), "o"), (3.14, FALL, "l"), (3.34, dict(FALL, ty=20)), (3.42, RISE, "i"), (3.49, dict(RISE, tor=20), "o"), (3.54, RISE, "l"),
        (3.68, UP_L), (3.76, CROSS_L, "i"), (3.83, dict(CROSS_L, tor=-26), "o"), (3.89, CROSS_L, "l"), (4.01, WIDE6), (4.10, CLAP, "i"), (4.18, dict(CLAP, tor=-28), "o"), (4.34, CLAP, "l"), (4.66, OPEN), (4.78, dict(OPEN, tor=18), "l"), (4.92, SHUT, "i"), (GONE + 0.1, SHUT, "l"), (6.86, BACK), (7.30, dict(BACK, tor=-24), "l"), (7.80, {}), (8.0, {})]


def build(rig, warn: list) -> dict:
    out = {}
    def line(ks, a, b):
        v = lambda t: next((y0 + (y1 - y0) * (t - t0) / (t1 - t0) for (t0, y0), (t1, y1) in zip(ks, ks[1:]) if t0 <= t <= t1), ks[-1][1] if t > ks[-1][0] else ks[0][1])
        return [[round(t - a, 3), round(v(t), 3), "l"] for t in sorted({a, b, *[k[0] for k in ks if a < k[0] < b]})]
    for n, (a, b) in SPAN.items():
        b += 0.0 if n == 7 else 0.12
        fx = {"eyes": line([(0.0, 0.0), (0.3, 1.0), (7.4, 1.0), (7.9, 0.0)], a, b), "veil": line([(0.0, 0.0), (PULL, 0.0), (1.45, 1.0), (6.62, 1.0), (7.1, 0.0)], a, b), "depth": line([(0.0, 0.0), (4.90, 0.0), (GONE + 0.1, 1.0), (6.80, 1.0), (7.05, 0.0)], a, b),
              "dark": line([(0.0, 1.0), (PULL, 1.0), (1.4, 0.0), (7.0, 0.0), (7.8, 1.0)], a, b), "aloft": line([(0.0, 0.0), (4.86, 0.0), (5.0, 1.0), (6.80, 1.0), (7.1, 0.0)], a, b)}
        out["atk_syzygy_%d" % n] = clip(rig, _part(KEYS, a, b), fx, warn=None, hit=round(IMPACT[n] - a, 3), steady=True)
    return out


META = {}
