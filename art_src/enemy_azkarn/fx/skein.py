"""Winding the Light with threads that have weight (2026-12-27): python -I skein.py <rig dir> <out dir> [names]. 60 fps, px 4.96. Pivots: the hero's feet; the wounds: his chest. Clock: 0 = the blow.
Twelve threads of light, each a chain of points (Verlet) between his chest and the scythe's eye: they hang, swing after the blade, hum when they are pulled straight, and break one after another. White where they come out of him,
red on the way, burnt to a black string by the blade. One run through all three clips, cut into sheets that hand the threads on.
  cw_throw     the scythe thrown over his head           cw_run   cw_draw, cw_spin, cw_tug, cw_load, cw_tear: the threads (and the spool on the shaft; in cw_tear the stones too)
  cw_hole      on him: the hook has burnt a hole         cw_pluck on him: five small tears, plucked open one by one towards the scythe
  cw_back      on him: what is torn off flies back into him: he cracks from the middle outwards"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from blade import Blade  # noqa: E402
import azkarn_wind as mv  # noqa: E402
from cinder import ASHES, FACET, FPS, HOT, PITCH, PLATE, VOID, Embers, Fissure, clamp, dots, dragged, field, glow, lump, out3, soot  # noqa: E402
from kit import Frame, save  # noqa: E402
from shroud import Air  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); W, H, OX, OY = 240, 136, 52, 126; N, M = 12, 24; T2, T3 = 1.30, 2.60      # the second and third blow, on the first one's clock


def throw(): save(OUT, "cw_throw", dragged(Blade(RIG, "atk_wind_1", mv.PATH1), 196, 146, (72, 132), -0.17, 0.05, 61, coals=0.4, n=48), (72, 132))


def spool(f, e, d, n, t, grain):
    """What is wound on already: a fat black coil round the shaft, light still in its furrows."""
    q = np.array([-d[1], d[0]]); L = 1.9 * n + 2; x, y = f.x - e[0], f.y - e[1]; a, b = x * d[0] + y * d[1], x * q[0] + y * q[1]; w = 1.8 + 3.4 * np.sin(np.pi * np.clip(a / L, 0, 1)) ** 0.7; on = (a > 0) & (a < L) & (np.abs(b) < w); s = ((a + b * 0.55) / 2.6) % 1.0
    f.put((a > -0.8) & (a < L + 0.8) & (np.abs(b) < w + 1), VOID); f.put(on, PLATE); f.put(on & (b * (1 if q[1] > 0 else -1) < -w * 0.35), FACET); g = 0.55 + 0.30 * np.sin(a * 0.9 - t * 16) + 0.12 * grain; cut = on & (s < 0.36)
    for i, k in enumerate((0.0, 0.35, 0.62, 0.85)): f.put(cut & (g > k), HOT[i])


def run():
    B = [Blade(RIG, "atk_wind_%d" % (i + 1), p) for i, p in enumerate((mv.PATH1, mv.PATH2, mv.PATH3))]; r = np.random.default_rng(64); G = field(65, H, W, 1.0); E = Embers(66); air = Air(W, H, 67, OY + 1, up=-22.0, curl=12.0, thin=2.4, drag=1.9, stir=24.0)
    def at(T, n): i = 0 if T < 0.45 else 1 if T < T2 + 0.45 else 2; return np.array(B[i].at(T - (0, T2, T3)[i], n)) + (OX, OY)
    root = np.array([(OX + r.uniform(-7, 6), OY - 35 + (i - (N - 1) / 2) * 2.6 + r.uniform(-1, 1)) for i in range(N)]); long = r.uniform(1.0, 1.0 + 0.24, N); long[::4] = 1.0; phase = r.uniform(0, 1, N); size = np.where(np.arange(N) % 3 == 0, 2, 1); brk = r.uniform(0.25, 0.75, N); when = np.sort(r.uniform(0.0, 0.06, N))[r.permutation(N)]; when[:3] = 0
    U = np.linspace(0, 1, M); T = 0.05; e = at(T, "blade_eye"); X = root[:, None] + (e - root)[:, None] * U[None, :, None]; Y = X.copy(); SUB = 4; dt = 1 / FPS / SUB; sheets = {n: [] for n in ("draw", "spin", "tug", "load", "tear")}; cut = np.zeros(N, bool); S = []; C = []; fog = Air(W, H, 68, OY + 8, up=-14.0, curl=13.0, thin=2.4, drag=2.0, stir=28.0); K = Embers(69)
    span = lambda a, b: range(round(a * FPS), round(b * FPS)); WIN = {"draw": (0.05, 0.62), "spin": (T2 - 0.85, T2), "tug": (T2, T2 + 0.5), "load": (T3 - 0.85, T3 - 1 / FPS), "tear": (T3 - 1 / FPS, T3 + 0.8)}
    for k in span(0.05, T3 + 0.8):
        T = k / FPS; t3 = T - T3
        slack = 1.0 if T < 0.1 else 1.02 + 0.10 * math.sin(math.pi * clamp((T - 0.1) / 0.35)) if T < 0.45 else 1.03 + 0.22 * math.sin(math.pi * clamp((T - 0.45) / 0.80)) if T < T2 - 0.05 else 0.985 if T < T2 + 0.12 else 1.0 + 0.10 * math.sin(math.pi * clamp((T - T2 - 0.12) / 0.9)) if T < T3 - 0.45 else 0.985
        for j in range(SUB):
            e = at(T - (SUB - 1 - j) * dt, "blade_eye"); V = (X - Y) * (0.990 if T < T3 else 0.982); Y = X.copy(); X = X + V + np.array([0, 250.0 if t3 < 0 else 330.0]) * dt * dt
            for i in range(N):
                if not cut[i] and t3 >= when[i]:
                    cut[i] = True; m = int(brk[i] * (M - 1)); d = (X[i, -1] - X[i, 0]) / max(1.0, np.hypot(*(X[i, -1] - X[i, 0]))); u = np.arange(M); Y[i, 1:m + 1] += d * 2.0 * (u[1:m + 1] / m)[:, None] + r.uniform(-0.7, 0.7, (m, 2)); Y[i, m + 1:] -= d * 2.0 * ((M - 1 - u[m + 1:]) / (M - 1 - m))[:, None] + r.uniform(-0.8, 0.8, (M - 1 - m, 2)); E.burst(*X[i, m], 7, 320, r.uniform(0, 6.3), 1.6, (0.15, 0.5))
                    X[i] = X[i]
            rest = np.hypot(*(e - root).T) * (1 + (long - 1) * clamp((slack - 0.985) * 9)) * slack / (M - 1)
            rest = np.where(cut, rest * 0 + 34.0 / (M - 1) * (1 + brk), rest) if t3 > 0.06 else rest      # a broken end draws itself together as it burns
            for _ in range(14):
                X[:, 0] = root; X[:, -1] = e; D = X[:, 1:] - X[:, :-1]; l = np.hypot(D[..., 0], D[..., 1]) + 1e-6; c = np.clip(l - rest[:, None], 0, None) / l * 0.5
                for i in np.nonzero(cut)[0]: c[i, int(brk[i] * (M - 1))] = 0
                X[:, :-1] += D * c[..., None]; X[:, 1:] -= D * c[..., None]
            X[:, 0] = root; X[:, -1] = e; X[..., 1] = np.minimum(X[..., 1], OY + 1)
        hot = 0.45 * math.exp(-((T - T2) / 0.09) ** 2) + 0.5 * clamp((T - T3 + 0.25) / 0.25) * (T < T3 + 0.03); full = clamp((T - 0.02) / 0.10); names = [n for n, (a, b) in WIN.items() if round(a * FPS) <= k < round(b * FPS)]; f = Frame(W, H); g = Frame(W, H); gone = clamp((t3 - 0.07) / 0.24)
        for i in range(N):
            if r.random() < (0.12 if T < T3 - 0.2 else 0.3) and gone < 0.8: m = r.integers(1, M - 1); E.add(*X[i, m], r.uniform(-10, 10), r.uniform(-10, 10), r.uniform(0.1, 0.4), 1.0, 0.3, 90.0)
            if r.random() < 0.10 and gone < 0.6: m = r.integers(M // 2, M); air.blow(*X[i, m], 1.8, 0.5, 0, -22, 1.0)
        if t3 >= 0.06:
            s = t3 - 0.06
            if s < 0.02:
                for i in range(20): C.append((np.array([OX + 142.0 + r.uniform(-9, 9), OY]), np.array([r.uniform(-150, 110), -r.uniform(70, 230)]), r.uniform(2.0, 5.4), r.uniform(0, 6), r.uniform(-11, 11), i + 90, r.uniform(0.4, 0.66)))
                K.burst(OX + 142, OY - 2, 34, 300, -1.7, 0.8, (0.2, 0.6))
            if s < 0.12: [fog.blow(OX + 142 + q * (6 + 260 * s), OY + 3, 4.0, 1.0, q * 330, -44, 1.1) for q in (-1, 1)]
        air.step(); fog.step(); E.step(air, OY + 1); K.step(fog, OY + 6); soot(f, air, bite=gone * 0.9)
        for i in np.argsort(size):
            m = int(brk[i] * (M - 1)) + 1; parts = [(X[i], 0.0, 1.0)] if not cut[i] else [(X[i, :m], 0.0, m / M), (X[i, m:], m / M, 1.0)]
            for P, u0, u1 in parts:
                if len(P) < 2: continue
                def heat(u, i=i): w = u0 + (u1 - u0) * u; b = (w * 1.0 - T * 1.35 + phase[i]) % 0.5; h = 1.06 - 0.98 * w ** 0.85 + 0.42 * math.exp(-((b - 0.25) / 0.045) ** 2) * (1 - 0.6 * w) + hot; return -9 if (1 - w) > full + 0.02 and full < 1 else h * (1 - gone * 1.1) - (0.5 * gone if (w * 37 + i) % 1 > 0.5 else 0)
                dots(f, P + (0, 1), float(size[i]), lambda u: None if heat(u) < -0.05 or gone > 0.6 else VOID)
                dots(f, P, float(size[i]), lambda u: None if heat(u) < -0.05 else glow(clamp(heat(u))) or PITCH)
        turns = 0 if T < 0.3 else 2 * clamp((T - 0.3) / 0.15) if T < 0.45 else 2 + 9 * clamp((T - 0.6) / 0.6) if T < T2 else 11 + 2 * clamp((T - T3 + 0.6) / 0.5)
        if turns > 0.5 and gone < 0.9: ee, bb = at(T, "blade_eye"), at(T, "butt"); d = (bb - ee) / max(1.0, np.hypot(*(bb - ee))); spool(f, ee + d * 1.0, d, turns * (1 - gone), T, G)
        if t3 >= 0.06:
            s = t3 - 0.06
            for q, v, R, a, w, i, life in C:
                u = s / life
                if u < 1: p = q + v * s + (0, 300 * s * s); down = p[1] > OY + 3; p[1] = min(p[1], OY + 3); lump(f, *p, R * (1 - 0.5 * max(0, u - 0.6) / 0.4), a + w * s * (0.3 if down else 1), clamp(1.0 - 1.5 * u), i)
            for i, (dx, l) in enumerate(((-30, 1), (-15, 0.8), (14, 0.8), (31, 1), (4, 0.6))): z = out3(s / 0.05); h = 1 - s / 0.4; f.line(OX + 142, OY + 1, OX + 142 + dx * z * l, OY + 2 + abs(dx) * 0.14 * z, 3.6, 0.7, VOID) if h > 0 else None; f.line(OX + 142, OY + 0.5, OX + 142 + dx * z * l, OY + 1.5 + abs(dx) * 0.14 * z, 1.6, 0.5, glow(h) or PITCH) if h > 0 else None
            soot(f, fog, bite=max(0.0, (s - 0.25) / 0.45) * 1.2); K.draw(f)
        E.draw(f)
        for n in names: sheets[n].append(f)
    for n, fr in sheets.items(): save(OUT, "cw_" + n, fr, (OX, OY))


def hole():
    """The hook goes in: a round of him is burnt through, its rim eats outwards, cracks, and falls in as ash."""
    W, H = 96, 96; o = np.array([48.0, 48.0]); r = np.random.default_rng(71); G, Q = field(72, H, W, 1.4), field(73, H, W, 3.0); air = Air(W, H, 74, None, up=-40.0, curl=12.0, thin=2.3, drag=2.0, stir=26.0); E = Embers(75); fr = []; an = [(a + r.uniform(-0.2, 0.2), r.uniform(13, 24)) for a in np.linspace(0, math.tau, 8)[:-1]]; yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot((xx - 47.5) * 1.12, yy - 47.5) + 1.7 * Q + 0.6 * G
    for k in range(44):
        t = (k + 0.5) / FPS; f = Frame(W, H); heat = math.exp(-max(0.0, t - 0.05) * 4.6); R = 9.5 * out3(t / 0.05) + 3.5 * clamp(t / 0.3); gone = clamp((t - 0.26) / 0.40); on = (d < R) & (Q * 0.32 + 0.5 > gone * 1.25)
        for a, l in an:
            z = l * out3(t / 0.08); p = o + np.array([math.cos(a), math.sin(a)]) * 5; m = o + np.array([math.cos(a + 0.16), math.sin(a + 0.16)]) * z * 0.6; e = o + np.array([math.cos(a - 0.05), math.sin(a - 0.05)]) * z
            if gone < 0.7: c = glow(heat * 0.9) or PITCH; f.line(*p, *m, 1.7, 1.1, c); f.line(*m, *e, 1.1, 0.8, c)
        f.put(on, PITCH); f.put(on & (G > 0.6), PLATE); hem = on & ~nd.binary_erosion(on); f.put(hem, glow(0.8 * heat + 0.2 * (gone > 0) * (1 - gone)) or PLATE); core = d < R * 0.62 * (1 - gone)
        for i, q in enumerate((0.1, 0.28, 0.46, 0.64, 0.82)): f.put(core & (heat * (1.15 - 0.5 * d / max(1, R * 0.62)) + 0.08 * G > q), HOT[i])
        if t < 0.05: E.burst(*o, 16, 330, 0.1, 1.2, (0.12, 0.45))
        if 0.1 < t < 0.5: i = r.integers(0, max(1, hem.sum())); yh, xh = np.nonzero(hem); (E.add(xh[i], yh[i], r.uniform(-12, 12), r.uniform(-46, -16), 0.06, 1.0, 0.36, 0.0), air.blow(xh[i], yh[i], 2.6, 0.6, 0, -30, 1.0)) if len(yh) else None
        air.step(); E.step(air); T = Frame(W, H); soot(T, air); m = (T.a[..., 3] > 0) & (f.a[..., 3] == 0); f.a[m] = T.a[m]; E.draw(f); fr.append(f)
    save(OUT, "cw_hole", fr, tuple(o))


def pluck():
    W, H = 128, 104; o = np.array([44.0, 52.0]); r = np.random.default_rng(81); G = field(82, H, W, 1.3); air = Air(W, H, 83, None, up=-16.0, curl=14.0, thin=2.4, drag=1.7, stir=28.0); E = Embers(84); C = []; fr = []; J = [(o + (r.uniform(-9, 5), y), 0.014 * i, r.uniform(9, 15), 90 + i) for i, y in enumerate((-24, 3, -12, 17, -2))]; Fs = [Fissure(p + (-l * 0.5, r.uniform(-2, 2)), p + (l * 0.7, r.uniform(-3, 3)), s, 2.7, jag=1.6, step=4.0, twigs=3, twig=7.0) for p, _, l, s in J]
    for k in range(38):
        t = (k + 0.5) / FPS; f = Frame(W, H)
        for (p, t0, l, s), F in zip(J, Fs):
            z = t - t0
            if 0 <= z < 1 / FPS: E.burst(p[0] + 6, p[1], 9, 460, 0.0, 0.22, (0.12, 0.42)); C.append((t, p + (5, 0), np.array([r.uniform(120, 320), r.uniform(-110, 10)]), r.uniform(1.8, 3.6), r.uniform(0, 6), r.uniform(-12, 12), s, r.uniform(0.3, 0.5)))
            if 0 <= z < 0.05: air.blow(p[0] + 8 + 300 * z, p[1], 2.8, 0.95, 420, -20, 1.2)
        air.step(); E.step(air); soot(f, air, bite=max(0.0, (t - 0.2) / 0.38) * 1.2)
        for (p, t0, l, s), F in zip(J, Fs):
            z = t - t0; op = out3(z / 0.03) * (1 - clamp((z - 0.14) / 0.34)) if z > 0 else 0
            if op > 0.05: h = math.exp(-max(0.0, z - 0.04) * 5.5); g, _ = F.sdf(f, 1.0, op); g = g + 0.7 * G; f.put(g > -1.8, PITCH); f.put((g > -1.8) & (g < -0.9), glow(h * 0.6) or PLATE); F.fill(f, g, h, G); F.twigs(f, out3(z / 0.06), glow(h * 0.8) or PITCH, 1.0)
        for t0, p, v, R, a, w, i, life in C:
            z = t - t0; u = z / life
            if u < 1: lump(f, *(p + v * z + (0, 200 * z * z)), R * (1 - 0.4 * u), a + w * z, clamp(1.1 - 1.6 * u), i)
        E.draw(f); fr.append(f)
    save(OUT, "cw_pluck", fr, tuple(o))


def back():
    """Everything that was pulled out of him comes back at once: he is lit from inside, cracks from the middle to the edges, and coals are driven out behind him."""
    W, H = 168, 136; o = np.array([98.0, 74.0]); r = np.random.default_rng(91); G, Q = field(92, H, W, 1.5), field(93, H, W, 3.0); air = Air(W, H, 94, None, up=-30.0, curl=16.0, thin=2.0, drag=1.6, stir=34.0); E = Embers(95); fr = []; L = []
    for i, a in enumerate((-1.9, -0.7, 0.35, 1.25, 1.75, 2.75, 3.6)): l = r.uniform(17, 42); L.append(Fissure(o, o + (math.cos(a) * l * 0.8, math.sin(a) * l), 200 + i, 3.4, jag=4.2, step=6.5, twigs=4, twig=13.0))
    for F in L: F.w = np.linspace(2.9, 0.3, len(F.w)) * r.uniform(0.7, 1.3, len(F.w))
    S = [(o + r.uniform(-8, 8, 2), np.array([-r.uniform(70, 330), r.uniform(-190, 40)]), r.uniform(2.0, 5.2), r.uniform(0, 6), r.uniform(-12, 12), i + 220, r.uniform(0.35, 0.65)) for i in range(20)]
    for k in range(50):
        t = (k + 0.5) / FPS; f = Frame(W, H); heat = math.exp(-max(0.0, t - 0.07) * 4.2); op = out3(t / 0.05) * (1 - 0.75 * clamp((t - 0.2) / 0.45)); gone = clamp((t - 0.28) / 0.42)
        if t < 0.09: [air.blow(o[0] - 10 - 420 * t, o[1] + q, 5.0, 1.15, -520, q * 6 - 30, 1.2) for q in (-16, -5, 6, 16)]; E.burst(*o, 14, 520, math.pi + 0.15, 0.55, (0.15, 0.6)); E.burst(*o, 4, 300, r.uniform(0, 6.3), 0.8, (0.15, 0.4))
        air.step(); E.step(air); soot(f, air, bite=max(0.0, (t - 0.28) / 0.45) * 1.2)
        for p, v, R, a, w, i, life in S:
            u = t / life
            if u < 1: lump(f, *(p + v * t + (0, 210 * t * t)), R * (1 - 0.4 * u), a + w * t, clamp(1.15 - 1.5 * u), i)
        g = np.max([F.sdf(f, out3(t / 0.09), op)[0] for F in L], 0) + 0.5 * G; keep = Q * 0.32 + 0.5 > gone * 1.25; f.put((g > -2.0) & keep, PITCH); f.put((g > -2.0) & (g < -1.0) & keep, glow(heat * 0.65) or PLATE); [F.twigs(f, out3((t - 0.02) / 0.09), glow(heat * 0.85) or PITCH, 1.0) for F in L] if gone < 0.6 else None; L[0].fill(f, np.where(keep, g, -9), heat, G)
        if t < 0.035: f.put(np.hypot(f.x - o[0], (f.y - o[1]) * 0.8) + 2 * Q < 15 - 200 * t, HOT[4])
        E.draw(f); fr.append(f)
    save(OUT, "cw_back", fr, tuple(o))


JOBS = {"cw_throw": throw, "cw_run": run, "cw_hole": hole, "cw_pluck": pluck, "cw_back": back}
if __name__ == "__main__":
    for n in sys.argv[3:] or JOBS: JOBS[n]()
