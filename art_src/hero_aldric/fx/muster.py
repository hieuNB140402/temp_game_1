"""He walks out of his rank (the entrance, clip "enter"): the fallen of his legion (ash.py) settle out of the ash the wind brings in along the stones, shield beside shield;
the two in the middle part and let him through; they lift their shields with him and strike the floor in the same breath, then break into ash that goes home to his plate.
Origin: his place. muster: everyone behind him. muster_gate: the two who stand before him until they have parted.
Usage: python -I muster.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "rig" / "tools")]
import aldric_enter as E  # noqa: E402
import ash as ASH  # noqa: E402
from cuts3 import Frame, dust, save  # noqa: E402
from phalanx import FAR, GHOST, MID, NEAR, great, spear  # noqa: E402

W, H, OX, GY = 176, 118, 58, 100
SH = (H, W); LEAVE, GONE = E.POUND + 0.05, 0.20                                              # they hold for a breath after the blow
WIND, CHEST = (-6.0, GY - 16.0), (OX + 2.0, GY - 36.0)
sm = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))


def lift(t, late):
    """How high (art px) a shield is off the stones: up with his, down with his."""
    t -= late
    if t < E.POUND - 0.17 or t > E.POUND + 0.10: return 0.0
    if t < E.POUND: return 11.0 * math.sin(math.pi / 2 * min(1.0, (t - E.POUND + 0.17) / 0.10)) * (1 - max(0.0, (t - E.POUND + 0.05) / 0.05) ** 2 if t > E.POUND - 0.05 else 1)
    return 1.6 * math.sin(math.pi * (t - E.POUND) / 0.10)


class Man(ASH.Body):
    """One of the fallen with his great shield and an upright spear. x, foot: where he stands, functions of t."""
    def __init__(self, x, foot, pic, rank, born, seed, late=0.0):
        deep, con = ((0.60, 0.55), (0.30, 0.84), (0.16, 0.96))[rank]; im, on = pic; h, w = on.shape; im = im * 0.72 + ASH.ashen(im) * 0.28; self.x, self.foot = x, foot

        def draw(t):
            fx, fy = x(t), foot(t); u = lift(t, late); man = ASH.still(SH, fx, fy, lambda t: int(t * 9 + seed) % 4, deep, con, kind="guard"); rgb, o = man(t); f = Frame(W, H); spear(f, fx - 9, fy - 4 - u * 0.8, -88.5, 74 if rank else 66, 1.0, GHOST if rank else FAINT)
            f.a[o] = np.concatenate([np.clip(rgb[o], 0, 255).astype(np.uint8), np.full((o.sum(), 1), 255, np.uint8)], 1); x0, y0 = int(round(fx + 6 - w / 2)), int(round(fy - h + 1 - u)); a, b, c, d = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w)
            if c < d: q = on[a - y0:b - y0, c - x0:d - x0]; f.a[a:b, c:d][q] = np.concatenate([im[a - y0:b - y0, c - x0:d - x0][q].astype(np.uint8), np.full((q.sum(), 1), 255, np.uint8)], 1)
            return f.a[..., :3].astype(float), f.a[..., 3] > 0
        x1 = x(E.POUND); super().__init__(SH, draw, (0, foot(0) - 62, W, foot(0)), born, 0.17, LEAVE + 0.004 * abs(x1 - OX) * 0.6, GONE, seed, 4, 3, 0.0, 1)

    def grains(self, src, dst):
        """The ash comes to where he forms, and leaves from where he stood at the end."""
        out = []
        for at, last in ((0.36, 0), (E.POUND - 0.3, 1)): self.mid = at; out += [g for g in super().grains((src[0], self.foot(0) - 14), dst) if g[9] == last]
        return out


FAINT = {k: tuple(int(v * 0.62 + f * 0.38) for v, f in zip(c, (84, 92, 104))) for k, c in GHOST.items()}
GATE = ((-43.0, -59.0), (-20.0, -5.0))                                                        # the two before him: from, to (art px from his place)
PASS = 0.60                                                                                  # they are out of his way: from here on they stand behind him


def gate(): return [Man(lambda t, a=a, b=b: OX + a + (b - a) * sm(t, E.OPEN - 0.05 + 0.02 * k, E.OPEN + 0.13 + 0.02 * k), lambda t: GY - 5.0 + 1.0 * 0, NEARP, 2, 0.04 + 0.03 * k, 50 + k, 0.0) for k, (a, b) in enumerate(GATE)]


NEARP, MIDP, FARP = great(18, 41, NEAR), great(17, 40, MID), great(17, 38, FAR)


def film(men, keep, floor=True, secs=1.98, seed=5):
    r = np.random.default_rng(seed); G = np.array([g for m in men for g in m.grains(WIND, CHEST)], float); pool = ASH.pool(SH, seed, 2, OX + 96, GY - 3, 0.03, LEAVE + 0.16, 80)
    P = [(m.x(E.POUND) + 6 + r.uniform(-8, 8), E.POUND, s * r.uniform(14, 70), r.uniform(0, 8), r.uniform(1.0, 2.6)) for m in men for s in (-1, 1) for _ in range(4)]; out = []
    for i in range(int(secs * 60)):
        t = i / 60; f = Frame(W, H)
        for m in men:
            if keep(m, t): m.draw(f, t)
        if floor: pool(f, t); dust(f, t, P, GY - 2, 0.5)
        ASH.fly(f, G, t) if floor else ASH.fly(f, G[G[:, 9] == 0], t)
        out.append(f)
    return out, (OX, float(GY))


def muster():
    far = [Man(lambda t, x=x: OX + x, lambda t: GY - 13.0, FARP, 0, 0.0 + 0.010 * k, 10 + k, 0.012 * (k % 3)) for k, x in enumerate((-50, -29, -8, 13, 34, 55))]
    mid = [Man(lambda t, x=x: OX + x, lambda t: GY - 7.0, MIDP, 1, 0.06 + 0.03 * k, 30 + k, 0.006 * k) for k, x in enumerate((20, 45))]; g = gate()
    return film(far + mid + g, lambda m, t: m not in g or t >= PASS)


def muster_gate(): return film(gate(), lambda m, t: t < PASS, False, PASS + 0.02)


if __name__ == "__main__":
    for name in ("muster", "muster_gate"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
