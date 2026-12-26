"""A breaker for the sea of `sea.py`: it swells out of the floor, runs, rears, curls over (`shape`: drawn by hand, so that the crest is where the blow is), and at `rel` it is let go: from there on it is only
water that falls on somebody. `Wave.run` gives the frames."""
import math

import numpy as np
from sea import Ink, Sea


def ss(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)


def hump(a, back=.75): return np.where(a < 0, np.exp(-(a / .30) ** 2), 1 / (1 + (np.maximum(a, 0) / back) ** 2) ** 1.05)


class Wave:
    def __init__(self, H, t0, rel, hit_x=2., from_x=80., L=30., curl=2.05, seed=1, box=(-54, 150, 116), back=.75, top_v=(-215, -150), base_v=-165, start=.1, back_len=2.6, who="stands", g=1250., fade=0):
        self.__dict__.update(locals()); self.rng = np.random.default_rng(seed); n = int(5.0 * H * L * 1.55); A = np.zeros(0); B = np.zeros(0)
        while len(A) < n: a, b = self.rng.uniform(-.8, back_len, 6000), self.rng.random(6000); k = self.rng.random(6000) < hump(a, back); A, B = np.r_[A, a[k]], np.r_[B, b[k]]
        self.A, self.B = A[:n], B[:n]; self.n = n; y = self.B * hump(self.A, back)
        # the threads of water climb from the foot of the face to the crest and hang down the back
        r = self.rng; w = self.A * 7.5 + 3.4 * y + .9 * np.sin(self.A * 4 + 5 * y); self.st = np.clip(.5 + .42 * np.sin(w * 1.9) + .22 * np.sin(w * 4.3 + 1) + r.normal(0, .08, n), 0, 1)

    def shape(self, t):
        q = np.clip((t - self.t0) / (self.rel - self.t0), 0, 1); g = self.start + (1 - self.start) * ss(q, 0, .62) ** .9; H = self.H * g; h = hump(self.A, self.back); y = self.B * h * H; run = 1 - (1 - q) ** 1.25; crest = self.hit_x + .30 * self.H; x0 = self.from_x + (crest - self.from_x) * run
        x = x0 + self.A * self.L * (.8 + .2 * g); e = y / max(H, 1e-6); x = x - ss(q, .25, .9) * .20 * self.H * ss(e, .2, 1) + ss(q, .3, 1) * .16 * self.H * np.exp(-((e - .38) / .2) ** 2) * np.exp(-np.maximum(self.A, 0) * 2.2)   # it leans, its face hollows
        c = self.curl * ss(q, .34, 1.0) ** 1.15; px, py = x0 - .20 * self.H * ss(q, .25, .9) - .02 * self.H, .66 * H; phi = c * ss(e, .60, .98) * np.exp(-np.maximum(self.A - .12, 0) * 2.4); dx, dy = x - px, y - py; cs, sn = np.cos(phi), np.sin(phi); return np.stack([px + cs * dx - sn * dy, np.maximum(.1, py + sn * dx + cs * dy)], 1)

    def drag(self, X0):
        i0, i1 = int(-6 - X0), int(6 - X0)
        def f(u, v, dt, t):
            if self.who == "stands": k = math.exp(-dt * 20); u[i0:i1 + 1, :44] *= k; v[i0:i1, :44] *= math.exp(-dt * 4)
            u[:, :2] *= math.exp(-dt * 5)
        return f

    def run(self, t1, ink: Ink, spray=1.0, dry=(.28, .5), sub=5, lean=-.12, at_x=None, first=None):
        first = self.t0 if first is None else first
        X0, X1, T = self.box; s = Sea(X0, X1, T, self.seed, g=self.g, drag=self.drag(X0)); r = self.rng; fr = []; free = False; k = 0; self.at = self.rel + .03; self.D = self.crown(spray, self.at, at_x, lean) if spray else None
        while True:
            t = self.t0 + k / 60
            if t > t1: return fr
            if t < self.rel - 1e-6: s.p = self.shape(t); s.v = (s.p - self.shape(t - .004)) / .004; s.streak = self.st; tip = (s.p[:, 1] > .8 * s.p[:, 1].max()); s.foam = np.where(tip, .55 * ss((t - self.t0) / (self.rel - self.t0), .45, 1), 0) * (.6 + .8 * r.random(self.n)); s.age = np.zeros(self.n)
            else:
                if not free:
                    free = True; s.p = self.shape(self.rel); s.v = (s.p - self.shape(self.rel - .012)) / .012; e = ss(s.p[:, 1] / self.H, .3, .9); s.v = np.stack([self.base_v * (1 - e) + np.clip(s.v[:, 0], *sorted((self.top_v[0], 40))) * e, np.clip(s.v[:, 1], self.top_v[1], 60) * e], 1); s.t = self.rel; s.streak = self.st.copy(); self.met(s)
                for _ in range(sub):
                    s.step(1 / 60 / sub)
                if self.fade: s.keep(r.random(len(s.p)) > .30 * (1 - ss(s.p[:, 0], X0 + 2, X0 + self.fade)) ** 2)   # it thins out before the edge of its sheet
                if t > dry[0]: s.drain(.10 * min(1, (t - dry[0]) / dry[1]) + .012)
            if t >= first - 1e-6: fr.append(ink.frame(s, extra=self.fly(self.D, t) if spray and t >= self.at else None))
            k += 1

    def met(self, s):
        """what the one who is hit makes of it at the first touch"""
        x, y = s.p[:, 0], s.p[:, 1]
        if self.who == "shield": k = np.exp(-((x - self.hit_x - 6) / 26) ** 2); s.v[:, 0] = s.v[:, 0] * (1 - 1.9 * k); s.v[:, 1] += k * (90 + 190 * ss(y / self.H, .1, .8)); s.foam = np.clip(s.foam + .35 * k * self.rng.random(len(x)), 0, 1.2)
        elif self.who == "gone": s.v[:, 0] = s.v[:, 0] * 1.25 - 45; s.v[:, 1] -= 60 * ss(y / self.H, .5, 1)

    def crown(self, size, at, x=None, lean=-.12, y=(8, 34)):
        """Where the lip comes down on him the water has nowhere to go but up: fingers of it, thick at the root, fast at the tip, that thin, break into drops and fall. Free flight: lists of (born, x, y, vx, vy, foam)."""
        r = self.rng; D = []; x = self.hit_x if x is None else x; k_ = (self.H / 44) ** .5
        for k in range(max(5, int(13 * size))):
            an = 1.571 - lean + (k / max(4, int(13 * size) - 1) - .5) * 2.5 + r.normal(0, .09); mid = 1 - abs(an - 1.571 + lean) * .55; sp = (235 + 190 * r.random()) * mid * k_; n = int(r.uniform(90, 190)); born = at + r.uniform(0, .045) + abs(an - 1.571) * .02; x0 = x + 11 * (1.571 - an) + r.normal(0, 2); y0 = r.uniform(*y) * (1 - .3 * abs(an - 1.571)); u = np.sort(r.random(n)) ** .85
            D.append(np.stack([born + .05 * (1 - u), x0 + r.normal(0, 2.0, n) * (1.25 - u), y0 + r.normal(0, 1.8, n) * (1.25 - u), np.cos(an + r.normal(0, .035, n)) * sp * (.3 + .7 * u), np.sin(an + r.normal(0, .035, n)) * sp * (.3 + .7 * u), .12 + .85 * u ** 2 * r.random(n)], 1))
        n = int(130 * size); an = r.normal(1.571 - lean, .75, n); sp = r.uniform(60, 480, n) * k_ * np.clip(1.1 - .5 * np.abs(an - 1.571), .3, 1); D.append(np.stack([at + r.uniform(0, .07, n), x + r.normal(0, 7, n), r.uniform(y[0], y[1] + 8, n), np.cos(an) * sp, np.sin(an) * sp, np.full(n, 1.)], 1)); return np.concatenate(D)

    @staticmethod
    def fly(D, t, g=1100., air=1.5):
        q = t - D[:, 0]; m = q >= 0; D, q = D[m], q[m]; e = (1 - np.exp(-air * q)) / air; x, y = D[:, 1] + D[:, 3] * e, D[:, 2] + D[:, 4] * e - .5 * g * q * q; m = y > -.5; return np.stack([x, y], 1)[m], np.stack([D[:, 3], D[:, 4] - g * q], 1)[m], D[:, 5][m]
