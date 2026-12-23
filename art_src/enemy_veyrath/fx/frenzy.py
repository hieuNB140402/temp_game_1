"""Vengeful Frenzy, 60 fps: python -I frenzy.py <out dir> [names]
  fz_wound1..4_back/_front  a cut that lands: a black rent torn across the hero the way the blade went, smoke pouring from it, the wronged dead flung out, one more of
                            them each time (0.75 s; pivot = the hero's feet)
  fz_cleft_back/_front      the last blow splits the floor: Twin Black Scythes' chasm with black fire (1.5 s; same pivot)
  fz_maw_back/_front        it lands: all of them rise as one skull behind him, its jaw shuts on him and it goes to smoke (1.15 s; same pivot)
  bone_ward_back/_front     the shield of soul bone: ribs and skulls circling him in smoke (1.6 s loop; pivot = its middle)"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground as g  # noqa: E402
import soul as s  # noqa: E402
from fxkit import INK, Frame, save  # noqa: E402

OUT, FPS = g.OUT, 60.0
K, V, B = g.PINK, g.VIO, g.ABYSS
RIM, DIM, BONE, SHADE = s.RIM, s.DIM, s.BONE_V, s.BONE_S
clamp, ease = s.clamp, s.ease


def wound(i, a, L, bend, seed):
    """a: the way the blade went (degrees, 0 = right, 90 = down)."""
    r = np.random.default_rng(seed)
    w, h, cx, gy = 170, 150, 85.0, 128.0
    y0, q = gy - 55, math.radians(a)
    ux, uy = math.cos(q), math.sin(q)
    puffs = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(10, 40), r.uniform(4, 9), r.uniform(0.0, 0.14)) for _ in range(20)]
    drops = [(r.uniform(-0.8, 0.8), q + r.uniform(-0.8, 0.8), r.uniform(60, 190), r.uniform(0.2, 0.5)) for _ in range(20)]
    heads = [(q + v, d) for v, d in ((-0.15, 46), (0.55, 40), (-0.8, 42), (1.15, 38))[:i]]
    nick = r.uniform(-1, 1, 40)
    noise = r.uniform(0, 1, (h, w))
    bk, ft = [], []
    for k in range(int(0.75 * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(w, h), Frame(w, h)
        cl = [(cx + p * L * 0.8 * ux + n * d * 0.35 * -uy + ux * d * 0.6 * ease(t / 0.5), y0 + p * L * 0.8 * uy + n * d * 0.35 * ux + uy * d * 0.5 * ease(t / 0.5) - 24 * t, R * clamp((t - t0) * 12), (t - t0) / 0.6 if t > t0 else -1)
              for p, n, d, R, t0 in puffs]
        s.smoke(b, cl[:15], noise)
        for n, (d, far) in enumerate(heads):
            u = (t - 0.02 * n) / 0.62
            if 0.03 < u < 1 and (u < 0.72 or k % 2):
                e = ease(u); x, y = cx + far * 1.35 * e * math.cos(d), y0 + far * 1.1 * e * math.sin(d) - 10 * u
                s.wraith(b, x, y, 0.72, t + n, 1 if math.cos(d) >= 0 else -1, clamp((u - 0.45) / 0.55), u > 0.5, n)
        run, thin = clamp(t / 0.045), 1 - ease((t - 0.1) / 0.5)
        X, Y = f.x - cx, f.y - y0
        p, n = (X * ux + Y * uy) / L, -X * uy + Y * ux
        c = n - bend * (1 - p * p)                                                          # the rent, bowed like the blade's way
        rag = np.interp(np.clip(p, -1, 1), np.linspace(-1, 1, 40), nick)
        wd = 7.5 * np.sqrt(np.clip(1 - p * p, 0, 1)) * (0.35 + 0.65 * thin) + 1.3 * rag * (np.abs(p) < 0.96)
        on = (np.abs(p) < 1) & (p < -1 + 2 * run) & (t < 0.62 or (noise[:f.a.shape[0], :f.a.shape[1]] > (t - 0.62) * 8))
        if i == 3:                                                                          # the spike: a star torn round the hole, longest the way it went
            on = np.zeros_like(on)
            for m, col in ((2.4, INK), (0.6, RIM), (-1.0, B)):
                for z in range(9):
                    aa = q + 2 * math.pi * z / 9 + 0.12 * nick[z]; l = (34 if z == 0 else 15 + 9 * abs(nick[z + 9])) * run * (0.4 + 0.6 * thin)
                    if 7 * thin + m > 0.6 and l > 2 and t < 0.66: f.line(cx, y0, cx + l * math.cos(aa), y0 + 0.9 * l * math.sin(aa), 7 * (0.4 + 0.6 * thin) + m, max(0.4, m), col)
            if t < 0.17: f.put(np.hypot(X, Y) < 3.4, g.WHITE if t < 0.07 else K)
            elif t < 0.4: f.put(np.hypot(X, Y) < 2.0, V)
        for m, col in ((1.8, INK), (0.4, RIM), (-1.1, B)): f.put(on & (np.abs(c) < wd + m), col)
        if t < 0.3: f.put(on & (np.abs(c) < (1.5 if t < 0.09 else 0.8)) & (np.abs(p) < 0.86), g.WHITE if t < 0.07 else K if t < 0.17 else V)
        s.smoke(f, cl[15:], noise)
        for at, d, v, life in drops:
            if t < life:
                x, y = cx + at * L * 0.7 * ux + v * t * math.cos(d), y0 + at * L * 0.7 * uy + v * t * math.sin(d) + 190 * t * t
                f.put((np.abs(f.x - x) < 1.6) & (np.abs(f.y - y) < 1.6), INK); f.put((np.abs(f.x - x) < 0.8) & (np.abs(f.y - y) < 0.8), RIM if t < life * 0.6 else DIM)
        bk.append(b); ft.append(f)
    save(OUT, "fz_wound%d_back" % i, bk, FPS, (cx, gy)); save(OUT, "fz_wound%d_front" % i, ft, FPS, (cx, gy))


def cleft():
    """ground.cleft in the colours of the dead."""
    keep = {n: getattr(g, n) for n in ("WHITE", "PALE", "PINK", "MAG", "VIO", "DEEP", "FIRE", "ASH", "save")}
    g.WHITE, g.PALE, g.PINK, g.MAG, g.VIO, g.DEEP, g.FIRE = K, V, V, RIM, DIM, (40, 18, 56), s.DARKFIRE
    g.ASH = ((22, 10, 32), (44, 24, 60), (78, 48, 102))
    g.save = lambda out, name, *a: save(out, "fz_" + name, *a)
    g.cleft()
    for n, v in keep.items(): setattr(g, n, v)


TONE = [INK, (28, 13, 40), (52, 28, 72), (84, 56, 108), (126, 100, 146), (178, 156, 194)]


def lit(z, solid, seed, gain=1.0):
    """A height field turned into pixels: light from the upper left, six tones, cavities black, a dark outline."""
    zz = z * gain
    gy_, gx_ = np.gradient(zz)
    n = np.sqrt(gx_ ** 2 + gy_ ** 2 + 1)
    l = (0.52 * gx_ + 0.62 * gy_ + 0.58) / n                 # the height falls away from the light: brighter where it rises toward the lower right
    grain = np.repeat(np.repeat(np.random.default_rng(seed).uniform(-1, 1, (z.shape[0] // 2 + 1, z.shape[1] // 2 + 1)), 2, 0), 2, 1)[:z.shape[0], :z.shape[1]]
    v = l + 0.07 * grain
    out = np.zeros((*z.shape, 4), np.uint8)
    for lo, c in zip((-9, 0.02, 0.24, 0.46, 0.68, 0.9), TONE): out[solid & (v > lo)] = (*c, 255)
    near = np.zeros_like(solid)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (0, 2), (2, 0), (0, -2), (-2, 0)): near |= np.roll(np.pad(solid, 2), (dy, dx), (0, 1))[2:-2, 2:-2]
    out[near & ~solid] = (*INK, 255)
    return out


def dome(X, Y, cx, cy, rx, ry, h):
    return h * np.sqrt(np.clip(1 - ((X - cx) / rx) ** 2 - ((Y - cy) / ry) ** 2, 0, 1))


def cone(X, Y, x0, y0, x1, y1, r0, r1, ring=0.0):
    """A horn or a tooth: a tapering round bar, ringed."""
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
    t = np.clip(((X - x0) * ux + (Y - y0) * uy) / L, 0, 1)
    d = np.hypot(X - x0 - t * L * ux, Y - y0 - t * L * uy); R = r0 + (r1 - r0) * t
    return np.sqrt(np.clip(R * R - d * d, 0, None)) * (1 + ring * np.sin(t * L * 1.1))


def skulls():
    """The upper skull (y = 0 at the roots of its teeth) and the lower jaw (y = 0 at its rim), each centred on x = 0 in a 170 x 150 picture (origin 85, 110)."""
    Y, X = np.mgrid[0:150, 0:170].astype(float); X -= 84.5; Y -= 110
    z = dome(X, Y, 0, -54, 45, 38, 44)
    z = np.maximum(z, dome(X, Y, 0, -22, 27, 30, 36))                                         # the face
    z = np.maximum(z, dome(X, Y, 0, -4, 25, 13, 32))                                          # the teeth's ridge
    for sg in (-1, 1):
        z = np.maximum(z, dome(X, Y, sg * 29, -27, 13, 8, 33))                                # cheekbone
        z = np.where(z > 0, z + 1.1 * cone(X, Y, sg * 5, -43, sg * 36, -55, 7.0, 4.0), z)   # an angry brow
        for a, b in (((36, -72), (54, -80)), ((54, -80), (66, -94)), ((66, -94), (69, -104))):
            f0 = {36: 10, 54: 7.4, 66: 4.2}[a[0]]; f1 = {54: 7.4, 66: 4.2, 69: 0.8}[b[0]]
            z = np.maximum(z, cone(X, Y, sg * a[0], a[1], sg * b[0], b[1], f0, f1, 0.16) * 1.5)
    solid = z > 0.6
    hole = np.zeros_like(solid)
    for sg in (-1, 1):
        u = sg * X
        hole |= (((u - 18.5) / 12.5) ** 2 + ((Y + 36) / 10) ** 2 < 1) & (Y > -47 + 0.42 * (6 - u) * -1 * -1 + 6)
        hole |= ((u - 23) / 5.5) ** 2 + ((Y + 13) / 7) ** 2 < 1                                # hollow cheeks
    hole |= (np.abs(X) < 5.5 - 0.5 * np.abs(Y + 17)) & (np.abs(X) > 0.6)
    img = lit(z, solid, 5)
    img[hole & solid] = (*INK, 255)
    r = np.random.default_rng(9)
    fr = Frame(170, 150)
    for x, y, a, n in ((-16, -88, 1.2, 4), (9, -84, 1.9, 5), (30, -70, 2.2, 3), (-33, -62, 0.6, 3)):   # cracks
        for _ in range(n):
            x1, y1 = x + 6 * math.cos(a), y + 6 * math.sin(a); fr.line(84.5 + x, 110 + y, 84.5 + x1, 110 + y1, 1.5, 1.1, INK); x, y, a = x1, y1, a + r.choice((-0.7, 0.7))
    m = (fr.a[..., 3] > 0) & solid; img[m] = fr.a[m]
    top = img
    for n in range(-4, 5):
        L = 15 - 0.9 * abs(n) + (9 if abs(n) == 3 else 0); x0 = n * 5.7
        zt = cone(X, Y, x0, -3, x0 * 0.96, L, 3.3, 0.5) * 1.6
        t = lit(zt, zt > 0.4, 11 + n); m = t[..., 3] > 0; top[m] = t[m]
    z = np.zeros_like(X)                                                                      # the jaw: a horseshoe seen a little from above
    arc = [(47 * math.cos(a), 15 * math.sin(a)) for a in np.linspace(math.pi * 1.04, -0.04 * math.pi, 15)]
    for (x0, y0), (x1, y1) in zip(arc, arc[1:]): z = np.maximum(z, cone(X, Y, x0, y0 + 4, x1, y1 + 4, 8.5, 8.5) * 1.4)
    z = np.maximum(z, dome(X, Y, 0, 21, 17, 10, 18))
    low = lit(z, z > 0.6, 17)
    for n in range(1, 14):
        x0, y0 = arc[n]; L = 11 + (9 if n in (4, 10) else 0)
        zt = cone(X, Y, x0, y0, x0 * 0.95, y0 - L, 3.4, 0.5) * 1.6
        t = lit(zt, zt > 0.4, 31 + n); m = t[..., 3] > 0; low[m] = t[m]
    return top, low


def stamp(F, img, x, y, keep):
    """img's origin (85, 110) put at (x, y)."""
    H, W = F.a.shape[:2]; X, Y = int(round(x)) - 85, int(round(y)) - 110
    y0, y1, x0, x1 = max(0, Y), min(H, Y + 150), max(0, X), min(W, X + 170)
    if y1 <= y0 or x1 <= x0: return
    part = img[y0 - Y:y1 - Y, x0 - X:x1 - X]
    m = (part[..., 3] > 0) & keep[y0:y1, x0:x1]
    F.a[y0:y1, x0:x1][m] = part[m]


def maw():
    """The upper skull towers behind him; the lower jaw comes up in front and shuts."""
    r = np.random.default_rng(311)
    w, h, cx, gy = 220, 220, 110.0, 194.0
    END, SHUT = 1.15, 0.2
    puffs = [(r.uniform(0, 6.28), r.uniform(20, 86), r.uniform(7, 15), r.uniform(0, 0.12), r.uniform(10, 60)) for _ in range(52)]
    noise = r.uniform(0, 1, (h, w))
    rag = np.random.default_rng(3).uniform(0, 1, (h // 3 + 2, w // 3 + 2)); rag = np.repeat(np.repeat(rag, 3, 0), 3, 1)[:h, :w] * 0.6 + noise * 0.4
    top, low = skulls()
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(w, h), Frame(w, h)
        up = ease(t / 0.13); gone = clamp((t - 0.44) / 0.46)
        bite = clamp((t - 0.13) / (SHUT - 0.13)) ** 2
        shake = 1.5 * math.sin(t * 95) * (SHUT < t < SHUT + 0.14)
        cl = [(cx + d * ease(t / 0.55) * math.cos(a), gy - 34 + 0.55 * d * ease(t / 0.55) * math.sin(a) - rise * t, R * clamp((t - t0) * 10), (t - t0) / 0.95 if t > t0 else -1) for a, d, R, t0, rise in puffs]
        s.smoke(b, cl[:26], noise)
        ty = gy - 78 * up + 26 * bite - 18 * gone
        keep = (rag + 0.35 * (b.y - ty + 60) / 100 > gone * 1.5 - 0.12) & (b.y < gy)          # it goes to smoke from the horns down
        stamp(b, top, cx + shake, ty, keep)
        if gone < 0.6:
            for sg in (-1, 1):
                X = b.x - cx - shake - sg * 18; Y = b.y - ty + 34; d = np.hypot(X, Y * 1.25)
                b.put(keep & (d < 4.4), V); b.put(keep & (d < 2.4), K)
                for i in range(5):                                                         # hate burning out of the sockets
                    q = (t * 3.2 + i * 0.2) % 1.0
                    b.put(keep & (np.abs(X - sg * (4 + 13 * q)) < 1.7 * (1 - q) + 0.4) & (np.abs(Y + 5 + 12 * q - 2 * math.sin(9 * t + i)) < 1.7 * (1 - q) + 0.4), V if q < 0.5 else RIM)
        s.smoke(b, cl[26:36], noise)
        jy = gy + 30 - 32 * ease(t / 0.13) - 8 * bite + 20 * gone
        stamp(f, low, cx + shake, jy, (rag > gone * 1.4 - 0.12) & (f.y < gy + 22))
        s.smoke(f, [(x, y + 34, R * 0.7, u) for x, y, R, u in cl[36:]], noise)
        bk.append(b); ft.append(f)
    save(OUT, "fz_maw_back", bk, FPS, (cx, gy)); save(OUT, "fz_maw_front", ft, FPS, (cx, gy))


def ward():
    r = np.random.default_rng(331)
    w, h, cx, cy, N = 170, 150, 85.0, 76.0, 96
    noise = r.uniform(0, 1, (h, w))
    puffs = [(r.uniform(0, 6.28), r.uniform(0.86, 1.1), r.uniform(-44, 44), r.uniform(6, 11), int(r.integers(1, 3)), r.uniform(0, 1)) for _ in range(44)]
    bk, ft = [], []
    for k in range(N):
        c = 2 * math.pi * k / N
        b, f = Frame(w, h), Frame(w, h)
        for F, near in ((b, False), (f, True)):
            q = []
            for a, d, y, R, n, ph in puffs:
                th = a + c; u = (ph + n * k / N) % 1.0
                if (math.sin(th) > 0) == near: q.append((cx + 62 * d * math.cos(th), cy + y + 14 * math.sin(th) - 12 * u, R * min(1, u * 5) * (0.7 if near else 1), 0.12 + 0.88 * u))
            s.smoke(F, q, noise)
        for i in range(8):                                                                  # ribs: bowed staves, turning about him
            th = 2 * math.pi * i / 8 + c / 4 * 1.0
            near = math.sin(th) > 0; F = f if near else b
            x, fw = cx + 60 * math.cos(th), 3.0 + 2.2 * abs(math.sin(th))
            z = 10 * math.sin(th); lift = 2 * math.sin(c + i * 1.7)
            for m, col in ((2.0, INK), (0.0, BONE if near else DIM), (-1.8, SHADE if near else (52, 28, 72))):
                pts = [(x + math.cos(th) * 9 * (1 - (v / 3.5) ** 2) * 1.0 - (1.2 if m < -1 else 0) * -1, cy + z + v * 11 + lift) for v in np.linspace(-3.5, 3.5, 9)]
                for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
                    e0, e1 = 1 - (abs(j - 4) / 4.6) ** 2, 1 - (abs(j + 1 - 4) / 4.6) ** 2
                    if fw * max(e0, e1) + m > 0.5: F.line(*p0, *p1, max(0.5, fw * e0 + m), max(0.5, fw * e1 + m), col)
        for i in range(4):
            th = 2 * math.pi * (i + 0.5) / 4 - c / 2 * 0 + c / 4 * 1.0 * 1
            y = cy + 14 * math.sin(th) + (-30 if i % 2 else 22) + 3 * math.sin(c + i)
            s.ghoul(f if math.sin(th) > 0 else b, cx + 70 * math.cos(th), y, math.cos(th) > 0, math.sin(th) <= 0)
        bk.append(b); ft.append(f)
    save(OUT, "bone_ward_back", bk, FPS, (cx, cy), True); save(OUT, "bone_ward_front", ft, FPS, (cx, cy), True)


JOBS = {"wound1": lambda: wound(1, -62, 50, 9, 301), "wound2": lambda: wound(2, 112, 54, 10, 303), "wound3": lambda: wound(3, 180, 52, 0, 305), "wound4": lambda: wound(4, -118, 56, -10, 307),
        "cleft": cleft, "maw": maw, "ward": ward}
if __name__ == "__main__":
    for n in sys.argv[2:] or JOBS: JOBS[n]()
