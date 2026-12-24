"""The end of Syzygy, on half cells (his own fineness, px 2.48): python -I ending.py <rig dir> <out dir> [names]. Pivot: the hero's feet (undone: his chest).
  dawn  the dark breaks as glass does      undone  the hole where the hero was, that breaks with it"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import Frame, save  # noqa: E402
from umbra import MOON, SUN, VOID, noise, west  # noqa: E402

OUT, ONLY = Path(sys.argv[2]), sys.argv[3:]
W, H, HX, HY = 444, 356, 108.0, 320.0      # the arena in half cells
TAU = math.tau
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, u)))


def ramp(t: tuple) -> np.ndarray:
    """The six tones as eleven, dark to light, for things that are round."""
    k = [VOID] + list(t); out = []
    for a, b in zip(k, k[1:]): out += [a, tuple((x + y) // 2 for x, y in zip(a, b))]
    return np.array(out[1:] + [k[-1]], np.uint8)


R_SUN, R_MOON = ramp(SUN), ramp(MOON)


# ------------------------------------------------------------------ glass
def split(poly: list, p, n) -> tuple:
    """A convex pane cut by the line through p with normal n."""
    a, b = [], []; d = [(q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1] for q in poly]
    for i, q in enumerate(poly):
        j = (i + 1) % len(poly)
        (a if d[i] >= 0 else b).append(q)
        if d[i] * d[j] < 0: u = d[i] / (d[i] - d[j]); m = (q[0] + (poly[j][0] - q[0]) * u, q[1] + (poly[j][1] - q[1]) * u); a.append(m); b.append(m)
    return a, b


area = lambda p: abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2
mid = lambda p: (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))


def fracture(rect: list, c, seed: int, rays: int, rings: list) -> list:
    """Glass struck at c: long cracks run out from the blow, shorter ones join them, long panes snap again across. Returns the panes."""
    r = np.random.default_rng(seed); wedges = []; an = sorted(TAU * (i + r.uniform(-0.42, 0.42)) / rays for i in range(rays))
    for i in range(rays):
        a0, a1 = an[i], an[(i + 1) % rays] + (TAU if i == rays - 1 else 0); p = split(rect, c, (-math.sin(a0), math.cos(a0)))[0]; p = split(p, c, (math.sin(a1), -math.cos(a1)))[0] if len(p) > 2 else p
        if len(p) > 2: wedges.append((p, (a0 + a1) / 2))
    out = []
    for p, a in wedges:
        for R in rings:
            R = R * r.uniform(0.72, 1.32); q = a + r.uniform(-0.62, 0.62); far, near = split(p, (c[0] + R * math.cos(a), c[1] + R * math.sin(a)), (math.cos(q), math.sin(q)))
            if len(near) > 2: out.append(near)
            p = far
            if len(p) < 3: break
        if len(p) > 2: out.append(p)
    for _ in range(3):
        nxt = []
        for p in out:
            m = mid(p); D = math.hypot(m[0] - c[0], m[1] - c[1]); lim = 260 + 9.0 * D
            if area(p) > lim * r.uniform(0.7, 1.7):
                e = max(range(len(p)), key=lambda i: math.dist(p[i], p[(i + 1) % len(p)])); dx, dy = p[(e + 1) % len(p)][0] - p[e][0], p[(e + 1) % len(p)][1] - p[e][1]; q = math.atan2(dy, dx) + r.uniform(-0.75, 0.75); a, b = split(p, (m[0] + r.uniform(-0.2, 0.2) * dx, m[1] + r.uniform(-0.2, 0.2) * dy), (math.cos(q), math.sin(q))); nxt += [x for x in (a, b) if len(x) > 2]
            else: nxt.append(p)
        out = nxt
    return out


class Pane:
    def __init__(self, p, c, r, when, w):
        self.m = mid(p); self.p = [(x - self.m[0], y - self.m[1]) for x, y in p]; self.D = math.hypot(self.m[0] - c[0], self.m[1] - c[1]); self.a = area(p); s = math.sqrt(self.a); d = (self.m[0] - c[0]) / (self.D + 1), (self.m[1] - c[1]) / (self.D + 1)
        self.t0 = when(self.D) + r.uniform(0, 0.13) + min(0.08, s / 900); k = r.uniform(30, 120) * math.exp(-self.D / 170); self.v = (d[0] * k + r.uniform(-18, 18), d[1] * k * 0.7 - r.uniform(0, 36)); self.spin = r.uniform(-1, 1) * 150 / (14 + s); self.turn = r.uniform(-1, 1) * 260 / (16 + s); self.ax = r.uniform(0, math.pi); self.sun = self.m[0] < c[0] + w; self.z = r.uniform(0.9, 1.25); self.g = r.random(); self.hair = r.random() < 0.35

    def at(self, z: float) -> tuple:
        """Its corners z s after it came loose, and how squarely it faces us (1 .. 0 edge on .. -1)."""
        ease = min(1.0, z / 0.10); th = self.turn * z * ease; co = math.cos(th); q = self.spin * z * ease; ca, sa = math.cos(self.ax), math.sin(self.ax); cq, sq = math.cos(q), math.sin(q); big = 1 + (self.z - 1) * min(1, z * 1.6); X, Y = self.m[0] + self.v[0] * z * 2, self.m[1] + self.v[1] * z * 2 + 860 * z * z * (0.35 + 0.65 * ease); out = []
        for x, y in self.p:
            u, v = (x * ca + y * sa) * co, -x * sa + y * ca; x, y = (u * ca - v * sa) * big, (u * sa + v * ca) * big; out.append((X + x * cq - y * sq, Y + x * sq + y * cq))
        return out, co, th


def draw(g, pane: Pane, z: float, h: int) -> None:
    pts, co, th = pane.at(z); tn = R_SUN if pane.sun else R_MOON
    if min(p[1] for p in pts) > h + 4: return
    C = lambda i: (*[int(v) for v in tn[i]], 255); thick = 1.4 + 1.8 * abs(math.sin(th)); face = abs(co)
    lit = math.exp(-((th * 1.0 + pane.g * 2.2 - 1.5) / 0.22) ** 2)      # for a moment it throws the light at us
    side = [(x + thick * 0.8, y + thick) for x, y in pts]
    if len(pts) > 2: g.polygon(side, fill=C(3 if face > 0.3 else 5)); g.polygon(pts, fill=(C(7) if lit > 0.75 else C(5) if lit > 0.4 else C(2) if lit > 0.12 else (*VOID, 255)))
    if lit <= 0.4 and pane.a > 240 and face > 0.35:      # a dull reflection lies across the larger panes
        L = math.sqrt(pane.a); m = mid(pts); n = (0.8, 0.6); a = split(pts, (m[0] - n[0] * L * (0.30 - 0.5 * pane.g), m[1] - n[1] * L * (0.30 - 0.5 * pane.g)), n)[0]; b = split(a, (m[0] - n[0] * L * (0.12 - 0.5 * pane.g), m[1] - n[1] * L * (0.12 - 0.5 * pane.g)), (-n[0], -n[1]))[0] if len(a) > 2 else []
        if len(b) > 2: g.polygon(b, fill=C(1))
    for i in range(len(pts)):      # the broken edge catches light only where it looks up and left
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % len(pts)]; L = math.hypot(xb - xa, yb - ya) + 1e-6; nx, ny = (yb - ya) / L, -(xb - xa) / L; q = nx * -0.6 + ny * -0.8; q = q if area(pts) == 0 or sum(pts[j][0] * pts[(j + 1) % len(pts)][1] - pts[(j + 1) % len(pts)][0] * pts[j][1] for j in range(len(pts))) > 0 else -q
        if q > 0.25: g.line([(xa, ya), (xb, yb)], fill=C(9 if q > 0.8 else 7), width=1)
        elif q > -0.3: g.line([(xa, ya), (xb, yb)], fill=C(4), width=1)


def cracks(g, panes: list, reach: float, age: float, c) -> None:
    """The panes still in place: hairlines, brighter near the blow and where the crack is just running."""
    for p in panes:
        pts = [(x + p.m[0], y + p.m[1]) for x, y in p.p]; tn = R_SUN if p.sun else R_MOON
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]; da, db = math.dist(a, c), math.dist(b, c)
            if min(da, db) > reach: continue
            if max(da, db) > reach: u = (reach - min(da, db)) / (abs(da - db) + 1e-6); a, b = (a, b) if da < db else (b, a); b = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            run = reach - max(da, db); v = 10 if run < 30 and age < 0.4 else (9 if min(da, db) < 60 else 7 if (int(a[0]) + int(a[1])) % 3 else 5); g.line([a, b], fill=(*[int(q) for q in tn[v]], 255), width=1)
        if p.hair and p.D < reach - 20 and len(pts) > 3: g.line([pts[0], mid(pts)], fill=(*[int(q) for q in tn[4]], 255), width=1)


def dust(f: Frame, D: list, t: float) -> None:
    for x, y, t0, vx, vy, sz, ph, sun in D:
        z = t - t0
        if z < 0: continue
        X, Y = int(x + vx * z), int(y + vy * z + 420 * z * z)
        if not (0 <= X < f.a.shape[1] - 1 and 0 <= Y < f.a.shape[0] - 1): continue
        s = math.sin(z * 30 + ph); f.a[Y:Y + sz, X:X + sz] = (*(R_SUN if sun else R_MOON)[10 if s > 0.7 else 7 if s > -0.2 else 3], 255)


def dawn() -> None:
    """From 0.3 s after the blow. Silence; one crack, a star round the place he struck; it runs on through the whole dark; it hangs a moment; then it lets go, from the middle outwards. 24 fps."""
    fps = 24.0; c = (HX, HY - 82.0); r = np.random.default_rng(5); fr = []; when = lambda D: 0.70 + 0.34 * min(1.0, D / 380) ** 0.8
    P = [Pane(p, c, r, when, 90) for p in fracture([(-6, -6), (W + 6, -6), (W + 6, H + 6), (-6, H + 6)], c, 11, 15, [20, 46, 84, 136, 205])]; P.sort(key=lambda p: -p.D)
    D = [(q.m[0] + r.uniform(-20, 20), q.m[1] + r.uniform(-20, 20), q.t0 + r.uniform(0, 0.05), r.uniform(-50, 50), r.uniform(-70, 20), 1 if r.random() < 0.8 else 2, r.uniform(0, 6), q.sun) for q in P for _ in range(3)]
    for k in range(int(1.78 * fps)):
        t = (k + 0.5) / fps; still = [p for p in P if t < p.t0]; im = Image.new("RGBA", (W, H), (*VOID, 255) if len(still) == len(P) else (0, 0, 0, 0)); g = ImageDraw.Draw(im)
        for p in still: g.polygon([(x + p.m[0], y + p.m[1]) for x, y in p.p], fill=(*VOID, 255), outline=(*VOID, 255))
        reach = 74 * sm((t - 0.20) / 0.06) + 420 * sm((t - 0.42) / 0.16)
        if reach > 0: cracks(g, still, reach, t - 0.42, c)
        for p in P:
            if t >= p.t0: draw(g, p, t - p.t0, H)
        f = Frame(W, H); f.a = np.asarray(im).copy(); f.a[..., 3] = np.where(f.a[..., 3] > 0, 255, 0); dust(f, D, t); fr.append(f)
    save(OUT, "dawn", fr, (HX, HY), fps=fps)


def undone() -> None:
    """The hero is not there: the dark closes on him, its edge burns a moment, then nothing is to be seen; when the glass goes, this goes with it, in splinters. Clock 0 = the blow is taken."""
    fps = 30.0; w, h, cx, cy = 150, 200, 75.0, 88.0; c = (cx, cy + 6.0); r = np.random.default_rng(3); fr = []; ring = [(cx + (52 + r.uniform(-6, 6)) * math.cos(a), cy + 12 + (74 + r.uniform(-8, 8)) * math.sin(a)) for a in np.linspace(0, TAU, 15)[:-1]]
    P = [Pane(p, c, r, lambda D: 0.74 + 0.0012 * D, 0) for p in fracture(ring, c, 6, 9, [18, 40])]; D = [(q.m[0] + r.uniform(-8, 8), q.m[1] + r.uniform(-8, 8), q.t0, r.uniform(-60, 60), r.uniform(-90, 10), 1, r.uniform(0, 6), q.sun) for q in P for _ in range(4)]
    for k in range(int(1.30 * fps)):
        t = (k + 0.5) / fps; f = Frame(w, h)
        if t < 0.70:
            q = np.hypot((f.x - cx) / 52, (f.y - cy - 12) / 74) * 60 + 8 * (noise(f.x * 0.07, f.y * 0.07 + t * 2) - 0.5); s = 58 * (1 - math.exp(-t * 34)) - q; m = s > 0; f.put(m, VOID); wst = west(f, cx, t); hot = max(0, 1 - t / 0.22)
            for tn, hf in ((SUN, wst), (MOON, ~wst)): b = noise(f.x * 0.10 + 5, f.y * 0.10 - t * 5); f.put(m & hf & (s < 5 * hot) & (b > 0.35), tn[2]); f.put(m & hf & (s < 3 * hot) & (b > 0.35), tn[4])
        else:
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im); still = [p for p in P if t < p.t0]
            for p in still: g.polygon([(x + p.m[0], y + p.m[1]) for x, y in p.p], fill=(*VOID, 255), outline=(*VOID, 255))
            cracks(g, still, 200, 0.1, c)
            for p in P:
                if t >= p.t0: draw(g, p, t - p.t0, h)
            f.a = np.asarray(im).copy(); f.a[..., 3] = np.where(f.a[..., 3] > 0, 255, 0); dust(f, D, t)
        fr.append(f)
    save(OUT, "undone", fr, (cx, cy), fps=fps)


if __name__ == "__main__":
    for n, fn in {"dawn": dawn, "undone": undone}.items():
        if not ONLY or n in ONLY: fn()
