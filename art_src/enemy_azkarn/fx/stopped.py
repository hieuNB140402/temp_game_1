"""The Frozen Hour, a real burst of coal that is stopped in the air (2026-12-27): python -I stopped.py <rig dir> <out dir> [names]. 60 fps, px 4.96. Pivots: the hero's feet; the wounds: his chest.
Each cut throws a row of long coal splinters, sparks and ash (simulated); then its time is stopped: every spark, every rag of ash hangs where it was, grey. When the hour goes on the same burst goes on: the sparks light up again,
the splinters tremble, and fly.
  ch_lay_k  cut k is made and stops            ch_hang_k  it hangs (a loop: only a cold gleam runs over it)
  ch_fly_k  time goes on (t = -0.24): it glows, trembles, goes through him at 0 and breaks; the fourth stands in the stones round him (ch_fly_4 and, before him, ch_fly_4f)
  ch_stab_k on him: splinters stand in him, then fall to ash; the fourth splits him from the crown to the ground"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from cinder import ASHES, EDGE, FACET, FPS, HOT, PITCH, PLATE, VOID, Embers, Fissure, clamp, field, glow, lump, out3, soot  # noqa: E402
from kit import Frame, save  # noqa: E402
from shroud import Air  # noqa: E402

OUT = Path(sys.argv[2]); W, H, OX, OY = 190, 146, 84, 134; CH = np.array([0.0, -35.0]); PALE, COLD = (206, 200, 214), (140, 132, 152)
#        middle      the way it will go   half its length, its bow, splinters, their length
CUT = {1: ((47, -33), (-1.0, 0.02), 26, 8, 5, (22, 31)), 2: ((-39, -38), (1.0, 0.06), 24, 7, 5, (20, 28)), 3: ((39, -79), (-0.60, 0.80), 24, 8, 5, (22, 31)), 4: ((-3, -84), (0.03, 1.0), 44, 13, 7, (34, 47))}


def splint(f, x, y, a, L, w, heat, cold, seed, hot=0.35) -> None:
    """A long splinter of coal, its point at (x, y), lying along a: two flat sides, a ridge, a chipped back; its point glows by heat, or is pale with cold."""
    r = np.random.default_rng(seed); c, s = math.cos(a), math.sin(a); P = lambda u, v: (x - u * L * c - v * w * s, y - u * L * s + v * w * c); k = r.uniform(0.28, 0.45); b1, b2, e = r.uniform(0.75, 1.0), r.uniform(0.8, 1.05), r.uniform(-0.2, 0.2); up = 1 if c >= 0 else -1
    A, B, C, D, R = P(0, 0), P(k, -0.55 * up), P(b1, -0.34 * up), P(b2, 0.30 * up), P(k * 1.3, 0.55 * up); M = P(k * 0.9, e * 0.4)
    f.poly([A, B, C, D, R], VOID); f.poly([P(0.06, 0), P(k, -0.42 * up), P(b1 * 0.97, -0.22 * up), P(b2 * 0.96, 0)], FACET if cold < 0.5 else ASHES[0]); f.poly([P(0.06, 0), P(b2 * 0.96, 0.04 * up), P(b2 * 0.95, 0.2 * up), P(k * 1.3, 0.42 * up)], PITCH if cold < 0.5 else PLATE); f.line(*P(0.1, 0), *P(b1 * 0.9, e * 0.3), 0.8, 0.8, EDGE if cold < 0.5 else ASHES[1])
    if cold > 0.4: f.line(*A, *B, 0.9, 0.9, PALE); f.line(*A, *R, 0.8, 0.8, COLD)
    elif heat > 0.1:
        for q, z in ((hot, 0.55), (hot * 0.7, 0.78), (hot * 0.4, 1.0)): f.line(*P(0, 0), *P(q * (0.6 + 0.8 * heat), 0), 0.6, w * 0.62 * q / hot, glow(heat * z) or HOT[0])
        f.line(*P(k, 0), *P(b2 * 0.9, e * 0.4), 0.8, 0.8, glow(heat * 0.55) or HOT[0]) if seed % 2 else None


class Burst:
    def __init__(s, k):
        c, n, L, bow, m, ls = CUT[k]; r = np.random.default_rng(400 + k); s.k, s.r = k, r; n = np.array(n) / np.hypot(*n); s.n, s.q = n, np.array([-n[1], n[0]]); s.c = np.array(c, float) + (OX, OY); s.air = Air(W, H, 410 + k, OY + 1, up=-8.0, curl=14.0, thin=1.2, drag=2.2, stir=26.0); s.E = Embers(420 + k); s.sp = []
        for i in range(m):
            u = -1 + 2 * (i + 0.5) / m + r.uniform(-0.05, 0.05); p = s.c + s.q * u * L + n * (bow * (1 - u * u) + r.uniform(-3, 3)); l = r.uniform(*ls) * (0.62 + 0.38 * math.sqrt(1 - u * u)); s.sp.append([p, l, l * r.uniform(0.20, 0.27) + 1.4, math.atan2(n[1], n[0]) + u * 0.16 * (1 if k in (1, 4) else -1) + r.uniform(-0.05, 0.05), (u + 1) / 2, 500 + 20 * k + i])
        s.t = 0.0

    def step(s, z):
        """one frame of its time, z = how fast that runs (1 = as it is, 0 = not at all)"""
        if z <= 0.02: return
        t = s.t
        if t < 0.075:
            for p, l, w, a, u, _ in s.sp:
                if t <= u * 0.05 < t + z / FPS or (t == 0 and u < 0.1): s.air.blow(*(p - s.n * l * 0.7), 3.6, 1.0, *(s.n * 170 + s.q * 260 + s.r.uniform(-60, 60, 2)), 1.1); s.air.blow(*(p - s.n * l), 2.8, 0.9, *(-s.n * 120 + s.q * 200), 1.1); s.E.burst(*(p - s.n * 4), 2 if s.k < 4 else 3, 210, math.atan2(*(s.n + s.q * 0.7)[::-1]), 0.9, (0.5, 0.9), fall=60.0)
        s.air.step(z / FPS); s.E.step(s.air, OY, z / FPS); s.t += z / FPS

    def draw(s, f, cold, heat, bite=0.0, go=0.0, shake=0.0, only=None, grown=1.0, ash=True):
        if ash: soot(f, s.air, bite=bite + 0.35 * cold, light=1.0 - 0.75 * cold)
        for p, l, w, a, u, sd in s.sp:
            if only is not None and not only(sd): continue
            z = out3((grown * 1.35 - u * 0.35)) if grown < 1 else 1
            if z > 0.1: splint(f, *(p + s.n * go + s.r.uniform(-1, 1, 2) * shake), a, l * z, w, heat, cold, sd)
        if cold > 0.5:
            for q in s.E.p: v = math.hypot(q[2], q[3]); f.line(q[0] - q[2] * 0.02, q[1] - q[3] * 0.02, q[0], q[1], 0.5, 1.0, ASHES[2]) if v > 60 else None; f.disc(q[0], q[1], 0.71, PALE if v > 90 else COLD)
        else: s.E.draw(f)


def made(k, stop=16):
    b = Burst(k); st = []
    for i in range(stop + 11):
        t = i / FPS; z = 1.0 if t < 0.09 else max(0.0, 1 - (t - 0.09) / 0.12); b.step(z); st.append((t, z))
        yield b, t, z


def lay(k):
    fr = []
    for b, t, z in made(k): f = Frame(W, H); cold = clamp((t - 0.16) / 0.10); b.draw(f, cold, 1.15 - 6.5 * t, grown=clamp((t + 0.017) / 0.07)); fr.append(f)
    save(OUT, "ch_lay_%d" % k, fr, (OX, OY))


def still(k):
    for b, t, z in made(k): pass
    return b


def hang(k):
    b = still(k); base = Frame(W, H); b.draw(base, 1.0, 0.0); lit = (base.a[..., 3] > 0) & (base.a[..., :3].astype(int).sum(-1) > 215); fr = []; al = (base.x - b.c[0]) * b.q[0] + (base.y - b.c[1]) * b.q[1]; L = CUT[k][2]
    for i in range(24): f = Frame(W, H); f.a = base.a.copy(); g = -1.6 * L + i / 24 * 4.6 * L; m = lit & (np.abs(al - g) < 2.2); f.a[m, :3] = np.minimum(255, f.a[m, :3].astype(int) + 60); fr.append(f)
    save(OUT, "ch_hang_%d" % k, fr, (OX, OY), True, 20)


def fly(k):
    b = still(k); c, n, L, bow, m, ls = CUT[k]; r = np.random.default_rng(600 + k); D = float(np.dot(CH + (OX, OY) - b.c, b.n)) - bow; end = D + 30; wake = Air(W, H, 610 + k, OY + 1, up=-16.0, curl=11.0, thin=4.6, drag=1.8, stir=30.0); E = Embers(620 + k); C, bk, ft = [], [], []; big = k == 4; stand = {}
    if big:
        for p, l, w, a, u, sd in b.sp: stand[sd] = OY + (r.uniform(4, 9) if sd % 4 == 1 else r.uniform(-7, 0)) - p[1]      # how far its point goes: into the stones
    front = (lambda sd: sd % 4 == 1) if big else None
    for i in range(50 if not big else 66):
        t = -0.24 + i / FPS; f, g = Frame(W, H), Frame(W, H); u = clamp((t + 0.10) / 0.10); heat = clamp((t + 0.24) / 0.10); go = -6 * out3((t + 0.24) / 0.12) * (1 - u) + D * u ** 2.0 if t < 0 else D + (end - D) * out3(t / 0.06); b.step(0.25 + 0.75 * u)
        if t > -0.09 and t < 0.03:
            for p, l, w, a, _, sd in b.sp: q = p + b.n * (go if not big or t < 0 else min(go * 1.4, stand[sd])) - b.n * l * 0.6; wake.blow(*q, 2.4, 0.9, *(b.n * 330 + r.uniform(-40, 40, 2)), 1.2); E.burst(*q, 1, 260, math.atan2(*(-b.n)[::-1]), 0.4, (0.12, 0.4)) if r.random() < 0.7 else None
        brk = 0.045 if not big else 0.30
        if abs(t - brk) < 0.5 / FPS:
            for p, l, w, a, _, sd in b.sp:
                tip = p + b.n * (end if not big else stand[sd]); N = 3 if not big else 6
                for j in range(N): z = (j + 0.5) / N; C.append((t, tip - b.n * l * z, b.n * (r.uniform(60, 190) if not big else 0) + r.uniform(-70, 70, 2) * (1 if not big else 0.55) - (0, 30), w * (r.uniform(0.7, 1.05) if not big else r.uniform(0.28, 0.5)), a, r.uniform(-10, 10), sd + 9 * j, r.uniform(0.28, 0.5), front(sd) if big else False))
                if big: wake.blow(*(tip - b.n * l * 0.4), 4.5, 0.8, r.uniform(-30, 30), 30, 1.1)
        if big and 0.0 <= t < 0.10: [wake.blow(OX + s * (16 + 420 * t), OY + 1, 4.2, 1.05, s * 380, -40, 1.1) for s in (-1, 1)]
        if big and abs(t - 0.016) < 0.5 / FPS: E.burst(OX, OY - 2, 44, 330, -math.pi / 2, 1.1, (0.2, 0.65)); [C.append((t, np.array([OX + r.uniform(-46, 46), OY]), np.array([r.uniform(-130, 130), -r.uniform(70, 220)]), r.uniform(1.8, 4.2), r.uniform(0, 6), r.uniform(-10, 10), 700 + j, r.uniform(0.35, 0.6), j % 4 == 0)) for j in range(16)]
        wake.step(); E.step(wake, OY + 1); soot(f, wake, bite=max(0.0, (t - (0.12 if not big else 0.42)) / 0.32) * 1.2)
        if t < brk:
            if t < 0 or not big: b.draw(f, 0.0, heat * (1.0 if t < 0 else 1 - 0.3 * t / brk), bite=clamp((t + 0.24) / 0.2) * 1.3, go=go, shake=0.9 * (t < -0.10), only=(lambda sd: not front(sd)) if big else None); b.draw(g, 0.0, heat, go=go, shake=0.9 * (t < -0.10), only=front, ash=False) if big else None
            else:
                h = clamp(1.0 - 2.6 * t)
                for p, l, w, a, _, sd in b.sp: G = g if front(sd) else f; q = p + b.n * stand[sd] * (0.72 + 0.28 * out3(t / 0.03)); splint(G, *q, a, l, w, h, 0.0, sd, 0.6); G.put((G.y > OY + (9 if front(sd) else 0)) & (np.abs(G.x - q[0]) < 8), (0, 0, 0)); G.a[(G.a[..., :3].sum(-1) == 0)] = 0
        if big and t > 0.0:
            z = out3(t / 0.06); h = 1 - t / 0.5
            if h > 0:
                for x, l, dy in ((-58, 1, 3), (-32, 0.8, 6), (30, 0.8, 6), (60, 1, 3), (8, 0.5, 8)): f.line(OX, OY, OX + x * l * z, OY + dy * z, 4.4, 0.8, VOID); f.line(OX, OY - 0.5, OX + x * l * z, OY + dy * z - 0.5, 1.7, 0.5, glow(h) or PITCH)
        for t0, p, v, R, a, w, sd, life, fw in C:
            s = t - t0; z = s / life
            if 0 <= z < 1: q = p + v * s + (0, 260 * s * s); lim = OY + (6 if fw else 1); dn = q[1] > lim; q = np.array([q[0], min(q[1], lim)]); lump(g if fw else f, *q, R * (1 - 0.5 * max(0, z - 0.55) / 0.45), a + w * s * (0.3 if dn else 1), clamp((0.95 if not big else 0.5) - 1.5 * z), sd)
        E.draw(f); bk.append(f); ft.append(g)
    save(OUT, "ch_fly_%d" % k, bk, (OX, OY))
    if big: save(OUT, "ch_fly_4f", ft, (OX, OY))


def stab(k):
    if k == 4: return split()
    W, H = 124, 104; o = np.array([62.0, 52.0]); r = np.random.default_rng(700 + k); n = np.array(CUT[k][1]) / np.hypot(*CUT[k][1]); q = np.array([-n[1], n[0]]); G = field(710 + k, H, W, 1.3); air = Air(W, H, 720 + k, None, up=-14.0, curl=13.0, thin=2.3, drag=1.9, stir=26.0); E = Embers(730 + k); C, fr = [], []; S = [(o + q * d + n * r.uniform(2, 9), r.uniform(17, 23), r.uniform(3.4, 4.6), math.atan2(n[1], n[0]) + r.uniform(-0.16, 0.16), 0.012 * i, 740 + 10 * k + i) for i, d in enumerate((-14, 1, 15))]; F = [Fissure(p - q * 9, p + q * 9, sd, 2.0, jag=2.6, step=4.5, twigs=4, twig=8.0) for p, _, _, _, _, sd in S]
    for i in range(44):
        t = (i + 0.5) / FPS; f = Frame(W, H); heat = math.exp(-max(0.0, t - 0.04) * 4.6); gone = clamp((t - 0.24) / 0.30)
        for (p, l, w, a, t0, sd), X in zip(S, F):
            z = t - t0
            if 0 <= z < 1 / FPS: E.burst(*(p - n * 5), 11, 330, math.atan2(*(-n)[::-1]), 0.75, (0.12, 0.45)); air.blow(*(p - n * 6), 3.6, 0.95, *(-n * 170), 1.2)
            if z > 0.03 and gone < 0.95: op = out3(z / 0.05) * (1 - gone); g, _ = X.sdf(f, 1.0, op); f.put(g > -1.6, PITCH); X.fill(f, g, heat, G); X.twigs(f, out3(z / 0.08), glow(heat * 0.85) or PITCH, 1.0)
        for (p, l, w, a, t0, sd), X in zip(S, F):
            z = t - t0
            if 0 <= z < 0.24 + t0: splint(f, *(p - n * 16 * (1 - out3((z + 0.01) / 0.035))), a + 0.05 * math.sin(z * 90) * math.exp(-z * 16), l, w, clamp(1.05 - 3.0 * z), 0.0, sd, 0.5)
            elif 0.24 + t0 <= z < 0.24 + t0 + 1 / FPS: [C.append((t, p - n * l * (j + 0.5) / 4, r.uniform(-26, 26, 2), w * r.uniform(0.6, 0.9), a, r.uniform(-9, 9), sd * 5 + j, r.uniform(0.25, 0.4))) for j in range(4)]; air.blow(*(p - n * l * 0.5), 3.6, 0.7, 0, 20, 1.1)
        air.step(); E.step(air); T = Frame(W, H); soot(T, air, bite=max(0.0, (t - 0.34) / 0.34) * 1.2); m = (T.a[..., 3] > 0) & (f.a[..., 3] == 0); f.a[m] = T.a[m]
        for t0, p, v, R, a, w, sd, life in C:
            s = t - t0; z = s / life
            if z < 1: lump(f, *(p + v * s + (0, 230 * s * s)), R * (1 - 0.6 * z), a + w * s, clamp(0.4 - z), sd)
        E.draw(f); fr.append(f)
    save(OUT, "ch_stab_%d" % k, fr, tuple(o))


def split():
    W, H = 132, 146; o = np.array([66.0, 72.0]); r = np.random.default_rng(790); F = Fissure(o + (2, -44), o + (-1, 36), 791, 5.4, jag=6.0, step=9.0, twigs=11, twig=19.0); G, Q = field(792, H, W, 1.5), field(793, H, W, 3.0); air = Air(W, H, 794, None, up=-40.0, curl=15.0, thin=2.0, drag=1.8, stir=32.0); E = Embers(795); fr = []; S = []
    for i in range(20): u = (i + 0.5) / 20; s = 1 if i % 2 else -1; S.append((o + (0, -42 + 78 * u), np.array([s * r.uniform(50, 210), r.uniform(-90, 30)]), r.uniform(1.8, 4.6), r.uniform(0, 6), r.uniform(-11, 11), 800 + i, 0.02 * u, r.uniform(0.32, 0.6)))
    for k in range(52):
        t = (k + 0.5) / FPS; f = Frame(W, H); run = clamp((t + 0.01) / 0.05); heat = math.exp(-max(0.0, t - 0.07) * 4.2); op = out3(t / 0.06) * (1 - 0.7 * clamp((t - 0.2) / 0.45)); gone = clamp((t - 0.30) / 0.40)
        if t < 0.09: y = o[1] - 44 + 80 * run; [air.blow(o[0] + s * 5, y - q, 4.2, 1.05, s * 260, -20, 1.2) for s in (-1, 1) for q in (0, 9)]; E.burst(o[0], y, 12, 330, 0, 0.7, (0.15, 0.55)); E.burst(o[0], y, 12, 330, math.pi, 0.7, (0.15, 0.55))
        air.step(); E.step(air); soot(f, air, bite=max(0.0, (t - 0.28) / 0.45) * 1.2); g, al = F.sdf(f, run, op); g = g + 0.6 * G; keep = Q * 0.32 + 0.5 > gone * 1.25; f.put((g > -2.6 - 0.8 * Q) & (g > -5) & keep, PITCH); f.put((g > -1.8) & (g < -0.9) & keep, glow(heat * 0.65) or PLATE); F.twigs(f, out3((t - 0.02) / 0.1), glow(heat * 0.85) or PITCH, 1.1) if gone < 0.6 else None; F.fill(f, np.where(keep, g, -9), heat, G)
        for p, v, R, a, w, sd, t0, life in S:
            s = t - t0; z = s / life
            if 0 < z < 1: lump(f, *(p + v * s + (0, 230 * s * s)), R * (1 - 0.4 * z), a + w * s, clamp(1.1 - 1.5 * z), sd)
        E.draw(f); fr.append(f)
    save(OUT, "ch_stab_4", fr, tuple(o))


if __name__ == "__main__":
    for n in sys.argv[3:] or [a + str(k) for a in ("lay", "hang", "fly", "stab") for k in (1, 2, 3, 4)]: globals()[n[:-1]](int(n[-1]))
