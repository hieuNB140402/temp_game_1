"""The knight's three attacks, redrawn on 2026-12-27 as torn darkness: python -I umbral.py <out dir> <rig dir> [names]   (cells of 4.96 pt)
  Vanguard Cut and Pierce: van_cut (behind the falling sword)  van_gash (across the hero)  van_wake (behind the claw)  van_through (out of his back, drawn behind him)  van_nails (the fingertips, before him)
  Lightswallow Claw: claw_sun (the light goes into an eclipse in his palm)  claw_rags (behind three talons)  claw_rend (four tears; the light is pulled out of the hero)  claw_floor  claw_lance (behind the point)  claw_out (out of his back, behind him)
  Eclipse Fall: fall_drink (light goes into his sun)  fall_shard (a piece of its rim, flying left, a loop)  fall_break  fall_cut  fall_sun (a black sun rises behind the hero, dies in a diamond ring)  fall_rift (the split floor)  fall_gash"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from rigtrail import Rig  # noqa: E402
from torn import ASH, DUSK, LIP, NIGHT, Ash, F, Rag, born, edge, field, look, put, ribbon  # noqa: E402

OUT, RD = Path(sys.argv[1]), Path(sys.argv[2]); RIG = Rig(RD / "rig.json")


def sheet(name, size, pivot, t0, t1, paint, floor=None):
    W, H = size; fr = []
    for k in range(int(round((t1 - t0) * 60)) + 1):
        a = np.zeros((H, W, 4), np.uint8); paint(a, t0 + k / 60)
        if floor is not None: a[int(floor):] = 0
        fr.append(F(a))
    fk.save(OUT, name, fr, 60, pivot)


def van_cut():
    """Frame 0 is 0.10 s before the blow. Pivot = the rig's base."""
    W, H, pv = 132, 168, (94, 152); rng = np.random.default_rng(5); P, Q, T = edge(RIG, "atk_vanguard_1", "sword_tip", "fist", -.1, .064, pv); rag = Rag(P, Q, T, 21, .27, 11, (H, W), thin=.5, climb=(-10, 16)); ash = Ash(rng, born(rng, P, T, 74, 120))
    def paint(a, t): rag.draw(a, t); ash.draw(a, t, pv[1] - 1)
    sheet("van_cut", (W, H), pv, -.1, .72, paint, pv[1] + 2)


def gash(name, size, pv, an, L, wide, seed, stay=.2, end=.62, jets=9, n_ash=60):
    """A cut across a body: one frame of a white line longer than he is; it opens into black with torn lips; rags of him are carried off along the cut and go to ash; it shuts from its ends."""
    W, H = size; rng = np.random.default_rng(seed); yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - pv[0], yy + .5 - pv[1]; ux, uy = math.cos(an), math.sin(an); u, w = X * ux + Y * uy, -X * uy + Y * ux; w = w - 5 * (1 - (u / L) ** 2) + 2; f1, f2 = field(seed, s=(1.2, 4)), field(seed + 1, s=(1, 2)); n1, n2 = look(f1, w * 0 + 9, u * 1.3), look(f1, w * 0 + 90, u * 1.3)
    J = []
    for k in range(jets):
        a0 = rng.uniform(-.9, .8) * L; sd = rng.choice((-1, 1)); ln = rng.uniform(14, 34); p0 = (pv[0] + a0 * ux, pv[1] + a0 * uy); dr = an + sd * rng.uniform(.12, .75); p1 = (p0[0] + ln * math.cos(dr), p0[1] + ln * math.sin(dr)); P, Q = ribbon(p0, p1, rng.uniform(-5, 5)); J.append(Rag(P, Q, np.linspace(.012, .075, len(P)) + rng.uniform(0, .02), rng.uniform(2.6, 5), rng.uniform(.13, .24), seed + 10 + k, (H, W), thin=.35, hot=.6, climb=(ux * 26, uy * 26 + 10), peak=.25))
    PP = np.stack([pv[0] + np.linspace(-L, L, 200) * ux, pv[1] + np.linspace(-L, L, 200) * uy], -1); ash = Ash(rng, [(x, y, ux * s + rng.normal(0, 46), uy * s + rng.normal(0, 46), rng.uniform(.0, .06), ) for (x, y), s in zip(PP[rng.integers(10, 190, n_ash)], rng.uniform(20, 230, n_ash))], 14, (.25, .6), 170)
    def paint(a, t):
        for j in J: j.draw(a, t)
        if t < .012: m = (np.abs(w) < 1.25 * np.clip(1 - np.abs(u / (L * 1.28)), 0, 1) ** .4) & (np.abs(u) < L * 1.28); a[m] = (*LIP[5], 255)
        else:
            shut = max(0., (t - stay * .45) / (stay * .95)); l = L * (1.1 - .75 * shut ** 1.4); op = wide * min(1., .55 + t / .05) * (1 - shut) ** .8
            if shut < 1:
                pr = np.clip(1 - np.abs(u / l), 0, 1) ** .62; top, bot = op * pr * (.35 + 1.1 * n1), op * pr * (.35 + 1.1 * n2); m = (w > -top - .4) & (w < bot + .4) & (np.abs(u) < l); p = np.pad(m, 1); full = m & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]; a[m] = (*NIGHT, 255); rim = m & ~full; up = rim & (w <= 0); lo = rim & (w > 0); k = 1 - t / (stay * 1.4)
                a[lo] = (*LIP[2 if k > .5 else 1], 255); a[up] = (*LIP[5 if k > .82 else 4 if k > .6 else 3 if k > .35 else 2], 255); a[rim & (pr < .3)] = (*LIP[2 if k > .5 else 1], 255)
        ash.draw(a, t)
    sheet(name, size, pv, 0, end, paint)


def van_gash(): gash("van_gash", (132, 118), (66, 56), math.radians(118), 36, 4.2, 40)


def van_wake():
    """Three nails through the air, frame 0 at -0.14 s. Pivot = the rig's base."""
    W, H, pv = 128, 104, (92, 92); rng = np.random.default_rng(8); R = [edge(RIG, "atk_vanguard_2", f"talon_{k}", "palm", -.14, .01, pv, 9) for k in (1, 2, 3)]; G = []
    for k, (P, Q, T) in enumerate(R):
        g = np.gradient(P, axis=0); g /= np.maximum(1e-6, np.hypot(*g.T))[:, None]; nq = np.stack([-g[:, 1], g[:, 0]], -1); G.append(Rag(P, nq * (1 if k == 1 else -1), T, 4.2, .15, 60 + 5 * k, (H, W), thin=.5, hot=.7, climb=(10, -4), peak=.8))
    ash = Ash(rng, sum((born(rng, P, T, 9, 60) for P, Q, T in R), []), 12, (.2, .45), 60)
    def paint(a, t):
        for g in G: g.draw(a, t)
        ash.draw(a, t)
    sheet("van_wake", (W, H), pv, -.14, .4, paint)


def van_through():
    """The dark he is run through with bursts out of his back: rags of it fly off to the left in a fan, slow down, let go. Behind the hero. Pivot = the middle of his breast."""
    W, H, pv = 168, 128, (136, 58); rng = np.random.default_rng(23); J = []
    for k in range(12):
        an = math.pi + (k / 11 - .5) * 1.15 + rng.normal(0, .13); mid = 1 - abs(k / 11 - .5) * 1.1; ln = (30 + 74 * mid) * rng.uniform(.5, 1.1); r0 = rng.uniform(0, 14); p0 = (pv[0] - 3 - r0, pv[1] + 15 * (k / 11 - .5) + rng.normal(0, 2)); p1 = (pv[0] + ln * math.cos(an), pv[1] + ln * math.sin(an) + 6 * (1 - mid)); P, Q = ribbon(p0, p1, rng.uniform(-9, 9)); u = np.linspace(0, 1, len(P)); T = .085 * u ** 1.7 + rng.uniform(0, .018); J.append(Rag(P, Q * rng.choice((-1, 1)), T, rng.uniform(5, 16) * (.6 + .5 * mid), rng.uniform(.2, .36), 80 + 3 * k, (H, W), thin=.42, hot=(.35, .6, 1.0)[k % 3], climb=(-26, 12), peak=.34))
    ash = Ash(rng, [(pv[0] - rng.uniform(4, 46), pv[1] + rng.normal(0, 11), -rng.uniform(60, 420), rng.normal(0, 95), rng.uniform(0, .1)) for _ in range(96)], 10, (.35, .85), 150)
    def paint(a, t):
        for j in J: j.draw(a, t)
        ash.draw(a, t, 118)
    sheet("van_through", (W, H), pv, 0, .85, paint)


def van_nails():
    """His own claw comes out of the hero's back, black, its nails burning; it closes, stands a moment and is torn back in. Before the hero's body only at its root. Pivot as van_through."""
    im = Image.open(RD / "hand_a.png").convert("RGBA"); im = im.crop(im.getbbox()); s = 1 / (4.96 / .745); im = im.resize((max(1, round(im.width * s * 1.25)), max(1, round(im.height * s * 1.25))), Image.BOX)
    W, H, pv = 96, 64, (76, 32); src = np.array(im.rotate(-68, expand=True, resample=Image.NEAREST)); al = src[..., 3] > 120; lum = src[..., :3].astype(int).max(-1); red = (src[..., 0].astype(int) - src[..., 2]) > 60
    ys, xs = np.where(al); src, al, lum, red = [q[ys.min():ys.max() + 1, xs.min():xs.max() + 1] for q in (src, al, lum, red)]; h, w = al.shape
    def paint(a, t):
        if t > .3: return
        out = 1 - (1 - min(1, (t + .017) / .04)) ** 2; back = max(0., (t - .15) / .11); x0 = pv[0] - 8 - (w + 4) * out * (1 - back ** 1.6); y0 = pv[1] - h / 2 + (1 if t > .05 else 0)
        for y in range(h):
            for x in range(w):
                X, Y = int(x0 + x), int(y0 + y)
                if al[y, x] and 0 <= X < pv[0] - 6 and 0 <= Y < H:
                    e = x == 0 or not al[y, x - 1] or y == 0 or not al[y - 1, x]; a[Y, X] = (*(LIP[2 if t < .14 else 1] if red[y, x] else (LIP[4 if t < .05 else 3 if t < .12 else 2] if e and x < w * .5 else DUSK if lum[y, x] > 70 else NIGHT)), 255)
    sheet("van_nails", (W, H), pv, 0, .32, paint)


SUN = [(60, 10, 22), (124, 18, 28), (200, 44, 30), (246, 112, 44), (255, 190, 104), (255, 244, 214)]   # its fire, from the outer tongues in


def eclipse(a, cx, cy, R, t, seed, size=1.0, lean=2.4, power=1.0, bead=True) -> None:
    """A dead sun with a corona that lives: a boiling inner ring, tongues that lean, tear off and go out, and no two sides alike; the disc is black with a dim grain that turns; one bead of light creeps along its edge."""
    H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - cx, yy + .5 - cy; r = np.hypot(X, Y); th = np.arctan2(Y, X); f, g = field(seed, 256, (3.2, 3.2)), field(seed + 1, 256, (1.6, 2.6)); A = th / (2 * math.pi) * 256; out = (r - R) / max(1., R * size)
    sw = A + out * 22 * lean / 2.4
    kr = min(1., 14 / max(R, 1)); n = .6 * look(f, (r * 3.4 - t * 150) * kr, sw * 2) + .4 * look(g, (r * 5 - t * 260) * kr, sw * 3); long = look(f, np.zeros_like(r) + 7 + t * 9, A * 1 + t * 14) ** 1.5; heat = power * (.38 + 1.25 * long) * (.35 + 1.0 * n) - out * 1.05
    m = (r > R) & (heat > .1)
    for c, l in zip(SUN, (.1, .22, .36, .54, .74, .98)): a[m & (heat > l)] = (*c, 255)
    ring = (r > R - .6) & (r <= R + .9 + .9 * n); a[ring] = (*SUN[4 if power > .8 else 3], 255); R > 20 and a.__setitem__(ring & (n < .42), (*SUN[3], 255)); R > 20 and a.__setitem__(ring & (n > .72), (*SUN[5], 255)); d = r <= R - .1; a[d] = (*NIGHT, 255); a[d & (look(f, Y * 4 + t * 40, X * 4 + 30) > .82) & (r < R - 1.5)] = (*DUSK, 255)
    if bead and R > 4:
        b = -2.2 + t * 1.4; bx, by = cx + R * math.cos(b), cy + R * math.sin(b)
        for dx, dy, k in ((0, 0, 5), (1, 0, 5), (0, 1, 5), (1, 1, 5), (-1, 0, 4), (2, 0, 4), (0, -1, 4), (0, 2, 4), (-2, 0, 3), (3, 0, 3)): put(a, bx + dx, by + dy, SUN[k])


def claw_sun():
    """Frame 0 is 0.40 s before the blow. The light of the place comes in from all sides, bends round the hole and is gone in it; the hand shuts and it falls in on itself. Pivot = the palm."""
    W, H, pv = 148, 120, (74, 60); rng = np.random.default_rng(3); S = []
    for k in range(26):
        S.append((rng.uniform(0, 6.283), rng.uniform(34, 70), rng.uniform(-.40, -.26), rng.uniform(.13, .19), rng.uniform(1.0, 2.1), rng.uniform(.10, .2), rng.random()))
    def paint(a, t):
        g = min(1., max(0., (t + .38) / .2)); g = 1 - (1 - g) ** 2; shut = max(0., (t + .155) / .05); R = 10.5 * g * (1 + .05 * math.sin(t * 70)) * max(0., 1 - shut ** 2)
        for an, r0, t0, life, turn, ln, k in S:
            for q in np.linspace(0, 1, 60):   # a strand: its head is q = 0
                u = (t - t0 - ln * q * life / .2 * .5) / life
                if not 0 <= u < 1 or t > -.105: continue
                rr = r0 * (1 - u ** 1.7) + R * u ** 1.7; b = an + turn * u ** 2.2
                if rr < R: continue
                x, y = pv[0] + rr * math.cos(b), pv[1] + .86 * rr * math.sin(b); c = SUN[5] if q < .3 and u > .35 else SUN[4] if q < .55 else SUN[3] if q < .8 else (150, 120, 112); put(a, x, y, c); u > .5 and q < .4 and put(a, x, y + 1, SUN[4])
        if R > 1: eclipse(a, pv[0], pv[1], R, t + .5, 31, .85, 2.8, .75 + .35 * g + .5 * shut)
        elif -.11 < t < -.075: [put(a, pv[0] + i, pv[1], SUN[5]) or put(a, pv[0], pv[1] + i // 2, SUN[4]) for i in range(-9 + int(200 * (t + .11)), 10 - int(200 * (t + .11)))]
    sheet("claw_sun", (W, H), pv, -.4, -.07, paint)


def claw_rags():
    """Three talons come down: the middle one tears the widest rag, the outer two are thin and late. Frame 0 is 0.09 s before the blow. Pivot = the rig's base."""
    W, H, pv = 128, 150, (92, 138); rng = np.random.default_rng(6); R = []; B = []
    for n, w, a0, a1, th, hot, sd, st in (("talon_2", 10, -.085, .05, .5, 1., 3, 0), ("talon_2", 7, -.062, .052, .44, .8, 9, -13), ("talon_2", 4.5, -.045, .046, .42, .55, 15, -21.5)):
        P, Q, T = edge(RIG, "atk_claw_1", n, "palm", a0, a1, pv, 5, stretch=st); g = np.gradient(P, axis=0); g /= np.maximum(1e-6, np.hypot(*g.T))[:, None]; nq = np.stack([-g[:, 1], g[:, 0]], -1); nq *= np.sign((nq * Q).sum(1).mean()) or 1; R.append(Rag(P, nq, T, w, .26 if w > 9 else .2, sd, (H, W), thin=th, hot=hot, climb=(-8, 18), peak=.7 if w > 9 else .6)); B += born(rng, P, T, 40 if w > 9 else 16, 110)
    ash = Ash(rng, B)
    def paint(a, t):
        for r in R[::-1]: r.draw(a, t)
        ash.draw(a, t, pv[1] - 1)
    sheet("claw_rags", (W, H), pv, -.09, .7, paint, pv[1] + 2)


class Tear:
    """One gash of several: opens at t0, black, one lip burning, uneven; shuts from its ends."""
    def __init__(self, x, y, an, L, wide, t0, seed, shape, stay=.2, bow=4.0):
        H, W = shape; yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - x, yy + .5 - y; ux, uy = math.cos(an), math.sin(an); self.u = X * ux + Y * uy; w = -X * uy + Y * ux; f = field(seed, s=(1.2, 4)); self.w = w - bow * (1 - (self.u / L) ** 2) + bow * .5; self.a, self.b = look(f, w * 0 + 9, self.u * 1.3), look(f, w * 0 + 90, self.u * 1.3); self.L, self.wide, self.t0, self.stay = L, wide, t0, stay
    def draw(self, a, t):
        t -= self.t0
        if t < 0: return
        shut = max(0., (t - self.stay * .4) / self.stay); u, w, L = self.u, self.w, self.L
        if shut >= 1: return
        if t < .012: a[(np.abs(w) < 1.1 * np.clip(1 - np.abs(u / (L * 1.2)), 0, 1) ** .4) & (np.abs(u) < L * 1.2)] = (*LIP[5], 255); return
        l = L * (1.08 - .7 * shut ** 1.4); op = self.wide * min(1., .55 + t / .05) * (1 - shut) ** .8; pr = np.clip(1 - np.abs(u / l), 0, 1) ** .62; m = (w > -op * pr * (.35 + 1.1 * self.a) - .4) & (w < op * pr * (.35 + 1.1 * self.b) + .4) & (np.abs(u) < l); p = np.pad(m, 1); full = m & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]; a[m] = (*NIGHT, 255); rim = m & ~full; k = 1 - t / (self.stay * 1.4)
        a[rim & (w > 0)] = (*LIP[2 if k > .5 else 1], 255); a[rim & (w <= 0)] = (*LIP[5 if k > .82 else 4 if k > .6 else 3 if k > .35 else 2], 255); a[rim & (pr < .3)] = (*LIP[2 if k > .5 else 1], 255)


def claw_rend():
    """Four tears, none like another, one after the other; and the light goes out of him: strands of it are drawn from the wounds to the right, where the claw is. Pivot = his breast."""
    W, H, pv = 128, 116, (56, 56); rng = np.random.default_rng(14); G = [Tear(pv[0] + x, pv[1] + y, math.radians(d), L, w, t0, 50 + 7 * k, (H, W), st) for k, (x, y, d, L, w, t0, st) in enumerate(((-15, 2, 112, 24, 2.4, .035, .2), (-5, -2, 106, 36, 4.0, .0, .26), (6, 2, 101, 31, 3.0, .016, .22), (16, 7, 95, 20, 1.9, .05, .17)))]; S = []
    for k in range(18): x, y = pv[0] + rng.uniform(-18, 18), pv[1] + rng.uniform(-26, 24); S.append((ribbon((x, y), (pv[0] + 40 + rng.uniform(0, 14), pv[1] + 24 + rng.uniform(-6, 8)), rng.uniform(-14, 14), 60)[0], .07 + rng.uniform(0, .12), rng.uniform(.14, .24)))
    ash = Ash(rng, [(pv[0] + rng.uniform(-18, 18), pv[1] + rng.uniform(-28, 26), rng.normal(-20, 60), rng.uniform(-40, 130), rng.uniform(0, .09)) for _ in range(62)], 12, (.28, .7), 160)
    def paint(a, t):
        for g in G: g.draw(a, t)
        for P, t0, life in S:
            u = (t - t0) / life
            if not 0 < u < 1.3: continue
            i1, i0 = min(59, int(60 * u ** 1.6)), max(0, int(60 * (u ** 1.6 - .34)))
            for i in range(i0, i1): put(a, P[i, 0], P[i, 1], SUN[5] if i > i1 - 7 else SUN[4] if i > i1 - 14 else SUN[3])
        ash.draw(a, t)
    sheet("claw_rend", (W, H), pv, 0, .72, paint)


def claw_floor():
    """The talons go on through the stones: three furrows with fire at the bottom, slabs heaved up on their edges, grit thrown on. Pivot = where the palm is, near the floor."""
    W, H, pv = 118, 56, (58, 44); rng = np.random.default_rng(77); ST = [(24, 24, 30), (48, 50, 58), (82, 88, 96), (122, 130, 138)]; C = []
    for k in range(13): C.append((rng.uniform(-30, 24), rng.uniform(-150, 60), rng.uniform(70, 215), int(rng.integers(2, 6)), rng.uniform(0, .05), rng.uniform(.4, .75), rng.uniform(-9, 9)))
    grit = [(rng.uniform(-30, 26), rng.uniform(-190, 90), rng.uniform(30, 220), rng.uniform(.2, .6), rng.random()) for _ in range(46)]; F_ = [(-34, 30, 0, 3), (-26, 38, 4, 5), (-18, 32, 8, 8)]; n = field(5, s=(1, 2.4))
    def paint(a, t):
        g = min(1., (t + .02) / .07); die = max(0., (t - .3) / .45)
        for x0, x1, y0, s in F_:
            for x in range(x0, int(x0 + (x1 - x0) * g)):
                z = (x - x0) / (x1 - x0); j = float(look(n, np.array([s * 9.]), np.array([x * 2.5]))[0]); w = 1.0 * math.sin(math.pi * min(1, z + .08)) * (1 - die) + .3; y = pv[1] + y0 - 5 + 2.4 * j
                if j < die * 1.05: continue
                for q in range(int(-w - .5), int(w + 1.5)): put(a, pv[0] + x, y + q, NIGHT)
                if t < .34: put(a, pv[0] + x, y + w + .6, LIP[max(0, min(4, int(5 - 14 * t - 2 * abs(z - .5))))])
        for x0, vx, vy, s, t0, life, sp in C:
            u = t - t0
            if not 0 <= u <= life: continue
            x, y = pv[0] + x0 + vx * u, min(pv[1] + 4, pv[1] - vy * u + 620 * u * u); an = sp * u if y < pv[1] + 3.5 else 0; c, q = abs(math.cos(an)), abs(math.sin(an)); hw, hh = max(1, s * (.6 + .5 * c)), max(1, s * (.3 + .5 * q))
            if u > life - .1 and s > 2: hw, hh = hw * .6, hh * .6
            for yy in range(int(-hh), int(hh) + 1):
                for xx in range(int(-hw), int(hw) + 1):
                    if abs(xx / (hw + .4)) + abs(yy / (hh + .4)) < 1.35: put(a, x + xx, y + yy, ST[3] if yy == int(-hh) else ST[0] if yy == int(hh) else ST[2] if xx < 0 else ST[1])
        for x0, vx, vy, life, k in grit:
            if t < life: y = min(pv[1] + 5, pv[1] - vy * t + 520 * t * t); put(a, pv[0] + x0 + vx * t, y, LIP[3 if t < .14 else 2] if k < .22 else ST[1 + int(k * 2.9)])
    sheet("claw_floor", (W, H), pv, 0, .78, paint)


def claw_lance():
    """The thrust: the point drags one long straight rag of dark after it, that splits along its length. Frame 0 is 0.10 s before the blow. Pivot = the rig's base."""
    W, H, pv = 150, 96, (96, 86); rng = np.random.default_rng(18); P, Q, T = edge(RIG, "atk_claw_2", "sword_tip", "fist", -.1, .05, pv, 5); g = np.array(P[-1] - P[len(P) // 3]); g /= np.hypot(*g); nq = np.array([-g[1], g[0]]); R = [Rag(P + nq * o, np.tile(nq * sd, (len(P), 1)), T, w, l, 90 + k, (H, W), thin=.46, hot=h, climb=(14, c), peak=.86) for k, (o, sd, w, l, h, c) in enumerate(((-1, -1, 8, .2, .9, -16), (1, 1, 7, .24, .55, 14)))]; ash = Ash(rng, born(rng, P, T, 34, 70), 18)
    def paint(a, t):
        for r in R: r.draw(a, t)
        ash.draw(a, t)
    sheet("claw_lance", (W, H), pv, -.1, .55, paint)


def claw_out():
    """Out of his back: one straight spear of dark, long and thin, and a crown of short rags torn off round the hole it leaves by. Behind the hero. Pivot = his breast."""
    W, H, pv = 176, 96, (140, 48); rng = np.random.default_rng(29); J = []
    for k, (ln, y1, w, sd, h) in enumerate(((128, 3, 10, 1, 1.), (118, -4, 8, -1, .8), (86, 12, 5, 1, .5), (78, -13, 5, -1, .5))): P, Q = ribbon((pv[0] - 6, pv[1]), (pv[0] - ln, pv[1] + y1), (-1) ** k * 1.5); J.append(Rag(P, Q * sd, .07 * np.linspace(0, 1, len(P)) ** 1.5, w, .24 + .03 * k, 120 + k, (H, W), thin=.4, hot=h, climb=(-40, 5 * sd), peak=.3))
    for k in range(6): an = math.pi + (k / 5 - .5) * 1.5 + rng.normal(0, .12); ln = rng.uniform(18, 46); p0 = (pv[0] - 12 + 4 * math.cos(an), pv[1] + 9 * math.sin(an)); P, Q = ribbon(p0, (p0[0] + ln * math.cos(an), p0[1] + ln * math.sin(an)), rng.uniform(-6, 6)); J.append(Rag(P, Q * rng.choice((-1, 1)), .02 + .06 * np.linspace(0, 1, len(P)), rng.uniform(4, 8), rng.uniform(.14, .26), 140 + k, (H, W), thin=.4, hot=(.4, .7)[k % 2], climb=(-20, 16), peak=.35))
    ash = Ash(rng, [(pv[0] - rng.uniform(4, 90), pv[1] + rng.normal(0, 6), -rng.uniform(80, 460), rng.normal(0, 60), rng.uniform(0, .09)) for _ in range(80)], 10, (.3, .8), 130)
    def paint(a, t):
        for j in J: j.draw(a, t)
        ash.draw(a, t)
    sheet("claw_out", (W, H), pv, 0, .82, paint)




def fall_drink():
    """One second of the light of the whole place going into the sun he carries for a head: long bent strands, from far, faster and faster. Pivot = that sun."""
    W, H, pv = 176, 150, (88, 78); rng = np.random.default_rng(41); S = [(rng.uniform(0, 6.283), rng.uniform(52, 92), t0, rng.uniform(.2, .32), rng.uniform(1.1, 2.4), rng.uniform(.16, .3)) for t0 in np.sort(.62 * rng.random(44) ** .7)]
    def paint(a, t):
        for an, r0, t0, life, turn, ln in S:
            for q in np.linspace(0, 1, 80):
                u = (t - t0 - ln * q * life) / life
                if not 0 <= u < 1: continue
                rr = r0 * (1 - u ** 1.9) + 13 * u ** 1.9; b = an + turn * u ** 2.4; x, y = pv[0] + rr * math.cos(b), pv[1] + .84 * rr * math.sin(b); c = SUN[5] if q < .22 and u > .45 else SUN[4] if q < .5 else SUN[3] if q < .78 else (128, 96, 96); put(a, x, y, c); u > .55 and q < .45 and put(a, x, y + 1, SUN[4])
    sheet("fall_drink", (W, H), pv, 0, .84, paint)


def flame(a, v, dark=.0) -> None:
    """a heat field as fire: white-hot, orange, red, and black smoke where it has cooled"""
    for c, l in zip([NIGHT, DUSK] + SUN, (.02, .1, .2, .3, .42, .56, .74, .95)): a[v > l] = (*c, 255)


def fall_shard():
    """A piece torn off the sun's rim: a hooked blade of fire, white along its front, its flames streaming back, black where they cool. A loop. Pivot = its front."""
    W, H, pv = 76, 52, (14, 26); yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - pv[0], yy + .5 - pv[1]; f, g = field(61, 256, (1.8, 8)), field(62, 256, (1.2, 3)); fr = []; R = 19.; front = R - np.sqrt(np.maximum(0, R * R - Y * Y)); ins = np.abs(Y) < R - .5; thick = 9 * np.clip(1 - (np.abs(Y) / R) ** 2, 0, 1) ** .8
    for k in range(16):
        t = k / 60; a = np.zeros((H, W, 4), np.uint8); d = X - front; n = .6 * look(f, Y * 2.4 + 20, X * 1.1 - t * 420) + .4 * look(g, Y * 3 + 90, X * 1.7 - t * 620); tail_ = 13 + 42 * look(f, Y * 2.1 + 130, np.zeros_like(X) + 9 - t * 70) * np.clip(1.15 - np.abs(Y) / R, 0, 1); v = np.where(d < thick, 1.25 - .55 * d / np.maximum(1, thick) + .35 * (n - .5), .9 - (d - thick) / np.maximum(4, tail_) + 1.0 * (n - .55)); v = np.where(ins & (d > -.5), v, 0); flame(a, v); a[ins & (d > -.5) & (d < 1.5 - np.abs(Y) / R)] = (*SUN[5], 255); core = ins & (d > thick * .45) & (d < thick * 1.15) & (np.abs(Y) < R * .72); a[core & (n < .72)] = (*NIGHT, 255); fr.append(F(a))
    fk.save(OUT, "fall_shard", fr, 60, pv, True)


def fall_break():
    """The piece breaks on him: a clot of fire that opens, goes on to the left round his body, is torn to rags and cools to black flakes. Pivot = where it met him."""
    W, H, pv = 128, 104, (76, 54); rng = np.random.default_rng(63); yy, xx = np.mgrid[0:H, 0:W]; f, g = field(64, 256, (3, 3)), field(65, 256, (1.3, 1.6)); J = []
    for k in range(9): an = math.pi + (k / 8 - .5) * 2.0 + rng.normal(0, .12); ln = rng.uniform(22, 52) * (1 - .35 * abs(k / 8 - .5)); P, Q = ribbon((pv[0] - 4 + 5 * math.cos(an), pv[1] + 10 * math.sin(an)), (pv[0] + ln * math.cos(an), pv[1] + ln * .9 * math.sin(an)), rng.uniform(-9, 9)); J.append(Rag(P, Q * rng.choice((-1, 1)), .015 + .07 * np.linspace(0, 1, len(P)) ** 1.3, rng.uniform(5, 11), rng.uniform(.18, .3), 200 + k, (H, W), thin=.4, hot=(.6, 1.)[k % 2], climb=(-24, -10), peak=.35))
    ash = Ash(rng, [(pv[0] - rng.uniform(-4, 22), pv[1] + rng.normal(0, 10), -rng.uniform(-60, 260), rng.normal(-30, 100), rng.uniform(0, .08)) for _ in range(74)], 14, (.3, .8), 110)
    def paint(a, t):
        for j in J: j.draw(a, t)
        if t < .2:
            cx, cy = pv[0] - 60 * t, pv[1] - 14 * t; X, Y = xx + .5 - cx, (yy + .5 - cy) * 1.05; r = np.hypot(X, Y); R = 6 + 19 * (1 - (1 - min(1, t / .1)) ** 2.2); n = .62 * look(f, Y * 1.5 + 40, X * 1.5 + t * 170) + .38 * look(g, Y * 1.5, X * 1.5 + t * 260); v = 1.35 - r / R * .95 + 1.15 * (n - .55) - 5.4 * max(0, t - .02); v = np.where(r < R * 1.25, v, 0); hole = v - (1.0 - 6.5 * t); b = a.copy(); flame(b, np.where(hole > .25, .06, v)); m = b[..., 3] > 0; a[m] = b[m]
        ash.draw(a, t)
    sheet("fall_break", (W, H), pv, 0, .8, paint)


def fall_cut():
    """The great cut with the sun in the sword: the night comes down behind a lip of fire, and flames are thrown off its front. Frame 0 is 0.10 s before the blow. Pivot = the rig's base."""
    W, H, pv = 176, 210, (126, 194); rng = np.random.default_rng(71); P, Q, T = edge(RIG, "atk_eclipse_3", "sword_tip", "fist", -.1, .06, pv, 6, stretch=13); rag = Rag(P, Q, T, 36, .4, 72, (H, W), thin=.5, climb=(-8, 14), hot=1.15); lick = Rag(P - Q * .6, -Q, T, 7, .22, 75, (H, W), thin=.32, hot=1., climb=(-20, 4)); ash = Ash(rng, born(rng, P, T, 130, 150), 34, (.4, 1.), 120)
    def paint(a, t): lick.draw(a, t); rag.draw(a, t); ash.draw(a, t, pv[1] - 1)
    sheet("fall_cut", (W, H), pv, -.1, .95, paint, pv[1] + 2)


def fall_sun():
    """Behind the hero: the sun that was in the sword goes off under the floor. A line of light on the ground, a black sun heaves itself half out of it, its corona streaming; it stands a moment; then its light all runs
    to one bead at its edge (the diamond ring), the bead bursts and the night is gone. Pivot = the ground under him."""
    W, H, pv = 262, 186, (131, 168); rng = np.random.default_rng(81); f = field(82, 256, (2, 2)); yy, xx = np.mgrid[0:H, 0:W]
    ash = Ash(rng, [(pv[0] + rng.uniform(-60, 60), pv[1] - rng.uniform(0, 70), rng.normal(0, 60), -rng.uniform(20, 170), rng.uniform(.03, .6)) for _ in range(190)], 14, (.4, .9), 60); bx, by = .5, -.866
    def paint(a, t):
        g = min(1., max(0., t / .11)); g = 1 - (1 - g) ** 2.4; die = min(1., max(0., (t - .5) / .28)); R = 60 * g * (1 + .015 * math.sin(t * 60)); cy = pv[1] + 40 - 62 * g
        if t < .85 and R > 2:
            pw = (.95 + .5 * max(0, 1 - t / .2)) * (1 - die) ** 1.2
            eclipse(a, pv[0], cy, R, t, 83, .5, 2.0, max(.02, pw), False)
            X, Y = xx + .5 - pv[0], yy + .5 - cy; r = np.hypot(X, Y)
            if die > .15:   # the rim goes out from the far side to the bead
                c = (X * bx + Y * by) / np.maximum(1, r); gone = (np.abs(r - R) < 3) & (c < -1.05 + 2.0 * die); a[gone & (r > R)] = 0; a[gone & (r <= R)] = (*NIGHT, 255)
            if t > .72: q = (t - .72) / .13; n = look(f, Y * 2.2, X * 2.2); a[(r < R + 2) & (n < 1.35 * q)] = 0
        if .5 < t < .95:
            q = (t - .5) / .28; s = min(1, q) ** 2 if q < 1 else max(0, 1 - (t - .78) / .17); X, Y = pv[0] + 60 * bx, cy + 60 * by; L = 6 + 44 * s
            for k in range(int(L)):
                z = k / L
                for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(a, X + sx * k * 1.25, Y + sy * k * .8, SUN[5] if z < .45 else SUN[4] if z < .75 else SUN[3])
            for dy in range(int(-5 * s) - 1, int(5 * s) + 2):
                for dx in range(int(-6 * s) - 1, int(6 * s) + 2):
                    if (dx / (5.6 * s + .8)) ** 2 + (dy / (4.6 * s + .8)) ** 2 < 1: put(a, X + dx, Y + dy, SUN[5] if (dx / (4 * s + .6)) ** 2 + (dy / (3.2 * s + .6)) ** 2 < 1 else SUN[4])
        if t < .2:
            L = 122 * min(1, t / .05); w = 2.2 * (1 - t / .2)
            for x in range(int(-L), int(L) + 1): z = 1 - abs(x) / max(1, L); [put(a, pv[0] + x, pv[1] - q, SUN[5] if q == 0 and z > .25 else SUN[4] if z > .12 else SUN[3]) for q in range(int(1 + w * z * 1.8))]
        ash.draw(a, t, pv[1])
    sheet("fall_sun", (W, H), pv, 0, 1.25, paint, pv[1] + 1)


def fall_rift():
    """The floor under him splits: a crooked black mouth with fire deep in it, flames that lick out, slabs stood on end that drop back, stones. Pivot = the ground under him."""
    W, H, pv = 176, 92, (88, 74); rng = np.random.default_rng(91); ST = [(22, 22, 30), (44, 46, 56), (76, 80, 90), (116, 122, 132)]; n = field(92, s=(1, 3)); f, g = field(93, 256, (4, 1.8)), field(94, 256, (1.6, 1.1)); yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - pv[0], yy + .5 - pv[1]
    mid = 5 + 7 * (look(n, X * 0 + 5, X * 2.4) - .5) + X * .03; slabs = [(-50, 13, 7, -.5), (-31, 21, 9, -.32), (-13, 12, 6, -.15), (15, 15, 7, .2), (33, 24, 10, .36), (55, 12, 7, .55)]; C = [(rng.uniform(-46, 46), rng.normal(0, 95), rng.uniform(110, 330), int(rng.integers(2, 6)), rng.uniform(.5, 1.), rng.uniform(-10, 10)) for _ in range(20)]; grit = [(rng.uniform(-54, 54), rng.normal(0, 110), rng.uniform(50, 300), rng.uniform(.3, .85), rng.random()) for _ in range(80)]
    def paint(a, t):
        L = 74 * min(1., (t + .02) / .07); die = min(1., max(0., (t - .55) / .4)); wd = 6.5 * (1 - die) * np.clip(1 - np.abs(X) / max(1, L), 0, 1) ** .7 * (.55 + .8 * look(n, X * 0 + 44, X * 3)); m = np.abs(Y - mid) < wd
        for x0, h0, w0, lean in slabs:   # behind the mouth: broken paving stood up
            u = min(1, (t + .01) / .06) if t < .3 else max(0, 1 - ((t - .3) / .16) ** 2); h = h0 * u
            if abs(x0) > L: continue
            for q in range(int(h)):
                z = q / h0; hw = w0 * (1 - .45 * z) / 2; jag = 1.6 * float(look(n, np.array([x0 * 3.]), np.array([q * 6.]))[0]); cx = pv[0] + x0 + lean * q * 1.3
                for i in range(int(-hw - jag), int(hw + 1)): put(a, cx + i, pv[1] + 3 - q, ST[3] if q >= int(h) - 1 else ST[2] if i < -hw * .3 else ST[1] if i < hw * .5 else ST[0])
        a[m] = (*NIGHT, 255); low = m & (Y - mid > wd - 1.6); a[low] = (*LIP[int(max(0, min(4, 4.6 - 5 * t)))], 255); deep = m & (np.abs(Y - mid) < wd * .42) & (look(g, Y * 3, X * 2 + t * 60) > .55); t < .6 and a.__setitem__(deep, (*LIP[2 if t < .35 else 1], 255))
        if t < .7:   # its fire comes up out of the mouth
            up = mid - Y; tall = (10 + 30 * look(f, X * 0 + 12 + t * 40, X * 2.6 + 3) ** 2) * np.clip(1 - np.abs(X) / max(1, L * .92), 0, 1) ** .6 * min(1, t / .06) * max(0, 1 - t / .7) ** .6; v = 1.0 - up / np.maximum(1, tall) + .9 * (look(g, Y * 2.2 + t * 330, X * 3.4) - .6); b = a.copy(); flame(b, np.where((up > -1) & (up < tall * 1.3) & (tall > 3), v * (1.05 - .5 * t), 0)); k = b[..., 3] > 0; k &= v > .2; a[k] = b[k]
        for x0, vx, vy, s, life, sp in C:
            if not 0 <= t <= life: continue
            x, y = pv[0] + x0 + vx * t, min(pv[1] + 9, pv[1] - vy * t + 640 * t * t); an = sp * t if y < pv[1] + 8.5 else 0; hw, hh = max(1, s * (.6 + .5 * abs(math.cos(an)))), max(1, s * (.35 + .5 * abs(math.sin(an))))
            if t > life - .12: hw, hh = hw * .55, hh * .55
            for yy_ in range(int(-hh), int(hh) + 1):
                for xx_ in range(int(-hw), int(hw) + 1):
                    if abs(xx_ / (hw + .4)) + abs(yy_ / (hh + .4)) < 1.35: put(a, x + xx_, y + yy_, ST[3] if yy_ == int(-hh) else ST[0] if yy_ == int(hh) else ST[2] if xx_ < 0 else ST[1])
        for x0, vx, vy, life, k in grit:
            if t < life: put(a, pv[0] + x0 + vx * t, min(pv[1] + 9, pv[1] - vy * t + 560 * t * t), LIP[4 if t < .15 else 3 if t < .35 else 2] if k < .35 else ST[1 + int(k * 2.9)])
    sheet("fall_rift", (W, H), pv, 0, 1.05, paint)


def fall_gash(): gash("fall_gash", (156, 144), (80, 70), math.radians(112), 48, 6.4, 240, .3, .9, 13, 96)


VAN = ["van_cut", "van_gash", "van_wake", "van_through", "van_nails"]; CLAW = ["claw_sun", "claw_rags", "claw_rend", "claw_floor", "claw_lance", "claw_out"]; FALL = ["fall_drink", "fall_shard", "fall_break", "fall_cut", "fall_sun", "fall_rift", "fall_gash"]
for f in (sys.argv[3:] or VAN + CLAW + FALL): globals()[f]()
