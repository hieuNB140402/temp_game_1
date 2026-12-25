"""The Loose Arm: the arm in flight, its cord, its two cuts. Usage: python -I loose.py <rig.json> <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools"))
import blood as B  # noqa: E402
import bm_pose as bp  # noqa: E402
import iron as I  # noqa: E402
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


def main() -> None:
    ar = I.Armour(Path(sys.argv[1]).parent); o = Path(sys.argv[2]); P = Pose(ar); h1, h2 = (ar.d["anims"][c]["hit"] for c in ("atk_loose_1", "atk_loose_2"))
    a0 = P.arm("atk_loose_1", h1 + LET_GO - 0.004); a1 = P.arm("atk_loose_2", h2 + HOME); ga = a0[2]; print("leaves", [round(v, 1) for v in a0], "comes home", [round(v, 1) for v in a1])
    # out: blade up, round and down through him; past him it turns over and hangs, blade towards his back
    out = [(LET_GO, a0, "l"), (-0.055, (FAR + 34, -43, 78, 60, 104), "l"), (0.0, (FAR + 21, -37, 30, 74, 118), "l"), (0.05, (FAR + 3, -36, -18, 84, 122), "l"), (0.12, (FAR - 20, -42, -62, 88, 112), "l"), (0.24, (FAR - 29, -49, -100, 74, 84), "o"), (0.44, (FAR - 29, -50, -58, 64, 76), "s"), (HANG + 0.1, (FAR - 33, -46, -34, 60, 80), "s")]
    hang = I.path(out, HANG); end = [a1[0], a1[1], near(a1[2], -250), near(a1[3], 40), near(a1[4], 60)]
    back = [(-0.1, hang, "l"), (-0.055, (FAR - 27, -40, -72, 66, 100), "q"), (0.0, (FAR - 14, -34, -136, 70, 122), "l"), (0.045, (FAR + 14, -35, -190, 62, 118), "l"), (0.1, (-20, -41, -232, 50, 92), "l"), (HOME, end, "l")]
    stump = lambda c, t: P.point(c, t, "torso", (40.5, 26.5)); tight = lambda t: float(I.path([(LET_GO, 0.2, "l"), (0.0, 0.75, "l"), (0.12, 1.0, "l"), (0.3, 0.45, "s"), (0.48, 0.35, "s"), (0.6, 1.0, "q"), (1, 1.0, "l")], t))
    ox, oy, W, H = 124, 102, 158, 110; T0 = LET_GO; F, K = [], []
    sw = np.linspace(-0.09, 0.115, 60); jt = [joints(I.path(out, t)) for t in sw]; tip, neck = np.array([j[4] for j in jt]), np.array([j[5] + (j[3] - j[5]) * 0.35 for j in jt]); half = 0.1
    for k in range(int(round((HANG - T0 + 0.0) * 60)) + 1):
        t = T0 + k / 60; f, b = I.Sheet(W, H, ox, oy), None; a, z = f.new(), f.new(); s = I.path(out, t); J = joints(s); d = z if t > half else a; root = stump("atk_loose_1", h1 + t) if t < 0.22 else stump("atk_loose_2", t - 0.22)
        if t > half + 0.02: I.cord(f, d, [root, J[0]], 2.4, 1.3, t, tight(t))
        else: I.cord(f, d, [root, J[0]], 2.4, 1.3, t, tight(t), thorn=t > -0.05)
        if t < 0.4: I.swath(f, a, tip, neck, sw, t, 0.26, 1.15, 3)
        draw(ar, f, d, s)
        if k < 1: a[:] = 0                                        # the rig lets go a frame later
        F.append(B.F(a)); K.append(B.F(z))
    save(o, "arm_out", F[:int((0.42 - T0) * 60)], 60, (ox, oy)); save(o, "arm_hang", K, 60, (ox, oy))
    F = []; sw = np.linspace(-0.075, 0.07, 60); jt = [joints(I.path(back, t)) for t in sw]; tip, neck = np.array([j[4] for j in jt]), np.array([j[5] + (j[3] - j[5]) * 0.35 for j in jt])
    for k in range(int(0.62 * 60)):
        t = -0.1 + k / 60; f = I.Sheet(W, H, ox, oy); a = f.new(); root = stump("atk_loose_2", h2 + min(t, HOME)); I.swath(f, a, tip, neck, sw, t, 0.3, 1.25, 8)
        if t < HOME + 0.012: s = I.path(back, t) if t < HOME else P.arm("atk_loose_2", h2 + t); I.cord(f, a, [root, joints(s)[0]], 2.6, 1.5, t, 1.0); draw(ar, f, a, s)
        if t > HOME: I.torn(f, a, stump("atk_loose_2", h2 + t), (t - HOME) / 0.24, -28, 60, 5, 17, 5, 2.8)          # shut into its socket
        F.append(B.F(a))
    save(o, "arm_back", F, 60, (ox, oy))
    for n, sd, size, g, y in (("arm_wound", 11, 30, 152, -34), ("arm_wound_2", 23, 40, -38, -30)):       # the first cut goes away from him and down, the second comes back and up
        F = []
        for k in range(26): f = I.Sheet(112, 92, 56, 76); a = f.new(); I.torn(f, a, (0, y), k / 25, g, 34, 5, size, sd, 4.0 if sd == 11 else 5.0); F.append(B.F(a))
        save(o, n, F, 60, (56, 76))


if __name__ == "__main__": main()
