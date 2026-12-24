"""Bloodfire Wave: two brush strokes of ink and fire cross in the air, fly at the enemy and tear him open.
  python -I wave.py <out root> [preview.png]     wave_ink_form (0.28 s: / then \\ at 0.475, the X swells to 0.6), wave_ink_fly, wave_ink_hit"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sumi import *

DT = 1 / 60
S = (240, 330); C = (200.0, 120.0)
def X(half, w, seed, wob=0.0):
    out = []
    for sgn, sd in ((-1, seed), (1, seed + 5)):
        a = math.radians(50) * sgn
        dx, dy = math.cos(a) * half, math.sin(a) * half
        p0, p2 = (C[0] - dx, C[1] - dy), (C[0] + dx, C[1] + dy)
        if sgn > 0: p0, p2 = p2, p0          # both strokes are pulled ... the first up and forward, the second down and forward
        if sgn > 0: p0, p2 = p2, p0
        mid = (C[0] + 25, C[1])
        n = (-dy, dx)
        lead = 1 if n[0] > 0 else -1
        out.append(Stroke(S, p0, mid, p2, w, sd, lead=lead, split=0.26))
    return out
RISE, FALL = X(57, 19.5, 11)

def embers(r, st, n, t0, t1, vx, vy, life=(0.15, 0.4)):
    out = []
    for _ in range(n):
        p, _t, nn = st.at(r.uniform(0.1, 0.95))
        out.append((r.uniform(t0, t1), p[0] - nn[0] * r.uniform(2, 9), p[1] - nn[1] * r.uniform(2, 9), r.uniform(*vx), r.uniform(*vy), r.uniform(*life)))
    return out

def flick(r, st, n, t0, sp):          # ink off the end of a stroke
    p, tn, nn = st.at(0.94)
    return [(t0 + r.uniform(0, 0.03), p[0], p[1], tn[0] * r.uniform(0.4, 1) * sp + r.uniform(-30, 30), tn[1] * r.uniform(0.4, 1) * sp + r.uniform(-30, 30), r.choice((1, 2, 2, 3)), r.uniform(0.12, 0.3)) for _ in range(n)]

def form():
    r = random.Random(3); out = []
    e = embers(r, RISE, 26, 0.03, 0.3, (-46, 6), (-52, -12)) + embers(r, FALL, 14, 0.22, 0.31, (-46, 6), (-52, -12))
    d = flick(r, RISE, 9, 0.04, 210) + flick(r, FALL, 9, 0.235, 210)
    for f in range(22):
        t = f * DT; im = canvas(S)
        up = min(1.0, 0.34 * (f + 1)); h = 1.0 if f < 4 or t > 0.27 else 0.8
        RISE.paint(im, t, upto=up, heat=h)
        if t >= 0.195 - 1e-6: FALL.paint(im, t, upto=min(1.0, 0.34 * (t - 0.195) / DT + 0.34), heat=1.0)
        sparks(im, t, e); drops(im, t, d)
        if 0.24 <= t < 0.32:
            k = int(7 + 8 * (1 - abs(t - 0.28) / 0.04)); cx, cy = int(C[0] + 12), int(C[1])
            for i in range(-k, k + 1):
                im[cy, cx + i] = (*FIRE[5], 255); im[cy + i, cx] = (*FIRE[5], 255)
        out.append(im)
    return out

def fly():
    out = []; r = random.Random(8)
    for f in range(12):
        t = 0.36 + f * DT; im = canvas(S)
        for k, st in ((1, RISE), (2, FALL)):   # speed lines of ink and fire torn off behind
            rr = random.Random(40 + k)
            for i in range(17):
                p, _t, nn = st.at(rr.uniform(0.05, 0.95)); L = int(rr.uniform(26, 96) * min(1, (f + 1) / 3)); y = int(p[1] + rr.uniform(-1, 1)); x1 = int(p[0] - 3)
                j = (f * 7 + i * 5) % 9
                for q in range(L):
                    x = x1 - q
                    if 1 < x < S[1] - 1 and (q + j) % 9 != 0: im[y, x] = (*(FIRE[3] if q < L * 0.3 else FIRE[2] if q < L * 0.55 else FIRE[1] if q < L * 0.8 else FIRE[0]), 255)
                    if i % 3 == 0 and q < L * 0.6 and 1 < x: im[y + 1, x] = (*INK, 255)
        RISE.paint(im, t, lick=1.25, lean=0.1); FALL.paint(im, t, lick=1.25, lean=0.1)
        out.append(im)
    return out

def hit():
    out = []; r = random.Random(5)
    A, B = X(62, 9, 31)
    field = noise(S, 9, 4) * 0.6 + noise(S, 4, 9) * 0.4
    e = embers(r, A, 34, 0.02, 0.4, (-40, 60), (-80, -16), (0.2, 0.5)) + embers(r, B, 34, 0.02, 0.45, (-40, 60), (-80, -16), (0.2, 0.5))
    d = []
    for _ in range(34):
        a = r.uniform(0, 6.28); sp = r.uniform(120, 330); d.append((r.uniform(0, 0.03), C[0] + 5 + math.cos(a) * 8, C[1] + math.sin(a) * 8, math.cos(a) * sp + 50, math.sin(a) * sp - 40, r.choice((1, 2, 2, 3, 4)), r.uniform(0.15, 0.4)))
    for f in range(44):
        t = f * DT; im = canvas(S)
        if f < 13:                    # the splash bursts, empties and is burnt off
            q = 1 - (1 - min(1, (f + 1) / 5)) ** 2
            splash(im, (C[0] + 5, C[1]), 84, q, 77, spikes=27, hollow=max(0, (f - 3) / 9))
            if f >= 5: burn_away(im, field, (f - 4) * 0.085)
        x = canvas(S)
        cool = max(0.0, min(1.0, (t - 0.12) / 0.3))
        A.paint(x, t, upto=min(1, 0.5 * (f + 1)), heat=1 - cool, lick=1.6 * (1 - 0.6 * cool), lean=0.3, thin=1 - 0.25 * cool)
        if f >= 1: B.paint(x, t, upto=min(1, 0.5 * f), heat=1 - cool, lick=1.6 * (1 - 0.6 * cool), lean=0.3, thin=1 - 0.25 * cool)
        if t > 0.3: burn_away(x, field, 0.18 + (t - 0.3) * 1.75)
        m = x[..., 3] > 0; im[m] = x[m]
        if f < 4:                     # the white tear along both cuts as they land
            for st in (A, B): fill(im, (np.abs(st.side) < (2.4 - 0.5 * f) * np.sin(np.pi * st.s) ** 0.5) & (st.over < 1), FIRE[5])
        sparks(im, t, e); drops(im, t, d)
        out.append(im)
    return out

if __name__ == "__main__":
    F, G, H = form(), fly(), hit()
    for n, fr in (("wave_ink_form", F), ("wave_ink_fly", G), ("wave_ink_hit", H)): write(sys.argv[1], n, fr, C)
    if len(sys.argv) > 2: preview(sys.argv[2], [[F[i] for i in (1, 4, 10, 13, 16)], [G[i] for i in (0, 3, 6)] + [H[0], H[2]], [H[i] for i in (4, 7, 12, 22, 32)]], 2)
