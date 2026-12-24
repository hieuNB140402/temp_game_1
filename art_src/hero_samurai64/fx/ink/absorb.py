"""Ash Absorption, a tug of war with the fire: every Karma Fire is torn out of the enemy as a knot of flame that digs in and pulls back on a rope of fire; it is
dragged into the katana, blazes on the upright steel, runs down into him and goes up again as dark red fire and ash: the heal.
  python -I absorb.py <out root> <rig tools dir> [preview.png]
  absorb_ink_pull1..3 (one per stack absorbed), absorb_ink_blade1..3, absorb_ink_heal1..3 (behind him), absorb_ink_ash1..3; all from his feet"""
import importlib.util, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from step import *

ASHES = [(46, 40, 46), (96, 88, 92), (156, 148, 146), (214, 208, 200)]
ENEMY = 113.2; ROOTS = [(-14.0, -43.0), (0.0, -72.0), (-1.0, -17.0)]; TEAR = [0.27, 0.32, 0.37]; TRAVEL = 0.12; REL = [0.605, 0.615, 0.625]; IN = 0.695; SIZE = [0.34, 0.29, 0.29]; BOW = [3.0, 9.0, -7.0]; WID = [2.7, 2.3, 2.3]
S, C = (150, 172), (24.0, 134.0); YY, XX = np.mgrid[0:S[0], 0:S[1]] + 0.5
TOOLS = Path(sys.argv[2])

def clip_():
    a = sys.argv; sys.argv = ["build_rig64.py", str(TOOLS.parents[1] / "source"), "/nonexistent", "6"]; sp = importlib.util.spec_from_file_location("rig64", TOOLS / "build_rig64.py"); b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b); sys.argv = a; b.W0 = b.fk({}); return b, b.anims()["skill_absorb"]["_vals"]
RIG, VALS = clip_()
def steel(t, f): return RIG.blade_at(RIG.sample(VALS, t + 0.028), f) - np.array([35.5, 61.5]) + np.array(C)

def flame(im, v, ramp):
    for lo, i in ((0, 1), (0.11, 2), (0.30, 3), (0.57, 4), (0.86, 5)): fill(im, v > lo, ramp[i])

def along(pts):
    """Per pixel: how far along the line of points (px), the signed side (+ below) and the distance."""
    P = np.asarray(pts, float); best = np.full(S, 1e9); ln, sd = np.zeros(S), np.zeros(S); acc = 0.0
    for a, b in zip(P[:-1], P[1:]):
        d = b - a; L = max(np.hypot(*d), 1e-6); k = np.clip(((XX - a[0]) * d[0] + (YY - a[1]) * d[1]) / L ** 2, 0, 1); q = np.hypot(XX - a[0] - k * d[0], YY - a[1] - k * d[1]); m = q < best
        best[m] = q[m]; ln[m] = (acc + k * L)[m]; sd[m] = np.sign((XX - a[0]) * -d[1] + (YY - a[1]) * d[0])[m]; acc += L
    return ln, sd * best, best, acc

def pull(k):
    out = []; big, mid, fine = noise((160, 900), 10, 61 + k), noise((160, 900), 5, 62 + k), noise((160, 900), 3, 63 + k); r = random.Random(70 + k); root = np.array([C[0] + ENEMY + ROOTS[k][0], C[1] + ROOTS[k][1]])
    e = [(r.uniform(TEAR[k], REL[k]) - 0.183, root[0] - r.uniform(0, 70), root[1] + r.uniform(-8, 12), r.uniform(-90, -10), r.uniform(-50, 10), r.uniform(0.15, 0.35)) for _ in range(50)]
    for f in range(33):
        t = 0.183 + f * DT; im = canvas(S); tip = steel(t, 0.96); born = np.clip((t - TEAR[k]) / TRAVEL, 0, 1); rel = np.clip((t - REL[k]) / (IN - REL[k]), 0, 1) ** 1.7
        strain = np.clip((t - TEAR[k] - TRAVEL) / 0.10, 0, 1) * (1 - rel); shake = np.array([1.3 * math.sin(t * 95 + k), 1.0 * math.sin(t * 121 + 2 * k)]) * strain
        out_ = np.array([-9.0 - 5 * strain, -1.0]) * np.clip((t - 0.19 - 0.02 * k) / 0.09, 0, 1); head = (root + out_ + shake) * (1 - rel) + tip * rel
        if born > 0:
            q = np.linspace(0, 1, 15); sag = BOW[k] * (1 - 0.6 * strain) * (1 - rel); pts = [head * (1 - u) + tip * u - np.array([0, sag * 4 * u * (1 - u)]) + np.array([0, 1.8 * math.sin(u * 9 + t * 34 + k)]) * u * (1 - u) * 3 for u in q * born]
            ln, sd, dist, L = along(pts); a = np.clip((ln * 0.8 - t * 260 + 420).astype(int), 0, 899); ro = np.clip((sd + 80).astype(int), 0, 159); n = 0.45 * big[ro, a] + 0.35 * mid[ro, a] + 0.20 * fine[ro, a]
            u = ln / max(L, 1); w = WID[k] * (1.6 - 0.8 * u) * (1 + 1.1 * (mid[20, a] - 0.5)); lick = np.where(sd < 0, 1.7 + 6.0 * np.clip(mid[10, a] - 0.38, 0, 1) * (1 - 0.3 * u), 0.9)              # the upper side burns upwards
            v = 1.36 - dist / (w * lick) - (1 - n) * 1.45; v = np.where((ln > 0.3) | (dist < w), v, -1); fill(im, (v > -0.10) & (v <= 0), INK); flame(im, v, DARK); fill(im, (dist < 0.6) & (n > 0.68) & (u > 0.1), INK)
        grow = np.clip((t - 0.19 - 0.02 * k) / 0.10, 0, 1); size = SIZE[k] * (0.35 + 0.65 * grow) * (1 - 0.6 * rel)
        if grow > 0 and rel < 0.97:
            # a knot of fire torn out of him: round and hot below, tongues streaming off its top and back towards the enemy
            v = np.full(S, -1.0); dy = YY - head[1]; sy = np.clip((YY * 0.6).astype(int) + int(t * 170), 0, 899); sx = np.clip(XX.astype(int) // 2 * 1 % 160, 0, 159); n = 0.40 * big.T[sy, sx] + 0.35 * mid.T[sy, sx] + 0.25 * fine.T[sy, (sx * 2) % 160]
            for ox, w0, h0, ph in ((0, 7.5, 25, 0.0), (-6.5, 4.6, 16, 1.9), (6.5, 5.0, 19, 3.7), (2.5, 4.0, 31, 5.1)):
                h = h0 * (size / 0.34) * (0.8 + 0.3 * math.sin(t * 31 + ph + k)); w = w0 * size / 0.34; q = np.clip((6 - dy) / h, 0, 1.3); cx = head[0] + ox * size / 0.34 + (2.6 * math.sin(ph + t * 24) + 5 * strain) * q ** 1.4 + 9 * rel * q + 1.4 * np.sin(YY / 3.2 + ph - t * 40) * q
                g = 1.30 - np.abs(XX - cx) / np.maximum(w * np.clip(1.05 - q, 0.05, 1) ** 0.75, 0.4) * 0.95 - q * 0.55 - np.clip(dy - 1, 0, 9) / 6.0; v = np.maximum(v, np.where((dy < 8) & (q < 1.02), g, -1))
            v = v - (1 - n) * 0.72; fill(im, (v > -0.10) & (v <= 0), INK); flame(im, v * 1.0, DARK)
        sparks(im, f * DT, e, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def blade(n):
    """The fire on the steel: it catches at the point, eats back to the hilt, stands up on the raised blade and is drunk down it into his chest."""
    out = []; big, mid, fine = noise((900, 260), 9, 81), noise((900, 260), 5, 82), noise((900, 260), 3, 83); k = (0.72, 0.88, 1.0)[n - 1]; r = random.Random(n)
    for f in range(37):
        t = 0.317 + f * DT; im = canvas(S); a, b = steel(t, 0.05), steel(t, 1.0); got = np.clip((t - 0.38) / 0.18, 0, 1); drunk = np.clip((t - 0.80) / 0.075, 0, 1); hi = np.clip((t - 0.62) / 0.07, 0, 1)
        lo_, hi_ = (1 - got) * 0.75, 1 - drunk * 0.98; p, q = a + (b - a) * lo_, a + (b - a) * hi_; dr = b - a; up = abs(dr[1]) / max(np.hypot(*dr), 1)
        ln, sd, dist, L = along([p, q]); L = max(L, 1); u = ln / L; sx = np.clip((XX + 40).astype(int), 0, 259); sy = np.clip((YY * 0.6).astype(int) + int(t * 160), 0, 899); nn = 0.45 * big[sy, sx] + 0.35 * mid[sy, sx] + 0.20 * fine[sy, sx]
        # rises straight up from the steel; on the upright blade it wraps it and streams off the point
        px = p[0] + (q[0] - p[0]) * np.clip((XX - p[0]) / (q[0] - p[0] if abs(q[0] - p[0]) > 0.5 else 0.5), 0, 1); py = p[1] + (q[1] - p[1]) * np.clip((XX - p[0]) / (q[0] - p[0] if abs(q[0] - p[0]) > 0.5 else 0.5), 0, 1)
        H = (9 + 7 * got) * k * (1 - 0.8 * drunk); lvl = py - YY; flat = np.where((np.abs(XX - px) < 3) & (lvl > -2.5), 1.25 - np.clip(lvl, 0, None) / H - np.abs(XX - px) * 0.3 - np.clip(-lvl, 0, 3) * 0.35 - 0.55 * np.abs((XX - (p[0] + q[0]) / 2) / (abs(q[0] - p[0]) / 2 + 3)) ** 3 - (1 - nn) * (0.8 + 1.0 * np.clip(lvl, 0, None) / H), -1)
        above = np.clip(q[1] - YY, 0, None); wd = (4.6 + 2.6 * hi) * k * (1 - 0.45 * drunk) * (1 + 0.55 * (mid[np.clip((YY * 0.8 + t * 170).astype(int), 0, 899), 30] - 0.5)); axis = np.abs(sd); tall = 42 * k * hi * (1 - drunk) + 6
        foot = np.clip((YY - max(p[1], q[1]) + 5) / 7, 0, 1.5); torch = np.where(YY < max(p[1], q[1]) + 6, 1.42 - foot * 0.9 - np.where(above > 0, np.abs(XX - q[0] - 3 * np.sin(YY / 6 + t * 30) * above / 30), axis) / wd - above / tall * 0.9 - (1 - nn) * (0.95 + 0.9 * np.clip(above / tall, 0, 1)), -1)
        v = np.where(up > 0.75, torch, flat) if t > 0.60 else flat; v = v if t < 0.875 else v - (t - 0.875) * 40; fill(im, (v > -0.08) & (v <= 0), INK); flame(im, v, DARK)
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, C

def heal(n):
    """Behind him: dark red fire goes up round him like a mantle, wide at the feet, torn into tongues over his head."""
    out = []; T = (160, 116); c = (56.0, 150.0); yy, xx = np.mgrid[0:T[0], 0:T[1]] + 0.5; big, mid, fine = noise((900, 200), 12, 91), noise((900, 200), 6, 92), noise((900, 200), 3, 93); k = (0.74, 0.88, 1.0)[n - 1]; X = xx - c[0]; tall = np.clip(0.5 + 0.9 * noise((4, 200), 9, 94)[1, :T[1]] * 1.0 + 0.35 * (noise((4, 200), 4, 95)[1, :T[1]] - 0.5), 0.2, 1.5)
    for f in range(40):
        t = f * DT; im = canvas(T); up = c[1] - yy; g = 1 - (1 - min(1, t / 0.15)) ** 2.4; die = np.clip((t - 0.22) / 0.42, 0, 1); wd = 29 * k * (1 - 0.30 * die) * np.clip(0.72 + up / 34, 0.72, 1) * np.clip(1 - (np.clip(up, 0, None) / (128 * k)) ** 1.6 * 0.72, 0.1, 1); q = np.abs(X - 3 * np.sin(yy / 15 - t * 9) * np.clip(up / 60, 0, 1)) / wd
        H = 104 * k * g * tall[None, :] * np.sqrt(np.clip(1.12 - (X / (31 * k)) ** 2, 0.02, 1)); h = np.clip(up, 0, None) / np.maximum(H, 2); sy = np.clip((yy * 0.5).astype(int) + int(t * 170), 0, 899); sx = np.clip((X + 90).astype(int), 0, 199); nn = 0.45 * big[sy, sx] + 0.35 * mid[sy, sx] + 0.20 * fine[sy, sx]
        v = np.where(up > -3, 1.50 - 0.66 * h - 0.62 * q ** 2 - (1 - nn) * (0.62 + 1.55 * h) - die * (0.55 + 1.3 * h) - np.clip(-up, 0, 4) * 0.2, -1); fill(im, (v > -0.05) & (v <= 0.0), DARK[0]); flame(im, v * 0.84, DARK); out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, c

def ash(n):
    """In front: ash and embers swept up round him in a rising turn, low fire at his feet."""
    out = []; T = (160, 116); c = (56.0, 150.0); r = random.Random(40 + n); N = (46, 66, 88)[n - 1]; yy, xx = np.mgrid[0:T[0], 0:T[1]] + 0.5; big, fine = noise((900, 200), 7, 96), noise((900, 200), 3, 97); L = [(r.uniform(0, 0.24), r.uniform(0, 6.28), r.uniform(18, 34), r.uniform(80, 190), r.uniform(0.35, 0.75), r.uniform(0, 26), r.choice((1, 1, 2, 2, 3)), r.uniform(6, 10), r.random()) for _ in range(N)]
    for f in range(48):
        t = f * DT; im = canvas(T); up = c[1] - yy; X = xx - c[0]; g = np.clip(t / 0.08, 0, 1) * np.clip(1 - (t - 0.14) / 0.30, 0, 1); H = (7 + 13 * big[40, np.clip((X + 90).astype(int), 0, 199)]) * g * np.clip(1 - (X / 38) ** 2, 0, 1) + 0.01; sy = np.clip((yy * 0.6).astype(int) + int(t * 120), 0, 899); nn = 0.6 * big[sy, np.clip((X + 90).astype(int), 0, 199)] + 0.4 * fine[sy, np.clip((X + 90).astype(int), 0, 199)]; h = np.clip(up, 0, None) / H; flame(im, np.where((up > -2.5) & (H > 2), 1.25 - h - (1 - nn) * (0.8 + 1.3 * h) - np.abs(X / 31) ** 3 - np.clip(-up, 0, 3) * 0.25, -1), DARK)
        for t0, ph, rad, vy, life, y0, sz, w, hue in L:
            a = t - t0
            if not 0 <= a < life: continue
            an = ph + w * a; x, y = c[0] + math.cos(an) * rad * (1 - 0.35 * a / life), c[1] - y0 - vy * a + math.sin(an) * 5
            if math.sin(an) < -0.25: continue                                   # behind him now
            q = a / life; m = np.maximum(np.abs(xx - x) / (0.5 * sz + 0.2), np.abs(yy - y) / (0.5 * sz * (0.6 + 0.4 * abs(math.cos(an * 1.7))) + 0.2)) < 1; fill(im, m, (DARK[5 if q < 0.25 else 4 if q < 0.5 else 3 if q < 0.75 else 2]) if hue < 0.45 else ASHES[3 if q < 0.35 else 2 if q < 0.65 else 1])
        out.append(im)
    while not (out[-1][..., 3] > 0).any(): out.pop()
    return out, c

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    o = sys.argv[1]
    with Pool(4) as pool: J = {**{f"pull{i + 1}": pool.submit(pull, i) for i in range(3)}, **{f"{fn.__name__}{i}": pool.submit(fn, i) for fn in (blade, heal, ash) for i in (1, 2, 3)}}; R = {n: j.result() for n, j in J.items()}
    for k, (fr, c) in R.items(): write(o, "absorb_ink_" + k, fr, c)
    if len(sys.argv) > 3: g = lambda k, *i: [R[k][0][j] for j in i if j < len(R[k][0])]; preview(sys.argv[3], [g("pull1", 5, 9, 14, 22, 28), g("pull2", 14, 27, 29), g("blade3", 8, 16, 22, 26, 31), g("heal3", 3, 8, 14, 22, 30), g("ash3", 4, 10, 18, 28)], 2)
