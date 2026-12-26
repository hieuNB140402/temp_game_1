"""The Loose Arm since Task 20.183: the arm in flight, the rope of blood that holds it, its two cuts. Usage: python -I loose.py <rig.json> <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools"))
import blood as B  # noqa: E402
import bm_pose as bp  # noqa: E402
import gore  # noqa: E402
import iron as I  # noqa: E402
from rag import Rag  # noqa: E402
from bm_attacks import HOME, LET_GO  # noqa: E402
from fxkit import save  # noqa: E402

FAR = -66.0                      # the hero stands here (reach 330)
S0, E0, W0, GR, TIP, NECK = (40.5, 26.0), (44.2, 31.2), (44.0, 38.6), (43.6, 40.4), (17.0, 57.6), (27.0, 51.0)
HANG = 0.77 - 0.1                # s after the first blow the arm starts home: the second blow is 0.77 s after the first


class Pose:
    def __init__(self, ar): self.a = ar; self.r = bp.Rig({n: p for n, p in ar.P.items()})
    def at(self, clip, t):
        A = self.a.d["anims"][clip]; p = {}
        for tr in A["tracks"]:
            k = tr["keys"]; v = k[-1]
            for a, b in zip(k, k[1:]):
                if a[0] <= t <= b[0]: u = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0]); v = [x + (y - x) * u for x, y in zip(a[:4], b[:4])]; break
            p[tr["part"]] = tuple(v[1:4])
        return p
    def world(self, clip, t, n): x, y, a = self.r.world(self.at(clip, t), n); g = self.a.g; return (x - g[0]) / 6, (y - g[1]) / 6, bp.wrap(a)
    def point(self, clip, t, n, q): x, y, a = self.world(clip, t, n); p = self.a.P[n]["pivot"]; g = self.a.g; vx, vy = bp.rot(q[0] - 33 - (p[0] - g[0]) / 6, q[1] - 61 - (p[1] - g[1]) / 6, a); return np.array([x + vx, y + vy])
    def arm(self, clip, t):
        """the hand's joint, then the turns of glaive, forearm and upper arm"""
        h = self.world(clip, t, "near_hand"); return [h[0], h[1], self.world(clip, t, "glaive")[2], self.world(clip, t, "near_fore")[2], self.world(clip, t, "near_upper")[2]]


def joints(s):
    """state -> shoulder end, elbow, wrist, grip, point of the blade, neck of the blade"""
    w = np.array(s[:2]); e = w - bp.rot(W0[0] - E0[0], W0[1] - E0[1], s[3]); sh = e - bp.rot(E0[0] - S0[0], E0[1] - S0[1], s[4]); g = w + bp.rot(GR[0] - W0[0], GR[1] - W0[1], 0.35 * s[2]); return sh, e, w, g, g + bp.rot(TIP[0] - GR[0], TIP[1] - GR[1], s[2]), g + bp.rot(NECK[0] - GR[0], NECK[1] - GR[1], s[2])


def draw(ar, sh, a, s):
    S, E, W, g, _, _ = joints(s); ar.draw(sh, a, "near_upper", S, s[4], S0); ar.draw(sh, a, "glaive_h2", g, s[2], GR); ar.draw(sh, a, "near_fore_h2", E, s[3], E0); ar.draw(sh, a, "near_hand", W, 0.35 * s[2], W0)


def near(v, ref): return ref + bp.wrap(v - ref)


def wake(keys, t0, t1, ox, oy, W, H, width, life, seed, stretch=0.0):
    T = np.linspace(t0, t1, 260); J = [joints(I.path(keys, t)) for t in T]; P = np.array([j[4] for j in J]); N = np.array([j[5] for j in J]); d = N - P; d /= np.hypot(*d.T)[:, None]; return Rag(P - d * stretch + (ox, oy), d, T, width, life, seed, (H, W), thin=.5, climb=(0, 12)), P, T


def main() -> None:
    ar = I.Armour(Path(sys.argv[1]).parent); o = Path(sys.argv[2]); P = Pose(ar); h1, h2 = (ar.d["anims"][c]["hit"] for c in ("atk_loose_1", "atk_loose_2")); want = sys.argv[3:]
    a0 = P.arm("atk_loose_1", h1 + LET_GO - 0.004); a1 = P.arm("atk_loose_2", h2 + HOME); print("leaves", [round(v, 1) for v in a0], "comes home", [round(v, 1) for v in a1])
    out = [(LET_GO, a0, "l"), (-0.055, (FAR + 34, -43, 78, 60, 104), "l"), (0.0, (FAR + 21, -37, 30, 74, 118), "l"), (0.05, (FAR + 3, -36, -18, 84, 122), "l"), (0.12, (FAR - 20, -42, -62, 88, 112), "l"), (0.24, (FAR - 29, -49, -100, 74, 84), "o"), (0.44, (FAR - 29, -50, -58, 64, 76), "s"), (HANG + 0.1, (FAR - 33, -46, -34, 60, 80), "s")]
    hang = I.path(out, HANG); end = [a1[0], a1[1], near(a1[2], -250), near(a1[3], 40), near(a1[4], 60)]
    back = [(-0.1, hang, "l"), (-0.055, (FAR - 27, -40, -72, 66, 100), "q"), (0.0, (FAR - 14, -34, -136, 70, 122), "l"), (0.045, (FAR + 14, -35, -190, 62, 118), "l"), (0.1, (-20, -41, -232, 50, 92), "l"), (HOME, end, "l")]
    stump = lambda c, t: P.point(c, t, "torso", (40.5, 26.5)); slack = lambda t: float(I.path([(LET_GO, 0.02, "l"), (0.02, 0.03, "l"), (0.16, 0.06, "s"), (0.34, 0.20, "s"), (0.50, 0.24, "s"), (0.62, 0.0, "q"), (2, 0.0, "l")], t)); tear = lambda t: float(I.path([(0.5, 0, "l"), (0.58, 1, "l"), (0.67, 0.5, "l"), (0.8, 0.7, "l"), (1.2, 0.3, "l")], t))
    root = lambda t: stump("atk_loose_1", h1 + t) if t < 0.22 else stump("atk_loose_2", min(t - 0.22, h2 + HOME)); arm = lambda t: I.path(out, t) if t < HANG else I.path(back, t - 0.77)
    if not want or "arm" in want:
        ox, oy, W, H = 124, 104, 170, 110; T0 = LET_GO; half = 0.1; F, K, Z = [], [], []; rng = np.random.default_rng(4); rope = gore.Rope(rng, root(T0), joints(arm(T0))[0], home=2.0, drip=6.0)
        w1, tp, tt = wake(out, -0.095, 0.105, ox, oy, W, H, 8.5, 0.2, 3); w2, tq, tu = wake(back, -0.075, 0.075, ox, oy, W, H, 9.5, 0.24, 8); ink = gore.Ink(W, H, ox, oy); SUB = 4; fl = []
        for pp, uu, off, n in ((tp, tt, 0.0, 3), (tq, tu, 0.77, 4)):   # what the edge throws off as it turns
            vel = np.gradient(pp, uu, axis=0)
            for k in rng.integers(60, 250, n): v = vel[k] * rng.uniform(.06, .34); fl.append((uu[k] + off, gore.Fling(rng, 1, *pp[k], math.atan2(v[1], v[0]), 0, (np.hypot(*v), np.hypot(*v) + 1), uu[k] + off, (.7, 1.7), 4, .02, home=2.0)))
        torn_ = gore.Fling(rng, 2, *stump("atk_loose_2", h2 + HOME), -0.5, 1.2, (60, 190), 0.77 + HOME, (1.0, 2.0), 6, .03, home=2.0); rip = gore.Fling(rng, 1, *root(T0), math.pi - .3, .7, (70, 220), T0, (.8, 1.7), 6, .03, home=2.0)
        N = int(round((0.77 + 0.62 - T0) * 60))
        for k in range(N):
            t = T0 + k / 60; s = arm(t) if t < 0.77 + HOME else None
            for j in range(SUB):
                tt_ = t - (SUB - 1 - j) / 60 / SUB; dt = 1 / 60 / SUB
                if t < 0.77 + HOME: rope.step(tt_, dt, root(max(T0, tt_)), joints(arm(max(T0, tt_)))[0], slack(tt_), tear(tt_))
                else: rope.pool.step(tt_, dt)
                for _, f in fl: f.step(tt_, dt)
                torn_.step(tt_, dt); rip.step(tt_, dt)
            f = I.Sheet(W, H, ox, oy); a, z = f.new(), f.new(); front = t <= half or t >= HANG; d = a if front else z
            ink.clear()
            if s is not None: rope.draw(ink, t, .10)
            else: rope.pool.draw(ink, t, .10)
            ink.paint(d); w1.draw(a, t); w2.draw(a, t - 0.77); ink.clear(); [q.draw(ink, t, .10) for _, q in fl]; torn_.draw(ink, t, .10); rip.draw(ink, t, .10); ink.paint(a)
            if s is not None: draw(ar, f, d, s if t < 0.77 + HOME else P.arm("atk_loose_2", h2 + t - 0.77))
            if k < 1: a[:] = 0                                        # the rig lets go a frame later
            F.append(B.F(a)); K.append(B.F(z))
        cut = int(round((HANG - T0) * 60)); save(o, "arm_out", F[:cut], 60, (ox, oy)); save(o, "arm_hang", K[:cut + 1], 60, (ox, oy)); save(o, "arm_back", F[cut:], 60, (ox, oy))
    if not want or "wound" in want:
        for n, sd, g, y, fg, sp, rr in (("arm_wound", 11, 152, -34, 3, (240, 680), (.8, 1.6)), ("arm_wound_2", 23, -38, -30, 4, (320, 840), (.9, 1.9)), ("arm_spat", 5, -60, -36, 4, (140, 400), (.6, 1.2))):
            rng = np.random.default_rng(sd); W, H, ox, oy = 210, 122, 100, 110; F = []; x = 0 if sd != 5 else 12; ink = gore.Ink(W, H, ox, oy); r = math.radians(g); jets = [gore.Fling(rng, fg, x, y, r, .55 if sd != 5 else 1.1, sp, 0.0, rr, 10, .05, home=66.0, drag=4.2)]; c, s_ = math.cos(r), math.sin(r)
            if sd != 5: jets.append(gore.Fling(rng, 1, x, y, r + math.pi, .8, (50, 150), .01, (.8, 1.4), 5, .04, home=66.0))
            for k in range(78):
                t = k / 60; [q.step(t - (3 - j) / 240, 1 / 240) for j in range(4) for q in jets]; f = I.Sheet(W, H, ox, oy); a = f.new(); ink.clear(); [q.draw(ink, t, .10) for q in jets]
                if sd != 5 and .02 < t < .30: w = 2.0 * (1 - (t - .02) / .28) ** .7; L = 17 if sd == 11 else 21; ink.cap((x - c * L, y - s_ * L), (x, y), .2, w); ink.cap((x, y), (x + c * L, y + s_ * L), w, .2)   # the cut gapes and closes
                ink.paint(a)
                if sd != 5 and k < 3: L = (30, 36, 30)[k]; u = (f.X - x) * c + (f.Y - y) * s_; v = np.abs(-(f.X - x) * s_ + (f.Y - y) * c); w = (1.6, 1.3, .7)[k] * np.clip(1 - np.abs(u) / L, 0, 1) ** .6; a[(np.abs(u) < L) & (v < w)] = (*(255, 236, 222), 255)
                F.append(B.F(a))
            save(o, n, F, 60, (ox, oy))


if __name__ == "__main__": main()
