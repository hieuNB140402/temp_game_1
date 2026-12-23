"""Demon Grasp's effects, 60 fps, one cell = one art px (4.96 pt): python -I grasp.py <out dir>
  palm_fire    a soul flame in his open hand (loop; pivot = the rig point "palm")
  soul_spill   the lantern hits the stones: its fire splashes (0.5 s; pivot on the ground)
  soul_run     a tongue of that fire running along the floor to the left (loop)
  hell_seal    the summoning circle under the hero: two rings with turning runes round a black pit, seen from the side (1.7 s; behind the hero)
  grasp_back, grasp_front   the giant hand: it comes up open behind him at 0.14 s, the talons shut across him at 0.44 s (= the blow), it squeezes, then sinks (1.5 s)
  grasp_crush  what bursts out between the talons when it has him (0.5 s)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from soulfire import *  # noqa: E402,F403

OUT = Path(sys.argv[1])
SHUT = 0.44


def soul_spill():
    r = np.random.default_rng(5); no = Noise(7, 10, 20); fr = []; cx, gy = 34.0, 36.0; dr = [(r.uniform(-1, 1), r.uniform(20, 70), r.uniform(50, 120), r.uniform(0.6, 1.6)) for _ in range(18)]
    for k in range(30):
        f, t = Frame(68, 40), k / FPS; out = 8 + 20 * ease(t / 0.25); tall = 17 * (1 - ease(t / 0.42, 1.5)) + 3; dx, up = np.abs(f.x - cx), gy - f.y
        s = np.clip(up / tall, 0, 2); h = 1.2 - s - np.clip((dx - out * 0.5) / (out * 0.5), 0, 2) ** 2 + (no.at(f.x / 5, f.y / 5 + t * 12) - 0.5) * 0.9 - max(0, (t - 0.22) / 0.28) * 0.9
        heat(f, np.where(up > -1, h, -1))
        for sx, vx, vy, z in dr:
            y = vy * t - 330 * t * t
            if y > 0: f.disc(cx + sx * (4 + vx * t), gy - y, z, FIRE[2]); f.disc(cx + sx * (4 + vx * t), gy - y, z * 0.5, FIRE[4])
        f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "soul_spill", fr, FPS, (cx, gy))


def soul_run():
    no, fr, N = Noise(15, 8, 8), [], 24
    for k in range(N):
        f = Frame(46, 22); q = k // 2 * 2 / N; u = (f.x - 5) / 38; up = 19 - f.y; tall = 13 * np.clip(1 - u, 0, 1) ** 0.8 * (0.65 + 0.7 * no.at(f.x / 5.0 - q * 8, np.full(f.x.shape, 2.0))) + 1.5
        h = np.where((u > -0.12) & (u < 1), 1.15 - up / np.maximum(tall, 1) - np.clip(-u * 9, 0, 2) - u * 0.35 + (no.at(f.x / 4.75 - q * 8, f.y / 5.0) - 0.5) * 0.8, -1); heat(f, np.where(up > 0, h, -1)); fr.append(f)
    save(OUT, "soul_run", fr, FPS, (8, 19), True)


def hell_seal():
    no = Noise(21, 12, 6); r = np.random.default_rng(2); fr = []; W, H, cx, cy = 92, 34, 46.0, 20.0; mo = [(r.uniform(0, 6.28), r.uniform(0.2, 1.2), r.uniform(12, 30), r.uniform(0.5, 1)) for _ in range(26)]
    for k in range(102):
        f, t = Frame(W, H), k / FPS; dx, dy = (f.x - cx), (f.y - cy) / 0.29; d = np.hypot(dx, dy); a = np.arctan2(dy, dx); R = 39 * ease(t / 0.22, 3); gone = max(0.0, (t - 1.3) / 0.4); ink = no.at((a / 6.2832 % 1) * 12, d / 8) > gone * 1.25 - 0.12
        if R < 3: fr.append(f); continue
        hot = 1.0 if 0.5 < t < 0.75 else 0.0; turn = t * 0.9
        pit = d < R * 0.66; f.put(pit & ink, INK); f.put(pit & ink & (d > R * 0.5), (10, 24, 58)); f.put(pit & ink & (d > R * 0.58), FIRE[0])
        for rad, w in ((0.7, 1.7), (0.98, 1.9)): f.put((np.abs(d - R * rad) < w + 1.4) & ink, FIRE[0]); f.put((np.abs(d - R * rad) < w) & ink, FIRE[2] if not hot else FIRE[3])
        band = (d > R * 0.76) & (d < R * 0.92) & ink; m = ((a + turn) / (2 * math.pi) * 16) % 1; g = (((a + turn) / (2 * math.pi) * 16) // 1).astype(int) % 16; v = (d / R - 0.76) / 0.16
        rune = ((m > 0.38) & (m < 0.6)) | ((g % 3 == 0) & (np.abs(v - 0.5) < 0.24) & (m > 0.2) & (m < 0.8)) | ((g % 3 == 1) & (v > 0.6) & (m > 0.2) & (m < 0.8)); f.put(band & rune, FIRE[3] if not hot else FIRE[4])
        for q, t0, v0, z in mo:
            u = t - t0
            if 0 < u < 0.4 and t < 1.45: x, y = cx + math.cos(q) * R * 0.86, cy + math.sin(q) * R * 0.25 - v0 * u * 1.4; f.put((np.abs(f.x - x) < 0.8) & (np.abs(f.y - y) < 0.8 + (u < 0.2)), FIRE[3] if u < 0.2 else FIRE[1])
        fr.append(f)
    save(OUT, "hell_seal", fr, FPS, (cx, cy))


def grasp():
    no, r = Noise(41, 12, 30), np.random.default_rng(6); W, H, cx, gy = 108, 96, 54.0, 86.0; back, front = [], []
    bits = [(r.uniform(-1, 1), r.uniform(20, 80), r.uniform(60, 150), r.uniform(0.8, 1.8)) for _ in range(16)]
    for k in range(90):
        B, F, t = Frame(W, H), Frame(W, H), k / FPS; up = ease((t - 0.14) / 0.2, 2.2); sink = max(0.0, min(1.0, (t - 0.9) / 0.4)) ** 1.8; low = 66 * (1 - up) + 74 * sink
        shut = max(0.0, min(1.0, (t - 0.33) / (SHUT - 0.33))) ** 2.2 * (0.86 + 0.14 * ease((t - SHUT - 0.13) / 0.05)); hold = SHUT <= t < 0.9; sq = (1.0 if k // 2 % 2 else -1.0) * (1.3 if SHUT + 0.15 < t < 0.86 else 0.0); X = cx + sq * 0.5
        if up > 0.01 and sink < 0.99:
            py = gy - 27 + low                                                                                                   # the middle of the palm
            limb(B, [(X + 1, gy + 8), (X + 2, gy - 6 + low * 0.6), (X, py + 6)], 18, 14)
            for col, g in ((INK, 1.2), (FLESH_D, 0.0)):
                B.put(((B.x - X) / (15.5 + g)) ** 2 + ((B.y - py) / (17.5 + g)) ** 2 < 1, col)
            B.put((((B.x - X + 1.5) / 12.5) ** 2 + ((B.y - py + 1) / 14.5) ** 2 < 1), FLESH); B.put((((B.x - X - 1) / 10) ** 2 + ((B.y - py - 1.5) / 12) ** 2 < 1), FLESH_D)
            for a, b, c, d in ((-7, 14, -3, 5), (-3, 5, -8, -5), (4, 16, 5, 4), (5, 4, 1, -7)): B.line(X + a, py + b, X + c, py + d, 1.6, 1.2, RED_D); B.line(X + a, py + b, X + c, py + d, 0.9, 0.9, RED)
            for x1, y1 in ((12, -14), (12, -6), (13, 2)): B.line(X + 2, py + 13, X + x1, py + y1, 1.4, 1.0, FLESH_L)                 # tendons fanning to the knuckles
            mix = lambda a, b: a + (b - a) * shut
            f = F if shut > 0.3 else B; jit = 2.5 * sq if hold else 0.0
            for i, (ky, w, sp, near) in enumerate(((-15, 7.6, 62, 0.94), (-7, 8.0, 42, 1.0), (1.5, 7.8, 22, 1.0), (9.5, 7.0, 4, 0.86))):       # four fingers from its right edge
                fore = 1 - 0.5 * math.sin(math.pi * shut)                                                                    # seen end on half way round
                d = (mix(-sp, -174 - 3 * i) + jit, mix(-sp - 16, -182 - 2 * i) + jit, mix(-sp - 34, -194) + jit)
                if shut > 0.55: pts = [(X + 13.5, py + ky)] + way(X + 17.5 - 2 * i * 0.3, py + ky - 1.0, d, (13 * near * fore, 11.5 * near * fore, 6.5 * near))[0:]
                else: pts = way(X + 13.5, py + ky, d, (14 * near * fore, 12 * near * fore, 7 * near))
                finger(f, pts, w, mix(-38, -52), mix(14, 11.5) * near, hold and t > SHUT + 0.13, 1 - 0.24 * shut)
            d = (mix(-150, -40), mix(-132, -16), mix(-112, 6)); finger(f, way(X - 13, py + 6 + 5 * shut, d, (11, 10.5, 5)), 8.2, mix(34, 62), mix(13, 11), hold and t > SHUT + 0.13, 1 - 0.2 * shut)      # the thumb from the left
        # fire and stones round the wrist: the pit's near lip is in front of the hand
        for f, gain, seed in ((B, 20, 0), (F, 8, 5)):
            size = ease((t - 0.08) / 0.2) * (1 - max(0.0, (t - 0.98) / 0.42) ** 1.3); dx = f.x - cx; u_ = gy - f.y + (2 if seed == 0 else 6 * np.sqrt(np.clip(1 - (dx / 28) ** 2, 0, 1)))
            if size <= 0.03: continue
            tall = 2 + gain * size * (0.55 + 0.9 * no.at(f.x / 7 + seed, np.full(f.x.shape, t * 5 + seed))); s = np.clip(u_ / np.maximum(tall, 1), 0, 2); h = 1.15 - s - (np.abs(dx) / 27) ** 4 + (no.at(f.x / 5 + seed, f.y / 6 + t * 13) - 0.5) * (0.65 + 0.6 * s) - 0.7 * (1 - size)
            m = np.where(u_ > -1, h, -1); keep = f.a.copy(); heat(f, m)
            if seed == 0: on = keep[..., 3] > 0; f.a[on] = keep[on]
        for sx, vx, vy, z in bits:
            q = t - 0.16; y = vy * q - 330 * q * q
            if q > 0 and y > -1: x = cx + sx * (12 + vx * q); F.disc(x, gy - y, z + 0.8, INK); F.disc(x, gy - y, z, ASH_L if z > 1.4 else ASH)
        B.put(B.y > gy + 1, (0, 0, 0), 0); F.put(F.y > gy + 6 * np.sqrt(np.clip(1 - ((F.x - cx) / 28) ** 2, 0, 1)), (0, 0, 0), 0)
        back.append(B); front.append(F)
    save(OUT, "grasp_back", back, FPS, (cx, gy)); save(OUT, "grasp_front", front, FPS, (cx, gy))


def grasp_crush():
    r = np.random.default_rng(9); fr = []; cx, cy = 48.0, 46.0; sp = [(r.uniform(0, 360), r.uniform(70, 210), r.uniform(0.2, 0.48), r.uniform(0.9, 2.0), i % 3) for i in range(30)]
    for k in range(30):
        f, t = Frame(96, 88), k / FPS; g = [0.7, 1.0, 1.0, 0.9, 0.75, 0.6, 0.45, 0.32, 0.2, 0.1][k] if k < 10 else 0
        for i in range(9):
            q = math.radians(i * 40 + 12); L = (34 if i % 2 else 24) * g
            if g: f.line(cx + 5 * math.cos(q), cy + 5 * math.sin(q), cx + L * math.cos(q), cy + L * math.sin(q), 5.5 * g, 0.5, RED if i % 3 == 0 else FIRE[2]); f.line(cx, cy, cx + L * 0.7 * math.cos(q), cy + L * 0.7 * math.sin(q), 2.4 * g, 0.4, FIRE[4])
        for a, v, life, z, c in sp:
            if t < life: q, d, e = math.radians(a), 8 + v * t * (1 - 0.8 * t), 1 - t / life; x, y = cx + d * math.cos(q), cy + d * math.sin(q) + 60 * t * t; f.put((np.abs(f.x - x) < z * e + 0.6) & (np.abs(f.y - y) < z * e + 0.6), (FIRE[1], FIRE[1], RED_D)[c]); f.put((np.abs(f.x - x) < z * e) & (np.abs(f.y - y) < z * e), (FIRE[3], FIRE[4], RED)[c])
        fr.append(f)
    save(OUT, "grasp_crush", fr, FPS, (cx, cy))


def palm_fire():
    no, fr, N = Noise(27, 6, 6), [], 36
    for k in range(N):
        f = Frame(17, 24); q = k // 3 * 3 / N; up = 19 - f.y; s = np.clip(up / 15, 0, 1.4); h = 1.2 - s - ((f.x - 8.5 + 1.2 * np.sin(up / 3 - q * 6.2832) * s) / (4.6 * (1.1 - 0.7 * np.clip(s, 0, 1)))) ** 2 + (no.at(f.x / 4, f.y / 4 + q * 6) - 0.5) * 0.7
        heat(f, np.where(up > -2, h - np.clip(-up * 0.4, 0, 1), -1)); fr.append(f)
    save(OUT, "palm_fire", fr, FPS, (8.5, 17), True)


palm_fire(); soul_spill(); soul_run(); hell_seal(); grasp(); grasp_crush()
