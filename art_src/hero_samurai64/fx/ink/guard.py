"""Purgatory Guard: as he locks his stance a ring of ink is painted round his feet and an Oni of cold soul fire opens its eyes behind him.
  python -I guard.py <out root> [preview.png]   guard_ink_oni (t 0.70, behind him), guard_ink_ring_b / _f (0.80, behind / in front), guard_ink_burst (1.025, two shields)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oni import *
DT = 1 / 60
S, C = (190, 170), (85.0, 105.0)          # the mask's middle
ONI = Oni(S, C, 0.72)
FIELD = noise(S, 11, 6) * 0.65 + noise(S, 4, 8) * 0.35

def oni():
    r = random.Random(4); out = []
    e = [(r.uniform(0.05, 0.75), C[0] + r.uniform(-26, 26), C[1] + r.uniform(-30, 34), r.uniform(-14, 14), r.uniform(-90, -30), r.uniform(0.2, 0.45)) for _ in range(70)]
    for f in range(54):                    # 0.9 s
        t = f * DT; im = canvas(S)
        grow = min(1, t / 0.19); fade = max(0, (t - 0.52) / 0.36)
        ey = 0.0 if t < 0.17 else 2.0 - (t - 0.2) / 0.16 if t < 0.36 else 1.0
        ONI.paint(im, t, high=(7 + 15 * grow) * (1 + 0.45 * (0.2 < t < 0.3)) * (1 - 0.3 * fade), eyes=min(2.0, ey), cool=1 if t < 0.1 else 0 if fade < 0.55 else 1)
        if grow < 1:                       # it comes out of the smoke, from below
            fld = FIELD * 0.6 + 0.4 * (1 - ONI.yy / S[0]); q = (1 - grow) * 0.95
            burn_away(im, fld, q, SOUL)
        if fade > 0: burn_away(im, FIELD * 0.7 + 0.3 * (ONI.yy / S[0]) * -1 + 0.3, fade * 0.95 + 0.05, SOUL)
        sparks(im, t, e, SOUL); out.append(im)
    return out

RS, RC = (56, 170), (85.0, 26.0)
def ring(front):
    yy, xx = np.mgrid[0:RS[0], 0:RS[1]] + 0.5
    ex, ey = (xx - RC[0]) / 43.0, (yy - RC[1]) / 9.5
    d = np.hypot(ex, ey); a = (np.degrees(np.arctan2(ey, ex)) - 200) % 360   # painted from behind him, round the front, and nearly closed
    g, g2 = noise((60, 380), 4, 3), noise(RS, 5, 12); out = []; r = random.Random(9 + front)
    e = [(r.uniform(0.08, 0.5), RC[0] + 42 * math.cos(q), RC[1] + 9 * math.sin(q), r.uniform(-10, 10), r.uniform(-70, -20), r.uniform(0.15, 0.4)) for q in (r.uniform(0.1, 3.0) + (0 if front else 3.14) for _ in range(26))]
    for f in range(46):
        t = f * DT; im = canvas(RS); up = min(1, (f + 1) / 7) * 345
        u = a / 345; w = 0.24 * np.clip(u / 0.12, 0, 1) ** 0.6 * (1 - 0.7 * np.clip((u - 0.35) / 0.65, 0, 1))
        k = (1.0 - d) / np.maximum(w, 1e-3)
        lick = (0.5 + 1.0 * noise((RS[0], RS[1] + 200), 5, 21)[:, int(t * 60):int(t * 60) + RS[1]]) * 0.10
        on = (a < up) & (u > 0.004); half = (ey >= 0) if front else (ey < 0)
        dry = g[np.clip((k * 30).astype(int), 0, 59), np.clip(a.astype(int), 0, 379)] < np.clip((u - 0.45) * 1.3, 0, 0.62)
        cool = 0 if t < 0.2 else 1 if t < 0.35 else 2
        fl = on & half & (d >= 1.0) & (d < 1 + lick)
        fill(im, fl, SOUL[max(0, 3 - cool)]); fill(im, fl & (d < 1 + lick * 0.5), SOUL[max(0, 4 - cool)])
        b = on & half & (k >= 0) & (k <= 1) & ~dry
        fill(im, b, INK); fill(im, b & (k < 0.36), SOUL[max(0, 2 - cool)]); fill(im, b & (k < 0.2), SOUL[5 - cool])
        fill(im, b & (k > 0.9), SOUL[1])
        if t < 0.12: fill(im, b & (a > up - 26), SOUL[5])
        if t > 0.3: burn_away(im, g2, (t - 0.3) * 2.1 + 0.12, SOUL)
        sparks(im, t, e, SOUL); out.append(im)
    return out

def burst():
    out = []; fld = FIELD; r = random.Random(12)
    d = [(0.0, C[0], C[1], math.cos(q) * v, math.sin(q) * v * 0.9, r.choice((1, 2, 3)), r.uniform(0.15, 0.35)) for q, v in ((r.uniform(0, 6.28), r.uniform(150, 330)) for _ in range(26))]
    for f in range(20):
        im = canvas(S); q = 1 - (1 - min(1, (f + 1) / 6)) ** 2
        splash(im, C, 64, q, 21, spikes=30, ramp=SOUL, hollow=0.62)
        if f > 4: burn_away(im, fld, (f - 4) * 0.07, SOUL)
        drops(im, f * DT, d, SOUL); out.append(im)
    return out

if __name__ == "__main__":
    O, A, B, U = oni(), ring(0), ring(1), burst()
    write(sys.argv[1], "guard_ink_oni", O, C); write(sys.argv[1], "guard_ink_ring_b", A, RC); write(sys.argv[1], "guard_ink_ring_f", B, RC); write(sys.argv[1], "guard_ink_burst", U, C)
    if len(sys.argv) > 2: preview(sys.argv[2], [[O[i] for i in (3, 8, 13, 18, 28, 40, 48)], [B[i] for i in (2, 5, 10, 18, 26, 34)], [U[i] for i in (1, 4, 8, 12)]], 2)
