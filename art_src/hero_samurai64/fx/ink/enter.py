"""He comes into the fight out of hell: a cut from below runs through the stones, tears them open into a jagged pit, he bursts out of it on a column of ink fire and lands in front of
it; the pit shuts and what is left of its fire runs home into the scabbard: he is its sheath. Times are the clip's (rig/tools/clips/enter.py).
  python -I enter.py <out root>    enter_ink_pit_b (behind him, 0 s), enter_ink_pit_f (over him, 0 s), both on the pit's middle; enter_ink_land (1.03 s) and enter_ink_home (1.38 s) on his place"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from step import *

BURST, SHUT0, SHUT1, LAND, HOME0, HOME = 0.40, 1.02, 1.32, 1.03, 1.38, 1.96
ct = lambda n, k=1.8: np.clip((n - 0.5) * k + 0.5, 0, 1)
ss = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
BIG, MID, FINE = noise((1400, 320), 14, 401), noise((1400, 320), 7, 402), noise((1400, 320), 3, 403)
JAG = np.stack([noise((8, 200), 4, s)[2] * 0.5 + noise((8, 200), 9, s + 9)[2] * 0.5 for s in (411, 412)])
ROCK = [(24, 21, 28), (44, 41, 50), (72, 70, 80), (106, 106, 114)]


def roll(x, up, t, sp):
    sy, sx = np.clip((900 - up * 0.74 + t * sp).astype(int), 0, 1399), np.clip((x * 1.3 + 160).astype(int), 0, 319)
    return ct(0.42 * BIG[sy, sx] + 0.34 * MID[sy, sx] + 0.24 * FINE[sy, sx]), sy, sx


def burn(im, v, sy, sx, ink=1.0):
    """Fire of ink: a dark red rim, hot only in a few seams, the body black and rolling."""
    fill(im, (v > -0.08) & (v <= 0), INK)
    for lo, i in ((0, 1), (0.11, 2), (0.34, 3), (0.80, 4)): fill(im, v > lo, DARK[i])
    k = 0.60 * BIG[np.clip(sy + 300, 0, 1399), sx] + 0.40 * MID[np.clip(sy + 170, 0, 1399), sx]
    lump = (v > 0.17) & (k > 0.485 - 0.05 * ink)
    fill(im, lump, DARK[1]); fill(im, lump & (k > 0.51 - 0.05 * ink), INK); fill(im, lump & (k > 0.66), INK2)


class Shard:
    """A slab of the floor thrown up: a faceted stone, lit red from below, turning; it lies still where it fell, then the shutting pit takes it."""
    def __init__(self, r, x, y, vx, vy, n, t0):
        self.a = [(r.uniform(0.7, 1.15) * n, i * 1.257 + r.uniform(-0.3, 0.3)) for i in range(5)]; self.p, self.v, self.w, self.t0, self.n = (x, y), (vx, vy), r.uniform(-9, 9), t0, n

    def draw(self, im, t, floor):
        s = t - self.t0
        if s < 0: return
        land = (-self.v[1] + math.sqrt(self.v[1] ** 2 + 2 * 620 * max(0.1, floor - self.p[1]))) / 620; s2 = min(s, land)
        if s > land + 0.25: return
        x, y, q = self.p[0] + self.v[0] * s2, self.p[1] + self.v[1] * s2 + 310 * s2 * s2, self.w * s2
        P = [(x + d * math.cos(b + q), y + 0.8 * d * math.sin(b + q)) for d, b in self.a]; m = poly(im.shape[:2], P); yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]] + 0.5
        fill(im, m, ROCK[1]); fill(im, m & (yy < y - 0.25 * self.n), ROCK[2]); fill(im, m & (yy < y - 0.55 * self.n), ROCK[3]); fill(im, m & (yy > y + 0.30 * self.n), ROCK[0]); fill(im, m & (yy > y + 0.55 * self.n) & (s < 0.35), DARK[2])


W0, H0, SLANT = 35.0, 13.0, -0.07      # half the pit's length and depth, the way the cut leans
PS, PC = (184, 176), (88.0, 144.0)


def pit(front):
    r = random.Random(61 if front else 62); S, C = PS, PC; YY, XX = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, UP = XX - C[0], C[1] - YY; out = []; sw = noise((60, 760), 7, 11)
    e = [(0.01 + 0.08 * k, C[0] - W0 + 2 * W0 * k, C[1] - 1, r.uniform(-20, 70), r.uniform(-170, -40), r.uniform(0.14, 0.34)) for k in (r.random() for _ in range(40))]
    e += [(BURST + r.uniform(-0.04, 0.35), C[0] + r.uniform(-16, 16), C[1] - r.uniform(0, 40), r.uniform(-34, 40), r.uniform(-230, -70), r.uniform(0.2, 0.5)) for _ in range(80)]
    e += [(r.uniform(0.6, 1.2), C[0] + r.uniform(-24, 24), C[1] - r.uniform(0, 4), r.uniform(-8, 8), r.uniform(-90, -30), r.uniform(0.2, 0.45)) for _ in range(34)]
    dr = [(BURST + r.uniform(0, 0.05), C[0] + r.uniform(-14, 14), C[1] - 3, r.uniform(-150, 170), r.uniform(-300, -90), r.choice((1, 2, 2, 3)), r.uniform(0.25, 0.5)) for _ in range(26 if front else 12)]
    st = [Shard(r, C[0] + x, C[1] - 1, x * r.uniform(1.2, 3.2) + r.uniform(-20, 20), -r.uniform(90, 230), r.uniform(1.8, 4.4), t0) for x, t0 in [(r.uniform(-25, 25), 0.09 + r.uniform(0, 0.07)) for _ in range(9)] + [(r.uniform(-20, 20), BURST + r.uniform(-0.03, 0.04)) for _ in range(9)]]
    u = X / W0; mid = SLANT * X                                       # up from the pivot: the line of the cut
    ix = np.clip((X * 1.4 + 100).astype(int), 0, 199)
    body = np.clip(1 - np.abs(u), 0, 1) ** 0.62
    for f in range(int(round(1.66 / DT))):
        t = f * DT; im = canvas(S)
        run = min(1.12, t / 0.075); op = 1 - (1 - np.clip((t - 0.09) / 0.17, 0, 1)) ** 2.2; op = op * (1 + 0.16 * math.exp(-((t - BURST - 0.05) / 0.06) ** 2)); shut = ss(SHUT0, SHUT1, t); op = op * (1 - shut)
        reach = (u + 1) / 2 < run
        far, near = H0 * op * body * (0.60 + 0.95 * JAG[0][ix]), H0 * op * body * (0.32 + 0.62 * JAG[1][ix])
        ins = reach & (UP < mid + far) & (UP > mid - near) & (np.abs(u) < 1)
        if not front:
            p = np.clip((mid + far - UP) / np.maximum(far + near, 0.5), 0, 1); jag = JAG[0][(ix * 3) % 200]; q = p + 0.22 * (jag - 0.5)      # 0 at the far lip, 1 at the near one: the far wall goes down into the dark
            fill(im, ins, INK); fill(im, ins & (q < 0.50), DARK[0]); fill(im, ins & (q < 0.40), ROCK[0]); fill(im, ins & (q < 0.27) & (JAG[1][(ix * 5) % 200] > 0.42), ROCK[1])
            glow = q + 0.20 * (MID[np.clip((UP * 2 + 300 + t * 90).astype(int), 0, 1399), np.clip((X * 2 + 160).astype(int), 0, 319)] - 0.5) + 0.10 * (t > BURST - 0.12) - 0.55 * np.abs(u) ** 2; g = np.clip((t - 0.14) / 0.1, 0, 1)
            for lo, i in ((0.66, 1), (0.74, 2), (0.83, 3), (0.93, 4)): fill(im, ins & (glow > lo + 0.3 * (1 - g)), DARK[i])           # the fire of hell at the bottom
            lip = reach & (np.abs(u) < 1) & (UP >= mid + far - 0.6) & (UP < mid + far + (0.6 + 2.6 * (JAG[1][(ix * 2) % 200] > 0.5)) * min(1, op * 1.4)); fill(im, lip, ROCK[2]); fill(im, lip & (UP > mid + far + 1.2), ROCK[3])   # slabs tilted up round it
            if op > 0.02 and t > BURST - 0.06:                                               # fire licking off the far lip, then the column that throws him out
                n, sy, sx = roll(X, UP, t, 210); b = np.clip((t - BURST + 0.05) / 0.10, 0, 1); fall = ss(0.60, 0.92, t)
                h = (3 + 9 * JAG[0][(ix * 2) % 200]) * np.clip(b, 0, 1) * op * np.clip(1.1 - np.abs(u), 0, 1) ** 0.5 + 0.01; q = np.clip(UP - mid - far + 1, 0, None) / h
                v = np.where((UP > mid + far - 1) & (np.abs(u) < 0.96), 1.14 - q - (1 - n) * (0.45 + 1.0 * q), -1)
                if b > 0:
                    hh = 112 * (1 - (1 - b) ** 2.2) * (1 - 0.80 * fall) + 0.01; y = np.clip(UP, 0, None) / hh; lean = 0.10 * UP + 5 * np.sin(UP * 0.06 - t * 10) * np.clip(y, 0, 1); w = (17 - 8 * np.clip(y, 0, 1) + 6 * np.exp(-np.clip(UP, 0, None) / 7)) * (1 - 0.35 * fall)
                    c = np.where(UP > mid - near * 0.4, 1.52 - np.abs(X - lean) / w * 0.95 - (1 - n) * (0.62 + 1.0 * y) - np.clip(y - 0.6, 0, 1) * 1.1 - 2.6 * fall * np.clip(y * 1.4, 0.55, 1), -1); v = np.maximum(v, c)
                burn(im, v, sy, sx, 1.0 - 0.4 * fall)
        else:
            fill(im, reach & (np.abs(u) < 1) & (np.abs(UP - mid + near) < 0.8) & (t > 0.06) & (op > 0.01), ROCK[3]); fill(im, reach & (np.abs(u) < 0.98) & (UP < mid - near - 0.4) & (UP > mid - near - 2.6 - 1.6 * (JAG[0][(ix * 2) % 200] > 0.5)) & (op > 0.1), ROCK[1])
            if op > 0.05 and t > BURST - 0.02:
                n, sy, sx = roll(X + 40, UP, t, 190); h = (1 + 3 * JAG[1][(ix * 2) % 200] + 6 * JAG[1][(ix * 2) % 200] * ss(BURST - 0.05, BURST + 0.05, t) + 15 * math.exp(-((t - BURST - 0.06) / 0.09) ** 2)) * op * np.clip(1.05 - np.abs(u), 0, 1) ** 0.5 + 0.01; base = mid - near; q = np.clip(UP - base, 0, None) / h
                burn(im, np.where((UP > base - 0.5) & (np.abs(u) < 0.97), 1.10 - q - (1 - n) * (0.65 + 1.0 * q), -1), sy, sx, 0.6)
            if t < 0.16:                                                  # the cut itself: a white line through the stones, its light thrown up out of the slit
                k = 1 - ss(0.07, 0.16, t); w = np.clip(1 - np.abs(u) ** 2.2, 0, 1); d = np.abs(UP - mid); head = np.clip(1 - np.abs((u + 1) / 2 - run) / 0.16, 0, 1) * (run < 1.1)
                fan = (13 * w + 26 * head * np.clip((run - (u + 1) / 2) / 0.10, 0, 1)) * k * (0.45 + 0.9 * JAG[1][(ix * 5) % 200]); up = UP - mid; on = reach & (np.abs(X - 0) < W0 * 1.12)
                fill(im, on & (up > 0) & (up < fan), DARK[1]); fill(im, on & (up > 0) & (up < fan * 0.66), DARK[3]); fill(im, on & (up > 0) & (up < fan * 0.32), DARK[4])
                fill(im, on & (d < 3.0 * k * w + 0.6), INK); fill(im, on & (d < 1.9 * k * w), DARK[4]); fill(im, on & (d < 1.2 * k * w + 0.3), DARK[5])
            if shut > 0.85 and t < SHUT1 + 0.2: fill(im, (np.abs(u) < 1 - ss(SHUT1 - 0.10, SHUT1 + 0.08, t)) & (np.abs(UP - mid) < 0.8), DARK[3 if t < SHUT1 + 0.06 else 1])       # the seam goes out from both ends
        for i, s in enumerate(st):
            if (i % 3 != 0) == front: s.draw(im, t, C[1] + 5 + i % 4)
        drops(im, t, dr, DARK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C


def land():
    """He comes down: the floor cracks under the front foot, ink and low fire are pressed out along the stones to both sides."""
    S, C = (112, 224), (106.0, 90.0); r = random.Random(71); YY, XX = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, UP = XX - C[0] - 6, C[1] - YY; out = []
    segs = []
    for i in range(8):
        a = i * 0.785 + r.uniform(-0.2, 0.2); p = (0.0, 0.0)
        for j in range(4): q = (p[0] + math.cos(a) * r.uniform(9, 17), p[1] + math.sin(a) * r.uniform(2.8, 4.6) + r.uniform(-1.2, 1.2)); segs.append((p, q, 1.2 - 0.2 * j, j / 4)); p = q; a += r.uniform(-0.4, 0.4)
    D = np.full(S, 99.0); K = np.zeros(S)
    for (ax, ay), (bx, by), w, k in segs:
        dx, dy = bx - ax, by - ay; u = np.clip(((X - ax) * dx + (-UP - 1 - ay) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot(X - ax - u * dx, -UP - 1 - ay - u * dy) / w; K = np.where(d < D, k + u / 4, K); D = np.minimum(D, d)
    st = [Shard(r, C[0] + 6 + s * r.uniform(4, 14), C[1] - 1, s * r.uniform(50, 230), -r.uniform(100, 290), r.uniform(1.8, 4.8), r.uniform(0, 0.03)) for s in (-1, 1) for _ in range(11)]
    slab = [(s * (r.uniform(17, 21) + 13 * k) + s * 2, r.uniform(8, 11) * (1 - 0.18 * k), r.uniform(14, 20) * (1 - 0.27 * k), s, 0.018 * k, r.uniform(-2, 3)) for s in (-1, 1) for k in range(3)]      # stones of the floor thrown on end round him
    dr = [(r.uniform(0, 0.03), C[0] + 6, C[1] - 2, s * r.uniform(90, 380), r.uniform(-260, -40), r.choice((1, 2, 2, 3)), r.uniform(0.2, 0.42)) for s in (-1, 1) for _ in range(20)]
    e = [(r.uniform(0, 0.12), C[0] + 6 + r.uniform(-30, 30), C[1] - r.uniform(0, 8), r.uniform(-110, 110), r.uniform(-170, -20), r.uniform(0.2, 0.5)) for _ in range(76)]
    for f in range(66):
        t = f * DT; im = canvas(S); die = ss(0.24, 0.62, t); on = (K < min(1.0, (t + DT) / 0.07)) & (K < 1.02 - die)
        fill(im, on & (D < 0.72), INK); fill(im, on & (D < 0.42) & (t < 0.40), DARK[4 if t < 0.06 else 3 if t < 0.16 else 2])
        rr = 88 * (1 - (1 - min(1, (t + DT) / 0.20)) ** 2.2); edge = np.abs(X) / max(rr, 1); n, sy, sx = roll(X - np.sign(X) * t * 90, UP, t, 150)
        h = (4 + 27 * np.exp(-((edge - 0.86) / 0.15) ** 2)) * np.clip((1.05 - edge + 0.10 * (JAG[0][np.clip((UP * 5 + 20).astype(int), 0, 199)] - 0.5)) / 0.20, 0, 1) ** 0.7 * np.clip((t + DT) / 0.05, 0, 1) * (1 - ss(0.14, 0.46, t)) + 0.01; q = np.clip(UP, 0, None) / h
        burn(im, np.where((edge < 1.04) & (np.abs(X) > 5) & (UP > -1.5) & (h > 1), 1.16 - q - (1 - n) * (0.55 + 1.0 * q) - np.clip(0.72 - edge, 0, 1) * 2.4, -1), sy, sx, 0.8)
        for x0, bw, hh, sd, t0, dy in slab:                                # up in two frames, a breath, then they sink back
            k = np.clip((t + DT - t0) / 0.045, 0, 1) * (1 + 0.12 * math.exp(-((t - t0 - 0.06) / 0.03) ** 2)) * (1 - ss(0.36, 0.62, t - t0 * 2))
            if k < 0.06: continue
            bx, by, H = C[0] + 6 + x0, C[1] + dy, hh * k; ln = sd * (1 + 0.24 * hh)
            P = [(bx - bw * 0.6, by), (bx - bw * 0.35 + ln * 0.7 * k, by - H * 0.78), (bx + ln * k, by - H), (bx + bw * 0.4 + ln * 0.8 * k, by - H * 0.7), (bx + bw * 0.6, by)]; m = poly(S, P); mid = bx + ln * k * np.clip((by - YY) / max(H, 1), 0, 1)
            fill(im, poly(S, [(x + (1 if x > bx else -1), y - 1) for x, y in P]), INK); fill(im, m, ROCK[1]); fill(im, m & ((XX - mid) * -sd > 0), ROCK[2]); fill(im, m & (YY < by - H * 0.80), ROCK[3]); fill(im, m & (YY > by - H * 0.32), ROCK[0]); fill(im, m & (YY > by - H * 0.16) & (t < 0.3), DARK[2])
        for s in st: s.draw(im, t, C[1] + 7)
        drops(im, t, dr, DARK); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C


HS2, HC2, MOUTH = (74, 112), (78.0, 62.0), (-2.0, 25.0)               # the scabbard's mouth: art px from his feet, up


def home():
    """The pit is shut: its last fire runs over the stones, up round him and into the scabbard; the guard meets the mouth."""
    S, C = HS2, HC2; YY, XX = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, UP = XX - C[0], C[1] - YY; r = random.Random(81); s = np.linspace(0, 1, 110)[:, None]; ways = []; out = []
    for i, (x0, u0, bx, bu, w, t0) in enumerate([(-54, 1, -12, -3, 7.0, 0.0), (-40, 2, -24, 16, 6.2, 0.05), (-26, 1, 22, 0, 6.4, 0.04), (-46, 3, -30, 34, 5.2, 0.09), (-18, 0, 26, 14, 5.4, 0.10)]):
        P = (1 - s) ** 2 * np.array([x0, u0]) + 2 * (1 - s) * s * np.array([bx, bu]) + s ** 2 * np.array(MOUTH); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); k = ((X[..., None] - P[:, 0]) ** 2 + (UP[..., None] - P[:, 1]) ** 2).argmin(-1)
        ways.append((s[k, 0], (X - P[k, 0]) * -T[k, 1] + (UP - P[k, 1]) * T[k, 0], w, t0, i))
    e = [(HOME - HOME0 + r.uniform(0, 0.04), C[0] + MOUTH[0], C[1] - MOUTH[1], r.uniform(-46, 46), r.uniform(-60, 12), r.uniform(0.12, 0.26)) for _ in range(16)]; span = HOME - HOME0
    for f in range(int((span + 0.32) / DT)):
        t = f * DT; im = canvas(S)
        for q, off, w0, t0, i in ways:
            u = (t - t0) / (span - 0.03 - t0)
            if not 0 < u < 1.1: continue
            head, tail = min(1.0, (u / 0.62) ** 1.5), np.clip((u - 0.34) / 0.68, 0, 1.02) ** 1.5
            n = ct(MID[np.clip((off * 0.9 + 40 * i + 200).astype(int) % 1400, 0, 1399), np.clip((q * 110 - t * 210).astype(int) % 320, 0, 319)] * 0.6 + FINE[np.clip((off * 0.9 + 23 * i + 200).astype(int) % 1400, 0, 1399), np.clip((q * 130 - t * 260).astype(int) % 320, 0, 319)] * 0.4)
            w = w0 * (1.15 - 0.85 * q) * np.clip((q - tail) / 0.45, 0, 1) ** 0.8 * np.clip((head - q) / 0.10 + 0.2, 0, 1); v = np.where((q >= tail) & (q <= min(head, 0.985)) & (q > 0) & (w > 0.3), 1.12 - np.abs(off - 5 * np.sin(q * 9 - t * 17 + i) * np.sin(np.pi * q) ** 0.8) / np.maximum(w, 0.3) - (1 - n) * 1.05, -1)
            fill(im, (v > -0.10) & (v <= 0), INK)
            for lo, c in ((0, 1), (0.16, 2), (0.42, 3), (0.78, 4)): fill(im, v > lo, DARK[c])
            fill(im, (v > 0.24) & (FINE[np.clip((off * 0.8 + 300).astype(int) % 1400, 0, 1399), np.clip((q * 90 - t * 200).astype(int) % 320, 0, 319)] > 0.60), INK)
        a = t - span
        if -1e-6 <= a < 0.10:                                              # shut: one breath of light across the scabbard's line
            k = 1 - a / 0.10; u = (X - MOUTH[0]) * 0.94 + (UP - MOUTH[1]) * 0.34; w = (UP - MOUTH[1]) * 0.94 - (X - MOUTH[0]) * 0.34
            for ln, th, c in ((13, 1.7, 2), (10, 1.1, 4), (6, 0.8, 5)): fill(im, (np.abs(w) / (ln * k) + np.abs(u) / th < 1) | (np.abs(u) / (ln * 0.5 * k) + np.abs(w) / th < 1), DARK[c])
        sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    with Pool(4) as p:
        J = {"pit_b": p.submit(pit, False), "pit_f": p.submit(pit, True), "land": p.submit(land), "home": p.submit(home)}
        for k, j in J.items(): fr, c = j.result(); write(sys.argv[1], "enter_ink_" + k, fr, c)
