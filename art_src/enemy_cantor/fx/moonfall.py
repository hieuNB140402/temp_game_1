"""Moontide: python -I moonfall.py <out dir> [names]   (a cell = 4.96 pt; T = 0 is 1.2 s before the first blow, the blows are at 1.2, 1.88 and 3.3)
  drowned_moon  the dead moon comes up out of the sea behind him: a sphere with a dim silver limb, the sea running off it; in the silence its light goes out, burns up once, and the whole moon pours down (30 fps, pivot = his feet)
  drowned_sea   the sea over the whole floor: it runs out from under him, swells, goes flat as glass with the moon in it, takes one drop, and is dragged away into the wall (30 fps, pivot = the ground under the hero)
  drowned_wall  the wall, 0.55 s before the third blow: it rears up behind him, hangs over the hero and falls (60 fps, pivot = the ground under the hero)"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); import numpy as np  # noqa: E402
from scipy.ndimage import gaussian_filter, map_coordinates  # noqa: E402
import fxkit as fk  # noqa: E402
from breaker import Wave, ss  # noqa: E402
from sea import SEA, Ink  # noqa: E402

OUT = Path(sys.argv[1]); PAL = np.concatenate([np.array(SEA, np.uint8), np.full((7, 1), 255, np.uint8)], 1)
_g = gaussian_filter(np.random.default_rng(12).random((128, 128)), 1.1, mode="wrap"); _g = (_g.ravel().argsort().argsort() / _g.size).reshape(_g.shape)
def grain(a, b): a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); return map_coordinates(_g, [np.mod(b * 2.4, 128).ravel(), np.mod(a * 2.4, 128).ravel()], order=1, mode="grid-wrap").reshape(a.shape)


class F:
    def __init__(self, a): self.a = a


class P: pass


def moon():
    W, H, PX, PY, R = 140, 148, 68, 142, 41.0; rng = np.random.default_rng(3); ink = Ink((W, H), (PX, PY), -PX); yy, xx = np.mgrid[0:H, 0:W]; fr = []
    crat = [(rng.uniform(-.75, .75), rng.uniform(-.75, .75), rng.uniform(.08, .24)) for _ in range(13)]
    LANES = [(-.93, .95, 1.0), (-.70, 1.35, .8), (-.52, 2.0, 1.5), (-.18, 1.2, .7), (.06, 1.75, 1.1), (.37, 1.98, 1.3), (.66, 1.1, .8), (.90, 1.5, 1.0)]   # threads: where, until when, how thick
    A = [np.stack([np.full(int(1200 * th), lx) + rng.normal(0, .018 * th, int(1200 * th)), rng.uniform(.25, end, int(1200 * th)) , np.ones(int(1200 * th))], 1) for lx, end, th in LANES]; c_ = rng.uniform(-.97, .97, 7600); A.append(np.stack([c_, .22 + .62 * rng.beta(1.3, 1.6, 7600) + .16 * (1 - np.abs(c_)), np.zeros(7600)], 1)); A = np.concatenate(A); lane, tb, thread = A.T
    m = 4800; mx = rng.uniform(-1, 1, m); my = rng.uniform(-1, 1, m); ok = mx * mx + my * my < 1; mx, my = mx[ok], my[ok]
    for k in range(int(3.75 * 30)):
        T = k / 30; up = 1 - (1 - min(1, max(0, T - .08) / 1.05)) ** 2.6; cy = -R - 2 + (R + 2 + 58) * up + 1.0 * math.sin(T * 1.7) * ss(T, 1, 1.6); melt = ss(T, 2.86, 3.38)
        X, Y = (xx + .5 - PX) / R, (PY - yy - .5 - cy) / R; d2 = X * X + Y * Y; disc = d2 < 1; Z = np.sqrt(np.clip(1 - d2, 0, 1)); lon, lat = np.arctan2(X, Z + .15), np.arcsin(np.clip(Y, -1, 1))
        rough = grain(lon * 1.5 + 3, lat * 1.5 + 1) * .6 + grain(lon * 4 + 9, lat * 4) * .4; ang = np.arctan2(Y, X); along = np.abs(np.mod(ang + 2.35 + math.pi, 2 * math.pi) - math.pi) / math.pi   # 0 where the rim is brightest (below, towards the hero), 1 opposite
        gone = ss(T, 2.0, 2.42) * (1 - ss(T, 2.66, 2.74)); live = 1 - ss(1 - along + .12, 1 - gone * 1.15 - .1, 1 - gone * 1.15 + .02) if gone > 0 else 1.0; burn = math.exp(-((T - 2.78) / .10) ** 2)
        limb = np.clip(1 - Z, 0, 1) ** 3.2 * (1.15 - .85 * along) * live * (1 + 1.1 * burn); val = .10 + .20 * (rough - .45) + .20 * ss(-(X + Y) * .707, -.2, 1) * (.35 + .65 * np.mean(live)) + limb * 1.25
        for a, b, c in crat: e = np.hypot(X - a, (Y - b) / 1.0) / c; val += np.where(e < 1, -.055, 0) * (1 + 0 * e); val += .13 * np.exp(-((e - 1) / .22) ** 2) * (((X - a) + (Y - b)) < 0) * Z * (.4 + .6 * np.mean(live))
        val += .07 * (ink.dith - .5); lev = np.digitize(val, [.115, .20, .30, .44, .62, .84]); a = np.zeros((H, W, 4), np.uint8); on = disc
        if melt > 0: edge = 1.25 - 2.6 * melt - .16 * np.sin(X * 7 + 1) - .13 * np.sin(X * 17) + .5 * (grain(X * 5, 2) - .5); on = disc & (Y < edge); lev = np.where(on & (Y > edge - .09), 5, lev)
        a[on] = PAL[np.clip(lev, 0, 6)[on]]
        dd = np.sqrt(d2) * R - R; ring = (dd >= 0) & (dd < 2.2 + 4 * burn) & (ink.dith > .80 - .30 * burn) & (along < .62 + .4 * burn) & (np.broadcast_to(live, dd.shape) > .5) & (melt < .3); a[ring] = PAL[4 if burn > .3 else 3]
        # the sea that runs off it: over the round of it, along threads, then free
        q = T - tb; lx = lane * R; dip = np.sqrt(np.clip(R * R - lx * lx, 0, None)); film = (thread > 0) * (q > 0) * np.maximum(0, .16 - q) / .16   # a thread shows on the round of it only just before it leaves the edge
        py = cy - dip + film * dip * 1.1 - np.where(q > 0, 18 * q + 330 * q * q, 0); q_ok = (q > 0) & (py > -1) & (cy - dip > -2); pxx = lx * (1 - .05 * np.clip(q, 0, 1)) + .7 * np.sin(py * .15 + lane * 30 + T * 3); z = P(); z.p = np.stack([pxx, py], 1)[q_ok]; z.v = np.zeros_like(z.p); z.streak = np.clip(.5 + .5 * np.sin(lane * 60 + py * .05), 0, 1)[q_ok]; z.foam = (.75 * np.exp(-(py / 5) ** 2) * rng.random(len(py)) + .25 * (q > .25) * rng.random(len(py)))[q_ok]
        if melt > 0:   # and at the end the moon itself
            e0 = 2.86 + .40 * (1 - my) / 2 + .035 * np.sin(mx * 7 + 1) + .03 * np.sin(mx * 17); u = T - e0; g_ = (u > 0); ly = cy + my * R - 60 * np.maximum(u, 0) - 420 * np.maximum(u, 0) ** 2; w_ = g_ & (ly > -1); z.p = np.vstack([z.p, np.stack([mx * R * (1 - .3 * np.clip(u * 2, 0, 1)) - 26 * np.maximum(u, 0), ly], 1)[w_]]); z.v = np.zeros_like(z.p); z.streak = np.r_[z.streak, np.clip(.5 + .5 * np.sin(mx * 16), 0, 1)[w_]]; z.foam = np.r_[z.foam, .4 * rng.random(w_.sum())]
        w = ink.frame(z); hit = w[..., 3] > 0; inner = hit & on & (d2 < .93) & (melt == 0); lum = w[..., 2] > 150; w[inner & lum] = PAL[4]; w[inner & (np.roll(w[..., 3], 2, 0) == 0)] = PAL[3]; a[hit] = w[hit]; a[PY + 2:] = 0; fr.append(F(a))
    fk.save(OUT, "drowned_moon", fr, 30, (PX, PY))


def sea():
    W, H, PX, PY = 440, 40, 160, 32; yy, xx = np.mgrid[0:H, 0:W]; x = np.arange(W) + .5 - PX; HE = 84.0; fr = []; rng = np.random.default_rng(8); dith = rng.random((H, W))
    for k in range(int(4.0 * 30)):
        T = k / 30; reach = 300 * max(0, T - .10) ** 1.15; front = ss(reach - np.abs(x - HE), 0, 26); drag = ss(T, 2.60, 3.0); still = ss(T, 1.98, 2.2) * (1 - drag); leave = ss(T, 3.35, 3.95)
        amp = (2.3 * (1 - still) + .15) * (1 - .4 * drag); wob = np.sin(x * .085 + T * 5.2) * .55 + np.sin(x * .17 - T * 6.4 + 1) * .28 + np.sin(x * .31 + T * 9) * .17 + (grain(x / 13 + T * 1.8, 5) - .5) * .8 * (1 - still); lip = 3.2 * np.exp(-((reach - np.abs(x - HE) - 8) / 7) ** 2) * (reach < 290)
        h = 8.6 * front + amp * wob * front + lip; h = h * (1 - .74 * drag * (1 - .9 * ss(x, 20, 95))) + 7 * drag * (1 - leave) * ss(x, 50, 110) * (1 - ss(T, 3.1, 3.4)); h = h * (1 - leave) - 1.2 * leave
        Y = PY - yy - .5; top = h[None, :]; dep = top - Y; on = (dep > 0) & (Y > -4); run = 26 * T * (1 - still) + 230 * max(0, T - 2.6) ** 1.6 * 1.0; X = xx + .5 - PX; st = grain((X - run) / 13, Y / 1.3 + 3) * (1 - still) + still * grain(X / 26, Y / 1.1 + 3); lev = np.where(dep < 3.4, 2, 1); lev = np.where(dep > 8.5, 0, lev)
        lev = lev + (st > .70 + .14 * still) - (st < .28); lev = np.where((st > .90) & (dep > 1.5), 4, lev); slope = np.gradient(h)[None, :]; lev = np.where(dep < 1.0, np.where(slope > -.12, 5, 3), lev); lev = np.where((dep < 1.0) & (grain((X - run) / 5, 1) > .74 + .2 * still), 6, lev); tip = np.abs(reach - np.abs(X - HE) - 5) < 7; lev = np.where(tip & (dith > .45) & (dep < 4), 6, lev); lev = np.where((drag > .1) & (dep < 2) & (grain((X - run) / 4, Y) > .55), 5, lev)
        if still > .4:   # the moon lies in it, and one drop
            for y0, w0 in ((4.5, 36), (2.5, 39), (.5, 35), (-1.5, 24)):
                r = np.abs(Y - y0) < .5; edge = np.abs(np.abs(X - HE + 6 * math.sin(T * 2 + y0)) - w0) < 4.0 + 2 * math.sin(T * 5 + y0 * 2); lev = np.where(r & edge & (T < 2.36), 5, lev); lev = np.where(r & (np.abs(X - HE) < w0 - 4), 0, lev)
        if 2.36 < T < 2.75: u = (T - 2.36) / .39; e = np.hypot((X - 34) / 34, (Y - 2.5) / 5.5); lev = np.where((np.abs(e - u) < .10) | (np.abs(e - u * .55) < .07), 5 if u < .6 else 4, lev)
        a = np.zeros((H, W, 4), np.uint8); a[on] = PAL[np.clip(lev, 0, 6).astype(int)[on]]
        if leave > 0: a[(grain(X / 7, Y / 1.5) < leave * 1.1)] = 0
        if 2.10 < T <= 2.40: yd = 74 - 520 * (T - 2.0) ** 2 * .9; r = np.abs(Y - max(3, yd * (1 - (T - 2.1) / .3 * .2))) < 1; a[(np.abs(X - 34) < .6) & r & (Y > h[None, :])] = PAL[6]
        fr.append(F(a))
    fk.save(OUT, "drowned_sea", fr, 30, (PX, PY))


def wall():
    w = Wave(84, -.55, .0, from_x=112., L=46., seed=11, top_v=(-290, -240), base_v=-150, box=(-96, 200, 150), start=.06, back_len=2.2, fade=40); fr = w.run(1.35, Ink((296, 156), (96, 148), -96), 1.9, dry=(.42, .6)); fk.save(OUT, "drowned_wall", [F(a) for a in fr], 60, (96, 148))


ALL = {"drowned_moon": moon, "drowned_sea": sea, "drowned_wall": wall}
if __name__ == "__main__":
    for k in sys.argv[2:] or ALL: ALL[k]()
