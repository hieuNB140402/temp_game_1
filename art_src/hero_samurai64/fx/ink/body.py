"""Undying Flame Body, the change: hellfire rolls up out of the ground and closes over him, an Oni of ink and fire opens its eyes behind him, drives itself into his
body, and the fire bursts off the thing that stands there now.
  python -I body.py <out root> [preview.png]   body_ink_oni (behind him), body_ink_fire_b (behind), body_ink_fire_f (in front): his feet, start 0.50"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oni import *
from pyre import DARK, DT, flame, ct, puffs

S, C, SLAM, BANG = (150, 160), (80.0, 140.0), 0.33, 0.40      # the mask starts to dive / it is in him
yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, up = xx - C[0], C[1] - yy
MID = (C[0] + 2, C[1] - 74)
K = [(1.0, 0), (0.88, 0.22), (0.68, 0.55), (0.46, 0.85), (0.34, 1.0)]     # size, how far down into him

def mask(i, t, high, eyes, cool=0):
    k, d = K[i]; im = canvas(S); o = Oni(S, (MID[0], MID[1] + 42 * d), k * 0.92); o.paint(im, t, high=high, ramp=DARK, eyes=eyes, cool=cool); return im

def oni():
    F = noise(S, 11, 6) * 0.65 + noise(S, 4, 8) * 0.35; r = random.Random(4); out = []; e = [(r.uniform(0.12, 0.4), MID[0] + r.uniform(-30, 30), MID[1] + r.uniform(-30, 34), r.uniform(-14, 14), r.uniform(-90, -30), r.uniform(0.15, 0.3)) for _ in range(50)]
    for f in range(int(SLAM * 60) + 1):
        t = f * DT; g = np.clip((t - 0.08) / 0.15, 0, 1); im = canvas(S)
        if g > 0:
            m = mask(0, t, 8 + 18 * g + (8 if t > 0.25 else 0), 0.0 if t < 0.22 else 2.0 if t < 0.27 else 1.7, 1 if g < 0.5 else 0)
            if g < 1: burn_away(m, F * 0.6 + 0.4 * (1 - yy / S[0]), (1 - g) * 0.95, DARK)
            im = m
        sparks(im, t, e, DARK); out.append(im)
    return out, C

def fire(front):
    sd = 200 if front else 240; big, mid, fine = noise((1100, 220), 12, sd), noise((1100, 220), 6, sd + 1), noise((1100, 220), 3, sd + 2); n1, n2 = noise((400, 400), 6, 74), noise((400, 400), 3, 75); r = random.Random(sd); out = []; B = 1.0
    e = [(r.uniform(0.04, BANG), C[0] + r.uniform(-24, 24), C[1] - r.uniform(0, 44), r.uniform(-14, 14), r.uniform(-120, -40), r.uniform(0.2, 0.4)) for _ in range(60)] + [(BANG + r.uniform(0, 0.10), C[0] + r.uniform(-18, 18), C[1] - r.uniform(4, 56), r.uniform(-120, 120), r.uniform(-150, 10), r.uniform(0.25, 0.6)) for _ in range(110)]
    dr = [(BANG, C[0] + r.uniform(-12, 12), C[1] - r.uniform(14, 46), r.uniform(-260, 260), r.uniform(-240, 40), r.choice((1, 2, 2, 3)), r.uniform(0.2, 0.42)) for _ in range(40)]
    smoke = [(BANG + 0.01 + i * 0.008, C[0] + s * r.uniform(10, 18), C[1] - r.uniform(2, 10), s * r.uniform(16, 44), -r.uniform(2, 24), r.uniform(6, 10), r.uniform(0.32, 0.55), i) for i, s in enumerate([-1, 1] * 7)]
    for f in range(64):
        t = f * DT; im = canvas(S); a = t - BANG; H = (10 + 52 * np.clip((t - 0.04) / 0.18, 0, 1) ** 0.8 + 16 * np.clip((t - 0.24) / 0.12, 0, 1)) * min(1, (t + DT) / 0.06); H = H * (0.80 if front else 1.15); H = H * (1 + 0.16 * (0.0 <= a < 0.04)); y = np.clip(up / H, 0, 1.6)
        if front: puffs(im, t, smoke, n1, n2)
        w = (27 - 9 * np.clip(y, 0, 1) + 9 * np.exp(-np.clip(up, 0, None) / 6.0)) * np.clip(0.35 + t / 0.12, 0, 1); c = (big[np.clip((yy * 0.5 + t * 120).astype(int), 0, 1099), 110] - 0.5) * 16 * y; sy = np.clip((yy * 0.6).astype(int) + int(t * 200), 0, 1099); sx = np.clip((X + 110).astype(int), 0, 219); n = ct(0.40 * big[sy, sx] + 0.36 * mid[sy, sx] + 0.24 * fine[sy, sx]); q = np.abs(X - c) / np.maximum(w, 1)
        close = np.clip((t - 0.10) / 0.12, 0, 1); base = 1.50 if front else 1.62; v = base - q * 0.9 - (1 - n) * (0.75 + 1.1 * y) - np.clip(y - 0.72, 0, 1) * 2.2
        if front: v = v - (1 - close) * np.clip((up - 9 - 34 * close) / 9, 0, 3)                     # it climbs up him before it shuts
        if a > 0:                                                                                    # torn off him: a hollow that opens from the middle
            rad = 84 * (1 - (1 - min(1, a / 0.26)) ** 2); d = np.hypot(X, (up - 30) * 0.92); v = v - np.clip((rad - d) / 9, 0, 3) - np.clip(a / 0.34, 0, 1) * 1.3 + 0.35 * np.exp(-((d - rad) / 7) ** 2)
        foot = -4.5 * np.sqrt(np.clip(1 - (X / 42) ** 2, 0, 1)) - 0.5; v = np.where(up > foot, v, -1); flame(im, v)
        if a > 0 and front:                                                                          # fire racing out along the ground
            R = 72 * (1 - (1 - min(1, a / 0.2)) ** 2); g = np.exp(-((np.abs(X) - R + 7) / 9.0) ** 2) * (1 - np.clip((a - 0.10) / 0.26, 0, 1)); hh = 4 + 17 * g; qq = np.clip(up, 0, None) / hh; flame(im, np.where((g > 0.12) & (up > -1.5 - 2.5 * g), 1.2 - qq - (1 - n) * (0.6 + 1.1 * qq), -1))
        if front and SLAM <= t < BANG + 0.001:
            i = 1 + min(3, int((t - SLAM) * 60 + 1e-6)); m = mask(i, t, 20, 1.6); k = m[..., 3] > 0; im[k] = m[k]
        if front and -0.001 <= a < 0.15: z = canvas(S); splash(z, (C[0] + 2, C[1] - 32), 70, 1 - (1 - min(1, (a + DT) / 0.07)) ** 2, 77, spikes=27, ramp=DARK, squash=0.85, hollow=0.35 + max(0, (a - 0.03) / 0.16)); k = z[..., 3] > 0; im[k] = z[k]
        if front and -0.001 <= a < 0.045: z = canvas(S); splash(z, (C[0] + 2, C[1] - 32), (40, 54, 30)[min(2, int(a * 60 + 0.01))], 1, 91, spikes=14); fill(im, z[..., 3] > 0, DARK[5])
        if front: drops(im, t, dr, DARK)
        sparks(im, t, e[::2] if front else e[1::2], DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    o = sys.argv[1]
    with Pool(3) as p:
        J = {"oni": p.submit(oni), "fire_b": p.submit(fire, False), "fire_f": p.submit(fire, True)}
        for k, j in J.items(): fr, c = j.result(); write(o, "body_ink_" + k, fr, c)
