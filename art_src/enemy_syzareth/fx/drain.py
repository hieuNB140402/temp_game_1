"""Syzygy, third version: python -I drain.py <rig dir> <out dir> [names]. A hole opens behind him with one thin ring of light, and the place itself runs down into it: with every blow the
world is smaller, wound tighter, further from the hero, until he stands in nothing. Then the moon goes over the sun; the ring comes down, closes on him, and through him the world comes back.
Pivot: the hero's feet.   sg_world_0 .. _6  what is left of the place (0: from 0.50 s of the attack; n: from the blow)      sg_world_7  the dark, sun and moon, and the return (from 1.10 s before the last blow)
  sg_rim_1 .. _6  the six giants, holes in the shape of him      sg_ring  the ring that falls and closes      sg_press_n, sg_taken  over the fighters: the hero is dragged; he is swallowed"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eclipse as E  # noqa: E402
from bend import BLACK, GOLD, SILVER, Pull, hold, press, save_pull  # noqa: E402
from figure import SHOW, field  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import noise  # noqa: E402

OUT, ONLY, sm = E.OUT, E.ONLY, E.sm; W, H, HX, HY = 404, 310, 128.0, 224.0
SX, SY = HX + 114, HY - 66                       # the hole
LEFT = {0: 330, 1: 226, 2: 178, 3: 138, 4: 104, 5: 74, 6: 0}      # how far the world still reaches from it, cells
RAD = {0: 34, 1: 36, 2: 38, 3: 40, 4: 42, 5: 44, 6: 40}
TWIST = {0: 0.35, 1: 0.8, 2: 1.2, 3: 1.7, 4: 2.2, 5: 2.9, 6: 4.0}
CX, CY, BIG = HX + 62, HY - 72, 40.0             # sun and moon


def line_ring(f, x, y, r, w=1.1, heat=1.0, gap=None) -> None:
    d = np.abs(np.hypot(f.x - x, f.y - y) - r); l = f.x < x + 2 * np.sin(f.y * 0.3)
    for tn, h in ((GOLD, l), (SILVER, ~l)):
        for c, k in ((tn[1], 2.1), (tn[2], 1.45), (tn[3], 0.8)): f.put(h & (d < w * k * heat), c)


def drained(R: float, reach: float, tw: float, t: float, flash: float = 0.0):
    """One picture of the world on its way down."""
    f, p = Frame(W, H), Pull(W, H); X, Y = p.x - SX, p.y - SY; d = np.hypot(X, Y) + 1e-6; c, s = X / d, Y / d
    rag = noise(c * 3.1 + 20 + d * 0.012, s * 3.1 + 20 + t * 0.5); fine = noise(c * 11 + 60 + d * 0.02, s * 11 + 60 + t * 1.2); e = reach * (1 + 0.42 * (rag - 0.5) + 0.22 * (fine - 0.5)) if reach < 320 else np.full_like(d, 900.0)
    k = np.clip((d - R) / np.maximum(1, e - R), 0, 1); near = np.clip(1 - (d - R) / 120, 0, 1); src = d + np.clip(d * max(0.0, 300 / max(60, reach) - 1), 0, 104) * (d > R) - 16 * near ** 2
    an = tw * (np.clip(1 - (d - R) / 190, 0, 1) ** 2.2); qx = SX + src * (c * np.cos(an) - s * np.sin(an)); qy = SY + src * (c * np.sin(an) + s * np.cos(an)); p.dx, p.dy = np.clip(qx - p.x, -120, 120), np.clip(qy - p.y, -120, 120); qx, qy = p.x + p.dx, p.y + p.dy
    lane = np.floor((np.arctan2(Y, X) + 0.010 * d) * 26); run = noise(lane * 1.7 + 9, lane * 0 + 3.0); flow = noise(lane * 2.3 + 50, d * 0.05 + t * 6); p.gain = (1 - 0.45 * near) * (1 + 2.6 * near * np.clip((run - 0.60) * 6, 0, 1) * np.clip((flow - 0.35) * 2.5, 0, 1)) * (1 + flash)
    out = d > e
    if reach < 320: p.gain *= 1 + 1.3 * np.clip(1 - (e - d) / 7, 0, 1) * (e > d); out |= (qx < HX - 50) | (qx > HX + 164) | ((qy > HY + 8) & (p.y < HY + 8))
    f.put(out | (d < R), BLACK)
    if R > 2: line_ring(f, SX, SY, R)
    return p, f


def world(n: int) -> None:
    fps = 30.0; fr = []
    if n == 0:
        for k in range(int(2.2 * fps)):
            t = (k + 0.5) / fps; g = sm((t - 0.10) / 0.42); boom = math.exp(-max(0, t - 0.52) * 8) * (t > 0.52); tt = t if t < 1.0 else 1.0 + (k // 2 % 4) / 10
            fr.append(drained(RAD[0] * g * (1 + 0.12 * boom), 330, TWIST[0] * g, tt, 0.35 * boom) if g > 0.02 else (Pull(W, H), None))
    elif n < 6:
        a, b = n - 1, n
        for k in range(int(1.15 * fps)):
            t = (k + 0.5) / fps; u = 1 - math.exp(-t * 11) * (1 + 2 * t); u = 1 if t > 0.46 else u; mix = lambda D: D[a] + (D[b] - D[a]) * u; w = math.exp(-t * 13) * (t < 0.46); p, f = drained(mix(RAD) + 6 * w, mix(LEFT), mix(TWIST) + 0.5 * w, t if t < 0.46 else 0.46 + (k // 2 % 4) / 10, 0.8 * w)
            if t < 0.36: p.wave(HX, HY - 36, 8 + 420 * t, 24, 13 * (1 - t / 0.36), gain=0.7 * (1 - t / 0.36))
            fr.append((p, f))
    else:
        for k in range(int(1.60 * fps)):
            t = (k + 0.5) / fps; u = sm(t / 0.36); R = RAD[5] + (RAD[6] - RAD[5]) * u
            if t < 0.36: fr.append(drained(R + 7 * math.exp(-t * 12), LEFT[5] * (1 - u) + R * 1.02 * u, TWIST[5] + 3 * u, t, 0.6 * math.exp(-t * 9))); continue
            f = Frame(W, H); f.a[:] = (*BLACK, 255); q = 1 - sm((t - 0.66) / 0.24)
            if q > 0.02: line_ring(f, SX, SY, RAD[6] * q, heat=0.6 + 0.4 * q)
            if 0.86 < t < 1.0: z = 1 - (t - 0.86) / 0.14; f.line(SX - 60 * z, SY, SX + 60 * z, SY, 1.5 * z, 0.4, GOLD[3])
            fr.append((Pull(W, H), f))
    save_pull(OUT, "sg_world_%d" % n, hold(fr, 16, 99) if n == 0 else fr, (HX, HY), fps=fps)


def rays(f, x, y, r, t, g) -> None:
    """The crown as it is seen: fine, uneven, longest at the two sides."""
    X, Y = f.x - x, f.y - y; d = np.hypot(X, Y); an = np.arctan2(Y, X); n = noise(np.cos(an) * 6 + 30, np.sin(an) * 6 + 30 + t * 0.4) * 0.6 + noise(np.cos(an) * 19 + 80, np.sin(an) * 19 + 80 - t) * 0.4; L = g * (3 + 30 * np.clip(n - 0.42, 0, 1) * (1 + 1.3 * np.abs(np.cos(an + 0.25)) ** 3)); l = X < 0
    for tn, h in ((GOLD, l), (SILVER, ~l)):
        for c, q in ((tn[0], 1.0), (tn[1], 0.46), (tn[2], 0.18)): f.put(h & (d >= r) & (d < r + L * q), c)


def finale() -> None:
    fps = 30.0; fr = []; T0 = -1.10; full = -0.42
    for k in range(int((1.10 + 1.25) * fps)):
        t = T0 + (k + 0.5) / fps; f, p = Frame(W, H), Pull(W, H)
        if t < 0.225:
            f.a[:] = (*BLACK, 255)
            if t < -0.085:
                on = sm((t - T0) / 0.14); d = np.hypot(f.x - CX, f.y - CY)
                if t < full:      # the sun, plain and white; the moon is only where it is not
                    u = sm((t - T0 - 0.12) / (full - T0 - 0.12)); mx, my = CX + 2.12 * BIG * (1 - u) * 0.95, CY - 2.12 * BIG * (1 - u) * 0.30; r = BIG * on; sun = (d < r); rays(f, CX, CY, r, t, 0.35 * (1 - u) + 0.1); f.put(sun, GOLD[2]); f.put(d < r - 1.6, GOLD[3]); hm = np.hypot(f.x - mx, f.y - my); f.put(sun & (hm < BIG * 1.012), BLACK); f.put(sun & (np.abs(hm - BIG * 1.012) < 0.9) & (hm >= BIG * 1.012), GOLD[1])
                    if u > 0.8: line_ring(f, CX, CY, BIG, heat=0.6 * (u - 0.8) / 0.2)
                else:
                    z = t - full; rays(f, CX, CY, BIG, t, sm(z / 0.10)); f.put(d < BIG, BLACK); line_ring(f, CX, CY, BIG); s = 24 * max(0, 1 - z / 0.22); ox, oy = CX - BIG * 0.80, CY + BIG * 0.60; ax, ay = np.abs(f.x - ox), np.abs(f.y - oy)
                    if s > 1: f.put((ax * ay < s * 0.22) & (ax + ay < s), GOLD[2]); f.put((ax * ay < s * 0.10) & (ax + ay < s * 0.85) | (ax + ay < s * 0.35), GOLD[3])
            fr.append((p, f)); continue
        v = t - 0.225; X, Y = p.x - HX, p.y - (HY - 36); d = np.hypot(X, Y) + 1e-6; c, s = X / d, Y / d; e = (6 + 1150 * v ** 1.15) * (1 + 0.30 * (noise(c * 4 + 20, s * 4 + 20) - 0.5) + 0.22 * (noise(c * 14 + 50, s * 14 + 50) - 0.5)); q = math.exp(-v * 9)      # all of it comes back out of him
        an = 1.5 * q * np.clip(1 - d / 260, 0, 1); src = d * (1 - 0.55 * q); p.dx = np.clip(src * (c * np.cos(an) - s * np.sin(an)) - X, -110, 110); p.dy = np.clip(src * (c * np.sin(an) + s * np.cos(an)) - Y, -110, 110); p.gain = np.minimum(7.5, 1 + 5.5 * math.exp(-v * 7.5) + 3.0 * np.clip(1 - (e - d) / 26, 0, 1) * (v < 0.4))
        if v < 0.5: p.wave(HX, HY - 36, 10 + 560 * v, 36, 30 * (1 - v / 0.5))
        if v > 0.62: p.dx[:] = 0; p.dy[:] = 0; p.gain[:] = 1
        f.put(d > e, BLACK); fr.append((p, f))
    save_pull(OUT, "sg_world_7", hold(hold(fr, 0, 30), 48, 99), (HX, HY), fps=fps)


def ring() -> None:
    """Clock 0 = 0.12 s before the last blow. It falls from the sky round him, stands, and shuts."""
    w, h, ox, oy = 210, 176, 60.0, 146.0; fr = []; x0, y0 = ox + CX - HX, oy + CY - HY; x1, y1 = ox, oy - 34
    for k in range(int(0.52 * 60)):
        t = (k + 0.5) / 60 - 0.12; f = Frame(w, h); u = min(1, max(0, (t + 0.12) / 0.13)) ** 2.0; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; r = BIG - 6 * u if t < 0.04 else 36 * (1 - sm((t - 0.04) / 0.20) ** 1.5)
        for j in (3, 2, 1):      # where it was: one line each
            v = min(1, max(0, (t - 0.022 * j + 0.12) / 0.13)) ** 2.0
            if 0 < v < 1 and t < 0.03: line_ring(f, x0 + (x1 - x0) * v, y0 + (y1 - y0) * v, BIG - 6 * v, 0.5, 0.8)
        if r > 1: line_ring(f, x, y, r, 1.3 + 0.7 * u)
        z = 1 - abs(t - 0.225) / 0.13
        if t > 0.17 and z > 0.08: f.line(x1 - 70 * z, y1, x1 + 70 * z, y1, 2.4 * z, 0.4, GOLD[3]); f.line(x1, y1 - 62 * z, x1, y1 + 34 * z, 2.0 * z, 0.4, GOLD[3])      # a line without length would fill the sheet
        fr.append(f)
    save(OUT, "sg_ring", fr, (ox, oy))


def taken() -> None:
    """Over the fighters, from the last blow: the hero is wound up into the middle of the ring, is not there, and is given back. Pivot: his feet."""
    w, h, cx, cy = 170, 170, 85.0, 140.0; fr = []
    for k in range(int(0.62 * 60)):
        t = (k + 1) / 60; f, p = Frame(w, h), Pull(w, h); X, Y = p.x - cx, p.y - (cy - 34); d = np.hypot(X, Y) + 1e-6; near = np.clip((74 - d) / 14, 0, 1); near = near * near * (3 - 2 * near); q = sm((t - 0.03) / 0.15) ** 1.4 if t < 0.195 else max(0, 1 - (t - 0.195) / 0.09) - 0.22 * math.exp(-max(0, t - 0.285) * 14) * math.sin(max(0, t - 0.285) * 42)
        z = 1 / max(0.05, 1 - 0.95 * q); an = 2.6 * max(0, q) * np.clip(1 - d / 80, 0, 1); src = d * z; mv = np.minimum(src, d + 100); c, s = X / d, Y / d; p.dx = (mv * (c * np.cos(an) - s * np.sin(an)) - X) * near; p.dy = (mv * (c * np.sin(an) + s * np.cos(an)) - Y) * near; p.gain = 1 + 2.0 * max(0, q) * near
        if t < 0.195: gone = (p.y + p.dy > cy + 5) & (p.y < cy + 5) & (near > 0.4) & (q > 0.05) | ((src > d + 100) & (near > 0.4)); f.put(gone, BLACK)
        if 0.16 < t < 0.195: f.put(near > 0.05, BLACK)
        fr.append((p, f))
    save_pull(OUT, "sg_taken", fr, (cx, cy), ground=5.0)


def shade(pose, w, h, M, ox, oy):
    """His own picture, grey: light 0..1 and where he is."""
    from PIL import Image
    from umbra import noise as _  # noqa: F401
    FIG = E.FIG; im = Image.new("L", (w * 2, h * 2), 0); al = Image.new("L", (w * 2, h * 2), 0)
    for n in sorted(FIG.P, key=lambda q: FIG.P[q].get("z", 0)):
        if n in ("core", "ground") or n not in PIC: continue
        a, b, c, d, x, y = FIG.R.matrix(pose, n); o = FIG.moved.get(n, FIG.P[n]["origin"]); px, py = o[0] - FIG.P[n]["pivot"][0], o[1] - FIG.P[n]["pivot"][1]
        G = np.eye(3); G[:2, :2] = M * 2; G[0, 2], G[1, 2] = ox * 2, oy * 2; Q = G @ np.array([[a, b, a * px + b * py + x - FIG.gx], [c, d, c * px + d * py + y - FIG.gy], [0, 0, 1]])
        if abs(np.linalg.det(Q)) < 1e-9: continue
        v = tuple(np.linalg.inv(Q)[:2].flatten()); m = FIG.T[n].transform(im.size, Image.AFFINE, v, Image.NEAREST).point(lambda q: 255 if q > 110 else 0); im.paste(PIC[n].transform(im.size, Image.AFFINE, v, Image.NEAREST), (0, 0), m); al.paste(255, (0, 0), m)
    return np.asarray(im).reshape(h, 2, w, 2).mean((1, 3)) / 255.0, np.asarray(al).reshape(h, 2, w, 2).mean((1, 3)) > 96


def _pictures() -> dict:
    from PIL import Image
    out = {}
    for k, p in E.FIG.P.items():
        i = Image.open(E.RIG / "twin" / p["texture"]).convert("RGBA"); n = E.FIG.d["flicker"]["frames"]; i = i.crop((0, 0, i.width // n, i.height)) if k in E.FIG.d["flicker"]["parts"] else i; out[k] = Image.fromarray(np.asarray(i)[..., :3].max(2))
    return out


PIC = _pictures()
DEEP = {"g": ((7, 4, 3), (34, 17, 7), (78, 42, 14), (140, 84, 28)), "s": ((4, 5, 10), (20, 22, 44), (46, 50, 92), (92, 100, 156))}


RW, RH, RX, RY = 380, 236, 150.0, 214.0      # wide enough that no giant is cut by his sheet


def giant(f, n, t, turn, mir, light, way, tones) -> None:
    """One of the six: his own picture, vast, drowned in the dark, one line of light on the side that faces it."""
    from scipy import ndimage as nd
    spec, _, _, sc, _, _, _ = E.RIM[n]; lead = E.LEAD[n]; a, b, c = [np.array(p, float) for p in way]; FIG = E.FIG
    p = a + (b - a) * (0.42 * sm((t + lead) / (lead * 0.55)) + 0.58 * min(1, max(0, (t + 0.13) / 0.13)) ** 2.4) if t < 0 else b + (c - b) * (1 - math.exp(-t * 14))
    z = 0.92 * sc * SHOW; q = math.radians(turn); M = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]) @ np.diag([-1.0 if mir else 1.0, 1.0]) * z
    pose = FIG.pose(spec); chest = np.array(FIG.R.point(pose, "torso", (-4.0, -36.0))) - (FIG.gx, FIG.gy); o = p + (RX, RY) - M @ chest; l, m = shade(pose, f.a.shape[1], f.a.shape[0], M, *o)
    if n == 4: m = m & (f.y < RY + 4)
    if not m.any(): return
    d = field(m); gone = sm((t - 0.07) / 0.17); e = d - 9 * gone * (0.4 + noise(f.x * 0.12, f.y * 0.12)); s = e > 0; hot = max(0, 1 - abs(t) / 0.10); D = DEEP["g" if tones is GOLD else "s"]; g = nd.gaussian_filter(np.clip(field(nd.binary_closing(m, iterations=2)), -5, 9), 2.2); gy, gx = np.gradient(g); lit = -(gx * light[0] + gy * light[1]) / (np.hypot(gx, gy) + 1e-6)
    v = l * (0.95 + 0.35 * hot) + 0.10 * lit; f.put(s, D[0]); f.put(s & (v > 0.34), D[1]); f.put(s & (v > 0.56), D[2]); f.put(s & (v > 0.80), D[3])
    out = field(nd.binary_closing(m, iterations=2)); rim_ = s & (out < 1.6); f.put(rim_ & (lit > -0.25), tones[1]); f.put(rim_ & (lit > 0.25 - hot), tones[2]); f.put(rim_ & (out < 1.1) & (lit > 0.6 - hot), tones[3])


def rim(n: int) -> None:
    _, turn, mir, _, way, tn, light = E.RIM[n]; tones = GOLD if tn is E.SUN else SILVER; fr = []; v = np.array(way[1], float) - way[0]; go = v / np.hypot(*v)
    for k in range(int((E.LEAD[n] + 0.26) * 60)):
        t = -E.LEAD[n] + (k + 1) / 60; f = Frame(RW, RH)
        if n == 6: giant(f, 6, t, 4, True, (0.9, -0.4), tuple((-x * (0.72 if i == 0 else 1), y) for i, (x, y) in enumerate(way)), SILVER)
        giant(f, n, t, turn, mir, light, way, tones)
        if 0 < t < 0.12: q = 1 - t / 0.12; x, y = RX, RY - 36; L = 95 * min(1, t / 0.03); f.line(x - go[0] * L, y - go[1] * L, x, y, 0.4, 3.6 * q, tones[3]); f.line(x, y, x + go[0] * L * 0.8, y + go[1] * L * 0.8, 3.6 * q, 0.4, tones[3])
        fr.append(f)
    save(OUT, "sg_rim_%d" % n, fr, (RX, RY))


PRESS = {1: (1.24, 0.72), 2: (0.76, 1.24), 3: (1.32, 0.58), 4: (0.78, 1.40), 5: (1.28, 0.68), 6: (0.52, 1.24)}
JOBS = {"finale": finale, "ring": ring, "taken": taken}
for _n in range(7): JOBS["world_%d" % _n] = lambda n=_n: world(n)
for _n in range(1, 7): JOBS["rim_%d" % _n] = lambda n=_n: rim(n)
JOBS["press"] = lambda: [press(OUT, "sg_press_%d_bend" % n, *a) for n, a in PRESS.items()]
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
