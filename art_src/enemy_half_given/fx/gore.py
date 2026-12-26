"""The blood of the Half-Given (Task 20.183; from Bloodmail's fx/gore.py, nearly black): old, dark, as thick as oil. It has weight: it is flung in fingers that stretch to strings, neck and break into drops; it hangs in ropes that sag and drip; on the stone it lies flat,
and after a while it crawls back to the armour it came from. Everything in cells, x right, y down from the floor (y = 0); seconds. `Ink` paints it: a wet body lit from the upper left, no glowing outline."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter

PIT, DEEP, BODY, WET, THIN, GLINT = (14, 8, 13), (32, 8, 17), (58, 10, 23), (104, 14, 31), (170, 24, 42), (250, 176, 164)
GRAV = 640.0


class Ink:
    """Capsules melt into one another (a smooth union); what is under the skin is shaded."""
    def __init__(self, w, h, x0, y0):
        self.w, self.h, self.x0, self.y0 = w, h, x0, y0; y, x = np.mgrid[0:h, 0:w]; self.X, self.Y = x + .5 - x0, y + .5 - y0; g = gaussian_filter(np.random.default_rng(6).random((h, w)), 1.0, mode="wrap"); self.n = (g - g.min()) / (g.max() - g.min()); g2 = gaussian_filter(np.random.default_rng(9).random((h, w)), 1.7, mode="wrap"); self.n2 = g2.ravel().argsort().argsort().reshape(h, w) / g2.size; self.clear()

    def clear(self): self.S = np.zeros((self.h, self.w))

    def cap(self, p, q, r0, r1, flat=1.0, k=.75):
        if max(r0, r1) < .3: return
        R = max(r0, r1) + 4; a0, a1 = int(max(0, min(p[0], q[0]) - R + self.x0)), int(min(self.w, max(p[0], q[0]) + R + self.x0 + 1)); b0, b1 = int(max(0, min(p[1], q[1]) - R + self.y0)), int(min(self.h, max(p[1], q[1]) + R + self.y0 + 1))
        if a0 >= a1 or b0 >= b1: return
        X, Y = self.X[b0:b1, a0:a1] - p[0], (self.Y[b0:b1, a0:a1] - p[1]) / flat; dx, dy = q[0] - p[0], (q[1] - p[1]) / flat; L = dx * dx + dy * dy; u = np.clip((X * dx + Y * dy) / L, 0, 1) if L > 1e-6 else 0.0
        d = np.hypot(X - dx * u, Y - dy * u) - (r0 + (r1 - r0) * u); self.S[b0:b1, a0:a1] += np.exp(np.clip(-d * min(1, flat * 1.2) / k, -20, 20))

    def dot(self, p, r, flat=1.0): self.cap(p, p, r, r, flat)

    def paint(self, a, k=.75, cold=0.0):
        s = -k * np.log(np.maximum(self.S, 1e-12)); m = s < 0
        if not m.any(): return
        gy, gx = np.gradient(gaussian_filter(np.minimum(s, 3), .6)); n = np.hypot(gx, gy) + 1e-6; lam = (gx * -.5 + gy * -.86) / n; t = -s; core = gaussian_filter(np.where(m, t, 0), 1.2); firm = np.clip(n * 2.2, 0, 1); lam = lam * firm
        c = np.zeros((self.h, self.w, 3), np.uint8); c[:] = BODY; c[(t > 1.5) & (lam < .35)] = DEEP; c[(t > 2.8) & (self.n > .42)] = PIT; c[(lam < -.3) & (t < 1.6)] = PIT; c[(lam < -.3) & (t >= 1.6)] = DEEP; up = (lam > .35) & (t < 1.9); c[up] = WET; c[(lam > .62) & (t < 1.0)] = THIN
        c[(core < .55) & (t < 1.0) & (lam > -.2)] = WET; gl = (lam > .7) & (t > .7) & (t < 1.8) & (core > .9) & (self.n2 > .70); c[gl] = GLINT
        if cold > 0: c[(c == THIN).all(-1) | (c == GLINT).all(-1)] = WET
        a[m, :3] = c[m]; a[m, 3] = 255


class Fling:
    """Fingers of blood: each a string of beads thrown from one place, the first the fastest, so it draws out, necks and breaks."""
    def __init__(self, rng, n, x, y, ang, fan, v, t0=0.0, r=(1.6, 3.4), beads=9, spread=.05, home=None, spin=0.0, drag=1.6):
        self.drag = drag; self.f = []; self.home = home; self.rng = rng
        for i in range(n):
            u = (i + rng.uniform(.0, 1.0)) / n * 2 - 1; g = ang + u * fan + rng.normal(0, .05); big = rng.random() < .45; sp = rng.uniform(*v) * (1 - .3 * abs(u)) * (1 if big else 1.12); b = max(3, int(beads * rng.uniform(.7, 1.5))); R = rng.uniform(*r) * (1.0 if big else .55); q = np.linspace(0, 1, b)
            s0 = sp * (1 - .52 * q ** .8); wav = rng.uniform(.03, .09) * np.sin(q * rng.uniform(4, 9) + rng.uniform(0, 6)) + spin * q; rr = R * (.30 + .9 * rng.random(b) ** 3) * (1 - .45 * q); rr[0] = R * rng.uniform(.8, 1.15); rr = np.maximum(rr, .5)
            self.f.append(dict(p=np.stack([x + rng.uniform(-2, 2) + rng.normal(0, .5, b), y + rng.uniform(-3, 3) + rng.normal(0, .5, b)], 1), v=np.stack([np.cos(g + wav) * s0, np.sin(g + wav) * s0], 1), t=t0 + spread * q + rng.uniform(0, .02), r=rr, down=np.full(b, np.nan), cut=np.zeros(b, bool), snap=rng.uniform(2.6, 7.5, b), when=t0 + rng.uniform(.10, .26, b)))

    def step(self, t, dt):
        for f in self.f:
            on = (f["t"] <= t) & np.isnan(f["down"]); f["v"][on, 1] += GRAV * dt; f["v"][on] *= math.exp(-self.drag * dt); d = np.diff(f["p"], axis=0); L = np.hypot(*d.T) + 1e-6; pull = np.where((on[1:] & on[:-1] & ~f["cut"][1:])[:, None], d / L[:, None] * np.clip(L - 1.5, 0, 9)[:, None] * 16 * dt, 0); f["v"][:-1] += pull; f["v"][1:] -= pull
            f["cut"][1:] |= (L > f.get("snap", np.full(len(f["r"]), 7.0))[1:]) | (t > f.get("when", np.full(len(f["r"]), 1e9))[1:]); f["p"][on] += f["v"][on] * dt; hit = on & (f["p"][:, 1] >= -.6); f["down"][hit] = t; f["p"][hit, 1] = -.4

    def draw(self, ink, t, dry=.5, life=1.0, gather=False):   # gather: what has come apart draws together, a few round drops instead of a row of crumbs
        for f in self.f:
            P, r = f["p"], f["r"]; air = (f["t"] <= t) & np.isnan(f["down"]); d = np.hypot(*np.diff(P, axis=0).T); keep = 1 - np.clip((t - f["t"][0] - life) / .25, 0, 1)
            for i in range(len(P)):
                if gather and f["cut"][i] and (i + 1 >= len(P) or f["cut"][i + 1]):
                    if i % 3: continue
                    r = r.copy(); r[i] = max(1.0, r[i] * 1.35)
                if air[i]:
                    z = float(np.hypot(*f["v"][i])); e = f["v"][i] / max(z, 1) * min(2.2, z * .007); ink.cap(P[i] - e, P[i] + e * .3, r[i] * .5 * keep, r[i] * keep)
                    if i and air[i - 1] and not f["cut"][i]: m = (P[i - 1] + P[i]) / 2; k = min(1.0, 1.7 / max(1.7, d[i - 1])); w = max(.46, min(1.7, .5 * (r[i] + r[i - 1])) * k) * keep; ink.cap(P[i - 1], m, max(w, r[i - 1] * .7 * k), w); ink.cap(m, P[i], w, max(w, r[i] * .7 * k))
                elif not math.isnan(f["down"][i]):
                    s = t - f["down"][i]; x = P[i][0]; wide = r[i] * (.9 + .7 * min(1, s / .1)); crawl = max(0.0, s - dry)
                    if self.home is not None and crawl > 0: h = 150 * crawl * crawl * (.7 + .6 * ((i * 37) % 10) / 10); way = math.copysign(min(abs(self.home - x), h), self.home - x); x += way; wide = r[i] * (1.6 - min(1.0, crawl * 3)); wide *= 0 if abs(self.home - x) < 1.5 else 1; ink.cap((x - math.copysign(min(9, h * .5), way), -.4), (x, -.7 - .5 * math.sin(crawl * 30 + i)), .5, wide * .75, .55)
                    elif self.home is None and crawl > 0: wide *= max(0, 1 - crawl / .3); ink.dot((x, -.2), wide, .38) if wide > .5 else None
                    else: ink.dot((x, -.2), wide, .38)


class Rope:
    """A rope of blood between two moving ends: it sags by its weight, shivers when it is torn tight; lumps wander along it; drops let go of its belly."""
    def __init__(self, rng, a, b, n=30, r=(2.3, 1.5), home=None, drip=26.0):
        self.n = n; u = np.linspace(0, 1, n + 1)[:, None]; self.p = np.array(a) * (1 - u) + np.array(b) * u; self.o = self.p.copy(); self.r = r; self.rng = rng; self.drops = []; self.home = home; self.rate = drip; self.seed = rng.uniform(0, 99); self.pool = Fling(rng, 0, 0, 0, 0, 0, (1, 1), home=home)

    def step(self, t, dt, a, b, slack=.1, tear=0.0):
        a, b = np.array(a, float), np.array(b, float); v = (self.p - self.o) * math.exp(-3.2 * dt); self.o = self.p.copy(); self.p = self.p + v + np.array([0, GRAV * .8 * dt * dt])
        if tear > 0: self.p[1:-1] += self.rng.normal(0, tear * .30, (self.n - 1, 2)) * (1, 1.6)
        L = math.dist(a, b) * (1 + slack) / self.n
        for _ in range(26):
            self.p[0], self.p[-1] = a, b; d = np.diff(self.p, axis=0); l = np.hypot(*d.T) + 1e-6; c = d * ((l - L) / l)[:, None] * .5; self.p[:-1] += c; self.p[1:] -= c
        self.p[0], self.p[-1] = a, b; self.p[:, 1] = np.minimum(self.p[:, 1], -.8)
        if self.rng.random() < self.rate * dt:
            i = int(self.rng.integers(3, self.n - 2)); self.shed(i, t, (self.p[i] - self.o[i]) / dt * .25)
        self.pool.step(t, dt)

    def shed(self, i, t, v, r=None):
        r = self.rng.uniform(.9, 1.7) if r is None else r; self.pool.f.append(dict(p=np.array([self.p[i], self.p[i] - (0, 1.0)]), v=np.array([v, v * .5]), t=np.array([t, t + .03]), r=np.array([r, r * .55]), down=np.full(2, np.nan), cut=np.zeros(2, bool), snap=np.array([5.0, 5.0])))

    def draw(self, ink, t, dry=.3, thick=1.0, wound=True):
        u = np.linspace(0, 1, self.n + 1); lump = .5 + .5 * np.sin(u * 21 + self.seed - t * 15) * np.sin(u * 9.3 - t * 8 + 2); R = (self.r[0] + (self.r[1] - self.r[0]) * u) * (.42 + .95 * lump ** 2.2) * thick
        for i in range(self.n): ink.cap(self.p[i], self.p[i + 1], R[i], R[i + 1])
        L = np.hypot(*(self.p[-1] - self.p[0])); g = np.gradient(self.p, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-6; w = 2.3 * np.sin(u * math.pi) * np.sin(u * L * .17 + self.seed + t * 6); q = self.p + np.stack([-g[:, 1], g[:, 0]], 1) * w[:, None]   # a thinner string winds round it
        for i in range(self.n if wound else 0): ink.cap(q[i], q[i + 1], .55, .55)
        self.pool.draw(ink, t, dry)


STONE = [(24, 25, 32), (52, 56, 66), (92, 98, 110), (142, 149, 158)]


class Rubble:
    """What the glaive breaks out of the floor: slabs and grit that jump, turn over and fall back, and the dust of it, eaten away from the thin places."""
    def __init__(self, rng, n, x, reach, v, dust=14):
        self.c = [(x + rng.uniform(-1, 1) * reach, rng.uniform(-1, 1), rng.uniform(*v), rng.uniform(.9, 4.0) * (1.6 if rng.random() < .15 else 1), rng.uniform(-14, 14), rng.uniform(0, 6.28), rng.uniform(.6, 1.0), int(rng.integers(3, 6))) for _ in range(n)]
        self.d = [(x + rng.uniform(-1, 1) * reach * 1.15, rng.uniform(-60, 60), rng.uniform(10, 46), rng.uniform(4, 9), rng.uniform(0, .06), rng.uniform(.35, .7)) for _ in range(dust)]; g = gaussian_filter(rng.random((256, 256)), 1.7, mode="wrap"); self.f = g.ravel().argsort().argsort().reshape(256, 256) / 65536

    def draw(self, a, ink, t):
        X, Y = ink.X, ink.Y; n = self.f[(Y.astype(int) + int(t * 26)) % 256, X.astype(int) % 256]
        for x, vx, vy, r, late, life in self.d:
            q = (t - late) / life
            if not 0 < q < 1: continue
            e = 1 - math.exp(-5 * q); R = r * (.5 + 1.1 * e); d = np.hypot((X - x - vx * e * .5) / 1.5, Y + R * .5 + vy * e * .4) / R; m = (d < 1) & (n * 1.0 + .35 * (1 - d) > .28 + .85 * q) & (Y < 1); a[m] = (*STONE[1], 255); a[m & (n > .66)] = (*STONE[2], 255)
        for x, sx, v, r, w, p, life, k in self.c:
            if not 0 <= t < life: continue
            vx = sx * v * .55; px, py = x + vx * t, -v * t + .5 * 620 * t * t
            if py > -.5: tt = 2 * v / 620; px, py, an = x + vx * tt, -r * .3, p + w * tt; r = r * max(0, 1 - (t - tt) / .35)
            else: an = p + w * t
            if r < .4: continue
            u, h = X - px, Y - py; c, s_ = math.cos(an), math.sin(an); U, V = u * c + h * s_, (-u * s_ + h * c) * 1.5; m = (np.abs(U) + np.abs(V) * .8 < r * 1.15) & (np.maximum(np.abs(U), np.abs(V)) < r) & (Y < 1); a[m] = (*STONE[1], 255); a[m & (h < -r * .15)] = (*STONE[2], 255); a[m & (h < -r * .5)] = (*STONE[3], 255); a[m & (h > r * .4)] = (*STONE[0], 255)


def flash(a, ink, x, y, ang, L, k, w=1.6):
    """The cut itself: a white line for three frames."""
    if k > 2: return
    c, s = math.cos(ang), math.sin(ang); u = (ink.X - x) * c + (ink.Y - y) * s; v = np.abs(-(ink.X - x) * s + (ink.Y - y) * c); L = L * (.85, 1, .85)[k]; a[(np.abs(u) < L) & (v < w * (1, .8, .45)[k] * np.clip(1 - np.abs(u) / L, 0, 1) ** .6)] = (255, 236, 222, 255)
