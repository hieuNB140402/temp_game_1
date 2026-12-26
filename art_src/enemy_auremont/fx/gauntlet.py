"""His own gauntlet, as large as a man: palm behind the hero, the fingers fold down in front of him. draw(place, curl) -> (behind, before): two pictures on the hero's pixel.
The glove is seen from inside while it is open (leather, pads, the sun in the palm) and from outside where the fingers have folded over (lames, thorned knuckles, claws); curl 0 = open, 1 = shut. The turn out of the picture is worked out, so a finger that folds towards us grows short, comes to the front and goes down again."""
import math

import numpy as np
from PIL import Image, ImageDraw

INK, WINE, RED, FIRE = (20, 12, 10), (102, 62, 20), (212, 160, 52), (255, 240, 180)      # cast in the king's gold (aurum.py)

W, H, CX, CY = 132, 112, 62, 98
D, M, L, HI = (62, 36, 15), (118, 74, 22), (186, 130, 38), (246, 214, 112)      # gold, dark to lit
LD, LM, LL = (34, 16, 15), (60, 27, 22), (92, 46, 32)                          # the leather inside the glove
TR, TH = (246, 214, 112), (255, 248, 212)                                       # its edges, polished
FINGERS = [(-13.2, -3.4, 0.84, -9, 0.90), (-4.7, -0.6, 1.02, -3, 1.0), (4.3, -0.2, 1.08, 2, 1.0), (12.6, -2.6, 0.92, 9, 0.92)]      # knuckle (u, v), length, spread, thickness: little finger to forefinger... mirrored by Place
SEGS = (15.5, 12.0, 10.5)


class Place:
    """Where a hand is: the hero's middle, turned by `rot` degrees (0: it comes up out of the floor), mirrored, size, pulled back along the arm by `back` cells."""
    def __init__(self, x=CX, y=CY - 27.0, rot=0.0, flip=1, size=1.0, back=0.0): self.x, self.y, self.c, self.s, self.f, self.z, self.b = x, y, math.cos(math.radians(rot)), math.sin(math.radians(rot)), flip, size, back

    def __call__(self, u, v): u, v = u * self.f * self.z, (v - self.b) * self.z; return self.x + u * self.c + v * self.s, self.y + u * self.s - v * self.c


class Ink:
    """Polygons on the pixel grid, no soft edges."""
    def __init__(self): self.im = Image.new("RGBA", (W, H)); self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, col) -> None: self.d.polygon([(x - 0.5, y - 0.5) for x, y in pts], fill=(*col, 255))

    def line(self, pts, col, w=1) -> None: self.d.line([(x - 0.5, y - 0.5) for x, y in pts], fill=(*col, 255), width=w)

    def dot(self, p, col) -> None: self.d.point((int(p[0]), int(p[1])), fill=(*col, 255))


def _lit(P, q, t) -> float:
    """> 0 when the minus side of a plate is the one turned to the light (up and to the right, where the sun hangs)"""
    (x0, y0), (x1, y1) = q(t, -1), q(t, 1); return (x0 - x1) * 0.45 + (y0 - y1) * -0.89


def plate(o: Ink, P: Place, a, b, prof: list, tones=(D, M, L, HI), tip=0.0, root=0.0, trim=False, crack=None, line=True) -> None:
    """A plate from a to b: prof = [(share of its length, half width)], drawn to a point at the end (tip) and hollowed at the root, so one lies over the next; three faces by the light, a bright arris, an ink line."""
    du, dv = b[0] - a[0], b[1] - a[1]; dd = math.hypot(du, dv)
    if dd < 0.7: return
    ux, uv = du / dd, dv / dd; q0 = lambda t, h: P(a[0] + ux * t * dd - uv * h, a[1] + uv * t * dd + ux * h); hw = lambda t: float(np.interp(t, [k[0] for k in prof], [k[1] for k in prof])); q = lambda t, f: q0(t, f * hw(t)); T = [k[0] for k in prof]; e, r = tip / dd, root / dd
    ring = lambda g: [q0(t, -(hw(t) + g)) for t in T] + [q0(T[-1] + e + g / dd, 0)] + [q0(t, hw(t) + g) for t in reversed(T)] + [q0(T[0] + r, 0)]
    if line: o.poly(ring(1.05 / P.z), INK)
    s = 1 if _lit(P, q, 0.5) > 0 else -1; o.poly(ring(0.0), tones[1])
    dark = [q(t, s * 1.0) for t in T] + [q0(T[-1] + e, 0)] + [q(t, s * 0.28) for t in reversed(T)]; o.poly(dark, tones[0])
    lit = [q(t, -s * 1.0) for t in T] + [q(t, -s * 0.5) for t in reversed(T)]; o.poly(lit, tones[2]); o.line([q(t, -s * 0.93) for t in T[:-1]] if len(T) > 2 else [q(t, -s * 0.9) for t in T], tones[3])
    o.line([q(T[0] + r * 0.5 + 0.12, s * 0.12), q0(T[-1] + e * 0.8, 0)], tones[2] if dd * P.z > 6 else tones[1])      # the ridge down its back
    if trim: o.line([q(T[-1], -0.95), q0(T[-1] + e, 0), q(T[-1], 0.95)], TR); o.dot(q(T[-1] - 0.02, -s * 0.6), TH)
    if crack is not None: o.line([q(0.2, crack), q(0.42, crack - 0.35), q(0.58, crack + 0.1), q(0.8, crack - 0.2)], RED); o.dot(q(0.42, crack - 0.35), FIRE)


def thorn(o: Ink, P: Place, x, y, ang, size, bend=0.35) -> None:
    """A thorn of his shoulder plates: a broad root, a point that leans over."""
    c, s = math.cos(ang), math.sin(ang); q = lambda u, v: P(x + (u * c - v * s) * size, y + (u * s + v * c) * size); o.poly([q(-0.35, -0.62), q(0.8, -0.42), q(1.95, bend + 0.15), q(0.7, 0.55), q(-0.35, 0.62)], INK); o.poly([q(-0.1, -0.36), q(0.7, -0.2), q(1.55, bend), q(0.6, 0.3), q(-0.1, 0.36)], M); o.line([q(0, -0.25), q(0.75, -0.1), q(1.5, bend)], HI)


def arm(o: Ink, P: Place) -> None:
    """The vambrace: narrow at the wrist, swelling to the elbow, three plates one over the other with points and thorns; then the flared cuff."""
    plate(o, P, (0, -45), (0, -32.5), [(0, 6.6), (0.5, 7.0), (0.75, 8.6), (1, 11.8)], tip=-2.6, trim=True)
    for i, (v0, v1, h0, h1) in enumerate(((-52, -40.5, 7.0, 9.2), (-61, -48, 8.6, 11.4), (-72, -56, 10.4, 14.0))):
        for sd in (-1, 1): thorn(o, P, sd * (h1 - 1.0), v1 - 3.5, math.radians(90 - sd * 50), 3.4 + 0.7 * i, -0.45 * sd)
        plate(o, P, (0, v0), (0, v1), [(0, h0), (0.45, h0 + 0.2), (0.82, h1 - 0.4), (1, h1)], tip=5.6, trim=True, crack=(None, -0.45, 0.4)[i])
        for sd in (-1, 1): x, y = P(sd * h1 * 0.62, v1 + 0.6); o.dot((x, y), TH)


def palm(o: Ink, P: Place) -> None:
    """Inside the glove: the wrist runs into the heel, the ball of the thumb on one side; pads under every finger, creases, and the sun burnt into the middle."""
    out = [(-7.4, -33.5), (-12.6, -29), (-16.4, -22), (-17.4, -13), (-16.8, -5), (-13, -1.6), (-4.7, 0.6), (4.3, 1.0), (12.6, -1.0), (16.2, -4.5), (16.0, -13), (13.6, -22), (9.6, -29), (7.0, -33.5)]; mid = (-0.5, -16)
    grow = lambda g: [P(mid[0] + (u - mid[0]) * g, mid[1] + (v - mid[1]) * g) for u, v in out]
    o.poly(grow(1.07), INK); o.poly(grow(1.0), M); o.poly(grow(0.90), INK); o.poly(grow(0.85), LD)
    blob = lambda x, y, rx, ry, rot, col: o.poly([P(x + rx * math.cos(i) * math.cos(rot) - ry * math.sin(i) * math.sin(rot), y + rx * math.cos(i) * math.sin(rot) + ry * math.sin(i) * math.cos(rot)) for i in np.linspace(0, 6.28, 18)], col)
    blob(-8.6, -20.5, 4.6, 8.6, -0.35, LM); blob(-9.2, -19.4, 2.6, 6.0, -0.35, LL); blob(8.4, -17.5, 3.6, 9.0, 0.12, LM); blob(8.9, -16.2, 1.8, 6.4, 0.12, LL)
    for u, v, *_ in FINGERS: blob(u * 0.92, v - 5.0, 3.5, 2.5, 0, LM); blob(u * 0.92 + 0.4, v - 4.5, 2.0, 1.2, 0, LL)
    o.line([P(-12, -10.5), P(-5, -9.0), P(3, -9.6), P(12, -12.5)], INK); o.line([P(-3.5, -29), P(-2.2, -21), P(-6.0, -11.5)], INK)
    for i in range(8): a = i * math.pi / 4 + 0.2; o.line([P(0.8 + 2.6 * math.cos(a), -16 + 2.6 * math.sin(a)), P(0.8 + (5.4 if i % 2 else 4.2) * math.cos(a), -16 + (5.4 if i % 2 else 4.2) * math.sin(a))], RED if i % 2 else WINE)
    blob(0.8, -16, 2.7, 2.7, 0, FIRE); blob(0.8, -16, 1.8, 1.8, 0, INK)


def talon(o: Ink, P: Place, a, b, w: float, bend: float) -> None:
    """The claw from a to b, bowed to one side like a hawk's: a plated root, a horn that runs out to a point."""
    d = math.dist(a, b); ux, uv = (b[0] - a[0]) / d, (b[1] - a[1]) / d; T = np.linspace(0, 1, 9); mid = lambda t: bend * d * (t ** 2) * 0.62; h = lambda t: float(np.interp(t, (0, 0.2, 0.34, 0.6, 0.85, 1), (w * 1.06, w, w * 0.78, w * 0.54, w * 0.26, 0.05))); q = lambda t, f, g=0.0: P(a[0] + ux * d * t * 1.12 - uv * (mid(t) + f * (h(t) + g)), a[1] + uv * d * t * 1.12 + ux * (mid(t) + f * (h(t) + g)))
    x, y = q(1, 0); s = 1 if _lit(P, q, 0.4) > 0 else -1
    o.poly([q(t, -1, 1.0 / P.z) for t in T] + [q(t, 1, 1.0 / P.z) for t in T[::-1]], INK); o.poly([q(t, -1) for t in T] + [q(t, 1) for t in T[::-1]], M); o.poly([q(t, s) for t in T] + [q(t, s * 0.2) for t in T[::-1]], D); o.line([q(t, -s * 0.75) for t in T[:-1]], L); o.line([q(t, -s * 0.8) for t in T[2:6]], HI)
    o.line([q(0.27, -0.95), q(0.33, 0), q(0.27, 0.95)], TR)


def phalanx(o: Ink, P: Place, a, b, w: float, k: int, back: bool, crack=None, bend=0.0) -> None:
    """One joint of a finger: waisted, wide at the joints. back: we look at the armour; else at the leather between its edges. The last one is a claw."""
    w = w / 2; d = math.dist(a, b)
    if k == 2 and d > 5 and abs(bend) > 0.02: talon(o, P, a, b, w, bend); return
    if k == 2:
        claw = [(0, w * 1.05), (0.18, w * 0.98), (0.34, w * 0.70), (0.6, w * 0.50), (0.84, w * 0.26), (1, 0.12)]
        plate(o, P, a, b, claw, tones=(D, M, L, HI) if back else (D, D, M, L), tip=1.6, root=0.8, trim=False)
        if d > 5: u = 0.24; m = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); n = ((b[1] - a[1]) / d, -(b[0] - a[0]) / d); o.line([P(m[0] + n[0] * w * 0.8, m[1] + n[1] * w * 0.8), P(m[0] - n[0] * w * 0.8, m[1] - n[1] * w * 0.8)], TR)
        return
    prof = [(0, w * 1.16), (0.16, w * 1.02), (0.36, w * 0.74), (0.62, w * 0.68), (0.84, w * 1.0), (1, w * 1.08)]
    if back:
        if d > 7: h = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); plate(o, P, h, b, [(0, w * 0.86), (0.6, w * 0.86), (1, w * 0.98)], tip=1.4, crack=None); plate(o, P, a, (a[0] + (h[0] - a[0]) * 1.25, a[1] + (h[1] - a[1]) * 1.25), [(0, w * 1.06), (0.5, w * 0.92), (1, w * 0.88)], tip=2.0, root=0.6, trim=True, crack=crack)      # two lames
        else: plate(o, P, a, b, prof, tip=1.4, trim=True)
    else:
        plate(o, P, a, b, prof, tones=(D, M, M, L)); plate(o, P, a, b, [(t, h * 0.58) for t, h in prof], tones=(LD, LM, LL, LL), line=False)
        for u in (0.04, 0.97): x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; n = ((b[1] - a[1]) / max(d, 1e-6), -(b[0] - a[0]) / max(d, 1e-6)); o.line([P(x + n[0] * w * 0.8, y + n[1] * w * 0.8), P(x - n[0] * w * 0.8, y - n[1] * w * 0.8)], INK)


def cap(o: Ink, P: Place, x, y, ang, r) -> None:
    """The knuckle: a plate like an arrowhead that rides over the joint, its point out along the finger, two faces and a sharp ridge."""
    c, s = math.cos(ang), math.sin(ang); q = lambda u, v, g=1.0: P(x + (u * c + v * s) * r * g, y + (-u * s + v * c) * r * g); shape = [(-1.05, -0.35), (-0.95, 0.55), (0, 1.95), (0.95, 0.55), (1.05, -0.35), (0.45, -0.75), (0, -1.45), (-0.45, -0.75)]
    o.poly([q(u, v, 1.0 + 0.32) for u, v in shape], INK); o.poly([q(u, v) for u, v in shape], M); lit = -1 if P.f * (P.c * 0.45 - P.s * 0.89) > 0 else 1; lit = -lit
    o.poly([q(0, 1.95), q(lit * 0.95, 0.55), q(lit * 1.05, -0.35), q(lit * 0.45, -0.75), q(0, -1.45)], L); o.line([q(0, 1.7), q(0, -1.2)], HI); o.line([q(-0.9, -0.2), q(0, -0.85), q(0.9, -0.2)], TR)


def draw(P: Place, curl: float, spread: float = 1.0, squeeze: float = 0.0) -> tuple:
    B, F = Ink(), Ink(); c = max(0.0, min(1.0, curl)); far, front = [], []
    arm(B, P); palm(B, P)
    for i, (u, v, ln, sp, th) in enumerate(FINGERS):
        lag = max(0.0, min(1.0, c * 1.27 - 0.09 * i)) if c < 1 else 1.0; ang = math.radians((sp * (2.9 - 2.6 * lag) + (3.5 if u > 0 else -3.5) * (1 - lag)) * spread); pit = (lag * 64, 8 + lag * 146, 14 + lag * (188 + 12 * squeeze)); hook = sp * 1.9 + (1 if u > 0 else -1) * (13 if abs(u) > 6 else 7.5); p = (u * (1 - 0.05 * lag), v - 1.0); z = 0.0; w = 8.4 * th; js = []
        for k in range(3):
            n_ = SEGS[k] * ln; cv, cz = math.cos(math.radians(pit[k])), math.sin(math.radians(pit[k])); an = ang - math.radians((0, 1, 2.0)[k] * hook * (1 - lag)); n = (p[0] + math.sin(an) * n_ * cv, p[1] + math.cos(an) * n_ * cv); z2 = z + n_ * cz; near = pit[k] > 88; js.append((k, p, n, w * (1.0, 0.93 - 0.09 * (1 - lag), 0.84)[k] * (1.12 if near else 1.0), near, z)); p, z = n, z2
        far.append(((1 if u > 0 else -1) * (0.42 if abs(u) > 6 else 0.26) * (1 - lag), js)); front.append((ang, js, lag))
    for bend, js in far:
        for k, a, b, w, near, _ in reversed(js):
            if not near: phalanx(B, P, a, b, w, k, False, bend=bend)
    for i, (ang, js, lag) in enumerate(front):
        for k, a, b, w, near, _ in reversed(js):
            if near: phalanx(F, P, a, b, w, k, True, crack=0.3 if (i + k) % 3 == 0 else None)
        k, a, b, w, near, _ = js[1]
        if near: cap(F, P, a[0], a[1] + 0.2, ang, w * 0.50)
    # the thumb: rooted in the ball of the palm, it swings across and lies over the fingers
    sw = c * c * (3 - 2 * c); G = F if c > 0.42 else B; back = c > 0.42; root = (-12.4, -21.5); t1 = math.radians(-62 + 138 * sw); short = 1 - 0.5 * math.sin(math.pi * sw); m = (root[0] + math.sin(t1) * 13.5 * short, root[1] + math.cos(t1) * 13.5 * short); t2 = t1 + math.radians(34 - 8 * sw); e = (m[0] + math.sin(t2) * 12.5 * short, m[1] + math.cos(t2) * 12.5 * short)
    phalanx(G, P, m, e, 8.0, 2, back, bend=-0.45 * (1 - sw)); phalanx(G, P, root, m, 10.2, 0, back, crack=-0.2 if back else None)
    if back: cap(G, P, m[0], m[1], t1 - math.pi / 2, 3.2)
    return np.array(B.im), np.array(F.im)


def ember(a: np.ndarray, noise: np.ndarray, burn: float = 0.35, eat: np.ndarray = None) -> np.ndarray:
    """A thin burning rim, broken by the noise; eat (0..1 a cell) burns the picture away where the noise is under it."""
    a = a.copy(); on = a[..., 3] > 0
    if eat is not None:
        n01 = np.clip(0.5 + noise * 0.22, 0.02, 0.98); m = np.clip(eat * 6, 0, 1); gone = n01 < eat; hot = on & ~gone & (n01 < eat + 0.09 * m) & (eat > 0); warm = on & ~gone & (n01 < eat + 0.15 * m) & (eat > 0); a[warm] = (*RED, 255); a[hot] = (*FIRE, 255); a[gone] = 0; on = a[..., 3] > 0
    out = ~on; rim = on & (np.roll(out, 1, 0) | np.roll(out, -1, 0) | np.roll(out, 1, 1) | np.roll(out, -1, 1)); a[rim & (noise > 1.15 - burn * 2)] = (*WINE, 255); a[rim & (noise > 1.75 - burn * 2)] = (*RED, 255); a[rim & (noise > 2.5 - burn * 2)] = (*FIRE, 255)
    return a
