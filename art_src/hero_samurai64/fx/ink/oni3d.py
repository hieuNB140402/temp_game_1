"""The giant oni of Asura Realm, carved in the round: every muscle, bone, plate and rag is a chipped solid (a convex block of flat facets) in space, so it can be turned three
quarters like the hero, bent and posed; the nearest facet wins, its slope picks one of five flat tones, and a dark line is cut wherever one mass passes over another.
Model space: X to its left, Y down, Z the way it looks; the origin is between its eyes."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from warlord import *

MATS = {"skin": [(12, 6, 12), (30, 8, 16), (58, 11, 20), (98, 17, 24), (158, 32, 28)], "dark": [(8, 6, 11), (18, 8, 15), (34, 10, 18), (58, 13, 21), (92, 20, 24)], "horn": [(28, 15, 17), (66, 34, 24), (112, 62, 32), (164, 104, 50), (220, 164, 92)],
        "bone": [(120, 84, 66), (182, 142, 104), (230, 200, 150), (255, 240, 206), (255, 252, 236)], "steel": [(10, 9, 15), (24, 21, 31), (44, 39, 51), (74, 66, 78), (122, 110, 116)], "cloth": [(10, 8, 14), (22, 15, 24), (38, 24, 34), (58, 34, 42), (96, 26, 30)],
        "gold": [(58, 26, 16), (116, 56, 22), (186, 100, 32), (240, 164, 66), (255, 228, 150)], "eye": [DARK[5]] * 5, "maw": [(6, 3, 8)] * 5, "tongue": [(90, 12, 20), (134, 16, 22), (196, 36, 24), (220, 60, 30), (240, 100, 36)]}
NAMES = list(MATS); LIGHT = np.array([0.50, -0.70, 0.51]); PL = {}
def planes(seed, k):
    if (seed, k) not in PL:
        r = np.random.default_rng(seed); i = np.arange(k) + 0.5; ph = np.arccos(1 - 2 * i / k); th = np.pi * (1 + 5 ** 0.5) * i; n = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + r.normal(0, 0.16, (k, 3)); PL[(seed, k)] = n / np.linalg.norm(n, axis=1, keepdims=True), r.uniform(0.80, 1.0, k)
    return PL[(seed, k)]
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
def rot(yaw, pitch=0.0, roll=0.0):
    a, b, c = rad(yaw), rad(pitch), rad(roll); Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); P = np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]]); R = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return R @ Y @ P

class Block:
    """The stone it is all cut from: a depth, a tone, a material and a mass number for every pixel."""
    def __init__(self, S): self.S = S; self.z = np.full(S, -1e9); self.l = np.zeros(S); self.m = np.full(S, -1); self.id = np.full(S, -1); self.k = 0; self.M = np.eye(3); self.s = 1.0; self.o = np.zeros(3); self.gl = np.zeros(S)
    def at(self, p): return self.s * (self.M @ np.asarray(p, float)) + self.o
    def grow(self, k, p):
        """Everything after this is k times as large, round the point p."""
        a = self.at(p); self.s *= k; self.o = self.o + a - self.at(p)
    def nod(self, k, p):
        """Everything after this is tipped k degrees round the point p (+ = the top goes forward)."""
        a = self.at(p); self.M = self.M @ rot(0, k); self.o = self.o + a - self.at(p)
    def solid(self, c, r, mat="skin", axis=None, up=None, k=16, lift=0.0, seed=None):
        """An ellipsoid of half sizes r chipped into k facets; axis: where its first half size points (model space)."""
        self.k += 1; sd = seed if seed is not None else self.k; N, R = planes(sd, k); a0 = unit(axis if axis is not None else (1, 0, 0)); u = np.asarray(up if up is not None else ((0, 1, 0) if abs(a0[1]) < 0.9 else (0, 0, 1)), float); a2 = unit(np.cross(a0, u)); a1 = np.cross(a2, a0); B = np.stack([a0, a1, a2]) @ self.M.T; r = np.maximum(np.asarray(r, float) * self.s, 0.45); c = self.at(c)
        e = np.sqrt(((B * r[:, None]) ** 2).sum(0)); x0, x1, y0, y1 = int(max(0, c[0] - e[0] - 1)), int(min(self.S[1], c[0] + e[0] + 2)), int(max(0, c[1] - e[1] - 1)), int(min(self.S[0], c[1] + e[1] + 2))
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5; dx, dy = xx - c[0], yy - c[1]; Q = N / r; W = Q @ B; h = W[:, 0, None, None] * dx + W[:, 1, None, None] * dy; w = W[:, 2]; f = np.full(dx.shape, 1e9); b = np.full(dx.shape, -1e9); fi = np.zeros(dx.shape, int)
        for i in range(k):
            if abs(w[i]) < 1e-6: b = np.where(h[i] > R[i], 1e9, b); continue
            s = (R[i] - h[i]) / w[i]
            if w[i] > 0: m = s < f; f = np.where(m, s, f); fi = np.where(m, i, fi)
            else: b = np.maximum(b, s)
        z = f + c[2]; q = (slice(y0, y1), slice(x0, x1)); on = (f >= b) & (f < 1e8) & (z > self.z[q]); n = W / np.linalg.norm(W, axis=1, keepdims=True); self.z[q] = np.where(on, z, self.z[q]); self.l[q] = np.where(on, (n @ LIGHT)[fi] + lift, self.l[q]); self.m[q] = np.where(on, NAMES.index(mat), self.m[q]); self.id[q] = np.where(on, self.k, self.id[q])
    def seg(self, a, b, r, r2=None, mat="skin", over=1.0, **kw):
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); self.solid((a + b) / 2, (L / 2 * over, r, r2 or r), mat, b - a, **kw)
    def spike(self, pts, w, mat="horn", n=7, flat=1.0, **kw):
        P = [np.asarray(p, float) for p in pts]
        for i in range(n):
            u = i / n * (len(P) - 1); j = min(int(u), len(P) - 2); a = P[j] + (P[j + 1] - P[j]) * (u - j); u2 = min((i + 1.3) / n, 1) * (len(P) - 1); j2 = min(int(u2), len(P) - 2); b = P[j2] + (P[j2 + 1] - P[j2]) * (u2 - j2); t = w * (1 - i / n) ** 0.8 + 0.35; self.seg(a, b, t, t * flat, mat, 1.25, k=10, **kw)
    def paint(self, im, t, tex, melt=None, eyes=1.0):
        on = self.m >= 0; yy, xx = np.mgrid[0:self.S[0], 0:self.S[1]]
        if melt is not None: on &= ~melt
        l = self.l + (tex[yy % tex.shape[0], xx % tex.shape[1]] - 0.5) * 0.20; lv = np.digitize(l, (-0.16, 0.26, 0.66, 0.95)); cut = np.zeros(self.S, bool); soft = np.zeros(self.S, bool)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            z2, i2 = np.roll(self.z, sh, ax), np.roll(self.id, sh, ax); cut |= (i2 != self.id) & (z2 - self.z > 3.2); soft |= (i2 != self.id) & (z2 - self.z > 1.2)
        lv = np.where(cut, 0, np.where(soft, np.maximum(0, lv - 1), lv))
        for i, nm in enumerate(NAMES):
            ramp = MATS[nm]
            for j in range(5): fill(im, on & (self.m == i) & (lv == j), ramp[j])
        fill(im, on & cut & (self.m != NAMES.index("eye")), INK)
        if eyes < 0.8: fill(im, on & (self.m == NAMES.index("eye")), INK if eyes < 0.4 else DARK[4])

def arm(B, s, e, h, sg, near):
    """Out of the shoulder: three heads of the deltoid, biceps and triceps wound round the bone, the point of the elbow, four long muscles of the forearm, the plated bracer, the fist."""
    s, e, h = (np.asarray(p, float) for p in (s, e, h)); d1, d2 = unit(e - s), unit(h - e); bend = unit(d2 - d1 * (d1 @ d2)) if abs(d1 @ d2) < 0.995 else unit(np.cross(d1, (1, 0, 0))); sd = unit(np.cross(d1, bend)); P = lambda u, a, b: s + (e - s) * u + bend * a + sd * b
    q0 = B.seg; seg = lambda a, b, r, r2, *x, **k: q0(a, b, r * 1.62, r2 * 1.62, *x, **k)
    seg(P(-0.10, -2.0, 4.0), P(0.46, -1.0, 3.6), 4.4, 5.2); seg(P(-0.14, 2.8, 0.0), P(0.44, 2.6, 0.4), 4.2, 4.8, lift=0.05); seg(P(-0.12, -3.2, -3.6), P(0.42, -1.2, -3.4), 4.2, 4.6)
    seg(P(0.22, 2.6, 1.7), P(0.98, 1.4, 1.0), 3.5, 3.0, lift=0.06); seg(P(0.30, 2.8, -1.6), P(0.90, 1.5, -1.2), 3.1, 2.8); seg(P(0.28, -2.6, 2.2), P(0.92, -1.8, 1.4), 3.0, 2.8); seg(P(0.24, -3.0, -1.8), P(1.0, -1.6, -0.8), 3.1, 2.8); seg(P(0.1, 0, 0), P(1, 0, 0), 2.6, 2.6, "dark")
    B.solid(e - bend * 2.4, (3.8, 3.4, 3.4), lift=0.1, k=10); sd2 = unit(np.cross(d2, bend)); Q = lambda u, a, b: e + (h - e) * u + bend * a + sd2 * b
    seg(Q(-0.14, 1.8, 2.0), Q(0.52, 0.9, 1.4), 3.3, 3.0, lift=0.05); seg(Q(-0.05, -1.8, 1.8), Q(0.60, -0.8, 1.0), 2.8, 2.5); seg(Q(-0.10, 1.6, -2.0), Q(0.56, 0.8, -1.2), 3.0, 2.7); seg(Q(0.0, -1.8, -1.6), Q(0.66, -0.7, -0.8), 2.6, 2.4); seg(Q(0, 0, 0), Q(1, 0, 0), 2.3, 2.3, "dark")
    for i, u in enumerate((0.55, 0.67, 0.79, 0.90)):                              # overlapping plates, each with a spike or a stud
        r = 7.2 - 0.5 * i; B.solid(Q(u, 0, 0), (2.5, r, r), "steel" if i % 2 == 0 else "dark", d2, k=12, lift=0.05); B.solid(Q(u, 0, 0) + (sd2 * 0.4 - bend) * r * 0.95, (1.6, 1.2, 1.2), "gold", d2, k=8)
def fist(B, h, along, face):
    h = np.asarray(h, float); a, f = unit(along), unit(face); s = np.cross(a, f); B.solid(h - f * 1.2, (5.4, 4.8, 5.2), "skin", a, f, k=12)
    for i in range(4): c = h + a * (i * 2.6 - 3.9); B.solid(c + f * 2.6 + s * 0.6, (1.6, 2.4, 3.7), "skin", a, f, k=9, lift=0.10); B.solid(c + f * 1.2 + s * 3.0, (1.3, 2.2, 1.5), "skin", a, f, k=9)

def oni(B, t, H1, H2, sword, face, eyes=1.0, look=0.0):
    """The whole thing in model space. H1 / H2 its right and left fist, sword: the way the blade points, face: the way its edge looks."""
    w = lambda a, b=0.0: math.sin(t * a + b)
    for sg in (-1, 1):                                                            # the hide on its back, in torn strips
        for i in range(6): x = sg * (3 + 5.6 * i); y = 74 - 3 * i + 5 * ((i * 7) % 3); B.seg((x * 0.92, 19 + abs(x) * 0.12, -9 - 0.05 * abs(x)), (x * 1.32 + 1.2 * w(5, i), y, -15 + 2 * w(4, i * 2)), 5.4, 1.6, "cloth", 1.06, k=9, seed=300 + i * 2 + (sg > 0))
    for i in range(9): x = -15 + 3.8 * i; B.solid((x, 19 - 0.03 * x * x, -9.5), (3.0, 4.2, 3.6), "dark", (1, 0.2 * (i % 3 - 1), 0), k=8, seed=330 + i)                    # a collar of fur
    # the trunk: a cage of ribs in a skin too tight for it, a hollow waist
    B.solid((0, 33, -3), (20, 15.5, 12), "dark", k=18); B.solid((0, 52, -2), (11, 12, 7.6), "dark", k=16); B.seg((0, 8, -3), (0, 21, -5), 7.6, 8.0, "dark")
    for sg in (-1, 1):
        B.seg((sg * 3.0, 11, -2), (sg * 21, 20.0, -4), 6.4, 6.8, lift=0.05); B.seg((sg * 2.0, 21, 4.2), (sg * 18.0, 20.5, 1.0), 1.5, 1.6, lift=0.2, k=9); B.seg((sg * 4.4, 12, 1.0), (sg * 1.6, 21, 4.0), 1.6, 1.6)          # trapezius, collar bone, the cord of the neck
        B.seg((sg * 1.6, 26.0, 6.4), (sg * 22.5, 24.4, 1.8), 5.4, 6.4, lift=0.04); B.seg((sg * 1.6, 31.5, 6.4), (sg * 22.0, 29.0, 1.6), 5.2, 6.0); B.seg((sg * 2.4, 35.2, 5.6), (sg * 18.0, 33.4, 2.0), 3.0, 4.0)                 # the breast in three sheets
        for i in range(4): B.seg((sg * (19.0 - 1.7 * i), 35.0 + 4.8 * i, -1.6), (sg * (5.0 + 0.3 * i), 38.6 + 4.7 * i, 5.8 - 0.2 * i), 1.8, 1.8, lift=0.10, k=9)                                                                           # ribs
        for i in range(3): B.solid((sg * 3.6, 42.6 + 5.4 * i, 5.4 - 0.7 * i), (3.5, 2.7, 3.0), "skin", (1, -0.12 * sg, 0), k=10)
        B.seg((sg * 18.5, 26, -5), (sg * 10.5, 52, -3), 6.2, 7.0); B.seg((sg * 11.4, 47, 0.6), (sg * 6.8, 60, 3.4), 3.4, 4.2); B.solid((sg * 6.6, 61, -1), (6.6, 4.6, 6.6), "dark", k=12)
    # rope, tassels, layered skirts of hide over cloth
    for i in range(18): a = 2 * math.pi * i / 18; B.solid((12.6 * math.sin(a), 59.6 + 0.8 * math.cos(a), 8.0 * math.cos(a) - 1), (2.7, 1.9, 1.9), "gold", (math.cos(a), 0.55, -math.sin(a)), k=9, seed=360 + i % 3)
    for i, x in enumerate((-2.6, 2.2)): B.seg((x, 60, 8.6), (x * 1.5 + 0.8 * w(6, i), 73 + 3 * i, 9.6), 1.5, 1.5, "gold", k=9)
    B.solid((0, 60, 8.8), (3.3, 3.0, 2.6), "gold", k=10)
    for j, (n, r0, r1, y0, y1, mt, th) in enumerate(((13, 9.6, 17.5, 62, 84, "cloth", 1.4), (9, 10.6, 15.5, 61.5, 74, "dark", 1.3))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * j) / n; y = y1 + 5 * ((i * 5 + j) % 4 - 1.5); B.seg((r0 * math.sin(a), y0, r0 * 0.75 * math.cos(a) - 1), (r1 * math.sin(a) + 1.0 * w(6, i), y, r1 * 0.75 * math.cos(a) - 2), 4.4 if j == 0 else 4.8, th, mt, 1.04, k=9, up=(math.sin(a), 0, math.cos(a)) if False else None, seed=400 + 20 * j + i)
    # beads of skulls and iron
    for i in range(17): q = -1 + 2 * i / 16; B.solid((q * 18.0, 20.6 + 19 * (1 - abs(q) ** 2.2), 12.0 - 11.0 * abs(q) ** 2.4), (2.0, 2.0, 2.0) if i % 8 else (2.8, 3.1, 2.6), "steel" if i % 4 else "bone", k=9, seed=430 + i % 4, lift=0.08)
    # its arms, the near shoulder under three plates with spikes
    S = {-1: np.array((-28.0, 24.5, -3.0)), 1: np.array((28.0, 24.5, -3.0))}
    for sg, h in ((1, H2), (-1, H1)):
        s = S[sg] + (np.array((0, -4.5, 0)) if h[1] < 10 else np.array((0, 0, 3.0 if h[2] > 25 else 0))); h = np.asarray(h, float); d = h - s; D = np.linalg.norm(d); l1, l2 = 27.0, 26.0; D2 = min(D, l1 + l2 - 0.6); c = (l1 * l1 + D2 * D2 - l2 * l2) / (2 * l1 * D2); pole = np.array((sg * 1.0, 0.05, 0.25)) if h[1] < 10 else np.array((sg * 0.75, 0.9, -0.1)); n = unit(d); p = unit(pole - n * (pole @ n)); e = s + n * l1 * c + p * l1 * math.sqrt(max(0, 1 - c * c)); arm(B, s, e, h, sg, sg < 0); fist(B, h, sword, face)
        if sg < 0:
            u = unit(e - s)
            for i in range(3): c = s + u * (-1.5 + 4.6 * i) + np.array((-2.2, -2.4 + 0.3 * i, 1.4)); B.solid(c, (4.2, 10.8 - 0.8 * i, 10.4 - 0.7 * i), "steel", u, k=12, lift=0.08, seed=470 + i)
            for z in (-4, 3): B.spike([s + np.array((-6, -9, z)), s + np.array((-13, -18, z * 1.4))], 2.5, "horn", 5)
    # the head: a hungry skull under the skin
    B.nod(look, (0, 13, -2)); B.grow(1.08, (0, 13, -2))
    B.solid((0, -3, -3), (8.4, 8.8, 10.0), k=16); B.solid((0, -6.5, 4), (6.6, 4.0, 4.6), lift=0.05, k=12); B.solid((0, 4, 3), (7.4, 7.6, 6.4), "dark", k=12)
    for sg in (-1, 1):
        B.seg((sg * 0.8, -0.6, 9.8), (sg * 9.0, -6.0, 5.2), 1.7, 2.4, lift=0.12, k=10); B.seg((sg * 3.2, 5.8, 8.2), (sg * 9.4, 2.2, 2.0), 1.9, 2.2, lift=0.08, k=10); B.seg((sg * 8.2, 3.5, 1.0), (sg * 6.0, 14.0, 3.4), 2.0, 2.8, k=10)
        B.solid((sg * 4.5, 1.3, 9.0), (3.0, 1.15, 1.5), "eye", (1, -0.55 * sg, -0.35 * sg), k=9)
        B.spike([(sg * 8.4, -1.5, -1), (sg * 12.5, -3.5, -4), (sg * 18.5, -9.0, -9)], 2.4, "skin", 6, 0.5); B.spike([(sg * 5.6, -8.0, 3.4), (sg * 10.0, -13.0, 5.0), (sg * 13.6, -17.0, 4.0), (sg * 12.4, -24.0, 5.5)], 3.3, "horn", 10)
        B.spike([(sg * 5.0, 16.4, 9.0), (sg * 6.6, 12.6, 11.0), (sg * 7.0, 7.0, 11.0)], 1.15, "bone", 7); B.spike([(sg * 3.8, 8.4, 11.2), (sg * 3.6, 12.6, 11.8)], 1.0, "bone", 5)
        B.spike([(sg * 1.2, 8.8, 12.4), (sg * 1.2, 10.8, 12.6)], 0.6, "bone", 3)
    B.seg((0, 0.5, 9.8), (0, 5.6, 13.6), 1.7, 2.0, lift=0.1, k=10); B.solid((0, 6.2, 11.8), (3.4, 1.7, 2.2), k=10); B.solid((0, 7.8, 8.6), (5.6, 1.7, 4.4), lift=0.02, k=12); B.solid((0, 12.4, 6.0), (5.4, 5.0, 5.2), "maw", k=10); B.solid((0, 15.4, 9.0), (2.6, 1.3, 3.0), "tongue", k=9); B.solid((0, 18.4, 7.0), (5.6, 2.0, 5.2), k=12); B.solid((0, 20.0, 10.2), (2.8, 2.2, 2.4), lift=0.06, k=10); B.spike([(0, 20.4, 10.6), (0, 27, 12)], 1.8, "dark", 5)
    for i in range(15):                                                           # the mane: locks thrown back
        a = rad(-100 + 200 * i / 14); r = 9.0; x, y = r * math.sin(a), -5 - 7.0 * math.cos(a); k = 1 + 0.25 * ((i * 3) % 4); B.spike([(x * 0.8, y, -6), (x * 1.25, y - 3.0 * math.cos(a), -14), (x * 1.5 + w(7, i), y + 2 + 3 * (i % 3) + 1.4 * w(8, i * 2), -22 - 5 * k)], 3.0, "dark" if i % 3 else "skin", 6, 0.8, seed=500 + i)

def blade3(im, B, h, d, f, L, heat):
    """The great katana in space: grip, guard and a broad curved blade, tested against the depth of the body."""
    d, f = unit(d), unit(f); H, W = B.S
    def put(p, col):
        q = B.at(p); x, y = int(math.floor(q[0])), int(math.floor(q[1]))
        if 0 <= x < W and 0 <= y < H and q[2] > B.z[y, x] - 1.5: im[y, x] = (*col, 255)
    for q in np.arange(-15, 9, 0.35):
        for o in np.arange(-1.8, 1.9, 0.6): put(h + d * q + f * o, INK if abs(o) > 1.3 or int(q + 20) % 3 == 0 else GOLD[1])
    for g in (9.0, 9.7, 10.4):
        for o in np.arange(-5.2, 5.3, 0.4): put(h + d * g + f * o, GOLD[3 if g > 10 else 2] if abs(o) < 4.2 else GOLD[0])
    for q in np.arange(11, 11 + L, 0.35):
        k = (q - 11) / L; bow = -10 * k * k; th = 4.4 * (1 - max(0, (k - 0.88) / 0.12) ** 1.3)
        for o in np.arange(-5.0, 5.1, 0.4):
            if abs(o) <= th + 0.5: put(h + d * q + f * (o + bow), INK if o < 0 and abs(o) > th - 0.4 else STEEL[1] if o < -1.2 else STEEL[2] if o < 1.0 else DARK[max(2, heat - 1)] if o < 2.6 else DARK[max(2, heat)])

if __name__ == "__main__":
    import time; S = (190, 200); out = Image.new("RGB", (1600, 760)); T = noise((400, 400), 2, 5); NN = (noise((600, 200), 7, 5), noise((600, 200), 4, 6)); t0 = time.time()
    for i, (H1, H2, d, f, M) in enumerate((((-3.0, -17, -13), (3.0, -18, -20), (0, -0.06, -1), (0, -1, 0.06), rot(36, 0)), ((-2, 36, 42), (2, 33, 34), (0, 0.72, 0.70), (0, 0.70, -0.72), rot(46, -12)))):
        B = Block(S); B.M = M; B.s = 1.22; B.o = np.array((106.0, 60.0, 0)); H1, H2 = np.array(H1, float), np.array(H2, float); oni(B, 0.3, H1, H2, np.array(d, float), np.array(f, float)); im = canvas(S); B.paint(im, 0, T); blade3(im, B, (H1 + H2) / 2, np.array(d, float), np.array(f, float), 66, 5); g = glow(im, 0.3, *NN, 12); bg = Image.new("RGBA", (200, 190), (112, 126, 132, 255)); bg.alpha_composite(Image.fromarray(g)); out.paste(bg.resize((800, 760), 0).convert("RGB"), (i * 800, 0))
    out.save(sys.argv[1]); print(round(time.time() - t0, 2), "s")
