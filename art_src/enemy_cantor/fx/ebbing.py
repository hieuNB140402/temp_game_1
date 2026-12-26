"""Undertow: python -I ebbing.py <out dir> [names]   (60 fps, a cell = 4.96 pt, pivot = the ground under the hero)
  ebb_pull    1.25 s before the blow: his water runs out to the hero's feet, stops, and is dragged back over the stones and up into the staff's moon
  ebb_wave    0.50 s before the blow: the sea that was drawn off comes back from behind the hero and falls on the place where he stands (hit or dodged: the water does not care)"""
import sys
from pathlib import Path

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools")); import numpy as np  # noqa: E402
import fxkit as fk  # noqa: E402
import build_cantor as bc  # noqa: E402
import cantor_attacks as ca  # noqa: E402
import cantor_pose as cp  # noqa: E402
import cut_parts  # noqa: E402
from breaker import Wave, ss  # noqa: E402
from sea import Ink  # noqa: E402

OUT = Path(sys.argv[1]); HOLD, PX_PT = 1.5, 4.96
PATH = [(-1.35, 562), (-1.12, 530), (-0.6, 585), (-0.48, 585), (-0.28, 535), (-0.06, 600)]    # wire.py UPATH


def rig():
    parts = {}
    for n in ["ground", "hip"] + [z for z in cut_parts.Z if z != "orb"]: par, j = bc.JOINTS[n]; parts[n] = {"pivot": bc.to_rig(*j), "parent": par}
    return cp.Rig(parts)


def base_x(t: float) -> float: return float(np.interp(t, [p[0] for p in PATH], [p[1] for p in PATH])) / PX_PT


def moon_at(r, t: float) -> tuple:
    """The staff's moon at t (s from the blow), in cells from hero_home."""
    x, y, a = r.world(cp.solve(r, cp.sample(ca.UNDER, t + HOLD), {}), "staff"); g = bc.JOINTS["staff"][1]; vx, vy = cp.rot((10.0 - g[0]) * 6, (14.5 - g[1]) * 6, a); return base_x(t) + (x + vx - bc.ANCHOR[0]) / 6, (y + vy - bc.ANCHOR[1]) / 6


class F:
    def __init__(self, a): self.a = a


class P: pass


def pull():
    W, H, PX, PY = 204, 96, 56, 88; rng = np.random.default_rng(6); n = 7000; ink = Ink((W, H), (PX, PY), -PX); r = rig()
    u = rng.random(n); lane = rng.random(n); a = rng.random(n); far = -34 + 6 * np.sin(lane * 19) + 4 * np.sin(lane * 41 + 1)     # how far each tongue gets
    leave = .44 + .50 * (1 - u) ** .8 * .9 + rng.uniform(0, .05, n); life = rng.uniform(.36, .40, n); strand = rng.choice(3, n, p=[.45, .38, .17]); leave = leave + strand * .016; jit = np.clip(rng.normal(0, 1, (n, 2)), -1.8, 1.8); fr = []; last = None
    for k in range(80):
        t = k / 60; T = t - 1.25; bx = base_x(T) - 2; mx, my = moon_at(r, T); my = -my
        out = 1 - (1 - min(1, t / .36)) ** 2.3; front = bx + (far - bx) * out; x = bx + (front - bx) * u ** .8
        back = np.clip((t - .40) / np.maximum(leave - .40, .05), 0, 1) ** 2.2; root = mx + 3 + 12 * (lane - .5) * (1 - ss((t - leave) / life, -.1, .15)); x = x + (root - x) * back; thick = 3.0 + 1.6 * np.sin(x * .13 - t * 9) + 5.5 * np.exp(-((x - front - 4) / 5) ** 2) * (1 - out * .6) + 4 * ss(back, .6, 1); y = .4 + a * thick * np.clip((x - far + 8) / 10, .35, 1)
        q = np.clip((t - leave) / life, 0, 1); e = .35 * q + .65 * q ** 2; ph = np.array([0, 3.14, 1.4])[strand] + e * 8.5 - t * 10; reach = np.array([9.5, 9.5, 14.])[strand]; rad = reach * (1 - e * .75); slim = (.95 - .5 * e) * np.array([1., .8, .45])[strand] * (1 + 1.2 * (1 - ss(e, 0, .16)))
        ux = root + (mx - root) * e ** .8 + np.cos(ph) * rad * ss(q, 0, .2) - 4 * np.sin(np.pi * e) + jit[:, 0] * slim; uy = y * (1 - ss(q, 0, .15)) + (my - 1) * e + np.sin(ph) * 1.2 + jit[:, 1] * slim
        x, y = np.where(q > 0, ux, x), np.where(q > 0, uy, y); s = P(); s.p = np.stack([x, y], 1); s.v = np.zeros((n, 2)) if last is None else (s.p - last) * 60; last = s.p
        s.streak = np.clip(.5 + .45 * np.sin(np.where(q > 0, strand * 2.1 + 9 * e, x * .22 + lane * 7 - t * 6)), 0, 1); s.foam = .75 * np.exp(-((x - front) / 4) ** 2) * (1 - .5 * out) * (q <= 0) + .5 * back * (rng.random(n) < .25) * (q <= 0) + .6 * (jit[:, 0] < -.9) * (q > 0)
        m = (q < 1) & ((q <= .12) | (a < .30)) & (x < bx + 5); s.p, s.v, s.streak, s.foam = s.p[m], s.v[m], s.streak[m], s.foam[m]; fr.append(F(ink.frame(s)))
    fk.save(OUT, "ebb_pull", fr, 60, (PX, PY))


def wave():
    # drawn as a wave that runs to the left and turned over, so the moon is given from the other side
    w = Wave(66, -.50, .0, from_x=108., L=38., who="stands", seed=5, top_v=(-250, -200), box=(-116, 140, 128), fade=46); ink = Ink((256, 136), (116, 128), -116, moon=(.45, .89)); fr = w.run(1.15, ink, 1.5, dry=(.30, .55)); fk.save(OUT, "ebb_wave", [F(a[:, ::-1].copy()) for a in fr], 60, (140, 128))


ALL = {"ebb_pull": pull, "ebb_wave": wave}
if __name__ == "__main__":
    for k in sys.argv[2:] or ALL: ALL[k]()
