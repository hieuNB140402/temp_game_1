"""The giant of Bastion Verdict: Aldric himself, three times as large. Every part of his rig is enlarged first (Scale3x: hard edges, no blur) and posed after,
so nothing is turned twice. Clip "skill_judgment" (sword held to the sky, then the chop, feet planted); his own colours, a burning rim, his eyes alight.
Usage: python -I giant.py <rig folder>   -> giant.npz beside this file (im, blade: n x h x w x 4; t; foot; eye)"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import men as M  # noqa: E402

N = 3; W, H, OX, GY = 140 * N, 112 * N, 66 * N, 106 * N
RIM, RIM2 = (255, 206, 112), (206, 116, 58)


def scale3(a):
    a = a.copy(); a[a[..., 3] < 128] = 0; k = a.astype(np.int64); v = k[..., 0] | k[..., 1] << 8 | k[..., 2] << 16 | k[..., 3] << 24; p = np.pad(v, 1); g = lambda y, x: p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x]
    A, B, C, D, E, F, G, I, J = (g(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1)); H_ = I; ok = (B != H_) & (D != F); o = np.repeat(np.repeat(v, 3, 0), 3, 1); w = np.where
    o[0::3, 0::3] = w(ok & (D == B), D, E); o[0::3, 1::3] = w(ok & ((D == B) & (E != C) | (B == F) & (E != A)), B, E); o[0::3, 2::3] = w(ok & (B == F), F, E)
    o[1::3, 0::3] = w(ok & ((D == B) & (E != G) | (D == H_) & (E != A)), D, E); o[1::3, 2::3] = w(ok & ((B == F) & (E != J) | (H_ == F) & (E != C)), F, E)
    o[2::3, 0::3] = w(ok & (D == H_), D, E); o[2::3, 1::3] = w(ok & ((D == H_) & (E != J) | (H_ == F) & (E != G)), H_, E); o[2::3, 2::3] = w(ok & (H_ == F), F, E)
    return np.stack([o & 255, o >> 8 & 255, o >> 16 & 255, o >> 24 & 255], -1).astype(np.uint8)


def big(path):
    """A part's picture may already be stored enlarged: bring it to one pixel an art pixel first."""
    a = np.array(Image.open(path).convert("RGBA")); f = 1
    for q in (12, 8, 6, 5, 4, 3, 2):
        h, w = a.shape[:2]
        if h % q == 0 and w % q == 0 and (np.repeat(np.repeat(a[::q, ::q], q, 0), q, 1) == a).all(): f = q; break
    return Image.fromarray(scale3(a[::f, ::f])), 3.0 / f


r = M.r; P = M.P; TEX = {n: big(M.R / p["texture"]) for n, p in P.items()}


def still(an, t, names):
    tr = {q["part"]: M.samp(q["keys"], t) for q in an["tracks"]}; mt = {}; K = r["scale"]

    def mat(n):
        if n not in mt:
            p = P[n]; dx, dy, ro, sx, sy = tr.get(n, (0, 0, 0, 1, 1)); c, s = math.cos(math.radians(ro)), math.sin(math.radians(ro)); pp = P[p["parent"]]["pivot"] if p["parent"] else (0, 0)
            if n in r["hidden"] and n not in tr: sx = sy = 0
            mt[n] = (mat(p["parent"]) if p["parent"] else np.eye(3)) @ np.array([[c * sx, -s * sy, p["pivot"][0] - pp[0] + dx], [s * sx, c * sy, p["pivot"][1] - pp[1] + dy], [0, 0, 1]])
        return mt[n]
    hide = set(); z = {n: P[n]["z"] for n in P}
    for slot, al in r.get("swaps", {}).items():
        sh = slot
        for a, b in an.get("swap", {}).get(slot, []): sh = b if t + 1e-4 >= a else sh
        hide |= set(al) - {sh}
    for n, v in an.get("zt", {}).items():
        for a, b, q in v: z[n] = q if a <= t < b else z[n]
    gx, gy = (v / K for v in r["ground"]); q = M.ART / N; out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); view = np.array([[q, 0, gx - OX * q], [0, q, gy - GY * q], [0, 0, 1.0]]); at = {}
    for n in sorted(P, key=lambda n: z[n]):
        if n in hide or not names(n): continue
        A = np.diag([K, K, 1]) @ mat(n)
        if abs(np.linalg.det(A)) < 1e-6: continue
        p = P[n]; im, e = TEX[n]; I = np.diag([e, e, 1]) @ np.linalg.inv(A @ np.array([[1, 0, p["origin"][0] - p["pivot"][0]], [0, 1, p["origin"][1] - p["pivot"][1]], [0, 0, 1]])) @ np.diag([K, K, 1]) @ view
        a = np.array(im.transform((W, H), Image.AFFINE, tuple(I[:2].ravel()), Image.NEAREST)); a[..., 3] = np.where(a[..., 3] > 127, 255, 0); at[n] = a[..., 3] > 0; out.alpha_composite(Image.fromarray(a))
    return np.array(out), at


def ends(a):
    """The two ends of a sword's picture along its length."""
    y, x = np.nonzero(a[..., 3]); Q = np.stack([x, y], 1).astype(float); c = Q.mean(0); _, v = np.linalg.eigh(np.cov((Q - c).T)); d = v[:, 1]; q = (Q - c) @ d; return c + d * q.min(), c + d * q.max()


sys.path.insert(0, str(HERE.parent / "rig" / "tools")); import aldric_sword as SWD  # noqa: E402
SW = np.array(TEX["blade"][0])[1::3, 1::3]; MODEL = SWD.model(SW, (8.5, 5.0))


def swing(b, near):
    """His own sword drawn afresh at three times its size for the angle at which the rig holds it (aldric_sword): straight edges at any angle."""
    e0, e1 = ends(b)
    if np.hypot(*(e0 - near)) > np.hypot(*(e1 - near)): e0, e1 = e1, e0
    d = (e1 - e0) / np.hypot(*(e1 - e0)); hx, hy = e0 + d * 9.4 * N; a, (px, py) = SWD.draw(MODEL, math.degrees(math.atan2(d[1], d[0])), 330, None, N); o = np.zeros((H + 660, W + 660, 4), np.uint8); X, Y = int(round(hx - px)) + 330, int(round(hy - py)) + 330; o[Y:Y + 330, X:X + 330] = a; return o[330:330 + H, 330:330 + W]


def rim(a, k):
    on = a[..., 3] > 0; e = np.pad(on, 1); up = on & ~e[:-2, 1:-1]; sd = on & (~e[1:-1, :-2] | ~e[1:-1, 2:]); a[..., :3] = (a[..., :3].astype(float) * k + np.array((30, 24, 44)) * (1 - k)).astype(np.uint8); a[sd, :3] = RIM2; a[up, :3] = RIM; a[~on] = 0; return a


if __name__ == "__main__":
    an = r["anims"]["skill_judgment"]; T = [1.20, 1.25, 1.30, 1.36, 1.39, 1.42, 1.433, 1.45, 1.46, 1.467, 1.475, 1.483, 1.492, 1.50, 1.52, 1.55, 1.60]; body, blade, head = [], [], []
    for t in T:
        a, at = still(an, t, lambda n: not n.startswith("blade")); b, _ = still(an, t, lambda n: n.startswith("blade")); y, x = np.nonzero(at["head"]); head.append((x.min(), y.min(), x.max(), y.max())); body.append(rim(a, 0.86)); blade.append(swing(b, np.array(((x.min() + x.max()) / 2, y.max() + 30.0))))
    np.savez_compressed(HERE / "giant.npz", im=np.stack(body), blade=np.stack(blade), t=np.array(T), foot=(OX, GY), head=np.array(head)); print("giant", SW.shape, body[0].shape, len(T), head[0], head[-1])
