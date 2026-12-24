"""Yama's Slash, the ultimate: the fire of the floor is breathed into the scabbard, then the night, the one white line, and hell welling out of the cut.
  python -I yama.py <out root> x [names]   yama_ink_gather, yama_ink_cut_f / _b (in front of / behind the enemy), yama_ink_scar"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oni3d import *
from step import *
from pyre import puffs, ct

def gather():
    """Three breaths: the fire on the floor climbs, turns in and is swallowed by the scabbard; then nothing."""
    S, C = (140, 260), (104.0, 126.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, up = xx - C[0], C[1] - yy; big, mid, fine = noise((900, 380), 10, 11), noise((900, 380), 5, 12), noise((900, 380), 3, 13); r = random.Random(3); out = []; e = []
    for _ in range(330): a, l, th = 1.42 * r.uniform(0.04, 1) ** 0.75, r.uniform(0.30, 0.6), r.uniform(-0.25, math.pi + 0.25); R_ = r.uniform(50, 150); x, y = C[0] + R_ * math.cos(th), C[1] - 26 - 0.62 * R_ * abs(math.sin(th)); e.append((a, x, y, (C[0] + 6 - x) / l * 0.95, (C[1] - 28 - y) / l * 0.95, l))
    for f in range(100):
        t = f * DT; im = canvas(S); b = sum(math.exp(-((t - q) / 0.17) ** 2) * k for q, k in ((0.35, 0.55), (0.80, 0.75), (1.25, 1.0))); end = np.clip((t - 1.42) / 0.20, 0, 1); ring = (50 - 16 * min(1, t / 1.4)) * (1 - end) + 3; side = np.exp(-((np.abs(X) - ring) / 13) ** 2); H = np.clip(t / 0.2, 0, 1) * (6 + (8 + 34 * b) * side + 7 * np.exp(-(X / 34) ** 2)) * (1 - end) ** 0.7 + 0.01
        lean = np.sign(X) * np.clip(up, 0, None) * 0.55 * (0.4 + b); xs = X + lean; side = np.exp(-((np.abs(xs) - ring) / 13) ** 2); H = np.clip(t / 0.2, 0, 1) * ((12 + 64 * b) * side * (0.45 + 0.55 * ct(big[(int(t * 26) + 40) % 900, np.clip((xs + 190).astype(int), 0, 379)]))) * (1 - end) ** 0.7 * (np.abs(xs) < ring + 22) + 0.01
        q = np.clip(up, 0, None) / H; sy = np.clip((yy * 0.6).astype(int) + int(t * 150), 0, 899); sx = np.clip((xs + 190).astype(int), 0, 379); n = ct(0.4 * big[sy, sx] + 0.36 * mid[sy, sx] + 0.24 * fine[sy, sx]); oni_flame(im, np.where((H > 3.4) & (up > -2 * side), 1.02 - q - (1 - n) * (0.65 + 1.2 * q), -1)); sparks(im, t, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C
from pyre import flame as oni_flame

LS, LC, SL = (216, 268), (192.0, 134.0), 0.06                                    # LC: where the line meets the enemy; SL: how much it falls to the right
OPEN = 0.20                                                                      # the line is drawn in 3 frames, blazes through the held blow, then opens
def cut(front):
    yy, xx = np.mgrid[0:LS[0], 0:LS[1]] + 0.5; X, Y = xx - LC[0], yy - LC[1]; s = Y - SL * X; J = noise((8, 400), 13, 31)[2, :LS[1]] * 0.65 + noise((8, 400), 5, 32)[3, :LS[1]] * 0.35; Ju, Jd = np.clip((J - 0.5) * 2.4 + 0.8, 0.25, 1.7), np.clip((J[::-1] - 0.5) * 2.4 + 0.8, 0.25, 1.7); prof = 4.0 + 9.0 * np.exp(-(X[0] / 46) ** 2); wig = (noise((8, 400), 9, 33)[4, :LS[1]] - 0.5) * 3.2
    big, mid, fine = noise((900, 300), 11, 41), noise((900, 300), 6, 42), noise((900, 300), 3, 43); LO = np.clip(noise((8, 400), 15, 44)[3, :LS[1]] * 2.2 - 0.55, 0.12, 1.25); F1 = noise(LS, 9, 45) * 0.6 + noise(LS, 3, 46) * 0.4; r = random.Random(12); n1, n2 = noise((400, 400), 8, 47), noise((400, 400), 3, 48); out = []
    e = [(OPEN + r.uniform(0, 0.55), x, LC[1] + SL * (x - LC[0]), r.uniform(-20, 20), r.uniform(-170, -40), r.uniform(0.3, 0.7)) for x in (r.uniform(4, LS[1] - 4) for _ in range(150))]; dr = [(0.07, LC[0], LC[1], r.uniform(-250, 200), r.uniform(-220, 120), r.choice((1, 2, 2, 3)), r.uniform(0.25, 0.5)) for _ in range(46)]; sm = [(OPEN + r.uniform(0.05, 0.4), LC[0] + x, LC[1] - 10 + SL * x, r.uniform(-12, 12), -r.uniform(24, 60), r.uniform(8, 15), r.uniform(0.5, 0.8), i) for i, x in enumerate(r.uniform(-150, 60) for _ in range(22))]
    for f in range(84):
        t = f * DT; im = canvas(LS); a = t - OPEN; o = 0.0 if a < 0 else 1 - (1 - min(1, a / 0.07)) ** 2; shut = float(np.clip((t - 0.80) / 0.40, 0, 1)); W = prof * o * (1 - shut) ; ss = s - wig * o
        if not front:
            if a >= 0:
                puffs(im, t, sm, n1, n2); H = (14 + 62 * np.exp(-((X[0] + 4) / 40) ** 2)) * LO * np.clip(a / 0.09, 0, 1) * (1 - np.clip((a - 0.28) / 0.5, 0, 1)) + 0.01; up = -ss; q = np.clip(up, 0, None) / H; sy = np.clip((yy * 0.55).astype(int) + int(t * 260), 0, 899); sx = np.clip((X + 200 + 5 * np.sin(yy * 0.07 + t * 9)).astype(int), 0, 299); n = ct(0.44 * big[sy, sx] + 0.34 * mid[sy, sx] + 0.22 * fine[sy, sx]); oni_flame(im, np.where((H > 2.4) & (up > -2), 1.25 - q - (1 - n) * (0.62 + 1.2 * q), -1))
        else:
            hd = LS[1] * (f + 1) / 3
            if a < 0:                                                             # the line
                th = 0.9 if f < 4 else (3.4, 2.8, 2.3)[f - 4] if f < 7 else 1.9; tp = np.clip(1 - np.abs(X) / 215, 0, 1); on = xx < hd; fill(im, on & (np.abs(s) < th * tp + 1.0), DARK[3]); fill(im, on & (np.abs(s) < th * tp), DARK[5])
            else:
                H = (4 + 9 * np.exp(-(X[0] / 60) ** 2)) * LO * np.clip(a / 0.06, 0, 1) * (1 - np.clip((a - 0.35) / 0.45, 0, 1)) + 0.01; up = W * Ju - 0 - ss * 0 - (ss + W * Ju); q = np.clip(up, 0, None) / H; sy = np.clip((yy * 0.6).astype(int) + int(t * 200), 0, 899); sx = np.clip((X + 200).astype(int), 0, 299); n = ct(0.4 * big[sy, sx] + 0.36 * mid[sy, sx] + 0.24 * fine[sy, sx]); v = np.where((H > 2) & (ss < 0) & (up > -1) & (W > 0.5), 1.15 - q - (1 - n) * (0.7 + 1.2 * q), -1); oni_flame(im, v)
                top, bot = -W * Ju, W * Jd; ins = (ss > top) & (ss < bot) & (W > 0.3); fill(im, ins, INK); dk = np.clip((ss - top) / (bot - top + 0.01), 0, 1); fill(im, ins & (n * 0.7 + dk * 0.5 > 0.62), DARK[0]); fill(im, ins & (n * 0.7 + dk * 0.5 > 0.80), DARK[1]); fill(im, ins & (n * 0.7 + dk * 0.5 > 0.97), DARK[2])
                hot = 5 if a < 0.10 else 4 if a < 0.30 else 3 if a < 0.6 else 2; lip = 1.5 if a < 0.12 else 1.0; ed = (W > 0.3) & ((np.abs(ss - top) < lip) | (np.abs(ss - bot) < lip)); fill(im, (W > 0.3) & ((np.abs(ss - top) < lip + 1.1) | (np.abs(ss - bot) < lip + 1.1)) & ~ins, DARK[max(1, hot - 2)]); fill(im, ed, DARK[hot]); fill(im, (W <= 0.6) & (np.abs(ss) < 0.8) & (F1 > shut * 0.9), DARK[2])
            if 4 <= f < 22: z = canvas(LS); g = f - 4; splash(z, (LC[0], LC[1]), 84, 1 - (1 - min(1, (g + 1) / 3)) ** 2, 77, spikes=21, ramp=DARK, squash=0.62, hollow=0.12 + max(0, (g - 8) / 11)); kk = (z[..., 3] > 0) & (im[..., 3] == 0); im[kk] = z[kk]
            if f >= 4: drops(im, t, dr, DARK)
            sparks(im, t, e, DARK)
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, LC
def cut_f(): return cut(True)
def cut_b(): return cut(False)

def scar():
    S, C = (40, 64), (32.0, 20.0); yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5; X, Y = xx - C[0], yy - C[1]; s = Y - SL * X; F1 = noise(S, 6, 3) * 0.6 + noise(S, 3, 4) * 0.4; n = noise((300, 80), 3, 5); out = []
    for f in range(30):
        t = f / 30; im = canvas(S); w = 1.7 * np.clip(1 - np.abs(X) / 19, 0, 1) ** 0.5; al = F1 > np.clip((t - 0.45) / 0.5, 0, 1) * 1.05; H = 7 * np.clip(1 - np.abs(X) / 18, 0, 1) * (1 - t) + 0.01; q = np.clip(-s, 0, None) / H; oni_flame(im, np.where((s < 0.5) & (H > 1.5), 0.95 - q - (1 - ct(n[np.clip((yy + t * 90).astype(int), 0, 299), xx.astype(int)])) * (0.6 + q), -1)); on = (w > 0.2) & al; fill(im, on & (np.abs(s) < w + 0.9), INK); fill(im, on & (np.abs(s) < w), DARK[4 if t < 0.3 else 3 if t < 0.6 else 2]); fill(im, on & (np.abs(s) < w * 0.4) & (t < 0.4), DARK[5]); out.append(im)
    return out, C

if __name__ == "__main__" and len(sys.argv) > 2:
    from concurrent.futures import ProcessPoolExecutor as Pool
    J = {"yama_ink_gather": (gather, 1000 / 60), "yama_ink_cut_f": (cut_f, 1000 / 60), "yama_ink_cut_b": (cut_b, 1000 / 60), "yama_ink_scar": (scar, 1000 / 30)}; names = sys.argv[3].split(",") if len(sys.argv) > 3 else list(J)
    with Pool(5) as p:
        for k, j in [(k, p.submit(J[k][0])) for k in names]: fr, c = j.result(); write(sys.argv[1], k, fr, c, J[k][1])
