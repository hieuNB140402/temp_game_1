"""Hellgate's effects, 60 fps, one cell = one art px (4.96 pt): python -I gate.py <out dir>   All pivots: the hero's feet; the gate stands about 126 px to the right, behind the warlock.
  hellgate      the gate tears open between two great horns, a horned demon leans out of it, breathes, and it shuts (4.4 s; drawn behind the fighters; blows at 1.30, 2.00, breath at 3.10 s)
  gate_arm1, gate_arm2           its arm comes across: one hand, then the other, raised over him and slammed down (0.72 s, the blow at 0.50 s)
  gate_arm1_on, gate_arm2_on     it goes on into the floor and the arm draws back (0.6 s: it landed, or he dodged); gate_arm1_off, gate_arm2_off  parried: it is beaten back (0.55 s)
  gate_crater   the floor breaks under the hand (0.75 s, behind)
  hell_breath   the breath: a river of soul fire from its jaws over the warlock's head on to the hero (1.0 s, it arrives at 0.24 s); hell_breath_far = the splash behind him"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from soulfire import *  # noqa: E402,F403
from dead import *  # noqa: E402,F403
from sculpt import PLATE as PL, RAMS, SKIN, Clay, plate, rag, talon, vein  # noqa: E402

OUT = Path(sys.argv[1])
CX, GX = 34.0, 126.0
NO = Noise(61, 24, 40)
MOUTH = (80.0, 68.0)      # from the hero's feet: x to the right, y up


def curve(x, y, a, bend, L, n=8):
    p = [(x, y)]
    for i in range(n): q = math.radians(a + bend * (i + 0.5) / n); p.append((p[-1][0] + L / n * math.cos(q), p[-1][1] + L / n * math.sin(q)))
    return p


def tusk(f, pts, w, rings=True):
    """A great ridged horn."""
    c = Clay(f); c.horn(pts, w, step=3.2); c.render()


def demon(f, X: float, Y: float, m: float, glow: float, k: int) -> None:
    """The devil in the gate, facing left; (X, Y) = the middle of its skull. A short face like a goat's skull with the skin still on: heavy brow, sunken eyes, cheekbones, spikes on the chin.
    m = how far the jaws are open, glow = the fire in its throat."""
    K = 1.18; at = lambda x, y: (X + x * K, Y + y * K); br = 0.5 * math.sin(k * 0.05)
    sw = lambda i: 1.6 * math.sin(k * 0.07 + i * 1.3)
    for i in range(9): rag(f, X + 9 + i * 4.4, Y - 6 + i * 4.4, 17 - (i % 3) * 3, 6.5, -58 + i * 8 + (i % 2) * 14, sw(i))                 # the mane
    c = Clay(f)                                                                                                                   # chest, shoulders and neck
    for x, y, a, b, g, z, h in ((44, 42, 24, 17, 62, 0, 7), (24, 47, 17, 8, 74, 1, 5), (30, 50, 17, 7, 66, 2, 4), (37, 33, 20, 10, 34, 5, 6), (31, 27, 19, 8, 40, 7, 6), (22, 31, 17, 6, 58, 6, 5), (24, 18, 17, 6.5, 42, 9, 5), (15, 21, 15, 4.6, 56, 10, 4), (19, 14, 14, 4.6, 44, 11, 4), (10, 14, 10, 4.4, 50, 11, 4)): c.blob(X + x, Y + y + br, a, b, g, z, h)
    for u in range(5): x, y = X + 14 + u * 5, Y - 5 + u * 4.2; c.horn(curve(x, y, -56 + u * 5, 26, 11 - u * 0.7, 4), 4.6, 12)
    c.render(); vein(f, [(X + 9, Y + 9), (X + 20, Y + 20), (X + 25, Y + 33), (X + 38, Y + 42)], 1.0, 5); vein(f, [(X + 25, Y + 33), (X + 21, Y + 44), (X + 24, Y + 56)], 1.0, 8); vein(f, [(X + 22, Y + 13), (X + 36, Y + 25), (X + 44, Y + 30)], 0.9, 3)
    for i, (x, y, r, h) in enumerate(((44, 34, 12, 9), (36, 26, 12, 9), (28, 18, 10.5, 8), (20, 10.5, 9, 7), (13, 4.5, 7.5, 6))): plate(f, [(X + x - r, Y + y + br + 1), (X + x - r * 0.4, Y + y + br - h * 0.9), (X + x + r * 0.35, Y + y + br - h * 0.55), (X + x + r, Y + y + br - h * 1.5), (X + x + r * 0.7, Y + y + br + h * 0.3), (X + x + r * 0.1, Y + y + br + h * 0.15), (X + x - r * 0.2, Y + y + br + h * 0.8)], ((X + x - r, Y + y + br + 1), (X + x + r, Y + y + br - h * 0.6)), notch=i)      # broken carapace, one plate over the next
    for i, (x, y) in enumerate(((19, 40), (22, 48), (27, 55))): plate(f, [(X + x - 6, Y + y + br), (X + x + 1, Y + y + br - 4), (X + x + 11, Y + y + br - 2), (X + x + 4, Y + y + br + 2), (X + x - 1, Y + y + br + 4)], notch=i + 6)       # ribs through the skin
    c = Clay(f); c.horn(curve(*at(0, -7), -72, 84, 29), 7.5, 0); c.horn(curve(*at(-7, -7.5), -112, 40, 8, 3), 3.4, 0); c.render()                       # the far horns
    hx, hy = at(3.5, 6.5); ja = math.radians(168 - 36 * m); u, v = math.cos(ja), math.sin(ja); jp = lambda d, o: (hx + (u * d + v * o) * K, hy + (v * d - u * o) * K); an = math.degrees(ja)      # the jaw: d along it, o below it
    c = Clay(f); c.blob(*jp(8, 1.4), 8.6 * K, 3.0 * K, an, 0, hot=True); c.blob(*jp(1, 0.6), 4.6 * K, 4.8 * K, 0, 1); c.blob(*jp(14.5, 1.0), 3.4 * K, 3.1 * K, 0, 1.5)
    for d, L in ((15.5, 7.5), (11.5, 6.0), (7.5, 4.6)): q = jp(d, 3.0); c.horn(curve(*q, an - 118, 34, L, 3), 3.2, 3)
    c.render()
    a, b = at(-12, 5.5), jp(14, -1.2)
    if m > 0.12:                                                                                                                  # the throat
        for w in np.linspace(0.0, 1.0, 14): f.line(*at(2, 5), a[0] + (b[0] - a[0]) * w + 1, a[1] + (b[1] - a[1]) * w, 2.6, 2.0, FIRE[2] if glow > 0.4 else RED_D)
        if glow > 0.4:
            for w in np.linspace(0.2, 0.8, 9): f.line(*at(1, 5.5), a[0] + (b[0] - a[0]) * w + 3, a[1] + (b[1] - a[1]) * w, 2.0, 1.4, FIRE[4])
        else: f.line(*at(1, 7), a[0] + (b[0] - a[0]) * 0.72 + 3, a[1] + (b[1] - a[1]) * 0.72, 2.2, 1.6, RED)                       # the tongue
    for d, L in ((13.5, 6.0), (10.0, 3.6), (7.0, 3.2)): x, y = jp(d, -1.0); f.line(x, y + 1, x - 0.6, y - L, 3.6, 0.9, INK); f.line(x, y + 1, x - 0.6, y - L + 0.8, 2.3, 0.8, HORN_L)
    for x0, L in ((-14.5, 7.0), (-11.0, 4.2), (-7.8, 4.8), (-4.6, 3.6)): x, y = at(x0, 5.0); f.line(x, y - 1, x + 0.8, y + L, 3.8, 0.9, INK); f.line(x, y - 1, x + 0.8, y + L - 0.8, 2.4, 0.8, HORN_L)
    c = Clay(f)                                                                                                                   # the skull
    for x, y, a, b, g, z, hot in ((3.5, -1.5, 10.5, 9.2, 0, 0, True), (-9.5, 2.2, 7.6, 4.8, 8, 1.5, True), (-14.2, 1.6, 3.4, 3.6, 0, 3.0, False), (-9.0, -1.6, 6.2, 2.4, 26, 4.5, False), (-3.6, 3.6, 6.2, 2.9, -20, 5.0, False), (4.8, 3.6, 4.6, 5.0, 0, 3.0, False),
                                  (-5.2, -5.0, 7.0, 2.7, 24, 7.0, False), (1.5, -7.6, 6.6, 2.8, 8, 5.0, False)): c.blob(*at(x, y), a * K, b * K, g, z, hot=hot)
    for y0, g, L in ((1.0, -8, 10), (4.6, 14, 8)): c.horn(curve(*at(9.5, y0), g, -30, L, 3), 3.6, 6)                                 # spikes behind the cheek
    c.horn(curve(*at(-2.5, -8.0), -104, 52, 10, 3), 4.4, 9); c.horn(curve(*at(5, -8.0), -52, 82, 39, 10), 10.5, 9, 3.0); c.render(); vein(f, [at(-4, 4), at(1, 2), at(3, -3), at(8, -4)], 0.9, 4); vein(f, [at(3, 9), at(7, 5), at(12, 7)], 0.9, 6); vein(f, [at(-13, -1), at(-15, 3)], 0.8, 2, False)
    plate(f, [at(-13.5, -2.6), at(-8, -6.8), at(-1, -10.2), at(5.5, -10.5), at(3.0, -6.4), at(-2.5, -4.4), at(-7.5, -3.2)], (at(-13.5, -2.6), at(5, -8.2)), notch=11)      # the brow is bare bone
    plate(f, [at(-9.5, 3.4), at(-3.5, 1.2), at(3.5, 0.6), at(8.6, -1.6), at(5.6, 3.6), at(1.4, 5.0), at(-2, 7.4), at(-3.4, 4.8)], (at(-9.5, 3.4), at(8, 0.2)), notch=13)      # the cheekbone
    plate(f, [at(-17.6, 0.2), at(-13.6, -2.4), at(-9.6, -0.6), at(-11.8, 1.6), at(-15.0, 2.6)], notch=15)
    ex, ey = at(-7.4, -1.1); g = math.radians(20); du, dv = (f.x - ex) * math.cos(g) + (f.y - ey) * math.sin(g), -(f.x - ex) * math.sin(g) + (f.y - ey) * math.cos(g)
    f.put((du / 5.0) ** 2 + (dv / 2.5) ** 2 < 1, INK); f.put((du / 4.0) ** 2 + (dv / 1.4) ** 2 < 1, RED_D); f.put((du / 3.3) ** 2 + (dv / 0.95) ** 2 < 1, RED); f.put((np.abs(du + 0.8) < 1.0) & (np.abs(dv) < 0.6), RED_H)       # the eye, deep under the brow
    nx, ny = at(-16.2, 1.4); f.line(nx, ny, nx + 2.2, ny + 1.5, 1.6, 1.0, INK)
    for q in (0, 1, 2): x, y = at(-10.5 + q * 2.6, 0.4 + q * 0.5); f.line(x, y, x - 1.2, y + 2.2, 0.9, 0.9, INK)                     # the wrinkles of the snarl


def hellgate() -> None:
    W, H, gy = 128, 128, 120.0; r = np.random.default_rng(3); fr = []; cx = 76.0; emb = [(r.uniform(-24, 24), r.uniform(0.2, 3.9), r.uniform(20, 60), r.uniform(0, 6)) for _ in range(90)]
    gem = [(r.uniform(-1, 1), r.uniform(20, 70), r.uniform(60, 150), r.uniform(1, 2.4)) for _ in range(18)]
    for k in range(264):
        f, t = Frame(W, H), k / FPS; op = ease((t - 0.18) / 0.42, 2.6) * (1 - ease((t - 3.98) / 0.3, 2.0) if t > 3.98 else 1); grow = ease(t / 0.3, 2.2) * (1 - max(0.0, (t - 4.05) / 0.35) ** 2)
        a, b = max(0.6, 25 * op), 47 * min(1.0, grow * 1.1); cy = gy - 48; dx, dy = f.x - cx, f.y - cy
        edge = 1 + 0.10 * (NO.at(np.arctan2(dy, dx) * 3.82 + 12, np.full(f.x.shape, t * 6.0)) - 0.5) * 2; b = max(b, 0.5); d = np.sqrt((dx / a) ** 2 + (dy / b) ** 2) / edge
        if b > 3:
            f.put(d < 1 + 5.0 / max(4, a), FIRE[0]); f.put(d < 1 + 3.2 / max(3, a), FIRE[1]); f.put(d < 1 + 1.6 / max(2, a), FIRE[3]); inside = d < 1; f.put(inside, (5, 6, 18))
            sw = NO.at((np.arctan2(dy, dx) / 6.2832 % 1) * 24 + d * 7 - t * 2.0, d * 9 - t * 5.0); f.put(inside & (sw > 0.60) & (d > 0.22), (14, 20, 34)); f.put(inside & (sw > 0.70) & (d > 0.3), FIRE[0]); f.put(inside & (sw > 0.80) & (d > 0.45), FIRE[1])
        for sg in (-1, 1):                                                                                                        # the two horns of the gate
            L = 98 * grow
            if L > 6:
                wob = 0.6 * math.sin(t * 5 + sg); p = curve(cx + sg * (33 + wob), gy + 1, -90 + sg * 20, -sg * 66, L, 10); tusk(f, p, 10.5)
                for i in range(1, 5): x, y = p[i]; f.disc(x, y, 1.8, INK); f.disc(x, y, 1.0, RED if (k // 6 + i) % 5 else RED_H)
        body = ease((t - 0.62) / 0.4, 2.0) * (1 - ease((t - 3.78) / 0.24, 1.6) if t > 3.78 else 1)
        if body > 0.01:
            hit = lambda T: math.exp(-((t - T) / 0.07) ** 2); jaw = 0.25 + 0.12 * math.sin(t * 7) + 0.75 * ease((t - 0.95) / 0.12) * (1 - ease((t - 1.35) / 0.2)); glow = 0.0; X, Y = cx - 22 + (1 - body) * 34, gy - 78 + 2.0 * math.sin(t * 3.1) + (1 - body) * 8
            X -= 5 * hit(1.3) + 5 * hit(2.0); Y += 4 * hit(1.3) - 3 * hit(2.0)
            if t > 2.35: u = ease((t - 2.35) / 0.4); back = u * (1 - ease((t - 2.9) / 0.12)); X += 9 * back; Y -= 5 * back; jaw = jaw * (1 - u) + 0.35 * u
            if 2.86 < t < 3.85: v = min(1, (t - 2.86) / 0.08) * (1 - max(0, (t - 3.7) / 0.15)); jaw = jaw + (1.0 - jaw) * v; glow = v; X += 0.8 * math.sin(t * 90); X -= 3 * v
            if 2.45 < t <= 2.86: glow = 0.5
            g = Frame(W, H); sh = (X + 34, Y + 34)
            demon(g, X, Y, jaw, glow, k); on = (g.a[..., 3] > 0) & ((d < 1.0) | ((f.x < cx) & (f.y < cy + 30)) | (f.y < cy - 6) & (f.x < cx + 8)); f.a[on] = g.a[on]
            if t > 2.4 and t < 3.0:                                                                                               # it draws the fire in
                for i in range(9): u = ((t - 2.4) * 2.6 + i / 9) % 1; an = i * 2.4; x, y = X - 20 + math.cos(an) * 30 * (1 - u), Y + 5 + math.sin(an) * 24 * (1 - u); f.line(x, y, x + (X - 20 - x) * 0.25, y + (Y + 5 - y) * 0.25, 1.8, 0.8, FIRE[3])
        size = grow * (0.8 + 0.2 * math.sin(t * 8)); up = gy - f.y; tall = 4 + 15 * size * (0.5 + NO.at(f.x / 7, np.full(f.x.shape, t * 5))); s = np.clip(up / tall, 0, 2)
        if grow > 0.05: heat(f, np.where(up > -1, 1.1 - s - (np.abs(f.x - cx) / 44) ** 4 + (NO.at(f.x / 5, f.y / 6 + t * 12) - 0.5) * (0.6 + 0.6 * s) - 0.6 * (1 - size), -1))
        for x, t0, v, w in emb:
            u = t - t0
            if 0 < u < 0.7 and op > 0.3: X2, Y2 = cx + x + 3 * math.sin(w + u * 7), gy - 8 - v * u * 1.5; f.put((np.abs(f.x - X2) < 0.9) & (np.abs(f.y - Y2) < 0.9), FIRE[4] if u < 0.2 else FIRE[2] if u < 0.45 else FIRE[1])
        for x, t0, z in ((-30, 0.42, 1), (28, 0.55, 0), (-22, 1.5, 2), (31, 1.75, 1), (-27, 2.45, 1), (30, 2.8, 2), (24, 3.5, 1)):                      # those who were behind it climb out past the horns
            u = (t - t0) / 0.75
            if 0 < u < 1: ghost(f, cx + x + 5 * math.sin(u * 5 + x), gy - 6 - 62 * u, 270 + 14 * math.sin(u * 5 + x), z, k + int(x), max(0.0, (u - 0.45) / 0.55), 17)
        for sx, vx, vy, z in gem:
            y = vy * t - 300 * t * t
            if y > -1: x = cx + sx * (24 + vx * t); f.disc(x, gy - y, z + 0.8, INK); f.disc(x, gy - y, z, ASH)
        f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "hellgate", fr, FPS, (cx - GX, gy))


AX, AW, AH, AG = 50.0, 184, 116, 106.0
P1 = [(-0.5, (112, 50), 0.4, 200), (-0.24, (18, 79), 1.0, 206), (-0.053, (15, 82), 1.0, 200), (0.0, (7, 56), 0.8, 214), (0.12, (3, 11), 0.5, 192), (0.14, (3, 9), 0.42, 186), (0.22, (3, 9), 0.42, 186)]        # (time, hand, how open, which way the fingers point): up over him, then straight down
P2 = [(-0.5, (112, 44), 0.4, 200), (-0.24, (20, 77), 1.0, 208), (-0.053, (17, 80), 1.0, 202), (0.0, (8, 55), 0.8, 216), (0.12, (4, 11), 0.5, 192), (0.14, (4, 9), 0.42, 186), (0.22, (4, 9), 0.42, 186)]
ON1 = [(0.0, (3, 9), 0.42, 186), (0.24, (3, 9), 0.42, 186), (0.36, (14, 30), 0.5, 200), (0.6, (116, 48), 0.4, 190)]
ON2 = [(0.0, (4, 9), 0.42, 186), (0.26, (4, 9), 0.42, 186), (0.38, (16, 30), 0.5, 200), (0.6, (116, 44), 0.4, 190)]
OFF1 = [(0.0, (9, 60), 0.8, 206), (0.1, (36, 88), 1.0, 176), (0.24, (42, 88), 0.9, 180), (0.55, (116, 48), 0.4, 190)]
OFF2 = [(0.0, (10, 58), 0.8, 206), (0.1, (38, 84), 1.0, 176), (0.24, (44, 84), 0.9, 180), (0.55, (116, 44), 0.4, 190)]


def at(P, t):
    a = b = P[0]
    for q in P:
        if q[0] <= t: a = b = q
        else: b = q; break
    u = 0 if b[0] <= a[0] else (t - a[0]) / (b[0] - a[0]); u = u ** 2.0 if abs(b[0]) < 1e-6 else u if a[0] == 0.0 and b[0] == 0.12 else u * u * (3 - 2 * u); m = lambda x, y: x + (y - x) * u
    return (m(a[1][0], b[1][0]), m(a[1][1], b[1][1])), m(a[2], b[2]), m(a[3], b[3])


def reach(f, hand, spread, face, near, hot) -> None:
    """The arm from the gate to `hand` (from the hero's feet), fingers along `face`."""
    S = (AX + 122, AG - 58); X, Y = AX + hand[0], AG - hand[1]; dx, dy = X - S[0], Y - S[1]; d = math.hypot(dx, dy); L = max(33.0, d * (0.512 + 0.040 * max(0.0, min(1.0, (hand[1] - 14) / 50)))); b = math.acos(max(-1, min(1, d / (2 * L)))); a0 = math.atan2(dy, dx)
    e = max(((S[0] + L * math.cos(a0 + g), S[1] + L * math.sin(a0 + g)) for g in (b, -b)), key=lambda q: q[1]); e = (e[0], min(e[1], AG - 9))            # the elbow hangs below, the hand rises over it
    for i in range(7): u = (i + 0.4) / 7; p, q, v = (S, e, u * 2) if u < 0.5 else (e, (X, Y), u * 2 - 1); rag(f, p[0] + (q[0] - p[0]) * v, p[1] + (q[1] - p[1]) * v + 3, 15 - (i % 3) * 3.5, 6.5, 82 + (i % 3) * 14, 2.2 * math.sin(S[0] + X * 0.12 + i * 1.7))
    c = Clay(f); z = 4.0                                                                                                          # an arm of muscle, not a pole
    c.bone(S, e, [(0.02, 0, 0.16, 11.0, 6), (0.18, -2.0, 0.24, 9.6, 5), (0.50, -2.6, 0.30, 7.8, 4), (0.52, 3.4, 0.32, 6.6, 1), (0.84, 0.6, 0.18, 5.2, 3)], z, True)
    c.bone(e, (X, Y), [(0.0, 0, 0.06, 7.0, 5), (0.26, -2.0, 0.26, 7.4, 5), (0.30, 2.8, 0.30, 5.8, 3), (0.64, 0.4, 0.26, 4.8, 2), (0.92, 0, 0.12, 5.2, 3)], z, True)
    c.render()
    mid = lambda p, q, u, o: (p[0] + (q[0] - p[0]) * u - (q[1] - p[1]) / math.dist(p, q) * o, p[1] + (q[1] - p[1]) * u + (q[0] - p[0]) / math.dist(p, q) * o)
    ang = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))

    def shards(p, q, rows, ramp):
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = (-uy, ux) if ux < 0 else (uy, -ux); ny2 = -1 if ny > 0 else 1; nx, ny = nx * ny2, ny * ny2                       # n = up, out of the arm
        for i, (u, l, w, tip) in enumerate(rows): o = (p[0] + dx * u, p[1] + dy * u); g = lambda a, b: (o[0] + ux * a + nx * b, o[1] + uy * a + ny * b); plate(f, [g(l, w * 0.1), g(l * 0.35, w * 0.95), g(-l * 0.45, w * 0.8), g(-l * 0.9, w + tip), g(-l * 0.75, w * 0.1), g(-l * 0.2, -w * 0.3), g(l * 0.3, -w * 0.55)], (g(l, w * 0.1), g(-l, w * 0.35)), ramp, i)
    shards(S, e, ((0.80, 9, 7.5, 5), (0.52, 11, 9, 7), (0.22, 12, 10.5, 9), (-0.02, 11, 11.5, 9)), PL)
    shards(e, (X, Y), ((0.84, 8, 5.2, 3), (0.56, 10, 6.8, 4), (0.26, 11, 7.8, 6), (0.0, 8, 7.4, 3)), PL)
    an = ang(S, e); g = lambda l, h: (e[0] + l * math.cos(math.radians(an)) - h * math.sin(math.radians(an)), e[1] + l * math.sin(math.radians(an)) + h * math.cos(math.radians(an))); s0 = -1
    plate(f, [g(-7, s0 * 5), g(-1, s0 * 9), g(15, s0 * 6), g(5, s0 * 3), g(2, 2), g(-5, 1)], (g(-7, s0 * 4), g(15, s0 * 6)), notch=33)      # the elbow spur
    vein(f, [mid(S, e, 0.1, 1), mid(S, e, 0.4, -2), mid(S, e, 0.9, 1)], 0.9, 3, True, True); vein(f, [mid(e, (X, Y), 0.12, 1), mid(e, (X, Y), 0.45, 2), mid(e, (X, Y), 0.9, 0)], 0.9, 9, True, True)
    turn = -1; w0 = math.radians(-face); fl = lambda a, d, o: (X + d * math.cos(math.radians(a)) - o * math.sin(math.radians(a)), Y + d * math.sin(math.radians(a)) + o * math.cos(math.radians(a)))
    for i, o in enumerate((-44, -15, 13, 40)):
        a = -face + o * spread; r = math.radians; x, y = X + 6 * math.cos(r(a)), Y + 6 * math.sin(r(a)); d3 = (a, a + turn * 14, a + turn * 32); P = way(x, y, d3, (10, 9, 6)); an = d3[2]; talon(f, *P[3], an, turn * 52, 19, 6.0)
        c = Clay(f)
        for q, (u, v) in enumerate(zip(P, P[1:])): c.bone(u, v, [(0.55, 0.3, 0.56, 3.1 - 0.35 * q, 0)], 0)
        c.render()
        for q in range(3): (x0, y0), g = P[q + (q > 0) * 0], math.radians(d3[q]); ux, uy = math.cos(g), math.sin(g); nx, ny = (uy, -ux) if -ux < 0 else (-uy, ux); z = lambda l, h: (x0 + ux * l + nx * h, y0 + uy * l + ny * h); plate(f, [z(7.4 - q, 0.6), z(4.0, 3.4), z(0.5, 3.0), z(-1.8, 5.2 - q), z(-1.6, 0.4), z(2.0, -0.6)], (z(7.4 - q, 0.6), z(-1.8, 1.8)), notch=i * 3 + q)
        if hot: vein(f, [P[1], P[2]], 0.8, i, False)
    c = Clay(f); c.blob(X, Y, 9.2, 8.6, -face, 0, hot=True); c.blob(*fl(-face, 5, 6), 6.5, 3.0, -face + 24, 1); c.render(); g = lambda d, o: fl(-face, d, o)
    plate(f, [g(9, -2), g(4, -8.6), g(-3, -8.0), g(-9, -11), g(-7, -3), g(-1, -0.5), g(5, 1.5)], (g(9, -2), g(-8, -5)), notch=21)


def arms(only) -> None:
    r = np.random.default_rng(5); bits = [(r.uniform(-1, 1), r.uniform(20, 90), r.uniform(60, 170), r.uniform(0.9, 2.2)) for _ in range(18)]
    for n, (P, ON, OFF) in enumerate(((P1, ON1, OFF1), (P2, ON2, OFF2)), 1):
        near = n == 2
        for tag, Q, T0, dur in (("", P, -0.5, 0.72), ("_on", ON, 0.0, 0.6), ("_off", OFF, 0.0, 0.55)):
            if only != (n, tag): continue
            fr, bk = [], []
            for k in range(int(round(dur * FPS))):
                f, t = Frame(AW, AH), T0 + k / FPS; hand, sp, face = at(Q, t); shake = 0.8 * math.sin(k * 2.4) if tag == "_off" and t < 0.25 else 0.0
                if tag != "_off" and (-0.06 < t <= 0.12 if tag == "" else False):                                              # the claws' wake: streaks where they were just before
                    old = [at(Q, max(T0, t - s))[0] for s in (0.05, 0.035, 0.02, 0.0)]
                    old = [q for i, q in enumerate(old) if i == 0 or math.dist(q, old[i - 1]) > 0.8]
                    if len(old) > 1 and math.dist(old[0], old[-1]) > 6:
                        for o in (-9, -3, 3, 9): p = [(AX + x + o * 1.5, AG - y - 6) for x, y in old]; stroke(f, p, 0.7, 3.4, FIRE[1]); stroke(f, p, 0.7, 1.8, FIRE[3])
                if tag == "_on" and t < 0.05:                                                                                     # he leapt clear: the air it tore on its way down
                    for o in (-13, -4, 5, 14): x = AX + hand[0] + o; f.line(x, AG - 50, x, AG - 16, 0.8, 3.6, FIRE[1]); f.line(x, AG - 42, x, AG - 16, 0.7, 2.0, FIRE[3])
                reach(f, (hand[0] + shake, hand[1] + shake), sp, face, near, True)
                hide = np.zeros(f.x.shape, bool); out = AX + 96 + 38 * (ease((t + 0.5) / 0.12) if tag == "" else 1.0 - max(0.0, (t - 0.42) / (dur - 0.42))); f.a[f.x > out] = 0                                                # it comes out of the gate and goes back into it
                if tag == "_on" and t > 0.03:
                    u = t - 0.03
                    for sx, vx, vy, z in bits:
                        y = vy * u * 1.15 - 330 * u * u
                        if y > -1: x = AX + 1 + sx * (15 + vx * u); q = z * 1.5; plate(f, [(x - q, AG - y), (x - q * 0.2, AG - y - q), (x + q, AG - y - q * 0.3), (x + q * 0.4, AG - y + q)], mat=(ASH_D, ASH_D, ASH, ASH, ASH_L))
                f.put(f.y > AG + 4, (0, 0, 0), 0); g = Frame(AW, AH); far = f.x > AX + 76; g.a[far] = f.a[far]; f.a[far] = 0; fr.append(f); bk.append(g)        # the shoulder half goes behind the warlock
            save(OUT, "gate_arm%d%s" % (n, tag), fr, FPS, (AX, AG)); save(OUT, "gate_arm%d%s_back" % (n, tag), bk, FPS, (AX, AG))


def crater() -> None:
    """The stones give way under the hand: cracks run out, a ring of dust and fire rolls along the floor (0.75 s, from the moment it lands; behind the fighters)."""
    W, H, cx, gy = 132, 50, 66.0, 38.0; r = np.random.default_rng(31); fr = []; cr = []
    for i in range(11):
        a = 2 * math.pi * (i + r.uniform(-0.25, 0.25)) / 11; p = [(cx, gy)]
        for q in range(1, 5): L = 11.0 * q * r.uniform(0.85, 1.1); b = a + r.uniform(-0.2, 0.2); p.append((cx + L * math.cos(b), gy + L * math.sin(b) * 0.24))
        cr.append(p)
    sl = [(r.uniform(0, 6.28), r.uniform(12, 30), r.uniform(5, 9)) for _ in range(13)]
    for k in range(45):
        f, t = Frame(W, H), k / FPS; n = min(4, 1 + k // 2); fade = 1 - max(0.0, (t - 0.42) / 0.33)
        for p in cr:
            q = p[:n + 1]
            if fade > 0.05: stroke(f, q, 4.6 * fade, 1.4 * fade, INK); stroke(f, q, 2.6 * fade, 0.9, FIRE[3] if t < 0.12 else FIRE[2] if t < 0.28 else FIRE[1] if t < 0.45 else FIRE[0])
        for a, d, w in sl:                                                                                                       # slabs tipped up round the hole
            up = ease(t / 0.07) * (1 - max(0.0, (t - 0.4) / 0.3)); x, y = cx + d * math.cos(a), gy + d * math.sin(a) * 0.24
            if up > 0.1: s = 1 if math.cos(a) > 0 else -1; plate(f, [(x - s * w * 0.6, y + 1), (x + s * w * 0.35, y - 9 * up * (0.5 + w / 12)), (x + s * w * 0.8, y - 6 * up), (x + s * w * 0.5, y + 1.6)], mat=(ASH_D, ASH_D, ASH, ASH, ASH_L))
        R = 60 * ease(t / 0.5, 2.0); n2 = NO.at(np.arctan2((f.y - gy) / 0.24, f.x - cx) * 3.8 + 12, np.full(f.x.shape, t * 4)); d = np.hypot(f.x - cx, (f.y - gy) / 0.24); th = 11 * (1 - t / 0.75); ring = np.abs(d - R + (n2 - 0.5) * 12)
        hi = np.clip((gy - f.y) / (11 * (1 - t / 0.75) + 0.1), 0, 9); edge = np.abs(np.abs(f.x - cx) - R); f.put((edge < 9 * (1 - t / 0.75) * (0.5 + n2)) & (hi < 0.4 + 0.8 * n2) & (f.y <= gy + 1), ASH_D); f.put((edge < 6 * (1 - t / 0.75) * (0.4 + n2)) & (hi < 0.2 + 0.7 * n2) & (f.y <= gy), ASH); f.put((ring < th * 0.5) & (n2 > 0.34) & (f.y >= gy - 1), ASH if t > 0.2 else FIRE[3])
        fr.append(f)
    save(OUT, "gate_crater", fr, FPS, (cx, gy))


def breath() -> None:
    CX = 54.0; W, H, gy = 162, 112, 102.0; no = Noise(71, 30, 24); r = np.random.default_rng(7); near, far = [], []; mx, my = CX + MOUTH[0] + 8, gy - MOUTH[1]; tx, ty = CX - 2, gy - 16
    L = math.hypot(tx - mx, ty - my); ux, uy = (tx - mx) / L, (ty - my) / L; sp = [(r.uniform(0, 0.75), r.uniform(-1, 1), r.uniform(30, 120), r.uniform(40, 130), r.uniform(0.8, 1.8)) for _ in range(60)]
    for k in range(60):
        F, B, t = Frame(W, H), Frame(W, H), k / FPS; head = min(1.0, t / 0.22) ** 1.4 * (L + 6); tail = max(0.0, (t - 0.76) / 0.2) ** 1.5 * (L + 10); dx, dy = F.x - mx, F.y - my; u = dx * ux + dy * uy; v = -dx * uy + dy * ux; q = np.clip(u / L, 0, 1.2)
        wide = 3.0 + 13.5 * q ** 0.9; n = no.at(u / 7.0 - t * 34 + 60, v / 5.0 + 12); wav = 1.6 * np.sin(u / 9.0 - t * 26)
        h = 1.35 - (np.abs(v + wav) / wide) ** 2.2 + (n - 0.5) * (0.75 + 0.7 * q) - np.clip((u - head + 7) / 7, 0, 3) - np.clip((tail - u + 7) / 9, 0, 3); heat(F, np.where((u > 0) & (F.y < gy + 2), h, -1), (0.08, 0.34, 0.66, 1.0, 1.38))
        for i in range(13):                                                                                                     # the river is made of them
            z = (0, 1, 0, 2, 1)[i % 5]; q0 = (t - 0.01 - i * 0.058) / 0.25; side = (0.0, -0.75, 0.55, 0.9, -0.3)[i % 5]
            if 0.05 < q0 < 1 and t < 0.92: d = L * q0 ** 1.2; o = side * (2 + 10 * q0); ghost(F, mx + ux * d - uy * o, my + uy * d + ux * o, math.degrees(math.atan2(uy, ux)), z if q0 > 0.35 else 2, k + i * 7, max(0.0, (q0 - 0.86) / 0.2), 24 if q0 > 0.3 else 10)
        hit = max(0.0, min(1.0, (t - 0.2) / 0.12)) * (1 - max(0.0, (t - 0.76) / 0.22) ** 1.3)
        for f, gain, w, seed in ((B, 54, 34, 0), (F, 20, 40, 7)):
            if hit <= 0.03: continue
            X, up = f.x - CX, gy - f.y + (3 if seed == 0 else -1); tall = 3 + gain * hit * (0.5 + 0.95 * no.at(f.x / 7.0 + seed, np.full(f.x.shape, t * 7 + seed))); s = np.clip(up / tall, 0, 2)
            h2 = 1.04 - s - (np.abs(X + 2) / w) ** 4 + (no.at(f.x / 5.0 + seed, f.y / 6.0 + t * 15) - 0.5) * (0.65 + 0.7 * s) - 0.6 * (1 - hit); keep = f.a.copy(); heat(f, np.where(up > -2, h2, -1)); over = keep[..., 3] > 0
            if seed: hot = over & (keep[..., 0] >= 90); f.a[hot] = keep[hot]
        for i in range(9):                                                                                                      # they break on him and are flung up behind him
            u3 = (t - 0.25 - i * 0.055) / 0.36; sd = (-1, 0.5, -0.4, 1, -0.75, 0.2, 0.8, -0.1, -0.9)[i]
            if 0 < u3 < 1: ghost(B, CX + sd * (10 + 22 * u3), gy - 22 - 58 * u3, 270 + sd * 34, (1, 0, 2)[i % 3], k + i * 5, max(0.0, (u3 - 0.4) / 0.6), 20)
        for t0, sx, vx, vy, z in sp:
            u2 = t - 0.22 - t0
            if 0 < u2 < 0.4: x, y = CX + sx * (10 + vx * u2), gy - 10 - vy * u2 + 120 * u2 * u2; e = 1 - u2 / 0.4; x2, y2 = x - sx * vx * 0.05, y + (vy - 240 * u2) * 0.05; F.line(x, y, x2, y2, 1.6 * z * e + 0.6, 0.6, FIRE[1]); F.line(x, y, x2, y2, 0.8 * z * e + 0.4, 0.4, FIRE[3])
        for f in (F, B): f.put(f.y > gy + 3, (0, 0, 0), 0)
        near.append(F); far.append(B)
    save(OUT, "hell_breath", near, FPS, (CX, gy)); save(OUT, "hell_breath_far", far, FPS, (CX, gy))


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(8) as p: [q.get() for q in [p.apply_async(fn) for fn in (hellgate, crater, breath)] + [p.apply_async(arms, ((n, t),)) for n in (1, 2) for t in ("", "_on", "_off")]]
