"""Water that is water: a small FLIP simulation (particles that carry the sea, a grid that keeps it from being squeezed), painted as pixels. One unit = one cell of the hero's pixel (4.96 pt), x to the right
from the hero, y up from the floor, seconds. `Sea` moves it, `Ink` paints a frame: dark in its belly, streaks that were laid into the water and are drawn out by its own motion, torn foam where it breaks,
silver where the moon is on it."""
import math

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

SEA = [(8, 9, 24), (16, 18, 46), (30, 35, 78), (54, 63, 114), (102, 116, 160), (172, 183, 208), (236, 241, 250)]   # abyss, deep, body, lit, thin water, silver, foam


class Sea:
    def __init__(self, x0, x1, top, seed=0, g=900.0, drag=None):
        self.x0, self.nx, self.ny, self.g, self.rng, self.t, self.drag = x0, int(x1 - x0), int(top), g, np.random.default_rng(seed), 0.0, drag
        self.p = np.zeros((0, 2)); self.v = np.zeros((0, 2)); self.streak = np.zeros(0); self.foam = np.zeros(0); self.age = np.zeros(0); self.wall = np.zeros((self.nx, self.ny), bool)

    def add(self, p, v, streak=None, foam=0.0):
        n = len(p); self.p = np.vstack([self.p, p]); self.v = np.vstack([self.v, v]); self.streak = np.concatenate([self.streak, self.rng.random(n) if streak is None else streak]); self.foam = np.concatenate([self.foam, np.full(n, foam) if np.isscalar(foam) else foam]); self.age = np.concatenate([self.age, np.zeros(n)])

    def keep(self, m): self.p, self.v, self.streak, self.foam, self.age = self.p[m], self.v[m], self.streak[m], self.foam[m], self.age[m]

    def _w(self, q, nx, ny):
        i = np.clip(np.floor(q[:, 0]).astype(int), 0, nx - 2); j = np.clip(np.floor(q[:, 1]).astype(int), 0, ny - 2); a, b = np.clip(q[:, 0] - i, 0, 1), np.clip(q[:, 1] - j, 0, 1); k = i * ny + j
        return np.stack([k, k + ny, k + 1, k + ny + 1]), np.stack([(1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b])

    def _grid(self, q, val, nx, ny):
        k, w = self._w(q, nx, ny); s = np.bincount(k.ravel(), w.ravel(), nx * ny); m = np.bincount(k.ravel(), (w * val).ravel(), nx * ny); return np.where(s > 1e-6, m / np.maximum(s, 1e-6), 0), s > 1e-6

    def step(self, dt, flip=.96, force=None):
        if not len(self.p): self.t += dt; return
        nx, ny = self.nx, self.ny; q = self.p - (self.x0, 0); U, V = (nx + 1, ny), (nx, ny + 1); qu, qv = q - (0, .5), q - (.5, 0)
        u, mu = self._grid(qu, self.v[:, 0], *U); v, mv = self._grid(qv, self.v[:, 1], *V); u0, v0 = u.copy(), v.copy(); v = np.where(mv, v - self.g * dt, v); u, v = u.reshape(U), v.reshape(V)
        if force is not None: force(u, v, dt, self.t)
        if self.drag is not None: self.drag(u, v, dt, self.t)
        c = np.floor(q).astype(int); ok = (c[:, 0] >= 0) & (c[:, 0] < nx) & (c[:, 1] >= 0) & (c[:, 1] < ny); cnt = np.bincount(c[ok, 0] * ny + c[ok, 1], minlength=nx * ny).reshape(nx, ny); fl = (cnt > 0) & ~self.wall
        solid = np.ones((nx + 2, ny + 2), bool); solid[1:-1, 1:-1] = self.wall; solid[0], solid[-1] = False, False; solid[:, -1] = False; solid[0, 0] = solid[-1, 0] = True   # floor and walls stand; the sides and the sky are open
        su = solid[:-1, 1:-1] | solid[1:, 1:-1]; sv = solid[1:-1, :-1] | solid[1:-1, 1:]; u[su] = 0; v[sv] = 0
        idx = -np.ones((nx + 2, ny + 2), int); n = int(fl.sum()); idx[1:-1, 1:-1][fl] = np.arange(n); I, J = np.nonzero(fl); I1, J1 = I + 1, J + 1; diag = np.zeros(n); r, cc = [], []
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = idx[I1 + di, J1 + dj]; diag += ~solid[I1 + di, J1 + dj]; m = nb >= 0; r.append(np.nonzero(m)[0]); cc.append(nb[m])
        div = u[I + 1, J] - u[I, J] + v[I, J + 1] - v[I, J]; div = div - np.clip(cnt[I, J] - 7, 0, 6) * 3.0   # where it is crowded it pushes out
        r, cc = np.concatenate(r), np.concatenate(cc); A = coo_matrix((np.concatenate([np.maximum(diag, 1e-3), -np.ones(len(r))]), (np.concatenate([np.arange(n), r]), np.concatenate([np.arange(n), cc]))), (n, n)).tocsc(); P = np.zeros((nx + 2, ny + 2)); P[1:-1, 1:-1][fl] = splu(A, permc_spec="MMD_AT_PLUS_A").solve(-div)
        wet = np.zeros((nx + 2, ny + 2), bool); wet[1:-1, 1:-1] = fl; du = P[1:, 1:-1] - P[:-1, 1:-1]; dv = P[1:-1, 1:] - P[1:-1, :-1]; au, av = (wet[1:, 1:-1] | wet[:-1, 1:-1]) & ~su, (wet[1:-1, 1:] | wet[1:-1, :-1]) & ~sv; u = np.where(au, u - du, u); v = np.where(av, v - dv, v)
        ku, wu = self._w(qu, *U); kv, wv = self._w(qv, *V); uf, vf = u.ravel(), v.ravel(); pu, pv = (uf[ku] * wu).sum(0), (vf[kv] * wv).sum(0); fu = self.v[:, 0] + ((uf - u0)[ku] * wu).sum(0); fv = self.v[:, 1] + ((vf - v0)[kv] * wv).sum(0); near = cnt.reshape(-1)[np.clip(c[:, 0], 0, nx - 1) * ny + np.clip(c[:, 1], 0, ny - 1)]
        old = self.v; self.v = np.stack([flip * fu + (1 - flip) * pu, flip * fv + (1 - flip) * pv], 1); self.v = np.clip(self.v, -520, 520); self.p = self.p + self.v * dt + self.rng.normal(0, .03, self.p.shape)
        lo = self.p[:, 1] < .05; self.p[lo, 1] = .05; self.v[lo, 1] = np.maximum(0, self.v[lo, 1])
        shock = np.hypot(*(self.v - old).T) / dt; full = gaussian_filter(np.minimum(cnt, 5).astype(float), 1.6).reshape(-1)[np.clip(c[:, 0], 0, nx - 1) * ny + np.clip(c[:, 1], 0, ny - 1)]; sp = np.hypot(*self.v.T)
        self.foam += dt * (5.5 * np.clip((shock - 2600) / 6000, 0, 1.6) + 7 * np.clip((3.0 - full) / 3.0, 0, 1) * np.clip((sp - 90) / 160, 0, 1)); self.foam = np.clip(self.foam - dt * (.55 + .9 * self.foam), 0, 1.4); self.age += dt; self.t += dt
        self.keep((self.p[:, 0] > self.x0 + .5) & (self.p[:, 0] < self.x0 + nx - .5) & (self.p[:, 1] < ny - 1))

    def drain(self, share): self.keep(self.rng.random(len(self.p)) > share)


class Ink:
    """size (w, h) of the sheet, pivot in it = the hero's place on the floor."""
    def __init__(self, size, pivot, x0, moon=(-.45, .89), floor=2):
        self.W, self.H = size; self.pv = pivot; self.x0 = x0; self.moon = moon; self.floor = floor; r = np.random.default_rng(4); self.dith = gaussian_filter(r.random((self.H, self.W)), .7, mode="wrap"); s = self.dith.ravel().argsort().argsort(); self.dith = (s / s.size).reshape(self.H, self.W)

    def splat(self, p, w):
        X, Y = p[:, 0] + self.pv[0] - .5, self.pv[1] - p[:, 1] - .5; o = np.zeros((self.H + 4) * (self.W + 4)); i, j = np.floor(X).astype(int), np.floor(Y).astype(int)
        for dj in range(-1, 3):
            for di in range(-1, 3):
                a, b = i + di, j + dj; k = np.exp(-((a - X) ** 2 + (b - Y) ** 2) / 1.15); m = (a >= -2) & (a < self.W + 2) & (b >= -2) & (b < self.H + 2); o += np.bincount((b[m] + 2) * (self.W + 4) + a[m] + 2, (k * w)[m], len(o))
        return o.reshape(self.H + 4, self.W + 4)[2:-2, 2:-2]

    def frame(self, s: Sea, thr=.62, extra=None):
        a = np.zeros((self.H, self.W, 4), np.uint8)
        if extra is not None and len(extra[0]):   # drops in free flight join the sea in the picture
            class _: pass
            z = _(); z.p, z.v, z.foam, z.streak = np.vstack([s.p, extra[0]]), np.vstack([s.v, extra[1]]), np.r_[s.foam, extra[2]], np.r_[s.streak, np.full(len(extra[0]), .55)]; s = z
        if not len(s.p): return a
        one = np.ones(len(s.p)); D = self.splat(s.p, one); m = D > thr; W_ = np.maximum(D, 1e-6); S = self.splat(s.p, s.streak) / W_; Fm = self.splat(s.p, s.foam) / W_; V = np.hypot(self.splat(s.p, s.v[:, 0]), self.splat(s.p, s.v[:, 1])) / W_
        pad = np.pad(m, 1, mode="edge"); dep = distance_transform_edt(pad)[1:-1, 1:-1]; sm = gaussian_filter(np.pad(m, 1, mode="edge").astype(float), 1.5)[1:-1, 1:-1]; gy, gx = np.gradient(sm); n = np.hypot(gx, gy) + 1e-6; lit = -(gx * self.moon[0] - gy * self.moon[1]) / n   # 1: the surface looks at the moon
        up = np.cumsum(m[::-1], 0)[::-1] * 1.0
        lev = np.full(m.shape, 1); lev[dep > 11] = 0; lev[(dep <= 6) & m] = 2; lev[(dep <= 3.2) & m & (lit > -.2)] = 3
        st = S + .12 * (self.dith - .5); lev[(st > .60) & (dep > 1)] += 1; lev[(st > .72) & (dep > 1) & (dep < 14)] += 1; lev[(st < .36) & (dep > 1)] -= 1
        edge = m & (dep < 1.5); lev[edge & (lit > -.05)] = 5; lev[edge & (lit > .55)] = 6; lev[edge & (lit <= -.05)] = 3; lev[edge & (lit < -.6)] = 1
        fo = Fm + .5 * (self.dith - .5); lev[m & (fo > .34)] = 4; lev[m & (fo > .5)] = 5; lev[m & (fo > .68)] = 6
        drop = m & (sm < .42); lev[drop] = np.maximum(lev[drop], 5)
        lev = np.clip(lev, 0, 6); a[m] = np.concatenate([np.array(SEA, np.uint8), np.full((7, 1), 255, np.uint8)], 1)[lev[m]]; a[int(self.pv[1]) + self.floor:] = 0; return a
