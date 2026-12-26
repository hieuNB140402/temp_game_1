"""Headstone in earth and stone (Task 20.183), the stone itself as headstone.py draws it: tomb_held, tomb_hole_back / _front (torn out of the floor, earth pouring off its foot), tomb_fly (earth and moss shed behind it),
tomb_bite (it has reached him and cracks), tomb_burst (it holds together a moment longer, parts, and two great halves come down), tomb_cut (parried), tomb_past (dodged: it breaks on the floor behind him).
python -I tomb.py <rig.json> <vfx dir> [names]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import earth as e  # noqa: E402
import headstone as hs  # noqa: E402
import lay  # noqa: E402
import stone as st  # noqa: E402
from rigpath import RigPath  # noqa: E402

ga, FLY = hs.ga, hs.FLY


def piece(s, k, x, y, a, light, part=0, keep=1.0, floor=1e9) -> None:
    """The headstone or half of it; `keep` under 1 eats it away."""
    if keep >= 1: hs.grave(s, k, x, y, a, light, part, floor); return
    q = st.Sheet(s.w, s.h, 1, 60); hs.grave(q, 0, x, y, a, light, part, floor); m = (q.f[0][..., 3] > 0) & (e.SOFT[s.y.astype(int) % 256, s.x.astype(int) % 256] < keep); s.f[k][m] = q.f[0][m]


class Half:
    """Half of the stone, falling: it lands with all its weight, tips once and lies there."""
    def __init__(self, part, x, y, vx, vy, a, w, floor, t0): self.p, self.x, self.y, self.vx, self.vy, self.a, self.w, self.f, self.t0, self.down = part, x, y, vx, vy, a, w, floor, t0, None

    def step(self, t, dt):
        if t < self.t0 or self.down is not None and self.vy == 0: return
        self.vy += e.G * dt; self.x += self.vx * dt; self.y += self.vy * dt; self.a += self.w * dt
        if self.y > self.f and self.vy > 0:
            first = self.down is None; self.y = self.f; self.down = self.down or t; self.vy = -0.16 * self.vy if first else 0.0; self.vx *= 0.3; self.w *= 0.25


def held(o, r) -> None:
    n = int((ga.FREE_3 - ga.OUT_3) * 60) + 1; B = hs.BASE; q = np.random.default_rng(50); m = 70; g = e.Grains(q, m, (0, 1), (0, 1), (-25, 25), (-30, 10), end=(9, 10), big=0.4, moss=0.12); T = np.sort(q.uniform(0.3, n / 60 - 0.1, m))
    for i, t in enumerate(T): x, y, _ = hs.middle(r, ga.OUT_3 + t); g.p[i] = (x + q.uniform(-9, 9), (y + 12) / e.CS, 0); g.t[i] = t; g.end[i] = t + q.uniform(0.3, 0.6)

    def draw(s, k, t_):
        t = ga.OUT_3 + t_; x, y, a = hs.middle(r, t); hs.grave(s, k, B[0] + x, B[1] + y, a, 0 if t < -0.9 else 1, floor=B[1] + 2 if t < -1.0 else 1e9); g.draw(s, k, *B, t_)
    s = e.film(n, 150, 160, B, g.step, draw); st.save(o, "tomb_held", s, B)


def hole(o, r) -> None:
    n = 110; cx, cy = 115, 72; hx = -22
    for side in ("back", "front"):
        q = np.random.default_rng(61); back = side == "back"; g = e.Grains(q, 120, (hx - 14, hx + 14), (-8, 10), (-120, 120), (50, 210), t0=(0, 0.03), end=(0.45, 0.8), moss=0.1); g2 = e.Grains(q, 170, (hx - 11, hx + 11), (-6, 8), (-85, 85), (60, 190), t0=(0.32, 0.4), end=(0.75, 1.2), moss=0.12); D = lay.low(q, 11, hx - 16, hx + 16, 32, y=-3 if back else 1) + lay.low(q, 9, hx - 14, hx + 14, 24, 0.33, y=-3 if back else 1)
        F = e.Fall(q, [(t0, (hx + x, -2, z), (x * 6, -v, 0), h) for t0, x, z, v, h in ((0, -10, 5, 140, (2.4, 1.8, 1.8)), (0, 9, -5, 150, (2.0, 1.6, 1.6)), (0.34, -8, -6, 160, (3.0, 2.2, 2.2)), (0.34, 10, 6, 145, (2.6, 2.0, 1.9)), (0.36, 2, -8, 180, (1.8, 1.4, 1.4)))], 1.0)

        def draw(s, k, t):
            shut = 1 - np.clip((t - 1.55) / 0.22, 0, 1); w = min(1.0, 0.45 + t * 1.6)
            if back: e.pit(s, k, cx, cy, hx - 13 * w, hx + 13 * w, -7, 8, (2.0 + 4.5 * min(1.0, max(0.0, t - 0.3) / 0.08)) * shut)
            e.puffs(s, k, cx, cy, t, D); F.draw(s, k, cx, cy, t, not back); g.draw(s, k, cx, cy, t, not back); g2.draw(s, k, cx, cy, t, not back)
            if not back: up = min(1.0, max(0.0, t - 0.36) / 0.12) * shut; e.heap(s, k, cx, cy + 3, hx - 25, hx - 6, 4.6 * up, 20, (1 - shut) * 8); e.heap(s, k, cx, cy + 3, hx + 5, hx + 24, 3.8 * up, 90, (1 - shut) * 8)
        s = e.film(n, 215, 96, (cx, cy), lambda t, dt: (g.step(t, dt), g2.step(t, dt), F.step(t, dt)), draw); st.save(o, "tomb_hole_" + side, s, (cx, cy))


def fly(o, r) -> None:
    a0 = hs.middle(r, ga.FREE_3)[2]; n = int(FLY * 60) + 2; cx, cy = 42, 46; q = np.random.default_rng(70); m = 90; g = e.Grains(q, m, (-6, 12), (-1, 1), (60, 190), (-20, 60), t0=(0, FLY), end=(0, 1), big=0.36, moss=0.2); g.p[:, 1] = q.uniform(-13, 13, m); g.end = g.t + q.uniform(0.14, 0.34, m)
    D = [(t, 6, q.uniform(-7, 7), q.uniform(45, 75), q.uniform(-4, 8), q.uniform(3.5, 6), q.uniform(0.14, 0.24)) for t in np.linspace(0, FLY, 15)]

    def step(t, dt):                                                   # there is no floor under this sheet
        on = g.t <= t; g.v[on, 1] += e.G * dt; g.p[on] += g.v[on] * dt
    def draw(s, k, t): e.puffs(s, k, cx, cy, t, D, thin=0.12); hs.grave(s, k, cx, cy, a0 - 440 * k / n, 1); [s.dot(k, cx + p[0], cy + p[1], st.LEAF if mo else e.SOIL[c], w, 1) for p, t0, en, w, c, mo in zip(g.p, g.t, g.end, g.w, g.c, g.m) if t0 <= t < en]
    s = e.film(n, 130, 92, (cx, cy), step, draw); st.save(o, "tomb_fly", s, (cx, cy))


def last(r) -> float: return hs.middle(r, ga.FREE_3)[2] - 440 * (FLY * 60) / (int(FLY * 60) + 2)


CR = [[(0, 0), (-5, -4), (-8, -3), (-13, -7)], [(0, 0), (4, 5), (10, 4), (14, 8)], [(0, 0), (3, -5), (2, -10)], [(0, 0), (-3, 4), (-2, 9)]]


def bite(o, r) -> None:
    n = 20; cx, cy = 45, 42; a = last(r); q = np.random.default_rng(71); g = e.Grains(q, 46, (-12, 4), (0, 3), (-140, 60), (-40, 110), t0=(0, 0.1), end=(0.2, 0.4), big=0.4, moss=0.15); g.p[:, 1] = q.uniform(-44, -28, 46) / e.CS

    def draw(s, k, t):
        x = cx - min(4, k) + (k % 2 if k > 3 else 0); hs.grave(s, k, x, cy, a, 1)
        for c in CR: st.crack(s, k, [(x + u, cy + v) for u, v in c], min(1.0, k / 6), 0.0)
        g.draw(s, k, cx, cy + 38, t)
    s = e.film(n, 90, 92, (cx, cy), g.step, draw); st.save(o, "tomb_bite", s, (cx, cy))


def burst(o, r) -> None:
    n = 72; cx, cy = 122, 66; fl = 38; a = last(r); q = np.random.default_rng(8); T = 0.05; f = fl / e.CS; end = 0.95
    H = [Half(1, -4, -3, -95, -105, a, -210, fl - 6, T), Half(-1, -2, 3, 44, -40, a, 150, fl - 6, T)]
    F = e.Fall(q, [(T, (x, -f + y, z), (vx, -v, 0), h) for x, y, z, vx, v, h in ((-7, -5, 6, -150, 120, (4.4, 3.2, 3.0)), (6, -7, 3, 110, 130, (3.8, 3.0, 2.6)), (-3, -9, -5, -50, 170, (3.0, 2.4, 2.2)), (8, 2, 7, 150, 60, (2.8, 2.2, 2.0)), (-10, 3, 2, -210, 60, (2.4, 1.9, 1.8)), (2, 6, 8, 20, 90, (2.2, 1.8, 1.6)), (-6, -8, -3, -110, 190, (1.8, 1.5, 1.4)))], end - 0.1)
    m = 170; g = e.Grains(q, m, (-11, 9), (-6, 8), (-190, 150), (-40, 170), t0=(0, T + 0.03), end=(0.4, 0.9), big=0.4, moss=0.12); g.p[:, 1] = -f + q.uniform(-10, 10, m)
    D = [(T * q.random(), q.uniform(-8, 6), q.uniform(-7, 7), q.uniform(-46, 34), q.uniform(-4, 14), q.uniform(5, 8.5), q.uniform(0.26, 0.48)) for _ in range(12)]; E = []

    def step(t, dt):
        for h in H:
            was = h.down; h.step(t, dt)
            if was is None and h.down is not None: E.extend([(t + q.uniform(0, 0.04), h.x + d, fl - 1, d * 3.4, q.uniform(3, 9), q.uniform(4, 7), q.uniform(0.3, 0.5)) for d in (-9, -6, -3, 0, 3, 6, 9)])
        F.step(t, dt); g.step(t, dt)

    def draw(s, k, t):
        e.puffs(s, k, cx, cy, t, D); keep = 1 - max(0.0, t - end) / 0.22
        F.draw(s, k, cx, cy + fl, t, False)
        for h in H: piece(s, k, cx + h.x, cy + h.y, h.a, 1 if t < 0.25 else 0, h.p, keep)
        if t < T:
            for c in CR: st.crack(s, k, [(cx - 4 + u, cy + v) for u, v in c], 1.0, 0.0)
        F.draw(s, k, cx, cy + fl, t, True); g.draw(s, k, cx, cy + fl, t); e.puffs(s, k, cx, cy, t, E)
    s = e.film(n, 235, 122, (cx, cy), step, draw); st.save(o, "tomb_burst", s, (cx, cy))


def halves(o, r) -> None:
    """Parried: cut across; one half goes over him, the other past his feet, and they drop behind him."""
    n = 62; cx, cy = 180, 84; fl = 38; q = np.random.default_rng(56); a = last(r); f = fl / e.CS; end = 0.78; H = [Half(1, 0, -3, -190, -150, a, -330, fl - 6, 0), Half(-1, 0, 3, -120, 10, a, 200, fl - 6, 0)]; m = 90; g = e.Grains(q, m, (-6, 6), (-5, 6), (-190, 40), (-30, 130), end=(0.35, 0.7), big=0.4, moss=0.14); g.p[:, 1] = -f + q.uniform(-9, 9, m); E = []

    def step(t, dt):
        for h in H:
            was = h.down; h.step(t, dt)
            if was is None and h.down is not None: E.extend([(t + q.uniform(0, 0.04), h.x + d, fl - 1, d * 3.6, q.uniform(3, 9), q.uniform(4, 7), q.uniform(0.3, 0.45)) for d in (-9, -6, -3, 0, 3, 6, 9)])
        g.step(t, dt)

    def draw(s, k, t):
        for h in H: piece(s, k, cx + h.x, cy + h.y, h.a, 1 if t < 0.2 else 0, h.p, 1 - max(0.0, t - end) / 0.22)
        g.draw(s, k, cx, cy + fl, t); e.puffs(s, k, cx, cy, t, E)
        if k < 4: s.put(k, np.abs((s.x - cx) * 0.5 + (s.y - cy) * 0.87) < (1.8 - k * 0.4) * np.clip(1 - np.hypot(s.x - cx, s.y - cy) / 32, 0, 1), st.WHITE)
    s = e.film(n, 250, 130, (cx, cy), step, draw); st.save(o, "tomb_cut", s, (cx, cy))


def past(o, r) -> None:
    """Dodged: it goes on, digs into the floor behind him and breaks there under its own weight."""
    n = 64; cx, cy = 170, 60; fl = 38; T = 0.13; x = -520 * T; q = np.random.default_rng(9); end = 0.8; g = e.Grains(q, 170, (x - 14, x + 12), (-8, 9), (-170, 90), (50, 210), t0=(T, T + 0.03), end=(0.55, 0.95), moss=0.1); D = lay.low(q, 13, x - 16, x + 14, 40, T, y=fl); H = [Half(1, x - 4, fl - 14, -60, -90, -270, -140, fl - 6, T), Half(-1, x + 3, fl - 12, 30, -40, -270, 110, fl - 6, T)]
    F = e.Fall(q, [(T, (x + a_, -4, z), (vx, -v, 0), h) for a_, z, vx, v, h in ((-8, 5, -120, 150, (3.8, 2.8, 2.6)), (7, -4, 70, 130, (3.2, 2.4, 2.2)), (-3, -7, -60, 190, (2.6, 2.0, 1.9)), (4, 8, 40, 170, (2.0, 1.6, 1.5)), (-11, -2, -190, 100, (1.8, 1.4, 1.4)))], end)

    def draw(s, k, t):
        if t < T: hs.grave(s, k, cx - 520 * t, cy + 150 * t + 700 * t * t, -150 - 900 * t, 1); return
        shut = 1 - np.clip((t - end) / 0.2, 0, 1); e.pit(s, k, cx, cy + fl, x - 14, x + 12, -7, 7, 4 * shut); F.draw(s, k, cx, cy + fl, t, False)
        for h in H: piece(s, k, cx + h.x, cy + h.y, h.a, 0, h.p, shut if shut < 1 else 1.0)
        F.draw(s, k, cx, cy + fl, t, True); e.puffs(s, k, cx, cy, t, D); g.draw(s, k, cx, cy + fl, t)
    s = e.film(n, 235, 118, (cx, cy), lambda t, dt: (g.step(t, dt), F.step(t, dt), [h.step(t, dt) for h in H]), draw); st.save(o, "tomb_past", s, (cx, cy))


ALL = {"held": held, "hole": hole, "fly": fly, "bite": bite, "burst": burst, "cut": halves, "past": past}
if __name__ == "__main__":
    R = RigPath(sys.argv[1])
    for n_ in sys.argv[3:] or ALL: ALL[n_](Path(sys.argv[2]), R)
