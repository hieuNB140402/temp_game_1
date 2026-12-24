"""Two Halves (twin form): he takes hold of the seam in his own chest and tears himself apart. The gold half stays on the hero's right, the silver half goes round behind the hero to his
left; they strike in turn (silver dodge only, gold parry only), the last two blows carry each half through the hero, so that their open sides face each other with him between, and
they slam shut on him. Clips atk_halves_n (the gold half, or all of him) and atk_halves_n_s (the silver half); RigHalves.gd shows them. Clock of KEYS: s from the start of the attack.
XG / XS: where the halves are (px from the hero's place; 561.6 = his own)."""
from syzareth_solve import at, clip

HOME = 561.6
IMPACT = {1: 1.75, 2: 2.30, 3: 2.80, 4: 3.35, 5: 4.50}
SPAN = {1: (0.0, 1.98), 2: (1.98, 2.52), 3: (2.52, 3.05), 4: (3.05, 3.78), 5: (3.78, 5.60)}
RIP = 0.82
LEGS = {"lf": (-34, 0, 0), "rf": (42, 0, 0)}
CLUTCH = dict({"pel": (4, 26, 2), "bel": -12, "tor": -20, "head": 22, "jaw": -6, "al": (46, -128, -30), "ar": (46, -128, -30), "wing": -30, "wt": -20}, **LEGS)
OPEN = dict({"pel": (0, -2, 0), "bel": 9, "tor": 16, "head": -20, "jaw": -38, "al": (112, 6, 0), "ar": (112, 6, 0), "wing": 44, "wm": 10, "wt": 24}, **LEGS)
G = lambda **k: dict({"ty": 34, "pel": (0, 0, 0), "tor": -4, "head": 4, "jaw": -14, "al": (58, -34, -10), "ar": (0, 0, 0), "wing": 16, "lf": (26, -2, 34), "rf": (0, -30, 0)}, **k)
S = lambda **k: dict({"ty": 34, "pel": (0, 0, 0), "tor": 4, "head": -4, "jaw": -14, "ar": (58, -34, -10), "al": (0, 0, 0), "wing": 16, "rf": (-26, -2, -34), "lf": (0, -30, 0), "tail": (10, 14, 18, 0)}, **k)
G_UP = G(ty=62, tor=18, bel=8, head=-10, jaw=-26, al=(166, 22, 10), wing=50, wm=10, wt=24, lf=(44, 6, 44))
G_DOWN = G(ty=20, pel=(-10, 20, -8), tor=-30, bel=-14, head=20, jaw=-38, al=(52, -8, 0), wing=-14, wt=-20, lf=(60, -20, 54))
G_BACK = G(ty=44, pel=(0, 0, 10), tor=18, bel=8, head=-12, jaw=-22, al=(20, -96, -30), wing=-10, wt=-20, lf=(-6, 6, 20))
G_FLY = G(ty=12, pel=(0, 14, -20), tor=-22, bel=-10, head=28, jaw=-40, al=(108, 6, 10), wing=36, wm=14, wt=22, lf=(110, -36, 70))
G_FACE = G(ty=40, tor=8, bel=4, head=0, jaw=-30, al=(30, -70, -20), wing=52, wt=20, lf=(10, 4, 30))
S_LOW = S(ty=20, pel=(0, 14, -8), tor=-20, bel=-8, head=10, jaw=-22, ar=(-6, -70, -20), wing=44, wm=8, wt=18, rf=(-54, -4, -44))
S_RISE = S(ty=26, pel=(6, 0, 10), tor=24, bel=10, head=-14, jaw=-38, ar=(136, 18, 10), wing=2, wt=-14, rf=(-60, -14, -50))
S_BACK = S(ty=44, pel=(0, 0, -10), tor=-18, bel=-8, head=12, jaw=-22, ar=(20, -96, -30), wing=-10, wt=-20, rf=(6, 6, -20))
S_FLY = S(ty=12, pel=(0, 14, 20), tor=22, bel=10, head=-10, jaw=-40, ar=(108, 6, 10), wing=36, wm=14, wt=22, rf=(-110, -36, -70), tail=(30, 24, 18, 0))
S_FACE = S(ty=40, tor=-8, bel=-4, head=0, jaw=-30, ar=(30, -70, -20), wing=52, wt=20, rf=(-10, 4, -30))
SHUT = {"ty": 8, "pel": (0, 26, 0), "bel": -8, "tor": -12, "head": 12, "jaw": -40, "al": (30, -70, -10), "ar": (30, -70, -10), "wing": -46, "wm": -10, "wt": -30, "lf": (-20, 0, 0), "rf": (28, 0, 0)}
BURST = {"ty": 20, "pel": (0, -4, 0), "bel": 8, "tor": 14, "head": -18, "jaw": -40, "al": (96, 10, 0), "ar": (96, 10, 0), "wing": 48, "wm": 12, "wt": 26, "lf": (-10, 6, 10), "rf": (16, 6, -10)}
AWAY = {"ty": 46, "pel": (0, 0, 12), "bel": 8, "tor": 12, "head": -6, "jaw": -16, "al": (60, -20, 0), "ar": (50, -20, 0), "wing": 30, "wt": 14, "lf": (30, 10, 26), "rf": (54, 0, 20)}
GOLD = [(0.0, {}), (0.36, CLUTCH), (0.72, dict(CLUTCH, tor=-24, pel=(4, 34, 2)), "l"), (RIP, OPEN, "i"), (0.94, dict(OPEN, tor=22), "o"), (1.24, G()), (1.98, G(tor=-6, ty=40)), (2.20, G_UP), (2.23, dict(G_UP, tor=21), "l"), (2.30, G_DOWN, "i"),
        (2.40, dict(G_DOWN, tor=-34), "o"), (2.52, G_DOWN, "l"), (2.84, G(ty=48)), (3.16, G_BACK), (3.24, dict(G_BACK, tor=22), "l"), (3.35, G_FLY, "i"), (3.45, dict(G_FLY, al=(60, -10, 0), tor=-28), "o"), (3.78, G_FACE), (4.22, dict(G_FACE, tor=13), "l"),
        (4.38, dict(G_FACE, tor=20, al=(70, -30, 0), wing=62)), (4.50, SHUT, "i"), (4.60, dict(SHUT, pel=(0, 32, 0)), "o"), (4.74, SHUT, "l"), (4.88, BURST, "o"), (5.10, AWAY), (5.42, dict(CLUTCH, al=(20, 0, 0), ar=(20, 0, 0), tor=-10, head=8, wing=6, wt=0, bel=-4)), (5.60, {})]
SILVER = [(0.0, {}), (RIP, OPEN), (0.94, S_FLY, "o"), (1.30, S(ty=52)), (1.56, S_LOW), (1.65, dict(S_LOW, tor=-24), "l"), (1.75, S_RISE, "i"), (1.85, dict(S_RISE, tor=28), "o"), (1.98, S_RISE, "l"), (2.30, S(ty=46)), (2.60, S_BACK), (2.69, dict(S_BACK, tor=-22), "l"),
          (2.80, S_FLY, "i"), (2.90, dict(S_FLY, ar=(60, -10, 0), tor=28), "o"), (3.25, S_FACE), (4.22, dict(S_FACE, tor=-13), "l"), (4.38, dict(S_FACE, tor=-20, ar=(70, -30, 0), wing=62)), (4.50, SHUT, "i"), (5.60, SHUT)]
XG = [(0.0, HOME), (RIP, HOME), (1.12, 372, "o"), (1.98, 330), (2.20, 356), (2.30, 178, "i"), (2.40, 160, "o"), (2.52, 170), (2.84, 380), (3.16, 420), (3.24, 428), (3.35, 60, "i"), (3.45, -96, "o"), (3.78, -132), (4.22, -140), (4.38, -166), (4.50, 6, "i"), (4.74, 6), (5.10, 360, "o"), (5.42, HOME), (5.60, HOME)]
XS = [(0.0, HOME), (RIP, HOME), (1.24, -205, "s"), (1.56, -222), (1.65, -228), (1.75, -150, "i"), (1.85, -128, "o"), (1.98, -140), (2.30, -214), (2.60, -226), (2.69, -232), (2.80, -40, "i"), (2.90, 150, "o"), (3.25, 176), (4.22, 150), (4.38, 178), (4.50, 6, "i"), (5.60, 6)]
CUT = [(0.0, 0.0), (0.40, 0.0), (0.80, 0.42, "i"), (RIP, 1.0), (4.49, 1.0), (4.51, 0.0), (5.6, 0.0)]


def _part(keys: list, a: float, b: float) -> list:
    """The keys between a and b, with the state at both ends (an ease cut in two would jump: the ends are baked close)."""
    K = [(k[0], k[1], k[2] if len(k) > 2 else "s") for k in keys]; out = [(a, at(K, a), "l")]; t = a
    while t < b - 1e-6: t = min(b, t + 1 / 30); out.append((t, at(K, t), "l"))
    return [(round(x - a, 3), s, e) for x, s, e in out]


def _line(keys: list, a: float, b: float) -> list:
    from syzareth_pose import ease
    K = [(k[0], k[1], k[2] if len(k) > 2 else "s") for k in keys]
    def v(t):
        if t <= K[0][0]: return K[0][1]
        for (t0, x0, _), (t1, x1, e) in zip(K, K[1:]):
            if t <= t1: return x0 + (x1 - x0) * ease((t - t0) / (t1 - t0), e)
        return K[-1][1]
    ts = sorted({a, b, *[a + i / 60 for i in range(int((b - a) * 60) + 1)]}); return [[round(t - a, 4), round(v(t), 3), "l"] for t in ts]


def build(rig, warn: list) -> dict:
    out = {}      # "dark" goes while he is apart: the air round the halves would lie over the hero
    for n, (a, b) in SPAN.items():
        b += 0.0 if n == 5 else 0.12      # the next clip takes over before this one ends, or he would stand whole for a picture
        k = lambda *p: [[round(t, 3), v, "s"] for t, v in p]; d = b - a; hit = round(IMPACT[n] - a, 3); fx = {"eyes": k((0, 0.0), (0.3, 1.0), (d, 1.0)) if n == 1 else (k((0, 1.0), (1.2, 1.0), (d, 0.0)) if n == 5 else k((0, 1.0), (d, 1.0))), "dark": k((0, 1.0), (RIP, 1.0), (1.1, 0.1), (d, 0.1)) if n == 1 else (k((0, 0.1), (0.9, 0.1), (d, 1.0)) if n == 5 else k((0, 0.1), (d, 0.1))), "aloft": k((0, 0.0), (d, 0.0))}
        out["atk_halves_%d" % n] = clip(rig, _part(GOLD, a, b), fx, warn=None, hit=hit, steady=True, blend=0.1 if n == 1 else 0.0, halves={"gold": _line(XG, a, b), "silver": _line(XS, a, b), "cut": _line(CUT, a, b), "strikes": {1: "silver", 2: "gold", 3: "silver", 4: "gold", 5: "both"}[n], **({"under": [0.0, 1.24]} if n == 1 else {})})
        out["atk_halves_%d_s" % n] = clip(rig, _part(SILVER, a, b), fx, warn=None)
    return out


META = {}
